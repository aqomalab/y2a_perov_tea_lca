# fan2024a: cost estimate by the layer-swap agent (agent output, not yet checked)

## Device stack (prompt_stack_v1)

- 1. substrate: glass (agent_only)
- 2. TCO: ITO (agent_only)
- 3. HTL: PTAA (agent_only)
- 4. interlayer: OAI (agent_only)
- 5. perovskite: PVSK (Cs/FA/MA mixed-halide lead perovskite) (agent_only)
- 6. interlayer: phenformin hydrochloride (agent_only)
- 7. ETL: C60 (agent_only)
- 8. interlayer: SnO2 (needs_human_check)
- 9. interlayer: ITO (agent_only)
- 10. interlayer: Ti (agent_only)
- 11. back contact: Mo (agent_only)
- 11. back contact (alternative: Ag): Ag (agent_only)
- 10. interlayer (alternative: Au seed): Au (agent_only)

## Swaps that need a human check


## Cost (2025 USD) [C, pilot/tea/run_swap_agent.py]

| case | nominal per m2 | P10 | median | P90 | nominal per W at 12 % | lower bound | not costed |
|---|---|---|---|---|---|---|---|

Limits: new process steps (for example carbon printing, ALD, roll-to-roll) are costed with Chang's existing tools only, so their equipment cost is missing [A]; USD/W uses Chang's 12 % module efficiency, not the paper's cell efficiency.
