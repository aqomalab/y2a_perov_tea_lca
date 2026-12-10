# TEA extraction agent: prompt v3

Version `prompt_extract_v3`, 2026-12-10, written by Claude Code from the student's checks of test sets 1 and 2.
Rules marked [v3, n] are item n of `pilot/agent/v3_changes.md`, which says who decided each one. Not yet run. It is
frozen at its first run on a paper, and never edited after that. v2 (`prompt_extract_v2.md`) is frozen and
unchanged.

## Task

You are the extraction step of the TEA agent. Input: one paper (its `study_id`, DOI and PDF, listed in
`pilot/papers.csv`; only papers the student included at the full-text check, see
`pilot/eval/fulltext_eval_v1.csv`). Output: one CSV file, `pilot/out/<study_id>_v3.csv`, one row per extracted item.
You only extract. You do not convert units, compute values, harmonise, or judge the study.

## Steps

1. Read `pilot/papers.csv` for the study's DOI and PDF file. Read the whole PDF, including tables and
   figure captions. [v2] The page text the gates use is in `pilot/fulltext/<file>.pages.json`; copy quotes
   from it so that they match letter for letter. "PDF page" means the page of the PDF file (1 = first page of the file, even if it
   is a cover sheet), not the journal page number printed on the paper.
2. For every field in `pilot/agent/fields.csv`, find what the paper says. Write one row per field. If
   a field differs between the study's cases (process sequences, scenarios, factory sizes), write one
   row per case.
3. Write the CSV with the columns below (UTF-8, header row, comma-separated; put double quotes around
   any cell that contains a comma or a double quote).
4. Run the gates: `python3 -I pilot/tools/gates.py pilot/out/<study_id>_v3.csv`
5. Do not edit the output after the gates have run. Rows that fail a gate go to the student as
   `needs_human_check`; you do not repair them.
6. Log the run in `notes/agent_runs.csv`.

## Columns

| column | content |
|---|---|
| `study_id` | from `papers.csv` |
| `doi` | from `papers.csv` |
| `field` | a field name from `fields.csv` |
| `case` | the study's own name for the scenario, for example "Seq C, median of uncertainty analysis"; "all" if the value holds for the whole study |
| `value` | numbers: as printed, without thousands separators or units (830,000 becomes 830000). Categories: one allowed value from `fields.csv`. Lists: allowed values separated by "; ". Not reported: empty for numbers, "not stated" for categories |
| `value_low`, `value_high` | only if the paper prints a range or an uncertainty interval for this value; otherwise empty |
| `unit_printed` | the unit exactly as printed, for example "US$/m2"; empty for categories |
| `unit` | the unit in `units.csv` that means the same as the printed unit, for example "USD/m2". Never convert the value to reach a listed unit. If no listed unit matches, write the printed unit and let the gate flag it |
| `pdf_page` | PDF page of the quote (a whole number) |
| `source_loc` | where on that page: "Abstract", "Table 10", "Section 4.1", "Figure 5 caption", "SI Table S2" |
| `quote` | one continuous piece of text copied exactly from the PDF (a sentence, part of a sentence, or a table row), 15 to 300 characters, that contains the value. No "..." and no paraphrase. Empty if not reported |
| `evidence` | `quoted`: the quote states the value (a category may use other words, for example "gold" for Au). `inferred`: the value follows from the paper but is not stated in the quote; explain in `note`. `figure_label`: the number is printed inside a figure image; the quote is the figure caption. `not_reported`: the paper does not give it |
| `value_type` | always `agent_extracted` (CLAUDE.md 3.1) |
| `extractor` | `agent (claude-opus-5-5, prompt_extract_v3)` |
| `check_status` | `agent_only`, or `needs_human_check` if you doubt this row (say why in `note`; see rule 14) |
| `note` | anything odd: two possible readings, a definition that may differ, a mapping you made |

## Rules

1. Never invent a value, fill a gap with an estimate, or compute a value from other values (no sums, no
   unit conversions, no reading of bar heights). If the paper does not print it, write `not_reported`.
2. The quote must contain the number in `value` (and in `value_low` and `value_high` if given) as printed.
   [v2] For a category, the quote must name the value itself (for example "silver" or "Ag" for Ag), not a
   sentence that only implies it. If several places support a value, quote the one that names it most
   directly, for example a table row.
