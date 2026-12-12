"""Seeded draw of the final test papers for the frozen layer-swap agent (frozen at commit 156520b, 2026-12-12).
One paper per device class from the saved OpenAlex candidate lists (search/device_candidates_*.csv), leaving out
every DOI already in papers.csv. The draw is saved before anyone opens the papers. Agent code (Claude), 2026-12-12.
Usage (from the repo folder): python3 -I pilot/tools/draw_final_test.py"""
import csv
import sys
from pathlib import Path

import numpy as np

PILOT = Path(__file__).resolve().parents[1]
SEED = 20261212          # written here before the draw; never changed after it
CLASSES = ["nip_spiro_au", "carbon", "pin_ptaa_c60_v2"]


def main():
    used = {r["doi"].lower().replace("https://doi.org/", "") for r in csv.DictReader(open(PILOT / "papers.csv", encoding="utf-8"))}
    cands = []
    for f in sorted((PILOT / "search").glob("device_candidates_*.csv")):
        cands += list(csv.DictReader(open(f, encoding="utf-8")))
    rng = np.random.default_rng(SEED)
    out = []
    for c in CLASSES:
        pool = sorted({r["doi"]: r for r in cands if r["class"] == c and r["oa_url"]
                       and r["doi"].lower().replace("https://doi.org/", "") not in used}.values(), key=lambda r: r["doi"])
        pick = pool[int(rng.integers(len(pool)))]
        out.append({k: pick[k] for k in ("class", "doi", "title", "year", "venue", "oa_status", "oa_url")} | {"pool_size": len(pool)})
    path = PILOT / "search" / f"final_test_seed{SEED}.csv"
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out[0]), lineterminator="\n"); w.writeheader(); w.writerows(out)
    for r in out:
        print(f"{r['class']:16s} pool {r['pool_size']:2d}  {r['doi']}  ({r['year']}) {r['title'][:90]}\n{'':20s}{r['oa_status']} {r['oa_url']}")
    print("->", path)


if __name__ == "__main__" and not {"--redraw3", "--replace-e6"} & set(sys.argv):
    main()


# ---------------------------------------------------------------- deviation, 2026-12-12
# The pin_ptaa_c60_v2 draw (10.1088/1402-4896/aea655) is a SCAPS-1D simulation with no device made. Student's decision
# in chat ("换掉，只测实验论文"), set before any paper was opened: test only papers that made a device. The other two
# draws are kept. The third class is drawn again from its pool without simulation-only abstracts (rule SIM below),
# with seed SEED + 1, written here before the redraw. Usage: python3 -I pilot/tools/draw_final_test.py --redraw3
import re  # noqa: E402

SIM = re.compile(r"SCAPS|numerical(ly)? (simulat|study|model|insight)|simulated numerically|device simulation|"
                 r"drift.diffusion|DFT|first.principles", re.I)


def redraw3():
    used = {r["doi"].lower().replace("https://doi.org/", "") for r in csv.DictReader(open(PILOT / "papers.csv", encoding="utf-8"))}
    cands = []
    for f in sorted((PILOT / "search").glob("device_candidates_*.csv")):
        cands += list(csv.DictReader(open(f, encoding="utf-8")))
    c = CLASSES[2]
    pool = sorted({r["doi"]: r for r in cands if r["class"] == c and r["oa_url"] and not SIM.search(r["abstract"])
                   and r["doi"].lower().replace("https://doi.org/", "") not in used}.values(), key=lambda r: r["doi"])
    pick = pool[int(np.random.default_rng(SEED + 1).integers(len(pool)))]
    path = PILOT / "search" / f"final_test_seed{SEED}.csv"
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    rows[2] = {k: pick[k] for k in ("class", "doi", "title", "year", "venue", "oa_status", "oa_url")} | {"pool_size": len(pool)}
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]), lineterminator="\n"); w.writeheader(); w.writerows(rows)
    print(f"{c}: pool {len(pool)} (simulation-only left out), seed {SEED + 1}: {pick['doi']} ({pick['year']}) "
          f"{pick['title'][:90]}\n    {pick['oa_status']} {pick['oa_url']}\n    abstract: {pick['abstract'][:300]}")


if __name__ == "__main__" and "--redraw3" in sys.argv:
    redraw3()


