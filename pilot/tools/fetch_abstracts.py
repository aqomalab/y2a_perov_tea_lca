"""Fill in missing abstracts from Semantic Scholar and Crossref (metadata only, no full texts).

Usage (from the repo folder):
    python3 -I pilot/tools/fetch_abstracts.py pilot/search/records_<run>.csv
For every record with no abstract and a DOI, asks Semantic Scholar first, then Crossref. Saves every reply
unchanged in pilot/search/raw/abstracts_<time>/, and writes records_<run>_abstracts.csv: the same records with
the abstract filled in where one was found, and a column abstract_source (openalex, semantic_scholar, crossref
or none). Only DOIs are sent; no key, no personal details.
"""
import csv
import datetime
import html
import json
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

SEARCH = TOOLS.parent / "search"
HEADERS = {"User-Agent": "pilot-screening-script/1.0"}


def fetch(url, tries=4):
    """Return (status, body bytes); waits and retries when the service says 429 (too many requests)."""
    for attempt in range(1, tries + 1):
        try:
            req = urllib.request.Request(url, headers=HEADERS)
            with urllib.request.urlopen(req, timeout=30, context=https_context()) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            if e.code == 429 and attempt < tries:
                time.sleep(5 * attempt)
                continue
            return e.code, e.read() or b""
        except urllib.error.URLError as e:
            return 0, str(e.reason).encode()
    return 429, b""


def clean(text):
    """Crossref abstracts come as JATS XML: drop the tags, keep the words."""
    text = re.sub(r"<[^>]+>", " ", text or "")
    text = html.unescape(text)
    text = re.sub(r"^\s*abstract\s+", "", re.sub(r"\s+", " ", text).strip(), flags=re.I)
    return text.strip()


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    src = Path(argv[1])
    rows = list(csv.DictReader(open(src, encoding="utf-8")))
    stamp = datetime.datetime.now().strftime("%Y-%m-%d_%H%M")
    raw = SEARCH / "raw" / f"abstracts_{stamp}"
    raw.mkdir(parents=True)
    found = {"semantic_scholar": 0, "crossref": 0}
    missing = [r for r in rows if not r["abstract"]]
    for r in rows:
        r["abstract_source"] = "openalex" if r["abstract"] else "none"
    for r in missing:
        if not r["doi"]:
            continue
        doi = r["doi"]
        safe = re.sub(r"[^A-Za-z0-9._-]", "_", doi)
        code, body = fetch("https://api.semanticscholar.org/graph/v1/paper/DOI:"
                           + urllib.parse.quote(doi, safe="/") + "?fields=title,abstract")
        (raw / f"s2_{safe}.json").write_bytes(body)
        text = ""
        if code == 200:
            text = clean((json.loads(body) or {}).get("abstract") or "")
        if text:
            r["abstract"], r["abstract_source"] = text, "semantic_scholar"
            found["semantic_scholar"] += 1
        else:
            code, body = fetch("https://api.crossref.org/works/" + urllib.parse.quote(doi, safe="/"))
            (raw / f"crossref_{safe}.json").write_bytes(body)
            if code == 200:
                text = clean(json.loads(body).get("message", {}).get("abstract", ""))
            if text:
                r["abstract"], r["abstract_source"] = text, "crossref"
                found["crossref"] += 1
        time.sleep(1.1)
    out = src.with_name(src.stem + "_abstracts.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)
    with_doi = sum(bool(r["doi"]) for r in missing)
    print(f"records without abstract: {len(missing)} ({with_doi} with a DOI)")
    print(f"found: Semantic Scholar {found['semantic_scholar']}, Crossref {found['crossref']}; "
          f"still none: {sum(r['abstract_source'] == 'none' for r in rows)}")
    print(f"-> {out}; raw replies in {raw}")
    with open(SEARCH / "README.md", "a", encoding="utf-8") as f:
        f.write(f"\n## {stamp}: missing abstracts\n\n- Input: `{src.name}`; {len(missing)} records without an "
                f"abstract, {with_doi} with a DOI\n- Found: Semantic Scholar {found['semantic_scholar']}, Crossref "
                f"{found['crossref']}\n- Output: `{out.name}`; raw replies in `raw/abstracts_{stamp}/`\n")


if __name__ == "__main__":
    main(sys.argv)
