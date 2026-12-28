"""Entrevista previa: campos obligatorios de caso.json y brief generado."""
import os
import unicodedata

from .case import CASE_FILE, GateError, read_json, write_json, write_text
from .routes import DEFAULT, FORMATS, ROUTES

FIELDS = [
    ("decision", "Decisión que se tomará"),
    ("decide", "Quién toma la decisión"),
    ("pregunta", "Pregunta de negocio"),
    ("audiencia", "Audiencia"),
    ("formatos", "Formatos de entrega"),
    ("periodo", "Periodo"),
    ("poblacion", "Población y exclusiones"),
    ("fuentes", "Fuentes"),
    ("permisos", "Permisos de uso de los datos"),
    ("sensibilidad", "Sensibilidad de los datos"),
    ("criterio_exito", "Criterio de éxito"),
    ("fecha", "Fecha de entrega"),
]
NOT_AN_ANSWER = {"", "?", "-", "tbd", "pendiente", "por definir", "n/a", "na"}


def _plain(value):
    if isinstance(value, list):
        value = ", ".join(str(v) for v in value)
    text = unicodedata.normalize("NFKD", str("" if value is None else value))
    return "".join(c for c in text if not unicodedata.combining(c)).strip().strip(".").lower()


def scaffold(path, routes=None):
    write_json(os.path.join(path, CASE_FILE),
               {"rutas": list(routes or DEFAULT), "entrevista": {key: "" for key, _ in FIELDS}})


def check(path):
    """Devuelve (campos sin responder, supuestos por «no lo sé»)."""
    data = read_json(os.path.join(path, CASE_FILE))
    routes, answers = data.get("rutas"), data.get("entrevista")
    if not isinstance(routes, list) or not routes or [r for r in routes if r not in ROUTES]:
        raise GateError("caso.json necesita 'rutas' con una o más de: " + ", ".join(ROUTES))
    if not isinstance(answers, dict):
        raise GateError("caso.json necesita el bloque 'entrevista'")
    missing, assumptions = [], []
    formats = answers.get("formatos")
    if isinstance(formats, list) and [f for f in formats if f not in FORMATS] or (
            isinstance(formats, str) and _plain(formats) not in NOT_AN_ANSWER and not _plain(formats).startswith("no lo se")):
        raise GateError("'formatos' es una lista con: {}; o «No lo sé»".format(", ".join(FORMATS)))
    for key, label in FIELDS:
        plain = _plain(answers.get(key))
        if plain in NOT_AN_ANSWER:
            missing.append(label)
        elif plain.startswith("no lo se"):
            assumptions.append("{}: {}".format(label, answers[key]))
    return missing, assumptions


def write_brief(path):
    data = read_json(os.path.join(path, CASE_FILE))
    missing, assumptions = check(path)
    if missing:
        raise GateError("Entrevista incompleta. Falta: " + "; ".join(missing))
    lines = ["# Brief", "", "**Rol:** " + ", ".join(ROUTES[r]["rol"] for r in data["rutas"]), ""]
    for key, label in FIELDS:
        value = data["entrevista"][key]
        lines += ["**{}:** {}".format(label, "; ".join(map(str, value)) if isinstance(value, list) else value), ""]
    lines += ["## Supuestos por confirmar", ""] + (["- " + a for a in assumptions] or ["- Ninguno"])
    write_text(os.path.join(path, "brief.md"), "\n".join(lines) + "\n")
