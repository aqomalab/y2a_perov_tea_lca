# rolston2020a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 1. substrate: glass (agent_only)
- 2. TCO: ITO (agent_only)
- 3. HTL: NiO (agent_only)
- 4. perovskite: Cs0.17FA0.83PbI3 (agent_only)
- 5. ETL: C60 (agent_only)
- 6. interlayer: BCP (agent_only)
- 7. back contact: Ag (agent_only)

## Swaps that need a human check

- [both] replace_item FTO Glass Receipt FTO Glass -> ITO glass (substrate + TCO, bought item): no range in the source; price year assumed (OpenAlex 2025 - 1); layer cost at bhati's reference capacity, not scaled. Chang's step has no other lines, so there is no double count. The paper's factory model sputters ITO itself (p17); decide whether a bought ITO glass is acceptable.
- [both] add_line TiO2 Spray Pyrolysis  -> NiO HTL by spray (aqueous Ni(NO3)2 precursor), layer material cost: The <30 % uncertainty is stated for the input parameters of the transport-layer models, applied here to the materials cost (my reading). Price year assumed (OpenAlex 2022 - 1). Unclear whether the 0.15 USD/m2 includes water/solvent; Chang's TiO2 solvent line is removed, so no double count.
- [both] replace_item Dip coat MAI MAI -> FAI: chang2017b's FAI usage is for its own recipe, where FAI is a minor addition to PbI2 (0.048 g FAI per 0.322 g PbI2, p6), not the main A-site cation; for FA0.83 the usage is probably several times higher (chen2021a, tier 2, gives 1.05 g/m2 for a 1 um Cs0.1FA0.9PbI3 film). Price year assumed (OpenAlex 2017 - 1).
- [both] add_line Dip coat MAI  -> CsI: tier-2 source; catalogue (lab-scale) price; no range; price year assumed (OpenAlex 2021 - 1). Usage is for Cs0.1, not Cs0.17, and has no wastage ([A] proposal, not applied: scale by 0.17/0.1). CsI is poorly soluble in Chang's IPA dip bath; factory route unclear.
- [both] replace_item Coat HTM P3HT -> C60: no range; price year assumed (OpenAlex 2025 - 1); liu2025a's C60 is 30 nm and evaporated, the device has 45 nm; the lab and the paper's factory model evaporate C60, here it is blade coated (layer_map), and Chang's chlorobenzene line is kept as its solvent (usage not checked for C60). Two tier-1 prices differ by ~7x (21.4 vs 160 USD/g).
- [both] add_step   -> : Chang has no interlayer step; tool choice from layer_map (blade coater) rather than the evaporation the paper uses; a separate evaporator would cost much more.
- [both] add_line   -> BCP (bathocuproine): tier-2 source; catalogue (lab-scale) price; no range; price year assumed (OpenAlex 2021 - 1); usage for 6 nm (device 7.5 nm) and without wastage; no solvent line for blade coating (no source in the library).

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| both | 88.88 | 86.33 | 100.66 | 124.52 | 0.741 | no |  |

## The paper's own cost result (prompt_extract_v3, not yet checked)

- 9-step process at 12 m/min linear processing speed (Figure 4E): 36.60 USD/m2 (Section Technoeconomic Analysis of RSPP): "were each calculated based on estimates with a linear processing speed of 12 m/min for the entire process and amounted to $36.60/m2"
- 9-step process at 12 m/min linear processing speed (Figure 4E): 0.23 USD/W (Section Technoeconomic Analysis of RSPP): "Despite these bottlenecks, the full perovskite module cost equates to $0.23/W"
- 100 MW facility, 18% PCE modules: 0.21 USD/W (Section Technoeconomic Analysis of RSPP): "a manufacturing cost of $0.21/W for 18% PCE modules"
- 100 MW facility, 16% PCE modules: 0.23 USD/W (Section Technoeconomic Analysis of RSPP): "a manufacturing cost of $0.21/W for 18% PCE modules, $0.23/ W for 16% PCE modules"
- 100 MW facility, 14% PCE modules: 0.27 USD/W (Section Technoeconomic Analysis of RSPP): "a manufacturing cost of $0.21/W for 18% PCE modules, $0.23/ W for 16% PCE modules, and $0.27/W for 14% PCE modules (Figure S28A)"

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
