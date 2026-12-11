"""One command for the agent: page text -> full-text screening -> extraction -> gates -> check pages.

Usage (from the repo folder):
    python3 -I pilot/run_pipeline.py <set number> <study_id> [<study_id> ...]
    python3 -I pilot/run_pipeline.py 4 chen2019a                    test set 4, extraction prompt v3
    python3 -I pilot/run_pipeline.py 4 chen2019a --prompt v4        another extraction prompt
    python3 -I pilot/run_pipeline.py 4 chen2019a --dry-run          print the plan, call nothing
    python3 -I pilot/run_pipeline.py 4 chen2019a --stack            also extract the device stack (prompt_stack_v1)
                                                                    of every paper given, for the layer-swap cost

Before: each paper has a row in pilot/papers.csv and its PDF in pilot/fulltext/ (downloads stay manual: publishers
and WebVPN block scripts). An SI file, if any, is pilot/fulltext/<record>_SI.pdf.

Steps (each one skips work already done, and never overwrites an output):
1. Page text: pdftext.py for each PDF and SI that has no .pages.json yet.
2. Full-text screening: one headless Claude Code call per paper with the frozen prompt_fulltext_v1.md
   -> pilot/fulltext_screening/agent_v1_set<n>/<study_id>.json; then fulltext_gates.py and the check page.
3. Extraction: for the papers the full-text agent included, one call per paper with prompt_extract_<v>.md
   -> pilot/out/<study_id>_<v>.csv; then gates.py on each; then a check page of EVERY row (no sample:
   CLAUDE.md 1.8, every field of the checked studies) for label <v>_set<n>.
4. Log: one row per step in notes/agent_runs.csv (model, prompt sha256, inputs, outputs, gate results, time).

How the model is run (agent code (Claude), 2026-12-10): `claude -p` (Claude Code CLI, the student's Team plan) with
only the Read, Grep and Glob tools: it cannot write files, run commands or use the web. It returns its answer as
structured output (--json-schema) and this script writes the files. So the prompt's own steps "write the file",
"run the gates" and "log the run" are done here, by code. Project settings (.claude/settings.json) still deny
reading .env. The full-text check and the extraction check stay with the student: every output is agent_only or
needs_human_check until then. Extraction runs on the agent's includes before the student's full-text check (to
save time); outputs of papers the student later excludes are not evaluated.
"""
import csv
import hashlib
import json
import shutil
import subprocess
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from datetime import date
from pathlib import Path

PILOT = Path(__file__).resolve().parent
REPO = PILOT.parent
TOOLS = PILOT / "tools"
MODEL = "claude-opus-5-5"
WORKERS = 3            # papers run in parallel
CALL_TIMEOUT_S = 1800  # one paper, one step
FULLTEXT_PROMPT = PILOT / "agent" / "prompt_fulltext_v1.md"
EXTRACT_COLUMNS = ["study_id", "doi", "field", "case", "value", "value_low", "value_high", "unit_printed", "unit",
                   "pdf_page", "source_loc", "quote", "evidence", "value_type", "extractor", "check_status", "note"]

FULLTEXT_SCHEMA = {
    "type": "object",
    "required": ["study_id", "record_id", "decision", "reason_code", "quote", "page", "note", "cost_evidence",
                 "cost_basis", "scale", "device"],
    "properties": {
        "study_id": {"type": "string"}, "record_id": {"type": "string"},
        "decision": {"type": "string", "enum": ["include", "exclude", "unclear"]},
        "reason_code": {"type": "string"}, "quote": {"type": "string"}, "page": {"type": "integer"},
        "note": {"type": "string"},
        "cost_evidence": {"type": "array", "items": {
            "type": "object", "required": ["quote", "page", "what"],
            "properties": {"quote": {"type": "string"}, "page": {"type": "integer"}, "what": {"type": "string"}}}},
        "cost_basis": {"type": "string"}, "scale": {"type": "string"}, "device": {"type": "string"}},
}
EXTRACT_SCHEMA = {
    "type": "object", "required": ["rows"],
    "properties": {"rows": {"type": "array", "items": {
        "type": "object", "required": EXTRACT_COLUMNS,
        "properties": {c: {"type": ["string", "integer", "number", "null"]} for c in EXTRACT_COLUMNS}}}},
}

