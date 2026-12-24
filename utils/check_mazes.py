"""Проверка maze и demaze с парсером установленной Minecraft Java 26.4.1."""
import argparse
import hashlib
import itertools
import json
import math
import multiprocessing as mp
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time
from contextlib import contextmanager

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import minotaurus as maze

HELPER = Path(__file__).resolve().with_name("MazeParser.java")


@contextmanager
def parser(root):
    root = root.resolve()
    version = root / "versions/26.4.1/26.4.1"
    metadata = json.loads(Path(f"{version}.json").read_text(encoding="utf-8"))
    jars = [Path(f"{version}.jar")]
    for lib in metadata["libraries"]:
        jar = root / "libraries" / lib["downloads"]["artifact"]["path"]
        if jar.is_file():
            jars.append(jar)
    runtime = root / "runtime" / metadata["javaVersion"]["component"]
    java = next(runtime.rglob("java.exe" if os.name == "nt" else "java"), "java")
    with tempfile.TemporaryDirectory() as tmp:
        env = dict(os.environ, CLASSPATH=os.pathsep.join(map(str, jars)))
        args = [java, "-Xmx1G", "-Dfile.encoding=UTF-8", HELPER]
        with subprocess.Popen(args, cwd=tmp, env=env, stdin=subprocess.PIPE,
                              stdout=subprocess.PIPE, text=True, encoding="utf-8") as proc:
            def receive(prefix):
                for line in proc.stdout:
                    if line.startswith(prefix):
                        return line[len(prefix):].strip()
                raise RuntimeError("Парсер Minecraft завершился досрочно")

            def parse(lines):
                data = "\n".join(lines) + "\n"
                proc.stdin.write(f"{data.count(chr(10))}\n" + data)
                proc.stdin.flush()
                return receive("@@RESULT ")

            try:
                receive("@@READY")
                yield parse
            finally:
                proc.terminate()


def number(token):
    if not token.startswith("~"):
        raise ValueError(f"Ожидалась относительная координата: {token}")
    return float(token[1:] or 0)


def inspect_function(lines, y, bodies=None, name=None):
    """Модель для команд генератора при вызове одним неподвижным игроком."""
    costs = maze.function_costs(lines, bodies or {})
    if bodies is not None:
        if set(bodies) != set(maze.DIR_ORDER):
            raise ValueError("Отсутствует функция направления")
        calls = [line for line in lines if " run function " in line]
        expected = {
            f"execute if entity @s[y_rotation={maze.YAW_RANGES[face]}] {maze._anchor_prefix()} "
            f"run function {maze.NAMESPACE}:{name}_{face}"
            for face in bodies
        }
        if len(calls) != len(expected) or set(calls) != expected:
            raise ValueError("Неверные вызовы функций направлений")
        lines = list(itertools.chain((line for line in lines if line not in expected), *bodies.values()))
    directions = set()
    selectors = {f"@s[y_rotation={v}]": k for k, v in maze.YAW_RANGES.items()}
    low, high, radius, volume = math.inf, -math.inf, 0, 0
    errors = {}
    for i, line in enumerate(lines, 1):
        if not line.strip() or line.lstrip().startswith("#"):
            continue
        origin = [0, y, 0]
        parts = line.split(" run ")
        for prefix in parts[:-1]:
            tokens = iter(prefix.split())
            if next(tokens) != "execute":
                raise ValueError(f"Строка {i}: {prefix}")
            for op in tokens:
                if op == "if" and next(tokens) == "entity":
                    directions.add(selectors[next(tokens)])
                elif op == "positioned":
                    for axis in range(3):
                        origin[axis] += number(next(tokens))
                elif op == "align" and next(tokens) == "xyz":
                    origin = list(map(math.floor, origin))
                else:
                    raise ValueError(f"Строка {i}: неизвестный модификатор {op}")
        words = parts[-1].split(maxsplit=7)
        cmd = words[0]
        if cmd == "kill":
            continue
        if cmd not in ("fill", "setblock", "summon"):
            raise ValueError(f"Строка {i}: неизвестная команда {cmd}")
        points = []
        for start in ([1, 4] if cmd == "fill" else [2 if cmd == "summon" else 1]):
            point = [math.floor(origin[j] + number(words[start+j])) for j in range(3)]
            points.append(point)
            x, h, z = point
            low, high = min(low, h), max(high, h)
            radius = max(radius, abs(x), abs(z))
            if not -64 <= h <= 319:
                errors.setdefault("y", f"строка {i}, Y={h} вне -64..319")
        if cmd == "fill":
            size = math.prod(abs(a-b)+1 for a, b in zip(*points))
            volume = max(volume, size)
            if size > 32768:
                errors.setdefault("fill", f"строка {i}, fill на {size} блоков")
    if bodies is None and directions != set(maze.DIR_ORDER):
        errors["yaw"] = "Нет команд для одного из направлений"
    if max(costs.values()) > maze.COMMAND_LIMIT:
        errors["cost"] = f"Превышен лимит {maze.COMMAND_LIMIT} операций: {costs}"
    return dict(costs=costs, y=[low, high], radius=radius, max_fill=volume,
                errors=list(errors.values()))


def generate(case, fill):
    # Один процесс на сборку, те же попытки и порядок выбора планов, что в GUI.
    maze._maze_worker_count = lambda: 1
    floors, seed, rooms = case
    built = maze._build_maze_variants(seed, "east", rooms, floors=floors, fill_under=fill)
    return built[0], maze.maze_functions(seed, rooms, built, fill)


