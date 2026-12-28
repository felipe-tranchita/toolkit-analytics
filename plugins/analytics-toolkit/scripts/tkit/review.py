"""Revisión determinista antes de G3: definiciones, cifras, conciliación y hallazgos."""
import datetime
import glob
import hashlib
import os
import re

from .case import GateError, case_routes, fingerprint, read_json, require, unfinished, write_json, write_text
from .data import read_csv
from .routes import documents, is_quantitative, patterns
from .sql import load_result

PLACEHOLDER = re.compile(r"\{([a-zA-Z0-9_]+)\}")
# Lo único numérico que puede escribirse a mano: años, trimestres y semestres.
ALLOWED_DIGITS = re.compile(r"\b(20\d\d(-\d\d)?|[QHTS][1-4])\b")


def fmt(value, kind):
    if value is None:
        return "s/d"
    if kind == "pct":
        return "{:.1f} %".format(value * 100).replace(".", ",")
    if kind == "pp":
        return "{:.1f} pp".format(value * 100).replace(".", ",")
    if kind == "usd":
        return "US$ " + "{:,.0f}".format(value).replace(",", ".")
    if kind == "months":
        return "{:.1f} meses".format(value).replace(".", ",")
    if kind == "ratio":
        return "{:.1f}×".format(value).replace(".", ",")
    if kind == "pvalue":
        return "p < 0,001" if value < 0.001 else "p = {:.3f}".format(value).replace(".", ",")
    if kind == "num":
        return "{:.1f}".format(value).replace(".", ",")
    if kind == "int":
        return "{:,.0f}".format(value).replace(",", ".")
    if kind == "text":
        return str(value)
    raise GateError("Formato desconocido: " + str(kind))


def evidence_value(case, spec):
    if "param" in spec:
        return read_json(os.path.join(case, "metricas.json"))["parametros"][spec["param"]]
    rows = load_result(case, spec["query"])
    matches = [r for r in rows if all(r.get(k) == v for k, v in spec.get("where", {}).items())]
    if len(matches) != 1 or spec["column"] not in matches[0]:
        raise GateError("La evidencia debe señalar exactamente una celda: {}".format(spec))
    return matches[0][spec["column"]]


def resolve(case, text, evidence):
    """Sustituye marcadores {nombre} por cifras tomadas de los resultados."""
    def replace(match):
        name = match.group(1)
        if name not in evidence:
            raise GateError("Marcador sin evidencia: {" + name + "}")
        return fmt(evidence_value(case, evidence[name]), evidence[name].get("format", "text"))
    return PLACEHOLDER.sub(replace, text)


def loose_digits(text):
    return re.findall(r"\d[\d.,]*", ALLOWED_DIGITS.sub("", PLACEHOLDER.sub("", text)))


REQUIRED_SECTIONS = ("Evidencia", "Supuestos", "Limitaciones")


def review_documents(case, routes):
    """Rutas con documentos: completos y con evidencia, supuestos y limitaciones."""
    names = documents(routes)
    absent = [n for n in names if not os.path.exists(os.path.join(case, n))]
    present = [n for n in names if n not in absent]
    final = [n for n in patterns(routes, "G3") if n in present]
    sections = []
    for name in final:
        with open(os.path.join(case, name), encoding="utf-8") as handle:
            text = handle.read()
        for section in REQUIRED_SECTIONS:
            match = re.search(r"^## " + section + r"[^\n]*\n(.*?)(?=^## |\Z)", text, re.M | re.S)
            if not match or not match.group(1).strip():
                sections.append("{}: falta la sección '{}'".format(name, section))
    return [{"control": "Documentos de la ruta completos", "ok": not absent and not unfinished(case, present),
             "detalle": [n + ": no existe" for n in absent] + [n + ": sin completar" for n in unfinished(case, present)]},
            {"control": "El resultado declara evidencia, supuestos y limitaciones", "ok": not sections,
             "detalle": sections}]


def review(case):
    require(case, "G1", "G2")
    checks, warnings, routes = [], [], case_routes(case)
    if documents(routes):
        checks += review_documents(case, routes)
    if is_quantitative(routes):
        _review_numbers(case, checks, warnings)
    else:
        warnings.append("Ruta de documentos: las cifras del texto no se comprueban de forma automática; "
                        "las revisa el reviewer y la persona")
    verdict = "aprobado" if all(c["ok"] for c in checks) else "rechazado"
    try:
        digest = fingerprint(case, [p for p in patterns(routes, "G3") if p != "revision.json"])[0]
    except GateError as error:
        verdict, digest = "rechazado", None
        checks.append({"control": "Archivos de G3 presentes", "ok": False, "detalle": [str(error)]})
    report = {"veredicto": verdict, "huella": digest, "controles": checks, "advertencias": warnings}
    write_json(os.path.join(case, "revision.json"), report)
    lines = ["# Revisión automática: " + verdict, ""]
    for item in checks:
        lines.append("- [{}] {}".format("x" if item["ok"] else " ", item["control"]))
        lines += ["  - " + d for d in item["detalle"]]
    lines += ["", "## Advertencias", ""] + (["- " + w for w in warnings] or ["- Ninguna"])
    write_text(os.path.join(case, "revision.md"), "\n".join(lines) + "\n")
    return report


