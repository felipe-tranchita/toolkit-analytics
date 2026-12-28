#!/usr/bin/env python3
"""CLI determinista de analytics-toolkit. Uso: tk.py <comando> [--case carpeta]."""
import argparse
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tkit import case as cases  # noqa: E402
from tkit import data, intake, package, render, review, routes, sql, stats  # noqa: E402

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(PLUGIN, "examples")
TEMPLATES = os.path.join(PLUGIN, "templates")
EXAMPLE_INPUTS = ["caso.json", "brief.md", "metricas.json", "limpieza.json", "analisis.json", "consultas"]
DEMO_PERSON = "Demostración"


def mark_workspace(folder):
    path = os.path.join(folder, cases.MARKER)
    if not os.path.exists(path):
        cases.write_text(path, "Carpeta de trabajo de analytics-toolkit\n")


def init_case(path, example=None, with_findings=False, route=None):
    if example and route:
        raise cases.GateError("El ejemplo ya trae su ruta: usa --example o --route, no ambos")
    if any(os.path.exists(os.path.join(path, name)) for name in ("caso.json", "brief.md")):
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
    else:
        intake.scaffold(path, route)
        for name in routes.documents(cases.case_routes(path)):
            shutil.copyfile(os.path.join(TEMPLATES, name), os.path.join(path, name))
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


def run_intake(path, rewrite=False):
    missing, assumptions = intake.check(path)
    for label in missing:
        print("Falta: " + label)
    for text in assumptions:
        print("Supuesto por confirmar: " + text)
    if missing:
        return 1
    if rewrite or not os.path.exists(os.path.join(path, "brief.md")):
        intake.write_brief(path)
        print("Brief escrito en brief.md")
    print("Entrevista completa")
    return 0


def doctor(folder):
    if sys.version_info < (3, 8):
        raise cases.GateError("Se necesita Python 3.8 o superior")
    print("Python {}.{}.{}: OK".format(*sys.version_info[:3]))
    import sqlite3
    print("SQLite {}: OK".format(sqlite3.sqlite_version))
    mark_workspace(folder)
    os.makedirs(os.path.join(folder, "casos"), exist_ok=True)
    print("Carpeta de trabajo: " + os.path.abspath(os.path.join(folder, "casos")))
    exposed = package.missing_ignores(folder)
    if exposed:
        print("AVISO: git no ignora {}. Con permiso de la persona, ejecuta 'protect --dir'".format(", ".join(exposed)))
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
    for command in ("doctor", "protect"):
        sub.add_parser(command).add_argument("--dir", default=".")
    for command in ("init", "intake", "status", "profile", "clean", "metrics", "query", "stats", "review", "render"):
        item = sub.add_parser(command)
        item.add_argument("--case", required=True)
        if command == "init":
            item.add_argument("--example")
            item.add_argument("--with-findings", action="store_true")
            item.add_argument("--route", action="append", choices=list(routes.ROUTES), help="repetible para casos con varios roles")
        if command == "intake":
            item.add_argument("--rewrite-brief", action="store_true")
        if command == "query":
            item.add_argument("--rows", type=int, default=12, help="filas por consulta en pantalla")
    for command in ("approve", "reject"):
        item = sub.add_parser(command)
        item.add_argument("--case", required=True)
        item.add_argument("--gate", required=True)
        item.add_argument("--by", required=True)
        item.add_argument("--note", default="")
    item = sub.add_parser("package")
    for option in ("--case", "--project", "--name"):
        item.add_argument(option, required=True)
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
            init_case(args.case, args.example, args.with_findings, args.route)
            print("Caso creado en " + args.case)
        elif args.command == "protect":
            added = package.protect(args.dir)
            print("Agregado a .gitignore: " + ", ".join(added) if added else "El .gitignore ya protege las carpetas")
        elif args.command == "intake":
            return run_intake(args.case, args.rewrite_brief)
        elif args.command == "package":
            print("Paquete: " + os.path.abspath(package.package(args.case, args.project, args.name)))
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
                for row in rows[:args.rows]:
                    print(" | ".join("{:.4f}".format(v) if isinstance(v, float) else str(v) for v in row))
                if len(rows) > args.rows:
                    print("... {} filas más en resultados/{}.json".format(len(rows) - args.rows, name))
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
