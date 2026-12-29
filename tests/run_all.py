#!/usr/bin/env python3
"""Corre todas las pruebas repartidas entre varios procesos. Uso: python3 tests/run_all.py"""
import concurrent.futures
import io
import os
import sys
import unittest

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def units():
    names = []
    for module in sorted(n[:-3] for n in os.listdir(HERE) if n.startswith("test_") and n.endswith(".py")):
        for suite in unittest.defaultTestLoader.loadTestsFromName(module):
            for test in suite:
                shared = "setUpClass" in {k for c in type(test).__mro__[:-1] if c is not unittest.TestCase for k in vars(c)}
                names.append(".".join(test.id().split(".")[:2]) if shared else test.id())
    return sorted(set(names))


def run(name):
    out = io.StringIO()
    result = unittest.TextTestRunner(stream=out).run(unittest.defaultTestLoader.loadTestsFromName(name))
    return name, result.testsRun, result.wasSuccessful(), out.getvalue()


def main():
    total, failed = 0, []
    with concurrent.futures.ProcessPoolExecutor(max(2, (os.cpu_count() or 2) - 2)) as pool:
        for name, count, passed, output in pool.map(run, units()):
            total += count
            if not passed:
                failed.append(name)
                print("== {}\n{}".format(name, output))
    print("{} pruebas. {}".format(total, "Fallan: " + ", ".join(failed) if failed else "Todas pasan"))
    return 1 if failed else 0


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    sys.exit(main())
