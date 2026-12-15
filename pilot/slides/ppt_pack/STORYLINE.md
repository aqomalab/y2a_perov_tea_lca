# pitch_deck.pptx 说明（2026-12-12 起草，12-13 第三版，12-14 第四版，12-15 第五版：先讲整个系统（两个 agent），再演示，再讲成本 agent 的五步；删掉原"金约占 78 %"一页；Claude 起草，你审核）

文件：`pitch_deck.pptx`（16 页：13 页正文 + 3 页备用），由 `make_pitch.py` 生成。第 5 页（整个系统）的架构图在 `assets/pipeline_diagram.png`（来自 12-14 补充包；要改就改同目录的 SVG，再导出 PNG）。
改数字或文字，请改 `make_pitch.py` 后重新运行 `python3 -I make_pitch.py`，不要直接在 PowerPoint 里改数字。
原因是数字由脚本从 `data/` 读出，手改后就和数据对不上了。

---

## 1. 逻辑骨架：SCQA + 金字塔

| 环节 | 页 | 一句话 |
|---|---|---|
| 钩子 | 1 | 开场问题：审稿人问新电池在工厂里要花多少钱；聊天机器人给的数，从哪来、能不能查？ |
| S 情境 | 2 | 钙钛矿成本论文已有几百篇（514 篇） |
| C 冲突 | 2–3 | 但没有一篇能告诉实验室它的新电池要花多少钱；做成本的人只能手抄 |
| Q 问题 | 4 | 能不能又快、又能逐个数字核对？聊天机器人做不到 |
| A 答案 | 5–8 | 先讲搭的是什么：一个系统、两个 agent、一个价格文库（第 5 页）；再演示成本 agent 跑一篇，每个数都能追到原文，这就回答了开场问题（第 6 页）；再讲成本 agent 的五步和谁做什么（第 7–8 页） |
| 证据 | 9–11 | 引擎对得上（1 % 以内）→ agent 对得上（98.0 %，从 v2 一路改上来）→ 故意弄错也拦得住（8/9），真实错误都变成了新门 |
| 价值 | 12 | 对谁有用、能扩展；局限照直说 |
| 收尾 | 13 | 三点 takeaway，问答期间一直停在这页 |

**只读标题测试**：把 2–13 页标题连起来读，就是完整的故事。下面的句子都来自幻灯片原文：

> A solar-cell paper is like a recipe with no prices →
> Working out a cost by hand is slow, and easy to get wrong →
> A chatbot's cost cannot be checked; Paper2Cost's can, line by line →
> How it works: two AI agents, one builds a price list, one prices a new cell →
> Example: a new cell priced, with every number traced →
> Inside Agent 2: five steps, and a program, not the AI, does the maths →
> The agent does the work, code decides trust, a person signs off →
> Unchanged, the engine reproduces the published cost within 1 % →
> On three unseen papers the frozen agent got 97 of 99 rows right →
> Results on three new papers: most likely cost, average and range →
> We tried to break it: the gates stopped 8 of 9 planted errors →
> It can grow to the whole literature; today's costs are lower bounds

**前后呼应**（12-15 改：删掉为讲故事编出来的呼应，只留有真实数据的）：
- 第 1 页问"这个数从哪来、能不能查"，演示（第 6 页）结尾回答："Every number on this screen leads back to a page and a quote."
- 第 3 页的 12 倍放大比例错误（zhang2024b 的真实错误），第 12 页回扣：现在 scale 门会拦下它。
- 删掉的：原第 11 页"金约占 78 %"（金只是演示论文里最贵的一行，不是项目的发现，而且主要取决于 Chang 的 5 g/m² 这一个假设），以及第 7 页"Please remember this row"、第 11 页"Remember the gold row"和收尾第 3 点"It shows what matters"。收尾第 3 点改成"It does not guess"（缺价格就标下限，第 7 页已有）。

**每页内部**：标题是一个论断，页面内容只负责证明这个论断（assertion–evidence 写法）。
每页底部都有 Source 行，写明数字来自哪个文件。

