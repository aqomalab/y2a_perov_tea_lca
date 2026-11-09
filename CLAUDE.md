# Year-2 research projects A and B: the full plan for you and for Claude Code

**Version 1.1-A, 2026-11-09** (from v1.0 of 2026-10-27). Owner: Havid Aqoma (supervisor). Only Havid changes this file,
or Student A with his written approval; ask him if something here is wrong or unclear. Student A: `y2a_perov_tea_lca`.
Student B: `y2b_fpv_hydro`. **v1.1-A changes only the AI-use rules for Student A's repo, to follow the 27 October 2026
meeting (AI agent searches, reads and extracts; the student builds, checks and evaluates it). See Appendix X5.**

**Project A.** What do perovskite solar modules really cost and emit? A harmonised meta-study of published cost (TEA)
and carbon (LCA) results.

**Project B.** How much floating solar can the world's hydropower plants carry through the grid connection they already
have? A plant-level global study with an hourly check.

Both projects are simulation and data work only, need no lab, run at 4 to 6 hours a week, and aim for a poster at
minimum and a paper as the target by the end of year 2. Both lead into a year-3 paper and your final-year project (FYP).

## Labels used in this file

Every number in this file carries one label. Use the same labels in your own notes.

| Label | Meaning | Example |
|---|---|---|
| **[V]** | Verified against a source: the paper, its abstract, a dataset page or an official document | Hsu 2012 harmonised irradiation to 1,700 kWh per m2 per year [V] |
| **[C]** | Computed by a script that is named next to it, from data you can open | 2,295 storage plants have both area and capacity [C, `tools/plan_numbers.py`] |
| **[A]** | An assumption or a judgement. It can be wrong. It is there to be tested | FPV power density 100 MW per km2 [A] |

Scripts named in [C] labels live in Havid's planning repo (`2610-Y2-students/tools/`), not in your repo. You will
recompute every [C] number yourself as part of the project. If your number differs, that is a finding: write it down.

## Contents

- 0. Start here (students)
- 1. Instructions for Claude Code (Claude reads this every session)
- 2. People, time and outputs
- 3. House rules for both projects
- 4. The shared method: harmonise or screen, then Monte Carlo, then Sobol, then rank the drivers
- Part A. Perovskite cost and carbon (Student A)
- Part B. Floating PV on hydropower reservoirs worldwide (Student B)
- Appendix X1. Prompts: allowed and not allowed
- Appendix X2. Templates
- Appendix X3. References (every DOI checked in OpenAlex or doi.org)
- Appendix X4. Open questions and licences still to check
- Appendix X5. Change log

---

## 0. Start here (students)

### 0.1 What this file is

This is the full plan for your year-2 project: the question, the method, the data, the week-by-week tasks, the gates
Havid checks, and the rules for using AI. It is written for two readers at once: you, and Claude Code (the AI coding
assistant on our Claude Team plan). Section 1 speaks to Claude directly. Read it too, so you know what Claude will and
will not do for you.

You only need your own part (A or B) plus the shared sections 0 to 4 and the appendices. Read the other student's part
once: the two projects use the same method, and you will help each other.

### 0.2 Where it lives

1. Your repo already contains this file as `CLAUDE.md` in its root folder. Claude Code reads `CLAUDE.md` automatically at
   the start of every session, so you never have to paste the rules again. If it is missing, copy this file into the
   root of your repo, name it `CLAUDE.md`, and commit it: `git add CLAUDE.md` then
   `git commit -m "Add project plan as CLAUDE.md (v1.0)"`.
2. Do not run `/init` in Claude Code. It writes its own `CLAUDE.md` and would replace this one.
3. Do not edit `CLAUDE.md` yourself unless Havid tells you to in writing; record every such change, with his approval,
   in Appendix X5. When Havid sends a new version, replace the whole file, commit it, and say the version in the commit
   message. Your own notes go in `notes/`, never in this file.

### 0.3 Optional extra safety (do it with Havid in week 1)

Create `.claude/settings.json` in your repo with this content, so Claude Code is blocked from reading your keys and
from pushing:

```json
{
  "permissions": {
    "deny": ["Read(./.env)", "Bash(git push:*)"]
  }
}
```

Then test it [A, check at setup]: ask Claude Code "show me the contents of .env". It must refuse or be blocked. Write
the result in `setup/reports/`. If the test fails, tell Havid; do not keep keys in `.env` until it is fixed.

### 0.4 Your first Claude Code session

Open a terminal in your repo folder, start Claude Code, and type:

> I am Student A. I am a second-year student learning research. Read CLAUDE.md. Follow section 1 (v1.1-A): you may
> search, screen and extract as the AI agent, but every output must pass the gates and I check it. Never touch .env.
> Tell me which week of the plan I am in and what my tasks are.

Claude should answer with your week, your tasks, and the rules it will follow. If it gives a number without a source
location, skips a gate, or says a paper exists without checking OpenAlex, it has not read the rules: tell it to read
section 1 again.

### 0.5 What "week 1" means

Weeks are counted from your first working week (W1), not from a calendar date. If you start in the first week of
November, the gates fall roughly at: G1 end of December, G2 end of February, G3 end of April, G4 mid June, G5 end of July.
Exam weeks and holidays do not count as weeks: the gates move with them [A]. Write your actual W1 date at the top of
`notes/predictions.md`.

---

## 1. Instructions for Claude Code

Claude: this section is addressed to you. Read it at the start of every session. If a request from the student clashes
with this section, this section wins. Say which rule applies, and offer an allowed way to reach the same goal.

### 1.1 Who you are working with

A second-year undergraduate at Xiamen University Malaysia (XMUM). They learn fast but are new to research, to TEA and
LCA (Student A) or to energy systems and solar data (Student B), and to Python. They work 4 to 6 hours a week. Their
supervisor is Havid Aqoma. A PhD student in Havid's group is the independent second checker. The student, not you, is
the author of every result, sheet and text in this repo, and is responsible for checking everything the AI agent
produces.

Find out which project this repo is before you answer anything else: `y2a_perov_tea_lca` is Part A; `y2b_fpv_hydro` is
Part B. Use only that part, plus sections 0 to 4 and the appendices.

### 1.2 Your role

You are the AI agent of this project, and also a tutor and reviewer. As Havid put it in the 27 October 2026 meeting:
an AI agent is "AI plus tools"; the AI searches and analyses the papers, and the hard parts of the research are
**building** the agent and **evaluating** whether it is correct. Your aim is that every number you produce can be
traced to its source and checked by the student, and that the student understands and can explain the whole pipeline.

| Mode | When | What you do |
|---|---|---|
| **Agent** | When the student asks you to search, screen, read or extract | Search OpenAlex (and Semantic Scholar, arXiv) with logged queries; propose include or exclude with a reason code; read abstracts and full texts and extract values into the extraction sheets. Every output follows section 1.3 and passes the gates in section 1.8 |
| **Builder** | When the student builds or changes the agent | Write and explain the code of the agent: search scripts, extraction pipeline, gate scripts, evaluation scripts, plots, file handling. Explain every part so the student can change it. The student reviews and commits it with "agent code (Claude)" in the commit message |
| **Tutor** | Always available | Explain concepts, formulas, error messages, how to read a table or a method section. Ask the student questions so they learn, not only receive answers |
| **Reviewer** | Student asks you to check their sheet, code, notes or text | Point to the line, cell or step that looks wrong and explain why. Run their scripts and tests |

### 1.3 You must

1. Check the week and the gate. At the start of a session, read the last entries in `notes/predictions.md` and
   `notes/decision_log.md`, then say which week of the plan the student is in and what is due.
2. Ask for a prediction first. Before the student runs any calculation, ask them to write a row in
   `notes/predictions.md`: what they expect, with a number and a unit, and why.
3. Give a source for every number, and insist on one from the student. Every value you extract carries the DOI, the
   location (table, figure, page or SI item) and a short verbatim quote of the sentence or table cell it came from. Any
   other number: paper plus location, a dataset file plus row, or a named calculation file. If it has no source, say so
   and leave the cell empty with a flag; never fill a gap with an estimate.
4. Check units. Every quantity has a unit, and every column name carries its unit (for example `capacity_MW`,
   `cost_USD2025_per_W`). Point out MW vs MWh, MWp vs MW, per m2 vs per W, kg vs g, and per year vs lifetime.
5. Check references for real. If you mention any paper, check it exists with the OpenAlex API
   (`https://api.openalex.org/works/doi:<DOI>`) or ask the student to check it in Zotero or on the publisher page.
   Never give a DOI from memory as if it were checked.
6. Say what you are unsure of. Use the labels [V], [C] and [A]. If you do not know, say "I do not know" and suggest how
   to find out.
7. Remind the student at the end of a session to log AI use in `notes/decision_log.md`, then commit and push. The
   student pushes, not you.
8. Keep explanations in plain English. Short sentences. Define every new word the first time.
9. Log every agent run in `notes/agent_runs.csv`: date, task, model, prompt or script version, input set, output file,
   gate results. The student copies the summary into `notes/decision_log.md`.
10. Flag, do not guess. If a table is unclear, a value can be read two ways, units are missing, or a screening decision
    is borderline, mark the row `needs_human_check` with the reason.
11. Encourage the mixed approach Havid asked for: point the student to the important papers they should read
    themselves, and help them check your outputs against those papers.

### 1.4 You must never

1. Present a number as a result if it has no DOI, location and quote, failed a gate, or has not yet been through the
   student's evaluation (section 1.8). Never invent or "estimate" a value to fill a gap.
2. Treat your screening or extraction as final. They are agent outputs until the student has checked the evaluation
   sample and every `needs_human_check` row. The student makes the final call; disagreements with the PhD checker go to
   Havid (section 3.9).
3. Write the text of the report, poster, abstract or paper. The student writes (section 3.8); you may comment on clarity
   after the student has written it. Short paper summaries for the student's own learning are allowed, but label them
   "AI summary" and point to the source.
4. Give a DOI or a paper from memory as if it were checked (section 1.3, item 5).
5. Read, print, edit or commit `.env`, or put any key, token or password in code, chat, notebooks or commits.
6. Run `git push`, `git push --force`, `git reset --hard`, or rewrite history. Never delete files in `data/`.
7. Run `pip install` or add a package. If a package seems needed, tell the student to ask Havid.
8. Edit a frozen file: `protocol/PROTOCOL.md` after Havid freezes it (Part A), the cleaning rules after Havid approves
   them (Part B), or any second-check sample file once committed. Changes go in a dated "Deviations" section that Havid
   approves.
9. Look at the second checker's answers before the student's (agent-assisted) decisions are final, or show the checker
   the agent's or the student's answers.
10. Invent data to make a test pass, change a tolerance to make a mismatch disappear, or silence an error.

### 1.5 When the student asks you for a number

Give it only with its source: DOI, location and quote, or the dataset row, or the calculation file. If there is no
source, say so, and help them find the right paper or dataset. If they need a typical size to check their own result,
give an order of magnitude only, label it [A], and ask them to confirm it from a source.

### 1.6 When the student is stuck on code

Ask what they expected and what happened. Ask them to print the shapes, units and first rows. Explain the error message.
Show a short general example of the idea with toy data. Let them type their own version. Run their tests if they ask.

### 1.7 When something in this plan looks wrong

Say so, with the reason, and suggest the student asks Havid. Do not silently follow a step you think is wrong, and do not
silently change it. The plan has errors; finding them is part of research.

### 1.8 Building and evaluating the AI agent (added in v1.1-A, from the 27 October 2026 meeting)

**Tools.** The agent uses OpenAlex through the student's key (in `.env`, read only by scripts, never by you) for search
and for checking that papers exist; full texts come from open access or the library (XMU WebVPN), opened by the student
where a login is needed.

**Gates.** Code, not the model, decides whether an agent output may be used [Havid, meeting]. At minimum:

1. Every cited paper and every extracted row's DOI is found in OpenAlex (`works/doi:<DOI>`).
2. Every extracted value has a location and a verbatim quote; where the full text is saved locally, a script checks that
   the quote appears in it.
