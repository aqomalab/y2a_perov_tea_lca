"""Gates for the agent's full-text eligibility decisions (code decides, not the model; CLAUDE.md 1.8).

Usage (from the repo folder):
    python3 -I pilot/tools/fulltext_gates.py pilot/fulltext_screening/agent_v1
Reads every <study_id>.json the agent wrote (prompt_fulltext_v1.md), finds the paper's page texts through
pilot/papers.csv, and writes pilot/fulltext_screening/fulltext_<folder name without agent_>.csv, one row per paper
(agent_v1 -> fulltext_v1.csv; a second batch in agent_v1_batch2 -> fulltext_v1_batch2.csv, so batches never overwrite each other).

Gates:
  code      decision is include, exclude or unclear, with a reason code that fits it
  quote     the main quote: 15 to 300 characters, no "...", found on the page the agent named
            (compared without spaces and hyphens, as in gates.py)
  evidence  include: 1 to 3 cost_evidence items, each quote found on its page and containing a digit;
            exclude or unclear: no cost_evidence
  fields    cost_basis, scale and device from the allowed lists
check_status is needs_human_check when a gate fails, the decision is unclear, or the code is E5 (a duplicate needs
the student's judgement); otherwise agent_only, until the student's check.
"""
import csv
import json
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from gates import compact  # noqa: E402
import pdftext  # noqa: E402

PILOT = TOOLS.parent
CODES = {"include": {"INC"}, "unclear": {"UNC"}, "exclude": {"E1", "E2", "E3", "E4", "E5", "E8"}}
ALLOWED = {"cost_basis": {"per m2", "per W", "per cell", "other", "none", "not stated"},
           "scale": {"lab", "pilot", "factory", "not stated"},
           "device": {"single junction", "perovskite-silicon tandem", "all-perovskite tandem", "other", "not stated"}}
OUT = ["study_id", "record_id", "decision", "reason_code", "quote", "page", "note", "n_evidence", "evidence",
       "cost_basis", "scale", "device", "gate_code", "gate_quote", "gate_evidence", "gate_fields", "gate_notes",
       "check_status"]


def find_pages(quote, pages):
    """1-based numbers of the pages whose text contains the quote."""
    q = compact(quote)
    return [i for i, text in enumerate(pages, start=1) if q and q in compact(text)]


def check_quote(quote, page, pages, need_digit=False):
    """Return '' if the quote passes, else the reason it fails."""
    quote = quote or ""
    if "..." in quote or "…" in quote:
        return "has '...'"
    if not 15 <= len(" ".join(quote.split())) <= 300:
        return f"length {len(' '.join(quote.split()))} (15 to 300 allowed)"
    if need_digit and not re.search(r"\d", quote):
        return "no number in the quote"
    found = find_pages(quote, pages)
    if not found:
        return "not found in the text"
    if page not in found:
        return f"not on page {page} (found on page {', '.join(map(str, found))})"
    return ""


def check(d, pages):
    """Gate one decision. Returns a dict of gate results and the list of problems."""
    problems = []
    decision, code = d.get("decision", ""), d.get("reason_code", "")
    gate_code = code in CODES.get(decision, set())
    if not gate_code:
        problems.append(f"code {code!r} does not fit decision {decision!r}")
    why = check_quote(d.get("quote"), d.get("page"), pages)
    if why:
        problems.append(f"quote {why}")
    ev = d.get("cost_evidence") or []
    ev_problems = []
    if decision == "include" and not 1 <= len(ev) <= 3:
        ev_problems.append(f"{len(ev)} cost_evidence items (1 to 3 needed for include)")
    if decision != "include" and ev:
        ev_problems.append("cost_evidence given for a decision that is not include")
    for n, e in enumerate(ev, start=1):
        w = check_quote(e.get("quote"), e.get("page"), pages, need_digit=True)
        if w:
            ev_problems.append(f"evidence {n} {w}")
    problems += ev_problems
    bad_fields = [k for k, ok in ALLOWED.items() if d.get(k) not in ok]
    if bad_fields:
        problems.append("not on the allowed list: " + ", ".join(f"{k}={d.get(k)!r}" for k in bad_fields))
    return {"gate_code": "pass" if gate_code else "fail", "gate_quote": "fail" if why else "pass",
            "gate_evidence": "fail" if ev_problems else "pass",
            "gate_fields": "fail" if bad_fields else "pass"}, problems


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    folder = Path(argv[1])
    papers = {r["study_id"]: r for r in csv.DictReader(open(PILOT / "papers.csv", encoding="utf-8"))}
    rows = []
    for path in sorted(folder.glob("*.json")):
        d = json.loads(path.read_text(encoding="utf-8"))
        sid = d.get("study_id", path.stem)
        # main text, then the SI pages if pilot/fulltext/<file>_SI.pages.json exists (numbering goes on)
        pages = pdftext.load_pages_with_si(PILOT / papers[sid]["fulltext_file"])
        gates, problems = check(d, pages)
        ev = d.get("cost_evidence") or []
        row = {"study_id": sid, "record_id": d.get("record_id", ""), "decision": d.get("decision", ""),
               "reason_code": d.get("reason_code", ""), "quote": d.get("quote", ""), "page": d.get("page", ""),
               "note": d.get("note", ""), "n_evidence": len(ev),
               "evidence": " | ".join(f"p.{e.get('page')}: {e.get('what')}" for e in ev),
               "cost_basis": d.get("cost_basis", ""), "scale": d.get("scale", ""), "device": d.get("device", ""),
               **gates, "gate_notes": "; ".join(problems)}
        human = problems or row["decision"] == "unclear" or row["reason_code"] == "E5"
        row["check_status"] = "needs_human_check" if human else "agent_only"
        rows.append(row)
    version = re.search(r"v\d+", folder.name).group(0)
    out = folder.parent / f"fulltext_{folder.name.removeprefix('agent_')}.csv"   # agent_v1 -> fulltext_v1.csv; agent_v1_batch2 -> fulltext_v1_batch2.csv
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=OUT)
        writer.writeheader()
        writer.writerows(rows)
    from collections import Counter
    print(f"papers {len(rows)}; decisions {dict(Counter(r['reason_code'] for r in rows))}")
    for g in ["gate_code", "gate_quote", "gate_evidence", "gate_fields"]:
        print(f"{g}: {dict(Counter(r[g] for r in rows))}")
    for r in rows:
        print(f"  {r['study_id']:16} {r['reason_code']:4} {r['check_status']:18} {r['gate_notes']}")
    print(f"-> {out}")


if __name__ == "__main__":
    main(sys.argv)
