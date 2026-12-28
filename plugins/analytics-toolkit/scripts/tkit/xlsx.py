"""Libros de Excel con biblioteca estándar: escribe los resultados aprobados y lee hojas como tablas."""
import datetime
import os
import re
import unicodedata
import xml.etree.ElementTree as ET
import zipfile
from xml.sax.saxutils import escape

from .case import GateError, ORDER, find, read_json, status
from .data import write_csv
from .sql import NAME
from .theme import load

MAIN = "http://schemas.openxmlformats.org/spreadsheetml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PACK = "http://schemas.openxmlformats.org/package/2006/relationships"
KIND = "application/vnd.openxmlformats-officedocument.spreadsheetml."
HEAD = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
MAX_UNPACKED = 200 * 1024 * 1024
# unidad de la métrica: formato de Excel
UNITS = {"int": "#,##0", "num": "#,##0.0", "dec": "#,##0.00", "pct": "0.0%", "pp": "0.0%", "usd": '"US$" #,##0', "ratio": '0.0"×"',
         "months": '0.0" meses"', "minutes": '0.0" min"'}
STYLES = {unit: index for index, unit in enumerate(UNITS, 3)}  # 0 normal, 1 encabezado, 2 texto ajustado


def column_name(index):
    name = ""
    while index:
        index, rest = divmod(index - 1, 26)
        name = chr(65 + rest) + name
    return name


def _cell(ref, value, style):
    if value is None or value == "":
        return ""
    if isinstance(value, bool) or not isinstance(value, (int, float)):
        # Texto en línea: Excel nunca lo interpreta como fórmula.
        clean = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", str(value))
        return '<c r="{}" s="{}" t="inlineStr"><is><t xml:space="preserve">{}</t></is></c>'.format(ref, style, escape(clean))
    return '<c r="{}" s="{}"><v>{!r}</v></c>'.format(ref, style, value)


def _sheet(columns, rows, units, wide=False):
    widths = []
    for i, name in enumerate(columns):
        longest = max([len(str(name))] + [len(str(r[i])) for r in rows[:200] if r[i] is not None])
        widths.append('<col min="{0}" max="{0}" width="{1}" customWidth="1"/>'.format(i + 1, min(max(longest + 2, 10), 70 if wide else 40)))
    out = ["<row r=\"1\">{}</row>".format("".join(_cell(column_name(i) + "1", c, 1) for i, c in enumerate(columns, 1)))]
    for number, row in enumerate(rows, 2):
        out.append('<row r="{}">{}</row>'.format(number, "".join(
            _cell(column_name(i) + str(number), v, STYLES.get(units.get(columns[i - 1]), 0) if isinstance(v, (int, float)) else 2 if wide else 0)
            for i, v in enumerate(row, 1))))
    area = "A1:{}{}".format(column_name(len(columns)), len(rows) + 1)
    return ('{}<worksheet xmlns="{}"><sheetViews><sheetView workbookViewId="0"><pane ySplit="1" topLeftCell="A2" activePane="bottomLeft" state="frozen"/>'
            '</sheetView></sheetViews><cols>{}</cols><sheetData>{}</sheetData><autoFilter ref="{}"/></worksheet>').format(HEAD, MAIN, "".join(widths), "".join(out), area)


def _styles(color, ink):
    formats = "".join('<numFmt numFmtId="{}" formatCode="{}"/>'.format(164 + i, escape(c, {'"': "&quot;"})) for i, c in enumerate(UNITS.values()))
    cells = ('<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0"/><xf numFmtId="0" fontId="1" fillId="2" borderId="0" xfId="0" applyFont="1" applyFill="1"/>'
             '<xf numFmtId="0" fontId="0" fillId="0" borderId="0" xfId="0" applyAlignment="1"><alignment vertical="top" wrapText="1"/></xf>')
    cells += "".join('<xf numFmtId="{}" fontId="0" fillId="0" borderId="0" xfId="0" applyNumberFormat="1"/>'.format(164 + i) for i in range(len(UNITS)))
    return ('{}<styleSheet xmlns="{}"><numFmts count="{}">{}</numFmts><fonts count="2"><font><sz val="11"/><name val="Calibri"/></font><font><b/><sz val="11"/>'
            '<color rgb="FF{}"/><name val="Calibri"/></font></fonts><fills count="3"><fill><patternFill patternType="none"/></fill><fill><patternFill patternType="gray125"/></fill>'
            '<fill><patternFill patternType="solid"><fgColor rgb="FF{}"/></patternFill></fill></fills><borders count="1"><border/></borders>'
            '<cellStyleXfs count="1"><xf/></cellStyleXfs><cellXfs count="{}">{}</cellXfs></styleSheet>').format(
                HEAD, MAIN, len(UNITS), formats, ink[1:].upper(), color[1:].upper(), 3 + len(UNITS), cells)


