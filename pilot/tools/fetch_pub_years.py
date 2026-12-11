"""Fetch the OpenAlex publication year of every paper in pilot/papers.csv (for the price-year rule
'publication year minus 1', CLAUDE.md A5 formula 1). Agent code (Claude), 2026-12-11.

Usage: python3 -I pilot/tools/fetch_pub_years.py
Writes the raw replies to pilot/tea/raw/<date>/openalex_pub_years.json (never edited) and prints its sha256.
OpenAlex publication_year is the year of first publication (online), which this project uses as the publication year.
"""
import csv
import datetime
import hashlib
import json
import time
import sys
import urllib.parse
from pathlib import Path

PILOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from search_openalex import get  # noqa: E402  (same HTTPS context and retries as the searches)


def main():
    out = {}
    for r in csv.DictReader(open(PILOT / "papers.csv", newline="", encoding="utf-8")):
        url = ("https://api.openalex.org/works/doi:" + urllib.parse.quote(r["doi"])
               + "?select=doi,publication_year,publication_date")
        try:
            out[r["study_id"]] = json.loads(get(url))
        except Exception as e:  # noqa: BLE001  (kept in the file so a missing year is visible)
            out[r["study_id"]] = {"error": str(e), "doi": r["doi"]}
        time.sleep(0.15)
    d = PILOT / "tea" / "raw" / datetime.date.today().isoformat()
    d.mkdir(parents=True, exist_ok=True)
    p = d / "openalex_pub_years.json"
    p.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(p, hashlib.sha256(p.read_bytes()).hexdigest(), sum("error" in v for v in out.values()), "errors")


if __name__ == "__main__":
    main()
