"""Logged OpenAlex search for test device papers for the layer-swap agent. Agent code (Claude), 2026-12-11.

Usage (from the repo folder):  python3 -I pilot/tools/search_devices.py [class ...]   (default: all classes)
Three device classes that differ from chen2019a (p-i-n, NiOx / fullerene / Ag), so the agent is tested on
stacks it has not seen:
  nip_spiro_au   n-i-p with spiro-OMeTAD and a gold contact (Chang Seq A has a gold step)
  carbon         carbon back electrode (Chang has no carbon step: the agent should flag it)
  pin_ptaa_c60   p-i-n with PTAA or a SAM hole layer and C60 / BCP
Filters: open access, article, English, 2019 or later; sorted by citations; 25 per class. Raw replies are saved
unchanged in pilot/search/raw/<date>_devices/ and logged in pilot/search/README.md with sha256. This is a pilot
candidate list for the student to choose from, not a systematic search.
"""
import csv
import datetime
import hashlib
import json
import sys
import urllib.parse
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from search_openalex import SEARCH, abstract_text, api_key, get  # noqa: E402

PSC = '(perovskite) AND ("solar cell" OR "solar cells")'
CLASSES = {
    "nip_spiro_au": f'{PSC} AND ("spiro-OMeTAD") AND ("Au" OR gold) AND (SnO2 OR TiO2)',
    "carbon": f'{PSC} AND ("carbon electrode" OR "carbon-based" OR "carbon electrodes")',
    "pin_ptaa_c60": f'{PSC} AND (PTAA OR "self-assembled monolayer" OR "2PACz" OR "MeO-2PACz") AND (C60) AND (BCP)',
    # run 2026-12-11_1628 gave 0 records for the class above (BCP is rarely in abstracts); this one drops BCP
    "pin_ptaa_c60_v2": f'{PSC} AND (PTAA OR "self-assembled monolayer" OR "2PACz" OR "MeO-2PACz") AND (C60)',
}
FILTER = "is_oa:true,type:article,language:en,publication_year:>2018"
FIELDS = "id,doi,title,publication_year,primary_location,open_access,cited_by_count,abstract_inverted_index"
N = 25


def main():
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M") + "_devices"
    raw = SEARCH / "raw" / stamp
    if raw.exists():
        sys.exit(f"{raw} exists; a run is never overwritten")
    raw.mkdir(parents=True)
    key = api_key()
    rows, log = [], []
    only = sys.argv[1:] or list(CLASSES)
    for name, q in [(n, CLASSES[n]) for n in only]:
        url = "https://api.openalex.org/works?" + urllib.parse.urlencode({
            "filter": f"title_and_abstract.search:{q},{FILTER}", "select": FIELDS, "sort": "cited_by_count:desc",
            "per-page": N, **({"api_key": key} if key else {})})
        body = get(url)
        path = raw / f"{name}.json"
        path.write_bytes(body)
        data = json.loads(body)
        log.append((name, q, data["meta"]["count"], path))
        for w in data["results"]:
            oa = w.get("open_access") or {}
            src = ((w.get("primary_location") or {}).get("source") or {})
            rows.append({"class": name, "doi": (w.get("doi") or "").replace("https://doi.org/", "").lower(),
                         "title": w.get("title") or "", "year": w.get("publication_year"),
                         "venue": src.get("display_name") or "", "cited_by": w.get("cited_by_count"),
                         "oa_status": oa.get("oa_status"), "oa_url": oa.get("oa_url") or "",
                         "abstract": abstract_text(w.get("abstract_inverted_index"))})
    out = SEARCH / f"device_candidates_{stamp}.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n")
        w.writeheader()
        w.writerows(rows)
    with open(SEARCH / "README.md", "a", encoding="utf-8") as f:
        f.write(f"\n## {stamp}: device candidates for the layer-swap agent test, OpenAlex\n\n"
                f"- Script: `pilot/tools/search_devices.py`. Filter: `{FILTER}`; sorted by citations; top {N} "
                f"per class. Pilot candidate list, not a systematic search.\n")
        for name, q, count, path in log:
            f.write(f"- `{name}`: `{q}`; OpenAlex count {count}; `{path.relative_to(SEARCH)}` sha256 "
                    f"{hashlib.sha256(path.read_bytes()).hexdigest()}\n")
        f.write(f"- Records: `{out.name}` ({len(rows)} rows)\n")
    for name, q, count, path in log:
        print(f"{name}: OpenAlex count {count}")
    print(f"-> {out}")


if __name__ == "__main__":
    main()
