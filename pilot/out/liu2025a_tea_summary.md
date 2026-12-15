# liu2025a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 1. substrate: glass (agent_only)
- 2. TCO: FTO (agent_only)
- 3. HTL: NiOx (agent_only)
- 4. perovskite: perovskite (agent_only)
- 5. ETL: C60 (agent_only)
- 6. interlayer: SnOx (needs_human_check)
- 7. back contact: Cu (needs_human_check)
- 8. back contact: ITO (needs_human_check)
- 9. encapsulation: POE (agent_only)
- 10. encapsulation: back glass (agent_only)

## Swaps that need a human check

- [both] note FTO Glass Receipt  -> : Same material, so Chang's line is kept. The paper's own 2024 price (10.0 $/m2, Shandong Jinjing) differs; the student may prefer to swap it in.
- [both] add_line   -> DI Water: Assumes the second clean uses the same chemicals as the first. liu2025a does not list cleaning consumables.
- [both] add_line   -> Ethanol: Assumes the second clean uses the same chemicals as the first.
- [both] add_line   -> Acetone: Assumes the second clean uses the same chemicals as the first. Chang's acetone usage is itself an 'Estimate'.
- [both] remove_step TiO2 Spray Pyrolysis  -> : Deviates from layer_map (HTL p-i-n → TiO2 Spray Pyrolysis). The reason: liu2025a is itself a factory model that uses sputtering, and its NiOx price is per cm3 of sputter target, which does not fit a spray precursor line.
- [both] add_step   -> : The new tool type has null floor, downtime and staff inputs (see new_tools).
- [both] add_line   -> NiOx sputter target: The source gives no range (no_range). Possible range rule [A], not applied: use the spread of other tier-1 NiO costs, e.g. bhati2025a Table 2 NiO 0.158 $/m2.
- [both] note Sputtering of NiOx  -> : UV/plasma activation tool: no cost inputs in the library, so the step is not costed.
- [both] note Perovskite PbI2 coat  -> : Composition is not stated in liu2025a. Slot-die one-step coating is replaced by Chang's two-step route. The student may prefer to replace PbI2/MAI with the paper's single 'Perovskite' line (2.83 g / 0.95 at 0.63 $/g, 2024).
- [both] remove_step Coat HTM  -> : Deviates from layer_map (ETL p-i-n → Coat HTM). The paper's factory evaporates C60, and its usage (50 % utilization) is an evaporation figure.
- [both] add_line   -> C60: No range (no_range). The price unit is printed as '$ g−2' and is read as $/g because that reproduces the 2.16 $/m2 cost.
- [both] add_step   -> : The RPD tool has only power sourced. The step is not fully costed (lower bound). The layer role (interlayer or second ETL) is not named in the paper.
- [both] add_line   -> SnOx target: No range (no_range).
- [both] replace_item Evaporation of Silver contact Silver -> Cu: No range. 8 g/m2 of deposited Cu is far more than a 150 nm film (≈1.3 g/m2 at 8.96 g/cm3); the value is quoted as printed. It is unclear whether Chang's evaporation mask is still needed with P3 laser scribing.
- [both] add_step   -> : The new tool type has null floor, downtime and staff inputs. The order of Cu and ITO in the stack is not stated.
- [both] add_line   -> ITO sputter target: No range (no_range).
- [both] add_line   -> POE encapsulant: No range (no_range).
- [both] add_line   -> Back glass: No range (no_range).
- [both] add_line   -> Butyl rubber edge seal: No range (no_range).
- [both] add_line   -> Al frame: No range. Placed in Ribbon and encapsulate because Chang has no framing step or tool, so framing tool time is not costed.
- [both] note Ribbon and encapsulate  -> : liu2025a Table 1 has no ribbon or solder line; it is unclear whether the paper omitted them or folded them in elsewhere.
- [both] replace_item J-box, test and package J-box -> Junction box: No range (no_range).

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| both | 100.79 | 94.51 | 115.69 | 148.93 | 0.84 | yes | equipment of step Sputtering of NiOx (tool 'Magnetron Sputter' not usable); equipment of step RPD of SnOx (tool 'Reactive Plasma Deposition' not usable); equipment of step Sputtering of ITO (tool 'Magnetron Sputter' not usable) |

## The paper's own cost result (prompt_extract_v3, not yet checked)

- current condition, base case (15 % efficiency, 50 % yield): 0.57 USD/W (Section 3.1): "The total manufacturing cost of the module was estimated to be 0.57 $"
- sensitivity, Fig. 4: 15 % efficiency, 90 % yield: 0.324 USD/W (Section 3.2): "improving the yield from 50% to 90% can significantly reduce the cost from 0.571 to 0.324 $"
- scenario 1 (20 % efficiency, 90 % yield): 0.238 USD/W (Section 3.2): "the condition of scenario 1 is set as an efficiency of 20% and a yield of 90%, the corresponding manufacturing cost is 0.238 $"
- scenario 2, first definition (25 % efficiency, 98 % yield): 0.175 USD/W (Section 3.2): "the condition of scenario 2 is set as an efficiency of 25% and a yield of 98%, the corresponding manufacturing cost is 0.175 $"
- scenario 2 (25 % efficiency, 98 % yield) with zero equipment investment (hypothetical): 0.14 USD/W (Section 3.2): "Even in the scenario 2 with 25% efficiency and 98% yield, the manufacturing cost is 0.14 $"
- current condition (15 % efficiency, 50 % yield) with materials cost reduced to zero (hypothetical): 0.18 USD/W (Section 3.2): "even if the materials cost is reduced to zero, the remaining cost is 0.18 $"
- revised scenario 2 (25 % efficiency, 99.5 % yield, materials −40 %, equipment −50 %, electricity −30 %): 0.1 USD/W (Section 3.2): "the manufacturing cost will be reduced to about 0.1 $"

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
