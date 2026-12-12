"""Layer-swap agent: the agent proposes the swap table, code checks it. Agent code (Claude), 2026-12-11.

Usage (from the repo folder):
    python3 -I pilot/tea/run_swap_agent.py chen2019a              run prompt_swap_v1 on one paper
    python3 -I pilot/tea/run_swap_agent.py chen2019a --dry-run    build the workspace only, call nothing
    python3 -I pilot/tea/run_swap_agent.py chen2019a --eval-only  gates, cost and evaluation of a saved run

Steps:
1. Workspace (a new temporary folder, outside the repo): the paper's device stack (pilot/out/<id>_stack_v1_gated.csv),
   Chang Seq C material lines and steps, layer_map_v1.csv, and a library of page texts of every paper in
   pilot/papers.csv (one file per page; SI pages continue the numbering, as in pdftext.load_pages_with_si).
   NOT in the workspace: our swap tables, results, README and notes, so the agent cannot copy the answer.
2. One headless call (claude -p, model below) with only Read, Grep and Glob; reading anything under /Users (the
   repo and the home folder) is denied by permission rules. Every tool call is logged
   (pilot/out/<id>_swap_v1_tools.json) and audited by code: a run that touched a path outside the workspace is
   rejected.
3. Gates on every row (code decides, CLAUDE.md 1.8):
   names   - the step and item exist in Chang Seq C and the swaps apply without error;
   quote   - every source quote is on its stated page (same normalisation as gates.py);
   numbers - every number of a new line appears in one of the row's quotes, or the row is labelled [C] with a
             formula in 'why' (then 'computed');
   range   - low <= nominal <= high, none missing;
   unit    - price in USD/<unit> and usage in the same <unit> (added after the first unseen papers).
   A row that fails a gate, or that the agent flagged, is needs_human_check; the others are agent_only.
4. Cost per case (run_swap.cost_case: 2025 USD, Monte Carlo 5000) if every number is present.
5. Evaluation against the student-checked swap table pilot/tea/swaps/<id>_v1.csv, when it exists: which actions
   match, which numbers match, and the cost difference. Writes pilot/out/<id>_swap_v1_eval.csv.
6. Log: one row in notes/agent_runs.csv.
"""
import csv
import json
import re
import shutil
import subprocess
import sys
import tempfile
import time
from datetime import date
from pathlib import Path

TEA = Path(__file__).resolve().parent
PILOT = TEA.parent
REPO = PILOT.parent
sys.path.insert(0, str(TEA))
sys.path.insert(0, str(PILOT / "tools"))
import chang_coo  # noqa: E402
import cpi  # noqa: E402
import gates  # noqa: E402
import model  # noqa: E402
import pdftext  # noqa: E402
import price_lookup  # noqa: E402
import run_chang_validation as ref  # noqa: E402
import run_swap  # noqa: E402
import fx  # noqa: E402

MODEL = "claude-opus-5-5"
VERSION = "swap_v4"          # --prompt v1 / v2 / v3 give the earlier versions (outputs kept)
PROMPT = PILOT / "agent" / f"prompt_{VERSION}.md"
LAYER_MAP = "layer_map_v2.csv"   # v2 (2026-12-12): perovskite ions need lines; laser steps stay. v1: earlier runs
FIX_PROMPT = PILOT / "agent" / "prompt_swap_fix_v3.md"   # v2: first v3 runs (raw_fixv2); v1: first v2 runs (raw_fix1)
TIMEOUT_S = 2400
OUT = PILOT / "out"
SWAP_COLUMNS = ["case", "action", "step", "item", "new_line_id", "new_step", "new_tool", "new_category", "new_item",
                "new_usage_nominal", "new_usage_low", "new_usage_high", "new_usage_unit", "new_price_nominal",
                "new_price_low", "new_price_high", "new_price_unit", "new_price_year", "new_source_loc", "new_flags",
                "why", "source_study", "source_pdf", "source_page", "source_quote"]
EXTRA_COLUMNS = ["label", "needs_human_check", "check_reason", "price_source_study", "usage_source_study",
                 "gate_names", "gate_quote", "gate_numbers", "gate_range", "gate_unit", "gate_tool", "gate_source",
                 "gate_year", "gate_place", "gate_lookup", "gate_scale", "check_status", "extractor"]
GATES = ("gate_names", "gate_quote", "gate_numbers", "gate_range", "gate_unit", "gate_tool", "gate_source",
         "gate_year", "gate_place", "gate_lookup", "gate_scale")
TIERS_FILE = PILOT / "agent" / "source_tiers.csv"   # [A] tiers by Claude, 2026-12-11; years from OpenAlex
EQ_PARAMS = chang_coo.EQ_PARAMS
FX = fx.load()
EFFICIENCY_PCT = 12.0  # Chang Seq C module efficiency (Table 5, PDF p11) used for USD/W [A: the device's own
                       # efficiency is a lab cell value, not a module value]
TOOL_ONLY_STEPS = {st for st, _ in chang_coo.SEQ_C_STEPS} - {x["step"] for x in ref.material_lines()}
NUM_FIELDS = ["new_usage_nominal", "new_usage_low", "new_usage_high", "new_price_nominal", "new_price_low",
              "new_price_high"]

_num = {"type": ["number", "null"]}
_str = {"type": "string"}
_sources = {"type": "array", "items": {
    "type": "object", "required": ["study_id", "page", "quote", "supports"],
    "properties": {"study_id": _str, "page": {"type": "integer"}, "quote": _str, "supports": _str}}}


def schema(version):
    """Structured-output schema. v2 adds the action add_step, the row field new_tool and the list new_tools."""
    actions = ["remove_step", "remove_item", "replace_item", "add_line", "note"]
    row_req = ["case", "action", "step", "item", "new_line_id", "new_step", "new_item", "new_usage_nominal",
               "new_usage_low", "new_usage_high", "new_usage_unit", "new_price_nominal", "new_price_low",
               "new_price_high", "new_price_unit", "new_price_year", "new_flags", "why", "label",
               "needs_human_check", "check_reason", "sources"]
    row_props = {
        "case": _str, "action": {"type": "string", "enum": actions},
        "step": _str, "item": _str, "new_line_id": _str, "new_step": _str, "new_item": _str,
        "new_usage_nominal": _num, "new_usage_low": _num, "new_usage_high": _num, "new_usage_unit": _str,
        "new_price_nominal": _num, "new_price_low": _num, "new_price_high": _num, "new_price_unit": _str,
        "new_price_year": {"type": ["integer", "null"]}, "new_flags": _str, "why": _str,
        "label": {"type": "string", "enum": ["[V]", "[C]", "[A]"]},
        "needs_human_check": {"type": "boolean"}, "check_reason": _str, "sources": _sources}
    top_req, top_props = ["rows", "stack_notes", "summary"], {"stack_notes": _str, "summary": _str}
    if version not in ("swap_v1", "swap_v2"):
        _sid = {"type": ["string", "null"]}
        row_req += ["price_source_study", "usage_source_study"]
        row_props.update(price_source_study=_sid, usage_source_study=_sid)
    if version != "swap_v1":
        actions.append("add_step")
        row_req.append("new_tool")
        row_props["new_tool"] = _str
        triple = {"type": ["object", "null"], "required": ["nominal", "low", "high"],
                  "properties": {"nominal": _num, "low": _num, "high": _num}}
        top_req.append("new_tools")
        top_props["new_tools"] = {"type": "array", "items": {
            "type": "object",
            "required": ["tool", *EQ_PARAMS, "price_year", "why", "label", "needs_human_check", "check_reason",
                         "sources"],
            "properties": {"tool": _str, **{q: triple for q in EQ_PARAMS}, "price_year": {"type": ["integer", "null"]},
                           "why": _str, "label": {"type": "string", "enum": ["[V]", "[C]", "[A]"]},
                           "needs_human_check": {"type": "boolean"}, "check_reason": _str, "sources": _sources}}}
    top_props["rows"] = {"type": "array", "items": {"type": "object", "required": row_req, "properties": row_props}}
    return {"type": "object", "required": top_req, "properties": top_props}


