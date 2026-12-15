# rolston2021a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 2. TCO: ITO (agent_only)
- 3. HTL: NiO (agent_only)
- 4. perovskite: Cs0.17FA0.83PbI3 (agent_only)
- 5. ETL: C60 (agent_only)
- 6. interlayer: BCP (agent_only)
- 7. back contact: Ag (agent_only)
- 8. encapsulation: polymeric encapsulation, butyl edge seal, and top glass (agent_only)

## Swaps that need a human check

- [both] replace_item FTO Glass Receipt FTO Glass -> ITO glass (substrate+TCO): No range in the source (no_range). The paper's own factory buys bare soda-lime glass and sputters the ITO in-house, which it names as a main cost driver. The bought ITO-glass price includes the supplier's sputtering but not this factory's sputter-tool capex, so the student should decide whether to model in-house ITO sputtering as its own step (no sputter tool data in chang_tools.csv).
- [both] add_line   -> NiO: No range on usage (no_range). li2018a prices NiO material, while the device sprays a Ni(NO3)2 precursor, so precursor cost and yield may differ.
- [both] add_line   -> FAI: The usage is for CSIRO's R2R PbI2+FAI perovskite, not for Cs0.17FA0.83PbI3 made by Chang's dip route. FAI usage per m2 for this composition is not stated in the library.
- [both] add_line   -> CsI: Tier-2 catalogue (lab-scale) price, no range. Usage is for Cs0.1, not Cs0.17, and for a one-step film, not Chang's dip route.
- [both] remove_step Coat HTM  -> : Departs from the layer_map default (ETL top p-i-n -> replace material in Coat HTM). The student should confirm evaporation, which follows the paper's factory model, over blade coating.
- [both] add_line   -> C60: No range in the source (no_range). The tier-1 price varies widely (21.4 USD/g in liu2025a vs 160 USD/g in li2018a).
- [both] add_step   -> : The paper treats C60/BCP as one ETL evaporation step (one of 9 steps), so a separate evaporator step may double-count evaporator capex and tool time for a 7.5 nm layer. The student should decide whether to merge it with the C60 step.
- [both] add_line   -> BCP: Tier-2 catalogue (lab-scale) price, no range. Usage is for 6 nm, not the device's 7.5 nm, and excludes evaporation utilisation.

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| both | 131.2 | 124.64 | 151.89 | 192.9 | 1.093 | no |  |

## The paper's own cost result (prompt_extract_v3, not yet checked)

- 100 MW factory, 2.46 m2 modules, 9-step RSPP process (Figure 2A): 36.50 USD/m2 (Section Cost Modeling for Utility Scale and Lab Scale Pilot Lines): "$36.50/m2 or $0.23/W"
- 100 MW factory, 2.46 m2 modules, 9-step RSPP process (Figure 2A): 0.23 USD/W (Section Cost Modeling for Utility Scale and Lab Scale Pilot Lines): "$36.50/m2 or $0.23/W"
- lab-scale pilot line, 0.1 m2 modules, 4 MW:   (): ""
- lab-scale pilot line, 0.1 m2 modules, 19 MW:   (): ""

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
