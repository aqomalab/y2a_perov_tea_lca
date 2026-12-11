# chen2019a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 1. substrate: glass (agent_only)
- 2. TCO: FTO (agent_only)
- 3. HTL: NiOx (agent_only)
- 4. perovskite: MAPbI3 (agent_only)
- 5. ETL: NMPFP (agent_only)
- 5. ETL (alternative: PCBM): PCBM (agent_only)
- 6. back contact: Ag (agent_only)

## Swaps that need a human check

- [both] replace_item TiO2 Spray Pyrolysis TAA -> NiO (HTL, spray pyrolysis): Usage has no range (no_range). Price year assumed. li2018a prices NiO itself, but chen2019a's precursor is nickel acetylacetonate in acetonitrile/ethanol, and no precursor price was found in library/. li2018a's NiO usage might not match a 20 nm film.
- [both] note TiO2 Spray Pyrolysis  -> : Solvent differs (mostly acetonitrile in chen2019a), and no acetonitrile price source was found. Ethanol is kept as a proxy.
- [both] note Coat HTM  -> : Solvent differs: o-dichlorobenzene in the paper, chlorobenzene kept from Chang. No factory-scale o-DCB price was found.
- [PCBM] replace_item Coat HTM P3HT -> PCBM: Price year assumed (journal printed 2018, index says 2017). chang2017b's usage is for an R2R slot-die line on PET, not glass, so check that 104 mg/m2 fits an ~80 nm film.
- [NMPFP] replace_item Coat HTM P3HT -> NMPFP (N-methyl-2-pentyl-[60]fullerene pyrrolidine): Lab-scale cost ratio (1 g) is the only source; this is a scenario, not a factory price. Usage is carried over from PCBM. Price year assumed from chang2017b.

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| NMPFP | 93.71 | 93.01 | 109.11 | 134.65 | 0.781 | no |  |
| PCBM | 109.41 | 104.02 | 127.84 | 164.36 | 0.912 | no |  |

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
