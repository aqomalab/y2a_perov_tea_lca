"""Build the SKELETON of the competition slides as a .pptx, with the Python standard library only.

Usage (from the repo folder):  python3 -I pilot/slides/make_deck.py
Writes pilot/slides/deck_skeleton.pptx. Agent code (Claude), 2026-12-12.

What this file puts on the slides: layout, rubric labels, diagrams of the pipeline with component names, and charts
whose every number is read from a file in pilot/ (named next to each chart, see FACTS.md). What it does NOT put on the
slides: any sentence of the pitch. Every place for the student's own words is a dashed box with a Chinese prompt in
【】; the student replaces it (CLAUDE.md 3.8 and 1.4 item 3: the student writes every sentence).
"""
import csv
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

PILOT = Path(__file__).resolve().parent.parent
OUT = PILOT / "slides" / "deck_skeleton.pptx"

EMU = 914400                      # EMU per inch
W, H = 13.333, 7.5                # 16:9 wide canvas, inches
# palette: dark perovskite slate, amber of sunlight, teal for "correct / passed", brick for "error / caught"
DARK, AMBER, TEAL, BRICK = "1E2B37", "E8A33D", "2F7F72", "B5523B"
MUTED, PANEL, WHITE, TEXT = "5B6770", "EEF1F4", "FFFFFF", "1E2B37"
HEAD, BODY, EA = "Cambria", "Calibri", "Hiragino Sans GB"   # EA: a Chinese font present on every Mac


def e(x):
    return str(int(round(x * EMU)))


class Slide:
    def __init__(self, bg=WHITE):
        self.bg, self.shapes, self.n = bg, [], 1

    def _id(self):
        self.n += 1
        return self.n

    def box(self, x, y, w, h, text="", fill=None, line=None, dash=False, size=16, color=TEXT, bold=False,
            italic=False, font=BODY, align="l", anchor="t", geom="rect", lw=1.0, inset=0.08, paras=None):
        """A shape with optional text. paras: list of (text, size, color, bold, italic) for several paragraphs."""
        i = self._id()
        fill_xml = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else "<a:noFill/>"
        if line:
            ln = (f'<a:ln w="{int(lw * 12700)}"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill>'
                  + ('<a:prstDash val="dash"/>' if dash else "") + "</a:ln>")
        else:
            ln = "<a:ln><a:noFill/></a:ln>"
        paras = paras or ([(text, size, color, bold, italic)] if text != "" else [])
        ps = []
        for t, sz, col, b, it in paras:
            lines = t.split("\n")
            runs = "".join(
                (f'<a:br><a:rPr lang="en-GB" sz="{int(sz * 100)}"/></a:br>' if k else "")
                + f'<a:r><a:rPr lang="en-GB" sz="{int(sz * 100)}" b="{int(b)}" i="{int(it)}" dirty="0">'
                  f'<a:solidFill><a:srgbClr val="{col}"/></a:solidFill><a:latin typeface="{font}"/>'
                  f'<a:ea typeface="{EA}"/><a:cs typeface="{font}"/></a:rPr><a:t>{escape(ln_)}</a:t></a:r>'
                for k, ln_ in enumerate(lines))
            ps.append(f'<a:p><a:pPr algn="{align}"><a:spcAft><a:spcPts val="400"/></a:spcAft></a:pPr>{runs}</a:p>')
        if not ps:
            ps = ['<a:p><a:endParaRPr lang="en-GB"/></a:p>']
        m = e(inset)
        self.shapes.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="Shape {i}"/><p:cNvSpPr{" txBox=\"1\"" if not fill and not line else ""}/>'
            f'<p:nvPr/></p:nvSpPr><p:spPr><a:xfrm><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="{geom}"><a:avLst/></a:prstGeom>{fill_xml}{ln}</p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="{m}" tIns="{m}" rIns="{m}" bIns="{m}" anchor="{anchor}">'
            f'<a:normAutofit/></a:bodyPr><a:lstStyle/>{"".join(ps)}</p:txBody></p:sp>')

    def arrow(self, x1, y1, x2, y2, color=MUTED, lw=1.75):
        i = self._id()
        fx, fy = ' flipH="1"' if x2 < x1 else "", ' flipV="1"' if y2 < y1 else ""
        self.shapes.append(
            f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{i}" name="Arrow {i}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>'
            f'<p:spPr><a:xfrm{fx}{fy}><a:off x="{e(min(x1, x2))}" y="{e(min(y1, y2))}"/>'
            f'<a:ext cx="{e(abs(x2 - x1))}" cy="{e(abs(y2 - y1))}"/></a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
            f'<a:ln w="{int(lw * 12700)}"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
            f'<a:tailEnd type="triangle" w="med" len="med"/></a:ln></p:spPr></p:cxnSp>')

    def xml(self):
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                '<p:sld xmlns:a="http://schemas.openxmlformats.org/drawingml/2006/main" '
                'xmlns:r="http://schemas.openxmlformats.org/officeDocument/2006/relationships" '
                'xmlns:p="http://schemas.openxmlformats.org/presentationml/2006/main">'
                f'<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="{self.bg}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
                '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/>'
                f'</a:xfrm></p:grpSpPr>{"".join(self.shapes)}</p:spTree></p:cSld>'
                '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')


