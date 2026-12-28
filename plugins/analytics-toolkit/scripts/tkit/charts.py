"""Gráficas SVG desde filas de resultados. Cada tipo declara qué campos necesita."""
import math

from .case import GateError
from .evidence import fmt
from .svg import document, line, rect, svg_problems, text, width_of, wrap
from .theme import esc, ink_on, table

W, ROW, BAR = 480, 34, 20


class Style:
    def __init__(self, brand, labels, spec):
        self.c, self.series, self.font = brand["colores"], brand["series"], brand["tipografia"]
        self.labels, self.spec = labels, spec

    def name(self, value):
        return str(self.labels.get(str(value), value))

    def color(self, value):
        chosen = self.spec.get("destacar")
        return self.c["principal"] if chosen in (None, value) else self.c["neutro"]

    def done(self, width, height, body):
        return document(width, height, self.spec["titulo"], self.spec["subtitulo"], "".join(body), self.font)


def nice(top):
    """Tope redondo y paso para el eje."""
    if top <= 0:
        return 1, 0.25
    raw = top / 4
    base = 10 ** math.floor(math.log10(raw))
    step = next(m * base for m in (1, 2, 2.5, 5, 10) if m * base >= raw - 1e-12)
    return step * math.ceil(top / step - 1e-9), step


def nice_range(low, high):
    """(mínimo, máximo, paso) redondos que incluyen el cero."""
    low, high = min(0, low), max(0, high)
    step = nice(high - low)[1]
    return 0.0 - step * math.ceil(-low / step - 1e-9), step * math.ceil(high / step - 1e-9), step


def label_room(shown):
    """Espacio para la cifra más larga: así ninguna se corta en el borde."""
    return max(width_of(t) for t in shown) * 1.12 + 14


def axis(value, kind):
    """Etiqueta de eje: sin decimales que no aportan."""
    return fmt(0 if abs(value) < 1e-9 else value, kind).replace(",0 ", " ").replace(",0×", "×")


def _reference(s, value, position, height, out):
    label = "{} {}".format(s.spec["referencia"]["texto"], fmt(value, s.spec.get("format", "num")))
    half = width_of(label, 12) / 2
    out.append(line(position, 0, position, height, s.c["texto_suave"], 1.5, True))
    out.append(text(min(max(position, half), W - half), height + 15, label, s.c["texto_suave"], 12, "middle"))


def bars(rows, s, reference=None):
    category, value, kind = s.spec["categoria"], s.spec["valor"], s.spec.get("format", "num")
    if s.spec.get("orden") != "consulta":
        rows = sorted(rows, key=lambda r: -(r[value] if r[value] is not None else -math.inf))
    numbers = [r[value] or 0 for r in rows] + ([reference] if reference is not None else [])
    low, high = min(0, min(numbers)), max(0, max(numbers))
    names = [wrap(s.name(r[category]), 150, 14, 1)[0] if width_of(s.name(r[category])) <= 150 else s.name(r[category]) for r in rows]
    left = min(170, max(width_of(n) for n in names) + 12)
    names = [n if width_of(n) <= left - 8 else n[:int((left - 20) / 8)] + "…" for n in names]
    edge = label_room([fmt(r[value], kind) for r in rows])
    before = edge if low < 0 else 0
    room = W - left - edge - before
    scale, zero = room / ((high - low) or 1), left + before
    zero += -low * scale
    out, height = [], ROW * len(rows) + 4
    for index, (row, label) in enumerate(zip(rows, names)):
        y, number = index * ROW + 7, row[value]
        size, shown = abs(number or 0) * scale, fmt(number, kind)
        out.append(text(0, y + 15, label, s.c["texto"], 14))
        x = zero if (number or 0) >= 0 else zero - size
        out.append(rect(x, y, size, BAR, s.color(row[category]), radius=3, title="{}: {}".format(s.name(row[category]), shown)))
        end = x + size + 7
        if reference is not None and end - 2 < zero + reference * scale < end + width_of(shown):
            end = zero + reference * scale + 6  # la cifra no se cruza con la línea de referencia
        out.append(text(end, y + 15, shown, s.c["texto"], 14, weight=600) if (number or 0) >= 0 else
                   text(x - 7, y + 15, shown, s.c["texto"], 14, "end", 600))
    out.append(line(zero, 0, zero, height, s.c["neutro"]))
    if reference is not None:
        _reference(s, reference, zero + reference * scale, height, out)
        height += 20
    return s.done(W, height, out)


