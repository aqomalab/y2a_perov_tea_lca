# remec2025a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 2. TCO: ITO (agent_only)
- 3. HTL: 2PACz (agent_only)
- 4. perovskite: Cs0.15FA0.85PbI2.55Br0.45 (agent_only)
- 5. ETL: C60 (agent_only)
- 6. interlayer: SnO2 (needs_human_check)
- 7. back contact: Cu (agent_only)
- 8. encapsulation: glass-glass lamination (agent_only)

## Swaps that need a human check

- [both] replace_item FTO Glass Receipt FTO Glass -> ITO glass: No range in source (no_range); price year assumed (publication year printed as 2026 on the page, index lists 2025); bhati value is at 1e6 m2/yr reference capacity, not Chang's factory size.
- [both] replace_item TiO2 Spray Pyrolysis TAA -> 2PACz: Lab-scale catalogue price (about 0.51 USD/m2 vs 0.06 USD/m2 factory-scale MeO-2PACz in bhati2025a); usage from an LCA inventory, no range; price year assumed; spray deposition of a SAM is an assumption.
- [both] note Perovskite PbI2 coat  -> : Composition differs from Chang's MAPbI3 (Cs, FA, Br instead of MA); MAI and PbI2-only lines kept as a proxy.
- [both] replace_item Coat HTM P3HT -> C60: No range in source; price year assumed; li2018a's C60 is a recombination layer in a tandem (usage may differ from a 20–30 nm ETL); C60 is usually evaporated, blade coating assumed. Cross-check: chen2021a p8 gives 59,950 $/kg and 0.05 g/m2 (vendor price); bhati2025a gives C60+SnO 2.29 USD/m2 combined.
- [both] note Coat HTM  -> : Solvent and deposition route for C60/SnO2 are assumptions; if evaporation/ALD is chosen, chlorobenzene should be removed and TDMASn precursor cost considered (bhati2025b p3 names TDMASn as a major p-i-n cost driver).
- [both] add_line   -> SnO2: Chang has no interlayer step (placed in Coat HTM); no range; price year assumed; li2018a's SnO2 is a solution ETM, the device's SnO2 is likely ALD (deposition not stated) whose TDMASn precursor is far costlier.
- [both] replace_item Evaporation of Silver contact Silver -> Cu: No range in source; price year assumed; 9 $/kg is near bulk-metal price, evaporation-grade Cu may cost more (chen2021a p8: 252 $/kg, Kurt J. Lesker sale price, 1.34 g/m2 for 150 nm).

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| both | 88.78 | 85.94 | 100.07 | 124.59 | 0.74 | no |  |

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