# ---------- shared pieces ----------
def header(s, num, label, rubric, dark=False):
    """Small rubric label top left, slide number top right (numbers help judges in Q&A)."""
    col = "AEB8C2" if dark else MUTED
    s.box(0.6, 0.35, 9.0, 0.4, f"{label}   ·   rubric: {rubric}" if rubric else label, size=12, color=col, bold=True)
    s.box(11.9, 0.35, 0.85, 0.4, str(num), size=12, color=col, align="r")


def you_write(s, x, y, w, h, prompt, dark=False, size=14):
    """The student's place: dashed amber box with a prompt in 【】. Nothing here is slide text."""
    s.box(x, y, w, h, prompt, fill=("2A3A48" if dark else "FFF8EC"), line=AMBER, dash=True, lw=1.25,
          size=size, color=("F3D9A8" if dark else "8A5A12"), italic=True, anchor="ctr", inset=0.15)


def title_slot(s, prompt="【你写：一句结论式标题（完整句子，≤2 行）】", dark=False):
    you_write(s, 0.6, 0.85, 12.1, 0.95, prompt, dark=dark, size=18)


def source(s, text, dark=False):
    s.box(0.6, 6.85, 12.1, 0.4, "Source: " + text, size=10, color=("AEB8C2" if dark else MUTED))


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def total(label):
    r = next(r for r in read_csv(PILOT / "eval" / f"accuracy_{label}.csv") if r["group"] == "total")
    return int(r["correct"]), int(r["rows_judged"]), float(r["accuracy_pct"])


def swap_score(tag):
    r = next(r for r in read_csv(PILOT / "eval" / f"swap_check_{tag}_score.csv") if r["study_id"] == "ALL")
    judged = int(r["rows"]) - int(r["unsure"])
    return int(r["correct"]), judged, int(r["missed"])


def hbars(s, x, y, w, items, vmax, bar_h=0.42, gap=0.2, label_w=3.1, pass_line=None, unit="%", right=1.3):
    """Horizontal bar chart drawn with shapes. items: (label, value, colour, value_text)."""
    plot_x, plot_w = x + label_w, w - label_w - right
    for k, (lab, v, col, vt) in enumerate(items):
        yy = y + k * (bar_h + gap)
        s.box(x, yy, label_w - 0.15, bar_h, lab, size=13, color=TEXT, align="r", anchor="ctr", inset=0.02)
        s.box(plot_x, yy, max(0.02, plot_w * v / vmax), bar_h, fill=col)
        vx = plot_x + plot_w * max(v, pass_line or 0) / vmax + 0.12   # value label right of the bar and the line
        s.box(vx, yy, 2.4, bar_h, vt, size=13, color=TEXT, bold=True, anchor="ctr", inset=0.02)
    if pass_line is not None:
        px = plot_x + plot_w * pass_line / vmax
        hgt = len(items) * (bar_h + gap)
        s.box(px - 0.01, y - 0.15, 0.02, hgt + 0.1, fill=BRICK)
        s.box(px - 0.8, y + hgt - 0.05, 1.6, 0.35, f"pass level {pass_line:g} {unit}", size=11, color=BRICK,
              align="ctr", inset=0.0)


