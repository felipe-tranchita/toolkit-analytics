"""Revisión determinista antes de G3. Lo que exige criterio lo revisa el agent reviewer."""
import os
import re

from .case import GateError, case_formats, case_routes, find, read_json, read_text, require, review_fingerprint, unfinished, write_json, write_text
from .evidence import analyses_used, loose_digits, resolve, resolve_inline
from .plan import lint_case
from .routes import STORY_FORMATS, is_quantitative, uses_data
from .run import drift
from .sql import load_result

REQUIRED_SECTIONS = ("Evidencia", "Supuestos", "Limitaciones")
METRIC_FIELDS = ("id", "nombre", "definicion", "formula", "grano", "unidad", "dueno", "columns")


def _optional(case, name):
    try:
        return load_result(case, name)
    except GateError:
        return []


class Report:
    def __init__(self):
        self.checks, self.warnings = [], []

    def check(self, name, found):
        self.checks.append({"control": name, "ok": not found, "detalle": list(found)[:10]})


def _metrics(case, report):
    metrics = read_json(os.path.join(case, "metricas.json"))
    report.check("Cada métrica tiene definición completa",
                 ["{}: falta {}".format(m.get("id"), k) for m in metrics["metricas"] for k in METRIC_FIELDS if not m.get(k)])
    columns = [c for m in metrics["metricas"] for c in m.get("columns", [])]
    report.check("Una sola definición por cifra", sorted({"'{}' está en más de una métrica".format(c) for c in columns if columns.count(c) > 1}))
    defined, undefined, ranges = set(columns) | set(metrics.get("dimensiones", [])), set(), []
    for path in find(case, "consultas/*.sql"):
        name = os.path.splitext(os.path.basename(path))[0]
        for row in _optional(case, name):
            undefined |= {"{}: columna '{}' sin definición".format(name, c) for c in row if c not in defined}
            ranges += ["{}: {}={} fuera de 0 a 1".format(name, c, v) for c, v in row.items() if isinstance(v, (int, float))
                       and (c.endswith("_rate") or c.startswith("retention")) and not 0 <= v <= 1]
    report.check("Ninguna cifra sin métrica definida", sorted(undefined))
    report.check("Tasas dentro de rango", ranges)


def _texts(findings):
    """(etiqueta, texto, evidencia) de todo lo que se va a leer."""
    yield "titulo", findings.get("titulo", ""), findings.get("evidencia", {})
    yield "resumen", findings.get("resumen", ""), findings.get("evidencia", {})
    for item in findings.get("hallazgos", []):
        yield item.get("id", "?"), " ".join(str(item.get(k, "")) for k in ("titulo", "texto", "limitacion")), item.get("evidencia", {})
    for number, item in enumerate(findings.get("recomendaciones", []), 1):
        yield "recomendación {}".format(number), item.get("texto", ""), item.get("evidencia", {})
    for text in findings.get("supuestos", []) + findings.get("limitaciones", []):
        yield "supuesto o limitación", text, {}


def check_texts(case, texts):
    """(cifras a mano, evidencias rotas)."""
    loose, broken = [], []
    for label, text, evidence in texts:
        loose += ["{}: cifra escrita a mano '{}'".format(label, d) for d in loose_digits(text)]
        try:
            resolve(case, text, evidence)
        except (GateError, KeyError) as error:
            broken.append("{}: {}".format(label, error))
    return loose, broken


def _findings(case, report):
    findings = read_json(os.path.join(case, "hallazgos.json"))
    loose, broken = check_texts(case, _texts(findings))
    report.check("Sin cifras escritas a mano en los hallazgos", loose)
    report.check("Toda cifra de los hallazgos sale de un resultado", broken)
    report.check("Cada hallazgo declara evidencia, confianza y limitación",
                 ["{}: falta evidencia, confianza o limitación".format(h.get("id")) for h in findings.get("hallazgos", [])
                  if not h.get("evidencia") or h.get("confianza") not in ("alta", "media", "baja") or not h.get("limitacion")]
                 + ([] if findings.get("hallazgos") else ["no hay hallazgos"])
                 + ([] if findings.get("limitaciones") else ["no hay limitaciones generales"]))
    summary, unfit = {r["id"]: r for r in _optional(case, "estadistica")}, []
    for item in findings.get("hallazgos", []):
        for name in analyses_used(item.get("evidencia", {})):
            row = summary.get(name, {})
            if row.get("apto") == 0:
                unfit.append("{}: usa '{}', que no superó su validación".format(item.get("id"), name))
            if item.get("confianza") == "alta" and row.get("p_ajustado") is not None and row["p_ajustado"] > 0.05:
                unfit.append("{}: confianza alta con p ajustado mayor que el umbral en '{}'".format(item.get("id"), name))
    report.check("Ningún hallazgo se apoya en un modelo que no validó", unfit)
    for row in summary.values():
        if row.get("supuestos_ok") in (False, 0):
            report.warnings.append("{}: la muestra no cumple los supuestos del método".format(row["id"]))
        if row.get("p_value") is not None and row["p_value"] < 0.05 <= row["p_ajustado"]:
            report.warnings.append("{}: deja de ser significativo al corregir por varias pruebas".format(row["id"]))


