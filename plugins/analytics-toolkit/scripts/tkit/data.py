"""Datos sintéticos, perfilado y limpieza declarativa."""
import csv
import datetime
import glob
import os
import random

from .case import GateError, read_json, write_text

CUTOFF = datetime.date(2026, 11, 30)
CHANNELS = {
    # leads/mes, gasto/mes, visitas/mes, lead→registro, registro→activado, activado→pago, churn mensual
    "paid_search": (190, 5200, 4200, 0.42, 0.48, 0.34, 0.035),
    "paid_social": (210, 4200, 7800, 0.36, 0.44, 0.27, 0.060),
    "organic":     (200, 1500, 9000, 0.40, 0.50, 0.30, 0.030),
    "referral":    (70,  900,  900,  0.55, 0.60, 0.40, 0.020),
    "partners":    (60,  1600, 800,  0.48, 0.52, 0.36, 0.025),
}
CAMPAIGNS = {"paid_search": "search_intencion", "paid_social": "social_pymes", "organic": "contenido",
             "referral": "programa_referidos", "partners": "alianzas_contables"}
SIZES = (("1-10", 0.62, 29), ("11-50", 0.30, 79), ("51-200", 0.08, 199))
VARIANTS = {"paid_social": ["Paid Social", "paid-social"], "paid_search": ["PaidSearch", "Paid Search"],
            "organic": ["Organic "], "referral": ["Referral"]}
LEAD_FIELDS = ["lead_id", "created_date", "channel", "campaign", "company_size", "is_test",
               "signup_date", "activated_date", "paid_date", "mrr_usd", "churned_date"]