def lines(rows, s, reference=None):
    xs, ys, by, kind = s.spec["x"], s.spec["y"], s.spec.get("serie"), s.spec.get("format", "num")
    periods = list(dict.fromkeys(r[xs] for r in rows))
    names = list(dict.fromkeys(r[by] for r in rows)) if by else [None]
    chosen = s.spec.get("destacar")
    if by and chosen is None and len(names) > len(s.series):
        raise GateError("Líneas: con más de {} series usa 'destacar'".format(len(s.series)))
    values = [r[ys] for r in rows if r[ys] is not None] + ([reference] if reference is not None else [])
    values += [r[c] for r in rows for c in s.spec.get("banda", []) if r[c] is not None]
    bottom_value, top, step = nice_range(min(values), max(values))
    full, height, left, right = (W, 230, 66, 96) if s.spec.get("compacto") else (1040, 300, 78, 150 if by else 70)

    left = max(left, max(width_of(axis(v, kind)) for v in (bottom_value, top)) + 14)
    if not by:
        right = max(right, width_of(fmt(rows[-1][ys], kind)) * 1.12 + 14)

    def px(i):
        return left + i * (full - left - right) / max(len(periods) - 1, 1)

    def py(v):
        return 14 + (top - v) / (top - bottom_value) * (height - 44)

    out, tick = [], bottom_value
    while tick <= top + step / 2:
        out += [line(left, py(tick), full - right, py(tick), s.c["linea"]), text(left - 10, py(tick) + 5, axis(tick, kind), s.c["texto_suave"], 14, "end")]
        tick += step
    every = max(1, math.ceil(len(periods) / (4 if s.spec.get("compacto") else 10)))
    out += [text(px(i), height - 6, s.name(p), s.c["texto_suave"], 14, "middle") for i, p in enumerate(periods) if i % every == 0]
    if s.spec.get("banda"):
        low, high = s.spec["banda"]
        area = [r for r in rows if r[low] is not None and r[high] is not None]
        edge = [(r[xs], r[high]) for r in area] + [(r[xs], r[low]) for r in reversed(area)]
        out.append('<polygon fill="{}" fill-opacity="0.15" points="{}"/>'.format(s.c["principal"], " ".join("{:.1f},{:.1f}".format(px(periods.index(p)), py(v)) for p, v in edge)))
    ends = []
    for index, name in sorted(enumerate(names), key=lambda n: n[1] == chosen):
        points = [(px(periods.index(r[xs])), py(r[ys]), r) for r in rows if (not by or r[by] == name) and r[ys] is not None]
        if not points:
            continue
        strong = chosen is None or name == chosen
        color = (s.series[index] if by else s.c["principal"]) if chosen is None else s.color(name)
        out.append('<polyline fill="none" stroke="{}" stroke-width="{}" stroke-linejoin="round" points="{}"/>'.format(
            color, 2.5 if strong else 1.5, " ".join("{:.1f},{:.1f}".format(p[0], p[1]) for p in points)))
        for x, y, row in points if len(points) <= 40 else points[-1:]:
            out.append('<circle cx="{:.1f}" cy="{:.1f}" r="4" fill="{}" stroke="{}" stroke-width="2"><title>{}{}: {}</title></circle>'.format(
                x, y, color, s.c["superficie"], esc(s.name(name)) + " " if by else "", esc(s.name(row[xs])), esc(fmt(row[ys], kind))))
        if strong:
            ends.append([points[-1][1], points[-1][0], s.name(name) if by else fmt(points[-1][2][ys], kind)])
    ends.sort()
    for one, two in zip(ends, ends[1:]):
        two[0] = max(two[0], one[0] + 18)
    out += [text(x + 10, y + 5, label, s.c["texto"], 14, weight=600) for y, x, label in ends]
    if reference is not None:
        out += [line(left, py(reference), full - right, py(reference), s.c["texto_suave"], 1.5, True),
                text(left + 6, py(reference) - 6, "{} {}".format(s.spec["referencia"]["texto"], fmt(reference, kind)), s.c["texto_suave"], 13)]
    return s.done(full, height, out)


