"""Параллельный запуск unittest из корня проекта."""

import argparse
from concurrent.futures import FIRST_COMPLETED, ProcessPoolExecutor, wait
from io import StringIO
from pathlib import Path
import sys
import time
import unittest

if not __package__:
    sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from minotaurus import _maze_worker_count


def test_ids(suite):
    for test in suite:
        if isinstance(test, unittest.TestSuite):
            yield from test_ids(test)
        else:
            yield test.id()


def progress(done, size, name, elapsed, status):
    print(f"[{done}/{size}] {status} {elapsed:.2f} с  {name}", file=sys.stderr, flush=True)


def status_of(result):
    if not result.wasSuccessful():
        return "ОШИБКА"
    return "ПРОПУСК" if result.skipped else "OK"


def run_serial(suite):
    # Сохраняем общие setUpClass и setUpModule при последовательном запуске.
    size = suite.countTestCases()

    class TimedResult(unittest.TextTestResult):
        def startTest(self, test):
            super().startTest(test)
            self.started = time.monotonic()
            self.previous = (len(self.failures), len(self.errors), len(self.unexpectedSuccesses))
            self.skips = len(self.skipped)
            progress(self.testsRun - 1, size, test.id(), 0, "СТАРТ")

        def stopTest(self, test):
            current = (len(self.failures), len(self.errors), len(self.unexpectedSuccesses))
            status = "ОШИБКА" if current != self.previous else (
                "ПРОПУСК" if len(self.skipped) > self.skips else "OK")
            progress(self.testsRun, size, test.id(), time.monotonic() - self.started, status)
            super().stopTest(test)

    return not unittest.TextTestRunner(resultclass=TimedResult, verbosity=0).run(suite).wasSuccessful()


def run_case(name):
    # Объекты subTest могут содержать несериализуемые данные.
    output = StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromName(name)
    started = time.monotonic()
    result = unittest.TextTestRunner(stream=output, verbosity=0).run(suite)
    elapsed = time.monotonic() - started
    report = "" if result.wasSuccessful() else output.getvalue()
    return result.testsRun, len(result.skipped), elapsed, status_of(result), report


def run_parallel(suite, jobs):
    start = time.monotonic()
    size = suite.countTestCases()
    total = skipped = failed = 0
    names = test_ids(suite)
    active = {}
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        while True:
            # В очереди только текущие тесты, по одному на процесс.
            while len(active) < jobs:
                name = next(names, None)
                if name is None:
                    break
                active[pool.submit(run_case, name)] = (name, time.monotonic())
            if not active:
                break
            done, _ = wait(active, timeout=10, return_when=FIRST_COMPLETED)
            if not done:
                now = time.monotonic()
                for name, submitted in active.values():
                    progress(total, size, name, now - submitted, "ВЫПОЛНЯЕТСЯ")
            for future in done:
                name, _ = active.pop(future)
                count, skips, elapsed, status, report = future.result()
                total += count
                skipped += skips
                progress(total, size, name, elapsed, status)
                if report:
                    failed += 1
                    print(report, file=sys.stderr)
    print(f"Тестов: {total}, пропущено: {skipped}, с ошибками: {failed}. "
          f"Процессов: {jobs}, время: {time.monotonic() - start:.2f} с.", file=sys.stderr)
    return failed > 0


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("-j", "--jobs", type=int, default=_maze_worker_count(),
                        help="число процессов (по умолчанию число доступных ядер минус одно)")
    parser.add_argument("names", nargs="*", help="модули, классы или методы unittest")
    args = parser.parse_args()
    if args.jobs < 1:
        parser.error("число процессов должно быть положительным")

    loader = unittest.defaultTestLoader
    suite = loader.loadTestsFromNames(args.names) if args.names else loader.discover("tests", top_level_dir=".")
    jobs = min(args.jobs, suite.countTestCases())
    if jobs <= 1 or loader.errors:
        return run_serial(suite)
    return run_parallel(suite, jobs)


if __name__ == "__main__":
    raise SystemExit(main())
