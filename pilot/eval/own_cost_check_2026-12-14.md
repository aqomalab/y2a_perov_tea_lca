# Own-cost check (Havid's point 2) with the frozen cost agent: selection rule (2026-12-14)

Written by the side session before any agent run.

Rule (applied in code to the extraction outputs pilot/out/<id>_v3.csv, else _v2.csv):
- study_type TEA; every `device` value is "single junction" (no tandem);
- at least one own module_cost with a number in USD/m2, USD/W or USD/Wp;
- back_contact and tco named (not "not stated"/"other");
- not Chang 2017 (the reference factory); weerasinghe2024a is run anyway (it is the paper on slide 17).
Pass (10): bhati2025a, chen2021a, dauskardt2026a, kajal2021a, liu2025a, martin2021a, rolston2020a, rolston2021a,
sharifi2016a, song2017a.
Draw: random.Random(20261214).sample(sorted(pass), 3) -> chen2021a, liu2025a, martin2021a. The rule and the seed
were fixed in the same script that printed the draw; no redraw.
No prediction was written by the student before the run (side session; the student was not asked).

Frozen agent: prompt_swap_v4, run_swap_agent.py unchanged (repo HEAD 4662581), model claude-opus-5-5.
Known problem: these TEA papers are in pilot/papers.csv, so their own pages are in the agent's price library
(tier 1). Rows whose price_source_study or usage_source_study is the paper itself make the comparison circular;
they are counted after the run.

## Result (after the runs)
weerasinghe2024a inside (0.74 vs 0.42-0.81 USD2025/W); chen2021a, liu2025a, martin2021a: agent 2.1x, 1.3x, 2.1x higher.
Self-sourced rows: liu2025a 10/13, chen2021a 4/11, others 0. 95 of 124 rows needs_human_check.
Files: ppt_pack/data/own_cost_check_v4.csv, ppt_pack/data/<id>_swap_v4_cost.csv, ppt_pack/own_cost_compare.py;
raw outputs only in the extracted repo copy (/private/tmp/.../y2a_perov_tea_lca/pilot/out, not committed).
Deck: slide 17 rebuilt, slide 12 limits/notes/NEXT/source, STORYLINE §11, SPEECH_zh.md slide 12 line, 00_START_HERE item 4.

## Where things are in this repo (copied 2026-12-14 from the run copy; nothing committed yet)
- Runs were made in an extracted copy of this repo at commit 4662581. run_swap_agent.py, model.py,
  prompt_swap_v4.md and run_pipeline.py are byte-identical to this branch; only the wrapper run_paper_tea.py
  was older (its report read swap_v2 files), so the four `pilot/out/*_tea_summary.md` reports were rebuilt here
  with the current wrapper's summary() (no model call). weerasinghe2024a's committed older report is kept;
  its v4 report is `pilot/out/weerasinghe2024a_swap_v4_tea_summary.md`.
- Agent outputs: `pilot/out/<id>_swap_v4*.{csv,json}`, `<id>_stack_v1*.csv`, `<id>_v3*.csv` (chen, liu, martin),
  full-text screening `pilot/fulltext_screening/agent_v1_set91/`, run log rows in `notes/agent_runs.csv` (12 rows).
- Student's check: `pilot/eval/swap_check_swap_v4_owncost.csv` and `_score.csv`; check page
  `pilot/out/swap_check_page_swap_v4_owncost.html`.
- Comparison: `pilot/slides/ppt_pack/data/own_cost_check_v4.csv`, `own_cost_check_chen2021a_same_boundary.csv`;
  scripts `pilot/slides/ppt_pack/own_cost_compare.py`, `own_cost_same_boundary.py`; slide 17 of
  `pilot/slides/ppt_pack/pitch_deck.pptx`; Chinese write-up in `pilot/slides/ppt_pack/STORYLINE.md` section 11.