def stacked(rows, s, _=None):
    category, series, value = s.spec["categoria"], s.spec["serie"], s.spec["valor"]
    names, groups = list(dict.fromkeys(r[series] for r in rows)), list(dict.fromkeys(r[category] for r in rows))
    chosen = s.spec.get("destacar")
    if chosen is None and len(names) > len(s.series):
        raise GateError("Apilada: con más de {} partes usa 'destacar'".format(len(s.series)))
    colors = {n: s.series[i] if chosen is None else s.color(n) for i, n in enumerate(names)}
    left, out, y, x = min(170, max(width_of(s.name(g)) for g in groups) + 12), [], 30, 0
    for name in names if chosen is None else [chosen]:
        out += [rect(x, 4, 12, 12, colors[name], radius=2), text(x + 18, 15, s.name(name), s.c["texto_suave"], 14)]
        x += width_of(s.name(name)) + 40
    for group in groups:
        part = {r[series]: r[value] or 0 for r in rows if r[category] == group}
        total, x = sum(part.values()), left
        if total <= 0 or min(part.values()) < 0:
            raise GateError("Apilada: las partes de '{}' deben ser positivas".format(group))
        out.append(text(0, y + 15, s.name(group), s.c["texto"], 14))
        for name in names:
            size, label = part.get(name, 0) / total * (W - left), fmt(part.get(name, 0) / total, "pct")
            out.append(rect(x + 1, y, size - 2, BAR, colors[name], radius=2, title="{}, {}: {}".format(s.name(group), s.name(name), label)))
            if size > width_of(label, 13) + 10 and chosen in (None, name):
                out.append(text(x + size / 2, y + 15, label, ink_on(colors[name]), 13, "middle", 600))
            x += size
        y += ROW
    return s.done(W, y, out)


