"""Diagramas ejecutivos en SVG desde un archivo de datos. El modelo describe; el código dibuja."""
import os

from .case import GateError, find, read_json, write_text
from .finance import decision_tree
from .svg import block, document, line, rect, svg_problems, text, width_of, wrap
from .theme import ink_on, load

MAX_NODES = 12
BOX_W, GAP_X, GAP_Y, PAD = 160, 46, 26, 20


class Canvas:
    def __init__(self, brand):
        self.colors, self.font = brand["colores"], brand["tipografia"]
        self.under, self.over, self.boxes, self.labels = [], [], {}, []

    def node(self, key, x, y, w, label, strong=False, kind="caja", h=None):
        lines = wrap(label, w - 20, max_lines=5)
        h = h or max(48, len(lines) * 17.5 + 20)
        fill = self.colors["principal"] if strong else self.colors["superficie"]
        ink = ink_on(fill)
        self.over.append(rect(x, y, w, h, fill, self.colors["principal"] if strong else self.colors["neutro"], 24 if kind == "inicio" else 6))
        self.over.append(block(x + w / 2, y + h / 2, lines, self.colors["texto"] if not strong else ink, weight=600 if strong else 400))
        self.boxes[key] = (x, y, w, h)

    def arrow(self, points, label=None, dash=False):
        color = self.colors["texto_suave"]
        self.under.append('<polyline points="{}" fill="none" stroke="{}" stroke-width="1.5"{}/>'.format(
            " ".join("{:.1f},{:.1f}".format(*p) for p in points), color, ' stroke-dasharray="6 4"' if dash else ""))
        (x0, y0), (x, y) = points[-2], points[-1]
        dx, dy = (x > x0) - (x < x0), (y > y0) - (y < y0)
        tips = [(x, y), (x - 8 * dx - 4.5 * dy, y - 8 * dy - 4.5 * dx), (x - 8 * dx + 4.5 * dy, y - 8 * dy + 4.5 * dx)]
        self.under.append('<polygon points="{}" fill="{}"/>'.format(" ".join("{:.1f},{:.1f}".format(*p) for p in tips), color))
        if label:
            # Horizontal: sobre el tramo que llega. Vertical: al lado del tramo que sale.
            size = width_of(label)
            x, y = (x - 12 - size, y - 7) if dx else (points[0][0] + 7, points[0][1] + (16 if points[1][1] > points[0][1] else -7))
            self.labels.append((x, y - 11, size, 14, label))
            self.over.append(text(x, y, label, color, 14))

    def finish(self, width, height, spec):
        for i, (x, y, w, h, label) in enumerate(self.labels):
            for bx, by, bw, bh in list(self.boxes.values()) + [other[:4] for other in self.labels[:i]]:
                if x < bx + bw and x + w > bx and y < by + bh and y + h > by:
                    raise GateError("Diagrama: el texto '{}' de una conexión choca con otro elemento; acórtalo o reordena los nodos".format(label))
        result = document(width, height, spec["titulo"], spec["descripcion"], "".join(self.under + self.over), self.font)
        # Un diagrama pequeño no se estira hasta llenar la página.
        return result.replace("<svg ", '<svg style="display:block;margin:auto;max-width:{:.0f}px" '.format(width * 1.3), 1)


def _height(label, w=BOX_W):
    return max(48, len(wrap(label, w - 20, max_lines=5)) * 17.5 + 20)


def _gap(links, base):
    """Espacio entre columnas: el texto de una conexión debe caber sin tocar las cajas."""
    return max([base] + [width_of(l["texto"]) + 40 for l in links if l.get("texto")])


def _crosses(points, boxes, skip):
    for (x1, y1), (x2, y2) in zip(points, points[1:]):
        for key, (x, y, w, h) in boxes.items():
            if key not in skip and max(x1, x2) > x + 1 and min(x1, x2) < x + w - 1 and max(y1, y2) > y + 1 and min(y1, y2) < y + h - 1:
                return True
    return False


def _connect(canvas, links, bottom):
    """Rutas ortogonales que no pasan sobre otras cajas. Devuelve el borde inferior usado."""
    lowest = bottom
    for link in links:
        a, b = canvas.boxes[link["de"]], canvas.boxes[link["a"]]
        ya, yb, right, left = a[1] + a[3] / 2, b[1] + b[3] / 2, a[0] + a[2], b[0]
        options, skip = [], (link["de"], link["a"])
        if left > right:
            for bend in (right + 20, left - 20):
                options.append([(right, ya), (left, yb)] if abs(ya - yb) < 1 else [(right, ya), (bend, ya), (bend, yb), (left, yb)])
        elif a[0] == b[0]:
            middle = a[0] + a[2] / 2
            options.append([(middle, a[1] + a[3]), (middle, b[1])] if b[1] > a[1] else [(middle, a[1]), (middle, b[1] + b[3])])
        channel = lowest + 22
        around = [(a[0] + a[2] * 0.6, a[1] + a[3]), (a[0] + a[2] * 0.6, channel), (b[0] + b[2] * 0.4, channel), (b[0] + b[2] * 0.4, b[1] + b[3])]
        path = next((o for o in options if not _crosses(o, canvas.boxes, skip)), None)
        if path is None:
            if _crosses(around, canvas.boxes, skip):
                raise GateError("Diagrama: la conexión {} → {} pasa sobre otra caja; reordena los nodos o divide el diagrama".format(link["de"], link["a"]))
            path, lowest = around, channel
        canvas.arrow(path, link.get("texto"), path is around)
    return lowest


