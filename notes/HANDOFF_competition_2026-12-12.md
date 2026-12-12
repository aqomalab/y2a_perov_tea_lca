# Handoff: XMUM AI Agent Competition 2026 (Student A), state on 2026-12-12 evening

Written by Claude Code (account 1) so that another Claude account can continue. Read this first, then `CLAUDE.md`
(project rules, they still apply), then `pilot/slides/ppt_pack/00_START_HERE.md` (all numbers for the slides).

## 0. First message to paste into the new Claude

> 我是 Student A（Zhao Qianhui，XMUM 二年级）。这个文件夹是我的项目仓库 y2a_perov_tea_lca。请先读
> notes/HANDOFF_competition_2026-12-12.md，再读 CLAUDE.md 和 pilot/slides/ppt_pack/00_START_HERE.md。
> 用中文回复我。不要读 .env，不要 git push（我自己 push），幻灯片和讲稿的文字由我自己写。告诉我现在该做什么。

## 1. How to open it on the other account

- **Same Mac (easiest).** In the other Claude app, open the folder `/Users/zhaoqianhui/y2a_perov_tea_lca` itself.
  Everything is there, including `.env` (the OpenAlex key) and the paywalled PDFs. Claude's memory is per account, so
  the new account does not know the history: this file replaces it (section 6 has the memory notes).
- **From the zip.** Unzip `y2a_competition_full_2026-12-12.zip`; the repo is in `y2a_perov_tea_lca/` with its full git
  history (`.git`) and the gitignored PDFs (`pilot/fulltext/`). **`.env` is NOT in the zip** (secret key). If you need
  the OpenAlex key, copy `.env` yourself from the old folder (Claude must never read or copy it). Do not upload the zip
  anywhere public: it holds subscription papers (internal use only) and your personal files.
- GitHub: `https://github.com/ZhaoQianhui273/y2a_perov_tea_lca` (private), main at 4662581 when this was written
  (pushed). Uncommitted at handoff: `notes/decision_log.md` (2026-12-12 AI-use draft, waiting for the student's
  check), this file, `pilot/slides/ppt_pack/`.

## 2. Where the competition stands

- Deadlines: **Google Form by 2026-12-16** (slides required, agent prototype with access details required, Word
  proposal optional, no resubmission); **final 2026-12-20** (10 min pitch + 5 min Q&A). Handbook:
  `pilot/slides/ppt_pack/Competition_Handbook.pdf` (also on the Desktop: `19.11_Competition Handbook.pdf`).
- Scoring: problem 20, innovation 20, functionality 25 (autonomy 8, architecture 5, accuracy 5, completeness 4,
  testing 3), impact 20, presentation and demo 15.
- Pass level for accuracy: 95 % (Havid, meeting 2026-12-01).
- **The agent is FROZEN** (commit 156520b: prompt_swap_v4, fix_v3, layer_map_v2, 12 gates incl. place/lookup/scale).
  The student and Claude agreed: no more agent changes or fix rounds. Final test done (commit 8b32cf4).
- Results (all checked row by row by the student; unsure rows left out) [C]:
  - Extraction agent: test sets 1-3: 91.4 %, 90.6 %, 96.0 %.
  - Cost (layer-swap) agent, first pass: test set 1 95.4 % (62/65, 1 missed), test set 2 96.3 % (78/81, 3 missed).
  - **Final test, frozen agent, 3 unseen experimental papers (seed 20261212; cao2022a, tong2019a, fan2024a):
    97/99 = 98.0 %, 2 unsure, 0 missed** (student predicted 90 %). Laser steps judged "delete" instead: 88.9 %.
    Student's rule: laser scribing steps are KEPT.
  - Injected errors: 8/9 caught, 0/3 false alarms. 116 unit tests pass. Chang 2017 rebuild +0.5 %.
  - Costs of the final-test papers are all lower bounds (USD2025/m2): cao2022a 395.5-397.6, tong2019a 65.6/88.8,
    fan2024a 93.9-119.8.
- Details and sources: `pilot/slides/ppt_pack/00_START_HERE.md`, `pilot/tea/README.md`, `notes/predictions.md`.

## 3. What is left (in order)

1. **Slides.** Skeleton `pilot/slides/deck_skeleton.pptx` (12 slides; rebuild with `python3 -I pilot/slides/make_deck.py`).
   The student writes every 【…】 box in a COPY of the file. Claude may: explain, lay out, make charts from files in
   `pilot/`, comment after the student wrote. Claude may NOT draft slide or pitch text (CLAUDE.md 3.8, 1.4 item 3).
2. **Demo recording** (under 2 min): paper in -> rows with DOI/page/quote -> a gate stops a wrong row -> check page ->
   cost. Commands: `python3 -I pilot/run_demo.py`; `python3 -I pilot/tea/run_swap_agent.py <id> --eval-only`.
   A screen recording from 2026-12-10 16:51 is in the zip under `desktop_related/` (Claude did not watch it; check
   whether it is a demo).
