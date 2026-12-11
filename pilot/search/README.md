# Pilot searches (competition)

One entry per search run. Raw files in `raw/<date>/` are never edited.

## 2026-12-01_2231: TEA query, OpenAlex

- Query (title_and_abstract.search): `perovskite AND (photovoltaic OR photovoltaics OR "solar cell" OR "solar cells" OR "solar module" OR "solar modules") AND ("techno-economic" OR technoeconomic OR "cost analysis" OR "manufacturing cost" OR "cost model" OR "levelized cost" OR "levelised cost" OR "cost assessment" OR "cost of electricity")`
- OpenAlex count: 512; fetched: 512; after removing duplicates: 511 (removed 1, see `duplicates_2026-12-01_2231.csv`)
- Records: `records_2026-12-01_2231.csv`
- Raw files:
  - `raw/2026-12-01_2231/tea_page_001.json` sha256 2bafcd7a7405c0934a57eb6f2a5345d361fdd6630f0cd526b697455149729449
  - `raw/2026-12-01_2231/tea_page_002.json` sha256 9391b146b170209c3dee73c26393f2598b084e21f7b85e31d7faa1bf0573437f
  - `raw/2026-12-01_2231/tea_page_003.json` sha256 3ae1015955cbfec1b32cd77f7230907dc9cbada39da9370f7db25140a6a91408

Failed runs (kept, not used): `raw/2026-12-01_2228_failed/` and `raw/2026-12-01_2229_failed/` each hold only page 1.
Without an API key OpenAlex refused the later pages (HTTP 401: the free daily budget is shared by everyone on the
network). The 2231 run used the student's key from `.env` (read by the script only, never printed or saved).

## 2026-12-02_0005: missing abstracts

- Input: `records_2026-12-01_2231.csv`; 112 records without an abstract, 111 with a DOI
- Found: Semantic Scholar 23, Crossref 5
- Output: `records_2026-12-01_2231_abstracts.csv`; raw replies in `raw/abstracts_2026-12-02_0005/`

## 2026-12-11_1628_devices: device candidates for the layer-swap agent test, OpenAlex

- Script: `pilot/tools/search_devices.py`. Filter: `is_oa:true,type:article,language:en,publication_year:>2018`; sorted by citations; top 25 per class. Pilot candidate list, not a systematic search.
- `nip_spiro_au`: `(perovskite) AND ("solar cell" OR "solar cells") AND ("spiro-OMeTAD") AND ("Au" OR gold) AND (SnO2 OR TiO2)`; OpenAlex count 100; `raw/2026-12-11_1628_devices/nip_spiro_au.json` sha256 9b662037376cbe5b977b51b9c599532f0649f76d92ef7bf59c487c8d099122bf
- `carbon`: `(perovskite) AND ("solar cell" OR "solar cells") AND ("carbon electrode" OR "carbon-based" OR "carbon electrodes")`; OpenAlex count 474; `raw/2026-12-11_1628_devices/carbon.json` sha256 f09e66cd2225dba47ea689fe96889cacdf77d17521612cdbc124cc0200107450
- `pin_ptaa_c60`: `(perovskite) AND ("solar cell" OR "solar cells") AND (PTAA OR "self-assembled monolayer" OR "2PACz" OR "MeO-2PACz") AND (C60) AND (BCP)`; OpenAlex count 0; `raw/2026-12-11_1628_devices/pin_ptaa_c60.json` sha256 23c4e8b8be8cac6385cdca0c44a48f92f4c6e1ddb2ac8a1cdc148ecac80f5421
- Records: `device_candidates_2026-12-11_1628_devices.csv` (50 rows)

## 2026-12-11_1629_devices: device candidates for the layer-swap agent test, OpenAlex

- Script: `pilot/tools/search_devices.py`. Filter: `is_oa:true,type:article,language:en,publication_year:>2018`; sorted by citations; top 25 per class. Pilot candidate list, not a systematic search.
- `pin_ptaa_c60_v2`: `(perovskite) AND ("solar cell" OR "solar cells") AND (PTAA OR "self-assembled monolayer" OR "2PACz" OR "MeO-2PACz") AND (C60)`; OpenAlex count 16; `raw/2026-12-11_1629_devices/pin_ptaa_c60_v2.json` sha256 4b8a20db610f5f065ade475cbbcad72c6be7841ba4ef20788187473e837e0fd6
- Records: `device_candidates_2026-12-11_1629_devices.csv` (16 rows)
- Shortlist proposed by the agent (Claude), 2026-12-11, for the student to choose; reasons from the OpenAlex
  abstracts. Excluded: simulation-only papers (SCAPS-1D, DFT), reviews, literature surveys.
  - 10.1038/s41699-020-00173-1 (n-i-p): FTO/c-TiO2/mp-TiO2/FA-MA perovskite/2D MoS2 buffer/spiro-OMeTAD/Au; close to Chang, plus one interlayer. OA gold
  - 10.1002/smll.201904746 (carbon): dopant-free TiO2, CuSCN hole layer, graphitic carbon contact at room temperature; "low-cost" in the abstract. OA green (EPFL Infoscience)
  - 10.1038/s41467-024-46016-1 (carbon, hardest): fully roll-to-roll printed modules on a flexible substrate, carbon contact. OA gold
  - 10.1002/aenm.202501906 (p-i-n): ITO/2PACz/CsFA perovskite/C60/SnO2/Cu; Cu contact has no Chang step. OA hybrid