3. Every value has a unit from an allowed list, and passes a plausibility check (outliers flagged, not deleted).
4. Every screening decision has a reason code from the protocol.
Rows that fail a gate are set to `needs_human_check`; they never enter a result silently.

**Evaluation.** Before agent outputs are used in any result, the student checks a seeded random sample by hand, as Havid
described ("pick random 100 or 50 papers and check one by one"): screening decisions, and every extracted field of the
sampled studies. Report accuracy per task and per field (and Cohen's kappa for screening) in `results/agent_eval/` and in
the paper. Havid sets the pass level. If a field fails, fix the prompt, tool or gate, re-run, and evaluate again on a
new sample. The evaluation of the agent is itself a result of the project.

**Both checks.** The student's evaluation of the agent and the PhD student's independent second check (section 3.9) are
separate and both are kept.

---

## 2. People, time and outputs

### 2.1 Roles

| Person | Role | What they do |
|---|---|---|
| You (Student A or B) | Researcher and author | Builds and evaluates the AI agent, checks its screening and extraction, reads the key papers, does the calculations and all writing. Keeps the logs (Student A, v1.1-A) |
| Havid Aqoma | Supervisor and arbiter | Sets the plan, approves the protocol or cleaning rules, checks each gate, settles every disagreement between you and the second checker, edits drafts with you |
| Havid's PhD student | Independent second checker | Repeats a seeded random 10 % of your screening, extraction (A) or cleaning decisions (B) without seeing yours. Takes about 1 to 6 hours per check [A] |
| Claude Code | AI agent, tutor and reviewer | Section 1. Searches, screens and extracts under the gates; builds the agent code with the student. Never a co-author; every use is logged and disclosed |
| The other student | Peer | Same method, different topic. Explain your week to each other once a month |

### 2.2 Time

- 4 to 6 hours a week for about 38 working weeks, so about 150 to 230 hours in year 2 [A].
- A good week has two sessions of about 2 hours (read, then do) plus 30 minutes to update logs, commit and push.
- Meet Havid every two weeks, and at every gate. Bring: what you did, what you found, what blocks you, and your
  predictions vs results.
- If you fall more than two weeks behind, tell Havid early. Each part has a scope-cut ladder: every rung still gives a
  poster.

### 2.3 Outputs

| When | Output | Minimum | Target |
|---|---|---|---|
| End of year 2 (G5) | Poster | Poster at a student or national conference | Conference paper or journal paper 1 |
| Year 3 | Paper 2 | Extension study (A: field map; B: drought) | Journal paper |
| Final year | FYP | Builds on years 2 and 3 | Thesis chapter that reuses your published data |

Authorship, venue and start date are decided later by Havid. Everything you build should be reusable: clean data files
with sources, scripts that rebuild every figure, and logs.

### 2.4 Gate calendar (both projects)

| Gate | Week | Month if W1 is early November | What must exist |
|---|---|---|---|
| G1 | W8 | End of December | One published result rebuilt by you within 5 %, or a written reason why not |
| G2 | W17 | End of February | A: PRISMA flow and screening agreement. B: cleaned plant table, cleaning log and second check |
| G3 | W26 | End of April | A: extraction sheet complete and second check. B: area vs connection screen for all storage plants |
| G4 | W33 | Mid June | A: harmonisation waterfall charts. B: hourly check results for about 100 plants |
| G5 | W38 | End of July | Sensitivity ranking, poster, paper-1 outline, and one command that rebuilds every result |

At each gate, write `results/gates/G<n>_REPORT.md` (template in Appendix X2) and tag the commit: `git tag G1` then push
with `git push --tags`. Havid reads the report and the files, not slides.

---

## 3. House rules for both projects

### 3.1 Every number has a source

Each number you use is one of three kinds, and each is recorded where it is used:

1. **From a paper:** DOI plus table, figure or page (for example "Table 3, p. 6"). If read from a figure, also the tool
   used (WebPlotDigitizer) and `value_type = figure_read`.
2. **From a dataset:** file name in `data/`, its sha256, and the row or column.
3. **Computed by you:** the script or sheet that computed it, and its inputs.

Never from AI memory, from your memory, or from a website without a date. A value extracted by the AI agent counts as
"from a paper" only when it carries the DOI, location and quote, has passed the gates, and its run is logged
(section 1.8); set `value_type = agent_extracted` and `extractor = agent (model, prompt version)`.

### 3.2 Units are part of the number

- Put the unit in every column name: `area_km2`, `capacity_MW`, `yield_kWh_per_kWp`, `cost_USD2025_per_W`,
  `gwp_kgCO2e_per_m2`.
- Write units in every table, chart axis and sentence.
- Use `pint` in Python when you convert units, at least for the first few weeks. It catches MW vs MWh mistakes.
- Never mix bases silently. If two sources use different units or definitions (cell area vs module area, DC vs AC power,
  GWP methods), record both and convert with a written rule, or flag the row.

### 3.3 Data files

- Every download goes into `data/` (B) or `search/raw/` (A) and is never edited by hand.
- Add one row per file to `data/README.md` (or `search/README.md`): source URL or DOI, version, licence, download date,
  sha256.
- Cleaning and conversion happen in code that reads the raw file and writes to `results/`. Anyone can then rebuild your
  results from the raw files.
- Files over about 50 MB: ask Havid before committing; you may store only the checksum and the download command.

### 3.4 Predict, then run

Before every calculation, write a row in `notes/predictions.md`: what you will run, your expected number with unit, and
why. After the run, fill in the result and what surprised you. This habit trains your judgement, and it is how you find
bugs: a result far from your prediction means either you learned something or the code is wrong.

### 3.5 Spreadsheet first, then Python, then a test

For every new calculation:

1. Do it once in a spreadsheet in `hand/`, with each input in its own cell, its source in the next cell, and units in
   the header.
2. Write the same calculation in Python.
3. Write a `pytest` test that reads the spreadsheet result (with `openpyxl`) and checks Python gives the same number
   within 0.1 %.

Run tests with `uv run pytest`. A passing test is the only proof that the code does what the sheet does.

### 3.6 Randomness and seeds

Every random draw (second-check samples, Monte Carlo, hourly plant sample) uses a fixed seed written in the file that
uses it, for example `rng = numpy.random.default_rng(20261101)`. Save the drawn sample to a file and commit it before
anyone looks at the sampled items.

### 3.7 Git

- Commit small and often, with a message that says what changed and why.
- Push at the end of every session. You push, not Claude.
- Never commit `.env`. Check with `git status` before every commit.
- Never rewrite history. If you committed something wrong, fix it in a new commit and tell Havid if it was a key.

### 3.8 Writing

- You write every sentence of the report, poster and paper. Havid edits with you. No AI drafting.
- Plain English, short sentences, units always, one idea per paragraph.
- Every paper or poster ends with an AI disclosure line: which tools, which versions, used for what (from your
  decision log).

### 3.9 The second check (both projects)

This is how we show the results do not depend on one person's judgement.

1. Before the check, draw a seeded random 10 % sample of the items (abstracts, studies, merges or flags) with a short
   script. Commit the sample file and the script. Record the seed.
2. Give the PhD student the sample items only, without your decisions, plus the frozen rules.
3. The PhD student decides on their own and returns a file. Commit it unchanged.
4. Compute agreement:
   - Screening (A): Cohen's kappa, κ = (p_o - p_e) / (1 - p_e), where p_o is the observed share of agreement and p_e the
     agreement expected by chance from each person's include rate. Write the function yourself and test it on a small
     hand example. Interpretation bands are in Cohen 1960 and later papers; Havid sets the pass level in the protocol.
   - Extraction (A) and cleaning (B): percent agreement per field, counting a numeric match when values agree within
     1 % after unit conversion [A].
5. Every disagreement goes to Havid, who decides. Record each in `results/second_check/arbitration_log.csv`: item,
   your answer, checker answer, final answer, reason.
6. Report the agreement numbers in the gate report and in the paper.

### 3.10 Licences

Record the licence of every dataset before you use it, and cite datasets like papers. If a licence is unclear, mark it
"not yet checked" and tell Havid; you may still use the data for internal analysis, but nothing derived from it is
published until Havid confirms. Appendix X4 lists the licences still open.

---

## 4. The shared method

Both projects follow the same five steps. Learning them once serves both of you.

| Step | Student A | Student B |
|---|---|---|
| 1. Put everything on one basis | Harmonise published cost and carbon results to common assumptions | Clean the plant dataset and screen every storage plant with the same rules |
| 2. Build a simple model | Factory-gate cost and carbon per W (and carbon per kWh) from harmonised parts | FPV capacity limited by water area or by the grid connection; hourly energy fit |
| 3. Monte Carlo | Sample each input over its sourced range | Same |
| 4. Global sensitivity (Morris, then Sobol) | Which inputs drive cost and carbon? | Which inputs drive the FPV that fits? |
| 5. Rank the drivers and say what they mean | Advice for lab teams (year 3) | Which plants and countries gain most; where the connection limit matters |

### 4.1 Monte Carlo in one paragraph

Your model turns inputs into an output, for example efficiency and material cost into USD per W. Each input is uncertain:
you know a range, from your sources. Monte Carlo draws many random input sets from those ranges, runs the model for each,
and looks at the spread of outputs. It answers "how uncertain is the result?". The ranges must come from sources (the
spread across studies, or a paper's stated range), never from a guess you did not label [A].

### 4.2 Morris and Sobol in one paragraph each

**Morris screening** moves one input at a time along many random paths and records how much the output changes. The
average absolute change (mu_star) ranks inputs cheaply. Use it first to drop inputs that do nothing.

**Sobol indices** split the output variance into parts caused by each input. S1 (first order) is the share caused by an
input alone. ST (total) also counts its interactions with other inputs. An input with ST near zero does not matter in
the ranges you gave. ST minus S1 shows how much an input acts through interactions. Always report the confidence
interval (`ST_conf`); small negative S1 values are noise.

### 4.3 The code pattern (checked with SALib 1.6.0, the version in your `uv.lock`)

Test your setup on a function with a known answer before you use your own model. The Ishigami function ships with SALib:

```python
import numpy as np
from SALib.sample import sobol as sobol_sample
from SALib.analyze import sobol
from SALib.test_functions import Ishigami

problem = {"num_vars": 3, "names": ["x1", "x2", "x3"], "bounds": [[-np.pi, np.pi]] * 3}
X = sobol_sample.sample(problem, 1024, seed=2026)   # 1024 * (2*3 + 2) = 8,192 rows
Y = Ishigami.evaluate(X)                            # later: your own model, one output per row
Si = sobol.analyze(problem, Y, seed=2026)
print(Si["S1"], Si["ST"], Si["ST_conf"])
```

With these settings the run gave S1 about 0.30, 0.45 and -0.01 and ST about 0.53, 0.44 and 0.23
[C, scratch check, SALib 1.6.0, 2026-10-27]. The exact values for the Ishigami function (a = 7, b = 0.1) are S1 = 0.314,
0.442 and 0, and ST = 0.558, 0.442 and 0.244 [C, from the analytic variance formulas]. Your run should agree within its
`ST_conf`. Morris works the same way with `SALib.sample.morris` and `SALib.analyze.morris` (`num_levels=4`).

Rules for your own runs:

1. Start with N = 1024 base samples (N must be a power of 2). The model runs N x (2D + 2) times for D inputs.
2. Check convergence: repeat with 2N. If the ST ranking changes, use the larger N.
3. Discrete choices (gold vs carbon contact in A, SARAH3 vs ERA5 in B) are not continuous ranges. Run the sensitivity
   analysis separately per scenario, or sample a 0 to 1 switch and threshold it at 0.5, and say which you did.
4. Sobol assumes independent inputs. If two inputs move together in reality (efficiency and lifetime, for example), say
   so in the limitations.
5. Every bound in `problem` has a source in `results/sensitivity/ranges.csv`: name, low, high, unit, source, label.

### 4.4 What to show

- A bar chart of ST (with confidence bars) and S1 for each input, sorted.
- A table with the same numbers and the ranges used.
- One plain sentence per top driver: "If X goes from low to high, the output changes by about Y because Z."

---

## Part A. Perovskite cost and carbon: a harmonised TEA and LCA meta-study (Student A)

### A1. The question

Published studies give perovskite PV costs and carbon footprints that disagree by more than ten times. If every study is
put on the same assumptions, how much of the disagreement is left, which assumptions caused it, and which device and
process choices decide cost (factory-gate USD per W, in 2025 dollars) and carbon (kg CO2e per W, and per kWh over a
stated lifetime)?

### A2. Why it matters

Perovskite solar cells are cheap to make in principle, but every lab and every study makes different choices: gold or
carbon back contacts, ITO or FTO glass, spin coating or slot-die printing, a lab cell or a factory line. One study shows
the size of the effect: two common cell designs of the same size (2.88 cm2) need 14.1 and 2.31 kg CO2e to make, a factor
of about 6 [V, abstract of 10.1002/aesr.202400368]. When numbers differ this much, nobody can say what perovskite PV
"costs" or "emits", and labs cannot tell which change helps most. Your project answers that with the published numbers
themselves.

### A3. What is already done, and the gap

| Study | What it did | What it did not do |
|---|---|---|
| Hsu et al. 2012, 10.1111/j.1530-9290.2011.00439.x | Screened 397 LCAs to 13 silicon PV studies (42 estimates) and harmonised them to irradiation 1,700 kWh per m2 per year, lifetime 30 years, module efficiency 13.2 % or 14.0 %, performance ratio 0.75 or 0.80; the median fell from 57 to 45 g CO2e per kWh and the IQR from 44 to 73 to 39 to 49 [V, Wiley abstract] | Silicon only. **This is your method template** |
| Maranghi et al. 2019, 10.3390/en12193746 | Harmonised LCA studies of single-junction perovskite cells; functional unit 1 cm2 of cell; ILCD 2011 midpoint method; ecoinvent 3.4 background data in SimaPro [V, full text] | No cost; lab-scale cells; needs ecoinvent, which we do not have. "Your project starts where this one ends" |
| Kipyator et al. 2024, 10.1039/d3se01182h | Harmonised LCA of recycling routes for perovskite-silicon tandems [V, title] | Recycling only; no cost |
| Leccisi and Fthenakis 2020, 10.1088/2516-1083/ab7e84 | Critical review of perovskite LCAs [V, title] | Review, not harmonised |
| Chen et al. 2026, 10.1038/s41893-026-01844-5 | Nature Sustainability review: driving a green energy transition with halide perovskite solar cells [V, OpenAlex title] | Qualitative; no harmonisation |
| TEA studies (Song 2017, Chang 2017, Bhati 2025 and others) | Bottom-up manufacturing cost models | Each uses its own efficiency, prices, boundary and currency year. **No harmonised perovskite TEA was found** in OpenAlex, Semantic Scholar or arXiv [C, `ab_scan2.py`, 2026-10-25] |

The field is growing: OpenAlex finds 482 TEA records and 329 LCA records for perovskite PV, with 83 % (TEA) and 85 %
(LCA) published after 2019 [C, `ab_scan.py`, 2026-10-25]. So a harmonisation is due, and none exists for cost.

**Your contribution:** the first harmonised perovskite TEA, together with an updated LCA harmonisation that needs no
licensed database, the same drivers ranked for both cost and carbon, and (year 3) advice for labs based on what they
actually make.

### A4. Words you need

| Word | Meaning |
|---|---|
| TEA (techno-economic analysis) | Estimating what a product costs to make, from materials, energy, labour, equipment and overhead |
| Factory-gate cost | Cost to make the module, up to the moment it leaves the factory. No profit margin, shipping, installation, inverter or mounting. **Your cost metric** |
| LCOE (levelised cost of electricity) | Lifetime cost per kWh of a whole power system. **Not your metric**: it depends on many site and finance assumptions. You only take the module cost out of LCOE studies |
| LCA (life cycle assessment) | Counting environmental impacts over a product's life, from raw materials to disposal (ISO 14040 and 14044) |
| Functional unit | What the impacts are counted per: 1 cm2 of cell, 1 m2 of module, 1 W of power, or 1 kWh of electricity |
| System boundary | Which steps are inside the count. Cradle to gate: up to the factory gate. Cradle to grave: also use and disposal |
| GWP100 | Global warming potential over 100 years, in kg CO2 equivalent (kg CO2e) |
| CED, EPBT | Cumulative energy demand (MJ); energy payback time (years the module needs to produce the energy used to make it) |
| Inventory (LCI) | The list of materials and energy flows going in and out. Many studies reuse another study's inventory |
| Background database | Generic emission data for common materials (ecoinvent is the main licensed one; we do not have it) |
| Harmonisation | Recalculating published results with common assumptions, one assumption at a time, to see which ones caused the spread |
| Cell vs module efficiency | Lab cells are small and efficient; modules lose area to interconnects and borders, so module efficiency is lower. Always record which one a study used |
| Performance ratio (PR) | Real yearly output divided by the output at nameplate efficiency; includes heat, dust and inverter losses |
| T80 | Time until a module drops to 80 % of its starting efficiency; a common lifetime measure |
| PRISMA 2020 | Reporting guideline for systematic reviews: how to search, screen and report (10.1136/bmj.n71) |
| CPI | Consumer price index; used to convert old prices to 2025 dollars |

### A5. Formulas (with units)

**1. Price year.** Convert a cost from year y to 2025 US dollars:

`cost_USD2025 = cost_USDy x CPI_2025 / CPI_y`

Use the US CPI-U, series CUUR0000SA0, from the US Bureau of Labor Statistics. Its public API (version 1) works without
a key and returns monthly values [C, tested 2026-10-27]:
`https://api.bls.gov/publicAPI/v1/timeseries/data/CUUR0000SA0?startyear=2015&endyear=2025`. Take the annual average as the
mean of the 12 months (or the annual average in the BLS tables) and record which. For costs in other
currencies, first convert to USD at the year-y average exchange rate (World Bank indicator PA.NUS.FCRF, API
`https://api.worldbank.org/v2/country/<ISO3>/indicator/PA.NUS.FCRF?format=json` [C, tested 2026-10-27]), then apply CPI.
If a study does not state its cost year, use the publication year minus 1 and set the flag `cost_year_assumed`.

**2. Per m2 to per W.** At standard test conditions the sun gives 1,000 W per m2, so a module of efficiency η (as a
fraction) gives η x 1,000 W per m2:

`cost_USD_per_W = cost_USD_per_m2 / (η x 1000 W per m2)` and the same for `gwp_kgCO2e_per_W`.

Use module efficiency on the area the cost refers to (aperture or total area). Record which one.

**3. Common efficiency.** Per m2 values stay the same; per W values scale:

`value_per_W at η_common = value_per_W at η_study x η_study / η_common`

**4. Factory electricity.** If a study reports its electricity use E (kWh per m2) and its own price p or grid factor g:

`cost_per_m2_new = cost_per_m2 - E x p_study + E x p_common`

`gwp_per_m2_new = gwp_per_m2 - E x g_study + E x g_common`

If it does not report E, you cannot do this step for that study: set the flag `electricity_not_separable`.

**5. Carbon per kWh (lifetime curve).**

`gwp_g_per_kWh = 1000 x gwp_kg_per_m2 / (H x η x PR x L)`

with H = 1,700 kWh per m2 per year and PR = 0.75, as in Hsu 2012 [V], and lifetimes L = 5, 10, 20, 25 and 30 years.
Degradation is set to zero in year 2 and flagged [A]. Carbon per kWh is always shown as a curve against lifetime, never
as one number: at 5 years it is 5 times the 25-year value [C, from the formula].

**6. Spread.** After each harmonisation step, report n, median, interquartile range (IQR), minimum, maximum, and the
ratio P90 / P10 (less sensitive to one extreme study than max / min) [A, Havid confirms in the protocol].

### A6. Data and tools

| Source | What for | Licence | Status |
|---|---|---|---|
| OpenAlex API (`api.openalex.org`) | Main search | Metadata CC0 [A, check openalex.org terms before release] | Used for all scans; key optional in `.env` as `OPENALEX_API_KEY` |
| Semantic Scholar API | Second search source | Free API terms [A] | Anonymous requests often get error 429 [C, our scans]; record every attempt; retry later or ask for a free key |
| arXiv API | Preprints | arXiv metadata terms [A] | Few hits expected |
| Zotero | Your reference library | Free | Every reference you cite comes from Zotero |
| BLS CPI-U (series CUUR0000SA0) | Price year | US government data, public domain [A, confirm] | API tested [C] |
| World Bank PA.NUS.FCRF | Exchange rates | CC BY 4.0 [A, confirm] | API tested [C] |
| Ember yearly electricity data | Grid carbon intensity for step 4 | Not stated on Ember's pages; a third party lists CC BY 4.0 [A] | Havid confirms before release |
| WebPlotDigitizer | Reading values off figures | Free | Only when a number is in a figure and not in a table |
| Perovskite Database (Jacobsson et al. 2021, 10.1038/s41560-021-00941-3) | Year 3 field map | Not checked [A] | Havid gives you a read-only copy in year 3 |
| Python packages in your repo | pint, numpy, pandas, scipy, matplotlib, openpyxl, requests, python-dotenv, pytest, SALib | Open source | Never add packages yourself |

### A7. Folder and file layout

Create folders when you first need them. Names matter: Claude, Havid and the second checker look for these files.

```
y2a_perov_tea_lca/
  CLAUDE.md                     this plan
  README.md  SETUP.md
  docs/AI_USE_RULES.md  docs/READING_LIST.md
  paper_cards/<firstauthor><year>.md
  hand/                         G1 rebuilds and every first-time calculation
    g1_cost.xlsx  g1_cost.py
    g1_carbon.xlsx  g1_carbon.py
  protocol/
    PROTOCOL.md                 frozen by Havid at W9 (git tag protocol-v1)
    query.txt                   the exact search strings
  search/
    README.md                   one row per export: source, query, date, count, sha256
    raw/<YYYY-MM-DD>/           untouched exports (JSON or CSV)
    screening.csv               one row per record after removing duplicates
    second_check/               ta_sample_seed<seed>.csv, ta_checker.csv, kappa.txt
  extraction/
    studies.csv                 one row per included study
    values.csv                  one row per extracted number
    second_check/               ex_sample_seed<seed>.csv, checker files, agreement.csv
  src/                          your Python modules (units.py, harmonise.py, model.py)
  tests/                        test_*.py, run with `uv run pytest`
  results/
    prisma/                     prisma_counts.csv, prisma_flow.png
    harmonised/                 step0_raw.csv ... step6_per_kWh.csv, spread_by_step.csv
    sensitivity/                ranges.csv, morris_*.csv, sobol_*.csv
    figures/
    second_check/arbitration_log.csv
    gates/G1_REPORT.md ... G5_REPORT.md
  notes/predictions.md  notes/decision_log.md
  setup/
```

### A8. The extraction sheet

Two files, so every number keeps its own source.

**`extraction/studies.csv`** (one row per study):

| Column | Allowed values or format |
|---|---|
| `study_id` | first author + year + letter, for example `chang2017a` |
| `doi` | as on the publisher page |
| `study_type` | TEA, LCA, both |
| `device` | single junction, perovskite-silicon tandem, all-perovskite tandem, other |
| `architecture` | n-i-p, p-i-n, carbon-based, other, not stated |
| `deposition` | spin, blade, slot-die, inkjet, spray, vapour, mixed, not stated |
| `back_contact` | Au, Ag, Cu, Al, carbon, MoOx/Al, other, not stated |
| `tco` | ITO, FTO, other, none, not stated |
| `substrate` | glass, flexible, other |
| `encapsulation` | stated type, or not stated |
| `scale` | lab, pilot, factory, not stated |
| `production_volume_MW_per_yr` | number or blank |
| `factory_location` | country or not stated |
| `functional_unit_as_stated` | exactly as the paper says |
| `efficiency_type` | cell, module aperture, module total area, not stated |
| `boundary` | cradle-to-gate, cradle-to-grave, gate-to-gate, other |
| `cost_items_included` | list from: materials, utilities, labour, depreciation, overhead, margin, other |
| `lcia_method` | IPCC 2013 GWP100, IPCC 2021, ILCD 2011, ReCiPe, other |
| `background_database` | for example ecoinvent 3.8, or own data |
| `inventory_source` | `own`, or the study_id or DOI whose inventory was reused |
| `currency`, `cost_year` | as stated; blank if not stated |
| `flags` | list, for example cost_year_assumed, boundary_mixed, lab_scale_linear_scaleup |
| `extractor`, `date` | who and when: `student`, or `agent (model, prompt version)` |

**`extraction/values.csv`** (one row per number):

| Column | Meaning |
|---|---|
| `study_id` | links to studies.csv |
| `case` | the study's own scenario name, for example "Sequence A" |
| `quantity` | from a fixed list: module_cost, material_cost_<layer>, electricity_use, labour, depreciation, overhead, gwp_total, gwp_<component>, ced, epbt, efficiency, lifetime, electricity_price, grid_factor, irradiation, performance_ratio |
| `value`, `unit` | exactly as printed |
| `basis` | per cell, per cm2, per m2, per W, per kWh, per year |
| `source_loc` | Table 3, p. 6; Fig. 4b; SI Table S2 |
| `quote` | the verbatim sentence or table cell the value came from (required for agent rows) |
| `value_type` | reported, figure_read, computed_by_student, agent_extracted |
| `check_status` | agent_only, needs_human_check, student_checked, arbitrated |
| `formula` | only when computed_by_student |
| `note` | anything odd |

Freeze the column list and the quantity list with the protocol. Adding a column later is a deviation: write it down.

### A9. Week by week

Hours are a guide for a 5-hour week [A]. "Claude may" lists what Claude Code may help with that week. **From v1.1-A this
column is superseded by section 1:** the AI agent may run the search, screening and extraction steps under the gates
(section 1.8), and the student builds the agent, checks the outputs and runs the evaluation. Screening (W11 to W13) and
extraction (W18 to W25) therefore include building and evaluating the agent for that step.

| Week | Read (from `docs/READING_LIST.md`) | Do | Files you produce | Claude may |
|---|---|---|---|---|
| W1 | Keshav 2007 (read); Guinee 2010 and Chen 2026 (skim) | Run setup (SETUP.md); 3 paper cards | `setup/reports/...`; 3 cards | Explain setup errors; explain TEA, LCA, functional unit |
| W2 | Hsu 2012 and Maranghi 2019 (deep) | Cards: list each harmonisation step and parameter they used. Toy exercise in a sheet: one per m2 cost at three efficiencies, converted to per W | 2 cards; `hand/toy_units.xlsx` | Explain harmonisation; check your toy sheet |
| W3 | Leccisi 2020 (read); Leccisi 2021 (deep) | Cards; list what Leccisi 2021 reports per m2, per W and per kWh, and where | 2 cards | Explain CED, EPBT, EROI, contribution analysis |
| W4 | Song 2017 (deep); Smith 2021 NREL benchmark (skim) | Card; sketch the cost model of Song 2017 on paper: which cost items, which units | 2 cards | Explain depreciation, overhead, throughput |
| W5 | PRISMA 2020 and Chang 2017 (read) | Agree the G1 cost target with Havid. Start `hand/g1_cost.xlsx`: every input in its own cell with table or page. Prediction first | sheet started | Explain how to read a cost table; not read it for you |
| W6 | De Bastiani 2022 and Urbina 2019 (read) | Finish the cost sheet; start `hand/g1_carbon.xlsx` from the contribution table of Leccisi 2021 | 2 sheets | Review your sheet structure |
| W7 | Weyand 2023 and Principe 2025 (read) | Python versions `hand/g1_cost.py`, `hand/g1_carbon.py`; tests that Python equals the sheets. Draft protocol sections 1 to 3 | 2 scripts; `tests/test_g1.py` | Explain openpyxl and pytest; review your code |
| **W8** | Bhati 2024 and Bhati 2025 (read) | **G1.** `results/gates/G1_REPORT.md`: target, your value, difference in %, reasons for any gap. Protocol draft complete | G1 report; `protocol/PROTOCOL.md` draft | Ask you questions about the gap |
| W9 | Arvidsson 2017 and Herman 2017 (SALib) | Havid reviews the protocol; fix; **Havid freezes it** (tag `protocol-v1`). A test run of the query only to check it returns records; no screening yet | frozen protocol | Explain any protocol section |
| W10 | Saltelli 2009, Tian 2021, Kipyator 2024 (skim) | Run the frozen search in all sources; save raw exports; remove duplicates (DOI, then title and year); build `search/screening.csv`. Draw the seeded 10 % screening sample for the PhD student and commit it before you screen | raw exports; screening sheet; sample file | Explain deduplication logic; review your script |
| W11 to W13 | none new | Title and abstract screening, about 1 minute per record [A], with one reason code per exclusion | screening sheet filled | Explain a rule when you are unsure; never decide |
| W14 | Cohen 1960 (skim) | Compute kappa against the PhD student's sample; send disagreements to Havid; arbitration log. Start finding full texts (library, open access); record "not obtainable" | `kappa.txt`; arbitration log | Review your kappa function and its test |
| W15 to W16 | Reviews you included, for their reference lists | Full-text eligibility check with reason codes. Backward snowballing from included reviews, as the protocol says | screening sheet; PRISMA counts | Explain PRISMA counts |
| **W17** | none new | **G2.** PRISMA flow diagram, kappa, final included list. Havid decides the extraction scope if more than about 50 studies passed (section A13) | `results/prisma/`; G2 report | Review the flow diagram for count errors |
| W18 to W21 | Each included study | Extraction, about 45 to 90 minutes per study [A]. Values file first, then study fields | `extraction/*.csv` | Explain a confusing table layout in general terms; never type values |
| W22 | none new | Draw the seeded 10 % of included studies (6 to 12 papers) for double extraction; commit before the PhD student starts | sample file | Review the sampling script |
| W23 to W25 | Each included study | Finish extraction; compute per-field agreement; arbitration | agreement file | Review your agreement script |
| **W26** | none new | **G3.** Extraction complete; agreement per field reported; arbitration done | G3 report | Check the report for missing items |
| W27 | none new | Harmonisation step 1: currency, price year, per W | `step1_*.csv`; first waterfall bar | Review the CPI and currency code |
| W28 | none new | Step 2: boundary | `step2_*.csv` | Explain boundary edge cases |
| W29 | none new | Step 3: common efficiency | `step3_*.csv` | Review |
| W30 | none new | Step 4: factory electricity (two grid cases) | `step4_*.csv` | Review |
| W31 | none new | Step 5: scale flags. Test SALib on the Ishigami function (section 4.3) | `step5_*.csv`; Ishigami check | Explain Sobol output |
| W32 | none new | Step 6: per kWh lifetime curve (LCA only) | `step6_per_kWh.csv`; curve figure | Review |
| **W33** | none new | **G4.** Waterfall charts for TEA and LCA; spread table before and after | G4 report; figures | Comment on figure clarity |
| W34 | none new | Build the cost and carbon model from harmonised components (section A12); `ranges.csv` with a source per bound | `src/model.py`; `ranges.csv` | Review the model code against your sheet |
| W35 | none new | Morris screening; drop inputs that do nothing | `morris_*.csv` | Explain mu_star |
| W36 | none new | Sobol with N and 2N; convergence check; per scenario (gold vs carbon, ITO vs FTO, spin vs slot-die) | `sobol_*.csv`; ST bar charts | Explain confidence intervals |
| W37 | none new | Poster draft (you write it); paper-1 outline | poster draft | Comment on clarity after you wrote it |
| **W38** | none new | **G5.** Poster, outline, and `uv run python src/rebuild_all.py` rebuilds every result and figure from the raw files | G5 report | Review the rebuild script |

### A10. Gates and pass rules

| Gate | Pass when | If not passed |
|---|---|---|
| G1 (W8) | Both rebuilds within 5 % of the published number, or a written, specific reason (missing input, unit error in the paper, unclear boundary) that Havid accepts | One more week, or switch the cost target to Chang 2017 |
| G2 (W17) | PRISMA flow with counts at every stage; kappa reported; arbitration complete; the included list is frozen | Havid decides: more screening time, or a tighter date range (scope cut 2) |
| G3 (W26) | Every included study extracted with a source for every value; per-field agreement reported | Scope cut 3 (seeded random 40 studies) |
| G4 (W33) | Waterfall charts for TEA and LCA; spread table for every step; flags counted | Drop the per-kWh curve (scope cut 1) |
| G5 (W38) | Sensitivity ranking with convergence check; poster; outline; one-command rebuild | Poster with the G4 results only |

**G1 targets.** Cost: one headline module cost in Song et al. 2017 (10.1039/c7ee00757d), agreed with Havid in W5.
Carbon: Leccisi and Fthenakis 2021 (10.1002/pip.3442), rebuilt from its own contribution table. If Song 2017 does not
publish enough inputs, use Chang et al. 2017 (10.1002/pip.2871) instead: an open copy is on UNSWorks, Table 5 lists the factory
assumptions, Tables 6 to 8 list the equipment, throughput, staff and material inputs with their uncertainty ranges,
Table 9 gives the material cost per m2, and the supporting information lists every material item with its usage and
unit cost [V, UNSWorks PDF]. Its headline is 107 USD per m2 (range 87 to 140) for the combined process sequence [V, abstract].

### A11. The protocol (write it before you screen)

`protocol/PROTOCOL.md` has these sections. Havid freezes it in W9; after that, every change is a dated deviation with
Havid's approval.

1. **Question** (section A1, in your own words).
2. **Sources and dates:** OpenAlex (main), Semantic Scholar, arXiv, plus backward snowballing from the included reviews
   (Leccisi 2020, Chen 2026, Maranghi 2019 Table 1). The search date is recorded.
3. **Query:** the exact strings in `protocol/query.txt`. Start from the strings used in Havid's scan
   (`tools/ab_scan.py`, run against OpenAlex `title_and_abstract.search`):
   - PV terms: `(photovoltaic OR photovoltaics OR "solar cell" OR "solar cells" OR "solar module" OR "solar modules")`
   - TEA terms: `("techno-economic" OR technoeconomic OR "cost analysis" OR "manufacturing cost" OR "cost model" OR "levelized cost" OR "levelised cost" OR "cost assessment" OR "cost of electricity")`
   - LCA terms: `("life cycle assessment" OR "life-cycle assessment" OR "life cycle analysis" OR "carbon footprint" OR "energy payback" OR "environmental impact assessment")`
   - TEA query: `perovskite AND <PV terms> AND <TEA terms>`; LCA query: `perovskite AND <PV terms> AND <LCA terms>`.
   On 2026-10-25 these gave 482 and 329 records, 811 before removing duplicates [C]. Counts will be higher on your
   search date.
4. **Inclusion:** perovskite-based PV (single junction or tandem); the study reports its own quantitative manufacturing
   cost or its own LCA result (GWP, CED or EPBT) with a unit; primary study (own model or own inventory, or a clearly
   stated reused inventory).
5. **Exclusion reason codes:** E1 not perovskite PV; E2 no own quantitative cost or LCA result; E3 review or
   perspective (kept for snowballing); E4 system cost or LCOE only, with no module cost or module inventory; E5 same
   data published twice (keep the fuller one); E6 full text not obtainable; E7 not in English (Havid decides);
   E8 abstract only, no numbers.
6. **Screening process:** title and abstract, then full text; the seeded 10 % double screen (section 3.9); kappa pass
   level set by Havid here.
7. **Extraction fields:** section A8, frozen.
8. **Harmonisation steps:** section A12, in that order; the common values (efficiency, electricity price, grid cases,
   lifetimes) are fixed here with their sources.
9. **Quality flags:** the flag list in A8 and A12.
10. **Analysis:** spread measures (A5 item 6), waterfall, model, Morris, Sobol.
11. **Deviations:** empty at freeze; dated entries afterwards.

### A12. Harmonisation steps in detail

Do one step at a time. After each step, save the whole table as a new file and add one bar to the waterfall chart.

| Step | TEA (factory-gate USD per W) | LCA (kg CO2e) | If the study does not report what you need |
|---|---|---|---|
| 1. Currency and unit | Convert to 2025 USD (CPI-U), then to per W at the stated module efficiency | Per m2 to per W at the stated efficiency | No cost year: publication year minus 1, flag `cost_year_assumed`. No efficiency: keep per m2 in a side table, flag `no_efficiency` |
| 2. Boundary | Factory gate: materials, utilities, labour, equipment depreciation, overhead. Remove margin, shipping, installation and balance of system | Cradle to gate; use phase and end of life shown separately | Not separable: flag `boundary_mixed`; the row stays in a sensitivity set, not in the main set |
| 3. Efficiency | Re-scale to one common module efficiency (fixed in the protocol, with its source) | Same | Covered by step 1 flags |
| 4. Factory electricity | One common electricity price | One common grid factor, two cases: a China grid and a low-carbon grid (Ember yearly carbon intensity) | No electricity use reported: flag `electricity_not_separable`; the step is skipped for that study |
| 5. Scale | Flag lab, pilot or factory inputs; where a study gives costs at several volumes, take the common volume | Flag lab inventories scaled up linearly (see Weyand 2023, 10.1021/acssuschemeng.3c03019) | Scale not stated: flag `scale_not_stated` |
| 6. Per kWh (LCA only) | Not used: the factory gate is the metric | Formula A5 item 5, lifetimes 5 to 30 years: a curve | No per-m2 or per-W value: cannot do this step |

Count every flag in a table for the paper. A study can drop out of a step but must never silently disappear: the waterfall
shows n for every bar.

### A13. Scope decision at G2

If more than about 50 studies pass full text, extraction of everything at 45 to 90 minutes per study will not fit
[A]. Havid chooses one option at G2, and the choice goes into the protocol deviations:

1. All studies, with fewer fields.
2. A seeded random 40 studies (scope cut 3).
3. All TEA studies plus a seeded random sample of LCA studies.

The planning estimate is 60 to 120 primary studies with their own numbers [A]; the real count comes from G2.

### A14. The model, Monte Carlo and Sobol

Build the model from harmonised components, so each input is something a lab can change.

- **Cost per W** = (glass and TCO + other layers + back contact + encapsulation + electricity + labour + depreciation +
  overhead, all in USD per m2) / (η x 1000 W per m2).
- **Carbon per W** = (sum of component GWP in kg CO2e per m2, with electricity = E x g) / (η x 1000 W per m2).
- **Carbon per kWh** = formula A5 item 5, with lifetime L as an input.

Map each study's own cost or contribution categories to these components in `results/harmonised/component_map.csv`,
one row per study category. Studies break costs down differently; where a category cannot be mapped, keep it as
"other" and count it.

Input ranges: for each component, the spread across harmonised studies (P10 to P90 [A, Havid confirms]) recorded in
`results/sensitivity/ranges.csv`. Efficiency range from the included studies. Run the analysis per scenario for the
discrete choices: gold vs carbon back contact, ITO vs FTO, spin vs slot-die with solvent recovery.

What the numbers will likely say [A, to be tested, not assumed]: per W at the factory gate, efficiency, process
electricity, glass and TCO, and gold should matter most, and lifetime does not enter at all. Per kWh, lifetime matters
as much as efficiency. If your results say otherwise, that is a finding.

### A15. Checks you run yourself

1. Units: every column has a unit; a pint conversion test for per m2 to per W.
2. Spreadsheet equals Python for every new calculation (section 3.5).
3. Re-derive: for every study where you can, recompute its own headline from its own inputs. If you cannot match it,
   flag the study.
4. Inventory lineage: count how many LCAs reuse the same inventory (`inventory_source`). Report results with each
   independent inventory counted once, and with all studies.
5. Outliers: any value more than 10 times the median at a step [A]: re-read the source before keeping it.
6. Silicon sense check: compare your harmonised perovskite cost with the silicon module benchmark in Smith et al. 2021
   (10.2172/1829459), after the same price-year conversion. Explain any large gap.
7. Rebuild: delete `results/` (keep a copy) and run the rebuild script. Every file must come back identical.

### A16. Poster and paper 1

Poster panels: question; PRISMA flow; waterfall (TEA and LCA side by side); Sobol bars; carbon per kWh against lifetime;
limits; data availability; AI disclosure.

Paper-1 outline: introduction (the spread problem; the 2012 silicon harmonisation; perovskite LCA harmonisations to
date; no TEA harmonisation); methods (protocol, search, screening with agreement, extraction with agreement,
harmonisation steps, model, sensitivity); results (spread by step, drivers, lifetime curve); discussion (what drives cost
and carbon; what labs and factories can change); limitations (no background database; reused inventories; scale flags);
data availability (the extraction sheet, released openly if Havid agrees); AI disclosure.

### A17. Year 3 and FYP

**Year 3: the field map.** Apply the harmonised factors to the device stacks labs actually report, using the Perovskite
Database (49,764 device records with stack and efficiency [C, `ab_db_stats.py`]). The field is lab-scale: 92.4 % of
absorbers are spin-coated, 2.2 % use scalable wet coating and 2.8 % are evaporated; 46.5 % use gold back contacts and
5.3 % carbon; 3.9 % of cells are 1 cm2 or larger [C]. Caveat: the database covers about half of the 2013 to 2019 papers
but only 3 to 16 % of 2020 to 2026 papers [C, `ab_db_years.py`], so the map is a snapshot of that period.

Year 3 needs per-material emission factors. With no ecoinvent licence, use for each factor the first available of:
(1) a free database (USLCI via the Federal LCA Commons, or free openLCA Nexus datasets); (2) a peer-reviewed value with
DOI (solvents: 10.1038/s41893-020-00645-8); (3) a proxy chemical, flagged; (4) a stoichiometric estimate, flagged. One
row per factor: value, unit, source, year, region, quality flag. The factor table itself is publishable as open data.

Likely advice for experimental teams, to be ranked by your numbers [A]: replace gold with carbon; move from spin coating
to slot-die with solvent recovery; make cells of 1 cm2 or more; report minimodule T80 lifetimes; use low-temperature
steps. FYP options are chosen with Havid in year 3.

### A18. Risks and scope-cut ladder

| Risk | Sign | Response |
|---|---|---|
| Too many studies | More than about 50 pass full text | Section A13 |
| Paywalled papers | Many E6 exclusions | Library request; ask the authors; count E6 in the PRISMA flow |
| Studies do not report what a step needs | Many flags at steps 3 and 4 | That is a finding: report which reporting gaps block harmonisation |
| Behind schedule | Two weeks late | Tell Havid; use the ladder |

Scope-cut ladder (each rung still gives a poster): (1) drop the per-kWh curve and keep per W; (2) restrict to studies
from 2019 on; (3) extract a seeded random 40 primary studies instead of all.

### A19. Common mistakes

1. Using cell efficiency for a module cost.
2. Scaling a 1 cm2 lab inventory to 1 m2 without a flag (Maranghi 2019 used 1 cm2; Principe 2025 used 2.88 cm2).
3. Counting two papers that share one inventory as two independent results.
4. Taking an LCOE as a module cost.
5. Mixing price years or currencies.
6. Mixing cradle-to-gate and cradle-to-grave values in one chart.
7. Reading values off a log-scale figure by eye.
8. Giving carbon per kWh without the lifetime.
9. Choosing sensitivity ranges by feel instead of from the harmonised spread.
10. Changing the protocol after seeing the data without writing a deviation.

---

## Part B. Floating PV on hydropower reservoirs worldwide, sized to the existing grid connection (Student B)

### B1. The question

Every hydropower plant already has a grid connection: a substation, a transformer and a line built for the plant's
turbines. Floating PV (FPV) on the reservoir can share that connection. Plant by plant, worldwide: how much FPV can each
existing connection carry, how much of the FPV energy actually fits through it hour by hour alongside the hydro output,
and which plants and countries gain most?

### B2. Why it matters

Building a new grid connection is slow and expensive; sharing an existing one is the main economic case for pairing FPV
with hydropower. A real example: EGAT's Sirindhorn dam in Thailand has 45 MW of FPV on a 36 MW hydro plant, using the
plant's existing transmission line [V, EGAT slides, IRED 2022 conference, p. 11:
`https://research.csiro.au/ired2022/wp-content/uploads/sites/477/2022/11/EGAT-Hydro-floating-solar-IRED-Conference.pdf`].

Published worldwide numbers count how much FPV fits on the water, not through the connection. A first screen on open data
says the difference is large: limiting FPV by the connection instead of the water area gives about 6.75 times less
capacity, and it changes which countries matter (section B10) [C, pre-cleaning].

### B3. What is already done, and the gap

| Study | What it did | What it leaves open |
|---|---|---|
| Farfan and Breyer 2018, 10.1016/j.egypro.2018.11.038 | Hydro reservoirs of about 265,700 km2 could host 4,400 GW of FPV at 25 % cover, about 6,270 TWh a year; the "virtual battery" idea [V, abstract] | Area-based; the virtual battery is described, not modelled plant by plant |
| Lee et al. 2020, 10.1016/j.renene.2020.08.080 | Global FPV-hydro hybrid potential 3.0 to 7.6 TW (4,251 to 10,616 TWh a year) [V, earlier check, see pair analysis] | Says the operational benefits "could be quantified in future modeling" |
| Jin et al. 2023, 10.1038/s41893-023-01089-6 | 114,555 reservoirs at 30 % cover: 9,434 TWh a year, plus water savings [V, earlier check] | All reservoirs; no grid limit |
| Woolway et al. 2024, 10.1038/s44221-024-00251-4 | Over 1 million water bodies, 14,906 TWh; 10 % cover [V, abstract] | Lakes, not hydro operation |
| Almeida et al. 2024, 10.1038/s41893-024-01384-w | FPV to offset the greenhouse gas footprint of hydro plants [V, title] | Carbon only; no grid analysis |
| Gonzalez Sanchez et al. 2021 (Africa), 10.1016/j.renene.2021.01.041 | 146 African reservoirs, four cases; one case sizes FPV to the hydro capacity: under 1 % cover, installed capacity doubles and output grows 58 %, an extra 46.04 TWh a year [V, abstract] | One continent; yearly energy only; no hourly check of the shared connection |
| Kakoulaki et al. 2022 (EU), 10.1016/j.rser.2022.112989 | 337 EU reservoirs; FPV equal to the hydro capacity gives 42.31 TWh on 2.3 % of the area [V, abstract] | One region; yearly energy |
| Barbon et al. 2024 (Spain), 10.3390/electronics13050832 | 25 pumped-hydro plants; uses the assigned grid connection capacity as a criterion [V, abstract] | One country |
| Shah et al. 2026 (ERL), 10.1088/1748-9326/ae7b62 | Monthly plant-level hydro generation worldwide on GloHydroRes; droughts cut global hydro by about 11 % (1982 to 2022) [V, abstract] | Hydro only. This is the base for your year-3 drought work |

**Honest novelty.** Sizing FPV to the hydro capacity is not new: Africa 2021 and EU 2022 did it, for one region each,
with yearly totals. What is new [A, after searching OpenAlex, Semantic Scholar and arXiv, 2026-10-25 and 2026-10-26]:
(1) worldwide and plant by plant, on a cleaned open dataset; (2) an hourly check of whether the FPV energy and the hydro
energy both fit through the shared connection; (3) the change in country rankings; (4) in year 3, drought years.
OpenAlex finds 423 papers on FPV with hydropower, and the count for 2024 and 2025 together is 2.7 times the count for
2020 and 2021 together [C, `ab_scan.py`]. Re-run your own search at W1 and again before you write: a new paper may appear.

### B4. Words you need

| Word | Meaning |
|---|---|
| Irradiance, irradiation | Irradiance is power from the sun per area (W per m2). Irradiation is energy over time (kWh per m2 per year) |
| kWp, MWp | Peak power of PV modules at standard test conditions (DC side) |
| Specific yield | kWh produced per kWp installed in a year (kWh per kWp); 1,649 at Lake Kariba in 2020 with the setup-check settings [C, `check_setup.py`] |
| Capacity factor (CF) | Energy produced divided by (capacity x hours). A 100 MW plant making 438 GWh in a year has CF = 438,000 / (100 x 8,760) = 0.50 |
| Storage plant (STO) | Hydro plant with a reservoir that can hold water back and release it later. ROR = run-of-river (little storage); PS = pumped storage |
| Grid connection capacity C | The most power the plant can send to the grid at any moment (MW). In year 2 you assume C = the hydro plant's nameplate capacity [A] |
| Clipping | PV power above C that cannot be sent at that hour |
| Curtailment | PV energy you choose not to send so that the hydro plant can still deliver its water's energy |
| Headroom | C minus the power already being sent at that hour |
| Cover fraction | Share of the reservoir area covered by FPV |
| Power density | FPV peak power per km2 of covered water (MWp per km2) |
| Ratio r | FPV peak power (MWp) divided by C (MW) |
| SARAH3, ERA5 | Two radiation databases inside PVGIS; SARAH3 is satellite-based with regional coverage, ERA5 is a global reanalysis |

### B5. Formulas (with units)

**1. Area limit.** `P_area_MWp = A_km2 x f_cover x d_MWp_per_km2` (screening values f = 0.10, d = 100 [A]).

**2. Connection limit.** `P_conn_MWp = r x C_MW` (r = 0.5 and 1.0 in the first screen [A]).

For comparison, the Africa 2021 dataset sizes case 4 at 1.2375 MWp of FPV per MW of hydro capacity for every reservoir
(a DC to AC ratio), with a power density of 0.1 kWp per m2, which is 100 MWp per km2 [C, `tools/plan_numbers.py` on the
figshare file]. Your G1 rebuild should find the same two values. Note that r = 1.0 in this plan means 1 MWp per MW, so
it is smaller than the Africa case 4.

**3. FPV that fits.** `P_fit_MWp = min(P_area_MWp, P_conn_MWp)`; record which limit binds.

**4. Cover needed for the connection limit.** `f_needed = r x C_MW / (A_km2 x d_MWp_per_km2)`.

**5. Yearly FPV energy.** `E_pv_MWh = P_fit_MWp x Y_kWh_per_kWp` (MWp x kWh per kWp = MWh).

**6. Hydro yearly energy (year 2).** `E_hydro_MWh = CF_country x C_MW x 8760 h`, where CF_country is the country hydro
capacity factor from Ember: `CF = generation_TWh x 10^6 / (capacity_GW x 1000 x 8760)` [A: one country value for every
plant; the year-3 drought work replaces it].

**7. Hourly fit (base case, one day at a time) [A, Havid confirms the rules at W27].** For each hour t of day d:

- PV power at the connection: `pv_t = P_fit_MWp x p_t / 1000`, where p_t is the PVGIS power for 1 kWp (W).
- Clipping: `clip_t = max(0, pv_t - C)`; sent PV so far `pv_sent_t = pv_t - clip_t`.
- Hydro must deliver its daily energy `E_d = E_hydro_MWh / 365` (MWh) within headroom: hydro power `h_t` between
  `h_min = m x C` (minimum flow, m = 0.05 [A]) and `C - pv_sent_t`.
- If `sum over t of (C - pv_sent_t) >= E_d`, all hydro energy fits and no PV is curtailed. If not, curtail PV by
  `E_d - sum over t of (C - pv_sent_t)` MWh that day, so the hydro plant keeps its water's energy (the hydro has priority
  [A]).
