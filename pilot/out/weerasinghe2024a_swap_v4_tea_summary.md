# weerasinghe2024a (swap_v4, 2026-12-14; the older summary is weerasinghe2024a_tea_summary.md): cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 1. substrate: PET (agent_only)
- 2. TCO: TCE (OPV8) (agent_only)
- 3. ETL: SnO2 (agent_only)
- 4. perovskite: FA0.45MA0.55PbI3 (agent_only)
- 5. interlayer: HTAB (agent_only)
- 6. HTL: P3HT (agent_only)
- 7. back contact: carbon (agent_only)
- 8. other: silver grid (needs_human_check)
- 7. back contact (alternative: Au): Au (needs_human_check)
- 6. HTL (alternative: PPDT2FBT): PPDT2FBT (agent_only)

## Swaps that need a human check

- [both] replace_item FTO Glass Receipt FTO Glass -> Commercial TCE on PET, pre-patterned 13 mm stripes (bought item): The paper does not give the TCE composition, and no library source prices OPV8. The Flextrode-type price is used as the closest tier-1 match (pre-patterned 13 mm stripes on PET); the student should confirm it rather than ITO-PET plus patterning. Au case: stack detail not in the library (Supplementary Note 2).
- [both] remove_step Glass Cleaning  -> : Au case: stack detail not in the library (Supplementary Note 2). For the carbon devices the removal is stated.
- [both] remove_step Pattern FTO and TiO2  -> : Only the HTAB-P3HT/carbon module is shown with this interconnection. PPDT2FBT devices were screening cells on the same patterned TCE. Au case: stack detail not in the library (Supplementary Note 2).
- [both] remove_step Laser pattern PbI2  -> : Only shown for the HTAB-P3HT/carbon module. Au case: stack detail not in the library (Supplementary Note 2).
- [both] remove_step Laser pattern HTM  -> : Only shown for the HTAB-P3HT/carbon module. Au case: stack detail not in the library (Supplementary Note 2).
- [both] remove_item TiO2 Spray Pyrolysis Ethanol -> : Au case: stack detail not in the library (Supplementary Note 2).
- [both] remove_item TiO2 Spray Pyrolysis TAA -> : Au case: stack detail not in the library (Supplementary Note 2).
- [both] remove_item TiO2 Spray Pyrolysis Acetylacetone -> : Au case: stack detail not in the library (Supplementary Note 2).
- [both] add_line TiO2 Spray Pyrolysis  -> SnO2 nanoparticles: No range in the source (no_range), and the cost year is assumed. Au case: stack detail not in the library (Supplementary Note 2).
- [both] note TiO2 Spray Pyrolysis  -> : Chang's spray-pyrolysis tool is a hot-substrate glass process. Whether it can coat a PET web is doubtful, so the student may want a coating tool (Blade Coater and Drier) for this step.
- [both] remove_step Scaffold Print  -> : Au case: stack detail not in the library (Supplementary Note 2).
- [both] add_line Dip coat MAI  -> FAI: Au case: stack detail not in the library (Supplementary Note 2). Otherwise sourced with a range.
- [both] remove_item Ribbon and encapsulate Glass/Eva/Edge Seal -> : The encapsulation details are in Supplementary Note 4, which is not in the library. Au case: stack detail not in the library (Supplementary Note 2).
- [both] add_line Ribbon and encapsulate  -> Barrier Film: Au case: stack detail not in the library (Supplementary Note 2). The paper's own encapsulation materials are in Supplementary Note 4 (not in the library).
- [both] add_line Ribbon and encapsulate  -> Adhesive: Au case: stack detail not in the library (Supplementary Note 2). The paper's own encapsulation materials are in Supplementary Note 4 (not in the library).
- [both] note Ribbon and encapsulate  -> : The paper's module connection and encapsulation are in Supplementary Note 4, not in the library. The student should decide whether ribbon and solder should become chang2017b contact buttons (13.1 pairs at 0.1 USD/pair, Table S8).
- [both] note J-box, test and package  -> : The paper's cost model (Supplementary Note 4) is not in the library, so it is not known whether a J-box is included.
- [P3HT-carbon] replace_item Coat HTM Chlorobenzene -> Dichlorobenzene: Dichlorobenzene price is missing (the line costs zero until the student adds one). The usage is borrowed from Chang's chlorobenzene line.
- [P3HT-carbon] add_step   -> : Chang has no interlayer step. In the lab HTAB and P3HT were coated in one pass with two heads, but the factory step is costed as a separate pass.
- [P3HT-carbon] add_line   -> HTAB (n-hexyl trimethyl ammonium bromide): HTAB price and usage are missing, so the case is a lower bound for this layer.
- [P3HT-carbon] add_step   -> : Chang has no carbon-electrode step. The tool choice (blade coater vs screen printer) is an assumption.
- [P3HT-carbon] add_line   -> Carbon electrode (layer cost): No range (no_range), and the cost year is assumed. The layer cost is not scaled to this factory's capacity. The step has no other lines, so there is no double count.
- [P3HT-carbon] add_line   -> Silver Paste: chang2017b's 6 g/m2 is for a full printed rear metal. This device prints only a grid with 0.2 mm lines, so the usage may be high.
- [PPDT2FBT-carbon] replace_item Coat HTM P3HT -> PPDT2FBT: PPDT2FBT price is missing, and the usage is borrowed from Chang's P3HT line.
- [PPDT2FBT-carbon] replace_item Coat HTM Chlorobenzene -> Dichlorobenzene: Dichlorobenzene price is missing, and the usage is borrowed from Chang's chlorobenzene line.
- [PPDT2FBT-carbon] add_step   -> : Chang has no carbon step. The tool choice is assumed.
- [PPDT2FBT-carbon] add_line   -> Carbon electrode (layer cost): No range, and the cost year is assumed. The layer cost is not scaled to capacity.
- [PPDT2FBT-carbon] add_step   -> : The PPDT2FBT device was only made as screening cells. Whether those had the Ag grid is not stated.
- [PPDT2FBT-carbon] add_line   -> Silver Paste: The grid in this case is assumed (see the add_step row), and the full-rear-metal usage may overstate a grid.
- [PPDT2FBT-carbon] add_line   -> Screens: The grid in this case is assumed.
- [Au] replace_item Evaporation of Silver contact Silver -> Gold: Stack detail not in the library: the Au device's full stack (Supplementary Note 2) and the Seq. A cost model (Supplementary Note 4) are missing.
- [Au] note Coat HTM  -> : Stack detail not in the library: the HTL (possibly doped Spiro-OMeTAD) and any interlayer of the Au device (Supplementary Note 2).

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| Au | 397.86 | 302.73 | 449.92 | 823.18 | 3.315 | no |  |
| P3HT-carbon | 75.58 | 65.16 | 86.77 | 126.23 | 0.63 | yes | Dichlorobenzene (number missing); HTAB (n-hexyl trimethyl ammonium bromide) (number missing) |
| PPDT2FBT-carbon | 50.59 | 48.54 | 58.55 | 71.6 | 0.422 | yes | PPDT2FBT (number missing); Dichlorobenzene (number missing) |

## The paper's own cost result (prompt_extract_v3, not yet checked)

- 1,000,000 m2/yr in Australia, devices of this work (sequence not named): 0.7 USD/W (Abstract): "Based on the devices produced in this work, a cost of ~0.7 USD W−1 is predicted for a production rate of 1,000,000 m² per year in Australia"
- upper bound: Seq B (fully R2R-fabricated device): 1 USD/W (Section Towards ultra-low-cost manufacturing): "The cost for Seq. B is likely to be lower than 1 USD W−1, and Seq. C could be lower than 0.5 USD W−1."
- upper bound: Seq C (not demonstrated, model device): 0.5 USD/W (Section Towards ultra-low-cost manufacturing): "The cost for Seq. B is likely to be lower than 1 USD W−1, and Seq. C could be lower than 0.5 USD W−1."

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
