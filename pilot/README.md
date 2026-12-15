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
| `agent/prompt_fulltext_v1.md` | The agent's full-text eligibility instructions: include or a reason code, a quote with its PDF page, and the cost evidence |
| `tools/fulltext_gates.py` | Full-text gates (code fits decision; every quote on the page named; include has 1 to 3 cost quotes with numbers; allowed field values); writes `fulltext_screening/fulltext_<version>.csv`; `tests/test_fulltext_gates.py` (6 tests) |
| `tools/make_fulltext_check_page.py` | Builds the student's check page for the full-text decisions (links open the PDF on the quoted page; not blind) |
| `tools/fulltext_eval.py` | Agent vs student on the full-text check: decision accuracy and field accuracy; writes `eval/fulltext_eval_v1.csv`; `tests/test_fulltext_eval.py` (2 tests) |
| `agent/prompt_extract_v2.md` | Extraction prompt v2 (frozen 2026-12-07): v1 plus rules on quotes naming categories, maintenance, own values only, one module_cost row per printed unit, scale in the authors' words (`agent/v2_changes.md`) |
| `tools/make_extract_check_page.py` | Builds the student's check page for every extracted row (`out/extract_check_page_<version>.html`; filters: module_cost only, needs human check, not yet judged; missed items) |
| `tools/import_extract_check.py` | Turns the page's export into `eval/<study_id>_<version>_check.csv`, which `tools/evaluate.py` counts; `tests/test_import_extract_check.py` (2 tests) |
| `tools/draw_extract_sample.py` | Extraction check sample: all module_cost rows plus 40 other rows drawn with seed 20261207 (student's decision 2026-12-07, to fit the deadline); writes `eval/extract_sample_v2_seed20261207.csv`, never overwritten |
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

**Demo in one command** (agent code, Claude, 2026-12-10): `python3 -I pilot/run_demo.py`. It does not call the
model; it shows the pipeline counts, the gates on one real agent output (song2017a), planted mistakes
(`tools/demo_injected_errors.py` -> `demo/injected_errors.csv`: 8 of 9 caught, 0 false alarms on 3 unchanged rows,
and one planted mistake the code cannot catch: a category value that contradicts its own quote), the accuracy of
the student's hand checks, and the figure (`tools/make_accuracy_figure.py` -> `demo/accuracy_figure.svg`). The
planted mistakes show what kind of error the code catches; they are not an accuracy measure.

**Demo step 5, the cost agent** (agent code, Claude, 2026-12-13; the demo was written before the cost agent existed):
the cost model rebuilds Chang 2017 Seq C (90.7 vs 90 USD/m2 nominal), then the frozen layer-swap agent's output for
the unseen final-test paper cao2022a: 35 swap rows with 11 gates (24 sent to a person), the largest new material line
(gold 5 g/m2 x 46 USD/g from chang2017a p. 12), the cost per case (about 398 USD/m2 nominal, P10-P90 300-822, LOWER
BOUND), and the final-test accuracy recomputed from `eval/swap_check_swap_v4_final.csv` (97 of 99, 98.0 %). Bug fixed
at the same time: `tea/run_paper_tea.py` read the old `swap_v2` file names, so the reports `out/<id>_tea_summary.md`
of cao2022a, tong2019a and fan2024a had empty swap and cost tables; it now uses `run_swap_agent.VERSION` and the
three reports were rewritten from the saved v4 outputs (no model call; agent outputs unchanged). Test:
`tests/test_demo_cost_step.py`.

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

**Deviation from CLAUDE.md 1.8 (found 2026-12-10, recorded late by Claude):** 1.8 asks for a seeded random sample of studies and a check of every extracted field of the sampled studies. The extraction checks instead used all module_cost rows plus 40 other rows per test set drawn at random (student's decision 2026-12-07, to fit the deadline). Rows checked / all rows: test set 1 (v2) 93 / 261, test set 2 (v2_set2) 96 / 413, test set 3 (v3_set3) 52 / 100; every module_cost row was checked. So: (1) module_cost accuracy covers all its rows; (2) the accuracy of other fields rests on few rows each (often 1 to 5); (3) the "all sampled rows" percentage mixes a full module_cost check with a small sample of the rest, so it is not the accuracy of all rows and must be reported per field, as 1.8 asks. Claude should have marked this as a deviation when the sample script was written on 2026-12-07 and did not.

**Deviation (student, 2026-12-08, decided before any of these full texts was opened):** records of type `dissertation` in the download order are skipped, because a thesis of 100+ pages does not fit the competition time. The rule goes by the OpenAlex `type` only, never by content, and is logged. In orders 11 to 30 it skips R0239 (18), R0060 (19), R0034 (20) and R0260 (25); R0259 (32) is skipped too. Their places go to the next records: R0425 (31), R0003 (33), R0051 (34), R0150 (35). 11 of the 183 records are dissertations. Limitation: the pilot's sample has no theses.

**Full texts 11 to 39 (batch 2, 2026-12-08/09):** 18 obtained (`papers.csv`; log of every order in `screening/download_log_seed20261206.csv`: 5 dissertations skipped, 4 E6, 1 abstract only, R0324 pending). The agent's full-text check (`prompt_fulltext_v1`, `fulltext_screening/fulltext_v1_batch2.csv`): include 15, E5 1, unclear 2; all gates pass. Check of the 18 (`fulltext_check_v1_batch2.csv`, final codes in `fulltext_check_v1_batch2_fixes.csv`): decision right 14 of 18, agent includes confirmed 13 of 15 (`eval/fulltext_eval_v1_batch2.csv`). **This check is AI-assisted, not an independent student check** (student's decision 2026-12-09): the verdicts come from the pre-filled script `fulltext_screening/fill_fulltext_check_v1_batch2.js`, which the student reviewed and accepted. 13 papers go on to extraction.

**Full texts 1 to 10** (2026-12-06): all 10 obtained (no E6), recorded in `papers.csv`. The agent's full-text
check (`prompt_fulltext_v1`): include 9, unclear 1 (`zhang2024a`); all gates pass
(`fulltext_screening/fulltext_v1.csv`). Student check of all 10 (2026-12-07, not blind; export
`fulltext_check_v1.csv`, two final codes settled in chat in `fulltext_check_v1_fixes.csv`): decision right 9 of 10
(`zhang2024a` UNC -> E2), agent includes confirmed 9 of 9; fields on the 9 includes: device 9/9, scale 8/9
(`dauskardt2026a` factory -> pilot), cost basis 9/9 (`liu2025a` settled in chat: per W) (`eval/fulltext_eval_v1.csv`).
Rule gaps for prompt v2: no capacity boundary between pilot and factory (100 MW case); no rule for the cost basis
when both per W and per m2 appear (proposed: the unit of the total manufacturing cost).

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
| 11 | Where is the boundary between pilot and factory scale (for example 100 MW per year), or do we follow the authors' own words? | Prompt v1 has no rule; `dauskardt2026a` (100 MW facility, called a pilot line in Fig. 1) was the one field error; needed for harmonisation step 5 |
| 12 | Does a top-down cost projection (a silicon cost cut by stated percentages, no bottom-up inputs) count as the study's own manufacturing cost? | `zhang2024a`: agent UNC, student E2; the protocol says "own model" but not how rough it may be |
| 13 | Is a study whose own manufacturing cost is reported only per kWh (labelled LCOE) included, and dropped later at the per W step? | `luu2025a`: student kept it INC with the flag `per_kWh_only` (it has a 1 m2 module inventory, so not E4 by its wording) |
| 14 | Add `screen printing` (and `other`) to the `deposition` list in CLAUDE.md A8? | `song2017a` and `zafoschnig2020a` use screen-printed layers; the gate fails these rows although the extraction is right |
| 15 | When is a cost year "stated"? Only a price base ("in 2024 US$"), or also "the cost in 2024 was estimated as ..."? | `liu2025a`: agent left it blank, student judged 2024 stated (2026-12-08); decides when the flag `cost_year_assumed` is set (CLAUDE.md A5) |
| 16 | Does a study that reports only a materials cost (no labour, equipment or utilities) count as its "own quantitative manufacturing cost"? If yes, do these studies go only into the sensitivity set (flag `boundary_mixed`, CLAUDE.md A12 step 2) and not the main set? | `chen2021a`, `sharifi2016a`, `principe2026a`, `choodam2026a` (student included them 2026-12-09, "wide standard"; `yue2025a` was dropped after extraction, E2); `choodam2026a` (E2 in the batch-2 export, changed to INC by the student 2026-12-09 for consistency). The frozen full-text prompt lists a "materials and process cost" as included but does not say whether materials alone is enough |
| 17 | The `deposition` list in CLAUDE.md A8 has no screen printing and no `other`. Add `screen printing` and `other`? Until then such rows go to a person at the gate | `zafoschnig2020a`, `li2018a` (screen printing), `kajal2021a` (D-bar coating); rule gap noted by the student in the test-set checks; `pilot/agent/v3_changes.md` item 9 |

### Answers from Havid (meeting 2026-12-01, as reported by the student)

| Question | Answer |
|---|---|
| 1 Public sharing | Keep the repo private for now; make it public when the work is finished |
| 3 and 4 Packages and Python setup | The student may add what is needed and should set up the Python environment |
| 7 Accuracy | Pass level: 95 % accuracy |
| 6 Papers | Prefer subscription papers, obtained through XMU WebVPN, not only open-access ones |
| Gates | Havid described the gate idea: an agent output that meets the conditions passes; some cases must be checked by the student (the student will confirm which cases) |

### Answers from Havid (reported by the student in chat, 2026-12-10)

| Question | Answer |
|---|---|
| Classmate as checker | "请学生做检查当然可以" (a classmate may do checks). Not yet clear whether a classmate's check may replace the student's own evaluation (CLAUDE.md 1.8) or is an extra blind check; until Havid says, the student's own check stays the official one and a classmate's check is reported separately |

### Answers from Havid (WeChat, 2026-12-10, screenshot sent by the student)

| Question | Answer |
|---|---|
| Materials-only papers (16) | "You can include, but not only that kind of paper... Our Agentic Scientist should can do TEA (techno economic analysis) from normal perovskite solar cell paper, with reliable assumed cost" |
| Top-down cost estimate (12) | "If the paper contain the cost, the Agentic Scientist will compared that cost in the paper with other reliable sources, and make a range of cost, then do the Monte Carlo simulation." |
| PhD check before 16 Dec | Not answered yet |

What this changes (Claude's reading, to confirm with Havid): the agent should also (a) build a cost estimate for a normal device paper that reports no cost, from its device stack and sourced material prices (every assumed price with a source and the label [A], CLAUDE.md 3.1), and (b) compare a paper's own cost with other sources, set a cost range and run a Monte Carlo. This goes beyond extraction (prompts v1 to v3) and is close to the year-3 field map of CLAUDE.md A17; CLAUDE.md is not changed by this note.

Student's reading of the top-down answer (chat, 2026-12-14; to confirm with Havid): Havid answered question 12 (may a rough top-down cost count as the paper's own cost?). Reading B: the paper's own cost is one source, not a reference answer; the agent compares it with other reliable sources (for now the agent's own estimate on the Chang 2017 factory), the sources together make the paper's cost range, and the Monte Carlo runs on that range. The earlier reading (A: test whether the paper's cost falls inside the agent's range) is dropped. Which sources count as reliable, and how to sample the combined range, are not yet decided.

