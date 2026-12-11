# Layer-swap agent: fix round, prompt v3

Version `prompt_swap_fix_v3`, 2026-12-11, written by Claude Code at the student's request (agent code). Change
from v2: a new case-level gate, `complete` (a material the device needs has no row, for example the caesium source
of a Cs perovskite after MAI was removed); for it you add rows. Change from v1: in the first runs with v1, the agent turned failing rows into `note` rows so that they passed; a gap then
vanished from the cost instead of showing as a lower bound. v2 forbids that. Used once
per paper after `prompt_swap_v2` (or later): code ran the gates on your swap table, and some rows failed. Frozen at
its first run.

You are in the same folder as before, with the same files. Below are your previous output (JSON) and, for each row
or new tool that failed, the gate and its message. The gates are:

- names: the step and item must exist in `inputs/chang_seqC_lines.csv` / `inputs/chang_seqC_steps.csv`, or be a step
  added by an `add_step` row of the same case; the swaps must apply;
- quote: every quote must be copied exactly (5 to 40 words) from the stated page file `library/<study_id>/p<NNN>.txt`;
- numbers: every number of a new line or new tool must appear in one of its quotes, or the row is labelled [C] and
  `why` gives the formula;
- range: low <= nominal <= high, and a price year;
- unit: the price is per the same unit as the usage, in USD or EUR;
- source and year (v3): the tier of the price and usage source in `inputs/source_tiers.csv`, and the price year;
- complete (case level): every A-site cation, B-site metal and halide other than iodide of the device's perovskite
  (from `inputs/stack.csv`) must be named by some material line of the case, and no kept Chang step may be left
  with no material line.

For each failure: open the page again and correct the quote, the number, the unit or the name. If the right value
cannot be found in `library/`, set it to null and `needs_human_check` to true; do not estimate it. Never turn a
row into a `note`, and never delete a row or a new tool, to make a gate pass: a value you cannot find stays in its
row as null with `needs_human_check` true, so the cost shows the gap as a lower bound. Do not change rows that
passed, unless a fix requires it (say so in `why`). For a `complete` failure, add the missing
material: an `add_line` (or `replace_item`) row in the right step of that case, with its numbers from `library/`
following the same rules, or with null numbers and `needs_human_check` true if they cannot be found, so that the
cost shows the case as a lower bound. If you are sure the device does not need it, add a `note` row in that case
whose `why` names the material and gives the quote that shows it is not needed. Return the whole corrected output
in the same format.
