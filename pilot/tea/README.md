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

## Layer-swap agent v2 (2026-12-11)

`prompt_swap_v2` (new action `add_step` with a tool, new tool types with sourced equipment inputs, one layer per
step, prices in their own currency) plus one fix round (`prompt_swap_fix_v2`): code gates the first pass and sends
back only failures the agent can fix by reading again (quote, name, unit, a number not in its quote, range). Honest
gaps (a number not found, a new tool without full data, both flagged) are not sent back and show as LOWER BOUND.
`prompt_swap_fix_v1` was used first and dropped: with it the agent turned failing rows into notes, so a gap vanished
from the cost (arora2019a ALD step). Other code changes: tool gate; names gate checks that a new line's step exists;
new tool costs put into 2016 USD by CPI before Chang's cost-of-ownership model; the audit allows the agent's own
tool-results folder of the same workspace (a first chen2019a v2 run was rejected for reading it).

chen2019a against the student-checked swap table [C, `pilot/out/chen2019a_swap_v2_eval.csv`]:

| | v1 | v2 |
|---|---|---|
| Actions | 6 of 10 | 9 of 9 |
| Numbers | 17 of 24 | 20 of 24 (NiO: per-m2 price without range; PCBM / NMPFP price year 2017 vs 2016) |
| Cost nominal and median within 5 % | 4 of 4 | 4 of 4 (PCBM 107.6 vs 108.0 USD2025/m2) |

One run per version: the change from 6 to 9 actions may be partly run-to-run variation. remec2025a shows that
variation: v1 and v2 chose different sources for ITO glass (12.8 vs 6.4 USD/m2), C60 and Cu, so the cost moved from
88.8 to 81.7 USD2025/m2.

Cost by v2 (2025 USD, nominal; USD/W at Chang's 12 %) [C, `pilot/out/<id>_swap_v2_cost.csv`]; agent outputs, not yet
checked by the student:

| Paper, case | USD/m2 (P10-P90) | USD/W | Lower bound because |
|---|---|---|---|
| chen2019a PCBM | 107.6 (102.2-160.4) | 0.90 | - |
| remec2025a | 81.7 (80.8-119.5) | 0.68 | - |
| arora2019a main (CuSCN + carbon, own print step) | 76.6 (80.3-103.7) | 0.64 | - |
| arora2019a SnO2-ALD | 76.6 | 0.64 | ALD tool data and TDMASn price not in the library |
| liang2020a (Au 5 g/m2 from Chang Table 8) | 410.2 (318.1-815.1) | 3.42 | FK209, MoS2 and IPA usage not found |
| weerasinghe2024a P3HT + carbon | 93.0 (85.2-146.9) | 0.78 | HTAB, its solvent, dichlorobenzene |

To check first: the gold usage (Chang's 5 g/m2 for an evaporated contact; liang2020a's gold is about 20 nm), which
makes the Au cases about 4 times the others. Check page for every row: `pilot/out/swap_check_page_swap_v2.html`
(`pilot/tools/make_swap_check_page.py`).

**Student check of v2 (2026-12-11).** The student judged all 89 rows in chat; Claude typed the verdicts into
`pilot/eval/swap_check_swap_v2.csv` and checked that every quote the student gave is on the page they named.
71 of 86 judged rows correct = 82.6 %; 3 unsure (wait for Havid); 0 missed decisions
[C, `pilot/tools/score_swap_check.py`, `pilot/eval/swap_check_swap_v2_score.csv`]. Per paper: arora2019a 100 %,
remec2025a 93.3 %, liang2020a 90.0 %, chen2019a 83.3 %, weerasinghe2024a 68.6 %. Main error: the source of a price
(10 rows: lab synthesis cost, literature table or pilot-line list chosen while bhati2025a Table 2 gives a factory
value). Second: decisions for a flexible roll-to-roll module (3 rows: glass cleaning, laser scribing and glass
encapsulation kept). Below the 95 % pass level.

## Layer-swap agent v3 (2026-12-11)

The student's rule for price sources (chat, 2026-12-11): a paper's own factory-scale cost model may be used; a
table compiled from other papers only when no such model has the material; a lab synthesis cost or a pilot-line or
LCA inventory never. Claude put each library paper in a tier (`pilot/agent/source_tiers.csv`, [A], to be checked
by the student) with its OpenAlex publication year (`pilot/tools/fetch_pub_years.py`, raw reply
`pilot/tea/raw/2026-12-11/openalex_pub_years.json`, sha256 5099b291fe87ee743fb15231eecc37e86ba62e604c7595d970821a671ef8e64b).
`prompt_swap_v3` adds the tiers, a check of every Chang step against the paper's module (cleaning, laser steps,
flexible encapsulation), stacks not fully in the library, layer costs per m2 and stated uncertainty as a range.
Two code gates: `gate_source` (tier 3 fails, tier 2 warns) and `gate_year` (assumed cost year = OpenAlex year
minus 1). Code fix: removing an equipment-only step (the laser steps) now removes its tool cost.