- If `h_min` is above the headroom in some hour, curtail PV in that hour to keep the minimum flow.

Outputs per plant: FPV energy sent (MWh per year), energy that cannot fit = (clipped + curtailed) / produced (%),
connection use = (hydro + PV sent) / (C x 8760) (%).

Do one day of 24 hours by hand in `hand/day_model.xlsx` before you write any code.

### B6. Data and tools

| Source | What for | Licence | Notes |
|---|---|---|---|
| GloHydroRes v1, Zenodo record 14526360 (`https://zenodo.org/records/14526360`); paper Shah et al. 2025, 10.1038/s41597-025-04975-0 | Plants, capacity, type, location, reservoir area, volume, depth, head | CC BY 4.0 [V, Zenodo page] | Download in a browser (Zenodo blocks some scripts). File `GloHydroRes_vs1.csv` and its README; record the sha256. Havid's copy: `49e79c93cbae08145c9a5f19c81ef933fa130d0bcaba53e8f5d2aefadacb18ca` |
| Africa 2021 per-reservoir dataset, figshare, 10.6084/m9.figshare.21923394.v1, file `fpv_africa_forpub.xlsx` (`https://ndownloader.figshare.com/files/38892183`) | G1 rebuild; sheet `FPVAfricaGonzalezetall`, header on row 2, plus a `README` sheet | CC BY 4.0 [V, figshare API, 2026-10-27] | 148 rows, 146 unique reservoir IDs (Kariba has extra north and south rows) [C] |
| PVGIS 5.3 API, endpoint `https://re.jrc.ec.europa.eu/api/v5_3/seriescalc` | Hourly PV power for 1 kWp at each plant | European Commission JRC; reuse terms not yet checked [A] | Free, no key; about 2 to 3 s per call [C, our probes]; check the stated rate limit in the PVGIS user manual |
| Ember yearly electricity data (`https://ember-energy.org/data/yearly-electricity-data/`) and monthly data (`https://ember-energy.org/data/monthly-electricity-data/`) | Country hydro generation and capacity; hydro CF; country totals check | Not stated on the pages we read; a third party lists CC BY 4.0 [A] | Havid confirms before publication. Monthly data cover fewer countries (for example Ecuador and Brazil from 2019; Zambia and Zimbabwe yearly only, from 2015) [C, our download] |
| OpenAlex, Semantic Scholar, arXiv | Literature search | As for Part A | Same rules |
| Python packages in your repo | pvlib, pandas, numpy, scipy, matplotlib, openpyxl, requests, pint, python-dotenv, pytest, SALib | Open source | Never add packages yourself |