def histogram(rows, s, reference=None):
    values, kind = sorted(r[s.spec["valor"]] for r in rows if r[s.spec["valor"]] is not None), s.spec.get("format", "num")
    if len(values) < 10:
        raise GateError("Histograma: se necesitan al menos 10 valores")
    count = s.spec.get("clases") or min(20, max(5, int(math.sqrt(len(values)))))
    low, step = values[0], (values[-1] - values[0]) / count or 1
    bins = [0] * count
    for v in values:
        bins[min(int((v - low) / step), count - 1)] += 1
    top, tick = nice(max(bins))
    width, base, out = (W - 50) / count, 210, []
    out += [part for i in range(int(round(top / tick)) + 1) for part in (
        line(46, base - i * tick / top * 190, W, base - i * tick / top * 190, s.c["linea"]),
        text(40, base - i * tick / top * 190 + 5, fmt(i * tick, "int"), s.c["texto_suave"], 13, "end"))]
    for i, amount in enumerate(bins):
        out.append(rect(48 + i * width, base - amount / top * 190, width - 2, amount / top * 190, s.c["principal"], radius=1,
                        title="{} a {}: {}".format(fmt(low + i * step, kind), fmt(low + (i + 1) * step, kind), amount)))
    for i in (0, count // 2, count):
        out.append(text(48 + i * width, base + 20, fmt(low + i * step, kind), s.c["texto_suave"], 13, {0: "start", count: "end"}.get(i, "middle")))
    if reference is not None and low <= reference <= values[-1]:
        x = 48 + (reference - low) / step * width
        out += [line(x, 14, x, base, s.c["texto_suave"], 1.5, True), text(x + 5, 12, "{} {}".format(s.spec["referencia"]["texto"], fmt(reference, kind)), s.c["texto_suave"], 13,
                                                                        "start" if x < W * 0.6 else "end")]
    return s.done(W, base + 28, out)


def scatter(rows, s, _=None):
    rows = [r for r in rows if r[s.spec["x"]] is not None and r[s.spec["y"]] is not None]
    kx, ky = s.spec.get("format_x", "num"), s.spec.get("format", "num")
    if len(rows) < 3 or min(min(r[s.spec["x"]], r[s.spec["y"]]) for r in rows) < 0:
        raise GateError("Dispersión: se necesitan 3 o más puntos con valores no negativos")
    (tx, sx), (ty, sy) = nice(max(r[s.spec["x"]] for r in rows)), nice(max(r[s.spec["y"]] for r in rows))
    left, base, out = 76, 270, []
    for i in range(int(round(ty / sy)) + 1):
        y = base - i * sy / ty * 240
        out += [line(left, y, W - 10, y, s.c["linea"]), text(left - 8, y + 5, fmt(i * sy, ky), s.c["texto_suave"], 13, "end")]
    for i in range(int(round(tx / sx)) + 1):
        out.append(text(left + i * sx / tx * (W - 40 - left), base + 18, fmt(i * sx, kx), s.c["texto_suave"], 13, "middle"))
    for row in rows:
        x, y, label = left + row[s.spec["x"]] / tx * (W - 40 - left), base - row[s.spec["y"]] / ty * 240, s.name(row.get(s.spec.get("etiqueta"), ""))
        out.append('<circle cx="{:.1f}" cy="{:.1f}" r="5" fill="{}" stroke="{}" stroke-width="1.5"><title>{} {} / {}</title></circle>'.format(
            x, y, s.color(row.get(s.spec.get("etiqueta"))), s.c["superficie"], esc(label), esc(fmt(row[s.spec["x"]], kx)), esc(fmt(row[s.spec["y"]], ky))))
        if s.spec.get("etiqueta") and row[s.spec["etiqueta"]] == s.spec.get("destacar"):
            out.append(text(x + (9 if x < W - 130 else -9), y + 5, label, s.c["texto"], 14, "start" if x < W - 130 else "end", 600))
    out += [text((left + W) / 2, base + 38, s.spec["nombre_x"], s.c["texto_suave"], 13, "middle"), text(0, 14, s.spec["nombre_y"], s.c["texto_suave"], 13)]
    return s.done(W, base + 46, out)


def _single(rows, kind):
    if len(rows) != 1:
        raise GateError("{}: la consulta con 'where' debe dejar una sola fila".format(kind))
    return rows[0]


def waterfall(rows, s, _=None):
    row, steps, kind = _single(rows, "Cascada"), s.spec["columnas"], s.spec.get("format", "num")
    level, spans = 0.0, []
    for step in steps:
        amount = row[step["column"]]
        start = 0 if step.get("total") else level
        level = amount if step.get("total") else level + amount
        spans.append((step, amount, start, level))
    if abs(spans[-1][3] - spans[-2][3]) > max(0.01, abs(level) * 1e-6):
        raise GateError("Cascada: los pasos no llegan al total final")
    low, high = min(0, min(min(a, b) for _, _, a, b in spans)), max(max(a, b) for _, _, a, b in spans)
    # Solo los totales parten de cero; la escala siempre lo incluye.
    left, out = min(180, max(width_of(x["texto"]) for x in steps) + 12), []
    scale = (W - left - label_room(["+" + fmt(a, kind) for _, a, _, _ in spans])) / ((high - low) or 1)
    for i, (step, amount, start, end) in enumerate(spans):
        y, x = i * ROW + 7, left + (min(start, end) - low) * scale
        color = s.c["neutro"] if step.get("total") else s.c["positivo"] if amount >= 0 else s.c["negativo"]
        shown = ("+" if amount > 0 and not step.get("total") else "") + fmt(amount, kind)
        out += [text(0, y + 15, step["texto"], s.c["texto"], 14), rect(x, y, max(abs(end - start) * scale, 1.5), BAR, color, radius=2, title=step["texto"] + ": " + shown),
                text(left + (max(start, end) - low) * scale + 7, y + 15, shown, s.c["texto"], 14, weight=600)]
        if i + 1 < len(spans):
            out.append(line(left + (end - low) * scale, y + BAR, left + (end - low) * scale, y + ROW, s.c["neutro"]))
    return s.done(W, len(spans) * ROW + 4, out)


def funnel(rows, s, _=None):
    row, steps = _single(rows, "Embudo"), s.spec["columnas"]
    values = [row[c["column"]] for c in steps]
    if values[0] <= 0 or any(b > a for a, b in zip(values, values[1:])):
        raise GateError("Embudo: cada etapa debe ser igual o menor que la anterior")
    left, out, y = min(180, max(width_of(c["texto"]) for c in steps) + 12), [], 6
    for i, (step, amount) in enumerate(zip(steps, values)):
        size = amount / values[0] * (W - left - label_room([fmt(v, "int") for v in values]))
        out += [text(0, y + 17, step["texto"], s.c["texto"], 14), rect(left, y, size, 24, s.c["principal"], radius=3, title="{}: {}".format(step["texto"], fmt(amount, "int"))),
                text(left + size + 7, y + 17, fmt(amount, "int"), s.c["texto"], 14, weight=600)]
        if i + 1 < len(values):
            out.append(text(left + 4, y + 42, "↓ {} continúa".format(fmt(values[i + 1] / amount if amount else 0, "pct")), s.c["texto_suave"], 13))
        y += 52
    return s.done(W, y - 24, out)


def heatmap(rows, s, _=None):
    kind, columns = s.spec.get("format", "pct"), s.spec["columnas"]
    values = [r[c["column"]] for r in rows for c in columns if r[c["column"]] is not None]
    low, high = min(values), max(values)
    left = min(170, max(width_of(s.name(r[s.spec["fila"]])) for r in rows) + 14)
    w, out = (W - left) / len(columns), []
    base = [int(s.c["principal"][i:i + 2], 16) for i in (1, 3, 5)]
    out += [text(left + (i + 0.5) * w, 16, c["texto"], s.c["texto_suave"], 13, "middle") for i, c in enumerate(columns)]
    for j, row in enumerate(rows):
        y = 26 + j * 32
        out.append(text(0, y + 20, s.name(row[s.spec["fila"]]), s.c["texto"], 14))
        for i, c in enumerate(columns):
            v = row[c["column"]]
            share = 0.12 + 0.88 * (v - low) / ((high - low) or 1) if v is not None else 0
            color = "#" + "".join("{:02x}".format(int(255 + (b - 255) * share)) for b in base) if v is not None else s.c["fondo"]
            out += [rect(left + i * w + 1, y, w - 2, 30, color, radius=3), text(left + (i + 0.5) * w, y + 20, fmt(v, kind), ink_on(color), 14, "middle")]
    return s.done(W, 28 + len(rows) * 32, out)


def data_table(rows, s, _=None):
    columns = s.spec["columnas"]
    return table([c["texto"] for c in columns], [[s.name(r[c["column"]]) if c.get("format", "text") == "text" and r[c["column"]] is not None
                                                 else fmt(r[c["column"]], c.get("format", "text")) for c in columns] for r in rows])


# tipo: (campos obligatorios además de titulo, subtitulo y query; función; ocupa todo el ancho)
TYPES = {
    "barras": (("categoria", "valor"), bars, False), "lineas": (("x", "y"), lines, True),
    "apilada": (("categoria", "serie", "valor"), stacked, False), "histograma": (("valor",), histogram, False),
    "dispersion": (("x", "y", "nombre_x", "nombre_y"), scatter, False), "cascada": (("columnas",), waterfall, False),
    "embudo": (("columnas",), funnel, False), "calor": (("fila", "columnas"), heatmap, False), "tabla": (("columnas",), data_table, True),
}


def columns_used(spec):
    used = [spec[k] for k in ("categoria", "valor", "serie", "x", "y", "fila", "etiqueta", "column") if spec.get(k)]
    return used + list(spec.get("banda", [])) + [c["column"] for c in spec.get("columnas", [])]


def draw(rows, spec, brand, labels, reference=None):
    rows = [r for r in rows if all(r.get(k) == v for k, v in spec.get("where", {}).items())]
    absent = [c for c in columns_used(spec) if not rows or c not in rows[0]]
    if absent:
        raise GateError("'{}': sin filas o sin columnas {}".format(spec["titulo"], ", ".join(absent)))
    result = TYPES[spec["tipo"]][1](rows, Style(brand, labels, spec), reference)
    found = svg_problems(result) if result.startswith("<svg") else []
    if found:
        raise GateError("'{}': {}".format(spec["titulo"], "; ".join(found[:4])))
    return result
