# weerasinghe2024a: cost estimate by the layer-swap agent (agent output, not yet checked)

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

- [both] replace_item FTO Glass Receipt FTO Glass -> Pre-patterned TCE on PET (Flextrode-type, 13 mm stripes): The paper does not give the TCE composition. Flextrode is used as a proxy because it has the same 13 mm stripe pattern. ITO-coated PET (10.8, 6.2-18.2 USD/m2, same table) is the other option. The price year is assumed.
- [both] add_line   -> SnO2 (nanoparticle ETL): The source gives no range. The price year is assumed. The paper uses a bought 15 wt% aqueous colloid, while the li2018a price is for SnO2 raw material.
- [both] note Perovskite PbI2 coat  -> : No FAI line was added. chang2017b Table S8 has an FAI price (1.14, 0.73-1.7 USD/g) that the student can add if composition is costed. The lab slot-die is replaced by Chang's blade and dip coating.
- [both] note Coat HTM  -> : No price for dichlorobenzene is available. The student should decide whether chlorobenzene is an acceptable proxy or supply a DCB price.
- [P3HT_carbon] add_line   -> HTAB solution (1.0 mM in chlorobenzene:IPA 9:1): The price is missing (no HTAB price in library/). Usage is a lab wet-film value without wastage, with no range. Chang has no interlayer step.
- [Au] add_line   -> HTAB solution (1.0 mM in chlorobenzene:IPA 9:1): The price is missing. The Au (Seq. A) device stack is in a supplementary note not available here and may use another HTL (spiro-OMeTAD is listed in Methods).
- [PPDT2FBT] replace_item Coat HTM P3HT -> PPDT2FBT: The price is missing. Usage scales Chang's P3HT line by the concentration ratio (an assumption). The lab-direct value would be 0.010 mL/min / (0.3 m/min x 0.006 m) x 10 mg/mL = 0.056 g/m2 without waste.
- [P3HT_carbon] add_line   -> Carbon electrode (carbon black/graphene ink): No range is given and the price year is assumed (index year 2025 - 1; the page footer shows volume year 2026). The bhati value is about 6 times the zhao2024a pilot inventory. Neither source matches the paper's carbon black/graphene nanoplatelet/EC/PGMEA ink exactly.
- [P3HT_carbon] add_line   -> Silver paste (screen-printed grid): The price year is assumed. chang2017b uses DuPont 5025 paste, while the paper uses PV416, and the grid coverage may differ.
- [PPDT2FBT] add_line   -> Carbon electrode (carbon black/graphene ink): No range is given and the year is assumed. See the P3HT_carbon W5_carbon row for the zhao2024a cross-check.
- [PPDT2FBT] add_line   -> Silver paste (screen-printed grid): The PPDT2FBT comparison was reported only for small cells (TCE/SnO2/perovskite/PPDT2FBT/carbon). Whether a grid is used there is not stated. The price year is assumed.
- [Au] remove_step Scaffold Print  -> : The Seq. A full stack is in a supplementary note not available here. Whether it has a printed grid is not known.
- [Au] replace_item Evaporation of Silver contact Silver -> Gold: The Seq. A device may differ in more than the back contact (the stack note says spiro-OMeTAD may be used). The price year is assumed.

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| Au | 413.4 | 317.27 | 468.78 | 826.64 | 3.445 | yes | HTAB solution (1.0 mM in chlorobenzene:IPA 9:1) (number missing) |
| P3HT_carbon | 90.24 | 82.71 | 104.53 | 143.9 | 0.752 | yes | HTAB solution (1.0 mM in chlorobenzene:IPA 9:1) (number missing) |
| PPDT2FBT | 66.17 | 66.52 | 77.14 | 90.85 | 0.551 | yes | PPDT2FBT (number missing) |

## The paper's own cost result (prompt_extract_v3, not yet checked)

- 1,000,000 m2/yr in Australia, devices of this work (sequence not named): 0.7 USD/W (Abstract): "Based on the devices produced in this work, a cost of ~0.7 USD W−1 is predicted for a production rate of 1,000,000 m² per year in Australia"
- upper bound: Seq B (fully R2R-fabricated device): 1 USD/W (Section Towards ultra-low-cost manufacturing): "The cost for Seq. B is likely to be lower than 1 USD W−1, and Seq. C could be lower than 0.5 USD W−1."
- upper bound: Seq C (not demonstrated, model device): 0.5 USD/W (Section Towards ultra-low-cost manufacturing): "The cost for Seq. B is likely to be lower than 1 USD W−1, and Seq. C could be lower than 0.5 USD W−1."

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