HEADLESS_NOTE = ("This is an automated headless run, one step of the TEA agent. Do only the task below. Skip the "
                 "session-start steps of CLAUDE.md section 1.3 (reading the notes, asking for predictions, reminders). "
                 "You can only read files. Do not read .env. Do not use anything you remember about the paper.")


def sha256(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def read_papers():
    with open(PILOT / "papers.csv", newline="", encoding="utf-8") as f:
        return {r["study_id"]: r for r in csv.DictReader(f)}


def page_files(paper):
    """(record id, main pages file, SI pages file or None, number of main pages) for one paper."""
    pdf = PILOT / paper["fulltext_file"]
    main = pdf.with_suffix(".pages.json")
    si = pdf.with_name(pdf.stem + "_SI.pages.json")
    n = len(json.loads(main.read_text(encoding="utf-8"))["pages"]) if main.exists() else None
    return pdf.stem, main, (si if si.exists() else None), n


def files_line(paper):
    record, main, si, n = page_files(paper)
    line = f"Page texts: {main.relative_to(REPO)}"
    if si:
        line += (f" and the supplementary information {si.relative_to(REPO)}, read after the main text: its page k "
                 f"is PDF page {n} + k (the main text has {n} pages).")
    return record, line + " Read no other paper files."


def fulltext_prompt(sid, paper):
    record, line = files_line(paper)
    return (f"{HEADLESS_NOTE}\n\nFollow {FULLTEXT_PROMPT.relative_to(REPO)} exactly (read it first). Paper: study_id "
            f"{sid}, record_id {record}, DOI {paper['doi']}. {line}\nReturn the JSON object described under Output "
            f"as your structured output instead of writing a file; this script writes it.")


def extract_prompt(sid, paper, version):
    _, line = files_line(paper)
    prompt = prompt_file(version)
    if version.startswith("stack_"):
        return (f"{HEADLESS_NOTE}\n\nFollow {prompt.relative_to(REPO)} (read it first, and pilot/agent/stack_fields.csv, "
                f"pilot/agent/stack_units.csv, and the Columns table of pilot/agent/prompt_extract_v3.md for the column "
                f"meanings). Paper: study_id {sid}, DOI {paper['doi']}, listed in pilot/papers.csv. {line}\n"
                f"Return the rows as your structured output, one object per row with exactly those columns; this script "
                f"writes the CSV, runs the gates and logs the run.")
    return (f"{HEADLESS_NOTE}\n\nFollow {prompt.relative_to(REPO)} (read it first, and pilot/agent/fields.csv and "
            f"pilot/agent/units.csv). Paper: study_id {sid}, DOI {paper['doi']}, listed in pilot/papers.csv. {line}\n"
            f"Do steps 1 and 2 of the prompt. Instead of writing the CSV (step 3), return its rows as your structured "
            f"output, one object per row with exactly the columns of the prompt's Columns table; this script writes "
            f"the CSV, runs the gates (step 4) and logs the run (step 6). The full-text agent included this paper; "
            f"the student's full-text check is still to come.")


def claude_bin():
    found = shutil.which("claude") or str(Path.home() / ".local" / "bin" / "claude")
    if not Path(found).exists():
        sys.exit("claude (Claude Code CLI) not found: install it and log in first")
    return found


def call_claude(prompt, schema):
    """One headless call. Returns (structured output or None, seconds, error text)."""
    cmd = [claude_bin(), "-p", prompt, "--output-format", "json", "--json-schema", json.dumps(schema),
           "--model", MODEL, "--allowedTools", "Read", "Grep", "Glob",
           "--disallowedTools", "Bash", "Write", "Edit", "NotebookEdit", "WebFetch", "WebSearch",
           "--permission-mode", "dontAsk"]
    start = time.time()
    try:
        done = subprocess.run(cmd, cwd=REPO, capture_output=True, text=True, timeout=CALL_TIMEOUT_S)
    except subprocess.TimeoutExpired:
        return None, time.time() - start, f"timeout after {CALL_TIMEOUT_S} s"
    seconds = time.time() - start
    try:
        reply = json.loads(done.stdout)
    except json.JSONDecodeError:
        return None, seconds, f"no JSON reply (exit {done.returncode}): {done.stderr.strip()[:300]}"
    if reply.get("is_error") or reply.get("structured_output") is None:
        return None, seconds, f"{reply.get('subtype')}: {str(reply.get('result'))[:300]}"
    return reply["structured_output"], seconds, ""


def write_extract_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=EXTRACT_COLUMNS, extrasaction="ignore")
        w.writeheader()
        for r in rows:
            w.writerow({c: "" if r.get(c) is None else str(r.get(c)) for c in EXTRACT_COLUMNS})


