#!/usr/bin/env python3
"""CLI determinista de analytics-toolkit. Uso: tk.py <comando> [--case carpeta]. 'next' dice qué sigue."""
import argparse
import json
import os
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from tkit import case as cases  # noqa: E402
from tkit import connect, data, flow, intake, package, plan, private, render, review, routes, run, samples  # noqa: E402

PLUGIN = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXAMPLES = os.path.join(PLUGIN, "examples")
TEMPLATES = os.path.join(PLUGIN, "templates")
DEMO_PERSON = "Demostración"


def mark_workspace(folder):
    path = os.path.join(folder, cases.MARKER)
    if not os.path.exists(path):
        cases.write_text(path, "Carpeta de trabajo de analytics-toolkit\n")


def example_names():
    return sorted(n for n in os.listdir(EXAMPLES) if os.path.isdir(os.path.join(EXAMPLES, n)))


def copy_example(path, example, stage):
    """stage 'plan' copia lo que se aprueba en G1 y G2; 'resultado', los borradores de G3."""
    source = os.path.join(EXAMPLES, example)
    if example not in example_names():
        raise cases.GateError("Ejemplo desconocido: {}. Hay: {}".format(example, ", ".join(example_names())))
    chosen, formats = cases.case_routes(source), cases.case_formats(source)
    early = [p.lstrip("?") for g in ("G1", "G2") for p in routes.patterns(chosen, g, formats)]
    planned = {f for p in early for f in cases.find(source, p)}
    for name in cases.find(source, "**"):
        if (name in planned) == (stage == "plan"):
            os.makedirs(os.path.dirname(os.path.join(path, name)), exist_ok=True)
            shutil.copyfile(os.path.join(source, name), os.path.join(path, name))


def init_case(path, example=None, with_results=False, route=None):
    if example and route:
        raise cases.GateError("El ejemplo ya trae su ruta: usa --example o --route, no ambos")
    if any(os.path.exists(os.path.join(path, name)) for name in ("caso.json", "brief.md")):
        raise cases.GateError("El caso ya existe: " + path + " (usa otra carpeta)")
    if example and example not in example_names():
        raise cases.GateError("Ejemplo desconocido: {}. Hay: {}".format(example, ", ".join(example_names())))
    if os.path.isdir(path) and set(os.listdir(path)) - {".DS_Store"}:
        raise cases.GateError("La carpeta " + path + " ya tiene archivos: usa una nueva, por ejemplo casos/<nombre>")
    os.makedirs(os.path.join(path, "entregables"), exist_ok=True)
    private.shield(path)
    if example:
        copy_example(path, example, "plan")
        intake.write_brief(path)
        if with_results:
            copy_example(path, example, "resultado")
        if example in samples.GENERATORS:
            samples.GENERATORS[example](os.path.join(path, "datos", "raw"))
    else:
        intake.scaffold(path, route)
        chosen = cases.case_routes(path)
        for name in [t for r in chosen for t in routes.TEMPLATES.get(r, [])]:
            shutil.copyfile(os.path.join(TEMPLATES, name), os.path.join(path, name))
        if routes.uses_data(chosen):
            for folder in ("datos/raw", "consultas"):
                os.makedirs(os.path.join(path, folder), exist_ok=True)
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
    if routes.uses_data(cases.case_routes(path)):
        data.profile(path)
    cases.decide(path, "G2", person, simulated=simulated)
    run.execute(path)
    report = review.review(path)
    if report["veredicto"] != "aprobado":
        raise cases.GateError("La revisión del ejemplo falló: " + json.dumps(
            [c for c in report["controles"] if not c["ok"]], ensure_ascii=False))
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


def run_check(path):
    problems, (_, warnings) = plan.problems(path), plan.lint_case(path)
    for text in problems:
        print("Corregir: " + text)
    for text in warnings:
        print("Aviso: " + text)
    print("Plan con errores" if problems else "Plan listo para G2")
    return 1 if problems else 0


def print_results(results, limit):
    for name, result in results.items():
        print("\n== {} ==\n{}".format(name, " | ".join(result["columns"])))
        for row in result["rows"][:limit]:
            print(" | ".join("{:.4f}".format(v) if isinstance(v, float) else str(v) for v in row))
        if len(result["rows"]) > limit:
            print("... {} filas más en resultados/{}.json".format(len(result["rows"]) - limit, name))


def doctor(folder):
    if sys.version_info < (3, 8):
        raise cases.GateError("Se necesita Python 3.8 o superior")
    print("Python {}.{}.{}: OK".format(*sys.version_info[:3]))
    import sqlite3
    print("SQLite {}: OK".format(sqlite3.sqlite_version))
    mark_workspace(folder)
    private.shield_workspace(folder)
    print("Carpeta de trabajo: " + os.path.abspath(os.path.join(folder, "casos")))
    print(private.warning(folder, *private.FOLDERS) or "Datos y entregas: solo en este equipo, fuera de git")
    example = os.path.join(folder, "casos", "_ejemplo")
    board = os.path.join(example, "entregables", "tablero.html")
    if os.path.exists(example):
        if not os.path.exists(board):
            raise cases.GateError("casos/_ejemplo está incompleto; bórralo y repite 'doctor'")
        print("Caso de ejemplo ya generado: " + board)
        return
    init_case(example, "growth-funnel", with_results=True)
    run_all(example, DEMO_PERSON, True)
    print("Tablero de ejemplo (aprobaciones simuladas): " + os.path.abspath(board))


