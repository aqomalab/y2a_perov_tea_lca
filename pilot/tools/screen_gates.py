"""Gates for the agent's title and abstract screening (code decides, not the model; CLAUDE.md 1.8).

Usage (from the repo folder):
    python3 -I pilot/tools/screen_gates.py pilot/search/records_<run>.csv pilot/screening/agent_v1 [more folders]
Reads the search records and every batch_*.jsonl the agent wrote, and writes
pilot/screening/screening_v1.csv (screening_v2.csv when a v2 folder is given): one row per record with
the agent's decision and the gate results.
Several agent folders can be given, in order (round 1, round 2, ...): a later round replaces the decision of an
earlier round for the same record (for example a re-screen after a missing abstract was found). The column
`round` says which round the kept decision came from.

Gates:
  record  every search record has exactly one decision, and the agent added no unknown records
  code    the decision is include, unclear or exclude, with a reason code that fits it (prompt_screen_v1.md)
  quote   15 to 300 characters, no "...", and found in the record's own title or abstract
          (spaces, dashes and quote marks made uniform first, as in gates.py)
  doi     every record comes from the OpenAlex search itself, so it exists in OpenAlex by construction
A row that fails a gate gets check_status needs_human_check. Rows marked include or unclear go on to the
full-text check in any case; exclusions that pass the gates stay agent_only until the student's sample check.
"""
import csv
import json
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
from gates import normalise  # noqa: E402

CODES = {"include": {"INC"}, "unclear": {"UNC"}, "exclude": {"E1", "E2", "E3", "E4", "E7", "E8"}}
OUT = ["record_id", "openalex_id", "doi", "title", "year", "type", "round", "decision", "reason_code", "quote", "note",
       "gate_record", "gate_code", "gate_quote", "gate_notes", "check_status"]


def quote_ok(quote, title, abstract):
    q = normalise(quote or "")
    if not q:
        return False, "no quote"
    if "..." in q or "…" in q:
        return False, "quote has '...'"
    if not 15 <= len(q) <= 300:
        return False, f"quote length {len(q)} (15 to 300 allowed)"
    if q in normalise(f"{title} {abstract}") or q in normalise(title) or q in normalise(abstract):
        return True, ""
    return False, "quote not found in title or abstract"


def main(argv):
    if len(argv) < 3:
        sys.exit(__doc__)
    records = {r["record_id"]: r for r in csv.DictReader(open(argv[1], encoding="utf-8"))}
    decisions, rounds, notes_extra = {}, {}, []
    for rnd, folder in enumerate(argv[2:], start=1):
        seen_here = set()
        for path in sorted(Path(folder).glob("batch_*.jsonl")):
            for n, line in enumerate(open(path, encoding="utf-8"), start=1):
                if not line.strip():
                    continue
                try:
                    d = json.loads(line)
                except json.JSONDecodeError as e:
                    notes_extra.append(f"round {rnd} {path.name} line {n}: not valid JSON ({e.msg})")
                    continue
                rid = d.get("record_id", "")
                if rid in seen_here:
                    notes_extra.append(f"{rid}: decided twice in round {rnd}; first decision kept")
                    continue
                seen_here.add(rid)
                decisions[rid], rounds[rid] = d, rnd
    unknown = sorted(set(decisions) - set(records))
    rows = []
    for rid, rec in records.items():
        d = decisions.get(rid)
        row = {k: rec.get(k, "") for k in ["record_id", "openalex_id", "doi", "title", "year", "type"]}
        notes = []
        if d is None:
            row.update(gate_record="fail", gate_code="fail", gate_quote="fail")
            notes.append("no decision from the agent")
        else:
            row["round"] = rounds[rid]
            row.update(decision=d.get("decision", ""), reason_code=d.get("reason_code", ""),
                       quote=d.get("quote", ""), note=d.get("note", ""), gate_record="pass")
            good = row["reason_code"] in CODES.get(row["decision"], set())
            row["gate_code"] = "pass" if good else "fail"
            if not good:
                notes.append(f"code {row['reason_code']!r} does not fit decision {row['decision']!r}")
            ok, why = quote_ok(row["quote"], rec["title"], rec["abstract"])
            row["gate_quote"] = "pass" if ok else "fail"
            if why:
                notes.append(why)
        row["gate_notes"] = "; ".join(notes)
        row["check_status"] = "needs_human_check" if notes else "agent_only"
        rows.append(row)
    out = Path(argv[2]).parent / ("screening_v2.csv" if any("v2" in Path(a).name for a in argv[2:])
                                  else "screening_v1.csv")
    with open(out, "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=OUT)
        writer.writeheader()
        writer.writerows(rows)

    from collections import Counter
    print(f"records {len(records)}; decisions read {len(decisions)}; unknown record ids {unknown or 'none'}")
    for msg in notes_extra:
        print("  problem:", msg)
    for gate in ["gate_record", "gate_code", "gate_quote"]:
        print(f"{gate}: {dict(Counter(r[gate] for r in rows))}")
    print("kept decisions per round:", dict(sorted(Counter(r.get("round", "") for r in rows).items())))
    print("decisions:", dict(Counter(r.get("decision", "") for r in rows)))
    print("codes:", dict(sorted(Counter(r.get("reason_code", "") for r in rows).items())))
    print("needs_human_check:", sum(r["check_status"] == "needs_human_check" for r in rows))
    for r in rows:
        if r["check_status"] == "needs_human_check":
            print(f"  {r['record_id']}: {r['gate_notes']}")
    print(f"-> {out}")


if __name__ == "__main__":
    main(sys.argv)
