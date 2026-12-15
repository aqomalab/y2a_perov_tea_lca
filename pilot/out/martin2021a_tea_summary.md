# martin2021a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 1. substrate: PET (agent_only)
- 2. TCO: ITO (agent_only)
- 3. ETL: SnO2 (agent_only)
- 4. perovskite: MAPbI3 (agent_only)
- 5. HTL: NiO (agent_only)
- 6. back contact: Cu (agent_only)
- 7. encapsulation: plastic (lamination) (needs_human_check)

## Swaps that need a human check

- [both] replace_item FTO Glass Receipt FTO Glass -> ITO coated PET: stack detail not in the library: martin2021a's own ITO/PET price and learning rates are in the SI COGS spreadsheet; price year assumed.
- [both] remove_step Glass Cleaning  -> : stack detail not in the library: the SI COGS spreadsheet may list a web-cleaning consumable; none is stated in the main text.
- [both] add_step   -> : new tool has null floor, downtime and staff inputs, so this step is a lower bound.
- [both] remove_item TiO2 Spray Pyrolysis TAA -> : stack detail not in the library: SnO2 ink formulation is in the SI COGS spreadsheet.
- [both] remove_item TiO2 Spray Pyrolysis Acetylacetone -> : stack detail not in the library: SnO2 ink formulation is in the SI COGS spreadsheet.
- [both] remove_item TiO2 Spray Pyrolysis Ethanol -> : stack detail not in the library: SnO2 ink formulation is in the SI COGS spreadsheet.
- [both] add_line   -> SnO2: no range; price year assumed; martin2021a's own SnO2 ink usage is in the SI COGS spreadsheet (not in library); martin deposits SnO2 by slot die + air knife + IPL, not spray pyrolysis.
- [both] add_line   -> DI Water: usage missing: SnO2 ink water volume per m2 is in martin2021a's SI COGS spreadsheet, not in library; line is not costed.
- [both] note TiO2 Spray Pyrolysis  -> : Chang's spray pyrolysis is a hot process applied here to a PET web; student should decide whether a solution-coat tool is more realistic. IPL stations are 75% of martin's equipment cost and are not in this swap.
- [both] note Pattern FTO and TiO2  -> : stack detail not in the library: which layers each of the 3 scribes cuts is not stated in the main text.
- [both] remove_step Scaffold Print  -> : stack detail not in the library: full layer list in SI COGS spreadsheet; main text names only four coated layers.
- [both] note Perovskite PbI2 coat  -> : stack detail not in the library: ink formulation and usages (PbI2, ethanol, DMF, chlorobenzene) are in the SI COGS spreadsheet.
- [both] note Laser pattern PbI2  -> : stack detail not in the library: scribe sequence not stated in main text.
- [both] remove_item Coat HTM Li-TFSI -> : stack detail not in the library: NiO ink formulation is in the SI COGS spreadsheet; the paper does not state the NiO is undoped.
- [both] remove_item Coat HTM tert-butylpyridine -> : stack detail not in the library: NiO ink formulation is in the SI COGS spreadsheet; the paper does not state the NiO is undoped.
- [both] replace_item Coat HTM P3HT -> NiO: usage has no range; price year assumed; martin's NiO ink usage is in the SI COGS spreadsheet (not in library).
- [both] note Coat HTM  -> : stack detail not in the library: NiO ink solvent and volume are in the SI COGS spreadsheet.
- [both] note Laser pattern HTM  -> : stack detail not in the library: scribe sequence not stated in main text.
- [both] replace_item Evaporation of Silver contact Silver -> Cu: no range; price year assumed; martin deposits Cu from a slot-die ink with IPL sintering (Cu ink price not in any tier-1 table), so bulk-Cu price may understate an ink; ink usage in SI COGS spreadsheet.
- [both] note Evaporation of Silver contact  -> : student to decide whether the evaporator (15 MUSD tool) is a fair stand-in for a slot-die + IPL Cu line.
- [both] remove_item Ribbon and encapsulate Glass/Eva/Edge Seal -> : stack detail not in the library: the lamination plastic is not named in the main text.
- [both] add_line   -> Barrier Film: price year assumed; martin's lamination film is not named (SI).
- [both] add_line   -> Adhesive: price year assumed; martin's lamination materials not in library (SI).
- [both] note Ribbon and encapsulate  -> : tabbing materials for an R2R film are not specified in the library; chang2017b uses contact buttons instead for R2R.
- [both] note J-box, test and package  -> : scope: student to decide whether to keep module finishing for comparison with martin's film-only COGS.

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| both | 69.53 | 64.28 | 80.79 | 106.11 | 0.579 | yes | equipment of step Corona discharge treatment (tool 'Corona discharge' not usable); DI Water (number missing) |

## The paper's own cost result (prompt_extract_v3, not yet checked)

- finished module (film COGS plus c-Si balance-of-module cost), GW scale: low end of printed range: 0.14 USD/W (Section 6): "perovskite module cost of $0.14 to $0.20 per watt compared to a finished c-Si module cost of $0.29–$0.43 per watt"
- finished module (film COGS plus c-Si balance-of-module cost), GW scale: high end of printed range: 0.20 USD/W (Section 6): "perovskite module cost of $0.14 to $0.20 per watt compared to a finished c-Si module cost of $0.29–$0.43 per watt"

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