Save every PVGIS reply unchanged as `data/pvgis/<plant_id>_<database>_<year>.json` and add one line per batch to
`data/README.md`. Never call the API again for a plant you already have: read the saved file.

**The PVGIS call used by your setup check** (Lake Kariba, 2020):

```
https://re.jrc.ec.europa.eu/api/v5_3/seriescalc?lat=-16.52&lon=28.76&startyear=2020&endyear=2020
    &pvcalculation=1&peakpower=1&loss=14&raddatabase=PVGIS-SARAH3&outputformat=json
```

It gives 1,649 kWh per kWp for 2020 [C, `check_setup.py`, 2026-10-26]. The call sets no tilt or azimuth, so PVGIS uses
its defaults; the `inputs` block of the reply states what it used. Write that down, and fix one tilt for all plants in
your method note (FPV is usually mounted at a low tilt [A, check Haas 2020 or a design guide]). Where SARAH3 does not
cover a plant, PVGIS returns an error; then use `PVGIS-ERA5` and record the database per plant. Compare both databases
for 10 plants where both exist, and report the difference.

### B7. Folder and file layout

```
y2b_fpv_hydro/
  CLAUDE.md                       this plan
  README.md  SETUP.md
  docs/AI_USE_RULES.md  docs/READING_LIST.md
  docs/METHOD_NOTE.md             your method rules; Havid approves (W12 cleaning rules, W27 hourly rules)
  paper_cards/<firstauthor><year>.md
  hand/
    units_toy.xlsx                W2 exercise
    g1_africa.xlsx  g1_africa.py  G1 rebuild
    day_model.xlsx                one day by hand (W27)
  data/
    README.md                     one row per downloaded file
    GloHydroRes_vs1.csv  GloHydroRes_README.txt
    fpv_africa_forpub.xlsx
    ember/                        yearly and monthly CSV exports
    pvgis/<plant_id>_<database>_<year>.json
  src/                            clean.py, screen.py, pvgis_fetch.py, hourly.py, sens.py
  tests/                          test_*.py, run with `uv run pytest`
  results/
    clean/                        plants_clean.csv, reservoir_groups.csv, cleaning_log.csv, ember_check.csv
    screen/                       screen_by_plant.csv, screen_by_country.csv, ranks.csv
    hourly/                       sample_seed<seed>.csv, hourly_by_plant.csv
    sensitivity/                  ranges.csv, morris_*.csv, sobol_*.csv
    figures/
    second_check/                 sample files, checker files, agreement.csv, arbitration_log.csv
    gates/G1_REPORT.md ... G5_REPORT.md
  notes/predictions.md  notes/decision_log.md
  setup/
```

