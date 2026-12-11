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
| `raw/2026-12-11/worldbank_EMU_PA.NUS.FCRF.json` | World Bank API, `https://api.worldbank.org/v2/country/EMU/indicator/PA.NUS.FCRF?format=json&per_page=100&date=2010:2025` (euro area, EUR per USD, period average; CLAUDE.md A5); read by `fx.py` into `fx_annual.csv`. Licence CC BY 4.0 [A, CLAUDE.md A6: to confirm] | 2026-12-11 | aaeed6ee8d57960468f6ae9a554e0478ed7ef40695a4fa238c0c7a9609bbc543 |
| `../fulltext/R0031_SI.pdf` (chang2017b supplementary material) | `https://ars.els-cdn.com/content/image/1-s2.0-S0927024817304865-mmc1.pdf` (doi 10.1016/j.solmat.2017.08.038, mmc1); text in `R0031_SI.pages.json` (SI page k = page 11 + k) | 2026-12-11 | c382fdea64f3c655865ebba176e67763759543fd0987cb8f18eef38b17b948dc |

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

## First layer swap: chen2019a (2026-12-11)

`swaps/chen2019a_v1.csv`, run by `run_swap.py tea/swaps/chen2019a_v1.csv` (quote gate first: 8/8 quotes on their
pages). Results in 2025 USD [C, `results/chen2019a_v1_cost.csv`, after the student's check of 2026-12-11]:

| Case | Nominal USD/m2 | P10 | Median | P90 | Median USD/W at 12 % |
|---|---|---|---|---|---|
| Chang 2017 Seq C (no swap) | 121.7 | 116.7 | 144.2 | 187.9 | 1.20 |
| chen2019a with PCBM | 108.0 | 102.4 | 127.0 | 161.5 | 1.06 |
| chen2019a with NMPFP (scenario only) | 92.3 | 91.4 | 107.7 | 132.2 | 0.90 |

What the swap did: removed the mesoporous scaffold step (materials and tool); NiOx by spray instead of TiO2 (same
tool); top ETL by Chang's blade-coat step with P3HT, Li-TFSI and tBP replaced by PCBM or NMPFP. Kept: FTO glass,
Chang's two-step MAPbI3, Ag evaporation, encapsulation, J-box.

Student check, 2026-12-11 (verdicts in chat): sources D1, D4, D5 correct; then these changes:
- PCBM: price 150 (58-360) USD/g and usage 0.104 (0.099-0.109) g/m2 from chang2017b SI Table S8, row "DUT 2-Step"
  (= Sequence C, main text p3) [V]. This replaces the earlier 100 USD/g (inferred from "approximately 10%") and the
  [A] range multipliers. Cost year 2016 (no year stated; 2017 - 1), flag `cost_year_assumed`.
- NiOx: 0.15 USD/m2 [V, dauskardt2022a p62], range +/- 30 % = 0.105-0.195 [A]. The 0.70 USD/m2 of dauskardt2026a
  (PDF p6, printed "Page 5 of 102") is likely the whole layer cost with labour and equipment, so it is not used.
- NMPFP = 1/4 of PCBM is a lab-scale (1 g) ratio: a scenario only, not a factory price.
- Solvent kept as Chang's chlorobenzene for the TEA; an LCA must use chen2019a's o-dichlorobenzene.
- Removing Li-TFSI and tBP (no dopants in chen2019a's ETL): correct, confirmed by the student on chen2019a p3-p4.

- Perovskite: chen2019a makes MAPbI3 by one-step spin coating with a chlorobenzene anti-solvent (PDF p4); the cost
  keeps Chang's scalable two-step route (PbI2 blade coat, laser, MAI dip), flag `lab_process_replaced` (student
  decision). That block is about 2.7 USD2016/m2 = 3.7 USD2025/m2, about 3 % of the PCBM case nominal 108.0 [C, Table 8
  rows and `results/chang2017_seqC_validation_by_step.csv`].

Limits still open:
- NiOx: one materials-only source (nickel nitrate); chen2019a uses nickel acetylacetonate.
- USD per W uses Chang's factory module efficiency 12 % (Table 5), not chen2019a's 0.16 cm2 cell efficiency (13.8 %).

## Input ranges for the sensitivity analysis (2026-12-11)

`make_ranges.py tea/swaps/chen2019a_v1.csv` writes `results/sensitivity/ranges.csv` (CLAUDE.md 4.3 rule 5): one
row per input per case, with nominal, low, high, unit, source and label. Every value is read from the checked
extraction files and the swap table (nothing typed by hand), so the ranges are the ones the Monte Carlo uses.

| Case | Inputs | Varied | Materials | Equipment |
|---|---|---|---|---|
| Chang 2017 Seq C (no swap) | 171 | 154 | 47 | 107 |
| chen2019a, ETL PCBM | 148 | 130 | 32 | 98 |
| chen2019a, ETL NMPFP | 148 | 130 | 32 | 98 |

[C, `make_ranges.py`]. Fixed (no range in the source): usage of FTO glass, glass/EVA and J-box; the Table 5 factory
parameters; the CPI factors.

Added to `chang2017_factory_agent.csv`: module efficiency 12 % (Table 5, PDF p11, "Factory Throughput (MW/year at
12% efficiency) 100"), agent_only until the student checks it.

Choices for the student (and Havid) before the analysis:
- Output USD2025 per m2; efficiency is not an input (Chang gives one value and no range, and says on PDF p4 it
  works in $/m2 because efficiency is uncertain). USD per W is shown as a curve against efficiency [A].
- Distribution: decided by the student (chat, 2026-12-11, "与蒙特卡洛一致"): the same as the Monte Carlo. The
  sampler works on u in [0, 1]; `sensitivity.py` turns u into a value with the inverse of Chang's two half normal.
  [A] u is kept in [0.001, 0.999], because u = 0 or 1 gives an infinite value.
- One input per step for tool inputs, as in the Monte Carlo; column `group` (tool type) allows a grouped analysis.
- About 130 to 154 varied inputs: Morris screening first, then Sobol on the inputs that matter.

Check of `sensitivity.py` against the Monte Carlo (USD2025/m2) [C, 20,000 random u, seed 20261213; `run_swap.cost_case`
with 20,000 draws]:

| Case | Nominal (u = 0.5) | Monte Carlo nominal | P10 / median / P90, sensitivity model | P10 / median / P90, Monte Carlo |
|---|---|---|---|---|
| Chang 2017 Seq C | 121.67 | 121.67 | 116.7 / 144.5 / 190.0 | 116.2 / 144.1 / 189.9 |
| chen2019a PCBM | 107.99 | 107.99 | 102.7 / 126.9 / 161.9 | 102.3 / 126.5 / 161.7 |
| chen2019a NMPFP | 92.30 | 92.30 | 91.5 / 108.0 / 132.4 | 91.1 / 107.5 / 131.8 |


## SALib check and Morris screening (2026-12-11)

SALib 1.6.0 (installed by the student). Ishigami check [C, `ishigami_check.py`, N = 1024, seed 2026]: all six
indices within their confidence interval of the exact values (`results/sensitivity/ishigami_check.csv`).

Morris [C, `run_morris.py`, num_levels 4, r = 50 and 100, seed 20261214]. Range: each input from its P10 to its P90
(u 0.1-0.9) [A]: the sources give only P10 and P90. mu_star is then about the change of the cost when the input
goes from P10 to P90, in USD2025/m2 (hand check: PCBM price (360 - 58) x 0.104 x 1.341 = 42.1; Morris 40.3).
Top 5 (r = 100; the top 10 order changed a little from r = 50, so r = 100 is used):

| Rank | Chang 2017 Seq C | chen2019a PCBM | chen2019a NMPFP (scenario) |
|---|---|---|---|
| 1 | P3HT price 40.5 | PCBM price 40.3 | Evaporator tool cost 25.8 |
| 2 | P3HT usage 39.3 | Evaporator tool cost 25.8 | Evaporator throughput 17.5 |
| 3 | Evaporator tool cost 27.0 | Evaporator throughput 17.5 | NMPFP price 10.1 |
| 4 | Evaporator throughput 18.8 | Glass/EVA/edge seal price 8.1 | Glass/EVA/edge seal price 8.1 |
| 5 | nc-TiO2 ink usage 9.6 | FTO glass price 7.4 | FTO glass price 7.4 |

A first run on u 0.001-0.999 (files `*_tails.csv`) put the Morris end levels at P0.1 and P99.9: the evaporator
throughput fell to 5.9 m2/h and became rank 1 (mu* 108). The P10-P90 range is the main result; the tails run is
kept as a check. The student agreed to the P10-P90 range after an explanation in chat (2026-12-11, "好").

## Sobol indices (2026-12-11)

[C, `run_sobol.py`, seed 20261215]. Top 15 inputs by Morris on their own, plus one group "all other inputs" (so every
input still varies and the variance is the Monte Carlo's). Distribution: Chang's two half normal on u 0.001-0.999,
the same as the Monte Carlo; check on P10-P90 only (`*_p10p90.csv`). N = 1024 and 2048 (CLAUDE.md 4.3): the top
values agree within 0.01 (only small inputs swap places), and where the order changed the 2N result is used.
Figures: `results/figures/sobol_<case>.png`.

| Rank | Chang 2017 Seq C (N 1024) | chen2019a PCBM (N 2048) | chen2019a NMPFP, scenario (N 2048) |
|---|---|---|---|
| 1 | P3HT price 0.34 | PCBM price 0.47 | Evaporator tool cost 0.42 |
| 2 | P3HT usage 0.33 | Evaporator tool cost 0.24 | Evaporator throughput 0.34 |
| 3 | Evaporator tool cost 0.14 | Evaporator throughput 0.19 | NMPFP price 0.05 |
| All other inputs (group) | 0.01 | 0.01 | 0.02 |

(ST, share of the cost variance; confidence intervals in the files.) S1 is close to ST for the top inputs, so they
act mostly alone, not through interactions. The Sobol sample's standard deviation (PCBM case 24.3 USD2025/m2) is a
little below the Monte Carlo's (26.6) because u is cut at 0.001 and 0.999; the mean is the same (130.0).

In plain words (PCBM case): the PCBM price explains about half of the cost uncertainty; the silver evaporator
(its price and its throughput) about 40 %; everything else about 10 %.

## Layer-swap agent (2026-12-11)

`run_swap_agent.py chen2019a` with `pilot/agent/prompt_swap_v1.md` (frozen at this first run). The agent writes the
swap table itself from the device stack, Chang Seq C, `layer_map_v1.csv` and a library of the page texts of the 70
papers we hold. It works in a temporary folder outside the repo; reading /Users is denied and every tool call is
audited (0 outside the workspace), so it could not see our own swap table. Code gates every row (names, quote,
numbers, range), then computes the cost and compares with the student-checked `swaps/chen2019a_v1.csv`.

Result [C, `pilot/out/chen2019a_swap_v1*.{csv,json}`]: 10 rows in 125 s (23 tool calls); 5 rows needs_human_check
(each also flagged by the agent: no range for NiO, lab-scale NMPFP ratio, solvent proxies, assumed price year).

| Evaluation | Match |
|---|---|
| Actions | 6 of 10. Same: scaffold removed, acetylacetone, Li-TFSI and tBP removed, P3HT replaced by PCBM / NMPFP. Different: NiOx (agent: TAA replaced by NiO, ethanol kept as the spray solvent; reference: NiOx line added, TAA and ethanol removed) |
| Numbers | 17 of 24. PCBM and NMPFP: all usage, price and year values match after unit conversion (agent mg and USD/mg). NiO: other source (li2018a factory model, NiO 200 (150-400) USD/kg, 0.667 g/m2, no usage range); line cost 0.175 vs 0.178 USD2025/m2 |
| Cost (nominal, median) | 4 of 4 within 5 %: PCBM 109.4 / 127.8 vs 108.0 / 127.0; NMPFP 93.7 / 109.1 vs 92.3 / 107.7 USD2025/m2. The gap is the ethanol the agent kept |

The agent also found a source we had not used (li2018a) and flagged both solvent differences on its own. One run
on one paper is not an accuracy estimate; the next papers are the test.

## Four unseen device papers, and the changes they led to (2026-12-11)

Papers found by `pilot/tools/search_devices.py` (OpenAlex; shortlist in `pilot/search/README.md`), downloaded with the
student's approval: liang2020a (n-i-p, MoS2 buffer, spiro, Au), arora2019a (carbon, CuSCN), weerasinghe2024a
(roll-to-roll, carbon), remec2025a (p-i-n, 2PACz, C60, SnO2, Cu). Device stacks by `run_pipeline.py 5 ... --stack`,
swap tables by `run_swap_agent.py` (prompt_swap_v1, unchanged). No tool call left the workspace.

Changes to the code after these runs (agent code (Claude); prompt unchanged, so the saved agent outputs were
re-gated and re-costed with `--eval-only`, not re-run):

1. Unit gate: price must be USD/<unit> with usage in the same <unit>. The first runs had EUR prices that the cost
   model read as USD.
2. Currency: a EUR price is converted by code at the World Bank rate of its price year (`fx.py`), flag
   `fx_EUR_to_USD`, after the numbers gate has checked the quoted EUR values.
3. Lower bound: a new line with a missing number is not costed (a replaced item is still removed); the cost is
   then marked LOWER BOUND and the missing lines are listed. weerasinghe2024a now gets a number.
4. One command: `python3 -I pilot/tea/run_paper_tea.py <study_id>` (stack, swaps, gates, cost, and
   `pilot/out/<study_id>_tea_summary.md`).

Cost by the agent (2025 USD, nominal; USD/W at Chang's 12 % module efficiency) [C, `pilot/out/<id>_swap_v1_cost.csv`];
agent outputs, not yet checked by the student:

| Paper, case | USD/m2 nominal (P10-P90) | USD/W | Lower bound |
|---|---|---|---|
| remec2025a | 88.8 (85.9-124.6) | 0.74 | no |
| arora2019a, CuSCN + carbon | 72.1 (75.4-98.6) | 0.60 | no |
| liang2020a, without MoS2 | 157.5 (147.7-259.8) | 1.31 | no (MoS2 case: yes, usage missing) |
| weerasinghe2024a, P3HT + carbon | 90.2 (82.7-143.9) | 0.75 | yes (HTAB price missing) |
| weerasinghe2024a, Au | 413.4 (317.3-826.6) | 3.44 | yes; gold 5 g/m2 to check |

External check: weerasinghe2024a's own model gives about 0.7 USD/W for its devices at 1,000,000 m2 per year, and
below 1 USD/W for the carbon Seq. B (abstract and section "Towards ultra-low-cost manufacturing"; extraction rows not
yet checked; their price year not stated). The agent's 0.75 USD/W (a lower bound, Chang's glass factory, 12 %) is the
same order; it is not a like-for-like comparison (different factory, efficiency 15.5 % in their Seq. B).

Known gap: new process steps (carbon screen printing, ALD SnO2, roll-to-roll) are put into Chang's existing steps,
so their equipment cost is missing and those costs are underestimated. The model cannot add a process step yet.
