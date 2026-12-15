# Decision log

One entry per session: what I decided and why, and how I used AI (tool, model, what for).
Copy the summary of each agent run from `notes/agent_runs.csv`.

## 2026-11-09 (W1)

- Decision: W1 starts 2026-11-09.
- AI use: Claude Code (Opus 5.5). It read CLAUDE.md, listed my W1 tasks, checked the three W1 papers exist in OpenAlex,
  and created the empty log files in `notes/`. It wrote no results.
- ## 2026-11-11 (W1)

- Done: .env safety test (pass, refused); learned git status/add/commit/push; read Keshav 2007 and wrote its card.
- Full text: XMU WebVPN could not open ACM (SSO login not allowed through WebVPN); used the Stanford handout copy.
  To ask Havid or the PhD student: how do we get paywalled full texts (Wiley, Elsevier, RSC)?
- AI use: Claude Code (Opus 5.5). It guided the .env test and git steps, wrote the test report (I checked it),
  made the empty card template, reviewed my card, and explained the literature survey section
  (AI summary; I checked it against the paper). I wrote the card myself.

## 2026-12-10 (W5, competition pilot)

Typed by Claude Code at my request from today's chat; to be checked by me before commit.

- Full texts: download orders 65 to 92 through XMU WebVPN (24 obtained; R0226 and R0073 E6; R0356 abstract only;
  R0219 pending, the journal shows a CAPTCHA, I download it myself). SI files for basnet2026a, fehr2023a, liang2023a,
  wang2025b and wang2025a.
- Decision (full-text batch 5): my check gives 20 of 24 agent decisions correct (83 %), agent includes 5 of 5
  confirmed. wang2025a INC after reading its SI; bartie2023a INC, its scale is "not stated" (no scale word, no
  capacity in the main text). liang2023a E4 (values match Sofia et al. 2020) and wang2025b E4: decided from the papers,
  not from Claude's summary.
- Prediction before the test-set-3 check: 95 % of module_cost rows correct; before the rest of test set 3: 95 % of
  the 48 rows (both in `notes/predictions.md`).
- Decision: I gave the test-set-3 verdicts in chat instead of clicking them in the check page; Claude wrote them into
  the check files (logged in `notes/agent_runs.csv`).
- Result (test set 3, prompt v3, 5 papers, every row checked): 96 of 100 rows correct (96.0 %), module_cost 12 of 12
  [C, `pilot/tools/evaluate.py v3_set3_all`]. The 4 wrong rows (2 cost_items_included, 2 efficiency) were all sent
  to a person by the gates.
- Decision: the sampling of test sets 1 and 2 (all module_cost rows plus 40 random other rows) does not follow
  CLAUDE.md 1.8 (every field of the sampled studies). Recorded as a deviation in `pilot/README.md`; test set 3 was
  completed by checking the other 48 rows, so it follows 1.8.
- Decision: I enter the competition alone (not with Student B), and I alone check the agent. Havid said a classmate
  may check; I chose not to use one.
- To ask Havid (short message): (1) may papers that report only materials cost be included? (2) does a rough
  top-down cost estimate count as a paper's own cost? (3) must the PhD student's check be done before 16 Dec?
- AI use: Claude Code (Opus 5.5).
  - Downloaded full texts and SI in my Chrome through WebVPN (I was signed in).
  - Ran the full-text agent (prompt_fulltext_v1) on batch 5 and re-read the 4 SI files; showed me a summary of the
    SI re-read before my check.
  - Ran extraction prompt v3 for the first time (now frozen) on test set 3, before my full-text check (deviation,
    logged).
  - Agent code, which I reviewed: SI pages read after the main text; one-command demo; injected-error demo;
    accuracy figure; a check page for the rest of a test set and an evaluation of the whole set.
  - Typed my chat verdicts, predictions and log rows.
  - Drafted the questions to Havid; I shortened them.
  - Claude's own mistakes found today: it did not mark the sampling deviation when it wrote the sample script on
    2026-12-07; it first mixed up what module_cost means (the CLAUDE.md definition is clear: factory-gate cost);
    it proposed questions to Havid that CLAUDE.md already answers.
  - It wrote no report, slide or poster text.

## 2026-12-11 (W6, competition pilot)

Typed by Claude Code at my request from today's chat; to be checked by me before commit.