3. **Prototype access** for the form: the GitHub repo is private; Havid said "private until finished, then public".
   Ask Havid before the form whether to make it public or share access.
4. **WeChat to Havid** (drafted 2026-12-12, English, AI draft): status + asks whether to do his "standard 2"
   (compare a paper's own cost with other sources and run the Monte Carlo on that range) before 12-16, or list it as
   future work. Waiting: did the student send it, and Havid's answer.
5. **decision_log.md**: the 2026-12-12 entry is a Claude draft. Two things for the student to confirm: what was
   actually sent to Havid; that the WebVPN login was done by the student. Then commit.
6. Google Form by 12-16. Final pitch 12-20. API reimbursement up to RM 150 per team, receipts, claim by 12-29.
7. After the competition: back to the year-2 plan in CLAUDE.md (week schedule, gates G1-G5).

## 4. Rules that still bind any Claude here (from CLAUDE.md and the student's decisions)

- Never read, print, edit or copy `.env`; no keys in code or chat. Never `git push` (blocked in
  `.claude/settings.json`; the student pushes). No `git reset --hard`, no history rewrite, never delete `data/`.
- No `pip install` (the student runs installs; Havid allowed packages, 2026-12-01).
- Every number with a source and a label [V]/[C]/[A]. Never invent a value. Unchecked agent output is not a result.
- Frozen files: prompts fulltext v1, extract v2/v3, stack_v1, swap_v1-v4, fix_v1-v3; the final-test draw; any
  committed sample file.
- Verdicts are the student's. Claude only types verdicts the student gave, quoting their words, with
  `entered_by` saying so. Judge each row by the rules of the prompt version that made it; a rule gap is noted, not
  counted as an error (student, 2026-11-30).
- Commits by Claude start with "agent code (Claude)" for agent code and end with
  `Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>`. Keep CRLF line endings in `pilot/papers.csv` and
  `pilot/agent/source_tiers.csv`.
- Ask for a prediction (number + unit) in `notes/predictions.md` before any run; log agent runs in
  `notes/agent_runs.csv`.
- Downloads need the student's OK. Paywalled papers: Claude in Chrome in the student's own Chrome, the student logs
  in to XMU WebVPN themselves (the main-campus ids login rejects their account); Claude never types passwords and never
  solves CAPTCHAs (the student clicks them). Reject non-essential cookies.

## 5. Map of the repo (competition part)

| Path | What |
|---|---|
| `pilot/README.md` | Extraction agent: how it works, files, deviations, open questions for Havid |
| `pilot/tea/README.md` | Cost (layer-swap) agent: Chang reference factory, CPI, source tiers, every fix round, final test |
| `pilot/agent/` | Prompts (all versions), fields, units, `source_tiers.csv`, `layer_map_v2` |
| `pilot/tea/` | Cost model (`model.py`), swap runner (`run_swap_agent.py`), Monte Carlo, Sobol, `run_paper_tea.py` (paper -> cost in one command) |
| `pilot/tools/` | Gates, check-page makers, scoring (`score_swap_check.py`, `evaluate.py`), draws (`draw_final_test.py`), PDF text (`pdftext.py` + Swift helper in `tools/bin/`) |
| `pilot/eval/` | Student verdicts and scores, one file per check |
| `pilot/out/` | Agent outputs and HTML check pages |
| `pilot/search/`, `pilot/screening/`, `pilot/fulltext_screening/` | OpenAlex search, screening, full-text screening |
| `pilot/fulltext/` | Paper PDFs (gitignored; subscription papers are internal use only) |
| `pilot/demo/` | `accuracy_figure.svg`, `injected_errors.csv` |
| `pilot/slides/` | Deck skeleton, tips README, `ppt_pack/` (slide handoff) |
| `notes/` | `predictions.md`, `decision_log.md`, `agent_runs.csv`, this file |
| `pilot/tests/` | 116 unit tests: `python3 -m unittest discover -s pilot/tests` |

The code is stdlib-only Python except SALib 1.6.0 (sensitivity) and needs macOS (PDFKit Swift helper). The agent's
model is Claude Code run headless (`claude -p`).

## 6. Memory notes from account 1 (copied, also in `claude_memory/` in the zip)

- Reply in Chinese, short plain sentences; keep code identifiers, paths, field names, rule numbers and [V]/[C]/[A] in
  English; give the English term in brackets for a new concept.
- WeChat attachments under `~/Library/Containers/com.tencent.xinWeChat/...` cannot be read (macOS protection): ask the
  student to save the file into the repo folder first.
- The student wants a high standard, initiative, precise per-row reporting, and a clear end point; they were
  frustrated by repeated fix rounds. Voice input may write Havid as "Heaven", "David", "Habit", "Harvard" or "Happy".
- The full competition history is in `claude_memory/xmum_ai_agent_competition_2026.md`.
