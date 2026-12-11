"""Exchange rates to US dollars (CLAUDE.md A5, formula 1: convert to USD at the year-y average rate, then CPI).

Usage (from the repo folder):
    python3 -I pilot/tea/fx.py            downloads the World Bank series once and writes pilot/tea/fx_annual.csv
Series: World Bank indicator PA.NUS.FCRF (official exchange rate, local currency units per US$, period average).
Raw reply saved unchanged in pilot/tea/raw/<date>/worldbank_<ISO3>_PA.NUS.FCRF.json (see README.md).
Currencies covered: EUR (euro area, ISO3 'EMU'). Agent code (Claude), 2026-12-11.
"""
import csv
import glob
import hashlib
import json
import sys
import urllib.request
from datetime import date
from pathlib import Path

TEA = Path(__file__).resolve().parent
sys.path.insert(0, str(TEA.parent / "tools"))
OUT = TEA / "fx_annual.csv"
CURRENCIES = {"EUR": "EMU"}
URL = "https://api.worldbank.org/v2/country/{iso3}/indicator/PA.NUS.FCRF?format=json&per_page=100&date=2010:2025"


def raw_files(iso3):
    return sorted(glob.glob(str(TEA / "raw" / "*" / f"worldbank_{iso3}_PA.NUS.FCRF.json")))


def download(iso3):
    from gates import https_context
    path = TEA / "raw" / date.today().isoformat() / f"worldbank_{iso3}_PA.NUS.FCRF.json"
    if path.exists():
        return path
    path.parent.mkdir(parents=True, exist_ok=True)
    with urllib.request.urlopen(URL.format(iso3=iso3), timeout=60, context=https_context()) as r:
        path.write_bytes(r.read())
    return path


def load():
    """{currency: {year: local currency units per USD}}"""
    with open(OUT, newline="", encoding="utf-8") as f:
        out = {}
        for r in csv.DictReader(f):
            out.setdefault(r["currency"], {})[int(r["year"])] = float(r["lcu_per_usd"])
        return out


def to_usd(value, currency, year, table=None):
    """USD = value in the currency / (currency units per USD in that year)."""
    table = table or load()
    return value / table[currency][int(year)]


def main():
    rows = []
    for cur, iso3 in CURRENCIES.items():
        files = raw_files(iso3) or [str(download(iso3))]
        reply = json.loads(Path(files[-1]).read_text(encoding="utf-8"))
        for x in reply[1]:
            if x["value"] is not None:
                rows.append({"currency": cur, "iso3": iso3, "year": int(x["date"]), "lcu_per_usd": x["value"],
                             "source": f"World Bank PA.NUS.FCRF, {Path(files[-1]).relative_to(TEA)}"})
        print(f"{cur}: {Path(files[-1]).name} sha256 {hashlib.sha256(Path(files[-1]).read_bytes()).hexdigest()}")
    rows.sort(key=lambda r: (r["currency"], r["year"]))
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    for r in rows:
        print(r["currency"], r["year"], r["lcu_per_usd"])


if __name__ == "__main__":
    main()