def _layers(keys, links):
    """Columna de cada nodo por camino más largo; las conexiones que vuelven atrás no cuentan."""
    order, layer = {k: i for i, k in enumerate(keys)}, {k: 0 for k in keys}
    forward = [l for l in links if order[l["de"]] < order[l["a"]]]
    for _ in keys:
        for link in forward:
            layer[link["a"]] = max(layer[link["a"]], layer[link["de"]] + 1)
    return layer


def _graph(spec, brand):
    nodes, links, groups = spec["nodos"], spec.get("conexiones", []), spec.get("grupos")
    keys, canvas = [n["id"] for n in nodes], Canvas(brand)
    if groups:
        layer = {n["id"]: groups.index(n["grupo"]) for n in nodes}
    else:
        layer = _layers(keys, links)
    columns = [[n for n in nodes if layer[n["id"]] == i] for i in range(max(layer.values()) + 1)]
    if len(columns) > 5:
        raise GateError("Diagrama: máximo 5 columnas; divide en vista general y detalle")
    top = 44 if groups else PAD
    heights = [sum(_height(n["texto"]) for n in c) + GAP_Y * (len(c) - 1) for c in columns if c]
    tallest, gap = max(heights), _gap(links, GAP_X)
    for index, column in enumerate(columns):
        x = PAD + index * (BOX_W + gap)
        if groups:
            canvas.over.append(block(x + BOX_W / 2, 22, [groups[index]], canvas.colors["texto_suave"], 14, weight=600))
            canvas.under.append(rect(x - 12, 36, BOX_W + 24, tallest + 24, canvas.colors["fondo"], radius=8))
        y = top + 4 + (tallest - sum(_height(n["texto"]) for n in column) - GAP_Y * (len(column) - 1)) / 2
        for node in column:
            canvas.node(node["id"], x, y, BOX_W, node["texto"], node.get("destacar"), "inicio" if node.get("inicio") else "caja")
            y += _height(node["texto"]) + GAP_Y
    bottom = _connect(canvas, links, top + 4 + tallest + (8 if groups else 0))
    return canvas.finish(PAD * 2 + len(columns) * (BOX_W + gap) - gap, bottom + PAD, spec)


def _lanes(spec, brand):
    steps, links, lanes, canvas = spec["pasos"], spec.get("conexiones", []), spec["carriles"], Canvas(brand)
    layer, taken = _layers([s["id"] for s in steps], links), set()
    for step in steps:
        while (step["carril"], layer[step["id"]]) in taken:
            layer[step["id"]] += 1
        taken.add((step["carril"], layer[step["id"]]))
    count = max(layer.values()) + 1
    if count > 6:
        raise GateError("Proceso: máximo 6 columnas; divide en vista general y detalle")
    w, head, gap = 118, 100, _gap(links, 34)
    lane_h = max(_height(s["texto"], w) for s in steps) + 34
    total = head + 20 + count * (w + gap)
    for index, lane in enumerate(lanes):
        y = index * lane_h
        canvas.under.append(rect(0, y, total, lane_h - 4, canvas.colors["fondo"], radius=6))
        canvas.over.append(block(12, y + lane_h / 2, wrap(lane, head - 14, 14, 3), canvas.colors["texto_suave"], 14, "start", 600))
        for step in (s for s in steps if s["carril"] == lane):
            h = _height(step["texto"], w)
            canvas.node(step["id"], head + 20 + layer[step["id"]] * (w + gap), y + (lane_h - 4 - h) / 2, w, step["texto"], step.get("destacar"))
    bottom = _connect(canvas, links, len(lanes) * lane_h - 6)
    return canvas.finish(total, bottom + 14, spec)


