# Predictions

**W1 start date: 2026-11-09 (Monday).** Exam weeks and holidays do not count as weeks; note them here when they happen.

Write one row before every calculation. Fill in the last two columns after the run.

| Date | Week | What I will run | My prediction (number + unit) | Why I expect this | Result (number + unit) | What surprised me |
|---|---|---|---|---|---|---|
| 2026-11-29 | W3 (competition pilot) | Agent extraction of Chang 2017 with prompt v1, then my hand check of every row | 90 % or more of rows fully correct (number, unit, case and page) | Given in chat before the run; typed by Claude. Student: easy task for agent to read and extract data | 26 of 26 rows correct (100 %) [C, pilot/eval/chang2017a_v1_check.csv, checked 2026-11-29 and 2026-11-30]. One rule gap (row 16: no maintenance option). Development paper, so not a fair test. Typed by Claude | Student: Nothing|
| 2026-12-02 | W4 (competition pilot) | My blind screening check of 50 random records (seed 20261202), compared with the agent's screening (prompt_screen_v1) | 95 % agreement | Given in chat before the check; typed by Claude. Student: I thought it is normal that we have the same decision on the same paper | Agreement 82.0 % for include/unclear/exclude (kappa 0.61); 88.0 % for goes on/dropped (kappa 0.71); 49 blind records: 81.6 % and 87.8 % [C, pilot/tools/screen_agreement.py, 2026-12-04]. 9 disagreements, not yet reconciled. Typed by Claude |student：nothing |
| 2026-12-07 | W5 (competition pilot) | Agent extraction of the 9 included papers (full-text check v1) with prompt_extract_v2, then my check of every row | 85 % of module_cost rows fully correct (value, unit, case and page) | Given in chat before the run; typed by Claude. Student: papers the agent has not seen, so units and cases are easy to get wrong | module_cost 48 of 53 correct (90.6 %); all sampled rows 85 of 93 (91.4 %) [C, pilot/tools/evaluate.py v2, pilot/eval/accuracy_v2.csv, 2026-12-08]. 4 of the 5 wrong module_cost rows are luu2025a LCOE values in EUR/kWh (Havid question 13); 1 is dauskardt2026a #26 (case names Figure 81, should be 80). Typed by Claude |student：nothing |