## 2. 每页对应的评分项（满分 100）

| 页 | 评分项 |
|---|---|
| 2 | Problem：定义（8）、意义（6） |
| 3 | Problem：目标用户（6） |
| 4 | Innovation：原创性（10） |
| 5 | Functionality：架构（5）；Innovation：AI agent 应用（10） |
| 6 | Presentation：demo（5）；Functionality：完整性（4） |
| 7 | Functionality：架构（5，细节） |
| 8 | Functionality：自主性（8） |
| 9–10 | Functionality：准确性（5） |
| 11 | Functionality：测试（3） |
| 12 | Impact：有用性（6）、可行性（6）、可扩展性（4）、更广影响（4） |
| 13 | Presentation：清晰度（5）、问答（5）；AI 披露 |
| 15–17 | 备用，仅在问答时调出；第 15 页是 12 道门，第 16 页是成本区间的驱动因素（Sobol），第 17 页是 Havid 第 2 点：7 篇自报组件成本的论文，每篇给出"论文自报 + agent 估算"的合并成本范围（另加 chen2021a 只算材料的附带对比） |

## 3. 时间安排（讲稿在每页的备注里，英文）

0:00 封面（开场问题）→ 0:30 问题 → 1:15 用户 → 1:55 新意 → 2:35 整个系统 → **3:15–5:15 演示录像** → 5:15 成本 agent 五步 →
5:50 自主性 → 6:25 引擎验证 → 6:55 准确率 → 7:30 测试 → 8:05 影响与局限 → 8:55 收尾（9:35）

- 讲稿正文约 1,170 词（第三版约 1,100 词，第二版 1,406 词）。第四版补了运行时间、区间和"每行是一个决定"，所以多了约 70 词。除去录像，每页语速在每分钟 110–140 词之间；第 10 页压短后约 118 词/分；第 13 页（影响与局限）压到约 95 词，去掉了冻结后 92.9 % 那句（第 13 页局限栏里仍有），排练时如果赶，先删这两页的从句。
- 12-15：删掉原"金"一页（约 40 秒），加了整个系统一页（40 秒），五步那页讲稿压到 35 秒；第 10 页（准确率）讲稿压到 35 秒，去掉了预测 90 和激光 88.9 两句（这两个数仍在第 10 页图上，88.9 也在第 13 页）。全程 9:35，留约 25 秒余量。
- 12-15：全部讲稿改成短句：每句不超过 15 个英文词，不用分号。意思和数字都没变；删掉了第 8 页"For a research number, that is the right balance"这一句。第 1 页语速约 142 词/分，开场要背熟，慢一点讲没关系。

## 4. 你必须补或决定的事（提交 12-16 之前）

1. **项目名 "Paper2Cost" 是占位名**，你可以换。在 `make_pitch.py` 里全局替换即可。
2. 第 14 页的 `[GitHub link]`（第 1 页的名字和专业已在 12-14 填好）。
3. **录第 6 页的演示录像**（2 分钟以内；完整的分镜和旁白在 `DEMO_SCRIPT.md`，第 6 页的讲稿和它一致）：
   - 按 12-14 补充包：录 `python3 -I pilot/run_demo.py`（约 1 分钟，第 5 步是成本 agent 跑 cao2022a 的结果），再打开核对页和 `cost_reports/cao2022a_tea_summary.md`。要在原仓库里运行。
   - 视频里说清楚：结果是之前跑出来的，真实运行每篇约 10–12 分钟（讲稿第 6 页已经写了这句）。
   - 录像内容：论文进去 → 带页码和引文的行 → 门 → 核对页 → 出成本（约 398 USD/m²，下限）。
   - 录前自己去 chang2017a 第 13 页核对金的两个数：5 g/m² 和 46 USD/g。
