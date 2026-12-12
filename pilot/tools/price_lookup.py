"""Look in the library for a price or usage the layer-swap agent left empty. Evidence for the student, not a verdict.

Usage (from the repo folder):
    python3 -I pilot/tools/price_lookup.py swap_v3 liang2020a arora2019a remec2025a penacamargo2020a
    python3 -I pilot/tools/price_lookup.py swap_v4 zhang2024b
Agent code (Claude), 2026-12-12, after the student found that most of the 15 rows added by the fix round had an
empty number although the library may have one.

For every add_line / replace_item row of pilot/out/<id>_<version>.csv with an empty usage or price, the material
name (and its synonyms below) is searched in the page texts of every tier-1 and tier-2 paper of
pilot/agent/source_tiers.csv (tier 3 is never a price source). A page is printed when the name and a number with a
price or usage unit appear within 200 characters of each other, or when at least two numbers follow the name within
60 characters (a table row whose units are in the column header). Row numbers are those of the check page.
The search is plain text matching: a hit can be about another quantity, and a miss does not prove the number is not
in the library (tables can lose their layout in the page text). The student decides.
"""
import csv
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import pdftext  # noqa: E402

PILOT = Path(__file__).resolve().parent.parent
OUT = PILOT / "out"

SYNONYMS = {
    "CsI": ["CsI", "caesium iodide", "cesium iodide"],
    "PbBr2": ["PbBr2", "PbBr 2", "lead bromide", "lead(II) bromide"],
    "MABr": ["MABr", "methylammonium bromide", "CH3NH3Br"],
    "FAI": ["FAI", "formamidinium iodide"],
    "MAI": ["MAI", "methylammonium iodide", "CH3NH3I"],
    "PbI2": ["PbI2", "PbI 2", "lead iodide"],
    "SnI2": ["SnI2", "tin iodide"],
    "KI": ["KI", "potassium iodide"],
    "BCP": ["BCP", "bathocuproine"],
}
UNIT = re.compile(r"(\$|US\$|USD|€|EUR|¥|/\s?(?:g|kg|mg|mL|L|m2|m²)\b|per (?:g|kg|gram)|g\s?/\s?m|mg\s?/\s?m)", re.I)
NUMBER = re.compile(r"\d")


def read(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def terms_for(name):
    base = re.split(r"[\s(]", name.strip(), maxsplit=1)[0]
    for key, syn in SYNONYMS.items():
        if base.lower() == key.lower() or name.lower().startswith(syn[1].lower()):
            return syn
    return [base]


def library():
    papers = {r["study_id"]: r for r in read(PILOT / "papers.csv")}
    lib = {}
    for t in read(PILOT / "agent" / "source_tiers.csv"):
        if t["tier"] not in ("1", "2") or t["study_id"] not in papers:
            continue
        pdf = PILOT / papers[t["study_id"]]["fulltext_file"]
        if pdftext.pages_file(pdf).exists():
            lib[t["study_id"]] = (t["tier"], pdftext.load_pages_with_si(pdf))
    return lib


def hits(terms, lib):
    found = []
    for sid, (tier, pages) in lib.items():
        for no, text in enumerate(pages, 1):
            flat = " ".join(text.split())
            for term in terms:
                pat = re.compile(r"(?<![A-Za-z])" + re.escape(term) + r"(?![a-z])", re.I if len(term) > 4 else 0)
                for m in pat.finditer(flat):
                    window = flat[max(0, m.start() - 200): m.end() + 200]
                    after = flat[m.end(): m.end() + 60]
                    table_row = len(re.findall(r"\d[\d,.]*", after)) >= 2     # e.g. "CsI ... 2080 0.18 0.37"
                    if (UNIT.search(window) and NUMBER.search(window)) or table_row:
                        found.append((sid, tier, no, flat[max(0, m.start() - 90): m.end() + 140]))
                        break
                else:
                    continue
                break
    return found


def main(argv):
    version, sids = argv[1], argv[2:]
    lib = library()
    print(f"library: {len(lib)} tier-1/2 papers with page text")
    for sid in sids:
        n = 0
        for r in read(OUT / f"{sid}_{version}.csv"):
            if r["action"] == "source_only":
                continue
            n += 1
            if r["action"] not in ("add_line", "replace_item"):
                continue
            empty = [k for k in ("usage", "price") if not r[f"new_{k}_nominal"]]
            if not empty:
                continue
            terms = terms_for(r["new_item"])
            print(f"\n{sid} #{n} {r['new_item'][:50]}  empty: {', '.join(empty)}  search: {', '.join(terms)}")
            h = hits(terms, lib)
            if not h:
                print("   no page with the name near a price or usage unit")
            for s, tier, page, snip in h:
                print(f"   {s} (tier {tier}) p{page}: ...{snip}...")


if __name__ == "__main__":
    main(sys.argv)
