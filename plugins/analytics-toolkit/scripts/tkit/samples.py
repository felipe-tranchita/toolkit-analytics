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


GENERATORS = {"growth-funnel": growth_funnel}
