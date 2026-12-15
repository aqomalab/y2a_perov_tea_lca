# fan2024a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 1. substrate: glass (agent_only)
- 2. TCO: ITO (agent_only)
- 3. HTL: PTAA (agent_only)
- 4. interlayer: OAI (agent_only)
- 5. perovskite: PVSK (Cs/FA/MA mixed-halide lead perovskite) (agent_only)
- 6. interlayer: phenformin hydrochloride (agent_only)
- 7. ETL: C60 (agent_only)
- 8. interlayer: SnO2 (needs_human_check)
- 9. interlayer: ITO (agent_only)
- 10. interlayer: Ti (agent_only)
- 11. back contact: Mo (agent_only)
- 11. back contact (alternative: Ag): Ag (agent_only)
- 10. interlayer (alternative: Au seed): Au (agent_only)

## Swaps that need a human check

- [both] replace_item FTO Glass Receipt FTO Glass -> ITO glass (substrate+TCO): No range in the source (no_range); price year assumed; layer cost at reference capacity, not scaled. Step has no other lines, so no double count.
- [both] replace_item TiO2 Spray Pyrolysis TAA -> PTAA: Tier-2 catalogue price (lab_scale, rule 7a); no range; spray pyrolysis tool for a polymer HTL is the layer_map default, not a demonstrated route.
- [both] replace_item TiO2 Spray Pyrolysis Ethanol -> Chlorobenzene: Solvent usage per m2 for the PTAA layer is assumed equal to Chang's HTM-coat chlorobenzene usage.
- [both] add_step   -> : Chang has no interlayer step; blade coater for a wetting treatment is an assumption.
- [both] add_line   -> n-octylammonium iodide (OAI): OAI price and usage missing in library; DMF solvent for this pass not costed.
- [both] note Perovskite PbI2 coat  -> : DMSO and the 200 uL CB antisolvent are not in the factory route; composition differs from Chang's MAPbI3.
- [both] add_line   -> PbBr2: Tier-2 catalogue price (lab_scale); usage per m2 missing, so the line is not costed until a usage is found.
- [both] replace_item Dip coat MAI MAI -> FAI: CSIRO's FAI usage is for a recipe where FAI is a minor additive to PbI2; this device has FAI:PbI2 = 277:821 mg, so the usage is probably low.
- [both] add_line   -> CsI: Tier-2 catalogue price (lab_scale, rule 7a); no range; usage for chen2021a's 1 um film with 10 % Cs, device has 22.5 mg CsI per mL.
- [both] add_line   -> MABr: No range in source; li2018a usage is for its own perovskite recipe, the device uses only 3.68 mg MABr per mL (likely over-counted).
- [both] add_line   -> MACl: MACl price and usage missing in library.
- [both] add_step   -> : Chang has no passivation step; tool choice assumed.
- [both] add_line   -> phenformin hydrochloride: Phenformin price and usage missing; solvent not costed.
- [both] replace_item Coat HTM P3HT -> C60: No range; device and liu2025a both evaporate C60 (25 nm), but Chang's step is a blade coater: student should decide whether the Evaporator tool fits better.
- [both] note Coat HTM  -> : Chlorobenzene kept only because the factory route is Chang's blade coater; remove it if the step is switched to evaporation.
- [both] add_step   -> : New tool type has null floor area, downtime and staff: step cost is a lower bound.
- [both] add_line   -> SnOx (deposition material): liu2025a deposits SnOx by RPD; the device's ALD precursor TDMASn has no price in the library (chang2020a and bhati2025b name TDMASn as the costliest precursor, without a number), so this may be low.
- [Ti/Mo] note Dip coat MAI  -> : Gate flagged a K source that the device does not contain (probably parsed from 'PVSK'); student to confirm.
- [Ti/Mo] add_step   -> : New tool has null floor area, downtime and staff: lower bound.
- [Ti/Mo] add_line   -> ITO (sputter material): No range; liu2025a's ITO is thicker (top electrode) than this 150 nm buffer, probably over-counted.
- [Ti/Mo] add_step   -> : New tool has null floor area, downtime and staff: lower bound.
- [Ti/Mo] add_line   -> Ti (sputter target): Ti price and usage missing in library.
- [Ti/Mo] replace_item Evaporation of Silver contact Silver -> Mo: Tier-2 price of Mo raw material (for MoS2 synthesis), not a sputter target; usage missing; paper says Mo must be sputtered (high melting point), so Chang's evaporator may be the wrong tool.
- [Ag] note Dip coat MAI  -> : Gate flagged a K source that the device does not contain (probably parsed from 'PVSK'); student to confirm.
- [Ag] add_step   -> : New tool has null inputs; Ag device structure taken from the figure context, check.
- [Ag] add_line   -> ITO (sputter material): No range; liu2025a's ITO thicker than the 150 nm buffer.
- [Ag] note Evaporation of Silver contact  -> : Whether the Ag device has a Ti seed is not stated.
- [Au/Mo] note Dip coat MAI  -> : Gate flagged a K source that the device does not contain (probably parsed from 'PVSK'); student to confirm.
- [Au/Mo] add_step   -> : New tool has null inputs: lower bound.
- [Au/Mo] add_line   -> ITO (sputter material): No range; liu2025a's ITO thicker than the 150 nm buffer.
- [Au/Mo] add_line   -> Gold: Usage for a 3 nm Au seed not in library.
- [Au/Mo] replace_item Evaporation of Silver contact Silver -> Mo: Tier-2 raw Mo price, not a target; usage missing; Mo is sputtered, evaporator may be wrong tool.
- [Mo no ITO buffer] note Dip coat MAI  -> : Gate flagged a K source that the device does not contain (probably parsed from 'PVSK'); student to confirm.
- [Mo no ITO buffer] replace_item Evaporation of Silver contact Silver -> Mo: Tier-2 raw Mo price; usage missing (power-gradient Mo total thickness not stated); evaporator may be wrong tool.
- [Mo no ITO buffer] note Evaporation of Silver contact  -> : Whether a Ti seed is used in the simplified device is not stated.

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| Ag | 100.03 | 97.62 | 111.99 | 136.41 | 0.834 | yes | n-octylammonium iodide (OAI) (number missing); PbBr2 (number missing); MACl (number missing); phenformin hydrochloride (number missing); equipment of step ALD SnO2 buffer (tool 'ALD (bhati2025a Table 3)' not usable); equipment of step Sputter ITO buffer (tool 'Magnetron sputtering (bhati2025a Table 3)' not usable); possible missing material: no material line names a K source, but the perovskite is PVSK (Cs/FA/MA mixed-halide lead perovskite) |
| Au/Mo | 119.76 | 114.89 | 135.96 | 168.32 | 0.998 | yes | n-octylammonium iodide (OAI) (number missing); PbBr2 (number missing); MACl (number missing); phenformin hydrochloride (number missing); equipment of step ALD SnO2 buffer (tool 'ALD (bhati2025a Table 3)' not usable); equipment of step Sputter ITO buffer (tool 'Magnetron sputtering (bhati2025a Table 3)' not usable); Gold (number missing); Mo (number missing); possible missing material: no material line names a K source, but the perovskite is PVSK (Cs/FA/MA mixed-halide lead perovskite) |
| Mo no ITO buffer | 93.89 | 91.36 | 105.62 | 129.04 | 0.782 | yes | n-octylammonium iodide (OAI) (number missing); PbBr2 (number missing); MACl (number missing); phenformin hydrochloride (number missing); equipment of step ALD SnO2 buffer (tool 'ALD (bhati2025a Table 3)' not usable); Mo (number missing); possible missing material: no material line names a K source, but the perovskite is PVSK (Cs/FA/MA mixed-halide lead perovskite) |
| Ti/Mo | 97.35 | 94.83 | 109.09 | 132.5 | 0.811 | yes | n-octylammonium iodide (OAI) (number missing); PbBr2 (number missing); MACl (number missing); phenformin hydrochloride (number missing); equipment of step ALD SnO2 buffer (tool 'ALD (bhati2025a Table 3)' not usable); equipment of step Sputter ITO buffer (tool 'Magnetron sputtering (bhati2025a Table 3)' not usable); equipment of step Sputter Ti seed (tool 'Magnetron sputtering (bhati2025a Table 3)' not usable); Ti (sputter target) (number missing); Mo (number missing); possible missing material: no material line names a K source, but the perovskite is PVSK (Cs/FA/MA mixed-halide lead perovskite) |

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
