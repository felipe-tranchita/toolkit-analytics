"""Cifras trazables: marcadores {nombre} ligados a una celda de resultados/, y detección de cifras a mano."""
import os
import re

from .case import GateError, read_json
from .sql import load_result

PLACEHOLDER = re.compile(r"\{([a-zA-Z0-9_]+)\}")
# En documentos Markdown: {resultado:id.columna|formato}
INLINE = re.compile(r"\{([a-z0-9_]+):([^{}|]+)\.([a-z0-9_]+)\|([a-z_]+)\}")
# Lo único numérico que puede escribirse a mano: años, fechas ISO, trimestres, semestres y compuertas.
ALLOWED_DIGITS = re.compile(r"\b(20\d\d(-\d\d){0,2}|[QHTSG][1-4])\b")
FORMATS = {
    "int": lambda v: "{:,.0f}".format(v).replace(",", "."),
    "num": lambda v: "{:.1f}".format(v).replace(".", ","),
    "dec": lambda v: "{:.2f}".format(v).replace(".", ","),
    "pct": lambda v: "{:.1f} %".format(v * 100).replace(".", ","),
    "pp": lambda v: "{:.1f} pp".format(v * 100).replace(".", ","),
    "usd": lambda v: ("-" if v < 0 else "") + "US$ " + "{:,.0f}".format(abs(v)).replace(",", "."),
    "months": lambda v: "{:.1f} meses".format(v).replace(".", ","),
    "minutes": lambda v: "{:.1f} min".format(v).replace(".", ","),
    "ratio": lambda v: "{:.1f}×".format(v).replace(".", ","),
    "pvalue": lambda v: "p < 0,001" if v < 0.001 else "p = {:.3f}".format(v).replace(".", ","),
    "text": str,
}


def fmt(value, kind):
    if kind not in FORMATS:
        raise GateError("Formato desconocido: {}. Usa: {}".format(kind, ", ".join(FORMATS)))
    if value is None:
        return "s/d"
    try:
        return FORMATS[kind](value)
    except (TypeError, ValueError):
        raise GateError("El valor {!r} no admite el formato '{}'".format(value, kind))


def cell(case, spec):
    """Una sola celda: {query, column, where} o {param}."""
    if "param" in spec:
        return read_json(os.path.join(case, "metricas.json"))["parametros"][spec["param"]]
    matches = [r for r in load_result(case, spec["query"]) if all(r.get(k) == v for k, v in spec.get("where", {}).items())]
    if len(matches) != 1 or spec["column"] not in matches[0]:
        raise GateError("La evidencia debe señalar exactamente una celda: {}".format(spec))
    return matches[0][spec["column"]]


def resolve(case, text, evidence):
    def replace(match):
        name = match.group(1)
        if name not in evidence:
            raise GateError("Marcador sin evidencia: {" + name + "}")
        return fmt(cell(case, evidence[name]), evidence[name].get("format", "text"))
    return PLACEHOLDER.sub(replace, text)


def resolve_inline(case, text):
    """Sustituye {resultado:id.columna|formato} en documentos."""
    def replace(match):
        query, key, column, kind = match.groups()
        return fmt(cell(case, {"query": query, "where": {"id": key}, "column": column}), kind)
    return INLINE.sub(replace, text)


def loose_digits(text):
    return re.findall(r"\d[\d.,]*", ALLOWED_DIGITS.sub("", PLACEHOLDER.sub("", INLINE.sub("", text))))


def analyses_used(evidence):
    """Ids de análisis estadísticos que respaldan un texto."""
    used = {s["where"]["id"] for s in evidence.values() if s.get("query") == "estadistica" and "id" in s.get("where", {})}
    return used | {s["query"][len("detalle_"):] for s in evidence.values() if str(s.get("query", "")).startswith("detalle_")}
