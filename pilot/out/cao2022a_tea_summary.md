# cao2022a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 1. substrate: FTO substrate (needs_human_check)
- 2. TCO: FTO (agent_only)
- 3. ETL: SnO2 (agent_only)
- 4. interlayer: KCl (needs_human_check)
- 5. perovskite: (FAPbI3)0.95(MAPbBr3)0.05 (agent_only)
- 5. perovskite (alternative: x=0, FAPbI3): (FAPbI3)1-x(MAPbBr3)x with x=0 (agent_only)
- 5. perovskite (alternative: MAPbI3): MAPbI3 (agent_only)
- 6. interlayer: PEAI (agent_only)
- 7. HTL: Spiro-OMeTAD (agent_only)
- 8. back contact: Au (agent_only)

## Swaps that need a human check

- [both] note FTO Glass Receipt  -> : Paper names only 'FTO substrates', not the base material; FTO on glass assumed.
- [both] replace_item TiO2 Spray Pyrolysis TAA -> SnO2: no range in li2018a; li2018a prices SnO2 itself, while the device uses an SnCl2 precursor converted in situ; price year assumed
- [FAMA_x0.05] add_step   -> : interlayer tool assumed (layer_map: Chang has no such step); also unclear whether KCl is a separate layer or only a surface treatment
- [FAMA_x0.05] add_line   -> KCl: KCl price and usage per m2 missing in library
- [FAMA_x0.05] add_line   -> DI Water: usage per m2 of KCl solvent missing
- [FAPbI3_x0] add_step   -> : interlayer tool assumed; KCl separate layer vs surface treatment unclear
- [FAPbI3_x0] add_line   -> KCl: KCl price and usage per m2 missing in library
- [FAPbI3_x0] add_line   -> DI Water: usage per m2 of KCl solvent missing
- [both] replace_item Perovskite PbI2 coat DMF -> Triethyl phosphate (TEP): TEP price missing in library; usage taken from Chang's DMF usage by assumption
- [both] note Perovskite PbI2 coat  -> : DEE anti-solvent is part of the paper's green-solvent method but has no place in Chang's two-step route and no price in the library
- [FAMA_x0.05] add_line   -> MACl: MACl price and usage per m2 missing in library
- [FAMA_x0.05] add_line   -> MABr (for MAPbBr3): no range; MAPbBr3 costed as MABr; li2018a usage is for its own composition, not x=0.05
- [FAPbI3_x0] add_line   -> MACl: MACl price and usage per m2 missing in library
- [FAPbI3_x0] note Dip coat MAI  -> : The complete gate read the main device's composition (FAPbI3)0.95(MAPbBr3)0.05 from stack.csv for this case; stack.csv row '5. perovskite (alternative: x=0, FAPbI3)' gives x=0. Student to confirm the gate's case mapping.
- [MAPbI3] note Dip coat MAI  -> : stack detail not in the library: MAPbI3 device process details (Figure S6, supplementary) not in library; KCl and PEAI treatments for this device not stated
- [FAMA_x0.05] add_step   -> : interlayer tool assumed; Chang has no such step
- [FAMA_x0.05] add_line   -> PEAI: PEAI price and usage per m2 missing in library
- [FAMA_x0.05] add_line   -> IPA: IPA usage per m2 for PEAI step missing
- [FAPbI3_x0] add_step   -> : interlayer tool assumed
- [FAPbI3_x0] add_line   -> PEAI: PEAI price and usage per m2 missing in library
- [FAPbI3_x0] add_line   -> IPA: IPA usage per m2 for PEAI step missing
- [both] replace_item Coat HTM P3HT -> Spiro-OMeTAD (layer cost): layer cost: unclear whether bhati's Spiro layer cost includes dopants (Li-TFSI, tBP) and chlorobenzene that Chang's step keeps (possible double count); no range
- [both] add_line   -> FK209: FK209 price and usage per m2 missing in library
- [both] add_line   -> Acetonitrile: acetonitrile price and usage per m2 missing in library

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| FAMA_x0.05 | 397.58 | 299.94 | 446.57 | 822.34 | 3.313 | yes | KCl (number missing); DI Water (number missing); Triethyl phosphate (TEP) (number missing); MACl (number missing); PEAI (number missing); IPA (number missing); FK209 (number missing); Acetonitrile (number missing) |
| FAPbI3_x0 | 397.52 | 299.89 | 446.51 | 822.28 | 3.313 | yes | KCl (number missing); DI Water (number missing); Triethyl phosphate (TEP) (number missing); MACl (number missing); PEAI (number missing); IPA (number missing); FK209 (number missing); Acetonitrile (number missing); possible missing material: no material line names a Br source, but the perovskite is (FAPbI3)0.95(MAPbBr3)0.05 |
| MAPbI3 | 395.52 | 297.99 | 444.57 | 820.48 | 3.296 | yes | Triethyl phosphate (TEP) (number missing); FK209 (number missing); Acetonitrile (number missing) |

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
