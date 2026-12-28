"""Qué calcula y para qué decisión. Uso: python3 script.py --input datos.csv --output resultado.csv"""
import argparse
import csv
import sys
from typing import Dict, List


def total_by(rows: List[Dict[str, str]], group: str, value: str) -> Dict[str, float]:
    """Suma 'value' por 'group'. Los vacíos se omiten y se cuentan aparte en la entrada."""
    totals: Dict[str, float] = {}
    for row in rows:
        if row[value] != "":
            totals[row[group]] = totals.get(row[group], 0.0) + float(row[value])
    return totals


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    for option in ("--input", "--output", "--group", "--value"):
        parser.add_argument(option, required=True)
    args = parser.parse_args()
    with open(args.input, encoding="utf-8", newline="") as handle:
        rows = list(csv.DictReader(handle))
    missing = [c for c in (args.group, args.value) if not rows or c not in rows[0]]
    if missing:
        print("Faltan columnas o filas en {}: {}".format(args.input, ", ".join(missing)), file=sys.stderr)
        return 2
    with open(args.output, "w", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        writer.writerow([args.group, args.value])
        writer.writerows(sorted(total_by(rows, args.group, args.value).items()))
    return 0


if __name__ == "__main__":
    sys.exit(main())
