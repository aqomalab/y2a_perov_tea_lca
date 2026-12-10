# Planned changes for prompt v3 (draft, 2026-12-10)

Prompt v2 (`prompt_extract_v2.md`, sha256 6279bfc7…6661) is frozen and is not edited. Every change below was
proposed by Claude. On 2026-12-10 the student asked Claude to settle them from the check results; each
"Decision" line says who decided. v3 is frozen at its first run on a paper, as v2 was.

## Where the proposals come from

The student's checks of test set 1 (9 papers, `eval/*_v2_check.csv`) and test set 2 (19 papers,
`eval/*_v2_set2_check.csv`): 189 judged rows, 17 wrong.

- **Errors (17 rows).** 13 of the 17 have the same cause: the agent knew the number was an MSP, an LCOE, a
  materials subtotal, or a cost per module, wrote it as `module_cost` anyway, and flagged it. The flag caught the
  error, but the row was still wrong. Proposals 2 to 4 aim at these (kajal2021a 2, luu2025a 4, chen2021a 1, sharifi2016a 2, pourjafari2022a 4).
- **False alarms (40 rows).** These are correct rows that went to a person only because the agent flagged them
  itself. Claude sorted the 40 by the reason in the agent's note [A, Claude's reading of the notes, not checked by
  the student]:

  | Reason in the note | Rows | Proposal |
  |---|---|---|
  | The paper does not give something (efficiency type, scale for this value), or no doubt is stated | 6 | 1a |
  | PDF text problem the quote gate already checks (unit letter on the next line) | 1 | 1b |
  | Hypothetical case, already a separate case by rule 5 | 1 | 1d |
  | Category written as "other" because the paper's word is not on the list | 1 | 1e |
  | The doubt belongs to another row (li2018a: overhead in `cost_items_included`; dauskardt2026a: scale) | 7 | 1f |
  | A real doubt about this row: two readings, "price" or "previously reported", order taken from another sentence | 18 | keep (rule 8) |
  | "See the other row": the same doubt about the value repeated on a second row | 6 | keep |

  Proposal 1 would remove **16 of the 40** false alarms: 9 by 1a to 1e and 7 by 1f. One wrong row would lose its
  flag under 1f. dauskardt2026a module_cost was flagged for its scale (1 GW vs 100 MW), and its error was the case
  (Figure 81 instead of 80). Code does not catch it. Proposal 7 aims at that error. Every other wrong row keeps
  its flag. The row-by-row list is in `pilot/eval/v3_flag_reasons.csv`
  [A, Claude's reading of the agent's notes, not checked by the student].
- **Caution.** This is a development estimate on the same papers the rules come from. Only a run of v3 on new
  papers can test it. All 29 included papers are already used (28 extracted, hadi2021a not yet), so a fair test of
  v3 needs new full texts.

## 1. Flag only a doubt about this row (proposed)

- **Change:** a new rule 14. Set `needs_human_check` only when you doubt this row's value, unit, case or meaning.
  These are not doubts, so write them in `note` and keep `agent_only`:
  - a. The paper does not give something. That is an answer: write `not stated` or `not_reported`. Examples are an
    efficiency type with no aperture or total area, or no scale for this value (scale has its own row).
  - b. The PDF text is garbled, but the quote is copied exactly as it is in the page text (for example a lost
    minus sign in "US$ m 2", or the unit letter on the next line). The quote gate checks this.
  - c. Several values and their cases are listed in order in the same sentence ("…, respectively"). If the order
    of the cases is in another sentence or table, it is still a doubt, so flag it.
  - d. A hypothetical case written as its own case under rule 5.
  - e. A category written as `other` because the paper's word is not on the allowed list (name it in `note`).
  - f. The doubt is about another field (for example whether overhead is inside the cost, which is
    `cost_items_included`, or the scale, which is `scale`). Flag that row, and in this row's `note` point to it.