def build_parser():
    parser = argparse.ArgumentParser(prog="tk.py", description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)

    def add(name, about, *required):
        item = sub.add_parser(name, help=about)
        for option in required:
            item.add_argument(option, required=True)
        return item

    add("doctor", "revisa el equipo y genera el tablero de ejemplo").add_argument("--dir", default=".")
    item = add("init", "crea un caso", "--case")
    item.add_argument("--example", help="uno de: " + ", ".join(example_names()))
    item.add_argument("--with-results", action="store_true")
    item.add_argument("--route", action="append", choices=list(routes.ROUTES), help="repetible para casos con varios roles")
    add("intake", "valida la entrevista y escribe el brief", "--case").add_argument("--rewrite-brief", action="store_true")
    add("next", "dice el siguiente paso y quién lo hace", "--case")
    add("status", "estado de las compuertas", "--case")
    item = add("import", "copia una hoja de Excel a datos/raw como CSV", "--case", "--file")
    item.add_argument("--sheet", help="nombre de la hoja; sin él, solo lista las hojas")
    item.add_argument("--name", help="nombre de la tabla")
    add("extract", "muestra qué leería de una base; con --run lo copia a datos/raw", "--case").add_argument("--run", action="store_true")
    add("profile", "perfila los datos crudos", "--case")
    add("metrics", "genera el diccionario de métricas", "--case")
    add("check", "revisa el plan antes de G2", "--case")
    add("run", "ejecuta el plan aprobado", "--case").add_argument("--rows", type=int, default=12, help="filas por resultado en pantalla")
    add("draft", "copia los borradores de resultados de un ejemplo", "--case", "--example")
    add("review", "revisión automática antes de G3", "--case")
    add("render", "genera los formatos aprobados", "--case")
    for command in ("approve", "reject"):
        add(command, "registra la decisión de la persona", "--case", "--gate", "--by").add_argument("--note", default="")
    add("package", "arma la carpeta de entrega", "--case", "--project", "--name")
    return parser


def dispatch(args):
    name = args.command
    if name != "init" and os.path.exists(os.path.join(getattr(args, "case", ""), "caso.json")):
        private.shield(args.case)  # cubre casos creados con versiones anteriores
        if name in ("status", "package"):
            print(private.warning(args.case) or "Caso fuera de git: solo en este equipo")
    if name == "doctor":
        doctor(args.dir)
    elif name == "init":
        init_case(args.case, args.example, args.with_results, args.route)
        print("Caso creado en " + args.case)
    elif name == "intake":
        return run_intake(args.case, args.rewrite_brief)
    elif name == "next":
        print("Paso: {paso}\nResponsable: {responsable}\nAcción: {accion}".format(**flow.next_step(args.case)))
    elif name == "status":
        for gate, info in cases.status(args.case).items():
            print("{} {}: {}{}".format(gate, info["label"], info["state"],
                                       " por {} ({})".format(info["by"], info["at"]) if info.get("by") else ""))
    elif name == "import":
        from tkit import xlsx
        if args.sheet:
            print("Tabla creada: " + xlsx.import_sheet(args.case, args.file, args.sheet, args.name))
        else:
            for sheet, rows in xlsx.read_workbook(args.file).items():
                print("Hoja: {} ({} filas)".format(sheet, max(len(rows) - 1, 0)))
    elif name == "extract":
        print("\n".join(connect.extract(args.case, args.run)))
    elif name == "profile":
        print(data.profile(args.case))
    elif name == "metrics":
        print(metrics_doc(args.case))
    elif name == "check":
        return run_check(args.case)
    elif name == "run":
        print_results(run.execute(args.case), args.rows)
    elif name == "draft":
        copy_example(args.case, args.example, "resultado")
        print("Borradores del ejemplo copiados")
    elif name == "review":
        report = review.review(args.case)
        print(cases.read_text(os.path.join(args.case, "revision.md")))
        return 0 if report["veredicto"] == "aprobado" else 1
    elif name == "render":
        for path in render.render(args.case):
            print("Entregable: " + os.path.abspath(path))
    elif name == "package":
        print("Paquete: " + os.path.abspath(package.package(args.case, args.project, args.name)))
    else:
        record = cases.decide(args.case, args.gate, args.by, args.note, approve=name == "approve")
        print("{} {} por {} (huella {})".format(args.gate.upper(), record["decision"], record["by"], record["hash"]))
    return 0


def main(argv=None):
    try:
        return dispatch(build_parser().parse_args(argv))
    except cases.GateError as error:
        print("ERROR: " + str(error), file=sys.stderr)
        return 2


if __name__ == "__main__":
    for stream in (sys.stdout, sys.stderr):  # en Windows la salida no es UTF-8 por defecto
        stream.reconfigure(encoding="utf-8")
    sys.exit(main())