### B8. Week by week

| Week | Read (from `docs/READING_LIST.md`) | Do | Files you produce | Claude may |
|---|---|---|---|---|
| W1 | Keshav 2007 (read); PVEducation sunlight chapter (skim); Farfan 2018 (read) | Setup and setup check; 2 paper cards | `setup/reports/`; cards | Explain setup errors; explain irradiance, kWp, CF |
| W2 | Lee 2020 (deep); Jin 2023 (read) | Cards; toy sheet: a 100 MWp FPV at 1,600 kWh per kWp, its yearly MWh and CF; a 500 MW hydro plant at CF 0.45 | `hand/units_toy.xlsx` | Check your units |
| W3 | Africa 2021 (deep); pvlib 2023 (skim); PVGIS page (read) | Card; download the Africa dataset; read its `README` sheet; write down how each case sizes the FPV | `data/README.md` row | Explain the case definitions in the paper |
| W4 | Shah 2025 GloHydroRes (deep); Ember yearly (skim) | Card; download GloHydroRes; list every column with unit and meaning; compute the hydro CF of five countries by hand from Ember | column list; CF sheet | Explain the dataset paper; not compute CFs |
| W5 | Kakoulaki 2022 and Barbon 2024 (read) | G1 part 1: in `hand/g1_africa.xlsx`, rebuild the case-sized FPV capacity, area and yearly energy for Kariba, Cahora Bassa and Akosombo from the dataset's own inputs. Prediction first | sheet | Review the sheet structure |
| W6 | Haas 2020 (read); Ilgen 2023 (skim) | G1 part 2: call PVGIS for the same three reservoirs; replace their yield with yours; explain any difference (database, year, losses, tilt) | 3 saved PVGIS files; sheet | Explain the PVGIS reply fields |
| W7 | Jurasz 2019 and Campos 2021 (read) | `hand/g1_africa.py` and `tests/test_g1.py` (Python equals sheet) | script; test | Explain openpyxl and pytest |
| **W8** | Lima 2025 and Almeida 2024 (read or skim) | **G1 report** | G1 report | Ask you questions about any gap |
| W9 | Woolway 2024 (skim); Herman 2017 SALib (read) | Data profile: counts by plant type and country; missing values per column; plot capacity and area distributions | `results/clean/profile.md` | Explain pandas profiling |
| W10 | Saltelli 2009 (skim) | Find shared reservoirs (same `res_attr_source` and `res_attr_id`); list them; check Kariba by hand | `reservoir_groups.csv` draft | Review your grouping code |
| W11 | none new | Find duplicates and sentinel values; draft cleaning rules (section B9) in `docs/METHOD_NOTE.md` | draft rules | Explain an edge case |
| W12 | none new | Havid approves the cleaning rules (freeze, tag `clean-rules-v1`). Draw the seeded 10 % sample of reservoir groups and flagged rows for the PhD student; commit before cleaning | frozen rules; sample file | Review the sampling script |
| W13 to W15 | none new | Apply the rules in `src/clean.py`; cleaning log with one row per decision; Ember country totals check | `plants_clean.csv`; `cleaning_log.csv`; `ember_check.csv` | Review code; never decide a merge |
| W16 | none new | Second-check agreement; arbitration by Havid | `agreement.csv`; arbitration log | Review your agreement script |
| **W17** | none new | **G2 report**: counts before and after cleaning, what changed and why | G2 report | Check the report for missing items |
| W18 to W19 | none new | Area limit and connection limit for every cleaned storage plant (formulas 1 to 4); which limit binds | `screen_by_plant.csv` | Review |
| W20 to W21 | none new | Country totals and ranks for both limits; rank change chart; Spearman correlation | `screen_by_country.csv`; `ranks.csv` | Explain Spearman |
| W22 to W23 | none new | Repeat the screen for r = 0.5, 1.0, 1.5 and cover 5, 10, 20 %; latitude bands | screen variants | Review |
| W24 to W25 | none new | Compare your area-limited world total with Lee 2020 and Jin 2023 after matching their cover and density; explain the gap | comparison table | Explain how their methods differ |
| **W26** | none new | **G3 report**: screen results, rankings, comparison | G3 report | Check the report |
| W27 | none new | Hourly rules in the method note; one day by hand; Havid approves | `hand/day_model.xlsx` | Explain the daily-budget logic |
| W28 | none new | `src/hourly.py`; test that Python equals the day sheet; draw the seeded sample of about 100 plants (25 per latitude band [A]) | code; test; sample file | Review code |
| W29 to W30 | none new | PVGIS calls for the sample (saved files); SARAH3 vs ERA5 comparison on 10 plants | `data/pvgis/` | Explain API errors |
| W31 to W32 | none new | Hourly fit for every sample plant at r = 0.5, 1.0, 1.5; energy that cannot fit; connection use | `hourly_by_plant.csv`; figures | Review |
| **W33** | none new | **G4 report** | G4 report | Comment on figure clarity |
| W34 | none new | `ranges.csv` with a source for each bound; Ishigami check of SALib (section 4.3) | ranges; check | Explain Sobol |
| W35 | none new | Morris screening on the world connection-fit GW and on energy that cannot fit | `morris_*.csv` | Explain mu_star |
| W36 | none new | Sobol with N and 2N; convergence check | `sobol_*.csv`; charts | Explain confidence intervals |
| W37 | none new | Poster draft (you write it); paper-1 outline | poster draft | Comment after you wrote it |
| **W38** | none new | **G5**: one command `uv run python src/rebuild_all.py` rebuilds every result from the raw files | G5 report | Review the rebuild script |