- **From:** for example bhati2025a and song2018a `efficiency_type`, dauskardt2026a module_cost "scale not stated",
  liu2025a hypothetical case, sharifi2016a `back_contact`; for 1f, li2018a (6 module_cost rows, all correct, all
  flagged for the overhead question that belongs to `cost_items_included`).
- **Risk:** fewer flags means that a wrong row in these groups reaches the student only through the random
  sample. Code still checks these rows (gates 1 to 4). 1f would have dropped the flag on one wrong row
  (dauskardt2026a, see above).
- **Decision (1a to 1e):** accept. Claude's choice at the student's request, 2026-12-10 (chat: '你能不能直接根据我们之前判断的结果把version完善的好一些'); the student may still change it before the first run.
- **Decision (1f):** accept, together with item 7, which covers the one error 1f would have unflagged. Claude's choice at the student's request, 2026-12-10 (chat: '你能不能直接根据我们之前判断的结果把version完善的好一些'); the student may still change it before the first run.

## 2. A number called a price is not a module cost, anywhere in the paper (proposed)

- **Change:** add to rule 3: if the same number is called an MSP, a selling price or a price anywhere in the paper,
  it is not `module_cost`, even if one sentence calls it a production cost. Write `module_cost` as `not_reported`
  for that case, give the number and both places in `note`, and set `needs_human_check`.
- **From:** kajal2021a (2 rows). Section 3.1 calls 0.21 USD/W a "production cost", but the abstract and Section 3.3
  call it the MSP. The student found it is the MSP (p. 7 formula, 21.07 ¢/W).
- **Code backs this up:** Gate 4 already fails such rows (same number in a pure price context).
- **Decision:** accept. Claude's choice at the student's request, 2026-12-10 (chat: '你能不能直接根据我们之前判断的结果把version完善的好一些'); the student may still change it before the first run.

## 3. LCOE tables and materials subtotals (proposed)

- **Change:** add to rule 12:
  - a. A value from a table or section titled levelised cost (LCOE, LCC per kWh), or with a per-kWh unit, is not
    `module_cost`, even if the text says it covers manufacturing only.
  - b. If the authors call the number a material cost (materials only, bill of materials), it is not
    `module_cost`, even if it is the only cost the study gives. Write `module_cost` as `not_reported` with the
    number in `note`.
- **From:** luu2025a (4 rows: Table 5 is titled "Levelized cost of electricity", and the costs include an inverter
  and transport); chen2021a (1 row) and sharifi2016a (2 rows), both materials only.
- **Option for the student:** the student included materials-only studies so that more studies can be analysed
  (`screening/inclusion_flags.csv`). With 3b alone, their materials cost is only in `note`, not in a column. The
  alternative is a new number field `material_cost_total` (whole-module materials cost, same units as
  `module_cost`), so the value is kept and gated. CLAUDE.md A8 has `material_cost_<layer>` but no total; adding a
  field is a deviation to record, and Havid question 16 is still open.
- **Decision (3a):** accept. Claude's choice at the student's request, 2026-12-10 (chat: '你能不能直接根据我们之前判断的结果把version完善的好一些'); the student may still change it before the first run.
- **Decision (3b):** accept, without a new field: the materials cost stays in `note` of the `not_reported` row, so nothing is lost, and a new field would change CLAUDE.md A8 (Havid, question 16). Claude's choice at the student's request, 2026-12-10 (chat: '你能不能直接根据我们之前判断的结果把version完善的好一些'); the student may still change it before the first run.

## 4. Cost per module: never a bare currency (proposed)

- **Change:** a new rule 15. If the cost is for one module (a piece), the unit is `USD/module` (or `EUR/module`),
  never a bare "$". Give the module area in `note` if the paper prints it. Never divide by the area yourself
  (rule 1).
- **From:** pourjafari2022a (4 rows). The agent wrote "$". The student found the cost is per module, not per area.
- **Needs a units decision:** `USD/module` is not in `units.csv`, so these rows would still fail Gate 3 and go to
  a person. Option A: add `USD/module` and `EUR/module` with plausible ranges. The rows then pass, and harmonising
  them later needs the module area. Option B: keep them off the list, so every per-module cost is checked by a
  person. Claude suggests B for now: only 2 of 28 papers report per-module costs.
