# Demo 录屏稿（第 6 页，2 分钟以内）

> 12-15 更新：导师在会上说不需要录视频。比赛现场改为在 paper2cost.pages.dev 现场演示（第 6 页）；这份录屏脚本只作为断网时的备用。

2026-12-14，Claude 起草，你审核。旁白是英文，和第 6 页的讲稿备注一字不差（2026-12-15：演示移到第 6 页，排在整个系统那页之后；删掉"请记住这一行"），所以现场放视频、你自己念，用的是同一份稿子。
屏幕上会出现的每个数字，都来自 `run_demo_output.txt`（12-14 运行）和 `cost_reports/cao2022a_tea_summary.md`。

---

## 1. 录之前准备（约 15 分钟）

**核对**
- [ ] 自己打开 `fulltext/chang2017a.pdf` 第 12 页，找到 "Gold Evap" 那一行，确认是 5 g 和 46 USD/g。视频里会说这两个数。

**终端**
- [ ] 在原仓库根目录打开终端，字号调到 18–20 pt，窗口铺满屏幕。
- [ ] 输出要是英文。提示符要短，不显示用户名和路径：
  ```bash
  PROMPT='$ '
  ```
  ```bash
  clear
  ```
- [ ] 先空跑一遍 `python3 -I pilot/run_demo.py`，确认能跑通、输出和 `run_demo_output.txt` 一样。跑完后再执行一次 `clear`。

**浏览器（提前开好两个标签页）**
- [ ] 标签 A：`check_pages/swap_check_page_swap_v4_final.html`。用 Cmd+F 搜 "Gold Evap"，停在 card 33（Silver → Gold）。
- [ ] 标签 B：`pilot/out/cao2022a_tea_summary.md`，用 VS Code 预览或浏览器打开，停在 "## Cost (2025 USD)" 表格。如果原仓库里那份还是空表的旧版，就用补充包 `cost_reports/` 里修好的那份。

**屏幕**
- [ ] 打开勿扰模式，关掉微信、邮件等通知，桌面上不要露出个人文件。

**录制**
- [ ] 按 Cmd+Shift+5，选"录制所选部分"，框住 1920×1080 的区域。在"选项"里选麦克风，带上旁白一起录。
- [ ] 建议录带声音的版本：网上提交可以直接用，决赛现场也不用担心念的速度对不上画面。另外再录一版无声的作为备用。

## 2. 分镜和旁白

| 时间 | 屏幕上做什么 | 旁白（英文） |
|---|---|---|
| 0:00–0:15 | 终端，输入 `python3 -I pilot/run_demo.py` 后回车，输出开始滚动 | This is Paper2Cost on my laptop. This command shows the agent's saved results, step by step. They were made earlier. One paper takes about ten to twelve minutes. |
| 0:15–0:28 | 输出跑完后往上滚，停在 **"5. The cost agent … (cao2022a)"**，鼠标指着前两行 | Section five is the cost agent on cao2022a. It is a gold-contact cell the agent had never seen. First, a self-check. With no layer changed, the cost model gives 90.7 dollars per square metre. The paper says 90. |
| 0:28–0:42 | 鼠标指 "Swap table … 35 rows" 和 "sent to a person: 24" | The agent took a published factory model, Chang 2017. It edited it for this cell in 35 rows. Eleven gates check every row. 24 rows were sent to me, most because a number was missing. |
| 0:42–0:55 | 鼠标指 **"Gold: 5 g/m2 x 46 USD/g (2016) = 230.00 USD/m2"** | The most expensive new line is gold: 230 dollars per square metre, in 2016 prices. |
| 0:55–1:20 | 切到浏览器标签 A，card 33。依次指：用量、价格、引文、PASS 一排、N/A 一排、verdict | The check page shows where it comes from. It is 5 grams per square metre, at 46 dollars per gram. The quote is word for word from Chang 2017, page 12. Seven gates pass. Four do not apply to this row. I judged it: correct. |
| 1:20–1:45 | 切到标签 B，成本表。指 FAMA_x0.05 那一行和 "not costed" 一列 | The cost is about 398 dollars per square metre, in 2025 money. The range is 300 to 822. It is marked as a lower bound. Eight items have no price in the library. The report lists them instead of guessing. |
| 1:45–1:55 | 停在报告上，或切回终端 | Every number on this screen leads back to a page and a quote. |

旁白约 210 词，全部是短句（12-15 改），2 分钟内念完很从容，每段之间有 1–2 秒停顿。

## 3. 剪辑

- `run_demo.py` 一共输出 6 节，全部跑完约 1 分钟。0:15 处等输出的时间可以剪掉，在剪的地方加一行小字幕，例如 "output trimmed"。这样处理是诚实的。
- 可以给关键数字加字幕：0.8 %、35 / 24、230 USD/m²（2016）、398 USD/m²、LOWER BOUND。
- 不要加速播放模型运行的画面。这个命令本来就不调用模型，只是把之前跑出的结果展示出来，旁白里第一句已经说了。
- 导出 1080p 的 MP4。文件名不要带个人信息。

## 4. 容易被问到的一点

- **金那一行是 230，为什么总成本说的是 2025 年美元？** 230 是 2016 年美元（Chang 2017 的价格年份），乘 CPI 1.3414 约等于 309 美元（2025 年）。总成本 398 是换算到 2025 年以后的数。
- **视频里的 90.7 vs 90 是 0.8 %，第 8 页的大字是 +0.5 %，是不是矛盾？** 不是。0.8 % 是标称值的差，0.5 % 是中位数的差。所以第 8 页标题写的是 "within 1 %"，右下也列出了标称值。
