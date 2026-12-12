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


## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