# ---------------------------------------------------------------- 1. workspace

def tiers():
    with open(TIERS_FILE, newline="", encoding="utf-8") as f:
        return {r["study_id"]: r for r in csv.DictReader(f)}


def gate_source_year(r, tier_table):
    """v3 gates (added 2026-12-11 after the student's check of v2): the tier of the price and usage sources
    (agent/source_tiers.csv, the student's rule: tier 1 own factory cost model; tier 2 only when no tier 1 has the
    material, flagged; tier 3 never, except in a scenario case), and the price year against the source's OpenAlex
    publication year. 'warn' sends the row to the student; 'fail' also goes back to the fix round."""
    if "price_source_study" not in r or r["action"] not in ("replace_item", "add_line"):
        return "n/a", "n/a"
    in_sources = {x["study_id"] for x in r["sources"]}
    scenario = any(f in (r.get("new_flags") or "") for f in ("scenario", "lab_scale"))
    msgs = []
    for side in ("price", "usage"):
        sid = r.get(f"{side}_source_study")
        if r.get(f"new_{side}_nominal") is None:
            continue
        if not sid:
            msgs.append(f"fail: no {side}_source_study")
        elif sid not in in_sources:
            msgs.append(f"fail: {side} source {sid} is not among the row's sources")
        elif sid not in tier_table:
            msgs.append(f"fail: {side} source {sid} is not in source_tiers.csv")
        else:
            t = tier_table[sid]["tier"]
            if t == "3":
                msgs.append(f"{'warn' if scenario else 'fail'}: {side} from tier 3 ({sid}, "
                            f"{tier_table[sid]['kind']})" + (" in a scenario" if scenario else ""))
            elif t == "2":
                msgs.append(f"warn: {side} from tier 2 ({sid}); check that no tier-1 source has it")
    msgs.sort(key=lambda m: not m.startswith("fail"))   # a failure first, so the cell starts with "fail"
    src = "; ".join(msgs) or "pass"
    year, ps = r.get("new_price_year"), r.get("price_source_study")
    if year is None or not ps or ps not in tier_table:
        return src, "n/a"
    pub = int(tier_table[ps]["pub_year_openalex"])
    if int(year) > pub:
        return src, f"fail: price year {year} is after the source's publication year {pub}"
    if "cost_year_assumed" in (r.get("new_flags") or "") and int(year) != pub - 1:
        return src, f"fail: cost_year_assumed needs {pub - 1} ({ps} published {pub}, OpenAlex), not {year}"
    return src, "pass"


def papers():
    with open(PILOT / "papers.csv", newline="", encoding="utf-8") as f:
        return {r["study_id"]: r for r in csv.DictReader(f)}


def write_csv(path, rows, cols):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols, extrasaction="ignore", lineterminator="\n")
        w.writeheader()
        w.writerows(rows)


