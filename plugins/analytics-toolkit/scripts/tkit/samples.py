"""Generadores de datos sintéticos de los casos de ejemplo. Semilla fija."""
import datetime
import os
import random

from .data import write_csv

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


def growth_funnel(out_dir, seed=42):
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


def orders_model(out_dir, seed=7):
    """Ventas de una tienda: líneas de pedido, productos y clientes que cambian de segmento."""
    rng, start = random.Random(seed), datetime.date(2026, 1, 1)
    products = [{"product_id": "P{:02d}".format(i), "product_name": "Producto {:02d}".format(i), "category": rng.choice(("hogar", "oficina", "aseo")),
                 "list_price_usd": rng.randint(4, 60)} for i in range(1, 25)]
    customers = []
    for i in range(1, 161):
        row = {"customer_id": "C{:03d}".format(i), "city": rng.choice(("Norte", "Centro", "Sur")), "segment": "nuevo", "updated_date": "2025-12-01"}
        customers.append(row)
        if rng.random() < 0.35:
            change = start + datetime.timedelta(days=rng.randint(30, 200))
            customers.append(dict(row, segment="frecuente", updated_date=change.isoformat()))
    orders, items = [], []
    for i in range(1, 901):
        day = start + datetime.timedelta(days=rng.randint(0, 272))
        orders.append({"order_id": "O{:04d}".format(i), "order_date": day.isoformat(), "customer_id": "C{:03d}".format(rng.randint(1, 160)),
                       "status": "cancelado" if rng.random() < 0.06 else "entregado"})
        for line in range(1, rng.randint(1, 4) + 1):
            product, units = rng.choice(products), rng.randint(1, 6)
            items.append({"order_id": "O{:04d}".format(i), "line": line, "product_id": product["product_id"], "units": units,
                          "amount_usd": units * product["list_price_usd"]})
    # Defectos: variantes de estado, líneas repetidas y un producto sin ficha.
    for row in orders:
        if rng.random() < 0.03:
            row["status"] = "Entregado" if row["status"] == "entregado" else "Cancelado"
    for row in rng.sample(items, 12):
        row["product_id"] = "P99"
    items += [dict(r) for r in rng.sample(items, 15)]
    tables = {"products": products, "customers": customers, "orders": orders, "order_items": items}
    for name, rows in tables.items():
        write_csv(os.path.join(out_dir, name + ".csv"), list(rows[0]), rows)
    return {n + ".csv": len(r) for n, r in tables.items()}


def support_service(out_dir, seed=11):
    """Tickets de soporte, abril a septiembre de 2026. Facturación recibe más casos desde julio sin más agentes."""
    rng, day, tickets = random.Random(seed), datetime.date(2026, 4, 1), []
    teams = {"facturacion": ("Facturación", 7, 6), "tecnico": ("Técnico", 11, 10), "cuentas": ("Cuentas", 5, 5)}
    while day <= datetime.date(2026, 9, 30):
        if day.weekday() < 5:
            for team, (_, volume, _) in teams.items():
                strained = team == "facturacion" and day.month >= 7
                for _ in range(max(0, int(round(rng.gauss(volume * (1.6 if strained else 1), 2))))):
                    minutes = rng.lognormvariate(4.13 if strained else 3.5, 0.6)
                    channel = rng.choices(("chat", "correo", "telefono"), (5, 3, 2))[0]
                    late = minutes > 60
                    tickets.append({"ticket_id": "T{:05d}".format(len(tickets) + 1), "created_date": day.isoformat(), "team_id": team, "channel": channel,
                                    "first_response_min": int(minutes * (1.15 if channel == "correo" else 1)), "resolution_hours": round(rng.lognormvariate(2.2 if late else 1.8, 0.7), 1),
                                    "reopened": int(rng.random() < (0.13 if late else 0.07)),
                                    "csat": rng.choices((1, 2, 3, 4, 5), (3, 3, 4, 5, 3) if late else (1, 1, 2, 6, 6))[0] if rng.random() < 0.4 else ""})
        day += datetime.timedelta(days=1)
    # Defectos: equipo mal escrito, respuesta sin registrar y filas repetidas.
    for row in tickets:
        if rng.random() < 0.02:
            row["team_id"] = {"facturacion": "Facturación", "tecnico": "TECNICO", "cuentas": "cuentas "}[row["team_id"]]
        if rng.random() < 0.01:
            row["first_response_min"] = -1
    tickets += [dict(r) for r in rng.sample(tickets, 20)]
    write_csv(os.path.join(out_dir, "tickets.csv"), list(tickets[0]), tickets)
    rows = [{"team_id": k, "team_name": n, "agents": a} for k, (n, _, a) in teams.items()]
    write_csv(os.path.join(out_dir, "teams.csv"), ["team_id", "team_name", "agents"], rows)
    return {"tickets.csv": len(tickets), "teams.csv": len(rows)}


def support_staffing(out_dir, seed=23):
    """Llamadas por hora de un año, con patrón semanal y horario y un crecimiento leve."""
    rng, day, rows = random.Random(seed), datetime.date(2025, 10, 1), []
    hours = dict(zip(range(8, 20), (4, 7, 11, 12, 10, 7, 7, 9, 11, 10, 7, 5)))
    week = (1.15, 1.05, 1.0, 0.98, 0.95, 0.55, 0.35)
    while day <= datetime.date(2026, 9, 30):
        level = 620 * (1 + 0.12 * (day - datetime.date(2025, 10, 1)).days / 365) * week[day.weekday()] * rng.gauss(1, 0.06)
        for hour, share in hours.items():
            rows.append({"call_date": day.isoformat(), "hour": hour, "calls": max(0, int(round(rng.gauss(level * share / 100, (level * share / 100) ** 0.5)))),
                         "handle_seconds": int(rng.gauss(310, 25))})
        day += datetime.timedelta(days=1)
    rows += [dict(r) for r in rng.sample(rows, 12)]
    write_csv(os.path.join(out_dir, "calls.csv"), list(rows[0]), rows)
    return {"calls.csv": len(rows)}


def budget_variance(out_dir, seed=31):
    """Presupuesto y real por mes y línea de negocio. El ingreso cae por precio y mezcla, no por volumen."""
    rng, plan, actual = random.Random(seed), [], []
    lines = {"Licencias": (420, 95, 0.90, 0.99), "Servicios": (180, 210, 0.86, 0.97), "Soporte": (260, 60, 1.22, 0.96), "Capacitación": (90, 130, 1.05, 1.0)}
    for month in range(1, 10):
        for name, (units, price, volume, discount) in lines.items():
            base = int(units * (1 + 0.01 * month))
            plan.append({"month": "2026-{:02d}".format(month), "line": name, "units": base, "revenue_usd": base * price, "cost_usd": int(base * price * 0.55)})
            real = int(base * volume * rng.gauss(1, 0.03))
            revenue = int(real * price * discount)
            actual.append({"month": "2026-{:02d}".format(month), "line": name, "units": real, "revenue_usd": revenue, "cost_usd": int(real * price * 0.55 * rng.gauss(1.02, 0.01))})
    for name, rows in (("budget", plan), ("actuals", actual)):
        write_csv(os.path.join(out_dir, name + ".csv"), list(rows[0]), rows)
    return {"budget.csv": len(plan), "actuals.csv": len(actual)}


GENERATORS = {"growth-funnel": growth_funnel, "orders-model": orders_model, "support-service": support_service,
              "support-staffing": support_staffing, "budget-variance": budget_variance}
