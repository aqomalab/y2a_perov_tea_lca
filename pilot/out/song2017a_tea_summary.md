# song2017a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 1. substrate: glass (agent_only)
- 2. TCO: ITO (agent_only)
- 3. HTL: NiO (agent_only)
- 4. perovskite: PbI2 and methylammonium iodide (MAI) mixture (needs_human_check)
- 5. ETL: ZnO (agent_only)
- 6. back contact: Al (agent_only)
- 7. encapsulation: lamination film (agent_only)
- 8. encapsulation: glass (agent_only)
- 6. back contact (alternative: Au): Au (agent_only)
- 6. back contact (alternative: Ag): Ag (needs_human_check)
- 6. back contact (alternative: graphite paste): graphite paste (needs_human_check)
- 3. HTL (alternative: P3HT): P3HT (needs_human_check)
- 5. ETL (alternative: PCBM): PCBM (needs_human_check)
- 3. HTL (alternative: spiro-OMeTAD): spiro-OMeTAD (needs_human_check)
- 5. ETL (alternative: TiO2): TiO2 (agent_only)
- 2. TCO (alternative: FTO): FTO (agent_only)
- 3. HTL (alternative: PEDOT:PSS): PEDOT:PSS (needs_human_check)

## Swaps that need a human check

- [both] replace_item FTO Glass Receipt FTO Glass -> ITO glass (substrate + TCO): no_range; cost year assumed; assumption: song2017a sputters ITO itself (tool/energy not in bought price) and its own ITO and glass prices are in ESI Tables S1-S2, not in the library; stack detail not in the library: ITO thickness and glass type (ESI).
- [both] note Glass Cleaning  -> : The step list is in the Fig. 2 flow diagram, which is an image (not in the page text); whether a cleaning step is included cannot be read from the library.
- [both] replace_item TiO2 Spray Pyrolysis TAA -> NiO: usage no_range; cost year assumed; assumption: Song uses screen printing, not spray pyrolysis (tool kept per layer_map); kept Ethanol solvent is an assumption; stack detail not in the library: NiO thickness and paste usage (ESI Table S1).
- [both] note Perovskite PbI2 coat  -> : Song's one-step screen-printing route (PbI2+MAI in DMF/DMSO) differs from Chang's two-step blade + dip route; DMSO not costed; perovskite usage per m2 is in the ESI, not in the library.
- [both] replace_item Coat HTM P3HT -> ZnO nanoparticles: cost year assumed; usage from chang2017b's ZnO ink (Sequence A), not Song's screen-printed ZnO; stack detail not in the library: ZnO thickness and usage (ESI Table S1). The DUT sequence in chang2017b gives 0.146 g/m2 at 0.11 USD/g as an alternative.
- [both] replace_item Coat HTM Chlorobenzene -> Ethanol (ZnO ink solvent): cost year assumed; Song's ZnO paste solvent is not stated in the main text (ESI not in the library).
- [both] replace_item Evaporation of Silver contact Silver -> Al back electrode: no_range; cost year assumed; assumption: Song uses magnetron sputtering, Chang's evaporator tool kept (tool cost/throughput differ); Chang's Mask line kept (possible double count if the layer cost includes masking); stack detail not in the library: Al thickness (ESI).
- [both] note Ribbon and encapsulate  -> : Song's BOM includes an edge-sealing frame; whether Chang's 'Glass/Eva/Edge Seal' line covers a frame is not clear; Song's BOM prices are in the ESI, not in the library.

## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|
| both | 82.8 | 79.85 | 93.98 | 118.64 | 0.69 | no |  |

## The paper's own cost result (prompt_extract_v3, not yet checked)

- reference module (p–i–n), mean with standard deviation: 31.7 USD/m2 (Section 3.1): "The estimated manufacturing cost of the reference module is $31.7 5.5 per m2, which consists of $6.8 1.2 per m2 for processing the perovskite cells and $24.9 4."
- reference module, per Wp at 16% module efficiency:   (): ""

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