- Decision: the layer-swap method (换层法) for the TEA demo: Chang et al. 2017 Seq C is the reference factory; a
  device paper's layers are swapped into it, and every new price or usage needs a source and a quote.
- Decision: no multi-year price collection first. Use Chang's ranges, rank the inputs by sensitivity, and refine
  only the top ones.
- Check (Chang 2017, my verdicts in chat): Table 8, all 30 rows correct; Table 4 Seq C column (I found that FTO
  patterning is not in Seq C, so 4 steps are left out); Table 5 (12 values), Tables 6 and 7 (10 tools), and the
  step-to-tool map (12 steps): all correct, now student_checked. Still to check: module efficiency 12 % (Table 5,
  added today, agent_only) and the Table 9 values.
- Result (Chang Seq C rebuild): nominal 90.70 vs 90 USD/m2 in the paper; Monte Carlo P10 / median / P90 87.0 / 107.5
  / 140.1 vs 87 / 107 / 140 [C, `pilot/tea/run_chang_validation.py`]. No prediction written before this run (I was
  away).
- Decisions on the chen2019a swap table (after reading the source pages):
  - PCBM: price 150 (58-360) USD/g and usage 0.104 (0.099-0.109) g/m2 from chang2017b SI Table S8 (DUT 2-step =
    Sequence C), instead of the 100 USD/g inferred from a sentence. I asked for the SI Table S6/S7.
  - NiOx: 0.15 USD/m2 +/- 30 % [A]. The 0.70 USD/m2 of dauskardt2026a is likely the whole layer cost (labour and
    equipment too), so not a materials bound.
  - NMPFP = 1/4 of PCBM is a lab-scale (1 g) ratio: scenario only.
  - Solvent: chlorobenzene kept for the TEA; an LCA must use o-dichlorobenzene.
  - No dopants in chen2019a's ETL (checked on p403-404): Li-TFSI and tBP removed.
  - Perovskite: chen2019a uses one-step spin coating with an anti-solvent; I keep Chang's two-step route because
    it is a factory route (flag lab_process_replaced). That block is about 3 % of the cost.
- Result (chen2019a, 2025 USD/m2, Monte Carlo 5000): PCBM case nominal 108.0, median 127.0 (P10 102.4, P90 161.5),
  1.06 USD/W at 12 %; NMPFP scenario median 107.7 [C, `pilot/tea/run_swap.py`].
- Decision: price year stays 2025 USD (CLAUDE.md A1; the 2026 annual CPI is not complete yet).
- Decision: SALib 1.6.0 installed by me (`python3 -m pip install "SALib==1.6.0"`). Approval: I wrote "可以装包" in chat on 2026-12-11;
  Havid's own words are not recorded here yet (to add from WeChat, or to ask him). Ishigami check passed (all six indices within their confidence intervals).
- Decisions on the sensitivity analysis: output USD2025/m2 (efficiency not an input, Chang gives no range);
  same distribution as the Monte Carlo; Morris on each input's P10 to P90 (I agreed after the explanation; the
  first run on the full tails was dominated by extreme P0.1 values).
- Predictions (in `notes/predictions.md`): Morris rank 1 = PCBM (correct; my "a few hundred USD" total was too
  high, it is about 100 to 160); Sobol ST of PCBM price = 50 % (result 47 %).
- Result (Sobol, chen2019a PCBM): PCBM price ST 0.47, silver evaporator tool cost 0.24 and throughput 0.19; all
  other 115 inputs together 0.01 [C, `pilot/tea/run_sobol.py`, N 2048].
- AI use: Claude Code (Opus 5.5).
  - Agent extraction of Chang 2017 Tables 4 to 8 into the hand sheet and CSV files (I checked them in chat);
    device-stack extraction of chen2019a (prompt_stack_v1); found the swap prices in our saved full texts.
  - Downloaded the chang2017b SI from Elsevier at my request (sha256 in `pilot/tea/README.md`); downloaded the
    BLS CPI-U data.
  - Agent code, which I review: CPI conversion, layer-swap cost model with Monte Carlo, Chang cost-of-ownership
    rebuild, swap runner with quote gate, ranges.csv, sensitivity model, Ishigami check, Morris, Sobol and the
    Sobol figure. 107 tests pass.
  - Typed my chat verdicts, decisions and predictions into the files, with my words quoted.
  - Explained P10/P90, Monte Carlo, Morris (mu*), Sobol (S1, ST) and CPI.
  - Claude's own mistakes found today: its first Table 4 list missed FTO patterning (I corrected it); it wrote the
    PCBM price year as 2017 instead of 2016 (publication year minus 1); it ranked the perovskite-process issue
    first before computing its size (about 3 %); it labelled the PCBM rows [V]/[A] by a text match (fixed to [V]);
    its first Morris run used the extreme tails.
  - It wrote no report, slide or poster text.