### Answer from Havid (WeChat, 2026-12-10 23:21, screenshot sent by the student 2026-12-11)

| Question | Answer |
|---|---|
| What to submit on 16 Dec | "You can prepare extraction+small tea demo, but in the mean time, you can also try to complete Agentic Scientist to run full TEA, if success and can submit for competition, it will be higher impact just small tea for 1-2 paper" |

### Student's decisions (chat, 2026-12-10)

| Question | Decision |
|---|---|
| 2 Team | Enters alone, not with Student B |
| Checker | The student alone judges whether the agent is right; no classmate check is used |

Still open: how many papers to check by hand (question 7); how judges use the agent (question 8); whether
"add what is needed" also covers `maintenance` in CLAUDE.md A8 (question 5); questions 2 (team), 9 and 10.

## Change log

| Date | Change |
|---|---|
| 2026-11-29 | v1: fields, units, prompt v1, three gates, check sheet; first run on `chang2017a`. Gate 1 first failed on every row (Python could not check HTTPS certificates); fixed by loading the macOS certificate list, then re-run |
| 2026-11-30 | Hand check in progress. Started `agent/v2_changes.md` (item 1: a `maintenance` cost item). Listed the open questions for Havid |
| 2026-11-30 | The student committed v1 (53339cc). v2 draft started: `maintenance` added to `cost_items_included` in `fields.csv` |
| 2026-11-30 | Hand check of `chang2017a` v1 finished: 26 of 26 rows correct, 1 rule gap (development paper, not a fair test). Added `tools/evaluate.py` and its tests |
| 2026-12-10 | SI pages: `pdftext.load_pages_with_si` reads `<file>_SI.pages.json` after the main text (SI page k = page n + k); used by `gates.py` and `fulltext_gates.py`; earlier gate outputs unchanged. Demo: `run_demo.py`, `tools/demo_injected_errors.py`, `tools/make_accuracy_figure.py` |
| 2026-12-10 | Completing a test set (CLAUDE.md 1.8, every field of the sampled studies): `make_extract_check_page.py <label>_rest` shows every row not in the committed sample (test set 3: 48 of 100 rows, page `out/extract_check_page_v3_set3_rest.html`); `import_extract_check.py` writes `eval/<study>_<label>_rest_check.csv`; `evaluate.py <label>_all` counts the sample and the rest together. 3 new tests (75 OK) |
| 2026-12-10 | `run_pipeline.py`: one command from page text to check pages (full-text screening with frozen prompt_fulltext_v1, extraction of the agent's includes, gates, check pages of every row, log rows). The model runs as `claude -p` (Claude Code CLI, Team plan) with read-only tools and returns structured output; the script writes the files. First runs: set 4 chen2019a (R0219) E2 in 14 s; set 90 song2017a (runner test only) INC in 15 s, then 17 extracted rows in 89 s, 4 needs_human_check. Tests: `tests/test_run_pipeline.py` (79 OK) |

## AI use

All code and the prompt in `pilot/` were written by Claude Code (claude-opus-5-5) as agent code, explained
to and reviewed by the student, and committed by the student with "agent code (Claude)" in the message.
Every agent run is logged in `notes/agent_runs.csv`. The competition requires all tools to be disclosed
(handbook, rule 8).

**Materials-only costs (2026-12-09).** The student included studies whose own cost covers only materials (or materials and energy) so that more studies enter the analysis. These are listed with the flag `boundary_mixed` in `screening/inclusion_flags.csv`. Following CLAUDE.md A12 step 2, they stay in a sensitivity set and are left out of the main harmonised set until Havid answers question 16; every result is reported with and without them. At extraction, `cost_items_included` must show what the paper really includes.
