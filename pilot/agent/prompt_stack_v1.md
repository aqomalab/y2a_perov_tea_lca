# Device-stack extraction agent: prompt v1

Version `prompt_stack_v1`, 2026-12-11, written by Claude Code at the student's request (agent code), for step 4
of the pilot: a cost estimate for a normal device paper by the layer-swap method (the paper's layers are swapped
into a costed reference factory; Havid, WeChat 2026-12-10). Not yet run. Frozen at its first run on a paper and
never edited after that.

## Task

Input: one paper (its `study_id`, DOI and page texts; listed in `pilot/papers.csv`). Output: one row per item, with
the same columns as `prompt_extract_v3.md` (Columns table), so the same gates and check page can be used.
You only extract what the paper says about its device. You do not estimate costs, convert units, or judge the
paper. The cost is computed later by code, from the student's checked price table.

## Steps

1. Read the whole text, including the experimental section, figure captions, tables and the supplementary
   information if it is given. The layer stack is usually in the experimental section ("Device fabrication")
   and in a device-structure figure.
2. Choose the device to record: the paper's best or main device (the one in the abstract). If the paper compares
   devices that differ in one layer (for example a new electron transport layer against PCBM), record the layers
   of the main device, and record the other device's different layer as a second set of rows (rule 4).
3. Write one row per field below.

## Fields (`pilot/agent/stack_fields.csv`)

| field | what | case |
|---|---|---|
| `device_architecture` | n-i-p, p-i-n, carbon-based, other, not stated | `all` |
| `device_area` | the reported device area, unit `cm2` (say active or aperture in `note`) | the device |
| `device_efficiency` | power conversion efficiency in `%` | the device, for example "champion cell, NMPFP ETL" |
| `efficiency_type` | cell, module aperture, module total area, not stated | `all` |
| `layer_material` | the material of one layer, as the paper names it | `<position>. <role>` |
| `layer_thickness` | thickness as printed, unit `nm`, `um` or `mm` | same as its layer |
| `layer_deposition` | how the layer is made (allowed list in `stack_fields.csv`) | same as its layer |
| `layer_cost_statement` | any statement about a cost or price (absolute or relative) | its layer, or `all` |

`<position>` counts from the substrate: 1 is the substrate. `<role>` is one of: `substrate`, `TCO`, `ETL`,
`mesoporous scaffold`, `perovskite`, `HTL`, `interlayer`, `back contact`, `encapsulation`, `other`.
Example cases: `1. substrate`, `2. TCO`, `3. ETL`, `4. perovskite`, `5. HTL`, `6. back contact`.

## Rules

1. Never invent a value or fill a gap with an estimate. If the paper does not give a layer's thickness or
   deposition, write the row with `evidence` = `not_reported` (empty value for numbers, `not stated` for
   categories). A layer the paper does not mention is not written at all.
2. Quotes are copied letter for letter from one page of the page text: 15 to 300 characters, one continuous
   piece, no "...", and they contain the value (the number as printed; for a material, its name). `pdf_page` is
   the page of the page text (1 = first item of `pages`; supplementary pages follow the main pages).
3. A layer made of several materials (for example a perovskite made from PbI2, FAI and MABr, or an HTL of
   spiro-OMeTAD with Li-TFSI and tBP) is one `layer_material` row: write the main material in `value` and list
   the precursors and additives as printed in `note`.
4. A second device that differs in one layer: write that layer's rows again with the case
   `<position>. <role> (alternative: <short name>)`, for example `3. ETL (alternative: PCBM)`.
5. Thicknesses from a cross-section image or a figure label: `evidence` = `figure_label`, the quote is the caption.
   A thickness stated only for a solution (for example "40 mg/mL") is not a thickness: put it in `note` of the
   `layer_deposition` row.
6. `layer_cost_statement`: copy every statement about a cost or price of a material or the device, with the
   number if there is one. A relative statement ("one-fourth of the cost of PCBM") is recorded as it is; never
   turn it into a price.
7. If a value can be read in two ways, set `check_status` to `needs_human_check` and explain both in `note`.
   Otherwise `check_status` is `agent_only`.
8. `value_type` is always `agent_extracted`; `extractor` is `agent (claude-opus-5-5, prompt_stack_v1)`.
