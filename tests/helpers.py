"""Utilidades comunes de las pruebas."""
import contextlib
import io
import os
import shutil
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PLUGIN = os.path.join(ROOT, "plugins", "analytics-toolkit")
sys.path[:0] = [os.path.join(PLUGIN, "scripts"), os.path.join(PLUGIN, "hooks")]

import tk  # noqa: E402
from tkit import case as cases  # noqa: E402


def quiet(function, *args, **kwargs):
    with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
        return function(*args, **kwargs)


def edit_json(path, change):
    value = cases.read_json(path)
    change(value)
    cases.write_json(path, value)


def solve(folder, example):
    path = os.path.join(folder, "casos", example)
    tk.init_case(path, example, with_results=True)
    tk.run_all(path, "Prueba", simulated=False)
    return path


class Solved(unittest.TestCase):
    """Un caso de ejemplo resuelto, copiado para cada prueba."""
    example = "growth-funnel"

    @classmethod
    def setUpClass(cls):
        cls.base = tempfile.mkdtemp()
        cls.solved = solve(cls.base, cls.example)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(cls.base)

    def setUp(self):
        self.work = tempfile.mkdtemp()
        self.case = os.path.join(self.work, "caso")
        shutil.copytree(self.solved, self.case)
        self.addCleanup(shutil.rmtree, self.work)

    def path(self, *parts):
        return os.path.join(self.case, *parts)

    def text(self, *parts):
        with open(self.path(*parts), encoding="utf-8") as handle:
            return handle.read()