## 2026-12-12 (W6, competition pilot)

*Drafted by Claude Code from this session's chat and commits, at my request; I check and change it before I commit.*

- Since the 2026-12-11 entry (commits 19a36f0, 5b740d8): layer-swap agent v2 and v3 (source tiers, source and
  year gates), test set 1 (rabhi2024a, xiang2019a, penacamargo2020a): first pass 95.4 %; v4 (rule 7: catalogue
  price vs lab cost ratio) on test set 2 (bouich2022a, zou2022a, zhang2024b): first pass 96.3 %
  [C, `pilot/tools/score_swap_check.py`].
- Fix round with layer_map_v2 (one material line per perovskite ion except iodide). Prediction "5 篇全过": 5 of 5
  passed gate complete. My check of the 15 new rows: 5 of 11 judged correct, 4 PbBr2 unsure. Every error was an
  A-site salt in the wrong step or a price left empty although the library had it.
- Decisions:
  - principe2026a moved from tier 3 to tier 2 (its Table 9 has catalogue prices like chen2021a).
  - Among tier-2 sources, chen2021a first, price and usage both from it ("那你就用纯的2021A").
  - Three new code gates, written from my errors (development result, not a test score): place, lookup, scale.
  - Fix rounds 3 and 4: 12 of 14 changed rows correct (predicted 80 %); zhang2024b 2 of 2 after the scale gate,
    SWCNT_PEN 58.5 USD2025/m2 (predicted about 60).
  - Agent frozen at commit 156520b; one final test, no change after it, whatever the score.
  - Final test papers drawn with seed 20261212 and committed before opening. The third draw was a SCAPS
    simulation; I chose experimental papers only, redrawn with seed 20261213 (deviation, committed first).
  - Laser scribing steps are kept, not deleted.
  - fan2024a #33, #43, #45 changed from unsure to correct after the rule check (londono2025a is tier 2; prompt v4
    bars tier-3 usages, so Celik 2020's Mo usage is a rule gap).
- Result (final test, cao2022a, tong2019a, fan2024a): 97 of 99 judged rows correct (98.0 %), 2 unsure, 0 missed;
  predicted 90 %. With laser steps judged "delete": 88.9 %. All costs are lower bounds
  [C, `pilot/tools/score_swap_check.py swap_v4_final`].
- AI use: Claude Code (Opus 5.5).
  - Ran the agent (claude -p) for the fix rounds and the final test; logged in `notes/agent_runs.csv`.
  - Agent code, which I review: gates place, lookup, scale; numbered fix rounds; `pilot/tools/price_lookup.py`;
    check-page row filter; `pilot/tools/draw_final_test.py` (draw, redraw, E6 rule; the E6 rule was not used).
  - Built the check pages; typed my chat verdicts, decisions and predictions into the files, with my words quoted.
  - Downloads: tong2019a by script (OIST repository copy); cao2022a in my Chrome (Claude in Chrome, SSRN);
    fan2024a in my Chrome through XMU WebVPN after I logged in myself.
  - Slide skeleton `pilot/slides/` (layout, charts from the eval files, 【】 boxes; no slide text) and a tips
    README from a subagent's search of GitHub.
  - Drafted an English WeChat message to Havid about the agent's status (AI draft; I decide what to send).
  - Explained the checking standard and the source-tier rules.
  - Claude's own mistakes found today: it said the paper-to-cost flow needs two commands (it is one); it said
    principe2026a was not in `source_tiers.csv` (it was, tier 3); gate complete let empty numbers pass although
    the library had a price (I had suggested this check before); the lookup gate listed Príncipe first, so the
    agent took per-cell amounts and zhang2024b rose to about 700 USD2025/m2; its checking standard said "only
    Príncipe after chen2021a", which is not the rule; it estimated 30 to 40 min for a fix round (about 15).
  - It wrote no report, slide or poster text.
