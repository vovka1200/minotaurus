"""Параллельный запуск unittest из корня проекта."""

import argparse
from concurrent.futures import ProcessPoolExecutor, as_completed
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


def run_case(name):
    # Объекты subTest могут содержать несериализуемые данные.
    output = StringIO()
    suite = unittest.defaultTestLoader.loadTestsFromName(name)
    result = unittest.TextTestRunner(stream=output, verbosity=0).run(suite)
    return result.testsRun, len(result.skipped), "" if result.wasSuccessful() else output.getvalue()


def run_parallel(suite, jobs):
    start = time.monotonic()
    total = skipped = failed = 0
    with ProcessPoolExecutor(max_workers=jobs) as pool:
        futures = [pool.submit(run_case, name) for name in test_ids(suite)]
        for future in as_completed(futures):
            count, skips, report = future.result()
            total += count
            skipped += skips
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
        return not unittest.TextTestRunner().run(suite).wasSuccessful()
    return run_parallel(suite, jobs)


if __name__ == "__main__":
    raise SystemExit(main())
