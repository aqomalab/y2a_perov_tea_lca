# Competition pilot: a TEA extraction agent with code gates

For the XMUM AI Agent Innovation Competition 2026 (submission by 16 December 2026, final on
20 December). A small slice of the y2a project: the AI agent reads a few perovskite TEA papers and
extracts cost numbers; code gates check every row; the student checks every row by hand and reports
how accurate the agent is.

**Status, 2026-11-30.** Prompt v1 has run on `chang2017a` (the development paper). All gates work.
The student's hand check of the 26 rows is done: 26 correct, 1 rule gap (`eval/accuracy_v1.csv`). Decisions for v2 are collected in
`agent/v2_changes.md`. Nothing here is a result yet (CLAUDE.md 1.4.1).

## How it works

1. **Agent.** Claude Code follows `agent/prompt_extract_v1.md`: it reads one PDF and writes
   `out/<study_id>_v1.csv`. Every row has the DOI, the PDF page, the location and a verbatim quote.
2. **Gates** (`tools/gates.py`; code decides, not the model):
   DOI found in OpenAlex; quote found in the PDF text on that page and containing the number; unit or
   category on the allowed list and inside a plausible range. Failed rows, inferred values and numbers
   read from figures go to `needs_human_check`.
3. **Student check** (`eval/<study_id>_v1_check.csv`): every row by hand, with the PDF open.
4. Next: an evaluation script (accuracy per field), then harmonisation step 1 (currency to USD with the
   World Bank API, price year to 2025 USD with the BLS CPI API, per m2 to per W). Spreadsheet first
   (CLAUDE.md 3.5).

## Files

| Path | What it is |
|---|---|
| `papers.csv` | The input papers: DOI, role (development or test), licence, source, sha256 |
| `agent/prompt_extract_v1.md` | The agent's instructions (frozen once used; changes go into v2) |
| `agent/fields.csv`, `agent/units.csv` | Fields to extract, allowed values and units, plausible ranges ([A]). Now the v2 draft; the v1 versions are in commit 53339cc |
| `agent/v2_changes.md` | Changes for prompt v2, decided by the student during the hand check |
| `tools/gates.py` | The three gates; writes `out/<id>_v1_gated.csv` |
| `tools/pdftext.py`, `tools/pdf_to_text.swift` | PDF to text, one string per PDF page (macOS PDFKit) |
| `tools/make_check_sheet.py` | Makes the student's checking sheet from a gated file |
| `tools/evaluate.py` | Counts the student's verdicts: accuracy per field and per evidence type, rule gaps, errors the gates caught; writes `eval/accuracy_<version>.csv` |
| `tools/search_openalex.py` | Logged OpenAlex search (A11 TEA query); raw replies in `search/raw/<run>/`, records and log in `search/` |
| `agent/prompt_screen_v1.md` | The agent's screening instructions: include, unclear or exclude, with a reason code and a verbatim quote |
| `tools/fetch_abstracts.py` | Fills missing abstracts from Semantic Scholar and Crossref (DOIs only); raw replies kept |
| `tools/screen_gates.py` | Screening gates (every record decided once, code fits decision, quote found); writes `screening/screening_v1.csv` |
| `tools/draw_screen_sample.py` | Draws the seeded random sample of screening records for the student's blind check |
| `tools/make_screen_check_page.py` | Builds the blind check page (one record at a time, Y/N/U, Export CSV) |
| `tools/screen_agreement.py` | Agent vs student on the sample: agreement and Cohen's kappa, 3 and 2 classes |
| `tools/make_download_order.py` | Seeded, stratified download order of the records that passed screening; `tests/test_download_order.py` (4 tests) |
| `tests/test_screen_agreement.py` | 5 tests of kappa on hand-counted examples |
| `tests/test_screen_gates.py` | 6 tests of the screening quote gate |
| `tests/test_evaluate.py` | 7 tests of the evaluation, on a made-up sheet counted by hand |
| `tests/test_gates.py` | 22 tests of the gates, with made-up rows (no internet needed) |
| `out/` | Agent outputs (never edited after the gates run) and gated files |
| `eval/` | The student's checking sheets |
| `cache/openalex/` | OpenAlex replies, kept so the DOI gate can be re-run offline |
| `fulltext/` | The PDFs and their page texts; **not committed** (copyright) |

## Commands (from the repo folder)

```
python3 -I pilot/tools/pdftext.py pilot/fulltext/<study_id>.pdf
python3 -I pilot/tools/gates.py pilot/out/<study_id>_v1.csv
python3 -I pilot/tools/make_check_sheet.py pilot/out/<study_id>_v1_gated.csv
python3 -I pilot/tools/evaluate.py
python3 -I -m unittest discover -s pilot/tests -v
```

## Design choices (be ready to explain these to the judges)

- **No packages added** (CLAUDE.md 1.4.7): only the Python standard library. PDF text comes from the PDF
  reader built into macOS (PDFKit) through a small Swift helper, so this runs on a Mac only. To run it
  anywhere, ask Havid to add a Python PDF package (for example pypdf); only `tools/pdftext.py` changes.
- **HTTPS certificates:** the python.org Python on macOS has no certificate list until a package is
  installed, so `gates.py` also loads the macOS list `/etc/ssl/cert.pem`. Certificate checks stay on.
- **Tests use unittest**, because pytest is not installed in this repo yet; they also run under pytest.
- **Development paper vs test papers:** prompt v1 was written while reading `chang2017a`, so its accuracy
  is not a fair test. The fair test is on papers the prompt never saw: `bhati2025a`, `debastiani2023a`
  (and `song2017a` if the library gives the full text).