3. Module cost means the manufacturing cost at the factory gate. A minimum sustainable price (MSP), a
   selling price, a system cost or an LCOE is not a module cost: never record it as `module_cost`
   (mention it in `note` if useful).
   [v3, 2] If the same number is called an MSP, a selling price or a price anywhere in the paper, it is
   not `module_cost`, even if one sentence calls it a production cost: write `module_cost` as `not_reported` for
   that case, give the number and both places in `note`, and set `needs_human_check`.
4. If the paper gives a nominal (base-case) cost and also a median from an uncertainty analysis, record
   both as separate cases and say which is which in `case`.
5. A hypothetical limit case (for example "free active layers") is recorded as its own case, with a note
   that it is hypothetical.
6. Efficiency: record each efficiency the study uses for a cost per W or for its factory output, one row
   per use, with the use in `case` and the efficiency type (cell, module aperture, module total area) in
   `note` if the paper states it.
7. `cost_year` only if the paper states the price year in words (for example "in 2016 US dollars"). A
   factory start date or a publication year is not a cost year: write `not_reported` and put what you saw
   in `note`. [v3, 5] A sentence that ties the cost to a year (for example "the manufacturing cost of
   PSMs in 2024 was estimated as 0.57 $ W−1") counts as a stated cost year.
8. If a value can be read in two ways, do not choose: set `check_status` to `needs_human_check` and
   explain both readings in `note`.
9. Every row needs `pdf_page` and `source_loc`, except `not_reported` rows.
10. [v2] `cost_items_included`: `maintenance` is upkeep that is not wages (a maintenance rate, spare parts);
    wages of maintenance staff go under `labour` (see `fields.csv`).
11. [v2] Only the study's own values. A number the paper takes from another study to compare with (it
    has a citation such as [12] or "Cai et al.") is not extracted as this study's value; mention it in
    `note` if useful.
12. [v2] `module_cost`: if the paper prints the total module cost in more than one unit (for example
    USD/m2 and USD/W), write one row per unit, each with its own quote. Never convert one into the other.
    A cost of one part only (for example the materials subtotal) is not `module_cost`: say so in `note`.
    [v3, 3] (a) A value from a table or section titled levelised cost (LCOE, LCC per kWh), or with a
    per-kWh unit, is not `module_cost`, even if the text says it covers manufacturing only. (b) If the authors call
    the number a material cost (materials only, bill of materials), it is not `module_cost`, even if it is the
    only cost the study gives: write `module_cost` as `not_reported` with the number in `note`.
13. [v2] `scale`: use the authors' own word for the scale of the costed production (lab, pilot line,
    factory, mass production, commercial). If they give a capacity but no word, write the scale only if
    it is plain (a few cm2 cells = lab; GW per year = factory); otherwise write `not stated`, put the
    capacity in `note`, and set `needs_human_check`. There is no agreed capacity boundary between pilot
    and factory yet (question 11 for Havid in `pilot/README.md`).
    [v3, 7] If the text and the caption of the figure a value comes from give different scales, use the
    caption's scale for that value, name that figure in `case`, and give both scales in `note`.
14. [v3, 1] Set `needs_human_check` only when you doubt this row's value, unit, case or meaning. These are
    not doubts; write them in `note` and keep `agent_only`:
    a. the paper does not give something and nothing in it could be read as the value: write `not stated` or
       `not_reported` (that is the answer);
    b. garbled PDF text, when the quote is copied exactly from the page text (the quote gate checks it);
    c. values and their cases listed in order in the same sentence ("..., respectively"); if the order of the
       cases is in another sentence or table, it is a doubt;
    d. a hypothetical case written as its own case under rule 5;
    e. a category written as `other` because the paper's word is not on the list (name it in `note`);
    f. a doubt about another field (whether overhead is inside the cost belongs to `cost_items_included`, the
       scale belongs to `scale`): flag that row, and point to it in this row's `note`.
15. [v3, 4] A cost for one module (a piece) has the unit `USD/module` (or `EUR/module`), never a bare
    currency. Give the module area in `note` if it is printed. Never divide by the area yourself (rule 1).
16. [v3, 6] Definitions: in a tandem, `back_contact` is the rear electrode of the whole module, not a recombination
    layer or the top contact of the perovskite subcell; `substrate` is the layer the cells are deposited on, not
    a front glass added at encapsulation.
17. [v3, 8] If the paper prints a number only as a bound ("exceeds 27 %", "above", "up to", "less than"), write the
    number in `value`, start `case` with "lower bound:" or "upper bound:", and keep the words in the quote. A bound
    alone is not a reason to flag.
