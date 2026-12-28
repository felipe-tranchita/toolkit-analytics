"""One pager, presentación y mensaje desde una sola historia.json: el mismo relato en tres tamaños."""
import os
import re

from .case import GateError, case_formats, read_json, write_text
from .dashboard import draw_block
from .evidence import loose_digits, resolve
from .theme import esc, load, page

LIMITS = {"argumentos": 5, "one_pager": 3, "idea_central": 32, "titulo": 16, "texto": 45}
MAX_HEIGHT = 620  # suma de alturas de los visuales que cabe en una hoja A4
OPENING = ("situacion", "complicacion", "pregunta", "respuesta")
CLOSING = ("accion", "responsable", "fecha", "riesgo")


def _words(text):
    return len(str(text).split())


def _parts(story):
    yield "idea_central", story.get("idea_central", "")
    for key in OPENING:
        yield key, story.get(key, "")
    for number, item in enumerate(story.get("argumentos", []), 1):
        for key in ("titulo", "texto"):
            yield "argumento {}, {}".format(number, key), item.get(key, "")
        visual = item.get("visual", {})
        yield "argumento {}, visual".format(number), "{} {}".format(visual.get("titulo", ""), visual.get("subtitulo", ""))
    for key in CLOSING:
        yield key, story.get("decision", {}).get(key, "")
    yield "limite", story.get("limite", "")


def _labels(case):
    return dict(read_json(os.path.join(case, "tablero.json"), {}).get("etiquetas", {}), **read_json(os.path.join(case, "historia.json")).get("etiquetas", {}))


def _visual(case, item, brand):
    visual = dict(item["visual"], compacto=True)
    if "diagrama" in visual:
        from .diagrams import draw
        return draw(read_json(os.path.join(case, visual["diagrama"])), brand)
    return draw_block(case, visual, brand, _labels(case))


def story_problems(case):
    from . import charts
    story, brand = read_json(os.path.join(case, "historia.json")), load(case)
    arguments, evidence = story.get("argumentos", []), story.get("evidencia", {})
    found = ["{}: vacío".format(label) for label, text in _parts(story) if not str(text).strip() and not label.endswith("visual")]
    if not 2 <= len(arguments) <= LIMITS["argumentos"]:
        found.append("usa de 2 a {} argumentos".format(LIMITS["argumentos"]))
    if "one_pager" in case_formats(case) and len(arguments) > LIMITS["one_pager"]:
        found.append("el one pager admite {} argumentos".format(LIMITS["one_pager"]))
    if _words(story.get("idea_central")) > LIMITS["idea_central"]:
        found.append("idea_central: máximo {} palabras".format(LIMITS["idea_central"]))
    height = 0
    for number, item in enumerate(arguments, 1):
        found += ["argumento {}: {} con más de {} palabras".format(number, k, LIMITS[k]) for k in ("titulo", "texto") if _words(item.get(k)) > LIMITS[k]]
        visual = item.get("visual", {})
        try:
            if "diagrama" not in visual:
                kind = visual.get("tipo")
                missing = [k for k in ("titulo", "subtitulo", "query") + charts.TYPES[kind][0] if not visual.get(k)] if kind in charts.TYPES else ["tipo"]
                if missing:
                    raise GateError("falta " + ", ".join(missing))
            drawing = _visual(case, item, brand)
            box = re.search(r'viewBox="0 0 (\d+) (\d+)"', drawing)
            height += int(box.group(2)) / int(box.group(1)) * 480 if box else 200
        except (GateError, KeyError, TypeError, ValueError) as error:
            found.append("argumento {}, visual: {}".format(number, error))
    if "one_pager" in case_formats(case) and height > MAX_HEIGHT:
        found.append("los visuales no caben en una página: usa menos categorías o diagramas más bajos")
    for label, text in _parts(story):
        found += ["{}: cifra escrita a mano '{}'".format(label, d) for d in loose_digits(str(text))]
        try:
            resolve(case, str(text), evidence)
        except (GateError, KeyError) as error:
            found.append("{}: {}".format(label, error))
    return found


def _load(case):
    """Historia con las cifras ya puestas."""
    story = read_json(os.path.join(case, "historia.json"))
    fill = lambda text: resolve(case, str(text), story.get("evidencia", {}))
    ready = {k: fill(story[k]) for k in OPENING + ("idea_central", "limite")}
    ready["argumentos"] = [dict(a, titulo=fill(a["titulo"]), texto=fill(a["texto"])) for a in story["argumentos"]]
    ready["decision"] = {k: fill(story["decision"][k]) for k in CLOSING}
    return ready


ONE_PAGER = """
@page{size:A4 portrait;margin:10mm}main{max-width:820px;padding:22px}h1{font-size:25px;margin:8px 0}
.args{display:grid;gap:12px}.arg{display:grid;grid-template-columns:3fr 5fr;gap:18px;align-items:center;padding:12px 16px}
.decision{background:var(--principal);color:#fff;border-radius:10px;padding:14px 18px;margin-top:12px}.decision p{margin:2px 0}
.lead{font-size:16px}@media screen and (max-width:620px){.arg{grid-template-columns:minmax(0,1fr)}}
@media print{main{max-width:none;padding:0;zoom:.84}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
"""