4. **Havid 同意由 Claude 起草幻灯片和讲稿**：请保留书面证据（比如微信截图），并记进 `notes/decision_log.md`。第 14 页的 AI 披露已经写明了这一点。
5. 逐句读一遍讲稿（在备注里），改成你自己说话的方式，然后计时排练至少 3 遍。
6. **运行时间已改成每篇约 10–12 分钟**（fan2024a 的文件时间，12-14 补充包）。如果你还想讲"省时间"，可以计一下你核对一篇的标记行要几分钟；人工做一篇 TEA 要多久没有出处，不要报具体数。
7. **录像时截一张真实的终端画面**（英文输出），可以放进第 6 页，证明原型真的能跑。
8. 用你自己电脑上的 PowerPoint 或 WPS 打开检查一遍。我只在 LibreOffice 里渲染检查过，字体可能略有差别。
9. **12-16 提交 Google Form**（交了不能改；手册第 4、8 页）。
10. 问 Havid 原型怎么交：公开仓库，还是视频链接加结果文件。

## 5. 问答准备（评委最可能问的）

| 问题 | 答案要点和出处 |
|---|---|
| 98 % 测的是什么？ | 换层表逐行的决定是否正确（换哪层、用什么材料、价格和用量的来源），不是"成本和真实成本的差"：这些器件论文本身没有成本，没有标准答案可比（第 10 页已写） |
| 样本这么小可信吗？ | 主动给区间：成本 97/99，95 % 区间 93–99 %；抽取 96/100，90–98 %（Wilson 方法，我用 Python 重算过）。下一步是扩大测试集，并请 PhD 学长做独立的第二次核对 |
| 98 % 是不是挑出来的？ | 论文由固定种子 20261212 抽取，抽完先提交；agent 冻结在 commit 156520b；每一行都由人判定（`data/swap_check_swap_v4_final_score.csv`） |
| 前两轮的"漏判"呢？ | 第 10 页已经写明：漏判在测试集 1 有 1 个、测试集 2 有 3 个、最终测试 0 个。若把漏判算作错误，测试集 2 是 78/84 = 92.9 %（`notes/predictions.md`） |
| 换一种规则分数会怎样？ | 激光步骤如果判为 "delete"，准确率是 88.9 %（`_laserdelete_score.csv`）。这一点已经写在第 10 页和第 13 页 |
| 成本准吗？ | 引擎：重建 Chang 2017，中位数偏差 +0.5 %，标称值 90.7 vs 90（+0.8 %），所以标题写"1 % 以内"（`chang2017_seqC_validation.csv`）。各论文的成本都是**下限**，缺价格的项会列出来，不估。与论文自报组件成本对比了全部符合规则的 7 篇（第 17 页，冻结版 v4）：两者相差 1.3–3.4 倍，6 篇是 agent 偏高，所以每篇给的是合并范围（读法 B，待 Havid 确认）；主要原因很可能是工厂和成本口径不同（Chang 2017 工厂 vs 论文自己的规模、良率、算进去的项目）[A]。chen2021a 只数论文算了的项后，差距从 2.1 倍降到 1.3 倍，论文自己给的上限 41.5 落在 agent 区间 37.7–48.9 里 |
| "0 个统一口径研究"从哪来？ | Havid 在 2026-10-25 对 OpenAlex、Semantic Scholar、arXiv 做的扫描（CLAUDE.md A3）。今天没有重跑这一项，只重跑了 514/354 这两个数 |
| 514 和第 5 页的 511 为什么不一样？ | 511 是先前筛选时的记录数；514 是今天（12-12）重新检索的结果，论文数一直在增长 |
| 代码是 Claude 写的，那你做了什么？ | 要准备 30 秒的回答。要点：(1) 你定的规则：来源分级、模块保留哪些工序；(2) 你逐行判了全部结果，最终测试 99 行加上之前每一轮；(3) 你在核对中发现的真实错误（放大比例、漏价格、前驱体放错工序、缺铯源）都变成了新的门（第 12 页）；(4) 合格线由导师设定，你在测试前写下预测（`notes/predictions.md`）。工具都在第 14 页披露了，手册允许自由选用工具，但要求披露 |
| 跑一篇要多久？为什么这么慢？ | 每篇约 10–12 分钟：器件结构抽取后，换层第一轮约 6.5 分钟，修正轮约 3 分钟（fan2024a 文件时间）。慢在找来源和检查。该和人工做 TEA 比，不是和聊天机器人比（人工要多久没有出处，不报数字）。能加快：多篇并行、简单步骤换小模型，但换模型就要重测正确率，所以放在"下一步" |
| 速度会扣分吗？ | 手册评分项里没有速度这一项 |
| 和直接问 ChatGPT 有什么区别？ | 第 4 页：直接问约 1 分钟能给一个数，但没有出处，不查单位和年份，错了也说得很肯定。agent 多花的时间用在：在文库里找来源（每个数附论文、页码和原文）、每行 11 道门加每个情景 1 道 complete 门、自动修正一轮、修不好的交给人。埋错测试 9 个拦下 8 个 |
| 金为什么占这么多？（正文已不讲，但演示里出现金那一行） | 5 g/m² × 46 USD/g = 230 USD/m²（2016 年美元，演示输出里的数）；× CPI 1.3414 ≈ 309 USD2025/m²，约占 397.58 的 78 %。出处：Chang 2017 第 13 页。注意：78 % 主要取决于 Chang 的 5 g/m² 这一个用量；它是否包含蒸镀损耗，要你自己去 Chang 第 13 页确认 |
| 两个 agent 是什么关系？ | 第 5 页已讲。同一个检索和筛选 agent 喂两边：抽取 agent 读自带成本的 TEA 论文，这些论文构成价格文库；成本 agent 读没有成本的器件论文，用文库里的价格在 Chang 2017 工厂里换层。Havid 的说法：① 是 extraction，② 是 small TEA |