# ---------- the slides ----------
def build():
    slides = []

    # 1 title (dark)
    s = Slide(DARK)
    header(s, 1, "XMUM AI Agent Innovation Competition 2026", "", dark=True)
    you_write(s, 0.9, 2.1, 11.5, 1.5, "【你写：项目名】", dark=True, size=28)
    you_write(s, 0.9, 3.85, 11.5, 0.95,
              "【你写：一句话说清 agent 做什么、给谁用（≤15 个英文词）——评委会拿这句话互相转述】", dark=True)
    you_write(s, 0.9, 5.3, 5.5, 0.7, "【你的名字、专业、导师】", dark=True)
    slides.append(s)

    # 2 problem
    s = Slide()
    header(s, 2, "PROBLEM", "problem 20")
    title_slot(s)
    stats = [("482", "OpenAlex records on\nperovskite PV cost (TEA)"),
             ("329", "OpenAlex records on\nperovskite PV carbon (LCA)"),
             ("0", "harmonised perovskite\nTEA studies found")]
    for k, (big, small) in enumerate(stats):
        x = 0.6 + k * 4.1
        s.box(x, 2.15, 3.8, 2.3, fill=PANEL)
        s.box(x + 0.2, 2.25, 3.4, 1.2, big, size=60, color=(BRICK if big == "0" else DARK), bold=True,
              font=HEAD, anchor="ctr")
        s.box(x + 0.2, 3.5, 3.4, 0.85, small, size=14, color=MUTED)
    you_write(s, 0.6, 4.75, 12.1, 1.85,
              "【你写：为什么这是个问题——谁需要这个数（实验室？工厂？政策？），手工从论文里抠成本数据有多慢、多容易错。"
              "第一个 30 秒就要说清】")
    source(s, "CLAUDE.md A3: OpenAlex title-and-abstract search 2026-10-25 [C, Havid's tools/ab_scan.py and ab_scan2.py]."
              " Re-run your own search before you show these numbers.")
    slides.append(s)

    # 3 gap / what is new
    s = Slide()
    header(s, 3, "GAP AND WHAT IS NEW", "problem 20 · innovation 20")
    title_slot(s)
    for k, head in enumerate(["By hand", "LLM alone", "This agent"]):
        x = 0.6 + k * 4.1
        s.box(x, 2.1, 3.8, 0.6, head, fill=(DARK if k == 2 else PANEL), size=18, bold=True, font=HEAD,
              color=(WHITE if k == 2 else TEXT), anchor="ctr", align="ctr")
        you_write(s, x, 2.85, 3.8, 3.6,
                  ["【你写：速度？出错率？能不能追溯到原文？】",
                   "【你写：会编数字吗？有没有出处？谁来查？】",
                   "【你写：你的新东西——代码门 + 人查样本 + 层替换算成本。只写 2–3 点】"][k])
    slides.append(s)

    # 4 architecture
    s = Slide()
    header(s, 4, "ARCHITECTURE", "functionality: architecture 5")
    title_slot(s)
    steps = [("Search", "OpenAlex API,\nlogged queries"), ("Screen", "include / exclude\nwith reason code"),
             ("Read", "full-text PDF,\npage by page"), ("Extract", "value + unit +\npage + verbatim quote"),
             ("Gates", "code checks\nevery row"), ("Human", "checks sample +\nflagged rows")]
    bw, gap, y0 = 1.75, 0.31, 2.2
    for k, (head, sub) in enumerate(steps):
        x = 0.6 + k * (bw + gap)
        col = TEAL if head == "Gates" else (AMBER if head == "Human" else DARK)
        s.box(x, y0, bw, 0.62, head, fill=col, size=17, bold=True, color=WHITE, anchor="ctr", align="ctr", font=HEAD)
        s.box(x, y0 + 0.68, bw, 0.85, sub, size=12, color=MUTED, align="ctr")
        if k < len(steps) - 1:
            s.arrow(x + bw + 0.03, y0 + 0.31, x + bw + gap - 0.03, y0 + 0.31)
    # TEA branch
    s.box(0.6, 4.05, 12.1, 0.02, fill="C9D1D8")
    tea = [("Device paper", "layer stack\nof the cell"), ("Layer swap", "edit Chang 2017\nfactory, step by step"),
           ("Gates", "names, quote, numbers,\nunit, source, complete"), ("Cost", "USD2025 per m2,\nMonte Carlo P10-P90")]
    bw2, gap2 = 2.6, 0.57
    for k, (head, sub) in enumerate(tea):
        x = 0.6 + k * (bw2 + gap2)
        col = TEAL if head == "Gates" else DARK
        s.box(x, 4.3, bw2, 0.62, head, fill=col, size=17, bold=True, color=WHITE, anchor="ctr", align="ctr", font=HEAD)
        s.box(x, 4.98, bw2, 0.8, sub, size=12, color=MUTED, align="ctr")
        if k < len(tea) - 1:
            s.arrow(x + bw2 + 0.05, 4.61, x + bw2 + gap2 - 0.05, 4.61)
    you_write(s, 0.6, 5.95, 12.1, 0.8, "【你写/口头讲：模型（Claude，claude -p）只开 Read/Grep/Glob，在隔离文件夹里跑；"
                                       "门不过的行回去改一轮——用你自己的话讲清评委看不见的部分】", size=13)
    slides.append(s)

    # 5 autonomy
    s = Slide()
    header(s, 5, "AUTONOMY", "functionality: autonomy 8")
    title_slot(s)
    s.box(0.6, 2.1, 5.9, 0.6, "Agent alone", fill=DARK, size=18, bold=True, color=WHITE, anchor="ctr", font=HEAD,
          inset=0.2)
    s.box(6.8, 2.1, 5.9, 0.6, "Human", fill=AMBER, size=18, bold=True, color=WHITE, anchor="ctr", font=HEAD,
          inset=0.2)
    you_write(s, 0.6, 2.85, 5.9, 3.7, "【你列：agent 自己做的步骤（搜索、筛选、读全文、抽取、按门的反馈自己改一轮、"
                                      "选来源、算成本）。每条≤6 个词】")
    you_write(s, 6.8, 2.85, 5.9, 3.7, "【你列：人做什么（定规则、查随机样本和 needs_human_check 行、拍板）。"
                                      "说明为什么这里需要人】")
    slides.append(s)

    # 6 demo
    s = Slide()
    header(s, 6, "DEMO", "presentation and demo 15 · completeness 4")
    title_slot(s)
    you_write(s, 0.6, 2.05, 8.3, 4.6, "【放录屏（剪到 2 分钟内）或截图。建议顺序：一篇论文进去 → 出一行，带 DOI、页码、原文引文 → "
                                      "门拦下一行错误，标 needs_human_check → 你在核对页上判 → 最后出成本。"
                                      "现场跑不稳，就放录好的视频】")
    s.box(9.2, 2.05, 3.5, 4.6, fill=PANEL)
    s.box(9.4, 2.2, 3.1, 0.5, "Commands", size=15, bold=True, font=HEAD)
    s.box(9.4, 2.75, 3.1, 3.7, paras=[("python3 -I pilot/run_demo.py", 12, TEXT, False, False),
                                      ("python3 -I pilot/tea/run_swap_agent.py <id> --eval-only", 12, TEXT, False, False),
                                      ("【你核对命令和输出，只留你演示时真的用的】", 12, "8A5A12", False, True)])
    slides.append(s)

    # 7 accuracy
    s = Slide()
    header(s, 7, "ACCURACY", "functionality: accuracy 5")
    title_slot(s)
    sets = [("v2", "Extraction, test set 1"), ("v2_set2", "Extraction, test set 2"),
            ("v3_set3_all", "Extraction, test set 3")]
    items = []
    for lab, name in sets:
        c, n, pct = total(lab)
        items.append((name, pct, MUTED if pct < 95 else TEAL, f"{pct:.1f} %  ({c}/{n})"))
    # cost agent FIRST-PASS scores (before the fix rounds of 2026-12-12 changed those outputs): test set 1 from the
    # score file at commit 5b740d8, test set 2 from notes/predictions.md (2026-12-11 row); final test computed live
    first_pass = [("Cost agent, test set 1", 62, 65, 1), ("Cost agent, test set 2", 78, 81, 3)]
    for name, c, n, m in first_pass:
        pct = 100 * c / n
        items.append((name, pct, MUTED if pct < 95 else TEAL, f"{pct:.1f} %  ({c}/{n})"))
    c, n, m = swap_score("swap_v4_final")
    items.append(("Cost agent, FINAL test (frozen)", 100 * c / n, TEAL, f"{100 * c / n:.1f} %  ({c}/{n})"))
    hbars(s, 0.6, 2.25, 8.4, items, 100, pass_line=95, label_w=2.9, right=2.4)
    s.box(0.6, 5.75, 8.4, 0.9, paras=[(
        "Rows judged correct by the student, on papers the agent had never seen. Cost agent counting each missed "
        "decision as an error: " + "; ".join(
            f"test set {k + 1} {100 * c / (n + m):.1f} % ({c}/{n + m})"
            for k, (_, c, n, m) in enumerate(first_pass)) + f"; final test {100 * c / (n + m):.1f} % ({c}/{n + m}).",
        12, MUTED, False, False)])
    you_write(s, 9.3, 2.2, 3.4, 4.4, "【你写：怎么查的（随机种子、每行都查还是抽样）、95 % 是 Havid 定的线、"
                                     "没过线的那组为什么——承认弱点反而加分】", size=13)
    source(s, "pilot/eval/accuracy_v2.csv, accuracy_v2_set2.csv, accuracy_v3_set3_all.csv (evaluate.py); "
              "cost agent test sets 1-2: first pass (git 5b740d8; notes/predictions.md); final test: "
              "swap_check_swap_v4_final.csv (score_swap_check.py). Unsure rows left out. [C]")
    slides.append(s)

    # 8 testing: injected errors
    s = Slide()
    header(s, 8, "TESTING", "functionality: testing 3")
    title_slot(s)
    inj = read_csv(PILOT / "demo" / "injected_errors.csv")
    planted = [r for r in inj if not r["case"].startswith("control_")]
    controls = [r for r in inj if r["case"].startswith("control_")]
    caught = sum(r["result"] == "CAUGHT" for r in planted)
    false_alarm = sum(r["gates_failed"] != "none" for r in controls)
    for k, (big, small, col) in enumerate([(f"{caught}/{len(planted)}", "planted errors caught\nby the code gates", TEAL),
                                           (f"{false_alarm}/{len(controls)}", "false alarms on\ncorrect rows", TEAL),
                                           ("116", "unit tests pass\n(python3 -m unittest)", DARK)]):
        x = 0.6 + k * 2.75
        s.box(x, 2.15, 2.5, 2.0, fill=PANEL)
        s.box(x + 0.1, 2.2, 2.3, 1.05, big, size=44, bold=True, color=col, font=HEAD, anchor="ctr", align="ctr")
        s.box(x + 0.1, 3.25, 2.3, 0.8, small, size=12, color=MUTED, align="ctr")
    rows = [(r["what_was_changed"], r["result"]) for r in planted]
    s.box(8.95, 2.15, 3.75, 0.4, "Planted error  ->  result", size=12, bold=True, color=TEXT, inset=0.02)
    for k, (what, res) in enumerate(rows):
        s.box(8.95, 2.55 + k * 0.42, 2.85, 0.42, what, size=10, color=TEXT, inset=0.02, anchor="ctr")
        s.box(11.85, 2.6 + k * 0.42, 0.85, 0.32, res, fill=(TEAL if res == "CAUGHT" else BRICK), size=9, bold=True,
              color=WHITE, align="ctr", anchor="ctr", inset=0.01)
    you_write(s, 0.6, 4.45, 8.1, 2.2, "【你写：这个测试怎么做的（把已知正确的行故意改错，看门能不能拦下）；"
                                      "漏掉的那一个是代码已知的局限，说清楚，下一步怎么补】")
    source(s, "pilot/demo/injected_errors.csv (tools/demo_injected_errors.py); 116 tests in pilot/tests, run 2026-12-12. [C]")
    slides.append(s)

    # 9 result: cost of device papers
    s = Slide()
    header(s, 9, "RESULT: COST FROM A NORMAL DEVICE PAPER", "impact 20")
    title_slot(s)
    cost_items = []
    for sid, name in [("cao2022a", "cao2022a"), ("tong2019a", "tong2019a"), ("fan2024a", "fan2024a")]:
        for r in read_csv(PILOT / "out" / f"{sid}_swap_v4_cost.csv"):
            v = float(r["nominal_USD2025_per_m2"])
            lb = r["lower_bound"] == "yes"
            cost_items.append((f"{name} · {r['case']}", v, AMBER if lb else TEAL,
                               f"{v:.0f}{'  (lower bound)' if lb else ''}"))
    cost_items.sort(key=lambda t: t[1])
    s.box(0.6, 2.0, 8.6, 0.35, "Factory-gate cost, USD2025 per m2 (nominal), Chang 2017 factory with each paper's layers",
          size=12, color=MUTED, inset=0.02)
    hbars(s, 0.6, 2.45, 8.8, cost_items, 420, bar_h=0.4, gap=0.17, label_w=3.4, unit="", right=2.1)
    you_write(s, 9.6, 2.0, 3.1, 4.6, "【你写：这个数说明什么、对谁有用（比如实验室选电极）。"
                                     "“下限”＝有材料没找到价格，所以真实成本更高——要讲】", size=13)
    source(s, "pilot/out/<paper>_swap_v4_cost.csv (run_swap_agent.py, final test 2026-12-12); agent output, every row "
              "checked by the student (97/99 correct). [C]")
    slides.append(s)

    # 10 impact and limits
    s = Slide()
    header(s, 10, "IMPACT AND LIMITS", "impact 20 · innovation 20")
    title_slot(s)
    you_write(s, 0.6, 2.1, 5.9, 4.5, "【你写：影响——谁会用、省多少时间、和导师的研究怎么接（第二年做 meta-study）】")
    you_write(s, 6.8, 2.1, 5.9, 4.5, "【你写：最多 3 个局限和下一步（比如：门查不出引文和数值的矛盾、"
                                     "很多材料没有工厂价、测试论文还少）】")
    slides.append(s)

    # 11 takeaway (dark, stays up during Q&A)
    s = Slide(DARK)
    header(s, 11, "TAKEAWAY (leave up during Q&A)", "", dark=True)
    you_write(s, 0.9, 1.7, 11.5, 3.0, "【你写：3 个要点，评委记住的就是这 3 句】", dark=True, size=22)
    you_write(s, 0.9, 5.1, 11.5, 1.2, "【你写：AI 使用披露——用了哪些工具、哪个版本、做了什么（比赛规定必须披露）】",
              dark=True)
    slides.append(s)

    # 12 backup: gates
    s = Slide()
    header(s, 12, "BACKUP: THE GATES", "for Q&A")
    title_slot(s, "【你写：备用页标题】")
    gates = [("DOI", "paper found in OpenAlex"), ("Quote", "verbatim quote on the stated PDF page"),
             ("Number", "value written in the quote"), ("Unit / range", "unit on the allowed list, value plausible"),
             ("Meaning", "a cost is not a price or an LCOE"), ("Source", "price source allowed by its tier"),
             ("Year", "price year stated, CPI to 2025"), ("Complete", "every perovskite ion has a cost line")]
    for k, (g, what) in enumerate(gates):
        col, row = k % 2, k // 2
        x, y = 0.6 + col * 6.15, 2.15 + row * 1.1
        s.box(x, y, 1.9, 0.85, g, fill=TEAL, size=15, bold=True, color=WHITE, anchor="ctr", align="ctr", font=HEAD)
        s.box(x + 2.0, y, 3.9, 0.85, what, fill=PANEL, size=13, color=TEXT, anchor="ctr", inset=0.15)
    source(s, "pilot/tools/gates.py, pilot/tea/run_swap_agent.py. Labels describe the code; check them against it. [C]")
    slides.append(s)
    return slides


