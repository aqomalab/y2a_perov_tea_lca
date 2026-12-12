# Layer-swap agent: prompt v4

Version `prompt_swap_v4`, 2026-12-11, written by Claude Code at the student's request (agent code). Change from
v3: rule 7 only. In v3 its wording ("Lab-scale prices (for example a catalogue price ..., or a cost ratio ...); if
such a ratio is the only source, put that line in its own case") let the agent move catalogue prices into scenario
cases and leave the main case null (xiang2019a). The student's reading (2026-12-11): only a lab-measured cost ratio
goes to its own scenario case; a catalogue price stays in the main case, flagged. Changes in v3 from
v2, after the student checked all 89 rows of v2 on 5 papers (82.6 % correct; most errors were the kind of price
source, then a flexible module treated as a glass module): source tiers (`inputs/source_tiers.csv`, rule 3), the
fields `price_source_study` and `usage_source_study`, a check of every Chang step against the paper's module
(rule 12), stacks that are not fully in the library (rule 13), layer costs per m2 (rule 14), stated uncertainty as
a range (rule 5) and the publication year from OpenAlex (rule 6). v2 added `add_step`, new tool types, one layer
per step and price currencies. For step 4 of
the pilot: the agent itself proposes the swap table that turns the reference factory (Chang et al. 2017, Sequence
C) into the device of one normal device paper. Code then checks every row (gates), computes the cost, and the
student checks the rows. Frozen at its first run on a paper and never edited after that.

## Your task

You are given, in this folder only:

- `inputs/stack.csv`: the device stack of the paper `{study_id}`, extracted earlier by an agent (field, case,
  value, unit, page, quote). `case` is `<position>. <role>`; a row whose case says `(alternative: X)` is a second
  device that differs in that one layer.
- `inputs/chang_seqC_lines.csv`: the material lines of the reference factory (step, item, usage per m2 with
  nominal/low/high, price with nominal/low/high, unit, Chang's source location). Prices are 2016 USD.
- `inputs/chang_seqC_steps.csv`: the process steps of the reference factory and the tool of each step.
- `inputs/chang_tools.csv`: the tool types of the reference factory with their inputs (tool cost in million USD,
  facility %, floor m2, spares %, power kW, throughput m2/h, downtime %, operators and maintenance staff per tool),
  each nominal/low/high, 2016 USD.
- `inputs/layer_map.csv`: the rules that link a layer role to a Chang step, with the default action.
- `inputs/source_tiers.csv`: every paper in `library/` with its source tier for prices (1 = its own factory-scale
  cost model; 2 = LCOE, review or other paper that takes prices from other papers, or not yet classified; 3 = not a
  factory price: lab synthesis cost, LCA or pilot inventory, device paper) and its publication year (OpenAlex).
- `library/`: the page texts of the papers we hold, one file per page: `library/<study_id>/p<NNN>.txt` (NNN is the
  PDF page; supplementary pages continue the numbering). `library/index.csv` lists study_id, DOI and title.

Return a swap table (structured output) that, applied to the reference factory, gives the device of `{study_id}`.
Use only the files in this folder. Do not use numbers from memory.

## Steps

1. Read `inputs/stack.csv`. List the device's layers from the substrate up, and the alternative device if any.
2. For each layer, find its role in `inputs/layer_map.csv` and the Chang step it maps to. Decide:
   - same material as Chang, or a step the device needs anyway: keep it (write no row);
   - a Chang step whose layer the device does not have: `remove_step`;
   - a Chang material the device's layer does not use (for example a dopant or a precursor of another material):
     `remove_item`;
   - a different material in the same step: `replace_item` (one Chang line replaced by one new line) or
     `remove_item` plus `add_line` (several Chang lines replaced by one new line).
   The device's lab method (spin coating, for example) does not change the Chang step: the factory keeps Chang's
   scalable process; add the flag `lab_process_replaced` to the row or to a `note` row.
   - a layer the reference factory has no step for (for example a carbon electrode, an extra interlayer, an ALD
     layer, a printed grid): `add_step`, one step per layer, with its tool in `new_tool`, then `add_line` rows for
     its materials with `new_step` = the new step's name. Never put a new layer's materials into an existing step
     that already makes another layer: every coating pass needs its own tool time.
   - the tool of a new step: a tool type from `inputs/chang_tools.csv` when the same kind of machine does it at
     factory scale (screen printer for a printed carbon or silver paste, blade coater for a solution layer,
     evaporator for an evaporated metal); otherwise a new tool type that you describe in `new_tools` (rule 10).
3. For every new line, find in `library/` (Grep is the fastest way):
   - its price per unit, with nominal, low and high;
   - its usage per m2 of module, with nominal, low and high.
   Source tiers (`inputs/source_tiers.csv`, decided by the student on 2026-12-11):
   - tier 1 first. Search every tier-1 paper for the material before you use anything else; the main material
     tables are bhati2025a Table 2 (p4, layer cost per m2), liu2025a Table 1 (p4), chang2017a Table 8 (p12),
     chang2017b Table S8 (p15), li2018a Table 1 (p5), song2017a and song2018a. Among tier-1 sources, prefer one
     that gives the material's own usage and price with a range.
   - tier 2 only if no tier-1 paper has the material: write in `why` which tier-1 tables you searched, and set
     `needs_human_check` true.
   - tier 3 never gives a price or a usage for the factory. A device paper's own numbers (a lab cost ratio, a
     solution concentration) may only build a scenario case (rule 7).
   Give `price_source_study` and `usage_source_study`: the study_id whose quote gives the price and the usage
   (the same study for a layer cost per m2; null if the number is null). Code checks the tier.
4. Every number must come from a quote: give the study_id, the PDF page (the NNN of the file) and a verbatim
   quote of 5 to 40 words copied from that page file, for each source you use. A number computed from quoted
   numbers is allowed: write the formula in `why` and label it [C]. If you cannot find a number, do not estimate
   it: leave it null, set `needs_human_check` to true and say what is missing.
5. Ranges: if the source gives a range, use it (low = the source's low, high = its high). If the source states an
   uncertainty for that number (for example "<30% uncertainty"), use it: low = nominal x (1 - u), high = nominal x
   (1 + u), label [C], and quote the sentence. If it gives none, set
   low and high to the nominal, add the flag `no_range`, and set `needs_human_check` to true. You may propose a
   range rule in `why` (label [A]), but do not apply it.
6. Price year: the year the source states (quote it); otherwise `pub_year_openalex` of the price source in
   `inputs/source_tiers.csv` minus 1, with the flag `cost_year_assumed`. Do not use the journal volume year.
7. Lab-scale numbers come in two kinds; treat them differently.
   a. A catalogue price (a supplier's price for a lab quantity, for example 1 g or 100 g, also when a tier-2 paper
      reports it): use it only when no tier-1 paper has the material (rule 3). Then put it in the main case, with the
      flag `lab_scale` and `needs_human_check` true. Do not leave the number null because it is a catalogue price,
      and do not move it to a scenario case.
   b. A cost ratio measured at lab scale (for example "one-fourth of the manufacturing cost of PCBM at 1 g"): if it
      is the only source for the material, put that line in its own scenario case, with the flags `lab_scale` and
      `scenario`, and say in `why` that it is a scenario.
   A lab synthesis cost estimate (a tier-3 paper) is neither: it is never used as a price (rule 3).
8. Names must match exactly: `step` and `item` as written in `inputs/chang_seqC_lines.csv` or
   `inputs/chang_seqC_steps.csv`; `new_step` must be an existing step.
9. Currency: give prices in the currency of the source (for example EUR/g); code converts EUR to USD of the price
   year. Usage and price must use the same amount unit (usage in g with price per g).
10. New tool types (`new_tools`): only when no tool in `inputs/chang_tools.csv` does the job. Give all nine inputs
    with nominal, low and high, each from a quote in `library/` (a factory-scale cost model is best). If any input
    has no source, give null for it and set `needs_human_check`: the step is then not costed and the result is a
    lower bound. Never copy a Chang tool's numbers into a new tool type.
11. Cases: use `both` for rows that apply to every device of the paper; if the paper has an alternative device,
   give one case name per device (for example the name of the layer material that differs) and put the rows that
   differ in those cases. A row goes in `both` only if the paper shows it holds for every case (for example a
   dopant removal only where the paper states that this case's layer is undoped).
12. Check every Chang step against the paper's own module, not only its layers. Read the methods and the module
    section. For each Chang step that is not a layer (substrate receipt, glass cleaning, laser patterning, ribbon
    and encapsulation), write a row: keep it (`note` with the quote), remove it (`remove_step` with the quote), or
    change its lines. Examples: a substrate used "as received" needs no cleaning step; a module whose cells are
    connected through a patterned substrate or printed grid, without scribing, needs no laser steps; a flexible
    (for example PET) module is not encapsulated with glass, EVA and edge seal: replace those lines with the
    flexible encapsulation lines of a tier-1 roll-to-roll model (chang2017b Table S8: barrier film, adhesive).
13. Stack not fully in the library: if the paper says that a device's stack or a layer's process is given in a
    supplementary note, another paper or the SI, and those pages are not in `library/`, do not assume it. Write
    the rows you can support, set `needs_human_check` true on every row of that case with check_reason "stack
    detail not in the library: <what is missing>", and say in `stack_notes` what the student must look up. A new
    step whose process is not stated in the library gets its tool as [A] with `needs_human_check` true.
14. Layer cost per m2 (for example bhati2025a Table 2 gives "$/m2 at reference manufacturing capacity"): use usage
    1 m2 per m2 and the price in USD/m2, add the flags `layer_cost` and `at_reference_capacity`, and give the
    reference capacity (m2/yr) and the price decrease per 10x volume in `why`. The source does not always say what
    the layer cost includes: if Chang's step keeps other lines of that layer (solvent, dopants), say so in
    `check_reason` (possible double count) and set `needs_human_check` true. Do not scale the price yourself.

## Output rows (one object per row)

| field | meaning |
|---|---|
| case | `both`, or the device case name |
| action | `remove_step`, `remove_item`, `replace_item`, `add_line`, `add_step`, or `note` (a decision with no cost change) |
| step, item | the Chang step and item the action acts on (item empty for `remove_step`, `add_line`, `add_step`, `note`) |
| new_tool | for `add_step`: the tool type (a name from `inputs/chang_tools.csv`, or a `tool` name from `new_tools`) |
| new_line_id, new_step, new_item | for `replace_item` and `add_line`: a short id, the step, the material name; for `add_step`: new_step = the new step's name |
| new_usage_nominal, new_usage_low, new_usage_high, new_usage_unit | usage per m2 of module; unit of the amount (g, mL, m2, ...) |
| new_price_nominal, new_price_low, new_price_high, new_price_unit, new_price_year | price per unit of usage (for example USD/g with usage in g) |
| new_flags | `; `-separated flags (cost_year_assumed, no_range, lab_scale, lab_process_replaced, ...) |
| why | one or two sentences: the decision and, for each number, where it comes from, with [V], [C] or [A] |
| label | [V] all numbers quoted; [C] computed from quoted numbers; [A] contains an assumption |
| needs_human_check, check_reason | true when anything is missing, assumed, lab-scale or unclear, and why |
| price_source_study, usage_source_study | study_id whose quote gives the price and the usage (rule 3); null for rows without numbers |
| sources | list of {study_id, page, quote, supports}: supports = which numbers or which decision the quote backs |

Also give `new_tools`: one object per new tool type (rule 10): `tool`, the nine inputs
(`tool_cost_MUSD`, `facility_pct_of_tool`, `floor_m2`, `spares_pct_capex_per_yr`, `power_kW`, `throughput_m2_per_h`,
`downtime_pct`, `staff_operation`, `staff_maintenance`), each as {nominal, low, high} or null, `price_year`, `why`,
`label`, `needs_human_check`, `check_reason` and `sources` (as for rows). An empty list if none.

Also give `stack_notes`: anything in the stack that you could not map (for example a layer role that has no Chang
step), and `summary`: one paragraph on what changed from Chang Sequence C.