def _tree(spec, brand):
    canvas, cursor, levels = Canvas(brand), [PAD], [0]
    w = 200

    def place(node, depth, key):
        levels[0] = max(levels[0], depth)
        children = node.get("hijos", [])
        h, x = _height(node["texto"], w), PAD + depth * (w + GAP_X)
        if children:
            centers = [place(child, depth + 1, key + (i,)) for i, child in enumerate(children)]
            center = (centers[0] + centers[-1]) / 2
        else:
            center = cursor[0] + h / 2
        canvas.node(key, x, center - h / 2, w, node["texto"], node.get("destacar") or depth == 0)
        cursor[0] = max(cursor[0], center + h / 2 + 16) if not children else max(cursor[0], center + h / 2 + 16)
        for i, child in enumerate(children):
            a, b = canvas.boxes[key], canvas.boxes[key + (i,)]
            ya, yb, bend = a[1] + a[3] / 2, b[1] + b[3] / 2, a[0] + w + GAP_X / 2
            points = [(a[0] + w, ya), (b[0], yb)] if abs(ya - yb) < 1 else [(a[0] + w, ya), (bend, ya), (bend, yb), (b[0], yb)]
            canvas.under.append('<polyline points="{}" fill="none" stroke="{}" stroke-width="1.5"/>'.format(
                " ".join("{:.1f},{:.1f}".format(*p) for p in points), canvas.colors["neutro"]))
        return center

    place(spec["raiz"], 0, ())
    if levels[0] > 3:
        raise GateError("Árbol: máximo 4 niveles por diagrama")
    top = min(b[1] for b in canvas.boxes.values())
    if top < PAD:
        raise GateError("Árbol: un nodo padre es más alto que sus hijos; acorta su texto")
    return canvas.finish(PAD * 2 + (levels[0] + 1) * (w + GAP_X) - GAP_X, cursor[0] - 16 + PAD, spec)


def _decision(spec, brand):
    """Árbol de decisión: cada nodo muestra su valor esperado."""
    unit = spec.get("unidad", "")

    def convert(node, prefix=""):
        value = "{:,.0f}".format(decision_tree(node)).replace(",", ".")
        children = [convert(b["nodo"], "{:.0f} %: ".format(b["probabilidad"] * 100)) for b in node.get("azar", [])]
        children += [convert(o) for o in node.get("opciones", [])]
        if node.get("opciones"):
            best = max(range(len(children)), key=lambda i: decision_tree(node["opciones"][i]))
            children[best]["destacar"] = True
        return {"texto": "{}{} ({} {})".format(prefix, node["nombre"], unit, value).replace("( ", "("), "hijos": children}
    return _tree(dict(spec, raiz=convert(spec["raiz"])), brand)


