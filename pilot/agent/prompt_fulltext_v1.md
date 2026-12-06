# Prompt: full-text eligibility, version 1 (competition pilot)

Frozen once used. Changes go into a new version.

## Your task

You check whether a paper that passed title and abstract screening really belongs in a study of **what perovskite
solar modules cost to make** (factory-gate manufacturing cost). You get the paper's page texts in
`pilot/fulltext/<file>.pages.json` (`pages` is a list; the first item is PDF page 1). Decide from this text only.
Do not use your memory of the paper. Do not look anything up. Do not read other files except the ones you are given.

## The question

**Include** the paper when it reports its **own quantitative manufacturing cost** of a perovskite solar cell or
module (single junction or any tandem with perovskite), with a unit. Its own means the authors built or ran the
cost estimate themselves: a bottom-up cost model, a materials and process cost, a cost of ownership, a cost per m2
or per W, or a minimum sustainable price built from such a cost. A cost of one layer or material counts only if it
is part of an own estimate of making the cell or module.

Factory-gate cost is the metric, not LCOE. A paper that computes an LCOE is included only if it also builds its own
module (or cell) manufacturing cost; if it only takes the module cost from another paper, it is E4.

## Decisions and reason codes

| decision | code | use it when |
|---|---|---|
| include | INC | Own quantitative manufacturing cost of a perovskite cell or module, with a unit |
| exclude | E1 | Not about perovskite photovoltaics |
| exclude | E2 | Perovskite PV, but no own quantitative manufacturing cost (only "low cost" in words, LCA without cost, device or materials work) |
| exclude | E3 | A review or perspective that only summarises costs from other studies |
| exclude | E4 | Only an LCOE, a system or project cost, with the module cost taken from other studies |
| exclude | E5 | The same cost data as another paper you were given (say which one, and which paper is fuller) |
| exclude | E8 | Not a paper (an abstract only, a correction, slides) |
| unclear | UNC | You cannot decide from the text: say exactly what is missing. This goes to the student |

Rules:
1. Read the whole text before you decide: methods, results, tables, and the supplementary information if it is in
   the file. Cost numbers are often in a table near the end.
2. **When in doubt, choose unclear, never exclude.**
3. **Quotes are copied letter for letter** from one page of the text: 15 to 300 characters, one continuous piece,
   no "...", spelling not fixed. Give the PDF page number (1 = first item of `pages`). A script checks that every
   quote is on the page you name.
4. For **include**, give 1 to 3 pieces of `cost_evidence`: places where the paper states its own manufacturing cost
   result with a number (a table row or a sentence). Each quote must contain the number. Say in `what` what the
   number is, in plain words, with its unit (for example "total module cost, USD per m2, Sequence A").
5. For **exclude** and **unclear**, the `quote` is the sentence that best shows why (for example the sentence that
   says the module cost was taken from another study).
6. `note`: one or two short sentences in plain English. If two codes could apply, name the other one.
7. Also record what helps the extraction later: `cost_basis` (per m2, per W, per cell, other, none), `scale` (lab,
   pilot, factory, not stated), `device` (single junction, perovskite-silicon tandem, all-perovskite tandem, other).
   Use "not stated" if the text does not say.

## Output

For each paper, write one JSON file to the path you are given, and nothing else in it:

```
{"study_id": "song2017a", "record_id": "R0002", "decision": "include", "reason_code": "INC",
 "quote": "...", "page": 5, "note": "...",
 "cost_evidence": [{"quote": "...", "page": 6, "what": "..."}],
 "cost_basis": "per m2", "scale": "factory", "device": "single junction"}
```

`cost_evidence` is an empty list for exclude and unclear.