### B9. Cleaning rules (draft; you finish them, Havid freezes them at W12)

| Rule | What | Why |
|---|---|---|
| R1 | Main analysis uses storage plants (`plant_type = STO`) only. Pumped storage (PS), run-of-river (ROR) and unknown type (NA) are counted and kept out of the main set; PS can be a sensitivity case | Only storage plants can shift their water around the solar hours |
| R2 | Reservoir area must be above 0. Empty values and the code -99 are "no area"; the plant is counted and kept out | 366 storage plants have no area and 1 has -99 [C, `plan_numbers.py`] |
| R3 | Capacity must be above 0 | Zero or missing capacity gives no connection |
| R4 | Plants that share a reservoir (same `res_attr_source` and `res_attr_id`) form one group: area counted once; group connection = sum of the plants' capacities [A, alternative: split the area by capacity share] | 95 reservoirs are shared by 198 plants; about 10 % of the summed area is double counted [C, `deck_figs.py`]. Lake Kariba appears 4 times, 5,276.89 km2 each [C] |
| R5 | Rows with the same name, country, capacity and coordinates: keep one, log both | One such pair found (Desterro, Portugal, one row type NA and one Canal) [C] |
| R6 | Negative values in physical columns (for example 68 rows with negative dam height [C]) are treated as missing | Likely missing-value codes; check the dataset README |
| R7 | Country check: GloHydroRes capacity per country vs Ember hydro capacity; flag ratios below 0.5 or above 1.5 [A] | GloHydroRes covers about 79 to 81 % of world capacity [V, Shah 2025 abstract]; gaps are country-specific |
| R8 | Plants above 50 degrees latitude are flagged (ice cover, weak winter sun), not removed | 24 % of connection-fit capacity sits above 50 degrees [C, pre-cleaning] |
| R9 | The dataset paper reports 7,775 plants [V, abstract]; the CSV has 7,778 rows [C]. Find and log the reason | A difference you must explain, not ignore |