# ---------------------------------------------------------------- deviation 2, 2026-12-12
# cao2022a (10.1016/j.cej.2022.135458, SSRN copy) and fan2024a (10.1002/adma.202309844, Wiley) could not be opened:
# Cloudflare checks for scripts and the built-in browser, and the student's own Chrome could not open the links either
# (student, in chat). Code E6 (full text not obtainable). Rule, written and committed before it is run: for each of the
# two classes, shuffle its pool (same exclusions as above, plus the papers already drawn) with seed SEED + 2 (class
# nip_spiro_au) or SEED + 3 (class pin_ptaa_c60_v2); take the first paper whose open PDF (OpenAlex pdf_url locations,
# then oa_url) downloads by a plain HTTPS request as a real PDF and whose text does not match SIM. Every failed try is
# printed and saved. Usage: python3 -I pilot/tools/draw_final_test.py --replace-e6 <download_dir>
import json  # noqa: E402
import subprocess  # noqa: E402
import urllib.parse  # noqa: E402
import urllib.request  # noqa: E402

UA = "Mozilla/5.0 (Macintosh; Intel Mac OS X 14_0) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/126 Safari/537.36"


def pdf_urls(doi, oa_url):
    q = urllib.parse.quote(f"doi:{doi.replace('https://doi.org/', '')}", safe=":/")
    try:
        with urllib.request.urlopen(f"https://api.openalex.org/works/{q}?select=locations", timeout=30) as r:
            locs = json.load(r)["locations"]
    except Exception:
        locs = []
    urls = [x["pdf_url"] for x in locs if x.get("pdf_url")]
    return list(dict.fromkeys(urls + ([oa_url] if oa_url else [])))


def replace_e6(dl):
    dl = Path(dl)
    used = {r["doi"].lower().replace("https://doi.org/", "") for r in csv.DictReader(open(PILOT / "papers.csv", encoding="utf-8"))}
    path = PILOT / "search" / f"final_test_seed{SEED}.csv"
    drawn = list(csv.DictReader(open(path, encoding="utf-8")))
    used |= {r["doi"].lower().replace("https://doi.org/", "") for r in drawn}
    cands = []
    for f in sorted((PILOT / "search").glob("device_candidates_*.csv")):
        cands += list(csv.DictReader(open(f, encoding="utf-8")))
    log = []
    for i, c, seed in ((0, CLASSES[0], SEED + 2), (2, CLASSES[2], SEED + 3)):
        pool = sorted({r["doi"]: r for r in cands if r["class"] == c and not SIM.search(r["abstract"])
                       and r["doi"].lower().replace("https://doi.org/", "") not in used}.values(), key=lambda r: r["doi"])
        order = np.random.default_rng(seed).permutation(len(pool))
        for k in order:
            r = pool[int(k)]
            got = None
            for u in pdf_urls(r["doi"], r["oa_url"]):
                d = dl / f"{c}_{int(k)}"
                d.mkdir(parents=True, exist_ok=True)
                f = d / "paper.pdf"
                subprocess.run(["curl", "-sL", "--max-time", "90", "-A", UA, "-o", str(f), u], check=False)
                ok = f.exists() and f.read_bytes()[:5] == b"%PDF-"
                log.append({"class": c, "doi": r["doi"], "url": u, "result": "pdf" if ok else "not a pdf"})
                print(f"  {c}: {r['doi']} {u[:90]} -> {'PDF' if ok else 'not a PDF'}")
                if ok:
                    got = (u, f)
                    break
            if got:
                drawn[i] = {k2: r[k2] for k2 in ("class", "doi", "title", "year", "venue", "oa_status")} | {
                    "oa_url": got[0], "pool_size": len(pool)}
                print(f"{c}: {r['doi']} ({r['year']}) {r['title'][:90]}\n    file {got[1]}")
                break
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(drawn[0]), lineterminator="\n"); w.writeheader(); w.writerows(drawn)
    with open(PILOT / "search" / f"final_test_seed{SEED}_e6_tries.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["class", "doi", "url", "result"], lineterminator="\n"); w.writeheader(); w.writerows(log)


if __name__ == "__main__" and "--replace-e6" in sys.argv:
    replace_e6(sys.argv[sys.argv.index("--replace-e6") + 1])