## Found in the review of 2026-12-14 (after the runs; nothing redrawn)
- **Deviation: the rule read unchecked agent rows.** It used `pilot/out/<id>_v3.csv` / `_v2.csv`, not the
  student's checks. The student had already judged three pass-list rows "should_be_not_reported" as module_cost
  (`pilot/eval/<id>_v2_set2_check.csv`, 2026-12-09): chen2021a 24.8 USD/m2 (materials-only subtotal),
  kajal2021a 0.21 and 0.15 USD/W (MSP), sharifi2016a 5,200 and 15.6 USD/m2 (materials only). With the checks
  applied, 7 papers pass, and chen2021a, which was drawn, would not have been eligible. It is not redrawn (the
  results were seen); chen2021a is reported as a materials-only side comparison, and the module-cost comparison
  is weerasinghe2024a, liu2025a, martin2021a: 1 of 3 inside. The new chen2021a_v3 extraction (set 91) also
  leaves module_cost empty.
- **Cell vs module efficiency.** weerasinghe2024a's 15.5 % is the champion small-area cell (0.08 cm2, stack
  extraction rows 3 and 5); the paper itself uses it for its USD/W, and the comparison follows the paper on both
  sides. liu2025a's 15 % and martin2021a's 18 % are module efficiencies as the papers state them.

## Extension, written before the runs (2026-12-14, evening): every remaining eligible paper, no draw
- Same rule as above, now applied to the STUDENT'S CHECKED rows (`pilot/eval/<id>_v2_check.csv`,
  `<id>_v2_set2_check.csv`). Not yet run and eligible: song2017a, rolston2020a, rolston2021a, dauskardt2026a.
  All are run; nothing is drawn or chosen.
- bhati2025a is excluded before the run: the student's check gives back_contact "other" and architecture
  "other" (a Monte Carlo over many device structures, Fig. 3, Table 4), so it has no named stack to rebuild.
- Comparison fixed now, per m2 (all four report USD/m2, so no efficiency is needed); cost year = publication
  year minus 1 (CLAUDE.md A5), then CPI to 2025; "inside" = the paper's value within the agent's P10-P90:
  - song2017a: 31.7 USD/m2, reference p-i-n module, 200 MWp/yr US factory, base case, direct manufacturing
    cost (p. 1). Cost year 2016.
  - rolston2020a: 36.60 USD/m2, 9-step process, glass to junction box, full module (p. 13). Cost year 2019.
  - rolston2021a: 36.50 USD/m2, 100 MW factory, RSPP 9-step process (p. 4). Cost year 2020. Same group and
    likely the same model as rolston2020a ("previously reported"): not independent (CLAUDE.md A15 item 4).
  - dauskardt2026a: 100 MW models, open-air 41.91 and conventional 76.12 USD/m2 (p. 83). The agent case is
    compared with the model whose rear electrode it rebuilds (evaporated Ag = conventional; Ag nanowires =
    open-air); if that cannot be matched, both values are reported and it counts as inside only if both are.
    Cost year 2025.
- Student's prediction (chat, before the run): "4 篇" of 8 inside (that is, 3 of the 5 new papers, with
  weerasinghe2024a inside and liu2025a, martin2021a outside). bhati2025a was found ineligible after the
  prediction and before the run, so 4 new papers run, 7 in all.
- Runs: two background jobs, set labels 92 (song2017a, rolston2020a) and 93 (rolston2021a, dauskardt2026a).

## Result of the extension
1 of 7 papers inside (weerasinghe2024a). song2017a 2.2x, rolston2020a 2.2x, rolston2021a 3.4x, dauskardt2026a conventional 1.4x and open-air 2.2x (agent median / own cost); no self-sourced rows. Table: `pilot/slides/ppt_pack/data/own_cost_check_v4_all.csv` (`own_cost_table_all.py`). Rows of the four new runs not yet checked by the student. Agent outputs: `pilot/out/<id>_swap_v4*`, stacks in sets 92 and 93.

## Reading of point 2 changed (student, 2026-12-14)
The student reads Havid's answer as B (see `pilot/README.md`, answers of 2026-12-10): the paper's own cost is one source and, with the agent's estimate, makes the paper's cost range; the Monte Carlo then runs on that range. The inside/outside counts above (reading A) are kept as data but are no longer a pass or fail. To confirm with Havid.
