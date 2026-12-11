# arora2019a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 2. TCO: FTO (agent_only)
- 3. ETL: compact TiO2 (agent_only)
- 4. mesoporous scaffold: mesoporous TiO2 (agent_only)
- 5. perovskite: (CsFAMA)Pb(I1−xBrx)3 (agent_only)
- 6. HTL: CuSCN (agent_only)
- 7. back contact: graphitic carbon (agent_only)
- 5. interlayer (alternative: TiO2/SnO2 bilayer): amorphous SnO2 (agent_only)
- 6. HTL (alternative: spiro-MeOTAD): spiro-MeOTAD (agent_only)
- 7. back contact (alternative: Au): Au (agent_only)

## Swaps that need a human check

- [both] replace_item Coat HTM P3HT -> CuSCN: No range; price in EUR (no exchange rate in library); year assumed. 56 g CuSCN per m2 next to 1.6 g diethyl sulfide is physically implausible (the two amounts may be swapped in Zhao's table). Not a factory-scale model.
- [both] replace_item Coat HTM Chlorobenzene -> Diethyl sulfide: Solvent not stated in Arora's main text (SI not in library); no range; EUR; year assumed; the amounts may be swapped with the CuSCN line.
- [both] add_line   -> Graphite (carbon electrode): Chang has no carbon step (tool/throughput of a second print pass not costed); Zhao's carbon layer is thinner than Arora's ~120 um (usage not scaled); no range; EUR; year assumed; Arora's paste composition not stated.
- [both] add_line   -> Carbon black (carbon electrode): Same as graphite line: no Chang step, thickness differs from Arora, no range, EUR, year assumed.
- [both] add_line   -> 2-Methylanisole (carbon paste solvent): The price looks implausibly low for a solvent (check Zhao's table); Arora's paste solvent is unknown; no range; EUR; year assumed.
- [both] add_line   -> Ethylcellulose (carbon paste binder): No range; EUR; year assumed; Arora's binder unknown.
- [both] note Perovskite PbI2 coat  -> : Composition differs from Chang's MAPbI3 (Cs, FA, Br precursors not costed); lab deposition method not stated in Arora's main text.
- [SnO2_interlayer] add_line   -> SnO2 (ALD interlayer): No Chang step for ALD (tool and TDMASn precursor not costed; Bhati 2025 names TDMASn as a top cost driver); Li's SnO2 usage is not for a <5 nm layer; no range; year assumed.
- [thicker_carbon] note Scaffold Print  -> : Carbon usage not scaled to thickness; the Zhao basis thickness is unknown.

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| SnO2_interlayer | 72.15 | 75.4 | 85.09 | 98.66 | 0.601 | no |  |
| main_CuSCN_C | 72.12 | 75.37 | 85.06 | 98.63 | 0.601 | no |  |
| thicker_carbon | 72.12 | 75.37 | 85.06 | 98.63 | 0.601 | no |  |

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