Sets: dev = the 5 papers of v2 (the rules were written from their errors, so their score is optimistic); test = 3
unseen device papers (rabhi2024a n-i-p Spiro/Au, xiang2019a carbon, penacamargo2020a p-i-n), downloaded
2026-12-11 without their SI. Check pages: `pilot/out/swap_check_page_swap_v3_test.html` (62 rows) and
`..._swap_v3_dev.html` (116 rows). 129 of 175 swap rows are needs_human_check (v2: 58 of 89).

**Student check of the v3 test set (2026-12-11).** All 62 rows judged correct; 2 decisions missed
[C, `pilot/tools/score_swap_check.py swap_v3_test`, `pilot/eval/swap_check_swap_v3_test_score.csv`]. Counting each
missed decision as an error: 62 of 64 = 96.9 %. The xiang2019a miss matters for the cost: its two main cases remove
MAI but add no (null) rows for CsI, NaI and HI, so 74.25 USD2025/m2 is shown as a full cost although the caesium
source and HI are missing (it should be a lower bound). penacamargo2020a: no comparison case without LiF. Only 3
papers: a small test set.

**Gate `complete` (2026-12-11), after the xiang2019a miss.** Case level, in code: every ion of the device's
perovskite (from the agent's stack extraction; iodide not checked) must be named by a material line of the case
(a row with null numbers counts and makes the case a lower bound), and no kept Chang step may lose all its material
lines. A failure goes back to the fix round (`prompt_swap_fix_v3`: add the missing material, with numbers or
null) and is listed as "possible missing material" in the cost. On the 8 v3 papers it flagged only xiang2019a (no
Cs or Na source in the two main cases); the other 7 passed. Fix round v3 on xiang2019a added null CsI and NaI rows,
so both main cases are now LOWER BOUND (74.3 USD2025/m2, CsI and NaI not costed). Limits: it checks names, not
amounts, and only the perovskite. The student's check of xiang2019a was of the version before this round; its row
numbers were renumbered in `pilot/eval/swap_check_swap_v3_test.csv`, and the 3 new rows (16, 17, 19) are unchecked.

**Student check of the 3 fix_v3 rows (2026-12-11).** Rows 16, 17 and 19 (null CsI and NaI) judged wrong_value: rule
7 of `prompt_swap_v3` sends only a lab-measured cost *ratio* to its own scenario case; a catalogue price needs only
`lab_scale` and needs_human_check and may stay in the main case (as in penacamargo2020a). The rule's wording
("Lab-scale prices (... a catalogue price ..., or a cost ratio ...); if such a ratio is the only source ...") let the
agent read it more widely: to be made explicit in the next prompt version. Row 15 (MAI removed, dip step kept)
judged correct: `layer_map_v1` keeps Chang's two-step route for every perovskite. Final v3 test-set score
[C, `score_swap_check.py swap_v3_test`]: 62 of 65 rows correct (95.4 %), 1 missed decision (no case without LiF in
penacamargo2020a); counting it, 62 of 66 = 93.9 %. Before the completeness gate and its fix round: 62 of 64 = 96.9 %
(2 missed). Note: dauskardt2026a p88 (tier 1) shows a CsI cost per g only in a log-scale figure (purchase quantity
vs cost), not as a number: not usable without a figure read.

**v4 on test set 2 (2026-12-12).** `prompt_swap_v4` (rule 7 split: a catalogue price goes in the main case,
flagged; only a lab cost ratio gets its own scenario case) on 3 unseen papers: bouich2022a (MASnI3, Spiro/Au),
zou2022a (carbon, pyridine passivation), zhang2024b (SWCNT electrodes). Student check [C,
`score_swap_check.py swap_v4_test2`]: 78 of 81 judged rows correct (96.3 %), 1 unsure, 3 missed decisions
(78 of 84 = 92.9 %). Prediction: about 95 %. Errors: zhang2024b keeps the perovskite as a `note` ("FA, Cs, Br not
costed") although FAI and MABr are in tier-1 tables; chlorobenzene usage taken from the wrong Chang line; the BCP
catalogue price in chen2021a p8 not used (rule 7a not followed). Missed: inert atmosphere for Sn not in
`not_costed`; solvents and dopants (acetonitrile, Cu nitrate, butanol, IPA, HNO3) only mentioned in check_reason.
Gate weakness found by the student: gate `complete` accepted a `note` row that names the ions, so the zhang2024b
perovskite passed. Rule confirmed by the student: laser steps of Chang Seq C stay for single-cell papers
(a factory makes modules; `layer_map_v1`); 4 verdicts first given the other way were changed.

**Gate `complete` tightened and `layer_map_v2` (2026-12-12).** A `note` now counts for gate `complete` only if it
says the material is not needed, has a quote and does not say "not costed". `layer_map_v2.csv` (student decision
2026-12-12): every ion of the perovskite other than iodide needs a material line (A-site salts in Dip coat MAI,
B-site and lead halides in Perovskite PbI2 coat), with numbers from the source tiers or null; laser steps stay for
single-cell papers. v1 allowed "composition not costed" notes, so earlier verdicts of "correct" on those notes
were right under v1. Re-gating the 11 saved outputs (no agent call): gate `complete` now fails in liang2020a,
arora2019a, remec2025a, penacamargo2020a and zhang2024b, whose cases are now LOWER BOUND. (layer_map_v1's
perovskite row had unquoted commas and read as 8 columns; v2 is written with proper quoting.)

**Fix round with `layer_map_v2` (2026-12-12).** The student chose "补行，跑修错轮" and predicted all 5 papers would
pass. `run_swap_agent.py --refix` ran `prompt_swap_fix_v3` once on each of the 5 papers (the 4 v3 papers from their
`raw_fixv2`; zhang2024b, which already had a fix_v3 round, from `raw_fixv3`, written to the new file
`*_raw_fixv3r2.json` so nothing is overwritten). Result: **5 of 5 pass gate `complete`** [C, logs of the runs]. New rows,
not yet checked by the student (row numbers as on the check pages):

| Paper | New rows | What the agent added |
|---|---|---|
| liang2020a | 9-11 | FAI, PbBr2, MABr (add_line) |
| arora2019a | 7-8 | PbI2 replaced by a whole perovskite layer cost (CsFAMAPbBrI), MAI removed |
| remec2025a | 8, 10, 11 | PbBr2 (add_line), MAI -> FAI (replace_item), CsI (add_line) |
| penacamargo2020a | 11-14 | CsI, FAI, PbBr2, MABr (add_line) |
| zhang2024b | 8-10 | CsI, PbBr2, FAI (add_line) |

The student's earlier verdicts in `eval/swap_check_swap_v3_test.csv` (penacamargo2020a rows 11+ -> +4) and
`eval/swap_check_swap_v4_test2.csv` (zhang2024b rows 8+ -> +3) were renumbered by matching case, action, step and
item; verdicts unchanged, each note says the old number. Scores are unchanged until the student checks the new rows.
The check pages (`out/swap_check_page_swap_v3_dev.html`, `_v3_test.html`, `_v4_test2.html`) were rebuilt.
arora2019a's whole-layer cost is a different route from layer_map_v2 (one line per ion): the student decides.

**Student's check of the 15 fix-round rows, and gates `place` and `lookup` (2026-12-12).** The student judged the 15
rows (pages `out/swap_check_page_swap_v3_fix1212.html`, `_v4_fix1212.html`; verdicts typed by Claude from the chat
into `eval/swap_check_swap_v3_fix1212.csv`, `_v4_fix1212.csv`, and merged into the dev and test files): 5 of 11
judged rows correct (45 %), 4 PbBr2 rows unsure (open question: is principe2026a, tier 3 in `source_tiers.csv`,
really tier 2? Its Table 9 p15 has Sigma/TCI retail prices, PbBr2 68 EUR per 5 g, 2024). Test set 1 is now 63/68 =
92.6 %, test set 2 79/83 = 95.2 % [C, `tools/score_swap_check.py`]. Every error was one of two kinds: an A-site salt
put in the PbI2 coat (layer_map_v2 says Dip coat MAI), or a price left empty although a tier-1 or tier-2 table row
in the library has it (MABr in li2018a p5; CsI in chen2021a p8; the same chen2021a CsI price was used in
penacamargo2020a #11 but not in remec2025a #11). Fault: gate `complete` only checked that a line exists, and fix_v3
allowed null. Two code gates were added in `run_swap_agent.py`: **place** (a precursor salt in one of the two
perovskite steps must be in its layer_map_v2 step) and **lookup** (a precursor salt with an empty price fails when
a tier-1 page, else a tier-2 page, has it in a table row; only a warning when `why` names that page). On the 11 saved
outputs (`--eval-only`): 9 of 9 known errors of these kinds caught, 0 of 216 rows judged correct flagged. This is a
development result (the gates were written from these errors). Evidence tool for the student:
`tools/price_lookup.py` (looser search, prints the text around each hit).

**principe2026a to tier 2 (2026-12-12, student's decision).** Its Table 9 (p15) lists 2024 retail catalogue prices
(Sigma-Aldrich, TCI, Greatcell; PbBr2 68.00 EUR per 5 g [V]), the same kind of price as chen2021a (tier 2), so
`agent/source_tiers.csv` now has it as tier 2 (old tier and reason kept in the row). The 4 PbBr2 rows of the fix
round stay "unsure" in the eval files until the student re-judges them; under the rule of 2026-11-30 they are a rule
gap, not an agent error. Gate `lookup` now also reads a table row with a supplier name between the material and its
numbers ("PbBr2 TCI Europe N.V. 68.00 EUR/5 g 4.0 mg"), and lists pages with a currency first. Re-checked on the 11
saved outputs: 9 of 9 known errors still caught, 0 of 216 correct rows flagged; the 4 PbBr2 rows and CsI now also
point to principe2026a p15. Fix rounds after the second are saved as `_raw_fixv3r3.json`, `r4`, ... (none overwritten).

**Fix round 3 and gate `scale` (2026-12-12).** After gates place and lookup and principe2026a at tier 2, the fix round
ran on 6 papers (student's prediction: 80 % of changed rows correct). 14 rows changed; check pages
`out/swap_check_page_swap_v3_fixr3.html` (12 rows) and `_v4_fixr3.html` (2 rows). zhang2024b took principe2026a's
per-cell amounts (4.0 mg PbBr2, 0.94 mg CsI per 1 cm2 lab cell) times 10,000 cm2/m2, so 40 and 9.4 g/m2, and its cost
rose to about 700 USD2025/m2 (CLAUDE.md A19 mistake 2). Gate **scale** was added: a precursor salt whose usage is above
the upper end of Chang's whole PbI2 line (6 g/m2) fails [A, the bound]. On all 11 saved outputs it fails only these 2
rows. penacamargo2020a and remec2025a used a ratio instead (4.0/31 x Chang PbI2 1.4 g/m2 = 0.181 g/m2).

**chen2021a first among tier 2 (2026-12-12, student's rule).** The fix round took CsI from chen2021a in three papers
(2.08 USD/g and 0.18 g/m2, price year 2020) and from principe2026a in zhang2024b (96.90 EUR per 25 g, 0.94 mg per
1 cm2 lab cell). The student chose chen2021a ("这个选成2021A"): it gives a usage per m2 as well as the price. Gate
`lookup` now fails a row whose price OR usage comes from another tier-2 source ("那你就用纯的2021A") when chen2021a has the material in a table
row. Price years are converted in `tea/model.py` (CPI-U, CLAUDE.md A5): 2.08 USD2020/g x 321.943 / 258.8112 =
2.587 USD2025/g [C, `tea/cpi.py`]; the agent writes the price as printed with its year, never pre-converted. On the 11
saved outputs the three new gate parts fail only zhang2024b #8 (lookup, scale) and #9 (scale).

**Student's check of fix rounds 3 and 4 (2026-12-12).** Round 3: 12 of 14 changed rows correct (85.7 %, prediction
80 %); the 2 wrong rows (zhang2024b #8 CsI, #9 PbBr2: lab per-cell usage times 10,000; #8 also not chen2021a) were
caught by gate scale and redone in round 4: 2 of 2 correct, SWCNT_PEN 58.5 USD2025/m2 (prediction about 60). Verdict
files: `eval/swap_check_swap_v3_fixr3.csv`, `_v4_fixr3.csv`, `_v4_fixr4.csv`; the new verdicts replace those on the
earlier versions of the same rows in the set files (old verdicts kept in the fix1212 files and git history). Scores
of the CURRENT outputs: test set 1 69/69 = 100 % (1 missed decision), test set 2 81/84 = 96.4 % (1 unsure, 3 missed),
dev 9/9 [C, `tools/score_swap_check.py`]. These are after fix rounds whose gates were written from the student's
errors on the same papers, so they are not first-pass test accuracies; the first-pass scores stay 95.4 % (test 1)
and 96.3 % (test 2). A clean test needs new papers.

## Final test of the frozen agent (2026-12-12)

Agent frozen at commit 156520b (prompt_swap_v4, fix_v3, gates incl. place, lookup, scale); no change after the run.
Papers drawn with seed 20261212 from the saved OpenAlex device candidates (`tools/draw_final_test.py`,
`search/final_test_seed20261212.csv`, committed before the papers were opened); the third redrawn with seed 20261213
because the first draw was a SCAPS simulation (student: experimental papers only). cao2022a (n-i-p Spiro/Au, SSRN
preprint), tong2019a (CsPbBr3, carbon), fan2024a (p-i-n, Mo electrodes, via XMU WebVPN). Check page
`out/swap_check_page_swap_v4_final.html` (101 rows); verdicts typed from chat into `eval/swap_check_swap_v4_final.csv`.

Result [C, `tools/score_swap_check.py swap_v4_final`]: **97 of 99 judged rows correct (98.0 %)**, 2 unsure (tong2019a
cleaning and mesoporous layer, SI or figure needed), 0 missed decisions; fan2024a's three Ag -> Mo rows were first
unsure, then judged correct by the student (londono2025a is tier 2, allowed when chen2021a lacks Mo; prompt v4 rule 3
bars a tier-3 usage, so Celik 2020's Mo usage is a rule gap for a later version, not an agent error). Prediction: about 90 %. The 2 errors are usages left empty that could be computed from the library
(fan2024a #11 PbBr2 by the PbBr2/PbI2 ratio, #42 Au seed layer from Chang's 100 nm basis). The student judged the
laser and FTO patterning steps "keep" (as in the test set 2 check, where layer_map keeps them); judged "delete", 9 rows
become wrong decisions and the score is 88 of 99 = 88.9 % (`eval/swap_check_swap_v4_final_laserdelete.csv`). Costs are
all lower bounds: cao2022a 395.5-397.6, tong2019a 65.6-88.8, fan2024a 93.9-119.8 USD2025/m2. Sample: 3 papers.

**Laser scribing: keep (student's decision, 2026-12-12, in chat: "激光划线保留").** The laser and FTO patterning
steps of Chang's line stay in the swap table (a module needs its interconnects even if the lab cell had none). The
final-test score is therefore 97 of 99 = 98.0 %; the "delete" count (88.9 %, `eval/swap_check_swap_v4_final_laserdelete.csv`)
is kept only to show how much this one rule moves the score. Note: the test set 2 missed-decision notes for bouich2022a
and zou2022a list "Laser pattern PbI2 / HTM 该删没删" as one of several items; under this rule that item is not an
error, but each paper still has other missed items, so the missed count of test set 2 does not change.
