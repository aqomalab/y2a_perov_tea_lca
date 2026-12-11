# Step 4: layer-swap TEA (cost of a device from a normal device paper)

Started 2026-12-11 after Havid's WeChat answer of 2026-12-10 ("Agentic Scientist should can do TEA ... from normal
perovskite solar cell paper"). Agent code (Claude); the student reviews every file and fills the hand sheet.

| File | What |
|---|---|
| `../../hand/chang2017_materials.xlsx` | Hand sheet (student): Chang 2017 material lines, Table 8 (PDF p12), sequences from Table 4 (PDF p10), check against Table 9 (PDF p13) |
| `layer_map_v1.csv` | Draft rules: which Chang 2017 process step each device layer maps to. Every row is [A]; the student decides |
| `model.py` | Cost per m2 and per W in 2025 USD; swaps; Monte Carlo with Chang's two-half-normal inputs (seed 20261211, 5000 runs) |
| `cpi.py`, `cpi_u_annual.csv` | CPI-U annual means from the raw BLS replies; `to_usd2025()` |
| `../agent/prompt_stack_v1.md`, `../agent/stack_fields.csv`, `../tools/stack_gates.py` | Device-stack extraction and its gates (`run_pipeline.py ... --stack`) |
| `../tests/test_tea_model.py` | Toy tests with known answers |

## Raw downloads (never edited)

| File | Source | Date | sha256 |
|---|---|---|---|
| `raw/2026-12-11/bls_cpiu_CUUR0000SA0_2015_2024_post.json` | BLS public API v1, POST `{"seriesid":["CUUR0000SA0"],"startyear":"2015","endyear":"2024"}` to `https://api.bls.gov/publicAPI/v1/timeseries/data/` | 2026-12-11 | 70797af63f8c3a3ff5b12b4735fb86acf4266193d81a7c37ac9cb6bbc625b3be |
| `raw/2026-12-11/bls_cpiu_CUUR0000SA0_2024_2026_post.json` | same, 2024 to 2026 | 2026-12-11 | 4c45ae677b3f1ce74a25b815a4b6ec51d69ab068fb9bc29e3c00815a276a9e03 |

Licence: US government data, public domain [A, confirm] (CLAUDE.md A6).

Notes on the CPI [C, `cpi.py`]:
- The GET form of the API (CLAUDE.md A5) returned only the last three years whatever the start year; the POST form
  returned every year asked for. Recorded here so it is not a surprise later.
- 2025 has 11 monthly values: October 2025 is "-" in the reply. The 2025 annual mean (321.943) is the mean of the
  11 months present. CLAUDE.md A5 allows the mean of the months or the BLS annual average; the student records which.
- 1 USD of 2016 = 1.3414 USD of 2025 [C, `cpi.py`].

## Price year of Chang 2017

Not stated as a year in the text read so far: use 2016 (publication year 2017 minus 1) with the flag
`cost_year_assumed` (CLAUDE.md A5), unless the student finds a stated price year.

## Validation planned

With no swap, the model on the student's Seq C lines (materials, then non-material lines from Tables 5 to 7) must give
Chang's own result: Seq C median 107 USD per m2, P10 87, P90 140 (Table 10, PDF p14) [V], before the CPI step.

## Chang 2017 Seq C rebuild (2026-12-11)

| File | What |
|---|---|
| `chang2017_table8_agent.csv` | Table 8 (PDF p12), 30 material lines; agent-extracted, **student_checked** in chat ("30行都对") |
| `chang2017_factory_agent.csv`, `chang2017_equipment_agent.csv` | Tables 5, 6, 7 (PDF p11-12); agent-extracted, quotes on page 22/22; **student check to come** |
| `chang_coo.py` | Non-material cost per step (depreciation, building, spares, upkeep, labour, electricity). The paper does not print these formulas (they are in its SI excel, which we do not have), so they are a reconstruction; every unstated choice is in `ASSUMPTIONS` [A] |
| `run_chang_validation.py` | Rebuild with no swap, nominal and Monte Carlo, compared with the paper |
| `results/chang2017_seqC_validation*.csv` | Results |

Results [C, `run_chang_validation.py`, paper dollars, no CPI]:

| | Model | Chang 2017 [V] | Difference |
|---|---|---|---|
| Nominal | 90.70 (materials 62.19 + other 28.51) | 90 (PDF p14 text) | +0.8 % |
| Monte Carlo P10 | 87.0 | 87 (Table 10) | 0.0 % |
| Median | 107.5 | 107 (Table 10) | +0.5 % |
| P90 | 140.1 | 140 (Table 10) | +0.1 % |

- If tools are counted as whole numbers (rounded up), the results are 4.7 to 7.5 % higher; the paper's own check
  used fully used tools (PDF p4), so fractional tools are the base [A].
- Ten other seeds give medians of 107.0 to 108.1.
- The close match supports the reconstruction, but it does not prove each [A] formula: two wrong choices could
  cancel. The silver evaporator is the largest non-material item (16.7 of 28.5 USD/m2).
