# Layer-swap agent: prompt v2

Version `prompt_swap_v2`, 2026-12-11, written by Claude Code at the student's request (agent code). Changes from
v1, after its runs on 4 unseen device papers: new action `add_step` (a process step the reference factory does not
have, with its tool), new tool types with sourced equipment inputs (`new_tools`), one layer per step, and price
currencies. For step 4 of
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
   Prefer, in this order: a factory-scale cost model that gives the material's own usage and price (with its
   uncertainty range); a factory-scale cost model that gives a price only; anything else. Write in `why` which
   kind of source you used.
4. Every number must come from a quote: give the study_id, the PDF page (the NNN of the file) and a verbatim
   quote of 5 to 40 words copied from that page file, for each source you use. A number computed from quoted
   numbers is allowed: write the formula in `why` and label it [C]. If you cannot find a number, do not estimate
   it: leave it null, set `needs_human_check` to true and say what is missing.
5. Ranges: if the source gives a range, use it (low = the source's low, high = its high). If it gives none, set
   low and high to the nominal, add the flag `no_range`, and set `needs_human_check` to true. You may propose a
   range rule in `why` (label [A]), but do not apply it.
6. Price year: the year the source states; otherwise the source's publication year minus 1 with the flag
   `cost_year_assumed`.
7. Lab-scale prices (for example a catalogue price for 1 g, or a cost ratio measured at lab scale) get the flag
   `lab_scale` and `needs_human_check` true; if such a ratio is the only source, put that line in its own case
   and say in `why` that it is a scenario.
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
   differ in those cases.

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
| sources | list of {study_id, page, quote, supports}: supports = which numbers or which decision the quote backs |

Also give `new_tools`: one object per new tool type (rule 10): `tool`, the nine inputs
(`tool_cost_MUSD`, `facility_pct_of_tool`, `floor_m2`, `spares_pct_capex_per_yr`, `power_kW`, `throughput_m2_per_h`,
`downtime_pct`, `staff_operation`, `staff_maintenance`), each as {nominal, low, high} or null, `price_year`, `why`,
`label`, `needs_human_check`, `check_reason` and `sources` (as for rows). An empty list if none.

Also give `stack_notes`: anything in the stack that you could not map (for example a layer role that has no Chang
step), and `summary`: one paragraph on what changed from Chang Sequence C.
