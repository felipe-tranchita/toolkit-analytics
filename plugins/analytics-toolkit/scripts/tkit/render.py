"""Tablero HTML autocontenido (sin red ni librerías) a partir de datos aprobados."""
import glob
import html
import os

from .case import ORDER, fingerprint, read_json, require, status, write_text
from .intake import check as intake_check
from .review import fmt, resolve
from .sql import load_result

NAMES = {"paid_search": "Búsqueda paga", "paid_social": "Social pago", "organic": "Orgánico",
         "referral": "Referidos", "partners": "Alianzas"}
CSS = """
:root{color-scheme:light;--page:#f6f6f4;--surface:#fff;--ink:#191919;--ink2:#5c5c5c;--line:#e4e3df;
--s1:#257de0;--muted:#b9b8b2;--good:#0b7a19;--warn:#8a5a00;--bad:#b3261e;--heat:37,125,224}
@media (prefers-color-scheme:dark){:root{color-scheme:dark;--page:#111;--surface:#191919;--ink:#efefef;--ink2:#a5a5a5;
--line:#2e2e2e;--s1:#338ced;--muted:#5a5a56;--good:#4cc75c;--warn:#e0a63a;--bad:#f07a72;--heat:51,140,237}}
*{box-sizing:border-box}body{margin:0;background:var(--page);color:var(--ink);font:15px/1.5 system-ui,-apple-system,"Segoe UI",sans-serif}
main{max-width:1060px;margin:0 auto;padding:24px 20px 60px}h1{font-size:26px;margin:4px 0}h2{font-size:18px;margin:34px 0 10px}
h3{font-size:15px;margin:0 0 6px}p{margin:6px 0}.sub{color:var(--ink2)}.tag{display:inline-block;border:1px solid var(--line);border-radius:99px;padding:2px 10px;font-size:12px;color:var(--ink2)}
.grid{display:grid;gap:12px;grid-template-columns:repeat(auto-fit,minmax(200px,1fr))}.wide{grid-template-columns:repeat(auto-fit,minmax(440px,1fr))}
@media(max-width:520px){.wide{grid-template-columns:1fr}}
.card{background:var(--surface);border:1px solid var(--line);border-radius:10px;padding:14px 16px;min-width:0}
.big{font-size:28px;font-weight:650;font-variant-numeric:tabular-nums}
.gate{border-top:4px solid var(--muted)}.gate.aprobada{border-top-color:var(--good)}.gate.vencida,.gate.rechazada{border-top-color:var(--bad)}
.state{font-weight:650}.aprobada .state{color:var(--good)}.pendiente .state{color:var(--warn)}.vencida .state,.rechazada .state{color:var(--bad)}
.watermark{background:#8a5a00;color:#fff;padding:8px 14px;border-radius:8px;font-weight:650}
table{width:100%;border-collapse:collapse;font-size:13px;font-variant-numeric:tabular-nums}th,td{padding:6px 8px;border-bottom:1px solid var(--line);text-align:right}
th{color:var(--ink2);font-weight:600}th:first-child,td:first-child{text-align:left}.text th,.text td{text-align:left;vertical-align:top}.scroll{overflow-x:auto}
svg{width:100%;height:auto;display:block}svg text{fill:var(--ink2);font-size:12px}svg text.val{fill:var(--ink);font-weight:600}
details{margin:6px 0}summary{cursor:pointer}pre{background:var(--page);border:1px solid var(--line);border-radius:8px;padding:10px;overflow-x:auto;font-size:12px}
"""


def esc(value):
    return html.escape(str(value))


def name(channel):
    return NAMES.get(channel, channel)


def bars(rows, column, kind, highlight, reference=None, label=""):
    rows = sorted(rows, key=lambda r: -(r[column] or 0))
    top = max([r[column] or 0 for r in rows] + [reference or 0]) or 1
    left, width, step = 120, 270, 34
    height = step * len(rows) + 22
    out = ['<svg viewBox="0 0 480 {}" role="img" aria-label="{}">'.format(height, esc(label))]
    for index, row in enumerate(rows):
        y, size = index * step + 6, max((row[column] or 0) / top * width, 1)
        color = "var(--s1)" if row["channel"] == highlight else "var(--muted)"
        out.append('<g><title>{0}: {1}</title><text x="0" y="{2}">{0}</text>'.format(
            esc(name(row["channel"])), esc(fmt(row[column], kind)), y + 15))
        out.append('<rect x="{}" y="{}" width="{:.1f}" height="20" rx="4" fill="{}"/>'.format(left, y, size, color))
        out.append('<text class="val" x="{:.1f}" y="{}">{}</text></g>'.format(left + size + 6, y + 15, esc(fmt(row[column], kind))))
    if reference:
        x = left + reference / top * width
        out.append('<line x1="{0:.1f}" x2="{0:.1f}" y1="0" y2="{1}" stroke="var(--ink2)" stroke-dasharray="4 3"/>'
                   '<text x="{0:.1f}" y="{2}" text-anchor="middle">referencia {3}</text>'.format(
                       x, height - 18, height - 4, esc(fmt(reference, kind))))
    return "".join(out) + "</svg>"