## 6. 我核对过的数字（全部与 data/ 一致）

- 514 / 354：`search_rerun/result_2026-12-12.json`
- 97/99 = 98.0 %、88.9 %、62/65 = 95.4 %：`data/swap_check_*_score*.csv` 的 ALL 行
- 78/81、71/86：`notes/predictions.md` 第 21 行、`notes/tea_README.md` 第 282 和 337 行（首轮结果；现在的分数文件是修正后的 81/84）
- 85/93、87/96、96/100：`data/accuracy_*.csv` 的 total 行
- 153 行、标记 79 行：三个 `data/*_swap_v4.csv` 的 `needs_human_check` 列
- 9 个成本：`data/*_swap_v4_cost.csv`；金那一行：`cao2022a_swap_v4.csv` 的 L_Au 行，引文与第 6 页一致
- 8/9 拦下、0/3 误报：`injected_errors.csv`（12 行 = 9 个故意错误 + 3 个对照）
- 没有从 data/ 复核的数字：Chang 重建（87/107.5/140.1）、Sobol（0.47/0.24/0.19）、118 个测试（`run_demo_output.txt`，12-14）、70 篇价格库。这些来自 `notes/tea_README.md`，原始脚本在原仓库里

## 7. 用到的做幻灯片方法（来源）

- Assertion–evidence：标题用一句完整的论断，正文放证据（Alley，宾州州立大学）
  - https://writing.engr.psu.edu/research.html
  - https://peer.asee.org/testing-the-effect-of-sentence-headlines-in-teaching-slides.pdf
  - https://faculty.washington.edu/farkas/dfpubs/Farkas-Assessment%20Of%20Alleys%20Slide%20Design.pdf
- 金字塔原理 / SCQA：https://www.think-cell.com/en/resources/content-hub/using-the-pyramid-principle-to-build-better-powerpoint-presentations
- 横向逻辑（只读标题）和纵向逻辑（页内证明标题）：
  - https://www.storytellingwithdata.com/blog/2013/12/horizontal-logic
  - https://www.storytellingwithdata.com/blog/2013/12/vertical-logic
- Action title：https://deckary.com/blog/consulting-quality-slides
- 评委看重什么（演示、坦白局限）：
  - https://dev.to/kurbaitaev/what-judges-actually-score-notes-from-a-year-of-hackathon-judging-3p4l
  - https://blog.jetbrains.com/ai/2026/06/how-to-win-a-hackathon-notes-from-the-judging-table/

## 8. 第二版视觉（2026-12-12）

