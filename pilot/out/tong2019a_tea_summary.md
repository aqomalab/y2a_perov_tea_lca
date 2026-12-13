# tong2019a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 1. substrate: FTO substrate (needs_human_check)
- 2. TCO: FTO (agent_only)
- 3. ETL: TiO2 (agent_only)
- 4. perovskite: CsPbBr3 (agent_only)
- 5. HTL: spiro-OMeTAD (agent_only)
- 6. back contact: Ag (agent_only)
- 6. back contact (alternative: HTL-free carbon): carbon (needs_human_check)

## Swaps that need a human check

- [both] note FTO Glass Receipt  -> : stack detail not in the library: tong2019a experimental section / SI (substrate supplier, glass type) is not in library/; FTO glass assumed as in Chang.
- [both] note Glass Cleaning  -> : stack detail not in the library: substrate cleaning procedure (tong2019a SI / experimental section not in library/).
- [both] note TiO2 Spray Pyrolysis  -> : stack detail not in the library: c-TiO2 deposition method and thickness (SI); carbon device's layers below the perovskite shown only in Fig. 4a.
- [both] note Pattern FTO and TiO2  -> : stack detail not in the library: no module or interconnection reported (lab cells only); laser P1 kept by the layer_map rule.
- [Ag] remove_step Scaffold Print  -> : stack detail not in the library: experimental section / SI not in library/ (confirm no mesoporous layer).
- [carbon] remove_step Scaffold Print  -> : stack detail not in the library: layers below the perovskite of the carbon device (Fig. 4a / SI); check whether it has a mesoporous TiO2 layer.
- [both] replace_item Perovskite PbI2 coat PbI2 -> PbBr2: Catalogue (lab-scale) price from a tier-2 paper, no tier-1 source; no range; usage per m2 missing (case is a lower bound). Also stack detail not in the library: perovskite source amounts (SI).
- [both] replace_item Dip coat MAI MAI -> CsBr: CsBr price and usage missing in library/ (case is a lower bound). Also stack detail not in the library: perovskite source amounts (SI).
- [both] note Perovskite PbI2 coat  -> : Lab vapour process and 350 oC anneal not costed; solvent suitability for PbBr2 and CsBr in Chang's solvents is assumed. Also stack detail not in the library: source amounts and rates (SI).
- [both] note Laser pattern PbI2  -> : stack detail not in the library: no module or interconnection reported; step kept by the layer_map rule.
- [Ag] replace_item Coat HTM P3HT -> Spiro-OMeTAD (HTL layer cost): Layer cost at reference capacity with no range; possible double count, because Chang's Coat HTM step keeps Li-TFSI, tert-butylpyridine and chlorobenzene and bhati2025a does not say what the layer cost includes. Also stack detail not in the library: HTL additives and thickness (SI).
- [Ag] note Coat HTM  -> : stack detail not in the library: HTL additives and method (SI). Possible double count with the spiro layer cost.
- [both] note Laser pattern HTM  -> : stack detail not in the library: no module reported; P2 kept by the layer_map rule. In the carbon case the step name refers to an HTM that is absent.
- [Ag] note Evaporation of Silver contact  -> : stack detail not in the library: Ag thickness and deposition method (SI).
- [carbon] remove_step Coat HTM  -> : stack detail not in the library: carbon device's full stack only in Fig. 4a / SI.
- [carbon] remove_step Evaporation of Silver contact  -> : stack detail not in the library: carbon device's full stack only in Fig. 4a / SI.
- [carbon] add_step   -> : stack detail not in the library: carbon paste application method, cure temperature and thickness (SI). The sinter part of the tool may not suit a low-temperature cure on the perovskite. The P3 isolation method is assumed.
- [carbon] add_line   -> Carbon electrode (layer cost): Layer cost at reference capacity, no range; bhati2025a does not say what it includes (paste only, or also solvent and cure). Also stack detail not in the library: carbon thickness and paste type (SI).
- [both] note Ribbon and encapsulate  -> : stack detail not in the library: no module or encapsulation described; kept by the layer_map rule.
- [both] note J-box, test and package  -> : stack detail not in the library: no module described; kept by the layer_map rule.

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| Ag | 88.84 | 87.04 | 101.45 | 125.21 | 0.74 | yes | PbBr2 (number missing); CsBr (number missing) |
| carbon | 65.61 | 68.21 | 74.89 | 84.16 | 0.547 | yes | PbBr2 (number missing); CsBr (number missing) |

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