def write_csv(path, fields, rows):
    os.makedirs(os.path.dirname(os.path.abspath(path)), exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def read_csv(path):
    with open(path, encoding="utf-8", newline="") as handle:
        return list(csv.DictReader(handle))


def generate(out_dir, seed=42):
    """Embudo de un SaaS para pymes, cohortes 2026-01 a 2026-09, con defectos a propósito."""
    rng = random.Random(seed)
    leads, spend, number = [], [], 0
    for month in range(1, 10):
        for channel, (volume, cost, visits, p_signup, p_active, p_paid, churn) in CHANNELS.items():
            campaign = CAMPAIGNS[channel]
            if channel == "paid_social" and month >= 7:
                # La historia: campaña amplia en Q3, más volumen y peor calidad.
                volume, cost, visits = volume * 1.9, cost * 1.8, visits * 2.2
                p_active, p_paid, campaign = 0.24, 0.21, "alcance_amplio_q3"
            volume = int(round(volume * rng.uniform(0.92, 1.08)))
            spend.append({"month": "2026-{:02d}".format(month), "channel": channel,
                          "spend_usd": int(round(cost * rng.uniform(0.95, 1.05))),
                          "visits": int(round(visits * rng.uniform(0.93, 1.07)))})
            for _ in range(volume):
                number += 1
                pick, total = rng.random(), 0.0
                for size, share, price in SIZES:
                    total += share
                    if pick <= total:
                        break
                row = dict.fromkeys(LEAD_FIELDS, "")
                created = datetime.date(2026, month, rng.randint(1, 28))
                row.update(lead_id="L{:05d}".format(number), created_date=created.isoformat(),
                           channel=channel, campaign=campaign, company_size=size, is_test=0)
                if rng.random() < p_signup:
                    signup = created + datetime.timedelta(days=rng.randint(0, 6))
                    row["signup_date"] = signup.isoformat()
                    if rng.random() < p_active:
                        active = signup + datetime.timedelta(days=rng.randint(0, 13))
                        row["activated_date"] = active.isoformat()
                        if rng.random() < p_paid:
                            paid = active + datetime.timedelta(days=rng.randint(1, 30))
                            row["paid_date"] = paid.isoformat()
                            row["mrr_usd"] = price
                            current = paid
                            while True:
                                current += datetime.timedelta(days=30)
                                if current > CUTOFF:
                                    break
                                if rng.random() < churn:
                                    row["churned_date"] = current.isoformat()
                                    break
                leads.append(row)
    # Defectos de calidad.
    for row in leads:
        if row["channel"] in VARIANTS and rng.random() < 0.04:
            row["channel"] = rng.choice(VARIANTS[row["channel"]])
        if rng.random() < 0.03:
            row["company_size"] = ""
        if row["paid_date"] and rng.random() < 0.012:
            row["paid_date"] = (datetime.date.fromisoformat(row["signup_date"]) -
                                datetime.timedelta(days=rng.randint(1, 5))).isoformat()
        if rng.random() < 0.004:
            row["is_test"] = 1
    leads += [dict(rng.choice(leads)) for _ in range(int(len(leads) * 0.015))]
    write_csv(os.path.join(out_dir, "leads.csv"), LEAD_FIELDS, leads)
    write_csv(os.path.join(out_dir, "spend.csv"), ["month", "channel", "spend_usd", "visits"], spend)
    return {"leads.csv": len(leads), "spend.csv": len(spend)}


def profile(case):
    """Perfilado de solo lectura de datos/raw."""
    paths = sorted(glob.glob(os.path.join(case, "datos", "raw", "*.csv")))
    if not paths:
        raise GateError("No hay archivos CSV en datos/raw")
    lines = ["# Perfil de datos", ""]
    for path in paths:
        rows = read_csv(path)
        name = os.path.basename(path)
        columns = list(rows[0].keys()) if rows else []
        exact = len(rows) - len({tuple(r.values()) for r in rows})
        lines += ["## {} ({} filas, {} filas repetidas exactas)".format(name, len(rows), exact), "",
                  "| columna | nulos | distintos | mínimo | máximo | valores (si son pocos) |",
                  "|---|---|---|---|---|---|"]
        for column in columns:
            values = [r[column] for r in rows if r[column] != ""]
            distinct = sorted(set(values))
            try:
                ordered = sorted(distinct, key=float)
            except ValueError:
                ordered = distinct
            common = ""
            if 0 < len(distinct) <= 20:
                common = ", ".join("`{}` ({})".format(v, values.count(v)) for v in distinct)
            lines.append("| {} | {} | {} | {} | {} | {} |".format(
                column, len(rows) - len(values), len(distinct),
                ordered[0] if ordered else "", ordered[-1] if ordered else "", common))
        dates = [c for c in columns if c.endswith("_date")]
        for first, second in zip(dates, dates[1:]):
            bad = sum(1 for r in rows if r[first] and r[second] and r[second] < r[first])
            if bad:
                lines.append("\n- Posible incoherencia: {} filas con `{}` anterior a `{}`.".format(bad, second, first))
        lines.append("")
    report = "\n".join(lines)
    write_text(os.path.join(case, "perfil.md"), report)
    return report


def clean(case):
    """Aplica limpieza.json a una copia de los crudos y deja bitácora."""
    rules = read_json(os.path.join(case, "limpieza.json"))["tables"]
    log = ["# Bitácora de limpieza", "", "Los archivos de `datos/raw` no se modifican.", ""]
    for path in sorted(glob.glob(os.path.join(case, "datos", "raw", "*.csv"))):
        table = os.path.splitext(os.path.basename(path))[0]
        rows = read_csv(path)
        fields = list(rows[0].keys())
        spec = rules.get(table, {})
        log += ["## " + table, "", "| regla | filas afectadas |", "|---|---|", "| filas de entrada | {} |".format(len(rows))]
        for column, mapping in spec.get("normalize", {}).items():
            changed = 0
            for row in rows:
                if row[column] in mapping:
                    row[column], changed = mapping[row[column]], changed + 1
            log.append("| normalizar `{}` | {} |".format(column, changed))
        for column, value in spec.get("fill", {}).items():
            changed = 0
            for row in rows:
                if row[column] == "":
                    row[column], changed = value, changed + 1
            log.append("| rellenar `{}` vacío con `{}` | {} |".format(column, value, changed))
        keys = spec.get("dedupe_on")
        if keys:
            seen, unique = set(), []
            for row in rows:
                key = tuple(row[k] for k in keys)
                if key not in seen:
                    seen.add(key)
                    unique.append(row)
            log.append("| eliminar duplicados por {} | {} |".format(", ".join(keys), len(rows) - len(unique)))
            rows = unique
        for rule in spec.get("drop_if", []):
            kept = [r for r in rows if r[rule["column"]] != rule["equals"]]
            log.append("| excluir: {} | {} |".format(rule["reason"], len(rows) - len(kept)))
            rows = kept
        for rule in spec.get("drop_if_before", []):
            kept = [r for r in rows if not (r[rule["column"]] and r[rule["before"]]
                                            and r[rule["column"]] < r[rule["before"]])]
            log.append("| excluir: {} | {} |".format(rule["reason"], len(rows) - len(kept)))
            rows = kept
        log += ["| filas de salida | {} |".format(len(rows)), ""]
        write_csv(os.path.join(case, "datos", "limpios", table + ".csv"), fields, rows)
    report = "\n".join(log)
    write_text(os.path.join(case, "bitacora_limpieza.md"), report)
    return report