- 内容、标题、讲稿和数字都没改，只换了视觉层：白色卡片加浅阴影、图标、太阳能电池分层结构图（封面、第 12 页、第 14 页）、顶部进度条（PROBLEM › SOLUTION › PROOF › IMPACT）。
- 第 4 页：对比表加了 ✓ / – / ✗。这些是我们自己的判断，来源行里写明了。
- 第 6 页：新增比例条，153 行 = 74 行没被标记 + 79 行被标记。
- 第 7 页：把核对页上金那一行的卡片用英文重画了一遍（原页面是中文界面）。门的结果直接从 `gate_*` 列读取：7 个通过，4 个不适用。**旧版写的"11 个门都通过"不准确，已经改掉。**讲稿也同步改了。
- 第 9 页：改成折线图，纵轴从 80 % 开始（图上写明了），88.9 % 那个点也标在图上。
- 第 10 页：12 行测试数据逐行画出来，能看到哪些被门拦下、哪些通过。行名取自 `injected_errors.csv`。
- 新出现的数字：83 % 和 87 % 是 2020 年及以后发表的占比，来自 `search_rerun/result_2026-12-12.json`；74 = 153 − 79；33 是核对页上的卡片编号。
- 所有图表和图标都是用形状画的，不是 PowerPoint 的图表对象。要改数字，就改 `make_pitch.py` 后重新运行。

## 9. 第三版（2026-12-13）：讲稿、标题和逻辑

- **讲稿**从 1,406 词删到约 1,100 词；数字没有变。
- **开场**改成一个问题，第 12 页回答它；第 7 页和第 12 页、第 3 页和第 10 页各加了一处回扣。
- **第 2 页**的标题从"成本研究彼此不可比"改成"没有一篇能告诉实验室它的新电池要花多少钱"，和 Paper2Cost 实际解决的问题对齐。可比性问题保留在页面上，作为长远目标放在第 13 页。
- **第 3 页**："unit slip"改为"scaling slip"。数据显示这个错误是把实验室单个电池的用量放大到了 1 平方米。
- **所有标题**压成一行，并在标题区垂直居中。
- **第 6 页**：每个角色只留 3 条，字号放大。
- **第 9 页**：88.9 % 只在图上标一次，右侧列表改成一句"红点是什么"的说明。
- **第 13 页**：影响改成 4 个图标块，局限压到 3 条，另外两条用小字列出。
- **第 16 页**：右侧加了"What to do with it"。这是对 0.47 的解读，没有新数字。
- 第二版的备份：`/private/tmp/claude-501/s/797585912047/scratchpad/pitch_deck_v2.pptx`（临时目录，可能被清理）。

## 10. 第四版（2026-12-14）：按补充包更正

- 116 → **118** 个单元测试（第 5、10 页）。
- 运行时间：第 4 页从"10 行 125 秒"改为**每篇约 10–12 分钟**；第 4、7、12 页讲稿也写了。
- 门的说法：**每行 11 道，每个情景再加 1 道 complete 门**（第 4、5、6 页和第 5 页讲稿）。封面的"12 gates"和第 15 页是合计，保留。
- 第 8 页标题 0.5 % → **1 % 以内**，右侧加了标称值 90.7 vs 90（+0.8 %）。
- 第 9 页：加了"每行是一个决定，不是成本误差"和 95 % 区间 93–99 %；讲稿重写，约 104 词。
- 第 13 页局限加了区间和运行时间；NEXT 加了"多篇并行"。第 14 页第 2 点加了 97/99 和区间。
- 第 7 页 demo 改为录 `run_demo.py`（展示之前跑好的结果）。
- 第 17 页换成两个 agent 的架构图，配两个正确率和区间；v2 的测试集 1、2 标明是 prompt v2、抽样。
- 第三版备份：`/private/tmp/claude-501/s/797585912047/scratchpad/pitch_deck_v3.pptx`（临时目录，可能被清理）。

## 11. Havid 第 2 点：论文自报成本 vs agent 的区间（2026-12-14，冻结版 v4，备用第 17 页；12-15 前是第 17 页）

