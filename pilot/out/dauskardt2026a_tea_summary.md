# dauskardt2026a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 1. substrate: glass (agent_only)
- 2. TCO: ITO (agent_only)
- 3. HTL: NiOx (agent_only)
- 4. perovskite: Cs0.17FA0.83PbI3 (needs_human_check)
- 5. ETL: PCBM (agent_only)
- 6. interlayer: BCP (agent_only)
- 7. back contact: silver paste (needs_human_check)
- 8. encapsulation: PIB edge seal with glass (needs_human_check)
- 2. TCO (alternative: conventional): ITO (agent_only)
- 3. HTL (alternative: conventional): PTAA (agent_only)
- 4. perovskite (alternative: conventional): perovskite (agent_only)
- 5. ETL (alternative: conventional): C60 (agent_only)
- 6. interlayer (alternative: conventional): BCP (agent_only)
- 7. back contact (alternative: conventional): Ag (agent_only)

## Swaps that need a human check

- [both] replace_item FTO Glass Receipt FTO Glass -> ITO glass: Bought ITO glass stands in for the paper's in-house CORP / sputtered ITO on bare glass (assumption). The source gives no range. The price year is assumed.
- [both] note Glass Cleaning  -> : I found no substrate-cleaning statement in the library pages. Fig. 82 lists no cleaning step, so check whether the paper's model includes one.
- [open_air] replace_item TiO2 Spray Pyrolysis TAA -> NiO: The usage has no range. li2018a prices NiO material, not the paper's spray-pyrolysis precursor, which the library does not give.
- [open_air] remove_item TiO2 Spray Pyrolysis Acetylacetone -> : The NiO precursor recipe is not in the library.
- [open_air] remove_item TiO2 Spray Pyrolysis Ethanol -> : The NiO precursor recipe is not in the library.
- [conventional] add_line   -> PTAA: This is a tier-2 catalogue price at lab scale with no range, and the price year is assumed. The toluene solvent has no source and is not costed, so the step is a lower bound.
- [both] note Pattern FTO and TiO2  -> : stack detail not in the library: the indirect liftoff scribing mechanism is in another publication. The P1 position differs from Chang's (after ITO, not after the HTL).
- [both] note Laser pattern PbI2  -> : stack detail not in the library: the indirect liftoff mechanism (open-air P2) is not described here.
- [both] note Laser pattern HTM  -> : stack detail not in the library: the indirect liftoff mechanism is not described. Chang places this scribe before the metal; the paper's P3 comes after the Ag.
- [both] add_step   -> : The step comes only from the Fig. 82 bar labels (separate text lines). The tool is assumed to be the same Laser System as P1-P3.
- [open_air] note Perovskite PbI2 coat  -> : The composition is printed only for the thermal-cycling devices (p74). The cost model says only 'RSPP perovskite'.
- [open_air] remove_item Dip coat MAI MAI -> : The composition is printed only for the thermal-cycling devices (p74); confirm it is the RSPP cost-model perovskite.
- [open_air] add_line   -> FAI: The usage is for CSIRO's recipe, where FAI is a minor additive. For FA0.83 as the main A-site cation, the real FAI usage is probably much higher.
- [open_air] add_line   -> CsI: This is a tier-2 catalogue price at lab scale with no range, and the year is assumed. The usage is for Cs0.10 and a 1 µm film, not Cs0.17; it is not scaled.
- [conventional] note Perovskite PbI2 coat  -> : stack detail not in the library: the composition of the conventional-model perovskite is not stated. Cs0.17FA0.83PbI3 (p74) is assumed for it.
- [conventional] remove_item Dip coat MAI MAI -> : stack detail not in the library: the composition of the conventional-model perovskite is not stated. Cs0.17FA0.83PbI3 (p74, thermal-cycling devices) is assumed.
- [conventional] add_line   -> FAI: stack detail not in the library: the conventional perovskite composition is not stated. The usage is for CSIRO's recipe, where FAI is minor, so it is probably too low for an FA-rich perovskite.
- [conventional] add_line   -> CsI: stack detail not in the library: the conventional perovskite composition is not stated. This is a tier-2 catalogue price at lab scale with no range, the year is assumed, and the usage is for Cs0.10 and a 1 µm film.
- [open_air] note Coat HTM Chlorobenzene -> : The chloroform share is not priced separately. Chang's solvent volume (15.4 mL/m2) is kept, not the paper's reduced spray dose.
- [conventional] replace_item Coat HTM P3HT -> C60: The source gives no range and the year is assumed. The paper evaporates C60, but the factory blade-coats it from Chang's chlorobenzene. The printed unit '$ g−2' is read as $/g.
- [both] add_step   -> : The paper sprays or evaporates BCP; the blade coater is a stand-in tool, as layer_map sets for interlayers.
- [both] add_line   -> BCP: This is a tier-2 catalogue price at lab scale with no range, and the year is assumed. The IPA solvent has no sourced usage and is not costed, so the step is a lower bound.
- [open_air] remove_step Evaporation of Silver contact  -> : Two readings on p82: blade-coated Ag paste (stack list, Fig. 82a) or spray-deposited Ag nanowires with an NIR-RTP cure (comparison sentence).
- [open_air] add_step   -> : Same Ag paste vs Ag nanowire conflict. The NIR-RTP cure is not a separate Chang tool.
- [open_air] add_line   -> Silver Paste: The usage is for a screen-printed grid, not a blade-coated full-area paste. The p82 Ag nanowire reading also needs a decision.

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| conventional | 95.66 | 93.47 | 107.82 | 131.31 | 0.797 | no |  |
| open_air | 81.76 | 79.67 | 93.88 | 116.38 | 0.681 | no |  |

## The paper's own cost result (prompt_extract_v3, not yet checked)

- open-air manufacturing, 100 MW (Fig. 82a): 41.91 USD/m2 (Section 7.7): "open-air and conventional models are $41.91 and $76.12 per square meter, respectively"
- conventional manufacturing, 100 MW (Fig. 82b): 76.12 USD/m2 (Section 7.7): "open-air and conventional models are $41.91 and $76.12 per square meter, respectively"
- open-air manufacturing, sensitivity-analysis baseline (Fig. 85): 0.26 USD/W (Section 7.7, sensitivity analysis): "$0.26/WDC. For all analyzed inputs, increases in the input value resulted in increased"
- conventional manufacturing, sensitivity-analysis baseline (Fig. 85): 0.33 USD/W (Section 7.7, sensitivity analysis): "The conventional perovskite manufacturing model is centered at $0.33/WDC. The most"
- previous cost model, baseline architecture with vacuum ITO/ETL/rear electrode (Figure 80/81 baseline): 36.59 USD/m2 (Section 7.7, Previous Cost Modeling): "36% from $36.59/m2 to $23.28/m2 when the ETL and front and rear electrodes have"
- previous cost model, ETL and front/rear electrodes at 45 modules/hour throughput (Figure 81): 23.28 USD/m2 (Section 7.7, Previous Cost Modeling): "36% from $36.59/m2 to $23.28/m2 when the ETL and front and rear electrodes have"

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