def _sheet_names(names):
    result = []
    for name in names:
        base = re.sub(r"[\[\]:*?/\\']", " ", name)[:31].strip() or "Hoja"
        final, number = base, 2
        while final.lower() in [r.lower() for r in result]:
            final, number = "{} {}".format(base[:28], number), number + 1
        result.append(final)
    return result


def write_workbook(path, sheets, color="#1b64be", ink="#ffffff"):
    """sheets: [(nombre, columnas, filas, {columna: unidad}, ancho)]."""
    names = _sheet_names([s[0] for s in sheets])
    ids = range(1, len(sheets) + 1)
    files = {
        "[Content_Types].xml": '{}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types"><Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
                               '<Default Extension="xml" ContentType="application/xml"/><Override PartName="/xl/workbook.xml" ContentType="{}sheet.main+xml"/><Override PartName="/xl/styles.xml" ContentType="{}styles+xml"/>{}</Types>'.format(
                                   HEAD, KIND, KIND, "".join('<Override PartName="/xl/worksheets/sheet{}.xml" ContentType="{}worksheet+xml"/>'.format(i, KIND) for i in ids)),
        "_rels/.rels": '{}<Relationships xmlns="{}"><Relationship Id="rId1" Type="{}/officeDocument" Target="xl/workbook.xml"/></Relationships>'.format(HEAD, PACK, REL),
        "xl/workbook.xml": '{}<workbook xmlns="{}" xmlns:r="{}"><sheets>{}</sheets></workbook>'.format(HEAD, MAIN, REL, "".join(
            '<sheet name="{}" sheetId="{}" r:id="rId{}"/>'.format(escape(n, {'"': "&quot;"}), i, i) for i, n in zip(ids, names))),
        "xl/_rels/workbook.xml.rels": '{}<Relationships xmlns="{}">{}<Relationship Id="rId{}" Type="{}/styles" Target="styles.xml"/></Relationships>'.format(
            HEAD, PACK, "".join('<Relationship Id="rId{0}" Type="{1}/worksheet" Target="worksheets/sheet{0}.xml"/>'.format(i, REL) for i in ids), len(sheets) + 1, REL),
        "xl/styles.xml": _styles(color, ink)}
    for i, (_, columns, rows, units, wide) in zip(ids, sheets):
        files["xl/worksheets/sheet{}.xml".format(i)] = _sheet(columns, rows, units, wide)
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as book:
        for name, content in files.items():
            # Fecha fija: el mismo contenido produce el mismo archivo.
            book.writestr(zipfile.ZipInfo(name, (2026, 1, 1, 0, 0, 0)), content.encode("utf-8"), zipfile.ZIP_DEFLATED)


def render_workbook(case):
    from .render import source_line
    from .theme import ink_on
    brand, answers = load(case)["colores"], read_json(os.path.join(case, "caso.json"))["entrevista"]
    metrics = read_json(os.path.join(case, "metricas.json"), {}).get("metricas", [])
    units, gates = {c: m["unidad"] for m in metrics for c in m.get("columns", [])}, status(case)
    results = [read_json(os.path.join(case, p)) for p in find(case, "resultados/*.json")]
    about = [["Pregunta", answers["pregunta"]], ["Decisión", answers["decision"]], ["Trazabilidad", source_line(case)]]
    if any(g.get("simulated") for g in gates.values()):
        about.insert(0, ["AVISO", "Ejemplo con aprobaciones simuladas. No usar para decidir."])
    about += [["{} {}".format(g, gates[g]["label"]), "{} por {} el {}".format(gates[g]["state"], gates[g]["by"], gates[g]["at"])] for g in ORDER if gates[g].get("by")]
    sheets = [("Léeme", ["Tema", "Detalle"], about, {}, True)]
    if metrics:
        sheets.append(("Definiciones", ["Métrica", "Columnas", "Definición", "Fórmula", "Grano", "Dueño"],
                       [[m["nombre"], ", ".join(m["columns"]), m["definicion"], m["formula"], m["grano"], m["dueno"]] for m in metrics], {}, True))
    sheets += [(r["consulta"], r["columns"], r["rows"], units, False) for r in results]
    target = os.path.join(case, "entregables", "resultados.xlsx")
    write_workbook(target, sheets, brand["principal"], ink_on(brand["principal"]))
    return target


def _xml(book, name):
    content = book.read(name)
    if b"<!DOCTYPE" in content[:2000]:
        raise GateError("Excel no admitido: contiene una declaración externa")
    return ET.fromstring(content)


