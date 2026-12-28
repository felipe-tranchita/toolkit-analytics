#!/usr/bin/env python3
"""Regenera examples/ (salidas resueltas para leer en GitHub). Uso: python3 tests/build_examples.py"""
import os
import re
import shutil
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from helpers import PLUGIN  # noqa: E402
import tk  # noqa: E402
from tkit import case as cases  # noqa: E402

TARGET = os.path.join(os.path.dirname(HERE), "examples")
KEEP = (".html", ".md", ".sql", ".svg")
STAMP = re.compile(r"\d{4}-\d\d-\d\d \d\d:\d\d")


def outputs(name):
    """{ruta relativa: texto} de un ejemplo resuelto, sin la hora de ejecución."""
    with tempfile.TemporaryDirectory() as folder:
        case = os.path.join(folder, "casos", name)
        tk.init_case(case, name, with_results=True)
        tk.run_all(case, tk.DEMO_PERSON, True)
        files = [f for f in cases.find(case, "entregables/**") if f.endswith(KEEP)] + ["revision.md"]
        return {f.replace("entregables/", ""): STAMP.sub("(fecha de ejecución)", cases.read_text(os.path.join(case, f))) for f in files}


def main():
    for name in tk.example_names():
        shutil.rmtree(os.path.join(TARGET, name), ignore_errors=True)
        for file, text in outputs(name).items():
            cases.write_text(os.path.join(TARGET, name, file), text)
        print(name)


if __name__ == "__main__":
    main()