def render_one_pager(case):
    from .render import header, source_line
    from .theme import ink_on
    brand, story = load(case), _load(case)
    out = ["<main>", header(case), "<h1>{}</h1><p class='lead'>{} {}</p><div class='args'>".format(
        esc(story["idea_central"]), esc(story["situacion"]), esc(story["complicacion"]))]
    for item in story["argumentos"]:
        out.append('<div class="card arg"><div><h3>{}</h3><p>{}</p></div><div>{}<p class="sub">{}</p></div></div>'.format(
            esc(item["titulo"]), esc(item["texto"]), _visual(case, item, brand), esc(item["visual"].get("subtitulo", ""))))
    decision = story["decision"]
    out.append("</div><div class='decision' style='color:{}'><h3>Decisión: {}</h3><p>Responsable: {}. Fecha: {}.</p><p>Si no se actúa: {}</p></div>".format(
        ink_on(brand["colores"]["principal"]), esc(decision["accion"]), esc(decision["responsable"]), esc(decision["fecha"]), esc(decision["riesgo"])))
    out.append("<p class='sub'>Límite: {} {}</p></main>".format(esc(story["limite"]), esc(source_line(case))))
    target = os.path.join(case, "entregables", "one_pager.html")
    write_text(target, page(brand, story["idea_central"], "".join(out), ONE_PAGER))
    return target


# Desplazamiento con encaje por lámina: se presenta con flechas o barra espaciadora, sin scripts.
DECK = """
@page{size:1280px 720px;margin:0}html{scroll-snap-type:y mandatory}main{max-width:none;padding:0}
section{min-height:100vh;scroll-snap-align:start;display:flex;flex-direction:column;justify-content:center;gap:16px;padding:44px 72px 52px;position:relative;max-width:1280px;margin:0 auto}
section h1{font-size:44px;max-width:22ch}section h2{font-size:34px;line-height:1.2;margin:0;max-width:30ch}section p{font-size:21px;max-width:62ch}
.split{display:grid;grid-template-columns:4fr 7fr;gap:36px;align-items:center}.split svg{max-height:430px}.split p.sub,section p.sub{font-size:15px}
.foot{position:absolute;left:72px;right:72px;bottom:16px;color:var(--texto_suave);font-size:13px;display:flex;justify-content:space-between;gap:20px}.foot span:last-child{white-space:nowrap}
dl{display:grid;grid-template-columns:auto 1fr;gap:12px 28px;font-size:21px;margin:0}dt{color:var(--texto_suave)}dd{margin:0}
@media screen and (max-width:800px){section{padding:32px 22px 60px}.split{grid-template-columns:minmax(0,1fr)}section h1{font-size:32px}section h2{font-size:26px}.foot{left:22px;right:22px}}
@media print{section{height:720px;min-height:0;break-after:page}*{-webkit-print-color-adjust:exact;print-color-adjust:exact}}
"""


def render_deck(case):
    from .render import header, source_line
    brand, story, slides = load(case), _load(case), []
    slides.append("<div>{}</div><h1>{}</h1><p>{}</p>".format(header(case), esc(story["idea_central"]), esc(brand["nombre"])))
    slides.append("<h2>{}</h2><p>{}</p><p>{}</p><p><strong>{}</strong></p>".format(*(esc(story[k]) for k in ("pregunta", "situacion", "complicacion", "respuesta"))))
    for item in story["argumentos"]:
        slides.append("<h2>{}</h2><div class='split'><p>{}</p><div class='card'>{}<p class='sub'>{}</p></div></div>".format(
            esc(item["titulo"]), esc(item["texto"]), _visual(case, item, brand), esc(item["visual"].get("subtitulo", ""))))
    decision = story["decision"]
    slides.append("<h2>{}</h2><dl><dt>Responsable</dt><dd>{}</dd><dt>Fecha</dt><dd>{}</dd><dt>Si no se actúa</dt><dd>{}</dd><dt>Límite</dt><dd>{}</dd></dl>".format(
        *(esc(t) for t in (decision["accion"], decision["responsable"], decision["fecha"], decision["riesgo"], story["limite"]))))
    foot = "<div class='foot'><span>{}</span><span>{} / {}</span></div>"
    body = "".join("<section>{}{}</section>".format(s, foot.format(esc(source_line(case)), i, len(slides))) for i, s in enumerate(slides, 1))
    target = os.path.join(case, "entregables", "presentacion.html")
    write_text(target, page(brand, story["idea_central"], "<main>" + body + "</main>", DECK))
    return target


def render_message(case):
    """Texto corto para correo o chat. El toolkit no lo envía."""
    story = _load(case)
    lines = [story["respuesta"], ""] + ["- " + a["titulo"] for a in story["argumentos"]]
    lines += ["", "Decisión: {} Responsable: {}. Fecha: {}.".format(story["decision"]["accion"].rstrip(".") + ".", story["decision"]["responsable"], story["decision"]["fecha"]),
              "Límite: " + story["limite"]]
    target = os.path.join(case, "entregables", "mensaje.md")
    write_text(target, "\n".join(lines) + "\n")
    return target
