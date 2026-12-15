"""Re-run of the OpenAlex counts on deck slide 2.
Query strings copied from notes/CLAUDE.md, protocol step 3 (lines 708-715),
run against OpenAlex title_and_abstract.search. Standard library only."""
import json, sys, urllib.parse, subprocess, datetime

PV = '(photovoltaic OR photovoltaics OR "solar cell" OR "solar cells" OR "solar module" OR "solar modules")'
TEA = ('("techno-economic" OR technoeconomic OR "cost analysis" OR "manufacturing cost" OR "cost model" '
       'OR "levelized cost" OR "levelised cost" OR "cost assessment" OR "cost of electricity")')
LCA = ('("life cycle assessment" OR "life-cycle assessment" OR "life cycle analysis" OR "carbon footprint" '
       'OR "energy payback" OR "environmental impact assessment")')
QUERIES = {"TEA": f"perovskite AND {PV} AND {TEA}", "LCA": f"perovskite AND {PV} AND {LCA}"}
API = "https://api.openalex.org/works"
UA = {"User-Agent": "ab-scan-rerun/1.0"}

def get(params):
    url = API + "?" + urllib.parse.urlencode(params)
    # system curl: uses the macOS keychain certificates (python.org Python has none installed)
    out = subprocess.run(["curl", "-sS", "--fail", "--retry", "5", "--retry-all-errors", "--retry-delay", "2", "-m", "60", "-A", UA["User-Agent"], url],
                         check=True, capture_output=True).stdout
    return json.loads(out)

def all_records(q):
    # plain page numbers: without an API key OpenAlex refuses cursor paging (HTTP 401)
    out, page = [], 1
    while True:
        d = get({"filter": f"title_and_abstract.search:{q}", "per-page": 200,
                 "page": page, "select": "id,publication_year"})
        out += d["results"]
        if not d["results"] or len(out) >= d["meta"]["count"]: break
        page += 1
    assert len(out) == d["meta"]["count"], (len(out), d["meta"]["count"])
    return out

res = {"run_date": datetime.date.today().isoformat(), "queries": QUERIES}
ids = {}
for k, q in QUERIES.items():
    recs = all_records(q)
    ids[k] = {r["id"] for r in recs}
    n = len(recs); after = sum(1 for r in recs if (r["publication_year"] or 0) > 2019)
    res[k] = {"records": n, "after_2019": after, "pct_after_2019": round(100 * after / n, 1) if n else None}
res["sum_before_dedup"] = res["TEA"]["records"] + res["LCA"]["records"]
res["unique_after_dedup"] = len(ids["TEA"] | ids["LCA"])
json.dump(res, sys.stdout, indent=2, ensure_ascii=False); print()
