"""One-command demo of the TEA extraction agent (competition pilot).

    python3 -I pilot/run_demo.py

Runs in about a minute, needs only the Python standard library and the files in the repo
(the saved page texts in pilot/fulltext/ are needed for steps 2 and 3; they are not in git because of
copyright, so on another computer those steps say what is missing). It does NOT call the language model:
the agent's outputs shown here were made earlier and are logged in notes/agent_runs.csv.

Steps (1 to 4: the extraction agent; 5: the cost agent):
  1. The pipeline in numbers: search -> title/abstract screening -> full texts -> full-text check.
  2. The gates on one real agent output (song2017a, prompt v2): what passes, what goes to a person.
  3. Planted mistakes: which ones the gates catch, and one they cannot (pilot/tools/demo_injected_errors.py).
  4. Accuracy from the student's hand checks, and how many real errors were sent to a person.
  5. The cost agent (layer swap, frozen prompt_swap_v4): the cost model rebuilds Chang 2017 Seq C; the swap table
     of one unseen final-test paper (cao2022a) with its gates and sources; its cost range; the final-test accuracy
     from the student's verdicts (added 2026-12-13).
  6. The figure (pilot/demo/accuracy_figure.svg) and the unit tests of the code.
Nothing in pilot/out or pilot/eval is changed.
"""
import collections
import csv
import subprocess
import sys
from pathlib import Path

PILOT = Path(__file__).resolve().parent
REPO = PILOT.parent
sys.path.insert(0, str(PILOT / "tools"))
import gates  # noqa: E402
import pdftext  # noqa: E402


def heading(n, text):
    print(f"\n{'=' * 78}\n{n}. {text}\n{'=' * 78}")


def read(path):
    return list(csv.DictReader(open(path, encoding="utf-8")))


def step1_pipeline():
    heading(1, "The pipeline in numbers")
    ta = read(PILOT / "screening" / "screening_v2.csv")
    c = collections.Counter(r["decision"] for r in ta)
    print(f"OpenAlex search records screened on title and abstract (agent, screening v2): {len(ta)}")
    print(f"  include {c['include']}, unclear {c['unclear']}, exclude {c['exclude']}")
    order = read(PILOT / "screening" / "download_order_seed20261206.csv")
    log = read(PILOT / "screening" / "download_log_seed20261206.csv")
    s = collections.Counter(r["status"] for r in log)
    print(f"Seeded download order (seed 20261206): {len(order)} records; worked through so far: {len(log)}")
    print("  " + ", ".join(f"{k} {v}" for k, v in s.most_common()))
    judged = right = 0
    for f in sorted((PILOT / "eval").glob("fulltext_eval_v1*.csv")):
        rows = read(f)
        judged += len(rows)
        right += sum(r["decision_correct"] == "True" for r in rows)
    if judged:
        print(f"Full-text check (agent, prompt_fulltext_v1) against the student's final decision: "
              f"{right} of {judged} papers ({100 * right / judged:.0f} %)")
    papers = read(PILOT / "papers.csv")
    print(f"Papers in pilot/papers.csv: {len(papers)} "
          f"({sum(p['role'] == 'test' for p in papers)} test, {sum(p['role'] != 'test' for p in papers)} development)")


