"""Injected-error demo: do the gates catch mistakes we plant on purpose?

We take three rows of the agent output for song2017a (pilot/out/song2017a_v2.csv) that the student checked and
judged correct (pilot/eval/song2017a_v2_check.csv),
make copies with one planted mistake each, and run the same gate code the agent's real output goes through
(gates.check_row). A mistake counts as caught when the row ends up as needs_human_check.
The three unchanged rows are run too, as a control: they should pass (no false alarm).

This shows WHAT KIND of mistakes the code can catch. It is not an accuracy measure: the mistakes are ours,
not the agent's. Real accuracy comes from the student's checks of test sets (pilot/eval/accuracy_*.csv).

Usage (from the repo folder):
    python3 -I pilot/tools/demo_injected_errors.py
Writes pilot/demo/injected_errors.csv and prints a table. No randomness: the same run gives the same file.
"""
import csv
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
sys.path.insert(0, str(TOOLS))
import gates  # noqa: E402
import pdftext  # noqa: E402

PILOT = TOOLS.parent
STUDY = "song2017a"
CHECKED = PILOT / "eval" / f"{STUDY}_v2_check.csv"
AGENT_OUT = PILOT / "out" / f"{STUDY}_v2.csv"
OUT = PILOT / "demo" / "injected_errors.csv"
OTHER_DOI = "10.1002/pip.2871"   # chang2017a: a real paper, but not this one

# The MSP sentence on PDF page 5 of song2017a: a selling price, not a manufacturing cost.
MSP_QUOTE = "can achieve an MSP of $0.41 per Wp for perovskite PV modules with a 16% module e"


def base_rows():
    """The agent's own output rows (pilot/out/<study>_v2.csv) that the student checked and judged correct."""
    correct = {(r["field"], r["case"]) for r in csv.DictReader(open(CHECKED, encoding="utf-8"))
               if r["student_verdict"] == "correct"}
    rows = {}
    for r in csv.DictReader(open(AGENT_OUT, encoding="utf-8")):
        if (r["field"], r["case"]) in correct and r["field"] in ("module_cost", "back_contact", "tco"):
            rows.setdefault(r["field"], r)
    return rows


def injections(base):
    """(name, what was changed, the gate expected to catch it, the changed row)."""
    def changed(field, **new):
        row = dict(base[field])
        row.update(new)
        row["check_status"] = "agent_only"      # the planted row does not flag itself
        return row

    mc = base["module_cost"]
    return [
        ("wrong_doi", f"DOI of another real paper ({OTHER_DOI})", "Gate 1 DOI",
         changed("module_cost", doi=OTHER_DOI)),
        ("invented_quote", "quote rewritten with a number the paper never prints", "Gate 2 quote",
         changed("module_cost", value="24.5", quote="We calculate the direct manufacturing cost ($24.5 per m2)")),
        ("wrong_page", f"page {mc['pdf_page']} changed to 4", "Gate 2 quote",
         changed("module_cost", pdf_page="4")),
        ("value_not_in_quote", f"value {mc['value']} changed to 37.1 (digits swapped)", "Gate 2 quote",
         changed("module_cost", value="37.1")),
        ("per_m2_read_as_per_W", "unit USD/m2 changed to USD/W (31.7 USD per W)", "Gate 3 unit (plausible range)",
         changed("module_cost", unit="USD/W", unit_printed="$ per W")),
        ("per_energy_unit", "unit changed to USD/kWh (an LCOE-type unit)", "Gate 3 unit + Gate 4 meaning",
         changed("module_cost", unit="USD/kWh", unit_printed="$ per kWh")),
        ("price_as_cost", "the selling price (MSP 0.41 USD/Wp, p. 5) entered as module_cost", "Gate 4 meaning",
         changed("module_cost", case="Reference module MSP", value="0.41", unit="USD/Wp", unit_printed="$ per Wp",
                 pdf_page="5", quote=MSP_QUOTE)),
        ("category_not_allowed", "back_contact 'Al' changed to 'aluminium foil'", "Gate 3 allowed values",
         changed("back_contact", value="aluminium foil")),
        # A known limit, planted on purpose: the value is allowed and the quote is real, but the quote says Al.
        # The code does not read what a category quote means, so only a person can catch this one.
        ("category_contradicts_quote", "back_contact 'Al' changed to 'Ag' (quote still says Al)",
         "none expected: a known limit of the code", changed("back_contact", value="Ag")),
    ]


def run_gates(rows, papers, fields, units):
    pdf = PILOT / papers[STUDY]["fulltext_file"]
    pages = pdftext.load_pages_with_si(pdf)
    dois = {gates.clean_doi(r["doi"]) for r in rows}
    doi_info = {d: gates.openalex_lookup(d) for d in dois}
    return [gates.check_row(r, fields, units, pages, doi_info, papers[STUDY]["doi"]) for r in rows]


def main():
    fields, units, papers = gates.load_rules()
    base = base_rows()
    planted = injections(base)
    controls = [("control_" + f, "unchanged row the student judged correct", "none (should pass)", dict(r))
                for f, r in base.items()]
    cases = controls + planted
    results = run_gates([c[3] for c in cases], papers, fields, units)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    out_rows = []
    for (name, what, expected, row), res in zip(cases, results):
        flagged = res["check_status"] == "needs_human_check"
        failed = [g.replace("gate_", "") for g in ("gate_doi", "gate_quote", "gate_unit", "gate_meaning")
                  if res[g] == "fail"]
        out_rows.append({"case": name, "what_was_changed": what, "expected_gate": expected,
                         "field": row["field"], "value": row["value"], "unit": row.get("unit", ""),
                         "gates_failed": "; ".join(failed) or "none",
                         "sent_to_person": "yes" if flagged else "no",
                         "result": ("false alarm" if flagged else "passed, correct")
                         if name.startswith("control_") else ("CAUGHT" if flagged else "MISSED"),
                         "gate_notes": res["gate_notes"]})
    with open(OUT, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(out_rows[0].keys()))
        w.writeheader()
        w.writerows(out_rows)

    print(f"{'case':<27} {'gates failed':<15} result")
    for r in out_rows:
        print(f"{r['case']:<27} {r['gates_failed']:<15} {r['result']}")
    caught = sum(r["result"] == "CAUGHT" for r in out_rows)
    missed = [r["case"] for r in out_rows if r["result"] == "MISSED"]
    alarms = sum(r["result"] == "false alarm" for r in out_rows)
    print(f"\nPlanted mistakes caught: {caught} of {len(planted)}; "
          f"false alarms on the {len(controls)} unchanged rows: {alarms}")
    if missed:
        print("Missed (only a person can catch these): " + ", ".join(missed))
    print(f"-> {OUT.relative_to(PILOT.parent)}")


if __name__ == "__main__":
    main()
