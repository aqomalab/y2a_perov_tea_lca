# Re-run of the OpenAlex counts on slide 2 (2026-12-12)

- Script: `rerun_ab_scan.py` (standard library + system curl). Query strings copied word for word from
  `notes/CLAUDE.md` protocol step 3 (lines 708-715), OpenAlex `title_and_abstract.search`, no API key.
- Output: `result_2026-12-12.json`.

| Count | Havid, 2026-10-25 | Re-run, 2026-12-12 |
|---|---|---|
| TEA records | 482 | 514 |
| LCA records | 329 | 354 |
| TEA + LCA before removing duplicates | 811 | 868 |
| Unique records (duplicates removed) | not recorded | 815 |
| Share published after 2019 (TEA / LCA) | 83 % / 85 % | 83.3 % / 86.7 % |

Counts are higher because new papers came out after 2026-10-25, as CLAUDE.md predicted.
"After 2019" here means publication_year > 2019; Havid's exact cut is not written down.
The "0 harmonised perovskite TEA" on slide 2 was NOT re-run: it comes from Havid's `ab_scan2.py`
plus judgement, and the method is not recorded in this pack. Cite it as Havid's scan, 2026-10-25.