# ---------- package ----------
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
HDR = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'


def theme():
    fills = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>' * 3
    lines = ''.join(f'<a:ln w="{w}"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>' for w in (6350, 12700, 19050))
    eff = '<a:effectStyle><a:effectLst/></a:effectStyle>' * 3
    cols = dict(dk1="000000", lt1="FFFFFF", dk2=DARK, lt2=PANEL, accent1=AMBER, accent2=TEAL, accent3=BRICK,
                accent4=MUTED, accent5="3E5C76", accent6="8FB8AE", hlink="2F6F9F", folHlink="6E5A8A")
    clr = "".join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' if k not in ("dk1", "lt1") else
                  f'<a:{k}><a:sysClr val="{"windowText" if k == "dk1" else "window"}" lastClr="{v}"/></a:{k}>'
                  for k, v in cols.items())
    return (f'{HDR}<a:theme xmlns:a="{NS_A}" name="Perovskite agent"><a:themeElements>'
            f'<a:clrScheme name="Perovskite agent">{clr}</a:clrScheme>'
            f'<a:fontScheme name="Perovskite agent"><a:majorFont><a:latin typeface="{HEAD}"/><a:ea typeface="{EA}"/>'
            f'<a:cs typeface=""/></a:majorFont><a:minorFont><a:latin typeface="{BODY}"/><a:ea typeface="{EA}"/>'
            f'<a:cs typeface=""/></a:minorFont></a:fontScheme>'
            f'<a:fmtScheme name="Perovskite agent"><a:fillStyleLst>{fills}</a:fillStyleLst><a:lnStyleLst>{lines}'
            f'</a:lnStyleLst><a:effectStyleLst>{eff}</a:effectStyleLst><a:bgFillStyleLst>{fills}</a:bgFillStyleLst>'
            f'</a:fmtScheme></a:themeElements><a:objectDefaults/><a:extraClrSchemeLst/></a:theme>')