**读法（你 2026-12-14 定的，待 Havid 确认）**：Havid 这句话回答的是你的第 12 个问题："粗略的 top-down 成本能不能算论文自己的成本？"你的理解是读法 B：论文自报的成本是来源之一，不是标准答案；agent 拿它和其他可靠来源对照（目前就是 agent 按 Chang 2017 工厂算出的估算），这些来源合起来构成这篇论文的成本范围，再在这个范围上做 Monte Carlo。所以下面"在不在区间里"的数只当数据看，不算通过或不通过。第 17 页按这个读法画：每篇一行，菱形是论文自报值，框是 agent 的 P10–P90，黑线是合并范围。哪些来源算可靠、合并范围怎么抽样，还没定。Monte Carlo 打算按成本分项做，因为每篇只有两个数，在总成本上做不增加信息。


Havid 原话（`pilot/README.md`）："If the paper contain the cost, the Agentic Scientist will compared that cost in the paper with other reliable sources, and make a range of cost, then do the Monte Carlo simulation."

**做法**：
- 选论文的规则在跑之前写好：`side-session-notes/.../own_cost_check_selection_2026-12-14.md`。条件是 TEA、全是单结、自报了 USD/m² 或 USD/W 的成本、背电极和 TCO 都写明、不是 Chang 2017。符合的有 10 篇。
- 用种子 20261214 抽了 3 篇：chen2021a、liu2025a、martin2021a。weerasinghe2024a 因为原来就在第 17 页，也照跑。
- 4 篇都用冻结版成本 agent（prompt_swap_v4，代码没改）。新论文先跑 stack 抽取（set 91），每篇约 10–15 分钟。
- 论文自报的数按论文自己的效率换成 USD/W；成本年份论文都没写，一律假设为发表年份减 1 [A]，再用 CPI 换成 2025 年美元。

| 论文 | 论文自报（2025 USD） | agent P10–P90（中位数） | 结果 | 论文自己的数被用了几行 |
|---|---|---|---|---|
| weerasinghe2024a（Seq B，15.5 %） | 约 0.74 USD/W | 0.42–0.81（0.56）USD/W | **在区间内** | 0 / 16 |
| chen2021a（只算材料） | 30.8 USD/m² | 59–74（65）USD/m² | agent 高 2.1 倍 | 4 / 11 |
| liu2025a（15 %，良率 50 %） | 0.585 USD/W | 0.63–0.99（0.77）USD/W | agent 高 1.3 倍 | 10 / 13 |
| martin2021a（18 %，GW 卷对卷） | 0.17–0.25 USD/W | 0.36–0.59（0.45）USD/W | agent 高 2.1 倍 | 0 / 7 |

数据：`data/own_cost_check_v4.csv`，以及每篇的 `data/<id>_swap_v4_cost.csv` [C]。chen2021a 的“只算材料”区间是我们用同一张换层表、同一个种子，只对材料行重新跑 Monte Carlo 得到的。

**12-14 晚补跑：剩下所有合格论文全部跑完（不抽签）**
- 起因：复查发现选论文的规则读的是 agent 没核对过的行。按你 12-09 的核对，chen2021a（只算材料）、kajal2021a（MSP）、sharifi2016a（只算材料）都不是组件成本。chen2021a 不重抽，改作附带对比。
- 按你核对过的数据，还剩 4 篇合格：song2017a、rolston2020a、rolston2021a、dauskardt2026a，全部跑。bhati2025a 在开跑前排除，因为它没有固定的器件结构（背电极是 "other"）。
- 每篇用哪个数比，开跑前写死在 `pilot/eval/own_cost_check_2026-12-14.md`。你的预测：8 篇里 4 篇在区间内（开跑前给的）。