def step2_gates():
    heading(2, "The gates on one real agent output (song2017a, prompt v2)")
    rows = read(PILOT / "out" / "song2017a_v2.csv")
    fields, units, papers = gates.load_rules()
    pdf = PILOT / papers["song2017a"]["fulltext_file"]
    if not pdftext.pages_file(pdf).exists() and not pdf.exists():
        print(f"Skipped: the full text {pdf.relative_to(REPO)} is not on this computer (not in git).")
        return
    pages = pdftext.load_pages_with_si(pdf)
    doi_info = {d: gates.openalex_lookup(d) for d in {gates.clean_doi(r["doi"]) for r in rows}}
    results = [gates.check_row(r, fields, units, pages, doi_info, papers["song2017a"]["doi"]) for r in rows]
    for g in ("gate_doi", "gate_quote", "gate_unit", "gate_meaning"):
        cnt = collections.Counter(r[g] for r in results)
        print(f"  {g:<13} " + ", ".join(f"{k} {v}" for k, v in sorted(cnt.items())))
    sent = [(row, res) for row, res in zip(rows, results) if res["check_status"] == "needs_human_check"]
    print(f"  rows: {len(rows)}; sent to a person: {len(sent)}; passed (student still checks a sample): "
          f"{len(rows) - len(sent)}")
    mc = [r for r in rows if r["field"] == "module_cost" and r["value"]]
    for r in mc[:3]:
        print(f"  e.g. module_cost = {r['value']} {r['unit']} [{r['case']}], PDF p. {r['pdf_page']}: "
              f"\"{r['quote'][:70]}\"")


def step3_injected():
    heading(3, "Planted mistakes: what the gates catch")
    import demo_injected_errors
    demo_injected_errors.main()


def step4_accuracy():
    heading(4, "Accuracy from the student's hand checks")
    for label, name in (("v2", "Test set 1 (prompt v2, 9 papers, sample)"),
                        ("v2_set2", "Test set 2 (prompt v2, 19 papers, sample)"),
                        ("v3_set3_all", "Test set 3 (prompt v3, 5 papers, every row)")):
        path = PILOT / "eval" / f"accuracy_{label}.csv"
        if not path.exists():
            print(f"  {name}: not yet checked")
            continue
        by = {r["name"]: r for r in read(path)}
        t, m = by["TOTAL"], by["module_cost"]
        print(f"  {name}: all rows {t['correct']} of {t['rows_judged']} ({t['accuracy_pct']} %), "
              f"module_cost {m['correct']} of {m['rows_judged']} ({m['accuracy_pct']} %)")
    gc = PILOT / "eval" / "gate_compare.csv"
    if gc.exists():
        rows = read(gc)
        wrong = [r for r in rows if r["wrong"] == "True"]
        sent = [r for r in wrong if "True" in (r["agent_flag"], r["code_new"])]
        by_code = [r for r in wrong if r["code_new"] == "True"]
        ok = [r for r in rows if r["wrong"] != "True"]
        print(f"  Real errors found in the checks (test sets 1 and 2): {len(wrong)}; sent to a person by the agent's "
              f"own flag or the gates: {len(sent)}; by the gate code alone: {len(by_code)}")
        print(f"  Correct rows also sent to a person (extra work, not errors): "
              f"{sum('True' in (r['agent_flag'], r['code_new']) for r in ok)} of {len(ok)}")
        print("  (The current gates were tuned on these same rows, so the gate numbers are a development result.)")


