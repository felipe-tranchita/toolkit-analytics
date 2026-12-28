"""Tablero HTML desde tablero.json. Sirve para cualquier forma de datos: los bloques dicen qué mostrar."""
import os

from . import charts
from .case import GateError, read_json, write_text
from .evidence import cell, fmt, loose_digits, resolve
from .sql import load_result
from .theme import esc, load, page

MAX_BLOCKS, MAX_KPI = 12, 5


def structure_problems(board):
    """Lo que se puede comprobar antes de tener resultados."""
    found, blocks = [], board.get("bloques", [])
    kinds = [b.get("tipo") for b in blocks]
    if not board.get("usuario") or not board.get("decision"):
        found.append("tablero.json: di quién lo usa ('usuario') y qué decide ('decision')")
    if not 1 <= len(blocks) <= MAX_BLOCKS:
        found.append("tablero.json: usa entre 1 y {} bloques".format(MAX_BLOCKS))
    if kinds.count("kpi") > MAX_KPI:
        found.append("tablero.json: máximo {} indicadores".format(MAX_KPI))
    if "kpi" in kinds and "kpi" in kinds[kinds.count("kpi"):]:
        found.append("tablero.json: los indicadores van primero, de resumen a detalle")
    for block in blocks:
        label, kind = "tablero.json: '{}'".format(block.get("titulo")), block.get("tipo")
        if kind != "kpi" and kind not in charts.TYPES:
            found.append("{} usa un tipo desconocido. Usa: kpi, {}".format(label, ", ".join(charts.TYPES)))
            continue
        needed = ("titulo", "subtitulo", "query") + (("column",) if kind == "kpi" else charts.TYPES[kind][0])
        found += ["{} necesita '{}'".format(label, k) for k in needed if not block.get(k)]
        reference = block.get("referencia")
        if reference and not (reference.get("texto") and "param" in reference):
            found.append(label + ": 'referencia' usa {param, texto}; el valor vive en metricas.json")
    return found


def draw_block(case, block, brand, labels):
    reference = cell(case, block["referencia"]) if block.get("referencia") else None
    return charts.draw(load_result(case, block["query"]), block, brand, labels, reference)


def _kpi(case, block):
    kind = block.get("format", "num")
    value = cell(case, block)
    extra = ""
    if block.get("comparar"):
        other = cell(case, dict(block, **block["comparar"]))
        if value is not None and other:
            # Una tasa cambia en puntos porcentuales; el resto, en porcentaje.
            points = kind == "pct"
            change, better = (value - other if points else value / other - 1), block.get("sentido")
            tone = "" if better not in ("sube", "baja") or change == 0 else "bueno" if (change > 0) == (better == "sube") else "malo"
            extra = '<div class="{}">{} {} frente a {} ({})</div>'.format(
                tone, "▲" if change > 0 else "▼" if change < 0 else "=", fmt(abs(change), "pp" if points else "pct"), esc(block["comparar"]["texto"]), fmt(other, kind))
    return '<div class="card"><h3>{}</h3><div class="big">{}</div>{}<p class="sub">{}</p></div>'.format(
        esc(block["titulo"]), esc(fmt(value, kind)), extra, esc(block["subtitulo"]))


def content_problems(case):
    board = read_json(os.path.join(case, "tablero.json"))
    found, brand = structure_problems(board), load(case)
    if found:
        return found
    for block in board["bloques"]:
        found += ["'{}': cifra escrita a mano '{}'".format(block["titulo"], d) for d in loose_digits(block["titulo"])]
        try:
            resolve(case, block["titulo"], block.get("evidencia", {}))
            _kpi(case, block) if block["tipo"] == "kpi" else draw_block(case, block, brand, board.get("etiquetas", {}))
        except (GateError, KeyError, TypeError, ValueError) as error:
            found.append("'{}': {}".format(block["titulo"], error))
    return found


def _findings(case, findings):
    out = ["<h2>Hallazgos</h2><div class='grid wide pares'>"]
    for item in findings["hallazgos"]:
        out.append('<div class="card"><h3>{}</h3><p>{}</p><p class="sub">Confianza {}. Límite: {}</p></div>'.format(
            esc(resolve(case, item["titulo"], item["evidencia"])), esc(resolve(case, item["texto"], item["evidencia"])),
            esc(item["confianza"]), esc(resolve(case, item["limitacion"], item["evidencia"]))))
    out.append("</div>")
    if findings.get("recomendaciones"):
        out.append("<h2>Recomendaciones para decidir</h2><div class='card'><ol>{}</ol></div>".format("".join(
            "<li>{}</li>".format(esc(resolve(case, r["texto"], r.get("evidencia", {})))) for r in findings["recomendaciones"])))
    return out


def render_dashboard(case):
    from .render import appendix, header
    brand, board = load(case), read_json(os.path.join(case, "tablero.json"))
    findings, labels = read_json(os.path.join(case, "hallazgos.json")), board.get("etiquetas", {})
    title = resolve(case, findings.get("titulo", "Tablero"), findings.get("evidencia", {}))
    out = ["<main>", header(case), "<h1>{}</h1><p class='lead'>{}</p>".format(
        esc(title), esc(resolve(case, findings.get("resumen", ""), findings.get("evidencia", {}))))]
    kpis = [b for b in board["bloques"] if b["tipo"] == "kpi"]
    if kpis:
        out.append("<h2>Indicadores</h2><div class='grid'>{}</div>".format("".join(_kpi(case, b) for b in kpis)))
    out += _findings(case, findings)
    out.append("<h2>Detalle</h2><div class='grid wide'>")
    for block in (b for b in board["bloques"] if b["tipo"] != "kpi"):
        out.append('<div class="card{}"><h3>{}</h3><p class="sub">{}</p>{}</div>'.format(
            " full" if charts.TYPES[block["tipo"]][2] else "", esc(resolve(case, block["titulo"], block.get("evidencia", {}))),
            esc(block["subtitulo"]), draw_block(case, block, brand, labels)))
    out += ["</div>", appendix(case, findings), "</main>"]
    target = os.path.join(case, "entregables", "tablero.html")
    write_text(target, page(brand, title, "".join(out)))
    return target
