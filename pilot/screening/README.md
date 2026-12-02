# Pilot screening (competition)

| File | What it is |
|---|---|
| `batches/` | The records as given to the agent (JSON Lines); `batch_07_new_abstracts.jsonl` is round 2 |
| `agent_v1/`, `agent_v1_round2/` | The agent's raw decisions (`prompt_screen_v1.md`), never edited |
| `screening_v1.csv` | Merged decisions with gate results (`tools/screen_gates.py`); round 2 replaces round 1 for its records |
| `sample_seed20261202.csv` | The student's blind check sample: 50 of 511 records, simple random, seed 20261202 (`tools/draw_screen_sample.py`), drawn 2026-12-02. Holds no agent decisions |
| `check_page_seed20261202.html` | The check page built from the sample (`tools/make_screen_check_page.py`); open it in a browser |
| `screen_check_seed20261202.csv` | The student's answers, exported from the page (to come) |

**Blind check.** The student must not open `screening_v1.csv`, `agent_v1/` or `agent_v1_round2/` before the check
is exported. One sampled record is not blind: R0019 (Bhati 2025), whose agent decision (include) was shown in chat on
2026-12-01, before the draw. `tools/screen_agreement.py` reports agreement with and without it.