def _date_styles(book):
    if "xl/styles.xml" not in book.namelist():
        return set()
    root, tag = _xml(book, "xl/styles.xml"), "{" + MAIN + "}"
    custom = {n.get("numFmtId"): re.sub(r'"[^"]*"|\[[^\]]*\]', "", n.get("formatCode", "")) for n in root.iter(tag + "numFmt")}
    dates = {str(i) for i in list(range(14, 18)) + [22]} | {k for k, code in custom.items() if re.search("[yd]", code, re.I)}
    block = root.find(tag + "cellXfs")
    return {i for i, xf in enumerate(block if block is not None else []) if xf.get("numFmtId") in dates}


def _day(serial, shift):
    moment = datetime.datetime(1904 if shift else 1899, 1 if shift else 12, 1 if shift else 30) + datetime.timedelta(days=float(serial))
    return moment.date().isoformat() if moment.time() == datetime.time() else moment.isoformat(sep=" ", timespec="seconds")


def read_workbook(path):
    """{hoja: [[texto]]}. Usa los valores guardados; no calcula fórmulas."""
    tag, output = "{" + MAIN + "}", {}
    try:
        with zipfile.ZipFile(path) as book:
            if sum(i.file_size for i in book.infolist()) > MAX_UNPACKED:
                raise GateError("Excel demasiado grande: exporta la hoja a CSV")
            shared = []
            if "xl/sharedStrings.xml" in book.namelist():
                shared = ["".join(t.text or "" for t in item.iter(tag + "t")) for item in _xml(book, "xl/sharedStrings.xml").iter(tag + "si")]
            dates, root = _date_styles(book), _xml(book, "xl/workbook.xml")
            settings = root.find(tag + "workbookPr")
            shift = settings is not None and settings.get("date1904") in ("1", "true")
            links = {r.get("Id"): r.get("Target") for r in _xml(book, "xl/_rels/workbook.xml.rels")}
            for sheet in root.iter(tag + "sheet"):
                target = links[sheet.get("{" + REL + "}id")]
                rows = []
                for row in _xml(book, target.lstrip("/") if target.startswith("/") else "xl/" + target).iter(tag + "row"):
                    line = []
                    for position, node in enumerate(row.iter(tag + "c"), 1):
                        letters = re.match(r"[A-Z]+", node.get("r", ""))
                        index = 0
                        for letter in letters.group(0) if letters else "":
                            index = index * 26 + ord(letter) - 64
                        line += [""] * ((index or position) - 1 - len(line))
                        value, kind = node.find(tag + "v"), node.get("t")
                        content = "" if value is None else value.text or ""
                        if kind == "s" and content:
                            content = shared[int(content)]
                        elif kind == "inlineStr":
                            content = "".join(t.text or "" for t in node.iter(tag + "t"))
                        elif content and kind in (None, "n") and int(node.get("s", 0)) in dates:
                            content = _day(content, shift)
                        elif kind == "e":
                            content = ""
                        line.append(content)
                    if any(line):
                        rows.append(line)
                output[sheet.get("name")] = rows
    except (zipfile.BadZipFile, KeyError, ET.ParseError, ValueError, IndexError) as error:
        raise GateError("No se pudo leer el Excel ({}): guárdalo de nuevo como .xlsx".format(error))
    return output


def table_name(text):
    """Nombre válido para SQL: sin tildes, espacios ni signos."""
    plain = unicodedata.normalize("NFKD", str(text)).encode("ascii", "ignore").decode("ascii").lower()
    name = re.sub(r"[^a-z0-9]+", "_", plain).strip("_")
    return "c_" + name if name[:1].isdigit() else name


def import_sheet(case, path, sheet, name=None):
    """Copia una hoja a datos/raw. La primera fila son los encabezados. Nunca reemplaza un crudo existente."""
    book = read_workbook(path)
    if sheet not in book:
        raise GateError("La hoja '{}' no existe. Hay: {}".format(sheet, ", ".join(book)))
    rows = book[sheet]
    if len(rows) < 2:
        raise GateError("La hoja '{}' no tiene datos bajo sus encabezados".format(sheet))
    fields = [table_name(c) for c in rows[0]]
    if not all(NAME.match(f) for f in fields) or len(set(fields)) != len(fields):
        raise GateError("Los encabezados de '{}' están vacíos o repetidos: deja una sola fila de encabezados".format(sheet))
    table = table_name(name or sheet)
    target = os.path.join(case, "datos", "raw", table + ".csv")
    if os.path.exists(target):
        raise GateError("Ya existe {}: usa --name con otro nombre".format(target))
    if any(len(r) > len(fields) for r in rows[1:]):
        raise GateError("Hay datos fuera de los encabezados en '{}'".format(sheet))
    write_csv(target, fields, [dict(zip(fields, r + [""] * (len(fields) - len(r)))) for r in rows[1:]])
    return target
