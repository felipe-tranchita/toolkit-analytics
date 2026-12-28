"""Paquete final en entregas/<proyecto>/<fecha>_<nombre>/ y protección del .gitignore."""
import datetime
import glob
import os
import re
import shutil
import unicodedata

from . import intake
from .case import MARKER, GateError, case_routes, read_json, require, status, write_text
from .routes import ORDER, documents

PRIVATE_FOLDERS = ["casos/", "entregas/", "referencias/"]


def slug(text):
    plain = unicodedata.normalize("NFKD", text).encode("ascii", "ignore").decode("ascii").lower()
    value = re.sub(r"[^a-z0-9]+", "-", plain).strip("-")
    if not value:
        raise GateError("Nombre no válido: " + repr(text))
    return value


def workspace(path):
    current = os.path.abspath(path)
    while not os.path.exists(os.path.join(current, MARKER)):
        parent = os.path.dirname(current)
        if parent == current:
            raise GateError("No encuentro la carpeta de trabajo: ejecuta primero 'doctor'")
        current = parent
    return current


def package(case, project, name):
    require(case, "G1", "G2", "G3")
    root = os.path.join(case, "entregables")
    files = [(p, os.path.relpath(p, root)) for p in sorted(glob.glob(os.path.join(root, "**"), recursive=True))
             if os.path.isfile(p)]
    files += [(os.path.join(case, d), d) for d in documents(case_routes(case))]
    if not files:
        raise GateError("No hay entregables: genera el tablero o el documento antes de empaquetar")
    folder = "{}_{}".format(datetime.date.today().isoformat(), slug(name))
    base = os.path.join(workspace(case), "entregas", slug(project), folder)
    target, version = base, 1
    while os.path.exists(target):
        version += 1
        target = "{}_v{}".format(base, version)
    for origin, relative in files:
        destination = os.path.join(target, relative)
        os.makedirs(os.path.dirname(destination), exist_ok=True)
        shutil.copyfile(origin, destination)
    gates = status(case)
    answers = read_json(os.path.join(case, "caso.json"))["entrevista"]
    sources = answers["fuentes"]
    lines = ["# Ficha de entrega: " + name, "", "- Proyecto: " + project, "- Versión: {}".format(version),
             "- Caso: " + os.path.basename(os.path.abspath(case)), "- Pregunta: " + str(answers["pregunta"]),
             "- Fuentes: " + ("; ".join(map(str, sources)) if isinstance(sources, list) else str(sources)),
             "", "## Archivos", ""] + ["- " + relative for _, relative in files]
    lines += ["", "## Aprobaciones", "", "| Compuerta | Estado | Persona | Fecha | Huella |", "|---|---|---|---|---|"]
    for gate in ORDER:
        info = gates[gate]
        state = info["state"] + (" (SIMULADA)" if info.get("simulated") else "")
        lines.append("| {} {} | {} | {} | {} | {} |".format(gate, info["label"], state, info.get("by", "-"),
                                                          info.get("at", "-"), info.get("hash", "-")))
    lines += ["", "## Supuestos por confirmar", ""] + (["- " + a for a in intake.check(case)[1]] or ["- Ninguno"])
    if gates["G4"]["state"] != "aprobada":
        lines += ["", "**Uso interno.** Enviar o publicar este paquete requiere aprobar G4."]
    write_text(os.path.join(target, "ficha.md"), "\n".join(lines) + "\n")
    return target


def missing_ignores(folder):
    path = os.path.join(folder, ".gitignore")
    present = set()
    if os.path.exists(path):
        with open(path, encoding="utf-8") as handle:
            present = {line.strip().strip("/") for line in handle if not line.startswith("#")}
    return [entry for entry in PRIVATE_FOLDERS if entry.strip("/") not in present]


def protect(folder):
    """Agrega las carpetas privadas al .gitignore sin tocar lo que ya tenga."""
    missing = missing_ignores(folder)
    if missing:
        path, current = os.path.join(folder, ".gitignore"), ""
        if os.path.exists(path):
            with open(path, encoding="utf-8") as handle:
                current = handle.read()
        if current and not current.endswith("\n"):
            current += "\n"
        write_text(path, current + "# analytics-toolkit: datos y entregas privadas\n" + "\n".join(missing) + "\n")
    return missing