def run_tool(*args):
    done = subprocess.run([sys.executable, "-I", *map(str, args)], cwd=REPO, capture_output=True, text=True)
    print("   " + (done.stdout.strip() or done.stderr.strip()).replace("\n", "\n   "))
    if done.returncode:
        sys.exit(f"stopped: {args[0]} failed")


def log(task, prompt_or_script, inputs, output, results):
    with open(REPO / "notes" / "agent_runs.csv", "a", newline="", encoding="utf-8") as f:
        csv.writer(f, lineterminator="\n").writerow(
            [date.today().isoformat(), task, f"{MODEL} (claude -p, pilot/run_pipeline.py)", prompt_or_script,
             inputs, output, results])


def parallel(jobs):
    """jobs: {study_id: (prompt, schema)} -> {study_id: (output, seconds, error)}."""
    with ThreadPoolExecutor(max_workers=WORKERS) as pool:
        futures = {sid: pool.submit(call_claude, p, s) for sid, (p, s) in jobs.items()}
        return {sid: f.result() for sid, f in futures.items()}


def prompt_file(version):
    """agent/prompt_extract_<v>.md for cost extraction, agent/prompt_<stack_v>.md for the device stack."""
    name = f"prompt_{version}.md" if version.startswith("stack_") else f"prompt_extract_{version}.md"
    return PILOT / "agent" / name


def extraction_step(title, version, to_run, label, papers, timing, why):
    """One extraction pass (cost rows or device-stack rows): model call, CSV, gates, check page of every row, log."""
    pfile = prompt_file(version)
    gate_tool = TOOLS / ("stack_gates.py" if version.startswith("stack_") else "gates.py")
    print(f"{title} of {len(to_run)} paper(s): {', '.join(to_run) or '-'}")
    todo = [s for s in to_run if not (PILOT / "out" / f"{s}_{version}.csv").exists()]
    if todo:
        results = parallel({s: (extract_prompt(s, papers[s], version), EXTRACT_SCHEMA) for s in todo})
        for sid, (out, secs, err) in results.items():
            timing[("extract", version, sid)] = secs
            if err or not out.get("rows"):
                print(f"   {sid}: FAILED after {secs:.0f} s: {err or 'no rows'}")
                continue
            write_extract_csv(PILOT / "out" / f"{sid}_{version}.csv", out["rows"])
            print(f"   {sid}: {len(out['rows'])} rows ({secs:.0f} s)")
            run_tool(gate_tool, PILOT / "out" / f"{sid}_{version}.csv")
    done = [s for s in to_run if (PILOT / "out" / f"{s}_{version}_gated.csv").exists()]
    if not done:
        return
    set_label = f"{version}_{label}"
    studies = PILOT / "eval" / f"extract_{set_label}_studies.txt"
    if not studies.exists():
        studies.write_text("\n".join(done) + "\n", encoding="utf-8")
    run_tool(TOOLS / "make_extract_check_page.py", set_label)
    hc = total = 0
    for s in done:
        with open(PILOT / "out" / f"{s}_{version}_gated.csv", newline="", encoding="utf-8") as f:
            rows = list(csv.DictReader(f))
        total += len(rows)
        hc += sum(r["check_status"] == "needs_human_check" for r in rows)
    if todo:
        secs = [timing[("extract", version, s)] for s in todo if ("extract", version, s) in timing]
        log(f"{title.split('. ', 1)[1]} of {label} by run_pipeline.py ({why})",
            f"{pfile.relative_to(REPO)} (sha256 {sha256(pfile)})", "; ".join(todo),
            f"pilot/out/<study_id>_{version}.csv -> _gated.csv; page pilot/out/extract_check_page_{set_label}.html (every row)",
            f"{total} rows in {len(done)} papers; needs_human_check {hc}; {sum(secs):.0f} s in all, "
            f"{max(secs, default=0):.0f} s the longest paper. Student's check of every row to come")