EMPTY_TREE = ('<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr>'
              '<a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm>'
              '</p:grpSpPr></p:spTree>')


def write(slides):
    n = len(slides)
    files = {}
    files["[Content_Types].xml"] = (
        f'{HDR}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Override PartName="/ppt/presentation.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presentation.main+xml"/>'
        '<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideMaster+xml"/>'
        '<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slideLayout+xml"/>'
        '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
        '<Override PartName="/ppt/presProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.presProps+xml"/>'
        '<Override PartName="/ppt/viewProps.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.viewProps+xml"/>'
        '<Override PartName="/ppt/tableStyles.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.tableStyles+xml"/>'
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
        '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
        + "".join(f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="application/vnd.openxmlformats-officedocument.presentationml.slide+xml"/>'
                  for i in range(1, n + 1)) + '</Types>')
    files["_rels/.rels"] = (
        f'{HDR}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{REL}/officeDocument" Target="ppt/presentation.xml"/>'
        '<Relationship Id="rId2" Type="http://schemas.openxmlformats.org/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
        f'<Relationship Id="rId3" Type="{REL}/extended-properties" Target="docProps/app.xml"/></Relationships>')
    files["docProps/core.xml"] = (
        f'{HDR}<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>Competition slides (skeleton)</dc:title>'
        '</cp:coreProperties>')
    files["docProps/app.xml"] = (
        f'{HDR}<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        f'<Application>make_deck.py</Application><Slides>{n}</Slides></Properties>')
    files["ppt/presentation.xml"] = (
        f'{HDR}<p:presentation xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}" saveSubsetFonts="1">'
        '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst><p:sldIdLst>'
        + "".join(f'<p:sldId id="{255 + i}" r:id="rId{i + 4}"/>' for i in range(1, n + 1))
        + f'</p:sldIdLst><p:sldSz cx="{e(W)}" cy="{e(H)}"/><p:notesSz cx="6858000" cy="9144000"/>'
        '<p:defaultTextStyle><a:defPPr><a:defRPr lang="en-GB"/></a:defPPr></p:defaultTextStyle></p:presentation>')
    files["ppt/_rels/presentation.xml.rels"] = (
        f'{HDR}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{REL}/slideMaster" Target="slideMasters/slideMaster1.xml"/>'
        f'<Relationship Id="rId2" Type="{REL}/theme" Target="theme/theme1.xml"/>'
        f'<Relationship Id="rId3" Type="{REL}/presProps" Target="presProps.xml"/>'
        f'<Relationship Id="rId4" Type="{REL}/viewProps" Target="viewProps.xml"/>'
        + "".join(f'<Relationship Id="rId{i + 4}" Type="{REL}/slide" Target="slides/slide{i}.xml"/>'
                  for i in range(1, n + 1))
        + f'<Relationship Id="rId{n + 5}" Type="{REL}/tableStyles" Target="tableStyles.xml"/></Relationships>')
    files["ppt/presProps.xml"] = f'{HDR}<p:presentationPr xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"/>'
    files["ppt/viewProps.xml"] = f'{HDR}<p:viewPr xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"/>'
    files["ppt/tableStyles.xml"] = (f'{HDR}<a:tblStyleLst xmlns:a="{NS_A}" '
                                    'def="{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}"/>')
    files["ppt/theme/theme1.xml"] = theme()
    files["ppt/slideMasters/slideMaster1.xml"] = (
        f'{HDR}<p:sldMaster xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:cSld>'
        '<p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>' + EMPTY_TREE + '</p:cSld>'
        '<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" '
        'accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst></p:sldMaster>')
    files["ppt/slideMasters/_rels/slideMaster1.xml.rels"] = (
        f'{HDR}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{REL}/slideLayout" Target="../slideLayouts/slideLayout1.xml"/>'
        f'<Relationship Id="rId2" Type="{REL}/theme" Target="../theme/theme1.xml"/></Relationships>')
    files["ppt/slideLayouts/slideLayout1.xml"] = (
        f'{HDR}<p:sldLayout xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}" type="blank" preserve="1">'
        f'<p:cSld name="Blank">{EMPTY_TREE}</p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')
    files["ppt/slideLayouts/_rels/slideLayout1.xml.rels"] = (
        f'{HDR}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        f'<Relationship Id="rId1" Type="{REL}/slideMaster" Target="../slideMasters/slideMaster1.xml"/></Relationships>')
    for i, s in enumerate(slides, 1):
        files[f"ppt/slides/slide{i}.xml"] = s.xml()
        files[f"ppt/slides/_rels/slide{i}.xml.rels"] = (
            f'{HDR}<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            f'<Relationship Id="rId1" Type="{REL}/slideLayout" Target="../slideLayouts/slideLayout1.xml"/></Relationships>')
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", files.pop("[Content_Types].xml"))
        for name, data in files.items():
            z.writestr(name, data)
    return OUT


if __name__ == "__main__":
    print(write(build()))