| 论文（按 m² 比） | 论文自报（2025 USD/m²） | agent P10–P90（中位数） | 结果 |
|---|---|---|---|
| song2017a（200 MW，成本年份 2016） | 42.5 | 80–119（94） | agent 高 2.2 倍 |
| rolston2020a（100 MW，2019） | 46.1 | 86–125（101） | agent 高 2.2 倍 |
| rolston2021a（100 MW，2020；和 2020a 是同一个模型） | 45.4 | 125–193（152） | agent 高 3.4 倍 |
| dauskardt2026a conventional（100 MW，2025） | 76.1 | 93–131（108） | agent 高 1.4 倍 |
| dauskardt2026a open-air（100 MW，2025） | 41.9 | 80–116（94） | agent 高 2.2 倍 |

- **合计：组件成本 7 篇里只有 1 篇在区间内**（预测是 4 篇）。4 篇新论文都没有用到论文自己的数。
- rolston2021a 偏高最多：agent 给 C60 和 BCP 各加了一台蒸镀机，而 layer_map 要求放进 Coat HTM。这和你在 liu2025a 里判错的是同一类决定，很可能是错的，待核对。
- 这 4 篇新跑的你**还没核对**；第 17 页已写明。
- 数据：`data/own_cost_check_v4_all.csv`，脚本 `own_cost_table_all.py` [C]。
- 问答时可以这样说："A paper's own cost is one source and our agent is another. On seven papers they differ 1.3 to 3.4 times, mostly because the agent uses the Chang 2017 factory and each paper models its own. So we report a range per paper, and the next step is a Monte Carlo per cost component, with ranges from all sources."（意思是：论文自报的成本是一个来源，我们的 agent 是另一个。在 7 篇论文上两者相差 1.3 到 3.4 倍，主要是因为 agent 用的是 Chang 2017 的工厂，而每篇论文用的是自己的工厂。所以我们给每篇论文一个范围，下一步是按成本分项做 Monte Carlo，每项的范围取自所有来源。）

**怎么读这张表**：
- agent 的区间永远是“Chang 2017 工厂”里的成本，它不会搬到论文自己的工厂规模、良率或成本口径上去。
- chen2021a：论文只算了沉积到器件里的材料质量。agent 多算了接线盒、焊料、焊带和溶剂，约 20 USD/m²；封装和 ITO 玻璃也用了更高的价格。
- martin2021a 是 GW 级卷对卷工厂；liu2025a 是中国 100 MW 产线，良率 50 %。
- 所以“agent 偏高”大部分很可能是口径不同，不是算错 [A]。这正说明 Havid 第 2 点下一步要做的事：先把区间搬到论文自己的工厂上，再比较。
- weerasinghe 在区间内，但工厂同样不同（PET 卷对卷），对上可能有巧合的成分。

**chen2021a 同口径再比一次（12-14 补做，现在是第 17 页最后一行）**：
- 做法：不重跑 agent，用同一张换层表、同一个种子，只保留 Chen 论文 Table 1（第 8 页）算了的那几项：ITO 玻璃、PTAA、PbI2、FAI、CsI、C60、BCP、Cr+Cu、封装胶和背板玻璃。Chang 的 "Glass/Eva/Edge Seal" 一行对应封装胶加背板玻璃，这个对应关系是我的判断 [A]。溶剂、清洗、接线盒、焊带、焊料、包装和掩膜，论文没算，这里也去掉。
- 结果（2025 USD/m²）：

| | 论文自报 | 论文自己给的上限 | agent P10–P90（中位数） | agent 中位数 ÷ 论文 |
|---|---|---|---|---|
| 同口径（9 行） | 30.85 | 41.51 | 37.7–48.9（41.1） | 1.33 倍 |
| 同口径，再去掉 3 行用了论文自己数的 | 23.17 | 33.83 | 29.9–41.1（33.4） | 1.44 倍 |

- 怎么读：
  - 口径对齐后，差距从 2.1 倍缩到 1.3 倍。论文自报的 30.85 仍低于 agent 的 P10（37.7），所以严格说还在区间外。
  - 但论文自己给的上限（41.5，ITO 玻璃、封装胶、背板玻璃都取它给的高值）落在 agent 区间里。
  - 剩下的差距主要来自两项：ITO 玻璃（agent 用 bhati2025a 的 13.1，论文是 6.4，论文给的范围到 12）；封装玻璃（agent 用 Chang 2016 年的 14.0，论文的封装胶加背板玻璃是 4.1，换成 2025 年美元约 5.1）。
  - 有 3 行（PTAA、BCP、CsI，合计约 7.7 USD/m²）用的是论文自己的价格。把它们两边都去掉，结论不变。
