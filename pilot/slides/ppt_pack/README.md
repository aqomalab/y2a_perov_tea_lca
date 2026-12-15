# Competition slides: skeleton, tips and facts

Made 2026-12-12 by Claude Code at the student's request ("ppt你先去看GitHub里面关于这种比赛ppt怎么做好，学习技巧，然后可以开始写ppt了").

**Rule (CLAUDE.md 3.8 and 1.4 item 3).** The student writes every sentence on the slides and in the pitch. Claude built
only the frame: layout, rubric labels, diagrams with component names, and charts whose numbers are read from files in
`pilot/`. Every dashed amber box with 【…】 is a place for the student's own words; replace it, then delete the dashed
border. If Havid allows AI-drafted slide text in writing, record his exact words in `notes/decision_log.md` first.

Rebuild after any result changes: `python3 -I pilot/slides/make_deck.py` (stdlib only) -> `deck_skeleton.pptx`.
Open it in WPS or PowerPoint, save your own copy under another name, and write in that copy, so a rebuild never
overwrites your text.

## Tips found on GitHub and other pages (research by a Claude subagent, 2026-12-12; only pages it opened)

| # | Tip | Rubric | Source |
|---|---|---|---|
| 1 | Title = one full-sentence claim, at most 2 lines; a figure under it, not bullets | presentation | https://course.ccs.neu.edu/cs7976f19/Materials/Slide-guidelines.html |
| 2 | In each chart, colour only the thing you want judges to look at | accuracy | same |
| 3 | Number the slides so judges can point to them in Q&A | presentation | https://bkacsmar.github.io/presentationnotes |
| 4 | For each figure: what it shows, the axes, then the trend | accuracy | https://github.com/jtleek/talkguide |
| 5 | Order: problem, user, solution, demo, impact, future; lead with the result | presentation | https://udaysharmadev.github.io/Hackathon-Starter-Pack-Complete-Guide-Roadmap/11-presentation-winning/ |
| 6 | First 30 s: what it does and for whom, in one line judges can repeat | problem, innovation | https://dev.to/kurbaitaev/what-judges-actually-score-notes-from-a-year-of-hackathon-judging-3p4l |
| 7 | Say what breaks first; admitting a weakness raised scores | innovation, completeness | same |
| 8 | Name the model, why, and how you checked its output | accuracy, testing | https://angelhack.com/blog/10-tips-to-help-you-rock-your-next-hackathon-demo/ |
| 9 | Explain what judges cannot see: pipeline, checks | architecture | same |
| 10 | Say what is real and what is not; Q&A answer = direct answer, evidence, limits | completeness | udaysharmadev page |
| 11 | Main idea in 15 words or fewer; no animations; carry a PDF copy | presentation | https://github.com/matkoniecz/presentation-checklist |
| 12 | Learn the first and last 20 s by heart; speak about 10 % slower | presentation | udaysharmadev page; AngelHack |
| 13 | About 150-180 spoken words per minute, so about 1,500-1,800 words for 10 min | presentation | udaysharmadev page |
| 14 | Rehearse to someone outside the project, timed; ask what they learned | presentation | https://jvns.ca/blog/2016/06/06/make-better-conference-talks/ |
| 15 | Last slide = key takeaways, left up during Q&A; backup slides after it | presentation | bkacsmar page; https://gist.github.com/dabit3/caef5eee4753dd7d23767bc31e70da28 |
| 16 | Demo: an edited recording is safest (LLM runs are slow and vary); keep it as backup if you go live | demo | dabit3 gist; AngelHack tip 10 |

Suggested timing for the 11 main slides (the subagent's synthesis, 10:00 in all): title 0:20, problem 0:50, gap
0:45, architecture 1:00, autonomy 0:40, demo 2:20, accuracy 1:00, testing 0:30, result 1:00, impact and limits 1:00,
takeaway 0:20, plus 0:15 between slides. Slide 12 is a backup for Q&A.

## Facts on the skeleton (every number and where it comes from)

| Slide | Number | Source | Label |
|---|---|---|---|
| 2 | 482 TEA and 329 LCA records; no harmonised perovskite TEA found | CLAUDE.md A3 (Havid's `ab_scan.py`, `ab_scan2.py`, 2026-10-25). Re-run before you use them | [C] |
| 7 | Extraction test sets: 85/93 (91.4 %), 87/96 (90.6 %), 96/100 (96.0 %) | `pilot/eval/accuracy_v2.csv`, `accuracy_v2_set2.csv`, `accuracy_v3_set3_all.csv` | [C] |
| 7 | Cost agent: 62/65 (95.4 %) and 78/81 (96.3 %); with missed decisions 62/66 (93.9 %) and 78/84 (92.9 %) | `pilot/eval/swap_check_swap_v3_test_score.csv`, `swap_check_swap_v4_test2_score.csv` | [C] |
| 7 | Pass level 95 % | Havid, meeting 2026-12-01, as reported by the student (`pilot/README.md`) | [V] |
| 8 | 8 of 9 planted errors caught, 0 of 3 false alarms, 1 known limit (Al -> Ag with the quote still saying Al) | `pilot/demo/injected_errors.csv` | [C] |
| 8 | 115 unit tests pass | `python3 -m unittest discover -s tests` in `pilot/`, 2026-12-12 | [C] |
| 9 | Costs, USD2025 per m2 nominal: zhang2024b 55 / 72 / 104, zou2022a 75 (control) and 76 (Py), bouich2022a 395; all but zou control are lower bounds | `pilot/out/<paper>_swap_v4_cost.csv` | [C], agent output; zhang2024b rows 8-10 not yet checked |

Not yet on the slides and needs your decision: the student-checked rows added by the 2026-12-12 fix round
(15 rows), which change the dev and test check pages; the cost numbers on slide 9 will change if you judge them wrong.

## Rendering check

LibreOffice in this sandbox has no Chinese font, so its PDF shows the 【】 prompts without Chinese characters; macOS
Quick Look shows them correctly. Check the deck in WPS before you start writing.