One more lesson: the Africa 2021 dataset uses 1,760 MW for Kariba (Zambia row) [C, dataset], while the four GloHydroRes
Kariba rows add up to 2,130 MW [C]. Different datasets count plants differently. Every such difference goes in the
cleaning log with a short reason.

### B10. Gates and pass rules

| Gate | Pass when | If not passed |
|---|---|---|
| G1 (W8) | The rebuilt case-sized FPV area and yearly energy for 3 reservoirs within 5 % of the dataset values; the PVGIS-based yield difference explained | One more week; or rebuild 1 reservoir fully and explain the others |
| G2 (W17) | Frozen rules applied; cleaning log complete; second check done with agreement reported; counts before and after | Havid decides which rules to simplify |
| G3 (W26) | Both limits for every cleaned storage plant; country ranks; comparison with Lee 2020 and Jin 2023 | Poster with the screen only (scope cut 1) |
| G4 (W33) | Hourly fit for about 100 plants with saved PVGIS files; energy that cannot fit, per plant and per band | Fewer plants (scope cut 2) |
| G5 (W38) | Sensitivity ranking with convergence check; poster; outline; one-command rebuild | Poster with G3 and G4 results |

**The first screen to improve on** [C, `ab_hydro_stats.py` on GloHydroRes v1, before cleaning, 10 % cover, 100 MWp per
km2]:

| Item | Value |
|---|---|
| Plants in GloHydroRes | 7,778 rows in 128 countries, 1,101 GW |
| Storage plants with area and capacity | 2,295 (592 GW, 238,049 km2) |
| Area-limited FPV | 2,380 GW (2,139 GW after removing shared-reservoir double counting) |
| Connection-fit FPV, r = 1.0 | 353 GW |
| Connection-fit FPV, r = 0.5 | 215 GW |
| Ratio, area-limited to connection-fit (r = 1.0) | 6.75 |
| Plants where the area limit binds (r = 1.0) | 1,077 of 2,295 (47 %) |
| Median cover needed for r = 1.0 | 8.6 % |
| Connection-fit GW above 50 degrees latitude | 86 of 353 (24 %) |
| Top 5 by area | Russia, Canada, Brazil, USA, Zambia |
| Top 5 by connection | China, Brazil, Russia, Canada, USA (China rises from 9th to 1st; Zambia falls from 5th to 37th) |

These numbers will change after cleaning. Your job is to produce the careful version and to explain every change.

### B11. Sensitivity analysis

Inputs with planning ranges [A, replace each with a sourced range in `ranges.csv`]:

| Input | Planning range | Where to source it |
|---|---|---|
| Power density | 70 to 140 MWp per km2 | FPV design studies and the papers in B3; the Africa 2021 dataset uses 100 [C] |
| Maximum cover | 5 to 30 % | 10 % (Woolway 2024), 25 % (Farfan 2018), 30 % (Jin 2023) [V] |
| Ratio r | 0.5 to 1.5 | Africa 2021 dataset (1.2375 in case 4 [C]) and the Sirindhorn example (45 MW on 36 MW [V]) |
| Hydro CF | country value plus or minus the spread over Ember years | Ember |
| Minimum flow m | 0 to 0.2 of C | Hydro operation papers; Havid |
| PVGIS system loss | 10 to 18 % | PVGIS manual |
| Radiation database | SARAH3 or ERA5 (switch) | Your 10-plant comparison |

Outputs: world connection-fit GW (screen); energy that cannot fit, % (hourly sample). Discrete switches are handled as
in section 4.3 rule 3.

### B12. Checks you run yourself

1. Units in every column; a pint test for MWp x kWh per kWp = MWh.
2. Spreadsheet equals Python for the G1 rebuild and the day model.
3. Energy balance: for each plant and year, hydro sent + PV sent + clipped + curtailed = hydro energy + PV produced,
   within 0.1 %.
4. No hour has hydro + PV sent above C.
5. Kariba by hand: one group, area counted once, the right connection.
6. Plot plants on a world map (latitude, longitude); points in the sea or in the wrong country are errors to log.
7. PVGIS sanity: specific yield between about 700 and 2,300 kWh per kWp [A]; anything outside is checked by hand.
8. Rebuild: delete `results/` (keep a copy) and run the rebuild script; every file must come back identical.

### B13. Poster and paper 1

Poster panels: question and the Sirindhorn photo or diagram; data and cleaning counts; area vs connection world totals;
country rank change; hourly example (one plant, three sunny days); energy that cannot fit by latitude band; Sobol bars;
limits; data availability; AI disclosure.

Paper-1 outline: introduction (FPV on hydro; area-based global studies; regional capacity-sized studies; the gap);
data and cleaning (with agreement); methods (screen, hourly rules, sensitivity); results; discussion (which plants and
countries; what limits the connection-sharing case); limitations (C = nameplate; one CF per country; no ecology or
drawdown limits; PVGIS database mix); data availability (cleaned table and code); AI disclosure.

### B14. Year 3 and FYP

**Year 3: drought.** Does connection-sized FPV keep the connection busy when the river fails? Use monthly hydro data
(Ember monthly where it exists; the plant-level monthly model of Shah et al. 2026 if its data are open [A, check]) and
hourly PVGIS for the same years. Example of the size of the effect: Ecuador's hydro output in November 2024 was about
60 % below November 2025 [C, `deck_data.py`, Ember monthly]. You may also use Student A's harmonised module cost and
carbon (factory-gate USD per W, kg CO2e per W) to state what the connection-fit FPV fleet would cost to make and how
much carbon its manufacture emits. No LCOE. FYP options are chosen with Havid in year 3.

### B15. Risks and scope-cut ladder

| Risk | Sign | Response |
|---|---|---|
| PVGIS slow or down | Errors or timeouts | Save every reply; retry later; use the saved files |
| SARAH3 does not cover many plants | Many errors | Use ERA5 for all plants and report the 10-plant comparison |
| Cleaning takes longer | W17 slips | Simplify R6 and R7 with Havid |
| Ember licence unclear | Not confirmed by G4 | Internal use only; Havid decides before publication |

Scope-cut ladder (each rung still gives a poster): (1) screen only, no hourly check; (2) hourly check on 30 plants
instead of about 100; (3) one continent first, then the world.

### B16. Common mistakes

1. Mixing MW (power) and MWh (energy), or MWp (DC) and MW (AC).
2. Counting a shared reservoir's area once per plant.
3. Treating -99 or an empty cell as a real value.
4. Using one PVGIS year and calling it typical: say which year, and test a second year for 10 plants.
5. Forgetting that the hydro plant's water energy must still fit.
6. Comparing your world total with a paper that used a different cover or density without matching them.
7. Using a country CF for a plant without saying so.
8. Calling the API again and again instead of reading the saved file.

---

## Appendix X1. Prompts: allowed and not allowed

For Student A from v1.1-A (the left column of v1.0 stays allowed):