def _review_numbers(case, checks, warnings):

    def check(name, problems):
        checks.append({"control": name, "ok": not problems, "detalle": problems[:10]})

    metrics = read_json(os.path.join(case, "metricas.json"))
    required = ("id", "nombre", "definicion", "formula", "grano", "unidad", "dueno", "columns")
    check("Cada métrica tiene definición completa",
          ["{}: falta {}".format(m.get("id"), k) for m in metrics["metricas"] for k in required if not m.get(k)])

    defined = {c for m in metrics["metricas"] for c in m.get("columns", [])} | set(metrics.get("dimensiones", []))
    stale, undefined = [], []
    data_hash = fingerprint(case, ["datos/limpios/*.csv"])[0]
    for path in sorted(glob.glob(os.path.join(case, "consultas", "*.sql"))):
        name = os.path.splitext(os.path.basename(path))[0]
        result = os.path.join(case, "resultados", name + ".json")
        if not os.path.exists(result):
            stale.append(name + ": sin resultado")
            continue
        data = read_json(result)
        with open(path, encoding="utf-8") as handle:
            sql_hash = hashlib.sha256(handle.read().encode("utf-8")).hexdigest()[:12]
        if data["sql_hash"] != sql_hash or data["datos_hash"] != data_hash:
            stale.append(name + ": resultado desactualizado")
        undefined += ["{}: columna '{}' sin definición".format(name, c) for c in data["columns"] if c not in defined]
    check("Resultados al día con consultas y datos", stale)
    check("Ninguna cifra sin métrica definida", sorted(set(undefined)))

    ranges = []
    for path in glob.glob(os.path.join(case, "resultados", "*.json")):
        data = read_json(path)
        for row in data["rows"]:
            for column, value in zip(data["columns"], row):
                if value is None:
                    continue
                if (column.endswith("_rate") or column.startswith("retention")) and not 0 <= value <= 1:
                    ranges.append("{}: {}={} fuera de 0 a 1".format(data["consulta"], column, value))
    check("Tasas dentro de rango", ranges)

    funnel_files = [os.path.join(case, *p) for p in (("datos", "limpios", "leads.csv"), ("datos", "limpios", "spend.csv"),
                                                     ("resultados", "06_totals.json"),
                                                     ("resultados", "01_funnel_by_channel.json"))]
    if all(os.path.exists(p) for p in funnel_files) and "ventana_pago_dias" in metrics.get("parametros", {}):
        check("Totales conciliados con un recálculo independiente", _reconcile_funnel(case, metrics, warnings))
    else:
        warnings.append("Sin conciliación automática: solo existe para el embudo. Concilia los totales con la fuente")

    findings = read_json(os.path.join(case, "hallazgos.json"))
    loose, broken, incomplete = [], [], []
    blocks = [("resumen", findings.get("resumen", ""), findings.get("evidencia", {}))]
    for item in findings.get("hallazgos", []):
        blocks.append((item.get("id", "?"), item.get("titulo", "") + " " + item.get("texto", ""), item.get("evidencia", {})))
        if not item.get("evidencia") or item.get("confianza") not in ("alta", "media", "baja") or not item.get("limitacion"):
            incomplete.append("{}: falta evidencia, confianza o limitación".format(item.get("id")))
    for number, item in enumerate(findings.get("recomendaciones", []), 1):
        blocks.append(("recomendación " + str(number), item.get("texto", ""), item.get("evidencia", {})))
    blocks += [("supuesto/limitación", t, {}) for t in findings.get("supuestos", []) + findings.get("limitaciones", [])]
    for label, text, evidence in blocks:
        loose += ["{}: cifra escrita a mano '{}'".format(label, d) for d in loose_digits(text)]
        try:
            resolve(case, text, evidence)
        except (GateError, KeyError) as error:
            broken.append("{}: {}".format(label, error))
    check("Sin cifras escritas a mano en los hallazgos", loose)
    check("Toda cifra de los hallazgos sale de un resultado", broken)
    check("Cada hallazgo declara evidencia, confianza y limitación",
          incomplete + ([] if findings.get("hallazgos") else ["no hay hallazgos"])
          + ([] if findings.get("limitaciones") else ["no hay limitaciones generales"]))

    for row in _optional(case, "estadistica"):
        if row.get("supuestos_ok") is False:
            warnings.append("{}: la aproximación normal no es fiable con esta muestra".format(row["id"]))


def _optional(case, name):
    try:
        return load_result(case, name)
    except GateError:
        return []


def _reconcile_funnel(case, metrics, warnings):
    """Recalcula en Python los totales del embudo y los compara con el SQL."""
    problems = []
    leads = read_csv(os.path.join(case, "datos", "limpios", "leads.csv"))
    spend = read_csv(os.path.join(case, "datos", "limpios", "spend.csv"))
    window = metrics["parametros"]["ventana_pago_dias"]

    def paid_in_window(row):
        if not (row["paid_date"] and row["signup_date"]):
            return False
        delta = datetime.date.fromisoformat(row["paid_date"]) - datetime.date.fromisoformat(row["signup_date"])
        return delta.days <= window

    expected = {"leads": len(leads), "signups": sum(1 for r in leads if r["signup_date"]),
                "paid": sum(1 for r in leads if paid_in_window(r)),
                "spend": sum(float(r["spend_usd"]) for r in spend)}
    try:
        totals = load_result(case, "06_totals")[0]
        funnel = load_result(case, "01_funnel_by_channel")
        for key, value in expected.items():
            if abs(totals[key] - value) > 0.01:
                problems.append("{}: SQL {} vs recálculo {}".format(key, totals[key], value))
        for key in ("leads", "signups", "paid"):
            if sum(r[key] for r in funnel) != expected[key]:
                problems.append("la suma por canal de {} no cuadra con el total".format(key))
        for row in funnel:
            if not row["leads"] >= row["signups"] >= row["activated"] >= row["paid"]:
                problems.append("{}: el embudo no es decreciente".format(row["channel"]))
            if row["leads"] < 30:
                warnings.append("{}: muestra pequeña ({} leads)".format(row["channel"], row["leads"]))
    except (GateError, KeyError, IndexError) as error:
        warnings.append("Conciliación de embudo no aplicable a este caso: {}".format(error))
    return problems