def interval(value):
    try:
        limits = list(map(int, value.split("-")))
        if len(limits) in (1, 2) and 0 < limits[0] <= limits[-1]:
            return range(limits[0], limits[-1]+1)
    except ValueError:
        pass
    raise argparse.ArgumentTypeError("Нужно число или диапазон, например 1-3")


@contextmanager
def workers(count):
    # Отдельный пул на каждый слот позволяет остановить только зависшую сборку.
    pools = [mp.get_context("spawn").Pool(1) for _ in range(count)]
    try:
        yield pools
    finally:
        for pool in pools:
            pool.terminate()
            pool.join()


def results(pools, cases, args):
    waiting = iter(cases)
    active = {}
    while True:
        for slot, pool in enumerate(pools):
            if slot not in active and (case := next(waiting, None)):
                job = pool.apply_async(generate, (case, args.fill_under))
                active[slot] = (case, job, time.monotonic() + args.timeout)
        if not active:
            return
        for slot, (case, job, deadline) in list(active.items()):
            if job.ready():
                try:
                    actual, functions = job.get()
                except Exception as exc:
                    yield case, None, {}, [f"Генерация: {exc!r}"]
                else:
                    yield case, actual, functions, []
            elif time.monotonic() >= deadline:
                pools[slot].terminate()
                pools[slot].join()
                pools[slot] = mp.get_context("spawn").Pool(1)
                yield case, None, {}, [f"Генерация дольше {args.timeout} с"]
            else:
                continue
            del active[slot]
        time.sleep(0.05)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--floors", type=interval, default="1-35")
    cli.add_argument("--seeds", type=interval, default="1-100")
    cli.add_argument("--rooms", type=interval, default=f"{maze.MAZE_MIN_ROOMS}-30")
    cli.add_argument("--fill-under", action="store_true")
    cli.add_argument("--y", type=int, default=64)
    cli.add_argument("--minecraft", type=Path, default=maze._minecraft_saves_dir().parent)
    cli.add_argument("--report", type=Path, default=Path("dist/checks.sqlite"))
    cli.add_argument("--timeout", type=int, default=600)
    cli.add_argument("--jobs", type=int, default=min(4, maze._maze_worker_count()))
    cli.add_argument("--errors", action="store_true", help="Показать ошибки без запуска проверок")
    args = cli.parse_args()
    if args.jobs < 1:
        cli.error("--jobs должен быть положительным")
    if args.rooms.start < maze.MAZE_MIN_ROOMS or args.timeout < 1:
        cli.error(f"Минимум комнат {maze.MAZE_MIN_ROOMS}, тайм-аут от 1 секунды")
    fingerprint = hashlib.sha256()
    for path in (Path(__file__), HELPER, Path(maze.__file__)):
        fingerprint.update(path.read_bytes())
    run = f"{fingerprint.hexdigest()}:{args.y}:{args.fill_under}:{args.timeout}"
    args.report.parent.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(args.report)
    db.execute("""CREATE TABLE IF NOT EXISTS checks (
        run TEXT, floors INTEGER, seed INTEGER, rooms INTEGER, actual INTEGER,
        error TEXT, details TEXT, PRIMARY KEY(run, floors, seed, rooms))""")
    done = {(f,s,r): bool(e) for f,s,r,e in db.execute(
        "SELECT floors,seed,rooms,error FROM checks WHERE run=?", (run,))}
    cases = list(itertools.product(args.floors, args.seeds, args.rooms))
    failed = sum(done.get(case, False) for case in cases)
    pending = [case for case in cases if case not in done]
    print(f"Всего {len(cases)}, осталось {len(pending)}, ошибок {failed}. {args.report}", flush=True)
    if args.errors:
        for case in cases:
            if done.get(case):
                row = db.execute("SELECT actual,error FROM checks WHERE run=? AND floors=? AND seed=? AND rooms=?",
                                 (run, *case)).fetchone()
                print(case, "фактически комнат", *row)
    if not pending or args.errors:
        db.close()
        return int(bool(failed))
    try:
        with parser(args.minecraft) as parse, workers(min(args.jobs, len(pending))) as pools:
            stream = results(pools, pending, args)
            for index, (case, actual, functions, errors) in enumerate(stream, len(cases)-len(pending)+1):
                print(f"[{index}/{len(cases)}] этажей, сид, комнат {case}", end=" ", flush=True)
                details = {}
                for name, (entry, bodies) in functions.items():
                    for face, lines in [("", entry), *bodies.items()]:
                        syntax = parse(lines)
                        if syntax:
                            path = f"{name}_{face}" if face else name
                            errors.append(f"{path}: {syntax}")
                    try:
                        info = details[name] = inspect_function(entry, args.y, bodies, name)
                        errors.extend(f"{name}: {e}" for e in info["errors"])
                    except (ValueError, KeyError, IndexError, StopIteration) as exc:
                        errors.append(f"{name}: {exc!r}")
                error = " | ".join(errors)
                with db:
                    db.execute("INSERT INTO checks VALUES (?,?,?,?,?,?,?)",
                               (run, *case, actual, error, json.dumps(details, ensure_ascii=False)))
                failed += bool(errors)
                print(error or "OK", flush=True)
    finally:
        db.close()
    print(f"Проверено {len(cases)}, ошибок {failed}")
    return int(bool(failed))


if __name__ == "__main__":
    raise SystemExit(main())