def build_workspace(study_id):
    ws = Path(tempfile.mkdtemp(prefix=f"swap_ws_{study_id}_"))
    (ws / "inputs").mkdir()
    stack = OUT / f"{study_id}_stack_v1_gated.csv"
    if not stack.exists():
        sys.exit(f"no device stack for {study_id}: run run_pipeline.py with --stack first")
    with open(stack, newline="", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    write_csv(ws / "inputs" / "stack.csv", rows,
              ["field", "case", "value", "value_low", "value_high", "unit", "pdf_page", "quote", "check_status", "note"])
    lines = ref.material_lines()
    write_csv(ws / "inputs" / "chang_seqC_lines.csv", lines,
              ["step", "item", "usage_nominal", "usage_low", "usage_high", "usage_unit", "price_nominal",
               "price_low", "price_high", "price_unit", "price_year", "source_loc"])
    write_csv(ws / "inputs" / "chang_seqC_steps.csv",
              [{"step": "FTO Glass Receipt", "tool": "none (bought item)"}]
              + [{"step": s, "tool": t} for s, t in chang_coo.SEQ_C_STEPS], ["step", "tool"])
    shutil.copy(TEA / LAYER_MAP, ws / "inputs" / "layer_map.csv")
    if VERSION not in ("swap_v1", "swap_v2"):
        write_csv(ws / "inputs" / "source_tiers.csv", list(tiers().values()),
                  ["study_id", "tier", "kind", "pub_year_openalex", "reason"])
    eq = chang_coo.load_equipment()
    write_csv(ws / "inputs" / "chang_tools.csv",
              [{"tool": t, **{f"{q}_{k}": v[q][i] for q in EQ_PARAMS for i, k in enumerate(("nominal", "low", "high"))},
                "price_year": run_swap.CHANG_YEAR, "source_loc": "Chang 2017 Tables 6 and 7 (PDF p11-12)"}
               for t, v in eq.items()],
              ["tool"] + [f"{q}_{k}" for q in EQ_PARAMS for k in ("nominal", "low", "high")] + ["price_year", "source_loc"])
    lib = ws / "library"
    lib.mkdir()
    index = []
    for sid, p in papers().items():
        pdf = PILOT / p["fulltext_file"]
        if not pdftext.pages_file(pdf).exists():
            continue
        pages = pdftext.load_pages_with_si(pdf)
        (lib / sid).mkdir()
        for i, text in enumerate(pages, start=1):
            (lib / sid / f"p{i:03d}.txt").write_text(text, encoding="utf-8")
        index.append({"study_id": sid, "doi": p["doi"], "title": p["short_title"], "pages": len(pages)})
    write_csv(lib / "index.csv", index, ["study_id", "doi", "title", "pages"])
    return ws, len(index)


# ---------------------------------------------------------------- 2. the call, with an audit of every tool call

def claude_bin():
    found = shutil.which("claude") or str(Path.home() / ".local" / "bin" / "claude")
    if not Path(found).exists():
        sys.exit("claude (Claude Code CLI) not found")
    return found


def call(ws, prompt):
    cmd = [claude_bin(), "-p", prompt, "--output-format", "stream-json", "--verbose",
           "--json-schema", json.dumps(schema(VERSION)), "--model", MODEL,
           "--allowedTools", "Read", "Grep", "Glob",
           "--disallowedTools", "Bash", "Write", "Edit", "NotebookEdit", "WebFetch", "WebSearch",
           "Read(//Users/**)", "Grep(//Users/**)", "Glob(//Users/**)",
           "--permission-mode", "dontAsk"]
    start = time.time()
    done = subprocess.run(cmd, cwd=ws, capture_output=True, text=True, timeout=TIMEOUT_S, stdin=subprocess.DEVNULL)
    tools, result = [], None
    for line in done.stdout.splitlines():
        try:
            d = json.loads(line)
        except json.JSONDecodeError:
            continue
        if d.get("type") == "assistant":
            for c in d["message"].get("content", []):
                if c.get("type") == "tool_use":
                    tools.append({"tool": c["name"], "input": c["input"]})
        elif d.get("type") == "result":
            result = d
    return result, tools, time.time() - start, done.stderr[-500:]


def audit(tools, ws):
    """Paths the agent asked for that are outside the workspace (should be none: the deny rules block them)."""
    bad = []
    root = str(ws.resolve())
    # Claude Code saves a long tool result of this same session to ~/.claude/projects/<workspace slug>/<session>/
    # tool-results/ and the agent may read it back: that is its own output, not ours, so it is allowed
    own = str(Path.home() / ".claude" / "projects" / re.sub(r"[^A-Za-z0-9]", "-", root)) + "/"
    for t in tools:
        for key in ("file_path", "path"):
            p = t["input"].get(key)
            if not p or not Path(p).is_absolute():
                continue
            rp = str(Path(p).resolve())
            if rp.startswith(root) or (rp.startswith(own) and "/tool-results/" in rp):
                continue
            bad.append(f"{t['tool']} {p}")
    return bad


# ---------------------------------------------------------------- 3. gates

def fmt_numbers(x):
    """Ways a number can be printed: 0.15, .15, 150, 150.0, 1,000 ..."""
    s = repr(float(x)).rstrip("0").rstrip(".")
    forms = {s, s.lstrip("0") if s.startswith("0.") else s}
    if float(x) == int(x):
        forms |= {str(int(x)), f"{int(x):,}"}
    return forms


def in_quotes(x, quotes):
    text = " ".join(quotes)
    return any(re.search(rf"(?<![\d.]){re.escape(f)}(?![\d])", text) for f in fmt_numbers(x))


def quote_fails(sources, library_pages):
    fails = []
    for s in sources:
        pages = library_pages.get(s["study_id"])
        if not pages or not 1 <= s["page"] <= len(pages):
            fails.append(f"{s['study_id']} p{s['page']}: no such page")
        elif gates.normalise(s["quote"]) not in gates.normalise(pages[s["page"] - 1]):
            fails.append(f"{s['study_id']} p{s['page']}: quote not on page")
    return fails


def gate_tools(new_tools, library_pages):
    """Gates on each new tool type (prompt_swap_v2): quote, numbers (each input in a quote or [C]), range.
    A tool is usable for the cost only if every input is present and no gate fails."""
    for t in new_tools:
        fails = quote_fails(t["sources"], library_pages)
        t["gate_quote"] = "pass" if not fails else "fail: " + "; ".join(fails)
        if not t["sources"]:
            t["gate_quote"] = "fail: no source"
        missing = [q for q in EQ_PARAMS if not t.get(q) or any(t[q].get(k) is None for k in ("nominal", "low", "high"))]
        quotes = [x["quote"] for x in t["sources"]]
        not_quoted = [f"{q}.{k}" for q in EQ_PARAMS if q not in missing for k in ("nominal", "low", "high")
                      if not in_quotes(t[q][k], quotes)]
        if missing:
            t["gate_numbers"] = "fail: missing " + ", ".join(missing)
        elif not not_quoted:
            t["gate_numbers"] = "pass"
        elif t["label"] == "[C]" and re.search(r"[=x×/*]", t["why"]):
            t["gate_numbers"] = "computed: " + ", ".join(not_quoted)
        else:
            t["gate_numbers"] = "fail: not in a quote: " + ", ".join(not_quoted)
        bad_range = [q for q in EQ_PARAMS if q not in missing
                     and not t[q]["low"] <= t[q]["nominal"] <= t[q]["high"]]
        t["gate_range"] = ("fail: low <= nominal <= high: " + ", ".join(bad_range) if bad_range
                           else "fail: no price year" if not t.get("price_year") else "pass")
        t["usable"] = not any(str(t[g]).startswith("fail") for g in ("gate_quote", "gate_numbers", "gate_range"))
        t["check_status"] = "needs_human_check" if (not t["usable"] or t["needs_human_check"]) else "agent_only"
    return new_tools


def gate_rows(rows, library_pages, tools_ok=None):
    """Adds gate columns and check_status to every agent row (dicts in the agent's output format).
    tools_ok: tool types a new step may use (Chang's tools plus the new tools that passed gate_tools)."""
    lines = ref.material_lines()
    tools_ok = set(chang_coo.load_equipment()) | set(tools_ok or ())
    tier_table = tiers()
    by_case = {}
    for r in rows:
        # quote gate
        fails = quote_fails(r["sources"], library_pages)
        r["gate_quote"] = "pass" if not fails else "fail: " + "; ".join(fails)
        if not r["sources"] and r["action"] in ("replace_item", "add_line"):
            r["gate_quote"] = "fail: no source for a new line"
        # numbers and range gates (new lines only)
        if r["action"] in ("replace_item", "add_line"):
            vals = {k: r[k] for k in NUM_FIELDS}
            missing = [k for k, v in vals.items() if v is None]
            if missing:
                r["gate_numbers"] = r["gate_range"] = "fail: missing " + ", ".join(missing)
            else:
                quotes = [s["quote"] for s in r["sources"]]
                not_quoted = [k for k, v in vals.items() if not in_quotes(v, quotes)]
                if not not_quoted:
                    r["gate_numbers"] = "pass"
                elif r["label"] == "[C]" and re.search(r"[=x×/*]", r["why"]):
                    r["gate_numbers"] = "computed: " + ", ".join(not_quoted)
                else:
                    r["gate_numbers"] = "fail: not in a quote: " + ", ".join(not_quoted)
                ok = all(vals[f"new_{s}_low"] <= vals[f"new_{s}_nominal"] <= vals[f"new_{s}_high"]
                         for s in ("usage", "price")) and r["new_price_year"]
                r["gate_range"] = "pass" if ok else "fail: low <= nominal <= high or price year"
            # currency (added 2026-12-11): a price in a currency with a World Bank rate is converted to USD of
            # the same year by code (CLAUDE.md A5 formula 1), after the numbers gate has checked the quoted values
            pu = (r["new_price_unit"] or "").strip()
            cur = pu.split("/")[0].strip().upper()
            year = r.get("new_price_year")
            if cur in FX and year and int(year) in FX[cur] and all(r[k] is not None for k in NUM_FIELDS):
                rate = FX[cur][int(year)]
                for lvl in ("nominal", "low", "high"):
                    r[f"new_price_{lvl}"] = float(f"{r[f'new_price_{lvl}'] / rate:.6g}")
                r["new_price_unit"] = "USD/" + pu.split("/", 1)[1].strip()
                r["new_flags"] = "; ".join(x for x in [r["new_flags"], f"fx_{cur}_to_USD"] if x)
                r["why"] += (f" [C] Code converted the price from {cur} to USD at {rate:.4f} {cur} per USD "
                             f"(World Bank PA.NUS.FCRF, {year} average, pilot/tea/fx_annual.csv).")
            # unit gate (added 2026-12-11 after the first 4 unseen papers: the cost model reads every price as
            # USD of its price year, so a EUR price was costed as USD; and usage x price needs matching units)
            pu, uu = (r["new_price_unit"] or "").strip(), (r["new_usage_unit"] or "").strip()
            if pu.split("/")[0].strip().upper() in FX and "/" in pu and any(r[k] is None for k in NUM_FIELDS):
                # a convertible currency on a row whose numbers are missing: converted once they are given
                r["gate_unit"] = ("pass" if pu.split("/", 1)[1].strip().lower() == uu.lower()
                                  else f"fail: price per '{pu.split('/', 1)[1]}' but usage in '{uu}'")
            elif not pu.upper().startswith("USD/"):
                r["gate_unit"] = f"fail: price unit '{pu}' is not USD (convert at the year's exchange rate first)"
            elif pu[4:].strip().lower() != uu.lower():
                r["gate_unit"] = f"fail: price per '{pu[4:]}' but usage in '{uu}'"
            else:
                r["gate_unit"] = "pass"
        else:
            r["gate_numbers"] = r["gate_range"] = r["gate_unit"] = "n/a"
        # tool gate (v2): a new step needs a tool type that can be costed
        if r["action"] == "add_step":
            tool = r.get("new_tool") or ""
            r["gate_tool"] = "pass" if tool in tools_ok else (
                f"fail: tool '{tool}' is neither a Chang tool nor a new tool that passed its gates (step not costed)")
            if not r.get("new_step"):
                r["gate_tool"] = "fail: add_step without new_step"
        else:
            r["gate_tool"] = "n/a"
        r["gate_source"], r["gate_year"] = gate_source_year(r, tier_table)
        by_case.setdefault(r["case"], []).append(r)
    # names gate: apply the rows one by one, per case (rows of case 'both' go into every case)
    cases = [c for c in by_case if c != "both"] or ["both"]
    for r in rows:
        r["gate_names"] = "pass" if r["action"] == "note" else ""
    chang_steps = {"FTO Glass Receipt"} | {st for st, _ in chang_coo.SEQ_C_STEPS}
    tool_only = chang_steps - {x["step"] for x in lines}   # steps with equipment but no material line
    for c in cases:
        cur = [dict(x) for x in lines]
        case_rows = [x for x in rows if x["case"] in ("both", c) and x["action"] != "note"]
        steps = chang_steps | {x["new_step"] for x in case_rows if x["action"] == "add_step" and x.get("new_step")}
        for r in case_rows:
            if r["action"] == "add_step":
                r["gate_names"] = r["gate_names"] or ("fail: step already exists" if r["new_step"] in chang_steps
                                                      else "pass")
                continue
            if r["action"] == "remove_step" and r["step"] in tool_only:
                r["gate_names"] = r["gate_names"] or "pass"   # removed from the step list only (cost_case)
                continue
            if r["action"] in ("replace_item", "add_line") and r.get("new_step") not in steps:
                r["gate_names"] = f"fail: new_step '{r.get('new_step')}' is not a Chang step or an added step"
                continue
            sw = to_swap(r)
            if r["action"] in ("replace_item", "add_line") and any(
                    r.get(k) is None for k in NUM_FIELDS + ["new_price_year"]):
                # numbers missing (the numbers gate reports it): check only the names here, as costs() applies it
                if r["action"] == "add_line":
                    r["gate_names"] = r["gate_names"] or "pass"
                    continue
                sw = {**sw, "action": "remove_item"}
            try:
                cur, _ = model.apply_swaps(cur, [sw])
                r["gate_names"] = r["gate_names"] or "pass"
            except Exception as e:  # noqa: BLE001  (any failure is a gate failure, shown to the student)
                r["gate_names"] = f"fail: {e}"
    for r in rows:
        gate_fail = any(str(r.get(g, "")).startswith(("fail", "warn")) for g in GATES)
        r["check_status"] = "needs_human_check" if (gate_fail or r["needs_human_check"]) else "agent_only"
    return rows


def to_swap(r):
    """Agent row -> swap-table row (strings, as in swaps/*.csv). Numbers missing -> '' (make_line then fails)."""
    s = {c: "" for c in SWAP_COLUMNS}
    for c in ("case", "action", "step", "item", "new_line_id", "new_step", "new_tool", "new_item", "new_usage_unit",
              "new_price_unit", "new_flags", "why"):
        s[c] = r.get(c) or ""
    for c in NUM_FIELDS + ["new_price_year"]:
        s[c] = "" if r.get(c) is None else str(r[c])
    s["new_category"] = "material"
    if r["sources"]:
        src = r["sources"][0]
        s["source_study"], s["source_page"], s["source_quote"] = src["study_id"], str(src["page"]), src["quote"]
        s["source_pdf"] = papers().get(src["study_id"], {}).get("fulltext_file", "")
        s["new_source_loc"] = "; ".join(f"{x['study_id']} p{x['page']} ({x['supports']})" for x in r["sources"])
    return s


def write_table(path, rows):
    out = []
    for r in rows:
        s = to_swap(r)
        s.update({k: r.get(k, "") for k in EXTRA_COLUMNS})
        s["extractor"] = f"agent ({MODEL}, prompt_{VERSION})"
        out.append(s)
        for src in r["sources"][1:]:
            out.append({**{c: "" for c in SWAP_COLUMNS + EXTRA_COLUMNS}, "case": r["case"], "action": "source_only",
                        "why": f"also for {r.get('new_item') or r.get('item') or r['step']}: {src['supports']}",
                        "source_study": src["study_id"], "source_page": str(src["page"]), "source_quote": src["quote"],
                        "source_pdf": papers().get(src["study_id"], {}).get("fulltext_file", ""),
                        "extractor": f"agent ({MODEL}, prompt_{VERSION})"})
    write_csv(path, out, SWAP_COLUMNS + EXTRA_COLUMNS)


# ---------------------------------------------------------------- 4. cost, 5. evaluation

def costs(rows, table, new_tools=(), missing=None):
    """Cost per case. A new line with a missing number is not costed (replace_item -> the old item is still
    removed; add_line -> left out), and a row that cannot be applied is left out; both are listed in
    'not_costed' and the result is then a LOWER BOUND (added 2026-12-11)."""
    cases = sorted({r["case"] for r in rows} - {"both"}) or ["both"]
    out = {}
    for c in cases:
        usable, not_costed, cur = [], [], [dict(x) for x in ref.material_lines()]
        for r in [x for x in rows if x["case"] in ("both", c) and x["action"] != "note"]:
            sw = to_swap(r)
            name = r.get("new_item") or r.get("item") or r["step"]
            if r["action"] == "add_step":
                if r["gate_tool"] == "pass":
                    usable.append(sw)
                else:
                    not_costed.append(f"equipment of step {r.get('new_step')} (tool {r.get('new_tool')!r} not usable)")
                continue
            if r["action"] == "remove_step" and r["step"] in TOOL_ONLY_STEPS:
                usable.append(sw)   # equipment-only step: cost_case drops it from the step list
                continue
            if r["action"] in ("replace_item", "add_line") and any(
                    r.get(k) is None for k in NUM_FIELDS + ["new_price_year"]):
                not_costed.append(f"{name} (number missing)")
                if r["action"] == "add_line":
                    continue
                sw = {**sw, "action": "remove_item"}
            try:
                cur, _ = model.apply_swaps(cur, [sw])
                usable.append(sw)
            except Exception as e:  # noqa: BLE001
                not_costed.append(f"{name} (not applied: {e})")
        res = run_swap.cost_case(usable, table, extra_eq=tool_table(new_tools, table))[0]
        res["not_costed"] = not_costed + [f"possible missing material: {m}" for m in (missing or {}).get(c, [])]
        res["usd_per_W"] = model.per_watt(res["nominal"], EFFICIENCY_PCT)
        out[c] = res
    return out


def tool_table(new_tools, table):
    """New tool types that passed their gates -> chang_coo equipment format. cost_case reads tool costs as 2016 USD
    (Chang's year), so a tool cost of another price year is first put into 2016 USD by CPI-U [C]."""
    out = {}
    for t in new_tools:
        if not t.get("usable"):
            continue
        k = table[run_swap.CHANG_YEAR] / table[int(t["price_year"])]
        out[t["tool"]] = {q: tuple(t[q][x] * (k if q == "tool_cost_MUSD" else 1) for x in ("nominal", "low", "high"))
                          for q in EQ_PARAMS}
    return out


def write_tools(study_id, new_tools):
    path = OUT / f"{study_id}_{VERSION}_new_tools.csv"
    cols = (["tool"] + [f"{q}_{k}" for q in EQ_PARAMS for k in ("nominal", "low", "high")]
            + ["price_year", "why", "label", "needs_human_check", "check_reason", "gate_quote", "gate_numbers",
               "gate_range", "check_status", "sources"])
    rows = [{"tool": t["tool"], **{f"{q}_{k}": (t[q] or {}).get(k) for q in EQ_PARAMS for k in ("nominal", "low", "high")},
             **{c: t.get(c) for c in cols[28:-1]},
             "sources": " | ".join(f"{x['study_id']} p{x['page']}: {x['quote']}" for x in t["sources"])}
            for t in new_tools]
    write_csv(path, rows, cols)
    return path


def write_costs(study_id, agent_costs):
    path = OUT / f"{study_id}_{VERSION}_cost.csv"
    rows = [{"case": c, "nominal_USD2025_per_m2": round(r["nominal"], 2), "p10": round(r["p10"], 2),
             "median": round(r["median"], 2), "p90": round(r["p90"], 2),
             f"nominal_USD2025_per_W_at_{EFFICIENCY_PCT:g}pct": round(r["usd_per_W"], 3),
             "lower_bound": "yes" if r["not_costed"] else "no", "not_costed": "; ".join(r["not_costed"])}
            for c, r in agent_costs.items()]
    write_csv(path, rows, list(rows[0]))
    return path


def key(action, step, item, new_item):
    return (action, step.strip().lower(), (item or "").strip().lower(), (new_item or "").strip().lower())


def material_word(name):
    """A short word for matching new materials across tables: pcbm, nmpfp, nio, ..."""
    n = (name or "").lower()
    for w in ("pcbm", "nmpfp", "nio", "spiro", "ptaa", "c60", "bcp", "sno2", "zno", "carbon", "gold", "silver"):
        if w in n:
            return w
    return n.split(" ")[0] if n else ""


UNITS = {"g": ("g", 1.0), "mg": ("g", 1e-3), "kg": ("g", 1e3), "ml": ("mL", 1.0), "l": ("mL", 1e3),
         "m2": ("m2", 1.0), "each": ("each", 1.0)}


def unit_factor(unit, side):
    """(base unit, factor to the base): usage 'mg' -> ('g', 0.001); price 'USD/mg' -> ('USD/g', 1000)."""
    u = (unit or "").strip().lower()
    if side == "price":
        if not u.startswith("usd/"):
            return None
        b = UNITS.get(u[4:])
        return (f"USD/{b[0]}", 1 / b[1]) if b else None
    return UNITS.get(u)


def evaluate(study_id, rows, agent_costs, table):
    ref_path = TEA / "swaps" / f"{study_id}_v1.csv"
    if not ref_path.exists():
        return None
    with open(ref_path, newline="", encoding="utf-8") as f:
        ref_rows = [r for r in csv.DictReader(f) if r["action"] not in ("source_only", "context")]
    ev = []
    ref_struct = {key(r["action"], r["step"], r["item"], material_word(r["new_item"])) for r in ref_rows}
    ag_struct = {key(r["action"], r["step"], r["item"], material_word(r["new_item"])) for r in rows
                 if r["action"] != "note"}
    for k in sorted(ref_struct | ag_struct):
        ev.append({"what": "action", "item": " | ".join(x for x in k if x),
                   "reference": "yes" if k in ref_struct else "no", "agent": "yes" if k in ag_struct else "no",
                   "match": "yes" if (k in ref_struct) == (k in ag_struct) else "no"})
    ref_new = {material_word(r["new_item"]): r for r in ref_rows if r["action"] in ("replace_item", "add_line")}
    for r in rows:
        if r["action"] not in ("replace_item", "add_line"):
            continue
        rr = ref_new.get(material_word(r["new_item"]))
        if not rr:
            continue
        w = material_word(r["new_item"])
        # usage and price in base units (g, mL, m2, each), only when both tables use the same kind of unit
        for side in ("usage", "price"):
            fa = unit_factor(r[f"new_{side}_unit"], side)
            fb = unit_factor(rr[f"new_{side}_unit"], side)
            for lvl in ("nominal", "low", "high"):
                f = f"new_{side}_{lvl}"
                a, b = r.get(f), rr.get(f)
                if fa and fb and fa[0] == fb[0] and a is not None and b not in ("", None):
                    av, bv = float(a) * fa[1], float(b) * fb[1]
                    ev.append({"what": f, "item": f"{w} ({fa[0]})", "reference": round(bv, 6), "agent": round(av, 6),
                               "match": "yes" if abs(av - bv) <= 0.01 * abs(bv) + 1e-12 else "no"})
                else:
                    ev.append({"what": f, "item": f"{w} (units not comparable: {rr[f'new_{side}_unit']} vs "
                               f"{r[f'new_{side}_unit']})", "reference": b, "agent": "" if a is None else a,
                               "match": "no"})
        ev.append({"what": "new_price_year", "item": w, "reference": rr["new_price_year"], "agent": r["new_price_year"],
                   "match": "yes" if str(r["new_price_year"]) == str(rr["new_price_year"]) else "no"})
        # the line's cost per m2 in USD2025 (nominal): comparable even when the units differ
        try:
            ca = model.nominal_cost([model.make_line(line_id="a", **{c[4:]: v for c, v in to_swap(r).items()
                                                                       if c.startswith("new_") and c != "new_line_id"})], table)[0]
            cb = model.nominal_cost([model.make_line(line_id="b", **{c[4:]: v for c, v in rr.items()
                                                                       if c.startswith("new_") and c != "new_line_id"})], table)[0]
            ev.append({"what": "line_cost_nominal_USD2025_per_m2", "item": w, "reference": round(cb, 4),
                       "agent": round(ca, 4), "match": "yes" if abs(ca - cb) <= 0.05 * cb else "no"})
        except Exception as e:  # noqa: BLE001
            ev.append({"what": "line_cost_nominal_USD2025_per_m2", "item": w, "reference": "", "agent": str(e),
                       "match": "no"})
    ref_costs = {}
    for c in sorted({r["case"] for r in ref_rows} - {"both"}):
        ref_costs[c] = run_swap.cost_case([r for r in ref_rows if r["case"] in ("both", c)], table)[0]
    # match cases by the ETL / changed material word
    def case_word(case, table_rows, field):
        words = {material_word(r[field]) for r in table_rows if r["case"] == case and r[field]}
        return words
    for ac, res in agent_costs.items():
        aw = case_word(ac, rows, "new_item")
        for rc, rres in ref_costs.items():
            if aw & case_word(rc, ref_rows, "new_item") or (len(agent_costs) == 1 and len(ref_costs) == 1):
                for k in ("nominal", "median"):
                    a = res[k] if isinstance(res, dict) else None
                    ev.append({"what": f"cost_{k}_USD2025_per_m2", "item": f"agent '{ac}' vs reference '{rc}'",
                               "reference": round(rres[k], 2), "agent": "" if a is None else round(a, 2),
                               "match": "yes" if a is not None and abs(a - rres[k]) <= 0.05 * rres[k] else "no"})
    path = OUT / f"{study_id}_{VERSION}_eval.csv"
    write_csv(path, ev, ["what", "item", "reference", "agent", "match"])
    return path, ev


# ---------------------------------------------------------------- main

def fixable(rows, new_tools, missing=None):
    """Gate failures the agent can fix by reading again (a wrong quote, name, unit, number or range). A number
    the agent left empty on purpose (not found, flagged), and a step whose new tool is not usable for that reason,
    are not sent back: they are honest gaps, and the cost shows them as a lower bound."""
    unusable_flagged = {t["tool"] for t in new_tools if not t["usable"] and t["needs_human_check"]
                        and not str(t["gate_quote"]).startswith("fail")}
    out = []
    for r in rows:
        msgs = [f"{g}: {r.get(g)}" for g in GATES if str(r.get(g, "")).startswith("fail") and not
                (g in ("gate_numbers", "gate_range") and "missing" in str(r.get(g)) and r.get("needs_human_check"))
                and not
                (g == "gate_tool" and r.get("new_tool") in unusable_flagged)]
        if msgs:
            out.append({"row": {k: r.get(k) for k in ("case", "action", "step", "item", "new_step", "new_item",
                                                      "new_tool")}, "failed": msgs})
    for t in new_tools:
        msgs = [f"{g}: {t[g]}" for g in ("gate_quote", "gate_numbers", "gate_range") if str(t[g]).startswith("fail")
                and not ("missing" in str(t[g]) and t["needs_human_check"])]
        if msgs:
            out.append({"new_tool": t["tool"], "failed": msgs})
    for c, msgs in (missing or {}).items():
        out.append({"case": c, "failed": [f"gate_complete: fail: {m}" for m in msgs]})
    return out


# perovskite ions and the words that name their source in a material line (case-sensitive symbols)
IONS = {"FA": r"\bFA|[Ff]ormamidin", "MA": r"\bMA(?!sk)|[Mm]ethylammon", "GA": r"\bGA|[Gg]uanidin",
        "Cs": r"Cs|[Cc][a]?esium", "Rb": r"Rb|[Rr]ubidium", "Na": r"\bNa|[Ss]odium", "K": r"\bK(?=[A-Z]|\b)|[Pp]otassium",
        "Pb": r"Pb|\b[Ll]ead", "Sn": r"Sn(?!O)|\b[Tt]in\b", "Br": r"Br|[Bb]romide", "Cl": r"Cl|[Cc]hloride"}
ION_TOKEN = re.compile(r"FA|MA|GA|Cs|Rb|Na|Pb|Sn|Br|Cl|K")


def completeness(rows, study_id, stack=None):
    """Case-level gate 'complete' (added 2026-12-11 after the student's check of the v3 test set: xiang2019a
    removed MAI and named no caesium or sodium source, so a cost with missing materials looked complete).
    1. every ion of the device's perovskite (inputs/stack.csv), except iodide, is named by a material line of the
       case (a row with null numbers counts: it then shows the case as a lower bound);
    2. no Chang step that had material lines is kept with none left.
    The perovskite of a case: the stack value that the case name contains (longest), else the main device.
    Returns {case: [messages]}."""
    if stack is None:
        path = OUT / f"{study_id}_stack_v1_gated.csv"
        if not path.exists():
            return {}
        with open(path, newline="", encoding="utf-8") as f:
            stack = list(csv.DictReader(f))
    pk = [r for r in stack if r["field"] == "layer_material" and "perovskite" in r["case"].lower()]
    main = next((r["value"] for r in pk if "alternative" not in r["case"]), pk[0]["value"] if pk else "")
    cases = sorted({r["case"] for r in rows} - {"both"}) or ["both"]
    base = ref.material_lines()
    out = {}
    for c in cases:
        crow = [r for r in rows if r["case"] in ("both", c)]
        removed_steps = {r["step"] for r in crow if r["action"] == "remove_step"}
        gone = {(r["step"], r["item"]) for r in crow if r["action"] in ("remove_item", "replace_item")}
        names = [(x["step"], x["item"]) for x in base if x["step"] not in removed_steps and (x["step"], x["item"]) not in gone]
        names += [(r.get("new_step"), r.get("new_item") or "") for r in crow if r["action"] in ("replace_item", "add_line")]
        # a note row counts only if it says the material is NOT NEEDED (fix prompt v3) and has a quote. A note that
        # names the ions but says they are "not costed" does not count: that let the zhang2024b perovskite pass
        # (found by the student, 2026-12-12)
        noted = " ".join(r["why"] for r in crow if r["action"] == "note" and r.get("sources")
                         and re.search(r"not needed|not required|not used in|not present in", r["why"], re.I)
                         and not re.search(r"not costed|not counted|ignored|neglect", r["why"], re.I))
        hits = [r["value"] for r in pk if r["value"] and r["value"].replace(" ", "") in c.replace(" ", "")]
        comp = max(hits, key=len) if hits else main
        msgs = []
        text = " ".join(n for _, n in names)
        for ion in dict.fromkeys(ION_TOKEN.findall(comp)):
            if not re.search(IONS[ion], text) and not re.search(IONS[ion], noted):
                msgs.append(f"no material line names a {ion} source, but the perovskite is {comp}")
        kept = {x["step"] for x in base} - removed_steps
        for st in sorted(kept):
            if not any(s == st for s, _ in names):
                msgs.append(f"step {st!r} is kept (its tool is costed) but has no material line left")
        if msgs:
            out[c] = msgs
    return out


# perovskite precursor salts (layer_map_v2): A-site salts go in Dip coat MAI, lead and tin halides in the PbI2 coat
A_SALT = re.compile(r"^(?:(?:FA|MA|GA|Cs|Rb|Na|K)(?:I|Br|Cl)\b|CH3NH3(?:I|Br|Cl)\b|"
                    r"(?:formamidinium|methylammonium|guanidinium|caesium|cesium|rubidium|sodium|potassium) "
                    r"(?:iodide|bromide|chloride))", re.I)
B_SALT = re.compile(r"^(?:(?:Pb|Sn)(?:I2|Br2|Cl2)\b|(?:lead|tin)(?:\(II\))? (?:iodide|bromide|chloride))")
STEP_A, STEP_B = "Dip coat MAI", "Perovskite PbI2 coat"
# among tier-2 sources, these come first when they have the material in a table row (student's rule, 2026-12-12, in chat:
# "这个选成2021A", after the fix round took CsI from chen2021a in three papers and from principe2026a in zhang2024b:
# chen2021a gives a usage per m2 as well as the price; principe2026a gives amounts per 1 cm2 lab cell)
TIER2_FIRST = ("chen2021a",)


def table_hits(terms, pages):
    """Pages where a name is followed by two numbers, as in a table row ("CsI (Perovskite 1 um) 2080
    0.18 0.37", li2018a "CH3NH3Br 400 0.11 0.044"). Stricter than tools/price_lookup.py, so a figure axis does not count."""
    out = []
    for no, text in enumerate(pages, 1):
        flat = " ".join(text.split())
        for term in terms:
            # name, up to 40 characters without a digit (a "(Perovskite 1 um)" note or a supplier name: principe2026a
            # Table 9 "PbBr2 TCI Europe N.V. 68.00 EUR/5 g 4.0 mg"), then two numbers at most 8 characters apart
            pat = re.compile(r"(?<![A-Za-z0-9])" + re.escape(term) + r"(?![a-z0-9])(?:\s*\([^)]{0,40}\))?[^\d]{0,40}?"
                             r"(\d[\d,.]*)\s*[^\d]{0,8}?(\d[\d,.]*)", re.I if len(term) > 4 else 0)
            m = pat.search(flat)
            if m:
                out.append((no, flat[max(0, m.start() - 40): m.end() + 60]))
                break
    return out


def gate_place_lookup(rows, library_pages, tier_table):
    """Two row gates added 2026-12-12 after the student's check of the 15 rows added by the fix round (5 of 11
    judged rows correct; every error was one of these two kinds):
    place  - a perovskite precursor salt must sit in its layer_map_v2 step (A-site salts in Dip coat MAI, lead and
             tin halides in Perovskite PbI2 coat); liang2020a #9 and #11, penacamargo2020a #11, zhang2024b #8 did not;
    lookup - a precursor salt whose price is left empty fails when a tier-1 page of the library has the
             salt in a table row (tier 2 when no tier-1 page has it: rule 3 of the prompt); liang2020a #11 and
             penacamargo2020a #14 (MABr, li2018a p5), remec2025a #11 and zhang2024b #8 (CsI, chen2021a p8) left it
             empty. If the row's 'why' names that page (the agent read it and says why it is not usable), the gate
             only warns, and the student decides."""
    lib = {}
    for sid, pages in library_pages.items():
        t = tier_table.get(sid, {}).get("tier")
        if t in ("1", "2"):
            lib.setdefault(t, {})[sid] = pages
    # gate scale (added 2026-12-12 after the fix round with principe2026a as tier 2: zhang2024b took its per-cell
    # amounts, 4.0 mg PbBr2 and 0.94 mg CsI per 1 cm2 lab cell, times 10,000 cm2/m2 = 40 and 9.4 g/m2, and the cost
    # rose from 55 to 700 USD2025/m2). Plausibility (CLAUDE.md 1.8 item 3): one precursor salt cannot weigh more per m2
    # than the upper end of the reference factory's whole PbI2 line, the main mass of the layer [A, the bound]
    pbi2 = next(x for x in ref.material_lines() if x["step"] == STEP_B and x["item"] == "PbI2")
    cap_g = float(pbi2["usage_high"]) * {"g": 1, "mg": 1e-3, "kg": 1e3}[pbi2["usage_unit"]]
    for r in rows:
        r["gate_place"] = r["gate_lookup"] = r["gate_scale"] = "n/a"
        if r["action"] not in ("add_line", "replace_item"):
            continue
        name = (r.get("new_item") or "").strip()
        side = "A" if A_SALT.match(name) else "B" if B_SALT.match(name) else None
        if not side:
            continue
        step = r.get("new_step") or r.get("step") or ""
        want = STEP_A if side == "A" else STEP_B
        # only the two perovskite steps are checked: a salt in a layer of its own (zhang2024b "Coat KI
        # interlayer", judged correct by the student) is not a perovskite precursor
        r["gate_place"] = "pass" if step == want or step not in (STEP_A, STEP_B) else (
            f"fail: {name.split()[0]} is a {'A-site salt' if side == 'A' else 'lead/tin halide'}: layer_map_v2 puts "
            f"it in '{want}', not in '{step}'")
        # only an empty PRICE is checked: a price table row need not give a usage (xiang2019a #22 NaI: price
        # filled, usage not in the library, judged correct by the student)
        u, unit = r.get("new_usage_nominal"), (r.get("new_usage_unit") or "").strip()
        if u is not None and unit in ("g", "mg", "kg"):
            g = float(u) * {"g": 1, "mg": 1e-3, "kg": 1e3}[unit]
            r["gate_scale"] = "pass" if g <= cap_g else (
                f"fail: usage {g:g} g/m2 is above the whole PbI2 line of the reference factory ({pbi2['usage_low']}"
                f"-{pbi2['usage_high']} g/m2, Chang 2017); a lab per-cell amount scaled to 1 m2? Use a ratio to the PbI2 "
                f"line, or leave it empty")
        empty = [k for k in ("usage", "price") if r.get(f"new_{k}_nominal") is None]
        if "price" not in empty:
            # price AND usage from the preferred source ("那你就用纯的2021A", student, 2026-12-12): neither side may
            # come from another tier-2 source when chen2021a has the material in a table row
            msgs = []
            for side in ("price", "usage"):
                src = r.get(f"{side}_source_study") or ""
                if r.get(f"new_{side}_nominal") is None or tier_table.get(src, {}).get("tier") != "2" or src in TIER2_FIRST:
                    continue
                first = [(sid, no, snip) for sid in TIER2_FIRST if sid in lib.get("2", {})
                         for no, snip in table_hits(price_lookup.terms_for(name), lib["2"][sid])]
                if first:
                    sid, no, snip = first[0]
                    msgs.append(f"fail: {side} from tier-2 {src}, but the student's rule (2026-12-12) takes price and "
                                f"usage from {sid} when its table row names it: {sid} p{no} \"...{snip}...\"")
            r["gate_lookup"] = msgs[0] if msgs else "pass"
            continue
        terms = price_lookup.terms_for(name)
        found = []
        for tier in ("1", "2"):
            found = [(sid, tier, no, snip) for sid, pages in lib.get(tier, {}).items()
                     for no, snip in table_hits(terms, pages)]
            if found:
                break
        if not found:
            r["gate_lookup"] = "pass (no tier-1 or tier-2 table row names it)"
            continue
        # pages whose table row shows a currency first (principe2026a p15 "68.00 EUR/5 g" before its reference table on
        # p8 and its usage per functional unit on p11), so the fix round is pointed at the price
        money = re.compile(r"€|\$|USD|EUR|RMB|¥|/\s?(?:g|kg|mg)\b")
        found.sort(key=lambda h: not money.search(h[3]))
        why = r.get("why") or ""
        answered = all(sid in why and re.search(rf"p\.?\s?{no}\b", why) for sid, _, no, _ in found)
        r["gate_lookup"] = (("warn" if answered else "fail") + f": {', '.join(empty)} left empty, but a tier-"
                            + found[0][1] + " table row names it: "
                            + "; ".join(f"{sid} p{no} \"...{snip}...\"" for sid, _, no, snip in found[:3]))
    for r in rows:
        if any(str(r.get(g, "")).startswith(("fail", "warn")) for g in ("gate_place", "gate_lookup", "gate_scale")):
            r["check_status"] = "needs_human_check"
    return rows


def run_gates(out, library_pages):
    new_tools = gate_tools(out.get("new_tools", []), library_pages)
    rows = gate_rows(out["rows"], library_pages, tools_ok={t["tool"] for t in new_tools if t["usable"]})
    rows = gate_place_lookup(rows, library_pages, tiers())
    return rows, new_tools


def agent_call(ws, prompt, tools_log, label):
    result, tools, secs, err = call(ws, prompt)
    bad = audit(tools, ws)
    tools_log[label] = {"seconds": round(secs), "outside_workspace": bad, "calls": tools}
    if not result or result.get("structured_output") is None:
        sys.exit(f"{label}: no structured output after {secs:.0f} s: {str(result)[:300]} {err}")
    if bad:
        sys.exit(f"REJECTED ({label}): the agent touched paths outside its workspace: {bad}")
    print(f"{label}: {len(result['structured_output']['rows'])} rows in {secs:.0f} s, {len(tools)} tool calls, "
          f"0 outside the workspace")
    return result["structured_output"]


def main(argv):
    global VERSION, PROMPT
    study_id = argv[1]
    dry, eval_only = "--dry-run" in argv, "--eval-only" in argv
    if "--prompt" in argv:
        VERSION = "swap_" + argv[argv.index("--prompt") + 1]
        PROMPT = PILOT / "agent" / f"prompt_{VERSION}.md"
    raw_path = OUT / f"{study_id}_{VERSION}_raw.json"
    fix_path = OUT / f"{study_id}_{VERSION}_raw_fixv3.json"       # fix round with prompt_swap_fix_v3
    prev_fix = OUT / f"{study_id}_{VERSION}_raw_fixv2.json"       # fix round with prompt_swap_fix_v2 (kept)
    # raw_fix1 (prompt_swap_fix_v1) files are kept as history and never used: fix_v1 let gaps become notes
    # second fix_v3 round, for outputs that already had one, after layer_map_v2 and the tightened gate complete
    # (2026-12-12, student: "必须建行，改 layer_map" then "补行，跑修错轮")
    # later rounds (r3, ...: after gates place and lookup, 2026-12-12) are numbered on; none is overwritten
    rounds = [OUT / f"{study_id}_{VERSION}_raw_fixv3r{n}.json" for n in range(2, 10)]
    done = [x for x in rounds if x.exists()]
    fix_r2 = done[-1] if done else rounds[0]                     # the latest later round (name kept for the code below)
    refix = "--refix" in argv   # run only a fix round (fix_v3) on the latest saved output, in a rebuilt workspace
    base_path = next(x for x in (*reversed(done), fix_path, prev_fix, raw_path) if x.exists()) if raw_path.exists() else raw_path
    new_fix = (rounds[len(done)] if fix_path.exists() else fix_path)   # where a fix round writes (never overwrites)
    if refix and new_fix != fix_path:
        fix_r2 = new_fix
    rno = new_fix.stem.split("fixv3")[1] if new_fix != fix_path else ""
    tools_path = OUT / f"{study_id}_{VERSION}_tools{('_refix_v3' + rno) if refix else ''}.json"
    table = cpi.load()
    p = papers()
    library_pages = {sid: pdftext.load_pages_with_si(PILOT / r["fulltext_file"]) for sid, r in p.items()
                     if pdftext.pages_file(PILOT / r["fulltext_file"]).exists()}
    n_fix = 0
    if refix and (new_fix.exists() or not raw_path.exists()):
        sys.exit(f"--refix needs {raw_path.name} and no {new_fix.name}")
    if not eval_only:
        if raw_path.exists() and not refix:
            sys.exit(f"{raw_path.name} exists: outputs are never overwritten (use --eval-only or --refix)")
        ws, n_lib = build_workspace(study_id)
        print(f"workspace {ws} ({n_lib} papers in the library)")
        if dry:
            return
        tools_log = {}
        try:
            prompt = (f"Paper: {study_id}. Follow the instructions below exactly.\n\n"
                      + PROMPT.read_text(encoding="utf-8").replace("{study_id}", study_id))
            if refix:
                out = json.loads(base_path.read_text(encoding="utf-8"))
            else:
                out = agent_call(ws, prompt, tools_log, "first pass")
                raw_path.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
            if VERSION != "swap_v1":
                # fix round (v2): code gates the first pass; failures the agent can fix go back to it once
                first = run_gates(json.loads(json.dumps(out)), library_pages)
                todo = fixable(*first, completeness(first[0], study_id))
                n_fix = len(todo)
                print(f"gates on the first pass: {n_fix} fixable failures")
                if todo:
                    fix_prompt = (f"Paper: {study_id}. Follow the instructions below exactly.\n\n"
                                  + FIX_PROMPT.read_text(encoding="utf-8")
                                  + "\n\n## Your previous output\n\n" + json.dumps(out, ensure_ascii=False)
                                  + "\n\n## Gate failures\n\n" + json.dumps(todo, ensure_ascii=False, indent=1)
                                  + "\n\n## The instructions you followed (unchanged)\n\n"
                                  + PROMPT.read_text(encoding="utf-8").replace("{study_id}", study_id))
                    fixed = agent_call(ws, fix_prompt, tools_log, "fix round")
                    new_fix.write_text(json.dumps(fixed, ensure_ascii=False, indent=1), encoding="utf-8")
        finally:
            tools_path.write_text(json.dumps(tools_log, ensure_ascii=False, indent=1), encoding="utf-8")
            shutil.rmtree(ws, ignore_errors=True)
    final = next(x for x in (fix_r2, fix_path, prev_fix, raw_path) if x.exists())
    out = json.loads(final.read_text(encoding="utf-8"))
    if final != raw_path:
        first = run_gates(json.loads(raw_path.read_text(encoding="utf-8")), library_pages)
        left = fixable(*first, completeness(first[0], study_id))
        print(f"using the fix round ({final.name}); first pass had {len(left)} fixable failures")
    rows, new_tools = run_gates(out, library_pages)
    missing = completeness(rows, study_id)
    table_path = OUT / f"{study_id}_{VERSION}.csv"
    write_table(table_path, rows)
    if new_tools:
        print(f"new tools: " + "; ".join(f"{t['tool']} ({'usable' if t['usable'] else 'NOT usable'})"
                                         for t in new_tools) + f" -> {write_tools(study_id, new_tools).name}")
    n_check = sum(r["check_status"] == "needs_human_check" for r in rows)
    still = fixable(rows, new_tools, missing)
    print(f"gates: {len(rows)} rows, {n_check} needs_human_check, {len(still)} fixable failures left -> {table_path.name}")
    for r in rows:
        g = [f"{g[5:]} {str(r.get(g, ''))[:40]}" for g in GATES if str(r.get(g, "")).startswith(("fail", "computed"))]
        print(f"  {r['case'][:10]:10s} {r['action']:12s} {(r['step'] or r['new_step'])[:28]:28s} "
              f"{(r['new_item'] or r['item'] or r.get('new_tool') or '')[:28]:28s} {r['check_status']:17s} {'; '.join(g)}")
    for c, msgs in missing.items():
        print(f"  complete FAIL [{c}]: " + "; ".join(msgs))
    agent_costs = costs(rows, table, new_tools, missing)
    for c, res in agent_costs.items():
        lb = f"  LOWER BOUND, not costed: {'; '.join(res['not_costed'])}" if res["not_costed"] else ""
        print(f"cost {c}: nominal {res['nominal']:.1f}, P10 {res['p10']:.1f}, median {res['median']:.1f}, "
              f"P90 {res['p90']:.1f} USD2025/m2; {res['usd_per_W']:.2f} USD2025/W at {EFFICIENCY_PCT:g} %{lb}")
    print(f"-> {write_costs(study_id, agent_costs).name}")
    ev = evaluate(study_id, rows, agent_costs, table)
    if ev:
        path, items = ev
        for what in ("action", "numbers", "cost"):
            sel = [e for e in items if (e["what"] == "action") == (what == "action")
                   and (e["what"].startswith("cost") == (what == "cost"))]
            print(f"eval {what}: {sum(e['match'] == 'yes' for e in sel)} of {len(sel)} match")
        print(f"-> {path.name}")
    if not eval_only and (not refix or n_fix):   # a --refix with nothing to fix called no agent
        with open(REPO / "notes" / "agent_runs.csv", "a", newline="", encoding="utf-8") as f:
            csv.writer(f, lineterminator="\n").writerow([
                date.today().isoformat(), f"Layer-swap agent on {study_id}: the agent proposes the swap table",
                f"{MODEL} (claude -p, pilot/tea/run_swap_agent.py)",
                f"prompt_{VERSION}" + (f" + {FIX_PROMPT.stem} (round {final.stem.split('fixv3r')[1]})" if final == fix_r2 else
                                       f" + {FIX_PROMPT.stem}" if final == fix_path else
                                       " + prompt_swap_fix_v2" if final == prev_fix else "")
                + (" (fix round only, on the latest saved output)" if refix else ""),
                f"{study_id} stack_v1 + Chang Seq C + {LAYER_MAP[:-4]} + library of {len(library_pages)} papers",
                str(table_path.relative_to(REPO)),
                f"{len(rows)} rows, {n_check} needs_human_check; first pass {n_fix} fixable gate failures, "
                f"{len(still)} left after the fix round; tool calls outside workspace: 0"])


if __name__ == "__main__":
    main(sys.argv)
