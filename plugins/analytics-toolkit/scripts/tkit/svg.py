"""Primitivas SVG y controles comunes para gráficas y diagramas."""
import xml.etree.ElementTree as ET

from .case import GateError
from .theme import esc

MAX_BYTES = 100 * 1024
MIN_PX, SHOWN_WIDTH = 12, 900
FORBIDDEN = ("script", "image", "foreignObject", "use", "style")


def width_of(text, size=14):
    """Ancho aproximado, algo por encima del real para no cortar texto."""
    return sum(0.34 if c in "ilj.,:;'|!()[] " else 0.92 if c in "mwMW%@" else 0.72 if c.isupper() else 0.58 for c in str(text)) * size


def wrap(text, limit, size=14, max_lines=None):
    lines, current = [], ""
    for word in str(text).split():
        if width_of(word, size) > limit:
            raise GateError("Palabra demasiado larga para el diagrama: " + word)
        trial = (current + " " + word).strip()
        if width_of(trial, size) > limit and current:
            lines.append(current)
            current = word
        else:
            current = trial
    lines += [current] if current else []
    if max_lines and len(lines) > max_lines:
        raise GateError("Texto demasiado largo ({} líneas, máximo {}): {}".format(len(lines), max_lines, text))
    return lines


def text(x, y, value, fill, size=14, anchor="start", weight=400):
    return '<text x="{:.1f}" y="{:.1f}" fill="{}" font-size="{}" text-anchor="{}" font-weight="{}">{}</text>'.format(
        x, y, fill, size, anchor, weight, esc(value))


def block(x, y, lines, fill, size=14, anchor="middle", weight=400):
    """Varias líneas centradas en vertical alrededor de y."""
    step = size * 1.25
    top = y - step * (len(lines) - 1) / 2 + size * 0.35
    return "".join(text(x, top + i * step, line, fill, size, anchor, weight) for i, line in enumerate(lines))


def rect(x, y, w, h, fill, stroke=None, radius=6, title=None, dash=False):
    inner = "<title>{}</title>".format(esc(title)) if title else ""
    return '<rect x="{:.1f}" y="{:.1f}" width="{:.1f}" height="{:.1f}" rx="{}" fill="{}"{}{}>{}</rect>'.format(
        x, y, max(w, 0), max(h, 0), radius, fill, ' stroke="{}" stroke-width="1.5"'.format(stroke) if stroke else "",
        ' stroke-dasharray="6 4"' if dash else "", inner)


def line(x1, y1, x2, y2, stroke, width=1, dash=False):
    return '<line x1="{:.1f}" y1="{:.1f}" x2="{:.1f}" y2="{:.1f}" stroke="{}" stroke-width="{}"{}/>'.format(
        x1, y1, x2, y2, stroke, width, ' stroke-dasharray="6 4"' if dash else "")


def document(width, height, title, description, body, font):
    """SVG independiente: escala sin tamaño fijo y se entiende con lector de pantalla."""
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {:.0f} {:.0f}" role="img" font-family="{}">'
            "<title>{}</title><desc>{}</desc>{}</svg>").format(width, height, esc(font), esc(title), esc(description), body)


def svg_problems(source):
    found = []
    try:
        root = ET.fromstring(source)
    except ET.ParseError as error:
        return ["SVG inválido: {}".format(error)]
    if len(source.encode("utf-8")) > MAX_BYTES:
        found.append("pesa más de 100 KB")
    box = (root.get("viewBox") or "").split()
    if len(box) != 4 or root.get("width") or root.get("height"):
        found.append("necesita viewBox y ningún tamaño fijo")
        return found
    names = [node.tag.split("}")[-1] for node in root.iter()]
    found += ["contiene <{}>".format(n) for n in FORBIDDEN if n in names]
    if root.get("role") != "img" or [n.tag.split("}")[-1] for n in root][:2] != ["title", "desc"]:
        found.append("necesita role=img, title y desc")
    scale, width, height = min(1.0, SHOWN_WIDTH / float(box[2])), float(box[2]), float(box[3])
    for node in root.iter():
        if any("href" in key or key.startswith("on") for key in node.attrib):
            found.append("tiene enlaces o eventos")
        if node.tag.endswith("}text"):
            size, content = float(node.get("font-size", 0)), "".join(node.itertext())
            if size * scale < MIN_PX:
                found.append("texto menor de 12 px: " + content)
            span = width_of(content, size) * (1 if int(node.get("font-weight", 400)) >= 600 else 0.9)
            x = float(node.get("x")) - {"start": 0, "middle": span / 2, "end": span}[node.get("text-anchor", "start")]
            if x < -1 or x + span > width + 1 or not 0 <= float(node.get("y")) <= height:
                found.append("texto fuera del lienzo: " + content)
    return found
