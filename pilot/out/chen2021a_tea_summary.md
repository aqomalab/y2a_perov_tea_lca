# chen2021a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 1. substrate: glass (agent_only)
- 2. TCO: ITO (agent_only)
- 3. HTL: PTAA (agent_only)
- 4. perovskite: Cs0.1FA0.9PbI3 (agent_only)
- 5. ETL: C60 (agent_only)
- 6. interlayer: BCP (agent_only)
- 7. back contact: Cr (agent_only)
- 8. back contact: Cu (agent_only)
- 9. encapsulation: Gorilla epoxy (agent_only)
- 10. encapsulation: back cover glass (agent_only)

## Swaps that need a human check

- [both] replace_item FTO Glass Receipt FTO Glass -> ITO glass (substrate+TCO, layer cost): No range in the source; price year assumed. Patterning of the ITO is not in this price (the lab substrate was bought prepatterned; Chang's P1 laser step is kept).
- [both] replace_item TiO2 Spray Pyrolysis TAA -> PTAA: Tier-2 catalogue price (lab_scale), no tier-1 source. Usage is the deposited film mass only (no wastage). Lab blade coating is mapped to Chang's spray-pyrolysis tool per layer_map; check the tool. No range; year assumed.
- [both] replace_item TiO2 Spray Pyrolysis Ethanol -> Toluene: Tier-2 retail catalogue price (lab_scale), far above a bulk solvent price. Usage counts only the solution for the dry film mass, with no coating wastage. No range.
- [both] note Pattern FTO and TiO2  -> : The lab substrate was prepatterned (P1 done by the supplier). Decide whether the factory P1 is kept or is in the substrate price.
- [both] note Perovskite PbI2 coat  -> : stack detail not in the library: perovskite coating 'similar to previous studies9' (ref 9 not in library/). Also, Chang's PbI2 usage (1.4 g/m2) is for Chang's film; this paper costs 3.12 g/m2 for a 1 um film.
- [both] replace_item Dip coat MAI MAI -> FAI: chang2017b's FAI usage is for its CSIRO mixed MAI/FAI process, so it may understate FAI for an FA0.9 film (chen2021a costs 1.05 g/m2 for 1 um). Stack detail not in the library: perovskite coating 'similar to previous studies9'.
- [both] add_line   -> CsI: Tier-2 catalogue price (lab_scale); usage is film mass for a 1 um film; no range; year assumed. Stack detail not in the library: perovskite coating 'similar to previous studies9'.
- [both] add_line   -> formamidinium chloride (additive): Missing price and usage for FACl in library/ (the gate's tier-1 match is the FAI reference, not FACl; please confirm). Case is a lower bound. Stack detail not in the library: perovskite coating 'similar to previous studies9'.
- [both] add_line   -> phenylethyl ammonium chloride (additive): Missing price and usage for PEACl (likely negligible). Stack detail not in the library: perovskite coating 'similar to previous studies9'.
- [both] add_line   -> formamidinium hypophosphite (additive): Missing price and usage. Stack detail not in the library: perovskite coating 'similar to previous studies9'.
- [both] replace_item Coat HTM P3HT -> C60: No range. liu2025a's usage is for evaporation (utilisation 0.50), but the step uses Chang's blade coater per layer_map. The '$ g−2' unit in liu2025a is read as $/g (its cost 2.16 = 0.0504*21.4/0.5 confirms this).
- [both] note Coat HTM  -> : Assumed solvent and Chang's usage. If C60 is evaporated in the factory (as in the lab and in liu2025a), remove the chlorobenzene line and move C60 to an evaporator step.
- [both] add_step   -> : Tool assumed per layer_map; the lab evaporates BCP. dauskardt2026a sprays BCP from solution, so a solution route is plausible.
- [both] add_line   -> BCP (bathocuproine): Tier-2 catalogue price (lab_scale); usage is the film mass only; no range; year assumed. No solvent line (no library source for a BCP solvent usage).
- [both] replace_item Evaporation of Silver contact Silver -> Cu+Cr electrode (layer cost): No range; year assumed. It is not stated whether the layer cost includes evaporation losses; Chang's Mask line is kept (possible double count of patterning consumables).
- [both] note Ribbon and encapsulate  -> : Encapsulant is epoxy, not EVA; edge seal and ribbon are not described in the paper.

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| both | 119.16 | 113.69 | 134.66 | 166.85 | 0.993 | yes | formamidinium chloride (additive) (number missing); phenylethyl ammonium chloride (additive) (number missing); formamidinium hypophosphite (additive) (number missing) |

## The paper's own cost result (prompt_extract_v3, not yet checked)

- all:   (): ""

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
