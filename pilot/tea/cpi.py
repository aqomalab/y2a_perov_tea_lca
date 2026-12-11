"""US CPI-U (series CUUR0000SA0) annual means, and conversion to 2025 US dollars (CLAUDE.md A5, formula 1).

Usage (from the repo folder):
    python3 -I pilot/tea/cpi.py            writes pilot/tea/cpi_u_annual.csv from the raw BLS replies
Raw replies: pilot/tea/raw/2026-12-11/bls_cpiu_*.json (BLS public API v1, requested by POST; see README.md).
Annual mean = mean of the monthly values present (M13 is not in the v1 reply). A year with a missing month is
kept, with the missing months listed: 2025 has no October value in the reply ("-"). Agent code (Claude), 2026-12-11.
"""
import csv
import glob
import json
import sys
from pathlib import Path

TEA = Path(__file__).resolve().parent
RAW = sorted(glob.glob(str(TEA / "raw" / "*" / "bls_cpiu_*.json")))
OUT = TEA / "cpi_u_annual.csv"
BASE_YEAR = 2025


def monthly():
    by = {}
    for f in RAW:
        reply = json.loads(Path(f).read_text(encoding="utf-8"))
        if reply.get("status") != "REQUEST_SUCCEEDED":
            sys.exit(f"{f}: {reply.get('status')} {reply.get('message')}")
        for x in reply["Results"]["series"][0]["data"]:
            by.setdefault(int(x["year"]), {})[x["period"]] = x["value"]
    return by


def annual(by):
    rows = []
    for year in sorted(by):
        months = {p: v for p, v in by[year].items() if p.startswith("M") and p != "M13"}
        values = [float(v) for v in months.values() if v.replace(".", "", 1).isdigit()]
        missing = sorted(p for p, v in months.items() if not v.replace(".", "", 1).isdigit())
        rows.append({"year": year, "n_months": len(values), "cpi_u_mean": round(sum(values) / len(values), 4),
                     "missing_months": " ".join(missing)})
    return rows


def load():
    with open(OUT, newline="", encoding="utf-8") as f:
        return {int(r["year"]): float(r["cpi_u_mean"]) for r in csv.DictReader(f)}


def to_usd2025(value, year, cpi=None):
    """cost_USD2025 = cost_USDy x CPI_2025 / CPI_y (CLAUDE.md A5, formula 1)."""
    cpi = cpi or load()
    return value * cpi[BASE_YEAR] / cpi[int(year)]


def main():
    rows = annual(monthly())
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["year", "n_months", "cpi_u_mean", "missing_months"], lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r)
    print(f"-> {OUT}")


if __name__ == "__main__":
    main()
