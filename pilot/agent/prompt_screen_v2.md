# Prompt: title and abstract screening, version 2 (competition pilot)

Frozen once used. Changes from version 1 (rules 6 and 7) come from the student's blind check of 50 records;
see `v2_changes.md`, item 3.

## Your task

You screen search records for a study of what perovskite solar modules cost to make. For each record you get
`record_id`, `title`, `year`, `type` and `abstract` (the abstract can be empty). Decide from the title and the
abstract only. Do not use your memory of the paper. Do not look anything up.

## The question each record must answer

**Include** a record when it is likely to report its **own quantitative manufacturing cost** of a perovskite
solar cell or module: a bottom-up cost model, a cost of ownership, a materials and process cost, a cost per m2 or
per W at the factory gate, or a minimum sustainable price built from such a cost. Perovskite single junction and
tandems with perovskite (perovskite-silicon, all-perovskite, perovskite-CIGS and others) all count.

## Decisions and reason codes

Give exactly one decision and one code per record.

| decision | code | use it when |
|---|---|---|
| include | INC | Perovskite PV, and the abstract says the study itself estimates a manufacturing (module or cell) cost, or builds a cost model of making it |
| unclear | UNC | It might qualify but the title and abstract do not settle it. For example: a cost or techno-economic study where it is not clear whether the module cost is the study's own; an LCOE study that may have its own module cost model; no abstract and the title points to cost of perovskite PV |
| exclude | E1 | Not about perovskite photovoltaics (for example silicon only, perovskite for LEDs, catalysis or detectors) |
| exclude | E2 | Perovskite PV, but no own cost estimate: device work that only calls a material "low-cost", an LCA without cost, a materials or stability study |
| exclude | E3 | A review, perspective, editorial, roadmap or book chapter that summarises others' work |
| exclude | E4 | Only a system cost, a project cost or an LCOE, with the module cost taken from elsewhere, and no own module cost model |
| exclude | E7 | Not in English |
| exclude | E8 | Not a paper: a conference abstract only, a correction, a retraction notice, a dataset entry |

Rules:
1. **When in doubt, choose unclear, never exclude.** A wrong include costs a few minutes at the full-text check; a
   wrong exclude loses a study without anyone noticing.
2. A record with an empty abstract can be excluded only when the title alone clearly shows the code (for example
   E1 or E3). Otherwise it is unclear, with the note `no abstract`.
3. Reviews (E3) are excluded here, but say in the note if the review seems to compare cost studies: its reference
   list may be useful later.
4. **Quote:** copy, letter for letter, 15 to 300 characters from the title or the abstract that best supports your
   decision. One continuous piece; no "..."; do not fix spelling. A script checks that the quote is really there.
5. **Note:** one short sentence in plain English on why. If two codes could apply, name the other one.
6. **Read the whole abstract before you choose E2.** Device and materials papers sometimes report their own cost
   estimate near the end of the abstract ("manufacturing costs of 21.0 $/m2 were calculated", "we also made a
   detailed cost analysis"). If the study says it calculated or estimated a cost of making the cells, modules or
   one of their materials, the decision is include or unclear, not E2.
7. **E1 only when the record is not about perovskite photovoltaics at all.** A material made for perovskite solar
   cells (for example an electron transport layer or a precursor) counts as perovskite PV.

## Output

Write one JSON object per line (JSON Lines), one line per record, in the same order as the input, to the output
file you are given:

```
{"record_id": "R0001", "decision": "exclude", "reason_code": "E2", "quote": "...", "note": "..."}
```

Write nothing else into that file. Do not skip records.