def step5_cost_agent(sid="cao2022a", final="swap_v4_final"):
    heading(5, f"The cost agent (layer swap, frozen prompt_swap_v4) on an unseen paper ({sid})")
    sys.path.insert(0, str(PILOT / "tea"))
    from run_swap_agent import GATES, VERSION, unit_factor
    val = PILOT / "tea" / "results" / "chang2017_seqC_validation.csv"
    if val.exists():
        for r in read(val):
            if r["case"].startswith("fractional") and r["quantity"] in ("nominal", "median"):
                print(f"  Cost model check, Chang 2017 Seq C rebuilt with no swap ({r['quantity']}): "
                      f"{r['model_USD_per_m2']} vs paper {r['chang2017_USD_per_m2']} USD/m2 "
                      f"({r['difference_pct']} %)")
    swaps_path = PILOT / "out" / f"{sid}_{VERSION}.csv"
    if not swaps_path.exists():
        print(f"  Skipped: {swaps_path.relative_to(REPO)} not found.")
        return
    rows = [r for r in read(swaps_path) if r["action"] != "source_only"]   # source_only = extra quote of a row
    acts = collections.Counter(r["action"] for r in rows)
    print(f"  Swap table proposed by the agent: {len(rows)} rows (" +
          ", ".join(f"{k} {v}" for k, v in acts.most_common()) + ")")
    fails = collections.Counter(g for r in rows for g in GATES if str(r.get(g, "")).startswith(("fail", "warn")))
    sent = sum(r["check_status"] == "needs_human_check" for r in rows)
    print(f"  {len(GATES)} gates per row; sent to a person: {sent} (agent's own flag or a gate); "
          f"gate failures: " + (", ".join(f"{g} {n}" for g, n in fails.most_common()) or "none"))
    lines = []
    for r in rows:
        if r["action"] in ("add_line", "replace_item") and r["new_usage_nominal"] and r["new_price_nominal"]:
            u, pr = unit_factor(r["new_usage_unit"], "usage"), unit_factor(r["new_price_unit"], "price")
            if u and pr:
                usd = float(r["new_usage_nominal"]) * u[1] * float(r["new_price_nominal"]) * pr[1]
                lines.append((usd, r))
    seen = set()
    print("  Largest new material lines (usage x price, price-year dollars, before CPI):")
    for usd, r in sorted(lines, key=lambda x: -x[0]):
        if r["new_item"] in seen:
            continue
        seen.add(r["new_item"])
        print(f"    {r['new_item']}: {r['new_usage_nominal']} {r['new_usage_unit']}/m2 x {r['new_price_nominal']} "
              f"{r['new_price_unit']} ({r['new_price_year']}) = {usd:.2f} USD/m2; source {r['source_study']} "
              f"p. {r['source_page']}: \"{r['source_quote'][:60]}...\"")
        if len(seen) == 3:
            break
    cost_path = PILOT / "out" / f"{sid}_{VERSION}_cost.csv"
    if cost_path.exists():
        print("  Cost per case [2025 USD, Monte Carlo 5000 draws]:")
        for r in read(cost_path):
            missing = r["not_costed"].count("(number missing)")
            print(f"    {r['case']:<11} nominal {r['nominal_USD2025_per_m2']} USD/m2, P10-P90 {r['p10']}-{r['p90']}, "
                  f"{r['nominal_USD2025_per_W_at_12pct']} USD/W at 12 %"
                  + (f"; LOWER BOUND ({missing} items have no number)" if r["lower_bound"] == "yes" else ""))
    ver = PILOT / "eval" / f"swap_check_{final}.csv"
    if ver.exists():
        v = [r for r in read(ver) if r["row_no"] != "missed"]
        c = collections.Counter(r["verdict"] for r in v)
        missed = sum(1 for r in read(ver) if r["row_no"] == "missed" and r["verdict"] == "missed" and r["note"].strip())
        judged = len(v) - c["unsure"]
        papers = list(dict.fromkeys(r["study_id"] for r in v))
        print(f"  Final test of the frozen agent ({len(papers)} unseen papers: {', '.join(papers)}), student's verdicts:")
        print(f"    {c['correct']} of {judged} judged rows correct ({100 * c['correct'] / judged:.1f} %); "
              f"unsure {c['unsure']}; wrong " + ", ".join(f"{k[6:]} {n}" for k, n in sorted(c.items())
                                                           if k.startswith("wrong")) + f"; missed {missed}")
    print(f"  Full report: {(PILOT / 'out' / f'{sid}_tea_summary.md').relative_to(REPO)}")


def step6_figure_and_tests():
    heading(6, "Figure and unit tests")
    subprocess.run([sys.executable, "-I", str(PILOT / "tools" / "make_accuracy_figure.py")], check=False)
    r = subprocess.run([sys.executable, "-I", "-m", "unittest", "discover", "-s", str(PILOT / "tests")],
                       capture_output=True, text=True, cwd=REPO)
    print("unit tests: " + " ".join(r.stderr.strip().splitlines()[-3:]))


def main():
    sys.stdout.reconfigure(line_buffering=True)   # keep our lines and the subprocess lines in order
    step1_pipeline()
    step2_gates()
    step3_injected()
    step4_accuracy()
    step5_cost_agent()
    step6_figure_and_tests()


if __name__ == "__main__":
    main()
