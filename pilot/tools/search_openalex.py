"""Logged OpenAlex search for the competition pilot (TEA query of CLAUDE.md A11).

Usage (from the repo folder):
    python3 -I pilot/tools/search_openalex.py
What it does:
  1. Runs the TEA query on OpenAlex (title_and_abstract.search), all pages, no API key.
  2. Saves every reply page unchanged in pilot/search/raw/<date>/ (never edit these files).
  3. Writes pilot/search/records_<date>.csv: one row per record, abstract rebuilt from OpenAlex's
     word index, then duplicates removed (same DOI; then same title and year), each removal logged.
  4. Adds one line per run to pilot/search/README.md: date, query, counts, sha256 of every raw file.
This is the pilot only. The main project's search waits for the frozen protocol (CLAUDE.md A11, W10).
"""
import csv
import datetime
import hashlib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from gates import https_context  # noqa: E402

PILOT = TOOLS.parent
SEARCH = PILOT / "search"
PV = ('(photovoltaic OR photovoltaics OR "solar cell" OR "solar cells" OR "solar module" OR '
      '"solar modules")')
TEA = ('("techno-economic" OR technoeconomic OR "cost analysis" OR "manufacturing cost" OR "cost model" OR '
       '"levelized cost" OR "levelised cost" OR "cost assessment" OR "cost of electricity")')
QUERY = f"perovskite AND {PV} AND {TEA}"
FIELDS = "id,doi,title,publication_year,type,language,primary_location,open_access,abstract_inverted_index"
COLUMNS = ["record_id", "openalex_id", "doi", "title", "year", "type", "language", "venue", "is_oa",
           "oa_status", "abstract"]


def api_key():
    """The student's OpenAlex key: from the environment, or from the line OPENALEX_API_KEY=... in .env.
    The key is only put into the request; it is never printed or saved (CLAUDE.md 1.4.5)."""
    key = os.environ.get("OPENALEX_API_KEY", "")
    env = PILOT.parent / ".env"
    if not key and env.exists():
        for line in env.read_text(encoding="utf-8").splitlines():
            if line.strip().startswith("OPENALEX_API_KEY="):
                key = line.split("=", 1)[1].strip().strip('"').strip("'")
    return key


def get(url, tries=4):
    """Fetch a page. Without a key OpenAlex shares a small daily budget per network and may answer
    HTTP 401 or 429; then wait and retry. Errors never print the URL, because it may hold the key."""
    for attempt in range(1, tries + 1):
        try:
            with urllib.request.urlopen(url, timeout=60, context=https_context()) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (401, 429) or attempt == tries:
                sys.exit(f"OpenAlex refused the request: HTTP {e.code}. Without an API key the free daily "
                         "budget is shared by everyone on this network; add OPENALEX_API_KEY to .env")
            print(f"  HTTP {e.code}, retry {attempt} in {10 * attempt} s")
            time.sleep(10 * attempt)


def abstract_text(index):
    """OpenAlex gives the abstract as {word: [positions]}; put the words back in order."""
    if not index:
        return ""
    words = {}
    for word, places in index.items():
        for p in places:
            words[p] = word
    return " ".join(words[i] for i in sorted(words))


def norm_title(title):
    return re.sub(r"[^a-z0-9]+", " ", (title or "").lower()).strip()


def main():
    today = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
    raw_dir = SEARCH / "raw" / today
    if raw_dir.exists() and any(raw_dir.iterdir()):
        sys.exit(f"{raw_dir} already has files; a search run is never overwritten")
    base = "https://api.openalex.org/works?"
    key = api_key()
    print("API key:", "found" if key else "none (shared free budget)")
    cursor, page, results, files = "*", 0, [], []
    while cursor:
        page += 1
        url = base + urllib.parse.urlencode({
            "filter": f"title_and_abstract.search:{QUERY}", "select": FIELDS,
            "per-page": 200, "cursor": cursor, **({"api_key": key} if key else {})})
        body = get(url)
        raw_dir.mkdir(parents=True, exist_ok=True)
        path = raw_dir / f"tea_page_{page:03d}.json"
        path.write_bytes(body)
        files.append(path)
        data = json.loads(body)
        if page == 1:
            total = data["meta"]["count"]
        results += data["results"]
        cursor = data["meta"].get("next_cursor") if data["results"] else None
        time.sleep(0.2)
    print(f"OpenAlex count {total}; records fetched {len(results)} in {page} pages")

    rows, removed, seen_doi, seen_title = [], [], {}, {}
    for w in results:
        loc = w.get("primary_location") or {}
        src = loc.get("source") or {}
        oa = w.get("open_access") or {}
        doi = (w.get("doi") or "").replace("https://doi.org/", "").lower()
        row = {"openalex_id": w["id"].rsplit("/", 1)[-1], "doi": doi, "title": w.get("title") or "",
               "year": w.get("publication_year"), "type": w.get("type"), "language": w.get("language"),
               "venue": src.get("display_name") or "", "is_oa": oa.get("is_oa"),
               "oa_status": oa.get("oa_status"), "abstract": abstract_text(w.get("abstract_inverted_index"))}
        key_t = (norm_title(row["title"]), row["year"])
        if doi and doi in seen_doi:
            removed.append((row["openalex_id"], "same DOI as " + seen_doi[doi]))
            continue
        if key_t[0] and key_t in seen_title:
            removed.append((row["openalex_id"], "same title and year as " + seen_title[key_t]))
            continue
        if doi:
            seen_doi[doi] = row["openalex_id"]
        seen_title[key_t] = row["openalex_id"]
        rows.append(row)
    for i, row in enumerate(rows, start=1):
        row["record_id"] = f"R{i:04d}"

    out = SEARCH / f"records_{today}.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        writer.writeheader()
        writer.writerows(rows)
    with open(SEARCH / f"duplicates_{today}.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow(["openalex_id_removed", "reason"])
        writer.writerows(removed)

    readme = SEARCH / "README.md"
    if not readme.exists():
        readme.write_text("# Pilot searches (competition)\n\nOne entry per search run. Raw files in `raw/<date>/` "
                          "are never edited.\n", encoding="utf-8")
    sums = "\n".join(f"  - `{p.relative_to(SEARCH)}` sha256 {hashlib.sha256(p.read_bytes()).hexdigest()}"
                     for p in files)
    with open(readme, "a", encoding="utf-8") as f:
        f.write(f"\n## {today}: TEA query, OpenAlex\n\n- Query (title_and_abstract.search): `{QUERY}`\n"
                f"- OpenAlex count: {total}; fetched: {len(results)}; after removing duplicates: {len(rows)} "
                f"(removed {len(removed)}, see `duplicates_{today}.csv`)\n"
                f"- Records: `records_{today}.csv`\n- Raw files:\n{sums}\n")
    print(f"after removing duplicates: {len(rows)} (removed {len(removed)}) -> {out}")
    print(f"with an abstract: {sum(bool(r['abstract']) for r in rows)}; open access: "
          f"{sum(bool(r['is_oa']) for r in rows)}")


if __name__ == "__main__":
    main()
