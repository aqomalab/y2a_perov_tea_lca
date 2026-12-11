# liang2020a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 1. substrate: glass (agent_only)
- 2. TCO: FTO (agent_only)
- 3. ETL: compact TiO2 (agent_only)
- 4. mesoporous scaffold: mesoporous TiO2 (agent_only)
- 5. perovskite: FA85MA15PbI85Br15 (agent_only)
- 6. interlayer: 2D MoS2 nanoflakes (agent_only)
- 7. HTL: Spiro-OMeTAD (agent_only)
- 8. back contact: Au (agent_only)

## Swaps that need a human check

- [both] replace_item Evaporation of Silver contact Silver -> Gold: The paper prints 'around 20 nm' of Au, which is unusually thin (the stack extraction already flagged a possible typo). If it is ~80-100 nm, use Chang's unscaled 5 (3.3-6.7) g/m2. Linear scaling with thickness assumes the same material utilisation.
- [both] replace_item Coat HTM P3HT -> Spiro-OMeTAD: No range and no stated cost year. It is unclear whether Bhati's 0.817 USD/m2 for the Spiro-OMeTAD HTL also includes dopants and solvent (double counting with Chang's Li-TFSI, tBP, chlorobenzene lines). The value looks low compared with Chang 2020a, which calls Spiro the dominant cost even after a 10-fold $/g reduction.
- [MoS2] add_line   -> MoS2 nanoflakes (liquid-phase exfoliated, IPA dispersion): Usage of MoS2 per m2 is missing (the paper gives only a dispersion up to 3 mg/mL and spin speed, no volume or layer thickness). No price range; cost year assumed. The IPA dispersion solvent (and NMP used in exfoliation) is not costed. 2.58 USD/g is Londono's hydrothermal-type inventory for MoS2, not the LPE route used by Liang.
- [FK209_lab_scenario] add_line   -> FK209 (Co(III) TFSI dopant): Lab-scale (academic small order) price and lab spin-coating usage; no industrial supplier exists per the source. 1.8 g FK209 vs 0.05 g Spiro in the same table looks inconsistent with Liang's 0.03 molar ratio. Price in EUR, needs conversion.
- [both] note Perovskite PbI2 coat  -> : Composition differs from Chang's MAPbI3 (FA, Br); not costed per layer_map v1 rule.

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| FK209_lab_scenario | 249.32 | 239.56 | 276.34 | 351.68 | 2.078 | no |  |
| MoS2 | 157.46 | 147.7 | 184.48 | 259.82 | 1.312 | yes | MoS2 nanoflakes (liquid-phase exfoliated, IPA dispersion) (number missing) |
| no_buffer | 157.46 | 147.7 | 184.48 | 259.82 | 1.312 | no |  |

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