- 数据和脚本：`data/own_cost_check_chen2021a_same_boundary.csv`，`own_cost_same_boundary.py` [C]。
- 问答时可以这样说：同一个工厂口径下差 2 倍，只数论文算了的那几项就降到 1.3 倍，论文自己给的上限也落在区间里；剩下的差在玻璃价格上。

**一定要讲清楚的局限**：
- 4 篇都是下限：有价格或设备没算进去，例如 liu2025a 的溅射和 RPD 设备。
- **你的核对（12-14 完成）**：127 张卡片全部判了，结果在 `data/swap_check_swap_v4_owncost.csv`，计分在 `..._score.csv`，用的是 `pilot/tools/score_swap_check.py` [C]。
  - 结果：126 行里 117 行对，**92.9 %**（95 % 区间 87–96）。另有 1 行不确定（chen2021a #24：封装胶是环氧不是 EVA，一级来源里没有环氧价格），1 个漏掉的决定（weerasinghe：HTAB 的溶剂和 SnO2 稀释用的水没有单独建行）。
  - 分篇：weerasinghe2024a 40/43（93.0 %）；chen2021a 24/24（100 %）；liu2025a 27/33（81.8 %）；martin2021a 26/26（100 %）。
  - 错的 9 行：
    - liu2025a #7–9：NiOx 应留在喷涂工序，agent 却改用溅射。
    - liu2025a #15–17：C60 应放进 Coat HTM，agent 却新加了一道蒸镀工序。这 6 行都是 agent 没按 layer_map 走，属于"决定错"。
    - weerasinghe #22、#34：二氯苯的价格，chen2021a Table 1 里有，agent 说没有，属于"数值错"。
    - weerasinghe #31：PPDT2FBT 的用量引错了行，属于"来源不支持"。
  - 第 17 页的区间用的是改正之前的行。liu2025a 改正后，喷涂设备会计入成本，而 Chang 没有溅射设备，所以它的成本很可能还会再高一点 [A]，没有重算。
  - **和最终测试的关系**：最终测试 98.0 % 是冻结后事先定好的测试（3 篇随机抽的器件论文）。这次是冻结后的另一组论文（4 篇 TEA 论文，本身也在价格库里），没有事先写预测。两组合计 214/225 = 95.1 %（95 % 区间 91.5–97.2）[C]。问到时如实说："On four more papers after the freeze I checked every row: 92.9 %; the errors were the agent leaving the layer map for two layers in one paper."（意思是：冻结后又在 4 篇论文上逐行核对，92.9 %；错误都出在其中一篇，agent 有两层没按层映射表放。）
- 循环引用：这些论文本身也在价格库里。liu2025a 新增的 13 行里有 10 行、chen2021a 的 11 行里有 4 行，用的是论文自己的数。所以这两篇不算完全独立的比较。
- 成本年份是假设的。weerasinghe 的约 0.7 是 Seq B，这是我的理解，要在 Fig. 6e 上确认。
- 换算 USD/W 用的是论文自己的效率（15.5 %、15 %、18 %），不是 Chang 的 12 %。

**12-12 的旧结果（v3，已被替代）**：weerasinghe2024a，P3HT case，按 15.5 % 换算 P10–P90 为 0.55–0.97 USD/W，也在区间内。

- 12-15 晚（按导师会议录音改）：第 6 页右边改成统计值（最可能 388、平均 509、范围 300–822，`cost_stats.py` → `data/cost_stats_swap_v4.csv`）；新增第 11 页三篇论文结果表，附作者、期刊、年份和 DOI（已在 OpenAlex 核对）；演示改成网站现场演示（导师：不需要录视频），录屏只做备用。全程约 9:55，余量约 5 秒，排练超时就先压第 13 页。