def main(argv):
    args = [a for a in argv[1:] if not a.startswith("--")]
    dry = "--dry-run" in argv
    version = argv[argv.index("--prompt") + 1] if "--prompt" in argv else "v3"
    if "--prompt" in argv:
        args.remove(version)
    if len(args) < 2 or not args[0].isdigit():
        sys.exit(__doc__)
    label, sids = f"set{args[0]}", args[1:]
    papers = read_papers()
    missing = [s for s in sids if s not in papers or not (PILOT / papers[s]["fulltext_file"]).exists()]
    if missing:
        sys.exit(f"not in papers.csv or no PDF: {missing}")
    extract_prompt_file = prompt_file(version)
    if not extract_prompt_file.exists():
        sys.exit(f"no {extract_prompt_file.relative_to(REPO)}")
    timing = {}

    print("1. Page text")
    for sid in sids:
        pdf = PILOT / papers[sid]["fulltext_file"]
        for p in (pdf, pdf.with_name(pdf.stem + "_SI.pdf")):
            if p.exists() and not p.with_suffix(".pages.json").exists():
                if dry:
                    print(f"   would read {p.relative_to(REPO)}")
                else:
                    run_tool(TOOLS / "pdftext.py", p)
    print("   done")

    print("2. Full-text screening (prompt_fulltext_v1, frozen)")
    ft_dir = PILOT / "fulltext_screening" / f"agent_v1_{label}"
    todo = [s for s in sids if not (ft_dir / f"{s}.json").exists()]
    print(f"   {len(sids) - len(todo)} already done, {len(todo)} to run")
    if dry:
        for s in todo:
            print(f"   would call claude -p for {s}")
    elif todo:
        ft_dir.mkdir(parents=True, exist_ok=True)
        for sid, (out, secs, err) in parallel({s: (fulltext_prompt(s, papers[s]), FULLTEXT_SCHEMA) for s in todo}).items():
            timing[("fulltext", sid)] = secs
            if err:
                print(f"   {sid}: FAILED after {secs:.0f} s: {err}")
                continue
            (ft_dir / f"{sid}.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print(f"   {sid}: {out['decision']} {out['reason_code']} ({secs:.0f} s)")
    if dry:
        print("   would run fulltext_gates.py and make_fulltext_check_page.py")
        print(f"3. Extraction (prompt_extract_{version}) of the papers the full-text agent includes; then gates and a check page")
        return
    if not any(ft_dir.glob("*.json")):
        sys.exit("no full-text decisions: nothing more to do")
    run_tool(TOOLS / "fulltext_gates.py", ft_dir)
    ft_csv = PILOT / "fulltext_screening" / f"fulltext_v1_{label}.csv"
    run_tool(TOOLS / "make_fulltext_check_page.py", ft_csv)
    with open(ft_csv, newline="", encoding="utf-8") as f:
        ft_rows = {r["study_id"]: r for r in csv.DictReader(f)}
    included = [s for s in sids if ft_rows.get(s, {}).get("decision") == "include"]
    if todo:
        secs = [timing[("fulltext", s)] for s in todo if ("fulltext", s) in timing]
        log(f"Full-text screening of {label} by run_pipeline.py", f"{FULLTEXT_PROMPT.relative_to(REPO)} (frozen; sha256 "
            f"{sha256(FULLTEXT_PROMPT)})", "; ".join(todo), f"{ft_dir.relative_to(REPO)} -> {ft_csv.relative_to(REPO)}",
            f"{len(todo)} papers; decisions: " + ", ".join(f"{s} {ft_rows[s]['reason_code']} ({ft_rows[s]['check_status']})"
                                                         for s in todo if s in ft_rows)
            + f"; {sum(secs):.0f} s in all, {max(secs, default=0):.0f} s the longest paper. Student's check to come")

    extraction_step(f"3. Extraction (prompt_extract_{version})", version, included, label, papers, timing,
                    "papers the full-text agent included, before the student's full-text check")
    if "--stack" in argv:
        extraction_step("3b. Device stack (prompt_stack_v1)", "stack_v1", sids, label, papers, timing,
                        "device stack of every paper given, for the layer-swap cost estimate")
    ran = bool(timing)
    print("4. " + ("Logged in notes/agent_runs.csv." if ran else "Nothing new was run, so nothing new was logged.")
          + " Next: the student checks the full-text page, then every extracted row.")


if __name__ == "__main__":
    main(sys.argv)
