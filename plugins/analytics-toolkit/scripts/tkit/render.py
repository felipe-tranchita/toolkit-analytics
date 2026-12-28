"""Genera los formatos pedidos desde archivos aprobados. No calcula ni decide nada."""
import os

from .case import ORDER, case_formats, find, read_json, read_text, require, status, write_json
from .intake import check
from .run import RUN_FILE
from .sql import load_result
from .theme import esc, table


def header(case):
    """Aviso de simulación, alcance de los datos y periodo, iguales en todos los formatos."""
    answers = read_json(os.path.join(case, "caso.json"))["entrevista"]
    note = read_json(os.path.join(case, "metricas.json"), {}).get("dataset_note") or str(answers["permisos"])
    simulated = any(g.get("simulated") for g in status(case).values())
    return ('<p class="watermark">EJEMPLO DE INSTALACIÓN: aprobaciones simuladas. No usar para decidir.</p>' if simulated else "") + \
        '<span class="tag">{}</span> <span class="tag">Periodo: {}</span>'.format(esc(note), esc(answers["periodo"]))


def source_line(case):
    answers = read_json(os.path.join(case, "caso.json"))["entrevista"]
    sources = answers["fuentes"]
    return "Fuente: {}. Periodo: {}. Aprobado por {} el {}.".format(
        ", ".join(map(str, sources)) if isinstance(sources, list) else sources, answers["periodo"],
        status(case)["G3"].get("by", "-"), status(case)["G3"].get("at", "-"))


def appendix(case, findings=None):
    """Supuestos, definiciones, compuertas y trazabilidad."""
    findings, metrics, gates = findings or {}, read_json(os.path.join(case, "metricas.json"), {}), status(case)
    pending = ["Por confirmar. " + a for a in check(case)[1]]
    lists = [("Supuestos", findings.get("supuestos", []) + pending), ("Limitaciones", findings.get("limitaciones", []))]
    out = []
    if any(items for _, items in lists):
        out.append("<h2>Supuestos y limitaciones</h2><div class='grid wide'>" + "".join(
            '<div class="card"><h3>{}</h3><ul>{}</ul></div>'.format(h, "".join("<li>{}</li>".format(esc(t)) for t in items))
            for h, items in lists if items) + "</div>")
    if metrics.get("metricas"):
        out.append("<h2>Definiciones aprobadas</h2><div class='card'>{}</div>".format(table(
            ["Métrica", "Definición", "Fórmula", "Dueño"], [[m["nombre"], m["definicion"], m["formula"], m["dueno"]] for m in metrics["metricas"]], "text")))
    quality = load_result(case, "calidad") if find(case, "resultados/calidad.json") else []
    if quality:
        out.append("<h2>Pruebas de datos</h2><div class='card'>{}</div>".format(table(
            ["Prueba", "Tabla", "Filas revisadas", "Fallas", "Estado"], [[r["id"], r["tabla"], r["revisadas"], r["fallas"], r["estado"]] for r in quality])))
    out.append("<h2>Aprobaciones humanas</h2><div class='grid'>")
    for gate in ORDER:
        info = gates[gate]
        detail = "{} · {}<br>huella {}".format(esc(info["by"]), esc(info["at"]), esc(info["hash"])) if info.get("by") else (
            "Sin publicar ni enviar: requiere aprobación" if gate == "G4" else "Sin decisión")
        out.append('<div class="card gate {0}"><h3>{1} · {2}</h3><div class="state">{3}</div><div class="sub">{4}</div></div>'.format(
            info["state"], gate, esc(info["label"]), esc(info["state"].capitalize()), detail))
    out.append("</div><h2>Trazabilidad</h2><div class='card'><p class='sub'>{}</p>".format(esc(source_line(case))))
    files = find(case, "consultas/*.sql") + ["bitacora_limpieza.md", "revision.md", "decisiones.md"]
    out += ["<details><summary>{}</summary><pre>{}</pre></details>".format(esc(f), esc(read_text(os.path.join(case, f)))) for f in files if find(case, f)]
    return "".join(out) + "</div>"


def render(case):
    """Rutas de los archivos generados, uno o más por formato pedido."""
    require(case, "G1", "G2", "G3")
    from . import dashboard, diagrams, document
    makers = {"tablero": dashboard.render_dashboard, "documento": document.render_document}
    formats = case_formats(case)
    if set(formats) & {"one_pager", "presentacion", "mensaje"}:
        from . import story
        makers.update(one_pager=story.render_one_pager, presentacion=story.render_deck, mensaje=story.render_message)
    if "excel" in formats:
        from . import xlsx
        makers["excel"] = xlsx.render_workbook
    for old in find(case, "entregables/**"):
        os.remove(os.path.join(case, old))
    written = [makers[f](case) for f in formats] + diagrams.render_diagrams(case)
    record = read_json(os.path.join(case, RUN_FILE))
    record["g3"] = status(case)["G3"]["hash"]
    write_json(os.path.join(case, RUN_FILE), record)
    return written