- **Kept apart from the main project:** pilot rows never go into `extraction/`. The protocol is not frozen
  until W9, and the real search and screening have not started.
- **Schema differs a little from CLAUDE.md A8** (to be reviewed before the protocol freeze): one long table
  for all fields; `unit_printed` (as printed) plus `unit` (from the allowed list); an `evidence` column
  (quoted, inferred, figure_label, not_reported); no `basis` column (the unit carries it).
- **Plausible ranges** in `agent/units.csv` are assumptions [A] to catch unit slips; the student and Havid
  confirm them.

## Search and screening (2026-12-01)

OpenAlex TEA query: 512 records, 511 after removing 1 duplicate. The agent screened all 511 by title and
abstract (prompt_screen_v1): include 39, unclear 95, exclude 377. Then 28 missing abstracts were found
(Semantic Scholar, Crossref; `tools/fetch_abstracts.py`) and those records were screened again (round 2;
8 changed, none from exclude to include). Now: include 42, unclear 89, exclude 380; all gates pass;
84 records have no abstract anywhere.

Student's blind check of 50 random records (seed 20261202), then the student settled the 9 disagreements: the agent
was right on 46/50 (92.0 %), 47/50 (94.0 %) for goes on/dropped; it wrongly dropped 2. Prompt v2 (two new rules)
re-checked the other 344 exclusions, rescue only: 52 moved to unclear. The agent's decisions
(`screening/screening_v2.csv`): include 42, unclear 141, exclude 328. With the student's final decisions for the 50
sampled records: include 42, unclear 142, exclude 327.

**Download order** (`screening/download_order_seed20261206.csv`, `tools/make_download_order.py`): the 183 records
that go on, in a seeded random order, stratified: the 41 includes first, then the 142 unclears. `chang2017a` (R0028)
is left out because prompt v1 was written on it. The student downloads in this order, about 10 at a time, until
30 to 40 papers pass the full-text check. A paper that cannot be obtained is E6 and the next one takes its place;
no other skipping.

## Open questions for Havid

| # | Question | Why it matters |
|---|---|---|
| 1 | May the pilot (agent, code and results) be shown publicly at the competition? | Handbook: no Personal, Non-Public or Confidential information without prior permission; the project plan is not published |
| 2 | Enter alone, or as a team with Student B? | Handbook: teams of 1 to 6, one project per person |
| 3 | May a Python PDF package (for example pypdf) be added? | Without one, the PDF reader works on a Mac only; CLAUDE.md 1.4.7: no package without Havid |
| 4 | How should the Python environment be set up? The repo has no `SETUP.md`, `pyproject.toml`, `uv.lock` or `docs/` yet | CLAUDE.md 3.5 and 4.3 assume `uv run pytest` and SALib 1.6.0 from `uv.lock` |
| 5 | Add `maintenance` to the cost items list in CLAUDE.md A8? | See `agent/v2_changes.md`, item 1 |
| 6 | For the 30–40 competition papers: may we run the A11 TEA query in OpenAlex and screen now, keep only open-access papers, and keep it all in `pilot/`, apart from the main search? | The plan says no screening before the protocol is frozen at W9 |
| 7 | What accuracy counts as a pass, and how many of the 30–40 papers must the student check by hand? | CLAUDE.md 1.8: Havid sets the pass level; the plan is a seeded random sample plus every `needs_human_check` row |
| 8 | How should judges use the agent? It runs only on a Mac through Claude Code (Team plan) | The handbook asks for a working prototype with access details; option: GitHub link plus a demo video, and a live demo at the final |
| 9 | Is it fine that the plan's weeks (G1 at W8) slip while the competition comes first? | The student put the competition first on 2026-11-29 |
| 10 | Does the pilot need the PhD student's second check, or is the student's sample check enough for the competition? | CLAUDE.md 3.9 |

### Answers from Havid (meeting 2026-12-01, as reported by the student)

| Question | Answer |
|---|---|
| 1 Public sharing | Keep the repo private for now; make it public when the work is finished |
| 3 and 4 Packages and Python setup | The student may add what is needed and should set up the Python environment |
| 7 Accuracy | Pass level: 95 % accuracy |
| 6 Papers | Prefer subscription papers, obtained through XMU WebVPN, not only open-access ones |
| Gates | Havid described the gate idea: an agent output that meets the conditions passes; some cases must be checked by the student (the student will confirm which cases) |

Still open: how many papers to check by hand (question 7); how judges use the agent (question 8); whether
"add what is needed" also covers `maintenance` in CLAUDE.md A8 (question 5); questions 2 (team), 9 and 10.

## Change log

| Date | Change |
|---|---|
| 2026-11-29 | v1: fields, units, prompt v1, three gates, check sheet; first run on `chang2017a`. Gate 1 first failed on every row (Python could not check HTTPS certificates); fixed by loading the macOS certificate list, then re-run |
| 2026-11-30 | Hand check in progress. Started `agent/v2_changes.md` (item 1: a `maintenance` cost item). Listed the open questions for Havid |
| 2026-11-30 | The student committed v1 (53339cc). v2 draft started: `maintenance` added to `cost_items_included` in `fields.csv` |
| 2026-11-30 | Hand check of `chang2017a` v1 finished: 26 of 26 rows correct, 1 rule gap (development paper, not a fair test). Added `tools/evaluate.py` and its tests |

## AI use

All code and the prompt in `pilot/` were written by Claude Code (claude-opus-5-5) as agent code, explained
to and reviewed by the student, and committed by the student with "agent code (Claude)" in the message.
Every agent run is logged in `notes/agent_runs.csv`. The competition requires all tools to be disclosed
(handbook, rule 8).
