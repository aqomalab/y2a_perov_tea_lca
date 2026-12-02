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
