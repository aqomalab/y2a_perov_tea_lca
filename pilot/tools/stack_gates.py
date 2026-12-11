"""Gates for the device-stack rows (prompt_stack_v1.md): code decides, not the model (CLAUDE.md 1.8).

Usage (from the repo folder):
    python3 -I pilot/tools/stack_gates.py pilot/out/<study_id>_stack_v1.csv
Writes pilot/out/<study_id>_stack_v1_gated.csv.

The same gates as gates.py (DOI in OpenAlex, quote on the stated page with the value, unit and allowed values
and plausible range), with the stack rule files agent/stack_fields.csv and agent/stack_units.csv, plus:
  gate_role   a layer_* row's case is '<position>. <role>' (optionally ' (alternative: ...)') with a role from
              the prompt's list; every layer_thickness or layer_deposition row has a layer_material row
              with the same position and role.
A row that fails any gate is needs_human_check. Agent code (Claude), 2026-12-11.
"""
import csv
import re
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import gates  # noqa: E402
import pdftext  # noqa: E402

PILOT = TOOLS.parent
ROLES = ["substrate", "TCO", "ETL", "mesoporous scaffold", "perovskite", "HTL", "interlayer", "back contact",
         "encapsulation", "other"]
CASE = re.compile(r"^(\d+)\. (" + "|".join(re.escape(r) for r in ROLES) + r")( \(alternative: [^)]+\))?$")


def layer_key(case):
    """(position, role, alternative) of a layer case, or None if the case is not in the agreed form."""
    m = CASE.match(case.strip())
    return (int(m[1]), m[2], m[3] or "") if m else None


def role_gate(rows):
    """Return one (result, note) per row for the layer case rule."""
    materials = {layer_key(r["case"]) for r in rows if r["field"] == "layer_material"} - {None}
    out = []
    for r in rows:
        if not r["field"].startswith("layer_") or (r["field"] == "layer_cost_statement" and r["case"].strip() == "all"):
            out.append(("skip", ""))
            continue
        key = layer_key(r["case"])
        if key is None:
            out.append(("fail", f"case {r['case']!r} is not '<position>. <role>' with a role from the list"))
        elif r["field"] != "layer_material" and key not in materials:
            out.append(("fail", f"no layer_material row for {r['case']!r}"))
        else:
            out.append(("pass", ""))
    return out


def main(argv):
    if len(argv) != 2:
        sys.exit(__doc__)
    in_path = Path(argv[1])
    rows = gates.read_csv(in_path)
    fields, units, papers = gates.load_rules(PILOT / "agent" / "stack_fields.csv", PILOT / "agent" / "stack_units.csv")
    dois = sorted({gates.clean_doi(r.get("doi", "")) for r in rows} - {""})
    doi_info = {doi: gates.openalex_lookup(doi) for doi in dois}
    pages = {}
    for sid in {r["study_id"] for r in rows}:
        paper = papers.get(sid, {})
        pdf = PILOT / paper["fulltext_file"] if paper.get("fulltext_file") else None
        pages[sid] = pdftext.load_pages_with_si(pdf) if pdf and pdf.exists() else None
    out_rows = []
    for row, (role, role_note) in zip(rows, role_gate(rows)):
        expected = papers[row["study_id"]]["doi"] if row["study_id"] in papers else None
        result = gates.check_row(row, fields, units, pages.get(row["study_id"]), doi_info, expected)
        result["gate_role"] = role
        if role == "fail":
            result["check_status"] = "needs_human_check"
            result["gate_notes"] = "; ".join(x for x in (result.get("gate_notes", ""), role_note) if x)
        out_rows.append({**row, **result})
    out_path = in_path.with_name(in_path.stem + "_gated.csv")
    columns = list(rows[0].keys()) + [c for c in gates.GATE_COLUMNS + ["gate_role"] if c not in rows[0]]
    with open(out_path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=columns)
        w.writeheader()
        w.writerows(out_rows)
    gates.print_summary(out_rows, out_path)
    counts = {}
    for r in out_rows:
        counts[r["gate_role"]] = counts.get(r["gate_role"], 0) + 1
    print("  gate_role  " + ", ".join(f"{k} {v}" for k, v in sorted(counts.items())))


if __name__ == "__main__":
    main(sys.argv)
