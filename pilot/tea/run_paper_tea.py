"""One command: a device paper in, a sourced cost estimate out. Agent code (Claude), 2026-12-11.

Usage (from the repo folder):
    python3 -I pilot/tea/run_paper_tea.py <study_id> [<study_id> ...] [--set <label>]

Before: the paper has a row in pilot/papers.csv and its PDF in pilot/fulltext/ (downloads stay with the student).
Steps, each skipped when its output already exists (outputs are never overwritten):
1. pilot/run_pipeline.py <set> <study_id> --stack: page text, full-text screening, cost extraction if the paper
   has its own cost result, and the device stack (prompt_stack_v1) with its gates.
2. pilot/tea/run_swap_agent.py <study_id>: the layer-swap agent (its VERSION, now prompt_swap_v4) writes the swap table in an
   isolated workspace; gates (names, quote, numbers, range, unit; EUR converted to USD); cost per case in 2025 USD
   per m2 and per W at Chang's 12 % module efficiency, marked LOWER BOUND when a number is missing.
3. A short report: pilot/out/<study_id>_tea_summary.md (stack, swaps that need a human check, cost per case, and
   the paper's own cost result when it has one).
Every output stays agent_only or needs_human_check until the student checks it (CLAUDE.md 1.8).
"""
import csv
import subprocess
import sys
from pathlib import Path

TEA = Path(__file__).resolve().parent
PILOT = TEA.parent
REPO = PILOT.parent
OUT = PILOT / "out"
sys.path.insert(0, str(TEA))
sys.path.insert(0, str(PILOT / "tools"))
from run_swap_agent import VERSION  # noqa: E402  (the frozen agent version, swap_v4; was hard-coded swap_v2)


def run(cmd):
    print("$ " + " ".join(str(c) for c in cmd), flush=True)
    done = subprocess.run([sys.executable, "-I", *map(str, cmd)], cwd=REPO, text=True, capture_output=True)
    print(done.stdout[-4000:], done.stderr[-2000:], flush=True)
    if done.returncode:
        sys.exit(f"step failed: {cmd[0]}")


def read(path):
    if not path.exists():
        return []
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def summary(sid):
    stack = read(OUT / f"{sid}_stack_v1_gated.csv")
    swaps = read(OUT / f"{sid}_{VERSION}.csv")
    cost = read(OUT / f"{sid}_{VERSION}_cost.csv")
    own = [r for r in read(OUT / f"{sid}_v3_gated.csv") if (r.get("quantity") or r.get("field")) == "module_cost"]
    lines = [f"# {sid}: cost estimate by the layer-swap agent (agent output, not yet checked)", "",
             "## Device stack (prompt_stack_v1)", ""]
    lines += [f"- {r['case']}: {r['value']} ({r['check_status']})" for r in stack if r["field"] == "layer_material"]
    lines += ["", "## Swaps that need a human check", ""]
    lines += [f"- [{r['case']}] {r['action']} {r['step']} {r['item']} -> {r['new_item']}: {r['check_reason'] or r['why'][:200]}"
              for r in swaps if r.get("check_status") == "needs_human_check"]
    lines += ["", "## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]", "",
              "| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |",
              "|---|---|---|---|---|---|---|---|"]
    lines += [f"| {r['case']} | {r['nominal_USD2025_per_m2']} | {r['p10']} | {r['median']} | {r['p90']} | "
              f"{r['nominal_USD2025_per_W_at_12pct']} | {r['lower_bound']} | {r['not_costed']} |" for r in cost]
    if own:
        lines += ["", "## The paper's own cost result (prompt_extract_v3, not yet checked)", ""]
        lines += [f"- {r['case']}: {r['value']} {r['unit']} ({r.get('source_loc') or r.get('pdf_page', '')}): \"{r['quote'][:160]}\"" for r in own]
    lines += ["", "Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's "
              "existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module "
              "efficiency, not the paper's cell efficiency."]
    path = OUT / f"{sid}_tea_summary.md"
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    return path


def main(argv):
    args = argv[1:]
    label = "tea"
    if "--set" in args:
        i = args.index("--set")
        label = args[i + 1]
        del args[i:i + 2]
    for sid in args:
        if not (OUT / f"{sid}_stack_v1_gated.csv").exists():
            run([PILOT / "run_pipeline.py", label, sid, "--stack"])
        run([TEA / "run_swap_agent.py", sid] + (["--eval-only"] if (OUT / f"{sid}_{VERSION}_raw.json").exists() else []))
        print(f"-> {summary(sid).relative_to(REPO)}")


if __name__ == "__main__":
    main(sys.argv)