def lines(rows, highlight, column="activation_rate"):
    months = sorted({r["month"] for r in rows})
    channels = sorted({r["channel"] for r in rows}, key=lambda c: c == highlight)
    top = max(1, -(-int(max(r[column] or 0 for r in rows) * 100) // 20)) / 5
    width, height, left, bottom = 960, 260, 46, 26

    def x(i):
        return left + i * (width - left - 130) / max(len(months) - 1, 1)

    def y(v):
        return 10 + (1 - v / top) * (height - bottom - 10)

    out = ['<svg viewBox="0 0 {} {}" role="img" aria-label="Activación mensual por canal">'.format(width, height)]
    for tick in range(int(round(top * 5)) + 1):
        value = tick / 5
        out.append('<line x1="{}" x2="{}" y1="{y:.1f}" y2="{y:.1f}" stroke="var(--line)"/>'
                   '<text x="0" y="{t:.1f}">{v:.0f} %</text>'.format(left, width - 130, y=y(value), t=y(value) + 4, v=value * 100))
    for i, month in enumerate(months):
        out.append('<text x="{:.1f}" y="{}" text-anchor="middle">{}</text>'.format(x(i), height - 6, esc(month)))
    for channel in channels:
        series = {r["month"]: r[column] for r in rows if r["channel"] == channel and r[column] is not None}
        points = [(x(months.index(m)), y(series[m]), m, series[m]) for m in months if m in series]
        color = "var(--s1)" if channel == highlight else "var(--muted)"
        out.append('<polyline fill="none" stroke="{}" stroke-width="{}" points="{}"/>'.format(
            color, 3 if channel == highlight else 1.5, " ".join("{:.1f},{:.1f}".format(p[0], p[1]) for p in points)))
        for px, py, month, value in points:
            out.append('<circle cx="{:.1f}" cy="{:.1f}" r="4" fill="{}" stroke="var(--surface)" stroke-width="2">'
                       '<title>{} {}: {}</title></circle>'.format(px, py, color, esc(name(channel)), month, fmt(value, "pct")))
        if channel == highlight and points:
            out.append('<text class="val" x="{:.1f}" y="{:.1f}">{}</text>'.format(
                points[-1][0] + 8, points[-1][1] + 4, esc(name(channel))))
    return "".join(out) + "</svg>"


def table(headers, rows, css=""):
    head = "".join("<th>{}</th>".format(esc(h)) for h in headers)
    body = "".join("<tr>" + "".join(c if c.startswith("<td") else "<td>{}</td>".format(esc(c)) for c in r) + "</tr>"
                   for r in rows)
    return '<div class="scroll"><table class="{}"><thead><tr>{}</tr></thead><tbody>{}</tbody></table></div>'.format(css, head, body)


def heat(value):
    if value is None:
        return "<td>s/d</td>"
    return '<td style="background:rgba(var(--heat),{:.2f})">{}</td>'.format(max(0, (value - 0.6)) * 0.9, fmt(value, "pct"))


def render(case):
    require(case, "G1", "G2", "G3")
    metrics = read_json(os.path.join(case, "metricas.json"))
    findings = read_json(os.path.join(case, "hallazgos.json"))
    gates = status(case)
    funnel = load_result(case, "01_funnel_by_channel")
    units = load_result(case, "02_unit_economics")
    trend = load_result(case, "03_monthly_trend")
    cohorts = load_result(case, "04_cohorts")
    totals = load_result(case, "06_totals")[0]
    highlight = findings.get("canal_destacado", "")
    title = findings.get("titulo", "Tablero")

    out = ['<!doctype html><html lang="es"><head><meta charset="utf-8">'
           '<meta name="viewport" content="width=device-width,initial-scale=1">'
           "<title>{}</title><style>{}</style></head><body><main>".format(esc(title), CSS)]
    if any(g.get("simulated") for g in gates.values()):
        out.append('<p class="watermark">EJEMPLO DE INSTALACIÓN: aprobaciones simuladas. No usar para decidir.</p>')
    out.append('<span class="tag">{}</span><h1>{}</h1><p>{}</p>'.format(
        esc(metrics.get("dataset_note", "")), esc(title),
        esc(resolve(case, findings.get("resumen", ""), findings.get("evidencia", {})))))

    out.append("<h2>Compuertas humanas</h2><div class='grid'>")
    for gate in ORDER:
        info = gates[gate]
        detail = "{} · {}<br>huella {}".format(esc(info.get("by", "")), esc(info.get("at", "")), esc(info.get("hash", ""))) \
            if info.get("by") else ("Sin publicar ni enviar: requiere aprobación" if gate == "G4" else "Sin decisión")
        out.append('<div class="card gate {0}"><h3>{1} · {2}</h3><div class="state">{3}</div><div class="sub">{4}</div></div>'.format(
            info["state"], gate, esc(info["label"]), esc(info["state"].capitalize()), detail))
    out.append("</div>")

    out.append("<h2>Panorama 2026, cohortes enero a septiembre</h2><div class='grid'>")
    for label, value in (("Leads", fmt(totals["leads"], "int")), ("Clientes pagos nuevos", fmt(totals["paid"], "int")),
                         ("CAC combinado", fmt(totals["cac"], "usd")), ("Registro a pago", fmt(totals["paid_rate"], "pct"))):
        out.append('<div class="card"><div class="sub">{}</div><div class="big">{}</div></div>'.format(label, value))
    out.append("</div>")

    out.append("<h2>Hallazgos</h2><div class='grid wide'>")
    for item in findings["hallazgos"]:
        out.append('<div class="card"><h3>{}</h3><p>{}</p><p class="sub">Confianza {}. Límite: {}</p></div>'.format(
            esc(resolve(case, item["titulo"], item["evidencia"])), esc(resolve(case, item["texto"], item["evidencia"])),
            esc(item["confianza"]), esc(item["limitacion"])))
    out.append("</div><h2>Recomendaciones para decidir</h2><div class='card'><ol>")
    for item in findings.get("recomendaciones", []):
        out.append("<li>{}</li>".format(esc(resolve(case, item["texto"], item.get("evidencia", {})))))
    out.append("</ol></div>")

    out.append("<h2>Canales</h2><div class='grid wide'>")
    for heading, chart in (("LTV / CAC", bars(units, "ltv_cac", "ratio", highlight, 3, "LTV sobre CAC por canal")),
                           ("Conversión registro a pago (60 días)", bars(funnel, "paid_rate", "pct", highlight, None, "Conversión a pago por canal"))):
        out.append('<div class="card"><h3>{}</h3>{}</div>'.format(heading, chart))
    out.append("</div><div class='card' style='margin-top:12px'><h3>Activación mensual (14 días), con {} resaltado</h3>{}</div>".format(
        esc(name(highlight)), lines(trend, highlight)))

    out.append("<h2>Embudo y unit economics</h2><div class='card'>")
    by_channel = {u["channel"]: u for u in units}
    rows = []
    for row in funnel:
        u = by_channel.get(row["channel"], {})
        rows.append([name(row["channel"]), fmt(row["leads"], "int"), fmt(row["signups"], "int"),
                     fmt(row["activated"], "int"), fmt(row["paid"], "int"), fmt(u.get("cac"), "usd"),
                     fmt(u.get("arpa"), "usd"), fmt(u.get("monthly_churn"), "pct"), fmt(u.get("ltv"), "usd"),
                     fmt(u.get("payback_months"), "months"), fmt(u.get("ltv_cac"), "ratio")])
    out.append(table(["Canal", "Leads", "Registros", "Activados", "Pagos", "CAC", "ARPA", "Churn mensual", "LTV",
                      "Payback", "LTV/CAC"], rows) + "</div>")

    out.append("<h2>Retención por cohorte de pago</h2><div class='card'>")
    out.append(table(["Cohorte", "Clientes", "30 días", "60 días", "90 días"],
                     [[c["cohort"], fmt(c["customers"], "int"), heat(c["retention_m1"]), heat(c["retention_m2"]),
                       heat(c["retention_m3"])] for c in cohorts]) + "</div>")

    out.append("<h2>Supuestos y limitaciones</h2><div class='grid wide'>")
    pending = ["Por confirmar. " + a for a in intake_check(case)[1]]
    for heading, items in (("Supuestos", findings.get("supuestos", []) + pending),
                           ("Limitaciones", findings.get("limitaciones", []))):
        out.append('<div class="card"><h3>{}</h3><ul>{}</ul></div>'.format(
            heading, "".join("<li>{}</li>".format(esc(t)) for t in items)))
    out.append("</div><h2>Definiciones aprobadas</h2><div class='card'>")
    out.append(table(["Métrica", "Definición", "Fórmula", "Dueño"],
                     [[m["nombre"], m["definicion"], m["formula"], m["dueno"]] for m in metrics["metricas"]], "text") + "</div>")

    out.append("<h2>Trazabilidad</h2><div class='card'><p class='sub'>Fuentes: {}</p>".format(
        esc("; ".join(metrics.get("fuentes", [])))))
    out.append("<p class='sub'>Huella de datos limpios: {}</p>".format(fingerprint(case, ["datos/limpios/*.csv"])[0]))
    for path in sorted(glob.glob(os.path.join(case, "consultas", "*.sql"))):
        with open(path, encoding="utf-8") as handle:
            out.append("<details><summary>{}</summary><pre>{}</pre></details>".format(
                esc(os.path.basename(path)), esc(handle.read())))
    for label, filename in (("Bitácora de limpieza", "bitacora_limpieza.md"), ("Revisión automática", "revision.md"),
                            ("Registro de decisiones", "decisiones.md")):
        with open(os.path.join(case, filename), encoding="utf-8") as handle:
            out.append("<details><summary>{}</summary><pre>{}</pre></details>".format(label, esc(handle.read())))
    out.append("</div></main></body></html>")
    target = os.path.join(case, "entregables", "tablero.html")
    write_text(target, "".join(out))
    return target
