# Planned changes for prompt v2

These are decisions the student makes while checking the v1 output by hand. v1 is saved in commit 53339cc:
`prompt_extract_v1.md`, plus `fields.csv` and `units.csv` as they were when the agent ran. So the v1 run can always
be checked again (for example `git show 53339cc:pilot/agent/fields.csv`). Since that commit, `fields.csv` and
`units.csv` are the v2 draft: each decision below goes into them when it is made. v2 is frozen when it first runs
on a paper.

## 1. Add `maintenance` to the cost items list (2026-11-30)

- **Change:** add `maintenance` to the allowed values of `cost_items_included` in `fields.csv`, and define it in the
  prompt.
- **Decided by:** the student, in chat, while checking row 16 of `eval/chang2017a_v1_check.csv`. Recorded by Claude.
- **Why:** Chang 2017 (10.1002/pip.2871) lists maintenance as a cost item (PDF p. 3, Section 2.1). The paper has
  three kinds of maintenance cost, all on PDF p. 11:
  - maintenance technician wages (USD 9.3 per hour, Table 5);
  - a building and facility maintenance rate (4 % of capex per year, Table 5);
  - spare parts (a % of each tool's capex per year, Table 6).

  None of the seven options in CLAUDE.md A8 clearly fits maintenance, and A8 does not define its options.
- **Definition (student, 2026-11-30):** `maintenance` is upkeep that is not wages, such as the maintenance rate and
  the spare parts in Chang 2017. Wages of maintenance staff stay under `labour`, so `labour` means all wages and
  nothing is counted twice. Claude suggested this; Figure 5a of the paper has a Labour bar but no maintenance bar
  [A, the paper does not say where the wages go].
- **How v1 is judged:** by the v1 rules the agent was given. In row 16 of the Chang check, the agent folded
  maintenance into `overhead` because v1 had no `maintenance` option. The student judged this correct and noted the
  rule gap.
- **Still open:** Havid: should `maintenance` be added to CLAUDE.md A8 as well? Only Havid changes CLAUDE.md. A12
  step 2 (the factory-gate list) and the A14 cost model would then need it too, or a rule that maps it to `overhead`.
- **Status:** in `fields.csv` (v2 draft) since 2026-11-30, with the definition above.

## 2. The quote must name the value (2026-11-30)

- **Change:** add a rule to the v2 prompt: the quote must contain the value itself (the number, or the category
  word such as "Silver"). If several places support a value, quote the one that names it most directly, for example
  a table row, rather than a sentence that only implies it.
- **Decided by:** the student, in chat, while checking row 7 of `eval/chang2017a_v1_check.csv`. Recorded by Claude.
- **Why:** for Seq C's back contact (Ag), the agent quoted a sentence saying Seq C builds on Seq B; it does not name
  silver. The student found that the figures name silver. The most direct quotable place is the Table 4 row
  "Evaporation of Silver contact" (PDF p. 10), whose X marks show which sequences use it; this row is in the PDF
  text, so the quote gate can check it.
- **Status:** rule 2 of `prompt_extract_v2.md`, frozen at its first run 2026-12-07.

## 3. Screening: read the whole abstract for a calculated cost (2026-12-06)

- **Change (screening prompt v2):** before excluding with E2, read the whole abstract for any manufacturing cost the
  study calculated (a number with a cost unit, or "we calculated / estimated the cost"). A device or materials paper
  that also reports its own cost estimate is unclear or include, not E2.
- **Decided from:** the student's blind check of 50 records and the follow-up on the 9 disagreements
  (`eval/screening_final_seed20261202.csv`). The agent wrongly excluded 2 of the 50: R0260 (E2, but the abstract states
  a calculated manufacturing cost in $/m2) and R0374 (E1, but the abstract mentions a detailed cost analysis).
- **Result that led to it:** agent right on 46 of 50 (92.0 %) for include/unclear/exclude and 47 of 50 (94.0 %) for
  goes on/dropped; the student's blind answers were right on 42 of 50 (84.0 %) [C, `tools/screen_final.py`].
- **Status:** done 2026-12-06 as `prompt_screen_v2.md` (rules 6 and 7). Used to re-check the 344 excluded records
  outside the sample, rescue only: 52 moved to unclear (`screening/screening_v2.csv`). Not yet evaluated on a new
  sample, so its accuracy is unknown.

## 4. Only the study's own values (2026-12-07, proposed)

- **Change:** extraction rule 11: a number the paper cites from another study for comparison is not this study's
  value.
- **From:** the full-text check of papers 1 to 10. In `zafoschnig2020a` the 38.8 $/m2 upper bound is from Cai et
  al., not the authors' own; the full-text agent flagged it, but the extraction prompt v1 had no rule for it.
- **Proposed by:** Claude. **Status:** accepted by the student in chat 2026-12-07 (wrote the prediction after reading rules 11 to 13); in `prompt_extract_v2.md`, frozen at its first run 2026-12-07.

## 5. Module cost in every unit printed (2026-12-07, proposed)

- **Change:** extraction rule 12: one `module_cost` row per unit the total cost is printed in (for example USD/m2 and
  USD/W), never converted; a part cost (materials subtotal) is not `module_cost`.
- **From:** the student's full-text check of `liu2025a` (2026-12-07): the total manufacturing cost is in $ W-1, and
  $ m-2 is only the materials table. The student set the cost basis to per W.
- **Proposed by:** Claude. **Status:** accepted by the student in chat 2026-12-07 (wrote the prediction after reading rules 11 to 13); in `prompt_extract_v2.md`, frozen at its first run 2026-12-07.

## 6. Scale: the authors' own word; no capacity boundary yet (2026-12-07, proposed)

- **Change:** extraction rule 13: use the authors' word for the scale; if only a capacity is given and it is not
  plain, write `not stated` with the capacity in `note` and `needs_human_check`.
- **From:** the student's full-text check of `dauskardt2026a` (2026-12-07): the agent wrote factory for a 100 MW
  facility; the student found it is called a pilot line (Fig. 1). Prompt v1 has no capacity boundary.
- **Still open:** Havid sets a boundary, or confirms "the authors' word" (question 11 in `pilot/README.md`).
- **Proposed by:** Claude. **Status:** accepted by the student in chat 2026-12-07 (wrote the prediction after reading rules 11 to 13); in `prompt_extract_v2.md`, frozen at its first run 2026-12-07.
