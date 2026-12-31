"""Собирает готовые датапаки из встроенных планов Example для текущего релиза."""
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

import minotaurus as maze


def build_demo(source: Path, target: Path) -> None:
    _, plan = maze._single_plan(source)
    with TemporaryDirectory() as folder:
        root = Path(folder)
        paths = maze.write_datapack(
            root, seed=plan.seed, rooms_count=maze.plan_count(plan.floors),
            floors=len(plan.floors), room_plan=plan.floors, structure=plan.structure,
            flag_color=plan.color, wall=plan.wall, floor=plan.floor_block,
            wood=plan.wood, stairs=plan.stairs, interior=True, monsters=True,
            difficulty="normal", roof_exit=True, fill_under=1,
        )
        files = {path.relative_to(root).as_posix(): path.read_bytes() for path in paths}
        maze._export_datapack_zip(target, files)


def main():
    sources = sorted((maze.PROJECT_DIR / "assets/plans").glob("Example*.json"))
    if not sources:
        raise SystemExit("В assets/plans нет планов Example*.json")
    output = maze.PROJECT_DIR / "dist/demos"
    output.mkdir(parents=True, exist_ok=True)
    for source in sources:
        target = output / f"Minotaurus-{source.stem}.zip"
        build_demo(source, target)
        print(f"Minotaurus {maze.VERSION} — {target.name}")


if __name__ == "__main__":
    main()