def _matrix(spec, brand):
    canvas, c = Canvas(brand), brand["colores"]
    x0, y0, w, h = 4, 34, 840, 460
    for i, label in enumerate(spec["cuadrantes"]):
        x, y = x0 + (i % 2) * w / 2, y0 + (i // 2) * h / 2
        canvas.under.append(rect(x + 2, y + 2, w / 2 - 4, h / 2 - 4, c["fondo"], c["linea"]))
        canvas.over.append(text(x + 14, y + 24, label, c["texto_suave"], 13, weight=600))
    canvas.over.append(text(x0 + w / 2, y0 + h + 28, spec["eje_x"] + " →", c["texto_suave"], 14, "middle"))
    canvas.over.append(text(x0 + 2, 20, "↑ " + spec["eje_y"], c["texto_suave"], 14))
    dots = [(x0 + 14 + p["x"] * (w - 28), y0 + h - 14 - p["y"] * (h - 50), p) for p in spec["puntos"]]
    used = [(x - 9, y - 9, 18, 18) for x, y, _ in dots] + [(x0 + (i % 2) * w / 2 + 10, y0 + (i // 2) * h / 2 + 8, width_of(q, 13), 20) for i, q in enumerate(spec["cuadrantes"])]
    for x, y, point in dots:
        size = width_of(point["texto"])
        for left, top, anchor in ((x + 13, y - 9, "start"), (x - 13 - size, y - 9, "end"), (x - size / 2, y - 31, "middle"), (x - size / 2, y + 12, "middle")):
            box = (left, top, size, 18)
            if left > x0 + 4 and left + size < x0 + w - 4 and not any(box[0] < u[0] + u[2] and box[0] + box[2] > u[0] and box[1] < u[1] + u[3] and box[1] + box[3] > u[1] for u in used):
                break
        else:
            raise GateError("Matriz: no cabe la etiqueta '{}'; acórtala o separa los puntos".format(point["texto"]))
        used.append(box)
        canvas.over.append('<circle cx="{:.1f}" cy="{:.1f}" r="7" fill="{}"/>'.format(x, y, c["principal"] if point.get("destacar") else c["neutro"]))
        canvas.over.append(text({"start": left, "end": left + size, "middle": x}[anchor], top + 14, point["texto"], c["texto"], 14, anchor, 600 if point.get("destacar") else 400))
    return canvas.finish(x0 + w + 4, y0 + h + 44, spec)


def _roadmap(spec, brand):
    canvas, c, periods, lanes = Canvas(brand), brand["colores"], spec["periodos"], spec["carriles"]
    head, w = 150, 740 / len(periods)
    for i, period in enumerate(periods):
        canvas.over.append(text(head + (i + 0.5) * w, 24, period, c["texto_suave"], 13, "middle", 600))
    y = 38
    for lane in lanes:
        rows = []
        for bar in lane["barras"]:
            start, end = periods.index(bar["desde"]), periods.index(bar["hasta"])
            if end < start:
                raise GateError("Hoja de ruta: '{}' termina antes de empezar".format(bar["texto"]))
            row = next((r for r in rows if all(e < start or s > end for s, e, _ in r)), None)
            if row is None:
                row = []
                rows.append(row)
            row.append((start, end, bar))
        height = len(rows) * 52 + 12
        canvas.under.append(rect(0, y, head + 740, height, c["fondo"]))
        canvas.over.append(block(12, y + height / 2, wrap(lane["nombre"], head - 24, 14, 3), c["texto"], 14, "start", 600))
        for index, row in enumerate(rows):
            for start, end, bar in row:
                canvas.node((lane["nombre"], bar["texto"]), head + start * w + 3, y + 8 + index * 52, (end - start + 1) * w - 6, bar["texto"], bar.get("destacar"), h=44)
        y += height + 6
    for i in range(1, len(periods)):
        canvas.under.append(line(head + i * w, 34, head + i * w, y - 6, c["linea"]))
    return canvas.finish(head + 740, y, spec)


def _count(node):
    children = node.get("hijos", []) + node.get("opciones", []) + [b["nodo"] for b in node.get("azar", [])]
    return 1 + sum(_count(c) for c in children)


# tipo: (campos obligatorios, función, cuántos elementos dibuja)
TYPES = {
    "flujo": (("nodos",), _graph, lambda s: len(s["nodos"])),
    "arquitectura": (("nodos", "grupos"), _graph, lambda s: len(s["nodos"])),
    "proceso": (("carriles", "pasos"), _lanes, lambda s: len(s["pasos"])),
    "arbol": (("raiz",), _tree, lambda s: _count(s["raiz"])),
    "decision": (("raiz",), _decision, lambda s: _count(s["raiz"])),
    "matriz": (("eje_x", "eje_y", "cuadrantes", "puntos"), _matrix, lambda s: len(s["puntos"])),
    "hoja_de_ruta": (("periodos", "carriles"), _roadmap, lambda s: sum(len(c["barras"]) for c in s["carriles"])),
}


def draw(spec, brand):
    kind = spec.get("tipo")
    if kind not in TYPES:
        raise GateError("Diagrama desconocido: {}. Usa: {}".format(kind, ", ".join(TYPES)))
    needed, function, count = TYPES[kind]
    absent = [k for k in ("titulo", "descripcion") + needed if not spec.get(k)]
    if absent:
        raise GateError("Diagrama '{}': falta {}".format(kind, ", ".join(absent)))
    try:
        if count(spec) > MAX_NODES:
            raise GateError("Diagrama con más de {} elementos: divide en vista general y detalle".format(MAX_NODES))
        result = function(spec, brand)
    except (KeyError, ValueError, TypeError, IndexError) as error:
        raise GateError("Diagrama '{}': datos incompletos o mal referidos ({})".format(spec["titulo"], error))
    found = svg_problems(result)
    if found:
        raise GateError("Diagrama '{}': {}".format(spec["titulo"], "; ".join(found[:4])))
    return result


def tree_diagram(tree):
    """Vista del arbol.json. Si no cabe, deja solo las hipótesis de prioridad alta y lo dice."""
    branches = [(b["nombre"], b["hipotesis"]) for b in tree["ramas"]]
    note = "Problema, ramas e hipótesis"
    if 1 + sum(1 + len(h) for _, h in branches) > MAX_NODES:
        branches = [(n, [i for i in h if i["prioridad"] == "alta"][:2]) for n, h in branches]
        note = "Problema, ramas e hipótesis de prioridad alta"
    return {"tipo": "arbol", "titulo": "Árbol de problema", "descripcion": note, "raiz": {
        "texto": tree["problema"], "hijos": [{"texto": n, "hijos": [{"texto": i["texto"]} for i in h]} for n, h in branches]}}


def diagram_problems(case):
    found, brand = [], load(case)
    for name in find(case, "diagramas/*.json"):
        try:
            draw(read_json(os.path.join(case, name)), brand)
        except GateError as error:
            found.append("{}: {}".format(name, error))
    return found


def render_diagrams(case):
    brand, written = load(case), []
    for name in find(case, "diagramas/*.json"):
        target = os.path.join(case, "entregables", os.path.splitext(name)[0] + ".svg")
        write_text(target, draw(read_json(os.path.join(case, name)), brand))
        written.append(target)
    return written