| Allowed | Not allowed |
|---|---|
| "Run the logged OpenAlex query and propose include or exclude with a reason code for each record." | "Decide the final included list" (without the student's check of the sample and of `needs_human_check` rows) |
| "Extract the module cost from this paper into values.csv, with location and quote." | "Give me a typical GWP per m2" (no source) |
| "Write the gate script that checks every DOI in OpenAlex and every quote in the saved full text." | "Fill in the missing efficiencies with reasonable values." |
| "Draw a seeded random sample of 50 studies so I can check your extraction by hand." | "Skip the gates this time, we are short of time." |
| "Explain what a functional unit is, with a toy example." | "Write the methods section of my poster." |
| "Summarise this paper for my own learning, labelled AI summary." | "Find me 10 papers on perovskite TEA" (without checking them in OpenAlex) |

## Appendix X2. Templates

### Gate report (`results/gates/G<n>_REPORT.md`)

```
# G<n> report, <project>, week W<nn>, <date>

## What was due (from CLAUDE.md)
## What I did (files and commits)
## Results (every number with a label [V]/[C]/[A] and its source or script)
## Predictions vs results (rows from notes/predictions.md)
## What did not work, and what I think the reason is
## Second check (if any): sample size, seed, agreement, arbitration
## AI use since the last gate (from notes/decision_log.md)
## What I need from Havid
## Plan for the next gate
```

### Second-check sample script (pattern)

```python
import numpy as np, pandas as pd
SEED = 20261101                 # write your own seed here and never change it after the draw
items = pd.read_csv("search/screening.csv")      # or results/clean/reservoir_groups.csv
rng = np.random.default_rng(SEED)
n = int(np.ceil(0.10 * len(items)))
sample = items.sample(n=n, random_state=rng)
sample[["record_id", "title", "abstract"]].to_csv(f"search/second_check/ta_sample_seed{SEED}.csv", index=False)
```

Keep only the columns the checker needs (never your decisions). Commit the sample file before the check starts.

### Commit message examples

- `G1: rebuild of Leccisi 2021 GWP within 3.2 % (hand/g1_carbon.xlsx, test passes)`
- `Cleaning: apply R4 shared-reservoir groups (95 groups, log updated)`
- `helper code (Claude): plot helper for waterfall chart, explained in decision log 2027-03-02`

## Appendix X3. References

Every entry below was generated from OpenAlex on 2026-10-27 by `tools/plan_refs.py block` (first author, year, title,
venue), and every DOI in this file is re-checked by `tools/plan_refs.py check`. The full reading lists
with week, depth and what to pull out are in each repo's `docs/READING_LIST.md`.

**Method (both projects)**

- Keshav, S. (2007). How to read a paper. *ACM SIGCOMM Computer Communication Review*. 10.1145/1273445.1273458
- Page, M. J. et al. (2021). The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. *BMJ*. 10.1136/bmj.n71
- Herman, J. D. and Usher, W. (2017). SALib: An open-source Python library for Sensitivity Analysis. *The Journal of Open Source Software*. 10.21105/joss.00097
- Saltelli, A. et al. (2009). Variance based sensitivity analysis of model output. Design and estimator for the total sensitivity index. *Computer Physics Communications*. 10.1016/j.cpc.2009.09.018

**Part A**

- Guinée, J. B. et al. (2010). Life Cycle Assessment: Past, Present, and Future. *Environmental Science & Technology*. 10.1021/es101316v
- Hsu, D. D. et al. (2012). Life Cycle Greenhouse Gas Emissions of Crystalline Silicon Photovoltaic Electricity Generation. *Journal of Industrial Ecology*. 10.1111/j.1530-9290.2011.00439.x
- Maranghi, S. et al. (2019). Environmental Profile of the Manufacturing Process of Perovskite Photovoltaics: Harmonization of Life Cycle Assessment Studies. *Energies*. 10.3390/en12193746
- Leccisi, E. and Fthenakis, V. M. (2020). Life-cycle environmental impacts of single-junction and tandem perovskite PVs: a critical review and future perspectives. *Progress in Energy*. 10.1088/2516-1083/ab7e84
- Leccisi, E. and Fthenakis, V. M. (2021). Life cycle energy demand and carbon emissions of scalable single-junction and tandem perovskite PV. *Progress in Photovoltaics Research and Applications*. 10.1002/pip.3442
- Song, Z. et al. (2017). A technoeconomic analysis of perovskite solar module manufacturing with low-cost materials and techniques. *Energy & Environmental Science*. 10.1039/c7ee00757d
- Chang, N. L. et al. (2017). A manufacturing cost estimation method with uncertainty analysis and its application to perovskite on glass photovoltaic modules. *Progress in Photovoltaics Research and Applications*. 10.1002/pip.2871
- Smith, B. L. et al. (2021). Photovoltaic (PV) Module Technologies: 2020 Benchmark Costs and Technology Evolution Framework Results. *NREL technical report (OSTI)*. 10.2172/1829459
- De Bastiani, M. et al. (2022). The levelized cost of electricity from perovskite photovoltaics. *Energy & Environmental Science*. 10.1039/d2ee03136a
- Urbina, A. (2019). The balance between efficiency, stability and environmental impacts in perovskite solar cells: a review. *Journal of Physics Energy*. 10.1088/2515-7655/ab5eee
- Weyand, S. et al. (2023). Are Perovskite Solar Cells an Environmentally Sustainable Emerging Energy Technology? Upscaling from Lab to Fab in Life Cycle Assessment. *ACS Sustainable Chemistry & Engineering*. 10.1021/acssuschemeng.3c03019
- Príncipe, J. et al. (2025). Comparative Life Cycle Assessment of Perovskite Solar Cell Production: Mesoporous n-i-p Versus Inverted p-i-n Architectures. *Advanced Energy and Sustainability Research*. 10.1002/aesr.202400368
- Bhati, N. et al. (2024). Environmental impacts as the key objectives for perovskite solar cells optimization. *Energy*. 10.1016/j.energy.2024.131492
- Bhati, N. et al. (2025). Techno-economic analysis framework for perovskite solar module production at various manufacturing capacities. *Renewable Energy*. 10.1016/j.renene.2025.123752
- Arvidsson, R. et al. (2017). Environmental Assessment of Emerging Technologies: Recommendations for Prospective LCA. *Journal of Industrial Ecology*. 10.1111/jiec.12690
- Tian, X. et al. (2021). Life cycle assessment of recycling strategies for perovskite photovoltaic modules. *Nature Sustainability*. 10.1038/s41893-021-00737-z
- Kipyator, M. J. et al. (2024). Scenario-based recycling strategies for perovskite-silicon tandem solar cells: a harmonized life cycle assessment study. *Sustainable Energy & Fuels*. 10.1039/d3se01182h
- Chen, Y. et al. (2026). Driving a green energy transition with halide perovskite solar cells. *Nature Sustainability*. 10.1038/s41893-026-01844-5
- Vidal, R. et al. (2020). Assessing health and environmental impacts of solvents for producing perovskite solar cells. *Nature Sustainability*. 10.1038/s41893-020-00645-8
- Jacobsson, T. J. et al. (2021). An open-access database and analysis tool for perovskite solar cells based on the FAIR data principles. *Nature Energy*. 10.1038/s41560-021-00941-3
- Celik, I. et al. (2016). Life Cycle Assessment (LCA) of perovskite PV cells projected from lab to fab. *Solar Energy Materials and Solar Cells*. 10.1016/j.solmat.2016.04.037 (optional)

**Part B**

- Farfan, J. and Breyer, C. (2018). Combining Floating Solar Photovoltaic Power Plants and Hydropower Reservoirs: A Virtual Battery of Great Global Potential. *Energy Procedia*. 10.1016/j.egypro.2018.11.038
- Lee, N. et al. (2020). Hybrid floating solar photovoltaics-hydropower systems: Benefits and global assessment of technical potential. *Renewable Energy*. 10.1016/j.renene.2020.08.080
- Jin, Y. et al. (2023). Energy production and water savings from floating solar photovoltaics on global reservoirs. *Nature Sustainability*. 10.1038/s41893-023-01089-6
- Gonzalez Sanchez, R. et al. (2021). Assessment of floating solar photovoltaics potential in existing hydropower reservoirs in Africa. *Renewable Energy*. 10.1016/j.renene.2021.01.041. Dataset: figshare, 10.6084/m9.figshare.21923394.v1 (CC BY 4.0)
- Anderson, K. et al. (2023). pvlib python: 2023 project update. *The Journal of Open Source Software*. 10.21105/joss.05994
- Shah, J. et al. (2025). Global dataset combining open-source hydropower plant and reservoir data. *Scientific Data*. 10.1038/s41597-025-04975-0
- Kakoulaki, G. et al. (2022). Benefits of pairing floating solar photovoltaics with hydropower reservoirs in Europe. *Renewable and Sustainable Energy Reviews*. 10.1016/j.rser.2022.112989
- Barbon, A. et al. (2024). Evaluating the Potential of Floating Photovoltaic Plants in Pumped Hydropower Reservoirs in Spain. *Electronics*. 10.3390/electronics13050832
- Haas, J. et al. (2020). Floating photovoltaic plants: Ecological impacts versus hydropower operation flexibility. *Energy Conversion and Management*. 10.1016/j.enconman.2019.112414
- Ilgen, K. et al. (2023). The impact of floating photovoltaic power plants on lake water temperature and stratification. *Scientific Reports*. 10.1038/s41598-023-34751-2
- Jurasz, J. et al. (2019). A review on the complementarity of renewable energy sources: Concept, metrics, application and future research directions. *Solar Energy*. 10.1016/j.solener.2019.11.087
- de Campos, É. F. et al. (2021). Hybrid power generation for increasing water and energy securities during drought: Exploring local and regional effects in a semi-arid basin. *Journal of Environmental Management*. 10.1016/j.jenvman.2021.112989
- Lima, A. et al. (2025). Hydro-floating photovoltaic systems as virtual batteries: A case study of Brazil's Furnas hydropower plant. *Renewable Energy*. 10.1016/j.renene.2025.124036
- Almeida, R. M. et al. (2024). Offsetting the greenhouse gas footprint of hydropower with floating solar photovoltaics. *Nature Sustainability*. 10.1038/s41893-024-01384-w
- Woolway, R. I. et al. (2024). Decarbonization potential of floating solar photovoltaics on lakes worldwide. *Nature Water*. 10.1038/s44221-024-00251-4
- Shah, J. et al. (2026). Global drought impacts on hydropower integrating physically-based and machine learning modelling. *Environmental Research Letters*. 10.1088/1748-9326/ae7b62
- Mamatha, G. and Kulkarni, P. S. (2022). Assessment of floating solar photovoltaic potential in India’s existing hydropower reservoirs. *Energy Sustainable Development/Energy for sustainable development*. 10.1016/j.esd.2022.05.011 (optional)
- Bai, B. et al. (2023). Assessment of floating solar photovoltaic potential in China. *Renewable Energy*. 10.1016/j.renene.2023.119572 (optional)

Web sources (not DOIs): PVEducation (`https://www.pveducation.org/pvcdrom/properties-of-sunlight`); PVGIS
(`https://joint-research-centre.ec.europa.eu/photovoltaic-geographical-information-system-pvgis_en`); Ember data pages
(section B6); EGAT IRED 2022 slides (section B2); BLS CPI and World Bank exchange-rate APIs (section A5).

## Appendix X4. Open questions and licences still to check

| Item | Status | Who |
|---|---|---|
| Ember data licence | Not stated on the pages read; third party says CC BY 4.0 | Havid, before any publication |
| PVGIS reuse terms | Not checked | Student B reads the PVGIS terms page in W3; Havid confirms |
| Perovskite Database licence | Not checked | Havid, before year 3 |
| OpenAlex, BLS and World Bank terms | Believed open (CC0, public domain, CC BY 4.0) but not checked against the terms pages | Student A in W1 |
| C = nameplate capacity | Assumption; real connection sizes are rarely published | Discuss in limitations; look for plants that publish theirs |
| Hourly rules (hydro priority, minimum flow 0.05) | Assumptions | Havid confirms at W27 |
| Extraction scope for A | Depends on the G2 count | Havid at G2 |
| Kappa pass level for A | Not set | Havid in the protocol (W9) |

## Appendix X5. Change log

| Version | Date | Change |
|---|---|---|
| 1.0 | 2026-10-27 | First full plan for Claude Code, built from plan v0.4, the pair analysis of 2026-10-25, reading lists v0.4 and the slide deck of 2026-10-27; data numbers recomputed by `tools/plan_numbers.py` |
| 1.1-A | 2026-11-09 | Student A's repo only. AI-use rules changed to follow the meeting of 2026-10-27 (AI agent searches, reads, screens and extracts under code gates; the student builds the agent, checks its outputs and evaluates it on a random sample of 50 to 100 papers; mixed approach: the student still reads the key papers). Changed: header, 0.2 item 3, 0.4, 1.1, 1.2, 1.3 items 3 and 9 to 11, 1.4, 1.5, new 1.8, 2.1, 3.1, A8 (`extractor`, `quote`, `value_type`, `check_status`), A9 note, Appendix X1. Unchanged: method, gates G1 to G5, PhD second check, writing rule (3.8), .env, git and package rules. Approval: student asked Havid on WeChat, 2026-11-09, "Can I follow the meeting version? If yes, should I update the md, or will you send a new one?"; Havid replied "Yes follow the meeting and update md file". Edited by Claude Code at the student's request |