def _documents(case, report):
    """Documentos escritos a mano de la ruta business-analyst."""
    names = [n for n in ("recomendacion.md", "requisitos.md") if find(case, n)]
    if "recomendacion.md" not in names:
        return report.check("Recomendación presente", ["recomendacion.md: no existe"])
    report.check("Documentos sin partes por completar", unfinished(case, names))
    text, absent, broken = read_text(os.path.join(case, "recomendacion.md")), [], []
    for section in REQUIRED_SECTIONS:
        match = re.search(r"^## " + section + r"[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
        if not match or not match.group(1).strip():
            absent.append("recomendacion.md: falta la sección '{}'".format(section))
    try:
        resolve_inline(case, text)
    except (GateError, KeyError) as error:
        broken.append("recomendacion.md: {}".format(error))
    report.check("La recomendación declara evidencia, supuestos y limitaciones", absent)
    report.check("Las cifras ligadas a resultados existen", broken)
    loose = sorted(set(loose_digits(text)))
    if loose:
        report.warnings.append("recomendacion.md tiene cifras sin ligar a un resultado, compruébalas contra su fuente: " + ", ".join(loose[:12]))


def review(case):
    require(case, "G1", "G2")
    report, routes, formats = Report(), case_routes(case), case_formats(case)
    report.check("Resultados idénticos al repetir el plan aprobado", drift(case))
    if uses_data(routes):
        report.warnings += lint_case(case)[1]
        quality = _optional(case, "calidad")
        report.check("Pruebas de datos superadas", ["{}: {} fallas {}".format(r["id"], r["fallas"], r["detalle"]) for r in quality if r["estado"] == "falla"])
        report.warnings += ["{}: {} filas con aviso {}".format(r["id"], r["fallas"], r["detalle"]) for r in quality if r["estado"] == "aviso"]
        if not [r for r in quality if r["tipo"] in ("recalculo", "suma_igual")]:
            report.warnings.append("Sin conciliación automática: agrega una prueba 'recalculo' o 'suma_igual' en calidad.json")
    if is_quantitative(routes):
        _metrics(case, report)
        _findings(case, report)
    if "business-analyst" in routes:
        _documents(case, report)
    if "tablero" in formats:
        from .dashboard import content_problems
        report.check("El tablero usa resultados existentes y títulos sin cifras a mano", content_problems(case))
    if any(f in STORY_FORMATS for f in formats):
        from .story import story_problems
        report.check("La historia está completa y ligada a resultados", story_problems(case))
    if uses_data(routes):
        unfit = {r["id"] for r in _optional(case, "estadistica") if r.get("apto") == 0}
        used = set()
        for name, key in (("tablero.json", "bloques"), ("historia.json", "argumentos")):
            content = read_json(os.path.join(case, name), {})
            blocks = [b.get("visual", b) for b in content.get(key, [])]
            used |= {str(b.get("query", ""))[len("detalle_"):] for b in blocks if str(b.get("query", "")).startswith("detalle_")}
            used |= analyses_used(content.get("evidencia", {})).union(*[analyses_used(b.get("evidencia", {})) for b in blocks])
        report.check("Ningún visual ni relato usa un modelo que no validó", sorted("'{}' no superó su validación".format(i) for i in unfit & used))
    if find(case, "diagramas/*.json"):
        from .diagrams import diagram_problems
        report.check("Los diagramas pasan sus controles", diagram_problems(case))
    verdict, digest = "aprobado" if all(c["ok"] for c in report.checks) else "rechazado", None
    try:
        digest = review_fingerprint(case)
    except GateError as error:
        verdict = "rechazado"
        report.check("Archivos de G3 presentes", [str(error)])
    result = {"veredicto": verdict, "huella": digest, "controles": report.checks, "advertencias": report.warnings}
    write_json(os.path.join(case, "revision.json"), result)
    lines = ["# Revisión automática: " + verdict, ""]
    for item in report.checks:
        lines += ["- [{}] {}".format("x" if item["ok"] else " ", item["control"])] + ["  - " + d for d in item["detalle"]]
    lines += ["", "## Advertencias", ""] + (["- " + w for w in report.warnings] or ["- Ninguna"])
    write_text(os.path.join(case, "revision.md"), "\n".join(lines) + "\n")
    return result
