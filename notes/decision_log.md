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