- **Decision:** accept rule 15, option B (no per-module units in `units.csv`, so every per-module cost goes to a person). Claude's choice at the student's request, 2026-12-10 (chat: '你能不能直接根据我们之前判断的结果把version完善的好一些'); the student may still change it before the first run.

## 5. Cost year: a year tied to the cost counts (proposed)

- **Change:** rule 7. A sentence that ties the cost to a year ("the manufacturing cost of PSMs in 2024 was
  estimated as 0.57 $ W−1") counts as a stated cost year. A factory start date or a publication year still does
  not count.
- **From:** liu2025a `cost_year`. The student decided on 2026-12-08 that "in 2024" counts as stated (rule gap).
- **Decision:** the student decided on 2026-12-08 ("in 2024" counts). Rule wording by Claude.

## 6. Tandem back contact, and substrate vs front glass (proposed)

- **Change:** add definitions to `fields.csv` and rule 16:
  - a. `back_contact` in a tandem is the rear electrode of the whole module (the last electrode on the side away
    from the sun). A recombination layer or the top contact of the perovskite subcell is not the back contact.
  - b. `substrate` is the layer the cells are deposited on. A front glass added at encapsulation is not the
    substrate.
- **From:** bhati2025b `back_contact` (the student noted a rule gap: it contradicts row 14, where the same layer is
  the front electrode) and bhati2025b `substrate` (the quote was about moving the cost of the encapsulation front
  glass). The substrate row was the one error that neither code nor the agent flagged.
- **Needs care:** changing a definition in `fields.csv` changes what v2 rows mean. So the v3 definitions go in a
  copy, `fields_v3.csv`, and v2 keeps `fields.csv`.
- **Decision:** accept, written in rule 16 of the prompt. `fields.csv` is not changed, so the gates and the v2 rows keep their meaning. Claude's choice at the student's request, 2026-12-10 (chat: '你能不能直接根据我们之前判断的结果把version完善的好一些'); the student may still change it before the first run.

## 7. Scale from the source of the value (proposed)

- **Change:** add to rule 13. If the text and the caption of the figure the value comes from give different
  scales, use the caption's scale for that value, name the figure in `case`, and say both in `note`.
- **From:** dauskardt2026a. The value 36.59 is the sum of the Figure 80 bars, and Figure 80 is at 1 GW. The agent
  named Figure 81 and wrote "scale unclear".
- **Decision:** accept. Claude's choice at the student's request, 2026-12-10 (chat: '你能不能直接根据我们之前判断的结果把version完善的好一些'); the student may still change it before the first run.

## 8. Values printed as a bound (added 2026-12-10)

- **Change:** a new rule 17. If the paper prints a number only as a bound ("exceeds 27 %", "above", "up to",
  "less than"), write the number in `value`, start `case` with "lower bound:" or "upper bound:", and copy the words
  in the quote. Do not flag for this alone.
- **From:** gao2026a `efficiency`. The student judged it correct but noted a rule gap: "exceed 27%" is a lower
  bound, and recording 27 loses that.
- **Decision:** accept. Claude's choice at the student's request, 2026-12-10.

## 9. Deposition: screen printing and other (not changed)

- **From:** zafoschnig2020a, li2018a, kajal2021a. The student noted a rule gap: the `deposition` list has no
  screen printing and no `other`. The gate flags these rows, and the student judged them correct.
- **Not changed:** the list is CLAUDE.md A8's list, so a new value is Havid's decision. Until then the agent writes
  the paper's word and the gate sends the row to a person, as in v2. To ask Havid: add `screen printing` and
  `other` to `deposition`?

## Not proposed

- "See the other row" flags (6 rows) stay: the same doubt really does apply to both values.
- The agent's own wording of notes is not changed. Gate 4 does not read notes, on purpose.
