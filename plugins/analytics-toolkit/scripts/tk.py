#!/usr/bin/env python3
"""CLI determinista de analytics-toolkit. Uso: tk.py <comando> [--case carpeta]."""
import argparse
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tkit import case as cases  # noqa: E402
from tkit import data, render, review, sql, stats  # noqa: E402

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(PLUGIN, "examples")
EXAMPLE_INPUTS = ["brief.md", "metricas.json", "limpieza.json", "analisis.json", "consultas"]
DEMO_PERSON = "Demostración"


def mark_workspace(folder):
    path = os.path.join(folder, cases.MARKER)
    if not os.path.exists(path):
        cases.write_text(path, "Carpeta de trabajo de analytics-toolkit\n")


def init_case(path, example=None, with_findings=False):
    if os.path.exists(os.path.join(path, "brief.md")):
        raise cases.GateError("El caso ya existe: " + path + " (usa otra carpeta)")
    for folder in ("datos/raw", "consultas", "entregables"):
        os.makedirs(os.path.join(path, folder), exist_ok=True)
    if example:
        source = os.path.join(EXAMPLES, example)
        if not os.path.isdir(source):
            raise cases.GateError("Ejemplo desconocido: " + example)
        for item in EXAMPLE_INPUTS + (["hallazgos.json"] if with_findings else []):
            origin, target = os.path.join(source, item), os.path.join(path, item)
            if os.path.isdir(origin):
                shutil.copytree(origin, target, dirs_exist_ok=True)
            else:
                shutil.copyfile(origin, target)
        data.generate(os.path.join(path, "datos", "raw"))
    parent = os.path.dirname(os.path.abspath(path))
    mark_workspace(os.path.dirname(parent) if os.path.basename(parent) == "casos" else parent)


def metrics_doc(path):
    metrics = cases.read_json(os.path.join(path, "metricas.json"))
    lines = ["# Diccionario de métricas", "", metrics.get("dataset_note", ""), "",
             "| métrica | definición | fórmula | grano | dueño |", "|---|---|---|---|---|"]
    lines += ["| {nombre} | {definicion} | `{formula}` | {grano} | {dueno} |".format(**m) for m in metrics["metricas"]]
    lines += ["", "## Parámetros", ""] + ["- {}: {}".format(k, v) for k, v in metrics.get("parametros", {}).items()]
    text = "\n".join(lines) + "\n"
    cases.write_text(os.path.join(path, "metricas.md"), text)
    return text


def run_all(path, person, simulated):
    """Recorre el flujo con aprobaciones dadas. Solo para el diagnóstico y las pruebas."""
    cases.decide(path, "G1", person, simulated=simulated)
    data.profile(path)
    cases.decide(path, "G2", person, simulated=simulated)
    data.clean(path)
    sql.run_queries(path)
    stats.run_analyses(path)
    report = review.review(path)
    if report["veredicto"] != "aprobado":
        raise cases.GateError("La revisión del ejemplo falló: " + json.dumps(report, ensure_ascii=False))
    cases.decide(path, "G3", person, simulated=simulated)
    return render.render(path)


def doctor(folder):
    if sys.version_info < (3, 8):
        raise cases.GateError("Se necesita Python 3.8 o superior")
    print("Python {}.{}.{}: OK".format(*sys.version_info[:3]))
    import sqlite3
    print("SQLite {}: OK".format(sqlite3.sqlite_version))
    mark_workspace(folder)
    os.makedirs(os.path.join(folder, "casos"), exist_ok=True)
    print("Carpeta de trabajo: " + os.path.abspath(os.path.join(folder, "casos")))
    example = os.path.join(folder, "casos", "_ejemplo")
    if os.path.exists(example):
        if not os.path.exists(os.path.join(example, "entregables", "tablero.html")):
            raise cases.GateError("casos/_ejemplo está incompleto; bórralo y repite 'doctor'")
        print("Caso de ejemplo ya generado: " + os.path.join(example, "entregables", "tablero.html"))
        return
    init_case(example, "growth-funnel", with_findings=True)
    print("Tablero de ejemplo (aprobaciones simuladas): " + os.path.abspath(run_all(example, DEMO_PERSON, True)))


def build_parser():
    parser = argparse.ArgumentParser(prog="tk.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    sub.add_parser("doctor").add_argument("--dir", default=".")
    for command in ("init", "status", "profile", "clean", "metrics", "query", "stats", "review", "render"):
        item = sub.add_parser(command)
        item.add_argument("--case", required=True)
        if command == "init":
            item.add_argument("--example")
            item.add_argument("--with-findings", action="store_true")
    for command in ("approve", "reject"):
        item = sub.add_parser(command)
        item.add_argument("--case", required=True)
        item.add_argument("--gate", required=True)
        item.add_argument("--by", required=True)
        item.add_argument("--note", default="")
    item = sub.add_parser("add-findings")
    item.add_argument("--case", required=True)
    item.add_argument("--example", required=True)
    return parser


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        if args.command == "doctor":
            doctor(args.dir)
        elif args.command == "init":
            init_case(args.case, args.example, args.with_findings)
            print("Caso creado en " + args.case)
        elif args.command == "add-findings":
            shutil.copyfile(os.path.join(EXAMPLES, args.example, "hallazgos.json"), os.path.join(args.case, "hallazgos.json"))
            print("Borrador de hallazgos del ejemplo copiado")
        elif args.command == "status":
            for gate, info in cases.status(args.case).items():
                print("{} {}: {}{}".format(gate, info["label"], info["state"],
                                           " por {} ({})".format(info["by"], info["at"]) if info.get("by") else ""))
        elif args.command == "profile":
            print(data.profile(args.case))
        elif args.command == "clean":
            cases.require(args.case, "G1", "G2")
            print(data.clean(args.case))
        elif args.command == "metrics":
            print(metrics_doc(args.case))
        elif args.command == "query":
            for name, columns, rows in sql.run_queries(args.case):
                print("\n== {} ==\n{}".format(name, " | ".join(columns)))
                for row in rows[:60]:
                    print(" | ".join("{:.4f}".format(v) if isinstance(v, float) else str(v) for v in row))
        elif args.command == "stats":
            print(json.dumps(stats.run_analyses(args.case), ensure_ascii=False, indent=2))
        elif args.command == "review":
            report = review.review(args.case)
            with open(os.path.join(args.case, "revision.md"), encoding="utf-8") as handle:
                print(handle.read())
            return 0 if report["veredicto"] == "aprobado" else 1
        elif args.command == "render":
            print("Tablero: " + os.path.abspath(render.render(args.case)))
        else:
            record = cases.decide(args.case, args.gate, args.by, args.note, approve=args.command == "approve")
            print("{} {} por {} (huella {})".format(args.gate.upper(), record["decision"], record["by"], record["hash"]))
    except cases.GateError as error:
        print("ERROR: " + str(error), file=sys.stderr)
        return 2
    return 0


if __name__ == "__main__":
    sys.exit(main())
