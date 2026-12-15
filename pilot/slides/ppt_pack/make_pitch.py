"""Build the competition pitch deck (pitch_deck.pptx) with the Python standard library only.

Usage, from this folder:  python3 -I make_pitch.py
Reads every chart number from data/, injected_errors.csv and search_rerun/ (named on each slide). Numbers that exist
only in notes/tea_README.md (Chang 2017 rebuild, Sobol, run time) are typed here with that file named as the source.
Slide text and speaker notes drafted by Claude Code (Claude Opus 5.5), 2026-12-12, at the student's request, with
the supervisor's approval as reported by the student; the student reviews every sentence.
v4 (2026-12-14): corrections from the update pack (118 tests, 11+1 gates, 10-12 min per paper,
95 % intervals, architecture diagram from update_2026-12-14/pipeline_diagram.png).
v2 (same day): new visual layer (cards, icons, layer-stack drawing, line chart, gate diagram); numbers unchanged.
Charts and icons are drawn shapes, not PowerPoint chart objects.
"""
import csv
import json
import zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).resolve().parent
DATA = HERE / "data"
OUT = HERE / "pitch_deck.pptx"

EMU = 914400
W, H = 13.333, 7.5
DARK, AMBER, TEAL, BRICK = "0B1F3A", "FFD23F", "2456E8", "E5484D"   # ink navy, sun yellow, cobalt, red
MUTED, PANEL, WHITE, TEXT, LIGHT = "5E6B7D", "F1F4F9", "FFFFFF", "0B1F3A", "A9B4C4"
TEAL_BG, AMBER_BG, BRICK_BG = "E7EEFD", "FFF6D5", "FDE9EA"
BG, LINE, DARK2 = "F6F8FB", "DCE3EC", "1C3358"
HEAD, BODY, EA = "Arial", "Calibri", "Hiragino Sans GB"
X0, CW = 0.6, 12.13          # left margin, content width
STORY = ["Problem", "Solution", "Proof", "Impact"]
ASSETS = HERE / "assets"


def wilson(k, n, z=1.959964):
    """95 % Wilson interval in percent (update pack 2026-12-14 uses the same method)."""
    p, d = k / n, 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return 100 * (c - h), 100 * (c + h)


def e(x):
    return str(int(round(x * EMU)))


# ---------------------------------------------------------------- data
def rows(name):
    with open(name, newline="", encoding="utf-8") as f:
        return list(csv.DictReader(f))


def acc_total(label):
    r = next(r for r in rows(DATA / f"accuracy_{label}.csv") if r["group"] == "total")
    return int(r["correct"]), int(r["rows_judged"]), float(r["accuracy_pct"])


def swap_total(tag):
    r = next(r for r in rows(DATA / f"swap_check_{tag}_score.csv") if r["study_id"] == "ALL")
    return int(r["correct"]), int(r["rows"]) - int(r["unsure"]), float(r["accuracy_pct"]), int(r["unsure"])


def costs(study):
    return {r["case"]: float(r["nominal_USD2025_per_m2"]) for r in rows(DATA / f"{study}_swap_v4_cost.csv")}


SEARCH = json.loads((HERE / "search_rerun" / "result_2026-12-12.json").read_text(encoding="utf-8"))
INJ = rows(HERE / "injected_errors.csv")
PLANTED = [r for r in INJ if not r["case"].startswith("control")]
CONTROLS = [r for r in INJ if r["case"].startswith("control")]
CAUGHT = sum(1 for r in PLANTED if r["sent_to_person"] == "yes")
FALSE_ALARM = sum(1 for r in CONTROLS if r["sent_to_person"] == "yes")

GOLD = next(r for r in rows(DATA / "cao2022a_swap_v4.csv") if r["new_line_id"] == "L_Au")
GATES = ["names", "quote", "numbers", "range", "unit", "tool", "source", "year", "place", "lookup", "scale"]
GOLD_PASS = [g for g in GATES if GOLD[f"gate_{g}"] == "pass"]
GOLD_NA = [g for g in GATES if GOLD[f"gate_{g}"] == "n/a"]
# the gold row is card 33 of cao2022a on check_pages/swap_check_page_swap_v4_final.html
GOLD_VERDICT = next(r["verdict"] for r in rows(DATA / "swap_check_swap_v4_final.csv")
                    if r["study_id"] == "cao2022a" and r["row_no"] == "33")
CPI_2016_TO_2025 = 1.3414            # [C, tea/cpi.py, notes/tea_README.md]
GOLD_USD2025 = float(GOLD["new_usage_nominal"]) * float(GOLD["new_price_nominal"]) * CPI_2016_TO_2025
CAO = costs("cao2022a")
CAO_MAX = max(CAO.values())
GOLD_SHARE = 100 * GOLD_USD2025 / CAO["FAMA_x0.05"]

FINAL = swap_total("swap_v4_final")
STATS = {(r["study_id"], r["case"]): r for r in rows(DATA / "cost_stats_swap_v4.csv")}   # cost_stats.py [C]
LASER_DEL = swap_total("swap_v4_final_laserdelete")
_t1 = next(r for r in rows(DATA / "swap_check_swap_v3_test_score_FIRSTPASS.csv") if r["study_id"] == "ALL")
T1 = (int(_t1["correct"]), int(_t1["rows"]) - int(_t1["unsure"]), float(_t1["accuracy_pct"]))
T2 = (78, 81, 96.3)                  # first pass, notes/predictions.md 2026-12-11 (the score file now holds the fixed rows)
V2 = (71, 86, 82.6)                  # notes/tea_README.md, "Student check of v2"
FLAGGED = {s: sum(1 for x in rows(DATA / f"{s}_swap_v4.csv") if x["needs_human_check"] == "True")
           for s in ("cao2022a", "tong2019a", "fan2024a")}
AGENT_ROWS = {s: len(rows(DATA / f"{s}_swap_v4.csv")) for s in ("cao2022a", "tong2019a", "fan2024a")}

# cao2022a device stack, bottom to top (layers from the agent's rows for cao2022a, judged correct)
STACK = [("FTO glass", 0.30, "7FA7B8"), ("SnO2", 0.11, "C9CED3"), ("Perovskite", 0.26, "7A5A44"),
         ("Spiro-OMeTAD", 0.13, "8FB8AE"), ("Gold contact", 0.10, "E8B33D")]


# ---------------------------------------------------------------- drawing
SHADOW = ('<a:effectLst><a:outerShdw blurRad="63500" dist="12700" dir="5400000" algn="t" rotWithShape="0">'
          '<a:srgbClr val="1E2B37"><a:alpha val="16000"/></a:srgbClr></a:outerShdw></a:effectLst>')


class Slide:
    def __init__(self, bg=BG, notes=""):
        self.bg, self.shapes, self.n, self.notes, self.images = bg, [], 1, notes, []

    def image(self, x, y, w, h, path, name="Picture"):
        i = self._id()
        rid = f"rId{3 + len(self.images)}"
        self.images.append((rid, Path(path)))
        self.shapes.append(
            f'<p:pic><p:nvPicPr><p:cNvPr id="{i}" name="{escape(name)}" descr="{escape(name)}"/>'
            '<p:cNvPicPr><a:picLocks noChangeAspect="1"/></p:cNvPicPr><p:nvPr/></p:nvPicPr>'
            f'<p:blipFill><a:blip r:embed="{rid}"/><a:stretch><a:fillRect/></a:stretch></p:blipFill>'
            f'<p:spPr><a:xfrm><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/></a:xfrm>'
            '<a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr></p:pic>')

    def _id(self):
        self.n += 1
        return self.n

    def text(self, x, y, w, h, paras, fill=None, line=None, lw=1.0, align="l", anchor="t", inset=0.08,
             geom="rect", name=None, dash=False, spc=4, shadow=False, adj=None):
        """paras: list of paragraphs; a paragraph is a str or a list of runs (text, dict(size,color,bold,italic,font))
        or a dict(runs=..., bullet=True, align=...)."""
        i = self._id()
        fill_xml = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else "<a:noFill/>"
        if line:
            ln = (f'<a:ln w="{int(lw * 12700)}"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill>'
                  + ('<a:prstDash val="dash"/>' if dash else "") + "</a:ln>")
        else:
            ln = "<a:ln><a:noFill/></a:ln>"
        if geom == "roundRect" and adj is None:
            adj = {"adj": 7000}
        av = "".join(f'<a:gd name="{k}" fmla="val {int(v)}"/>' for k, v in (adj or {}).items())
        ps = []
        for p in paras:
            bullet, palign = False, align
            if isinstance(p, dict):
                bullet, palign, p = p.get("bullet", False), p.get("align", align), p["runs"]
            if isinstance(p, str):
                p = [(p, {})]
            runs = []
            for t, o in p:
                sz, col = o.get("size", 16), o.get("color", TEXT)
                font = o.get("font", BODY)
                for k, piece in enumerate(t.split("\n")):
                    if k:
                        runs.append(f'<a:br><a:rPr lang="en-GB" sz="{int(sz * 100)}"/></a:br>')
                    runs.append(
                        f'<a:r><a:rPr lang="en-GB" sz="{int(sz * 100)}" b="{int(o.get("bold", False))}" '
                        f'i="{int(o.get("italic", False))}" dirty="0"><a:solidFill><a:srgbClr val="{col}"/></a:solidFill>'
                        f'<a:latin typeface="{font}"/><a:ea typeface="{EA}"/><a:cs typeface="{font}"/></a:rPr>'
                        f'<a:t>{escape(piece)}</a:t></a:r>')
            sz0 = p[0][1].get("size", 16) if p else 16
            if bullet:
                ppr = (f'<a:pPr marL="{e(0.25)}" indent="-{e(0.25)}" algn="{palign}"><a:spcAft><a:spcPts val="{spc * 100}"/>'
                       f'</a:spcAft><a:buClr><a:srgbClr val="{AMBER}"/></a:buClr><a:buFont typeface="Arial"/>'
                       f'<a:buChar char="&#8226;"/></a:pPr>')
            else:
                ppr = f'<a:pPr algn="{palign}"><a:spcAft><a:spcPts val="{spc * 100}"/></a:spcAft><a:buNone/></a:pPr>'
            ps.append(f'<a:p>{ppr}{"".join(runs)}<a:endParaRPr lang="en-GB" sz="{int(sz0 * 100)}"/></a:p>')
        if not ps:
            ps = ['<a:p><a:endParaRPr lang="en-GB"/></a:p>']
        m = e(inset)
        nm = escape(name or f"Shape {i}")
        txbox = ' txBox="1"' if not fill and not line else ""
        self.shapes.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="{nm}"/><p:cNvSpPr{txbox}/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{e(w)}" cy="{e(h)}"/></a:xfrm>'
            f'<a:prstGeom prst="{geom}"><a:avLst>{av}</a:avLst></a:prstGeom>{fill_xml}{ln}'
            '</p:spPr>'
            f'<p:txBody><a:bodyPr wrap="square" lIns="{m}" tIns="{m}" rIns="{m}" bIns="{m}" anchor="{anchor}">'
            f'<a:noAutofit/></a:bodyPr><a:lstStyle/>{"".join(ps)}</p:txBody></p:sp>')

    def rect(self, x, y, w, h, fill, geom="rect", line=None, lw=1.0, shadow=False, adj=None, name=None):
        self.text(x, y, w, h, [], fill=fill, geom=geom, line=line, lw=lw, shadow=shadow, adj=adj, name=name)

    def card(self, x, y, w, h, fill=WHITE, name=None):
        # flat, square-cornered panel with a hairline border (no rounded corners, no shadow)
        self.rect(x, y, w, h, fill, line=LINE, lw=0.75, name=name)

    def arrow(self, x1, y1, x2, y2, color=MUTED, lw=2.0, head=True, dash=False):
        i = self._id()
        fx, fy = ' flipH="1"' if x2 < x1 else "", ' flipV="1"' if y2 < y1 else ""
        self.shapes.append(
            f'<p:cxnSp><p:nvCxnSpPr><p:cNvPr id="{i}" name="Line {i}"/><p:cNvCxnSpPr/><p:nvPr/></p:nvCxnSpPr>'
            f'<p:spPr><a:xfrm{fx}{fy}><a:off x="{e(min(x1, x2))}" y="{e(min(y1, y2))}"/>'
            f'<a:ext cx="{e(abs(x2 - x1))}" cy="{e(abs(y2 - y1))}"/></a:xfrm><a:prstGeom prst="line"><a:avLst/></a:prstGeom>'
            f'<a:ln w="{int(lw * 12700)}" cap="rnd"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill>'
            + ('<a:prstDash val="dash"/>' if dash else "")
            + ('<a:tailEnd type="triangle" w="med" len="med"/>' if head else "") + '</a:ln></p:spPr></p:cxnSp>')

    def path(self, x, y, w, h, subpaths, color, lw=1.5, fill=None, head=False):
        """subpaths: list of (points in 0..1 of the box, closed). Drawn as one custom shape."""
        i = self._id()
        pw, ph = max(1, int(round(w * EMU))), max(1, int(round(h * EMU)))
        body = []
        for pts, closed in subpaths:
            p0 = pts[0]
            seg = [f'<a:moveTo><a:pt x="{int(p0[0] * pw)}" y="{int(p0[1] * ph)}"/></a:moveTo>']
            seg += [f'<a:lnTo><a:pt x="{int(px * pw)}" y="{int(py * ph)}"/></a:lnTo>' for px, py in pts[1:]]
            if closed:
                seg.append("<a:close/>")
            body.append("".join(seg))
        fattr = "" if fill else ' fill="none"'
        paths = "".join(f'<a:path w="{pw}" h="{ph}"{fattr}>{b}</a:path>' for b in body)
        fill_xml = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else "<a:noFill/>"
        self.shapes.append(
            f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="Icon {i}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr>'
            f'<p:spPr><a:xfrm><a:off x="{e(x)}" y="{e(y)}"/><a:ext cx="{pw}" cy="{ph}"/></a:xfrm>'
            '<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/>'
            f'<a:pathLst>{paths}</a:pathLst></a:custGeom>{fill_xml}'
            f'<a:ln w="{int(lw * 12700)}" cap="rnd"><a:solidFill><a:srgbClr val="{color}"/></a:solidFill><a:round/>'
            + ('<a:tailEnd type="triangle" w="sm" len="sm"/>' if head else "") + '</a:ln></p:spPr></p:sp>')

    def xml(self):
        return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
                f'<p:sld xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}">'
                f'<p:cSld><p:bg><p:bgPr><a:solidFill><a:srgbClr val="{self.bg}"/></a:solidFill><a:effectLst/></p:bgPr></p:bg>'
                '<p:spTree><p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr>'
                '<p:grpSpPr><a:xfrm><a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/>'
                f'</a:xfrm></p:grpSpPr>{"".join(self.shapes)}</p:spTree></p:cSld>'
                '<p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sld>')


def R(t, size=16, color=TEXT, bold=False, italic=False, font=BODY):
    return (t, dict(size=size, color=color, bold=bold, italic=italic, font=font))


def B(*runs):
    return dict(runs=list(runs), bullet=True)


# ---------------------------------------------------------------- icons (drawn from shapes, no image files)
def icon(s, kind, cx, cy, d, bg=TEAL, fg=WHITE):
    """A glyph of the given kind centred at (cx, cy) in a circle of diameter d (no circle if bg is None)."""
    if bg:
        s.rect(cx - d / 2, cy - d / 2, d, d, bg, geom="ellipse", name=f"Icon {kind}")
    g = d * 0.5
    x0, y0 = cx - g / 2, cy - g / 2
    lw = max(1.25, d * 2.6)
    if kind == "doc":
        gx = cx - g * 0.39
        s.path(gx, y0, g * 0.78, g, [([(0, 0), (0.62, 0), (1, 0.3), (1, 1), (0, 1)], True),
                                     ([(0.62, 0), (0.62, 0.3), (1, 0.3)], False),
                                     ([(0.22, 0.55), (0.78, 0.55)], False), ([(0.22, 0.76), (0.78, 0.76)], False)],
               fg, lw)
    elif kind == "swap":
        s.path(x0, y0 + g * 0.2, g, g * 0.01 + 0.001, [([(0, 0), (1, 0)], False)], fg, lw, head=True)
        s.path(x0, y0 + g * 0.75, g, 0.001, [([(1, 0), (0, 0)], False)], fg, lw, head=True)
    elif kind == "shield":
        s.path(x0 + g * 0.06, y0, g * 0.88, g, [([(0.5, 0), (1, 0.17), (0.93, 0.6), (0.5, 1), (0.07, 0.6), (0, 0.17)], True),
                                               ([(0.27, 0.5), (0.45, 0.68), (0.75, 0.34)], False)], fg, lw)
    elif kind == "person":
        s.rect(cx - g * 0.21, y0, g * 0.42, g * 0.42, fg, geom="ellipse")
        s.rect(cx - g * 0.4, y0 + g * 0.5, g * 0.8, g * 0.5, fg, geom="round2SameRect", adj={"adj1": 50000, "adj2": 0})
    elif kind == "check":
        s.path(x0, y0 + g * 0.1, g, g * 0.8, [([(0.05, 0.55), (0.38, 0.9), (0.95, 0.1)], False)], fg, lw * 1.3)
    elif kind == "cross":
        s.path(x0 + g * 0.1, y0 + g * 0.1, g * 0.8, g * 0.8, [([(0, 0), (1, 1)], False), ([(1, 0), (0, 1)], False)], fg,
               lw * 1.3)
    elif kind == "dash":
        s.path(x0 + g * 0.1, cy, g * 0.8, 0.001, [([(0, 0), (1, 0)], False)], fg, lw * 1.3)
    elif kind == "search":
        s.rect(x0, y0, g * 0.7, g * 0.7, None, geom="ellipse", line=fg, lw=lw)
        s.path(x0 + g * 0.6, y0 + g * 0.6, g * 0.4, g * 0.4, [([(0, 0), (1, 1)], False)], fg, lw * 1.2)
    elif kind == "factory":
        s.path(x0, y0, g, g, [([(0, 1), (0, 0.5), (0.3, 0.32), (0.3, 0.5), (0.6, 0.32), (0.6, 0.5), (0.76, 0.5),
                                (0.76, 0.05), (0.94, 0.05), (0.94, 1)], True)], fg, lw)
    elif kind == "calendar":
        s.path(x0, y0, g, g, [([(0, 0.15), (1, 0.15), (1, 1), (0, 1)], True), ([(0, 0.4), (1, 0.4)], False),
                              ([(0.28, 0), (0.28, 0.25)], False), ([(0.72, 0), (0.72, 0.25)], False)], fg, lw)
    elif kind == "book":
        s.path(x0, y0 + g * 0.1, g, g * 0.85, [([(0, 0), (0.5, 0.12), (1, 0), (1, 0.88), (0.5, 1), (0, 0.88)], True),
                                               ([(0.5, 0.12), (0.5, 1)], False)], fg, lw)
    elif kind == "flask":
        s.path(x0 + g * 0.1, y0, g * 0.8, g, [([(0.36, 0), (0.36, 0.38), (0, 1), (1, 1), (0.64, 0.38), (0.64, 0)], False),
                                             ([(0.22, 0), (0.78, 0)], False), ([(0.16, 0.72), (0.84, 0.72)], False)],
               fg, lw)
    elif kind == "cloud":
        s.rect(x0 - g * 0.05, y0 + g * 0.15, g * 1.1, g * 0.75, None, geom="cloud", line=fg, lw=lw)
    elif kind == "chart":
        for k, hh in enumerate((0.45, 0.75, 1.0)):
            s.rect(x0 + k * g * 0.36, y0 + g * (1 - hh), g * 0.26, g * hh, fg)
    elif kind == "gear":
        s.rect(x0, y0, g, g, fg, geom="gear6")
        s.rect(cx - g * 0.17, cy - g * 0.17, g * 0.34, g * 0.34, bg or WHITE, geom="ellipse")
    else:                                   # text glyph: "$", "η", "AI", "</>"
        sz = d * (30 if len(kind) == 1 else 20)
        s.text(cx - d / 2, cy - d / 2, d, d, [[R(kind, sz, fg, bold=True, font=HEAD if len(kind) == 1 else BODY)]],
               align="ctr", anchor="ctr", inset=0)


def status(s, kind, cx, cy, d=0.3):
    col = {"check": TEAL, "cross": BRICK, "dash": AMBER}[kind]
    icon(s, kind, cx, cy, d, bg=col)


def stack(s, x, y_bottom, w, depth, gap, label_x=None, label_size=13, label_color=TEXT, line_color=LIGHT,
          tag=None, tag_color=AMBER, dark=False, scale=1.0, labels=None, label_w=2.0):
    """Exploded isometric drawing of the cao2022a device stack, bottom layer first. Returns the top y."""
    yf = y_bottom
    for k, (name, t, col) in enumerate(STACK):
        t = t * scale
        top = yf - t                         # top of the front face
        is_gold = name.startswith("Gold")
        s.text(x, top - depth, w, t + depth, [], fill=col, geom="cube", adj={"adj": depth / (t + depth) * 100000},
               line=("FFE7A8" if is_gold else ("3A4B5A" if dark else "FFFFFF")), lw=(1.5 if is_gold else 0.75),
               name=f"Layer {name}")
        if label_x:
            ym = top - depth / 2 + t / 2
            s.arrow(x + w + 0.08, ym, label_x - 0.08, ym, color=line_color, lw=0.75, head=False)
            s.text(label_x, ym - 0.17, label_w, 0.34, [[R(labels[k] if labels else name, label_size, label_color,
                                                         bold=is_gold)]], anchor="ctr",
                   inset=0)
            if is_gold and tag:
                s.text(label_x, ym - 0.6, 2.1, 0.34, [[R(tag, 11, DARK, bold=True)]], fill=tag_color, geom="roundRect",
                       adj={"adj": 50000}, anchor="ctr", align="ctr", inset=0.04)
        yf = top - gap
    return yf


def frame(s, num, step, title, dark=False):
    """step: index into STORY, or a label such as 'Backup · the 12 gates'."""
    col = LIGHT if dark else MUTED
    if isinstance(step, int):
        runs = []
        for k, name in enumerate(STORY):
            if k:
                runs.append(R("   ›   ", 11, "C3CBD2"))
            runs.append(R(name.upper(), 11, (AMBER if dark else TEAL) if k == step else ("8A97A3" if dark else "9AA5AF"), bold=(k == step)))
        s.text(X0, 0.32, 9.0, 0.35, [runs], inset=0, name="Story tracker")
    elif step:
        s.text(X0, 0.32, 9.0, 0.35, [[R(step.upper(), 11, col, bold=True)]], inset=0, name="Section")
    s.text(12.23, 0.32, 0.5, 0.35, [[R(str(num), 11, col)]], align="r", inset=0, name="Slide number")
    if num != "":   # the cover already carries the large logo
        lw = 1.45
        s.image(12.08 - lw, 0.24, lw, lw * 411 / 1670,
                ASSETS / ("aqoma_lab_logo_dark.png" if dark else "aqoma_lab_logo.png"),
                name="AQOMA LAB logo")
    if title:
        s.text(X0, 0.72, CW, 1.1, [[R(title, 25, WHITE if dark else TEXT, bold=True, font=HEAD)]], anchor="ctr",
               inset=0, name="Title")


def caveat(s, txt):
    """Caveats live in the speaker notes, not on the slide face (student's request, 2026-12-15)."""
    s.notes = (s.notes + "\n\n" if s.notes else "") + "Caveat: " + txt


def source(s, txt, dark=False):
    """Sources stay with the slide, in its speaker notes, not on the slide face (student's request, 2026-12-15)."""
    s.notes = (s.notes + "\n\n" if s.notes else "") + "Source: " + txt


def chart_head(s, x, y, w, title, sub):
    """Chart title (what is shown) and a muted line with units and method, the same on every chart."""
    s.text(x, y, w, 0.36, [[R(title, 15, TEXT, bold=True, font=HEAD)]], inset=0)
    s.text(x, y + 0.38, w, 0.32, [[R(sub, 12.5, MUTED)]], inset=0)


def hbars(s, x, y, w, items, vmax, bar_h=0.4, gap=0.16, label_w=3.0, value_w=2.6, line_at=None, line_label="",
          label_size=14):
    """items: (label, value, colour, value text[, (part value, part colour)]). Value labels sit right of the bar."""
    plot_x, plot_w = x + label_w, w - label_w - value_w
    for k, it in enumerate(items):
        lab, v, col, vt = it[:4]
        yy = y + k * (bar_h + gap)
        s.text(x, yy, label_w - 0.15, bar_h, [[R(lab, label_size)]], align="r", anchor="ctr", inset=0)
        s.rect(plot_x, yy, max(0.03, plot_w * v / vmax), bar_h, col)
        if len(it) > 4:                      # highlighted part at the start of the bar
            pv, pc = it[4]
            s.rect(plot_x, yy, plot_w * pv / vmax, bar_h, pc)
        vx = plot_x + plot_w * max(v, line_at or 0) / vmax + 0.12
        s.text(vx, yy, value_w, bar_h, [[R(vt, label_size, bold=True)]], anchor="ctr", inset=0)
    if line_at is not None:
        px = plot_x + plot_w * line_at / vmax
        hgt = len(items) * (bar_h + gap) - gap
        s.rect(px - 0.012, y - 0.12, 0.024, hgt + 0.24, BRICK)
        s.text(px - 1.0, y - 0.5, 2.0, 0.32, [[R(line_label, 12, BRICK, bold=True)]], align="ctr", inset=0)


def big_stat(s, x, y, w, h, big, small, color=DARK, big_size=48, kind=None, icon_bg=TEAL_BG, icon_fg=TEAL):
    s.card(x, y, w, h)
    tx = x + 0.3
    if kind:
        icon(s, kind, x + 0.62, y + 0.62, 0.64, bg=icon_bg, fg=icon_fg)
    s.text(tx, y + 1.0, w - 0.6, 0.95, [[R(big, big_size, color, bold=True, font=HEAD)]], anchor="b", inset=0)
    s.text(tx, y + 2.0, w - 0.6, 0.7, [[R(small, 14, MUTED)]], inset=0)


# ---------------------------------------------------------------- slides
def build():
    CI_F, CI_X = wilson(FINAL[0], FINAL[1]), wilson(*acc_total('v3_set3_all')[:2])
    S = []
    tea, lca = SEARCH["TEA"]["records"], SEARCH["LCA"]["records"]

    # 1 ----------------------------------------------------------- title (plain words for non-experts)
    s = Slide(DARK, notes=(
        "[0:00-0:30] Learn this by heart.\n"
        "Good morning. Imagine your lab has just made a new solar cell. It works well. Now someone asks: what "
        "would it cost to make in a factory? A chatbot answers in seconds. But where does the number come from? "
        "Can anyone check it? My project is Paper2Cost. It is an AI agent. It reads the research paper. "
        "It works out the factory cost. And every number points back to a page in a paper."))
    frame(s, "", "XMUM AI Agent Innovation Competition 2026", "", dark=True)
    s.image(10.13, 0.22, 2.6, 2.6 * 411 / 1670, ASSETS / "aqoma_lab_logo_dark.png",
            name="AQOMA LAB, Xiamen University Malaysia")
    s.text(X0, 1.55, 7.0, 1.2, [[R("Paper2Cost", 66, AMBER, bold=True, font=HEAD)]], inset=0, name="Project name")
    s.text(X0, 2.8, 7.0, 1.6, [[R("An AI agent that reads a solar-cell research paper and works out what the cell "
                                  "would cost to make in a factory. Every number points back to the paper.", 22,
                                  WHITE)]], inset=0, name="Tagline")
    chips = [("Paper", 1.1), ("AI reads it", 1.5), ("Code checks it", 1.75), ("Factory cost", 1.6)]
    cx = X0
    for k, (c, wch) in enumerate(chips):
        last = k == len(chips) - 1
        s.text(cx, 4.55, wch, 0.5, [[R(c, 14, DARK if last else WHITE, bold=True)]], fill=AMBER if last else DARK2,
               align="ctr", anchor="ctr", geom="roundRect", adj={"adj": 50000})
        if not last:
            s.arrow(cx + wch + 0.06, 4.8, cx + wch + 0.26, 4.8, color=AMBER, lw=1.75)
        cx += wch + 0.32
    s.text(X0, 5.6, 7.0, 0.45, [[R("Zhao Qianhui", 20, AMBER, bold=True)]], inset=0, name="Presenter")
    s.text(X0, 6.05, 7.0, 0.4, [[R("New Energy Science and Engineering, Xiamen University Malaysia", 15, LIGHT)]],
           inset=0, name="Programme")
    s.text(X0, 6.45, 7.0, 0.4, [[R("Supervisor: Havid Aqoma", 15, LIGHT)]], inset=0, name="Supervisor")
    stack(s, 7.75, 5.55, 2.5, 0.75, 0.42, label_x=10.5, label_color=WHITE, line_color="5E6E7C", dark=True,
          labels=["Glass (bottom)", "Charge layer", "Perovskite: catches light", "Charge layer", "Gold contact (top)"],
          label_w=2.3)
    s.text(7.75, 5.95, 5.0, 0.7, [[R("A solar cell is a stack of thin layers. Each layer becomes a line in the cost.",
                                     13, LIGHT, italic=True)]], inset=0)
    S.append(s)

    # 2 ----------------------------------------------------------- problem: a paper is a recipe with no prices
    s = Slide(notes=(
        "[0:30-1:15]\n"
        "First, what is a perovskite solar cell? It is a new kind of solar cell. It is made from cheap materials, "
        "in thin layers. Labs publish new designs all the time. "
        "A lab paper is like a recipe. It lists the layers, how much of each material, the steps, and how well "
        "the cell works. But it has no price list. It never says what the cell would cost to make in a factory. "
        f"Some researchers do work out costs: this month I found {tea} such papers. But each one uses its own "
        "prices, factory size and year, so their answers cannot be compared. "
        "So labs choose their materials without knowing the cost."))
    frame(s, 2, 0, "A solar-cell paper is like a recipe with no prices")
    s.card(X0, 1.95, 6.3, 4.75)
    s.text(X0 + 0.3, 2.08, 5.8, 1.0, [[R("Perovskite solar cell: ", 15, bold=True),
                                        R("a new kind of solar cell, made from cheap materials in thin layers. "
                                          "Labs publish new designs all the time.", 15)]], anchor="ctr", inset=0)
    s.rect(X0 + 0.3, 3.18, 5.7, 0.012, LINE)
    s.text(X0 + 0.3, 3.3, 5.8, 0.4, [[R("Each lab paper tells you:", 15, MUTED, bold=True)]], inset=0)
    told = [("check", "the layers and the materials"), ("check", "how much of each material"),
            ("check", "the steps to make it"), ("check", "how well it turns sunlight into power"),
            ("cross", "what it would cost to make in a factory")]
    for k, (st, t) in enumerate(told):
        y = 3.78 + k * 0.54
        status(s, st, X0 + 0.5, y + 0.22, 0.32)
        s.text(X0 + 0.85, y, 5.2, 0.44, [[R(t, 17, BRICK if st == "cross" else TEXT, bold=(st == "cross"))]],
               anchor="ctr", inset=0)
    rx, rw = X0 + 6.6, CW - 6.6
    s.card(rx, 1.95, rw, 2.3, fill=AMBER_BG)
    icon(s, "flask", rx + 0.62, 3.1, 0.66, bg=AMBER, fg=DARK)
    s.text(rx + 1.2, 2.05, rw - 1.45, 2.1, [[R("So labs choose their materials ", 19),
                                             R("without knowing what the cell would cost to make.", 19, bold=True)]],
           anchor="ctr", inset=0)
    s.card(rx, 4.45, rw, 2.25)
    s.text(rx + 0.3, 4.55, 1.9, 1.0, [[R(str(tea), 44, DARK, bold=True, font=HEAD)]], anchor="ctr", inset=0)
    s.text(rx + 2.1, 4.6, rw - 2.35, 0.95, [[R("research papers do work out the cost of these cells.", 15, TEXT)]],
           anchor="ctr", inset=0)
    s.text(rx + 0.3, 5.6, rw - 0.55, 1.0, [[R("But each one uses its own prices, factory size and year, ", 15, MUTED),
                                            R("so their answers cannot be compared.", 15, TEXT, bold=True)]],
           inset=0)
    source(s, f"OpenAlex title-and-abstract search, 2026-12-12, query of notes/CLAUDE.md A11 (search_rerun/, [C]). "
              "'Cannot be compared': supervisor's scan found no harmonised perovskite cost study, 2026-10-25 "
              "(CLAUDE.md A3, [C]).")
    S.append(s)

    # 3 ----------------------------------------------------------- users and why it is hard (plain words)
    s = Slide(notes=(
        "[1:15-1:55]\n"
        "Who needs a cost? First, lab researchers. They make new solar cells and ask: is my new cell cheap to "
        "make? Their papers give no cost. Second, cost researchers, like my supervisor's group. They compare "
        "many studies. Today they type every price in by hand. Why is it hard? To cost one cell by hand, you must "
        "find 171 numbers in papers: prices, amounts, machines and staff. And it is easy to get wrong. In my "
        "tests, one small scaling slip made a cell look twelve times too expensive."))
    frame(s, 3, 0, "Working out a cost by hand is slow, and easy to get wrong")
    users = [("Lab researchers", "make new solar cells", AMBER, "flask",
              "“Is my new cell cheap to make?”", "Their papers give no cost."),
             ("Cost researchers", "compare cost studies", TEAL, "chart",
              "“Which design is cheapest?”", "Every price is typed in by hand.")]
    for k, (who, what, col, kind, ask, today) in enumerate(users):
        x = X0 + k * 4.05
        s.card(x, 1.95, 3.8, 3.55)
        icon(s, kind, x + 0.6, 2.55, 0.66, bg=col, fg=DARK if col == AMBER else WHITE)
        s.text(x + 1.1, 2.2, 2.6, 0.45, [[R(who, 19, bold=True, font=HEAD)]], inset=0)
        s.text(x + 1.1, 2.62, 2.6, 0.4, [[R(what, 13, MUTED, italic=True)]], inset=0)
        s.text(x + 0.3, 3.25, 3.25, 1.0, [[R(ask, 19, TEXT, italic=True)]], inset=0)
        status(s, "cross", x + 0.41, 4.72, 0.26)
        s.text(x + 0.65, 4.45, 3.0, 0.55, [[R("Today: ", 15, BRICK, bold=True), R(today, 15, TEXT)]], anchor="ctr",
               inset=0)
    s.text(X0, 5.75, 7.85, 0.75, [[R("Both need a cost that is fast ", 17, bold=True),
                                   R("and that anyone can check, number by number.", 17)]],
           fill=AMBER_BG, geom="roundRect", adj={"adj": 9000}, anchor="ctr", inset=0.2)
    px = X0 + 8.25
    s.text(px, 1.95, 3.88, 0.4, [[R("Why it is hard", 16, MUTED, bold=True)]], inset=0)
    pains = [("171", "numbers to find in papers to cost one cell by hand: prices, amounts, machines, staff"),
             ("12×", "too high: in my tests, a lab amount for one tiny cell was wrongly used for a whole panel")]
    for k, (big, small) in enumerate(pains):
        y = 2.4 + k * 2.08
        s.card(px, y, 3.88, 1.9)
        s.text(px + 0.25, y + 0.1, 3.4, 0.8, [[R(big, 40, BRICK if k == 1 else DARK, bold=True, font=HEAD)]],
               anchor="ctr", inset=0)
        s.text(px + 0.25, y + 0.9, 3.45, 0.95, [[R(small, 14, TEXT)]], inset=0)
    source(s, "171 inputs: make_ranges.py, Chang 2017 Seq C; 12×: zhang2024b 58.5 vs 699.9 USD2025/m2 after a lab "
              "per-cell amount was scaled to 1 m2 (notes/tea_README.md, predictions.md) [C].")
    S.append(s)

    # 4 ----------------------------------------------------------- gap / new (plain words)
    s = Slide(notes=(
        "[1:55-2:35]\n"
        "Today there are two ways to get a cost. By hand: an expert looks up every price. You can trust it, "
        "but it is slow. Or a chatbot: fast, but it gives no source. It can even make numbers up. "
        "And nobody checks it. Paper2Cost takes the best of both. For every number, the agent writes down the page "
        "and the exact sentence. Then a program checks every line. A person looks only at the doubtful ones. "
        "One paper takes about ten to twelve minutes, on its own."))
    frame(s, 4, 1, "A chatbot's number cannot be checked; Paper2Cost's can")
    cols = [("By hand", "person"), ("Chatbot alone", "AI"), ("Paper2Cost", "shield")]
    rowsx = [("How fast?", [("cross", "Slow: every price looked up by hand"), ("check", "Seconds"),
                            ("check", "About 10-12 minutes per paper, on its own")]),
             ("Where does each number come from?", [("dash", "Only if the expert writes it down"),
                                                    ("cross", "No source; it can make numbers up"),
                                                    ("check", "The page and the exact sentence in the paper")]),
             ("Who checks it?", [("dash", "The same person"), ("cross", "Nobody"),
                                 ("check", "A program checks every number; a person checks the doubtful ones")])]
    lx, cw0, cw = X0, 2.6, 3.12
    tx = lx + cw0 + 2 * (cw + 0.12)
    s.rect(tx, 1.95, cw, 4.75, TEAL_BG)
    for j, (c, kind) in enumerate(cols):
        x = lx + cw0 + j * (cw + 0.12)
        hl = j == 2
        s.text(x, 1.95, cw, 0.7, [[R(c, 19, WHITE if hl else TEXT, bold=True, font=HEAD)]],
               fill=DARK if hl else None, align="ctr", anchor="ctr")
    for i, (lab, cells) in enumerate(rowsx):
        y = 2.85 + i * 1.28
        s.rect(lx, y + 1.2, cw0 + 3 * cw + 0.24, 0.012, LINE)
        s.text(lx, y, cw0 - 0.15, 1.15, [[R(lab, 16, MUTED, bold=True)]], anchor="ctr", inset=0)
        for j, (st, c) in enumerate(cells):
            x = lx + cw0 + j * (cw + 0.12)
            status(s, st, x + 0.3, y + 0.58, 0.34)
            s.text(x + 0.6, y, cw - 0.7, 1.15, [[R(c, 16, TEXT, bold=(j == 2))]], anchor="ctr", inset=0)
    source(s, "Run time: fan2024a, file times in pilot/out/, 2026-12-12: about 10-12 min per paper (update pack "
              "2026-12-14) [C]; checks: pilot/tea/run_swap_agent.py (GATES, completeness()). Ticks and crosses: my judgement.")
    S.append(s)

    # 5 ----------------------------------------------------------- the whole system, in plain words
    a3 = acc_total("v3_set3_all")
    s = Slide(notes=(
        "[2:35-3:15]\n"
        "Here is the whole system. First, AI finds research papers and sorts out the useful ones. "
        "Then two AI agents share the work. Agent 1 reads papers that already have prices. It copies every "
        "price and amount, with the page and the sentence it came from. That builds a price list. "
        "Agent 2 takes a paper about a new cell, which has no cost. It swaps the new layers into a known "
        "factory and adds up the cost from the price list. A program checks every line. I check only the "
        "doubtful ones. I checked both agents by hand: 96 % and 98 % of their numbers were right. "
        "Here is Agent 2 at work."))
    frame(s, 5, 1, "How it works: two AI agents, one builds a price list, one prices a new cell")
    s.card(X0, 1.95, 8.75, 4.75)
    bx = X0 + 0.25
    yt, yb, bh = 2.3, 4.15, 1.2          # top row, bottom row, box height

    def box(x, y, w, h, head, sub, fill, ink, line=None):
        s.text(x, y, w, h, [[R(head, 14, ink, bold=True)], [R(sub, 12, ink)]], fill=fill, line=line, lw=0.75,
               geom="roundRect", adj={"adj": 12000}, align="ctr", anchor="ctr", inset=0.08, spc=2)

    ym = (yt + yb + bh) / 2 - bh / 2
    box(bx, ym, 1.15, bh, "Find", "511 papers found online", PANEL, TEXT, line=LINE)
    s.arrow(bx + 1.19, ym + bh / 2, bx + 1.41, ym + bh / 2, color=MUTED)
    box(bx + 1.43, ym, 1.15, bh, "AI sorts", "useful or not", PANEL, TEXT, line=LINE)
    jx = bx + 2.75
    s.arrow(bx + 2.6, ym + bh / 2, jx, ym + bh / 2, color=MUTED, head=False)
    s.arrow(jx, yt + bh / 2, jx, yb + bh / 2, color=MUTED, head=False)
    rows5 = [(yt, "Cost papers", "already have prices", "Agent 1", "copies every price, with its page and sentence",
              TEAL, "Price list", "prices, amounts, sources"),
             (yb, "New-cell papers", "no cost given", "Agent 2", "swaps the new layers into a known factory",
              DARK, "Factory cost", "USD per m² and per W")]
    for y, pa, pb, ag, ad, col, oa, ob in rows5:
        s.arrow(jx, y + bh / 2, jx + 0.2, y + bh / 2, color=MUTED)
        box(jx + 0.22, y, 1.5, bh, pa, pb, WHITE, TEXT, line=LINE)
        s.arrow(jx + 1.76, y + bh / 2, jx + 1.98, y + bh / 2, color=MUTED)
        box(jx + 2.0, y, 1.95, bh, ag, ad, col, WHITE)
        s.arrow(jx + 3.99, y + bh / 2, jx + 4.21, y + bh / 2, color=MUTED)
        box(jx + 4.23, y, 1.32, bh, oa, ob, AMBER_BG, TEXT, line="F2D77A")
    # the price list feeds agent 2
    s.arrow(jx + 4.89, yt + bh + 0.05, jx + 4.89, yt + bh + 0.32, color=AMBER, lw=1.5, dash=True, head=False)
    s.arrow(jx + 4.89, yt + bh + 0.32, jx + 2.97, yt + bh + 0.32, color=AMBER, lw=1.5, dash=True, head=False)
    s.arrow(jx + 2.97, yt + bh + 0.32, jx + 2.97, yb - 0.05, color=AMBER, lw=1.5, dash=True)
    s.text(jx + 3.05, yt + bh + 0.05, 1.8, 0.27, [[R("prices go to Agent 2", 11, "8A6A00", italic=True)]], inset=0)
    s.text(bx, 5.65, 8.25, 0.75, [[R("A program checks every line. ", 14, TEXT, bold=True),
                                   R("Doubtful lines go to a person (me).", 14, TEXT)]],
           fill=TEAL_BG, geom="roundRect", adj={"adj": 15000}, align="ctr", anchor="ctr", inset=0.1)
    stats = [(f"{a3[2]:.1f} %", DARK, "Agent 1 copied right",
              f"{a3[0]} of {a3[1]} numbers, 5 papers,\nall checked by hand"),
             (f"{FINAL[2]:.1f} %", TEAL, "Agent 2 got right",
              f"{FINAL[0]} of {FINAL[1]} cost lines, 3 papers\nit had never seen")]
    for k, (big, col, lab, sub) in enumerate(stats):
        y = 1.95 + k * 2.43
        s.card(9.6, y, 3.13, 2.32)
        s.text(9.85, y + 0.15, 2.7, 0.75, [[R(big, 34, col, bold=True, font=HEAD)]], anchor="ctr", inset=0)
        s.text(9.85, y + 0.95, 2.7, 0.4, [[R(lab, 15, bold=True)]], inset=0)
        s.text(9.85, y + 1.38, 2.75, 0.85, [[R(sub, 13, MUTED)]], inset=0)
    source(s, f"Sorting: 511 OpenAlex records, blind check right on 46 of 50 (92.0 %). Agent 1: accuracy_v3_set3_all.csv, "
              f"95 % interval {CI_X[0]:.0f}-{CI_X[1]:.0f} %; Agent 2: swap_check_swap_v4_final_score.csv, 95 % interval "
              f"{CI_F[0]:.0f}-{CI_F[1]:.0f} % (Wilson); notes/pilot_README.md [C].")
    S.append(s)

    # 6 ----------------------------------------------------------- demo, in plain words
    gold_q = GOLD["source_quote"]
    cao = next(r for r in rows(DATA / "cao2022a_swap_v4_cost.csv") if r["case"] == "FAMA_x0.05")
    n_missing = len([x for x in cao["not_costed"].split(";") if "number missing" in x])
    s = Slide(notes=(
        "[3:15-5:15] Live demo on paper2cost.pages.dev (supervisor: no video needed). Open the site, upload the paper, "
        "enter the code and press Run; while it runs (about 90 s), talk through this slide. If the network fails, "
        "play the backup recording (DEMO_SCRIPT.md).\n"
        "Here is one real example. The paper is about a new solar cell with a gold contact. The AI had never seen it. "
        "The paper gives no cost. Agent 2 started from a published factory model, Chang 2017, which used a silver "
        "contact. It swapped silver for gold. On the left is that one line of the cost. "
        "How much gold: 5 grams per square metre. The price: 46 dollars per gram, in 2016 money. "
        "And where it came from: Chang 2017, page 12, word for word. "
        f"A program ran its checks: {len(GOLD_PASS)} passed, {len(GOLD_NA)} were not needed for this line. "
        "I checked it myself: correct. "
        f"On the right is the answer for the whole cell, as statistics from 5,000 random runs. The most likely cost is "
        f"about {float(STATS[('cao2022a', 'FAMA_x0.05')]['most_likely_USD2025_per_m2']):.0f} dollars per square metre, in "
        f"2025 money. The average is {float(STATS[('cao2022a', 'FAMA_x0.05')]['mean_USD2025_per_m2']):.0f}, because a few "
        f"runs are very costly. Eight in ten runs fall between {float(cao['p10']):.0f} and {float(cao['p90']):.0f}. "
        f"{n_missing} small items had no price, so this is a lower bound: the real cost is at least this much. "
        "The report lists those items instead of guessing. You can try it yourself on our website."), bg=DARK)
    frame(s, 6, 1, "Example: a new cell priced, with every number traced", dark=True)
    # left: one line of the cost, as on the check page (redrawn in English from the row's own fields)
    cx0, cw7 = X0, 7.25
    s.card(cx0, 1.95, cw7, 4.15)
    s.text(cx0 + 0.3, 2.08, cw7 - 0.6, 0.3, [[R("ONE LINE OF THE COST, AS I CHECKED IT", 10, MUTED, bold=True)]],
           inset=0)
    s.text(cx0 + 0.3, 2.36, cw7 - 0.6, 0.45, [[R("Silver contact  →  ", 19, bold=True, font=HEAD),
                                               R("Gold", 19, "8A6A00", bold=True, font=HEAD),
                                               R("   the new cell uses gold", 13, MUTED, italic=True)]], inset=0)
    vals = [("HOW MUCH", f"{GOLD['new_usage_nominal']} g per m²",
             f"could be {GOLD['new_usage_low']} to {GOLD['new_usage_high']}"),
            ("PRICE", f"{GOLD['new_price_nominal']} USD per g",
             f"could be {GOLD['new_price_low']} to {GOLD['new_price_high']}"),
            ("PRICE YEAR", GOLD["new_price_year"], "turned into 2025 money")]
    for k, (lab, v, sub) in enumerate(vals):
        x = cx0 + 0.3 + k * 2.25
        s.rect(x, 2.9, 2.1, 0.95, PANEL, geom="roundRect", adj={"adj": 9000})
        s.text(x + 0.15, 2.95, 1.9, 0.25, [[R(lab, 10, MUTED, bold=True)]], inset=0)
        s.text(x + 0.15, 3.17, 1.9, 0.4, [[R(v, 18, bold=True)]], inset=0)
        s.text(x + 0.15, 3.53, 1.9, 0.28, [[R(sub, 11, MUTED)]], inset=0)
    s.text(cx0 + 0.3, 3.98, cw7 - 0.6, 0.8, [
        [R(f"Where it came from: Chang 2017, page {GOLD['source_page']} (a row of its price table)", 12, TEAL, bold=True)],
        [R(f"“{gold_q}”", 14, TEXT, italic=True)]], fill=TEAL_BG, geom="roundRect", adj={"adj": 9000}, inset=0.12)
    s.text(cx0 + 0.3, 4.9, cw7 - 0.6, 0.62, [[
        R("Checked by the code gates: ", 12.5, TEAL, bold=True),
        R(f"the quote is really on page {GOLD['source_page']}, the numbers match it, and the unit and price year "
          f"are right ({len(GOLD_PASS)} checks passed).", 12.5, TEXT)]], inset=0)
    status(s, "check", cx0 + 0.47, 5.78, 0.34)
    s.text(cx0 + 0.75, 5.61, 4.0, 0.34, [[R("Checked by me: ", 14, MUTED), R(GOLD_VERDICT, 14, TEAL, bold=True)]],
           anchor="ctr", inset=0)
    # right: the answer for the whole cell (numbers from the same saved run)
    rx, rw = 8.15, X0 + CW - 8.15
    s.text(rx, 1.95, rw, 0.3, [[R("THE ANSWER FOR THE WHOLE CELL", 11, AMBER, bold=True)]], inset=0)
    s.rect(rx, 2.32, rw, 3.78, DARK2, geom="roundRect", adj={"adj": 5000})
    st = STATS[("cao2022a", "FAMA_x0.05")]
    s.text(rx + 0.3, 2.45, rw - 0.6, 0.3, [[R("Most likely cost to make, per square metre", 13, LIGHT)]], inset=0)
    s.text(rx + 0.3, 2.75, rw - 0.6, 0.85, [[R(f"≈ {float(st['most_likely_USD2025_per_m2']):.0f} USD", 40, AMBER,
                                              bold=True, font=HEAD)]], anchor="ctr", inset=0)
    s.text(rx + 0.3, 3.62, rw - 0.6, 0.35, [[R("in 2025 money, from 5,000 Monte Carlo runs", 13, LIGHT)]], inset=0)
    facts = [("Average", f"≈ {float(st['mean_USD2025_per_m2']):.0f} USD per m² (a few costly runs pull it up)"),
             ("Range", f"{float(st['p10']):.0f} to {float(st['p90']):.0f} USD per m² (8 in 10 runs)"),
             ("Lower bound", f"{n_missing} small items had no price, so the real cost is at least this. "
                             "They are listed, not guessed.")]
    for k, (a, b) in enumerate(facts):
        y = 4.05 + k * 0.6
        s.text(rx + 0.3, y, 1.4, 0.55, [[R(a, 13, WHITE, bold=True)]], inset=0)
        s.text(rx + 1.7, y, rw - 1.95, 0.6, [[R(b, 13, LIGHT)]], inset=0)
    s.text(X0, 6.25, CW, 0.5, [[R("Live demo  ", 14, AMBER, bold=True),
                               R("upload any paper, get its cost:  ", 14, LIGHT),
                               R("paper2cost.pages.dev", 14, WHITE, bold=True),
                               R("     no install, runs in the browser", 14, LIGHT)]],
           fill=DARK2, geom="roundRect", adj={"adj": 15000}, anchor="ctr", inset=0.2)
    source(s, "data/cao2022a_swap_v4.csv (row L_Au, gate_* columns), cao2022a_swap_v4_cost.csv and cost_stats_swap_v4.csv (case "
              "FAMA_x0.05; most likely = peak of a kernel density of 5,000 Monte Carlo runs; range = P10-P90); card redrawn in English from check_pages/swap_check_page_swap_v4_final.html; "
              "verdict: data/swap_check_swap_v4_final.csv; demo: python3 -I pilot/run_demo.py, run 2026-12-14 [C].", dark=True)
    S.append(s)

    # 7 ----------------------------------------------------------- inside agent 2, in plain words
    s = Slide(notes=(
        "[5:15-5:50]\n"
        "Inside Agent 2 there are five steps. One: the AI reads the paper and lists every layer, with a quote. "
        "Two: it swaps those layers into a published factory model, Chang 2017, using prices from the price list. "
        "Three: a program checks every line. Lines that fail go back to the AI once to be fixed. "
        "Four: I check only the doubtful lines. Five: a program, not the AI, adds up the cost in 2025 dollars, "
        "and gives a likely range. The AI is Claude Opus 5.5. It can read files but not change them, and every "
        "step is logged."))
    frame(s, 7, 1, "Inside Agent 2: five steps, and a program, not the AI, does the maths")
    steps = [("Read", "the paper; list every\nlayer, with a quote", DARK, "doc", "AI"),
             ("Swap", "put the new layers into\na known factory", DARK, "swap", "AI"),
             ("Check", "11 code gates:\nautomatic checks on every line", TEAL, "shield", "PROGRAM"),
             ("Person", "I check only the\ndoubtful lines", AMBER, "person", "ME"),
             ("Cost", "adds it up in 2025\ndollars, with a range", TEAL, "$", "PROGRAM")]
    step_w = 2.426
    cy = 2.62
    centers = [X0 + step_w / 2 + k * step_w for k in range(5)]
    for k, (t, sub, col, kind, who) in enumerate(steps):
        c = centers[k]
        if k < 4:
            s.arrow(c + 0.6, cy - (0.1 if k == 1 else 0), centers[k + 1] - 0.6, cy - (0.1 if k == 1 else 0),
                    color=MUTED, lw=2)
        icon(s, kind, c, cy, 1.0, bg=col, fg=DARK if col == AMBER else WHITE)
        s.text(c + 0.22, cy - 0.62, 0.38, 0.38, [[R(str(k + 1), 13, DARK, bold=True)]], fill=WHITE, line=col, lw=1.5,
               geom="ellipse", align="ctr", anchor="ctr", inset=0)
        s.text(c - 1.15, cy + 0.6, 2.3, 0.28, [[R(who, 10, {"AI": MUTED, "PROGRAM": TEAL, "ME": "8A6A00"}[who],
                                                  bold=True)]], align="ctr", inset=0)
        s.text(c - 1.15, cy + 0.85, 2.3, 0.4, [[R(t, 18, bold=True, font=HEAD)]], align="ctr", inset=0)
        s.text(c - 1.15, cy + 1.25, 2.3, 0.6, [[R(sub, 13, TEXT)]], align="ctr", inset=0)
    # repair round: a back arrow under the forward arrow between Swap and Check
    s.arrow(centers[2] - 0.6, cy + 0.14, centers[1] + 0.6, cy + 0.14, color=TEAL, lw=2)
    s.text(centers[1] + 0.5, cy + 0.22, 1.42, 0.42, [[R("failed lines go\nback to the AI", 10, TEAL, italic=True, bold=True)]],
           align="ctr", inset=0)
    tech = [("AI", "The AI", "Claude Opus 5.5 as an agent with read-only tools: it reads the paper but cannot "
                             "change any file. Every tool call is logged."),
            ("book", "What it knows", "A price list from 70 cost papers (built by Agent 1), and a published "
                                      "factory model, Chang 2017, to start from."),
            ("cloud", "Data it looks up", "OpenAlex to find papers; US CPI and World Bank exchange rates turn old "
                                          "prices into 2025 dollars."),
            ("</>", "Monte Carlo", "The program works out the cost 5,000 times with different likely prices, "
                                   "giving a range. 118 unit tests.")]
    tw = (CW - 3 * 0.25) / 4
    for k, (kind, lab, txt) in enumerate(tech):
        x = X0 + k * (tw + 0.25)
        s.card(x, 4.75, tw, 1.95)
        icon(s, kind, x + 0.45, 5.17, 0.5, bg=PANEL, fg=DARK)
        s.text(x + 0.82, 4.95, tw - 0.9, 0.45, [[R(lab, 15, bold=True)]], anchor="ctr", inset=0)
        s.text(x + 0.22, 5.55, tw - 0.4, 1.1, [[R(txt, 12.5, TEXT)]], inset=0)
    source(s, "pilot/tea/run_paper_tea.py, run_swap_agent.py (claude -p, read-only tools, audited tool calls), model.py "
              "(seed 20261211, 5000 runs); price index: US BLS CPI-U; notes/tea_README.md; 118 tests in pilot/tests, "
              "run 2026-12-14 (run_demo_output.txt) [C].")
    S.append(s)

    # 8 ----------------------------------------------------------- autonomy
    n_rows, n_flag = sum(AGENT_ROWS.values()), sum(FLAGGED.values())
    s = Slide(notes=(
        "[5:50-6:25]\n"
        "Who does what? The agent works alone. It decides which layers change. It finds each price and repairs its "
        "own failed rows. Code makes the trust decision. When a price cannot be found, code marks the cost as a "
        f"lower bound. It does not guess. I set the rules. I judge only the flagged rows: in the final test, "
        f"{n_flag} of {n_rows}. The agent does the work. A person signs off."))
    frame(s, 8, 1, "The AI does the work, a program checks it, a person has the final say")
    colsx = [("AI", "works on its own", DARK, WHITE, "C9D3DC", "AI", "Does the work",
              ["Reads the paper, picks the steps",
               "Finds prices in 70 papers",
               "Fixes lines the checks send back"]),
             ("Program", "fixed rules, no AI", TEAL, WHITE, "DCE6FF", "shield", "Checks every line",
              ["11 code gates on every line",
               "No price? A lower bound, never a guess",
               "Monte Carlo range, in 2025 dollars"]),
             ("Person", "the student", AMBER, DARK, "5C4A00", "person", "Signs off",
              ["Sets the rules",
               "Checks only the flagged lines",
               "Makes the final call"])]
    cwid = 3.45
    gap6 = (CW - 3 * cwid) / 2
    for k, (head, sub, col, tcol, scol, kind, big, items) in enumerate(colsx):
        x = X0 + k * (cwid + gap6)
        s.rect(x, 1.95, cwid, 3.45, col, geom="roundRect", shadow=True, adj={"adj": 6000}, name=f"Role {head}")
        icon(s, kind, x + 0.65, 2.6, 0.78, bg=WHITE, fg=col if col != AMBER else DARK)
        s.text(x + 1.2, 2.22, cwid - 1.3, 0.45, [[R(head, 22, tcol, bold=True, font=HEAD)]], inset=0)
        s.text(x + 1.2, 2.64, cwid - 1.3, 0.35, [[R(sub, 13, scol, italic=True)]], inset=0)
        s.text(x + 0.3, 3.2, cwid - 0.5, 0.45, [[R(big, 19, tcol, bold=True)]], inset=0)
        s.text(x + 0.3, 3.8, cwid - 0.5, 1.5, [[R(t, 14, scol)] for t in items], inset=0, spc=8)
        if k < 2:
            ax = x + cwid + 0.08
            s.arrow(ax, 3.67, ax + gap6 - 0.16, 3.67, color=MUTED, lw=2.5)
            s.text(ax - 0.12, 3.25, gap6 + 0.08, 0.35, [[R(["every line", "flagged"][k], 11, MUTED, bold=True)]],
                   align="ctr", inset=0)
    # proportion bar of the final test
    by, bw = 6.05, CW
    n_ok = n_rows - n_flag
    s.text(X0, 5.62, CW, 0.35, [[R(f"Final test: the AI wrote {n_rows} cost lines for 3 papers", 14, MUTED, bold=True)]],
           inset=0)
    s.text(X0, by, bw * n_ok / n_rows, 0.58, [[R(f"{n_ok} lines passed every gate", 14, WHITE, bold=True)]],
           fill=TEAL, anchor="ctr", inset=0.15)
    s.text(X0 + bw * n_ok / n_rows, by, bw * n_flag / n_rows, 0.58,
           [[R(f"{n_flag} lines flagged for me to check", 14, DARK, bold=True)]], fill=AMBER, anchor="ctr", align="r",
           inset=0.15)
    source(s, "data/cao2022a_swap_v4.csv, tong2019a_swap_v4.csv, fan2024a_swap_v4.csv (column needs_human_check) [C].")
    S.append(s)

    # 9 ----------------------------------------------------------- engine validation
    s = Slide(notes=(
        "[6:25-6:55]\n"
        "Before trusting any new cost, I tested the cost engine itself. With no layer changed, it must reproduce "
        "Chang 2017. It does. The median is 107.5 against 107 dollars per square metre. That is half a percent "
        "apart. The nominal cost is 0.8 percent apart. The low and high ends match too. Some formulas are not "
        "printed in the paper. They were rebuilt and labelled as assumptions."))
    frame(s, 9, 2, "Unchanged, the engine reproduces the published cost within 1 %")
    s.card(X0, 1.95, 7.75, 4.75)
    chart_head(s, X0 + 0.3, 2.07, 7.2, "Published vs rebuilt factory cost, Chang 2017 sequence C",
               "USD per m² (paper dollars); low end, median and high end of the cost range")
    s.rect(X0 + 0.3, 2.95, 0.2, 0.2, "8D99A4")
    s.text(X0 + 0.58, 2.88, 2.2, 0.34, [[R("Chang 2017 (paper)", 14)]], anchor="ctr", inset=0)
    s.rect(X0 + 2.75, 2.95, 0.2, 0.2, TEAL)
    s.text(X0 + 3.03, 2.88, 2.4, 0.34, [[R("Paper2Cost rebuild", 14)]], anchor="ctr", inset=0)
    pairs = [("Low end (P10)", 87.0, 87), ("Median", 107.5, 107), ("High end (P90)", 140.1, 140)]
    base, top, vmax = 6.05, 3.55, 150
    gx0, gw = X0 + 1.05, 0.9
    for gv in (0, 50, 100, 150):
        yy = base - (base - top) * gv / vmax
        if gv:
            s.rect(X0 + 0.85, yy, 6.65, 0.008, LINE)
        s.text(X0 + 0.1, yy - 0.16, 0.65, 0.32, [[R(str(gv), 12, MUTED)]], align="r", anchor="ctr", inset=0)
    s.rect(X0 + 0.85, base, 6.65, 0.02, MUTED)
    for k, (lab, mod, pap) in enumerate(pairs):
        x = gx0 + k * 2.2
        for j, (v, col) in enumerate([(pap, "8D99A4"), (mod, TEAL)]):
            hh = (base - top) * v / vmax
            bx = x + j * (gw + 0.06)
            s.rect(bx, base - hh, gw, hh, col)
            s.text(bx - 0.15, base - hh - 0.38, gw + 0.3, 0.36, [[R(f"{v:g}", 15, bold=True)]], align="ctr",
                   anchor="b", inset=0)
        s.text(x - 0.2, base + 0.1, 2 * gw + 0.46, 0.4, [[R(lab, 14, TEXT, bold=True)]], align="ctr", inset=0)
    s.card(8.65, 1.95, 4.08, 2.3)
    icon(s, "check", 9.2, 2.55, 0.62, bg=TEAL_BG, fg=TEAL)
    s.text(9.65, 2.12, 2.95, 0.9, [[R("+0.5 %", 44, TEAL, bold=True, font=HEAD)]], anchor="ctr", inset=0)
    s.text(8.95, 3.15, 3.6, 0.95, [[R("median difference\n(107.5 vs 107 USD/m², paper dollars)", 15, MUTED)]], inset=0)
    s.card(8.65, 4.45, 4.08, 2.25)
    s.text(8.9, 4.65, 3.65, 2.0, [B(R("Nominal cost: 90.7 vs 90 (+0.8 %)", 15, bold=True)),
                                   B(R("Rebuilt from Tables 5-8 of the paper", 15)),
                                   B(R("Ten other seeds: median 107.0-108.1", 15))], inset=0, spc=8)
    caveat(s, "Formulas the paper does not print were reconstructed and marked as assumptions.")
    source(s, "Chang et al. 2017, Prog. Photovolt., doi 10.1002/pip.2871, Table 10 [V]; run_chang_validation.py, "
              "Seq C, before CPI (notes/tea_README.md; chang2017_seqC_validation.csv) [C].")
    S.append(s)

    # 10 ----------------------------------------------------------- accuracy
    s = Slide(notes=(
        "[6:55-7:30]\n"
        "How accurate is it? Each row is one decision. I judged every row against the paper. All the papers were "
        f"new to the agent. Version 2 got {V2[2]:.1f} percent. After each round I fixed rules and gates. Then I "
        f"froze the agent. I tested three random papers. {FINAL[0]} of {FINAL[1]} rows were correct: "
        f"{FINAL[2]:.0f} percent. My supervisor's pass level is 95. With so few rows, the 95 percent interval is "
        f"{CI_F[0]:.0f} to {CI_F[1]:.0f}."))
    frame(s, 10, 2, f"On three unseen papers the frozen agent got {FINAL[0]} of {FINAL[1]} rows right")
    s.card(X0, 1.95, 7.9, 4.75)
    chart_head(s, X0 + 0.3, 2.07, 7.3, "Rows judged correct by me, per agent version",
               "% of rows, first pass; whiskers: 95 % interval; red line: pass level 95 %")
    pts = [("v2", "first 5 papers", V2), ("v3", "test set 1, 3 new", T1), ("v4", "test set 2, 3 new", T2),
           ("Final, frozen", "3 new papers", FINAL)]
    lo, hi = 70, 100
    px0, px1, py_top, py_bot = X0 + 1.05, X0 + 7.6, 3.35, 5.7

    def yv(v):
        return py_bot - (py_bot - py_top) * (v - lo) / (hi - lo)
    s.rect(px0, yv(100), px1 - px0, yv(95) - yv(100), TEAL_BG)
    for gv in (70, 75, 80, 85, 90, 95, 100):
        s.rect(px0, yv(gv), px1 - px0, 0.008 if gv != 95 else 0.016, BRICK if gv == 95 else LINE)
        s.text(X0 + 0.2, yv(gv) - 0.16, 0.7, 0.32, [[R(f"{gv} %", 12, BRICK if gv == 95 else MUTED, bold=gv == 95)]],
               align="r", anchor="ctr", inset=0)
    s.rect(px0, py_bot, px1 - px0, 0.02, MUTED)
    xs = [px0 + 0.7 + k * (px1 - px0 - 1.75) / 3 for k in range(4)]
    for k, (ver, sub, t3) in enumerate(pts):
        c, n, p = t3[:3]
        clo, chi = wilson(c, n)
        last = k == 3
        col = AMBER if last else (MUTED if k == 0 else TEAL)
        s.rect(xs[k] - 0.012, yv(chi), 0.024, yv(clo) - yv(chi), DARK)
        for cv in (clo, chi):
            s.rect(xs[k] - 0.09, yv(cv) - 0.008, 0.18, 0.016, DARK)
        d = 0.26 if last else 0.22
        s.rect(xs[k] - d / 2, yv(p) - d / 2, d, d, col, geom="ellipse", line=DARK, lw=1.0)
        s.text(xs[k] - 0.9, yv(chi) - 0.36, 1.8, 0.32, [[R(f"{p:.1f} %", 16 if last else 15, TEXT, bold=True),
                                                         R(f"  {c}/{n}", 12, MUTED)]], align="ctr", anchor="b",
               inset=0, spc=0)
        s.text(xs[k] - 0.9, py_bot + 0.1, 1.8, 0.65, [[R(ver, 14, TEXT, bold=True)], [R(sub, 12, MUTED)]],
               align="ctr", inset=0, spc=0)
    s.card(8.8, 1.95, 3.93, 4.75)
    s.text(9.05, 2.08, 3.5, 0.4, [[R("How it was measured", 17, bold=True, font=HEAD)]], inset=0)
    s.text(9.05, 2.55, 3.5, 0.6, [[R(f"{CI_F[0]:.0f}-{CI_F[1]:.0f} %", 30, TEAL, bold=True, font=HEAD)]],
           anchor="ctr", inset=0)
    s.text(9.05, 3.13, 3.5, 0.35, [[R(f"95 % interval of the final test ({FINAL[0]} of {FINAL[1]} rows)", 13, MUTED)]],
           inset=0)
    s.text(9.05, 3.6, 3.5, 0.7, [[R("Before the test I predicted 90 %; the result was ", 14, MUTED),
                                  R(f"{FINAL[2]:.1f} %", 14, TEXT, bold=True), R(".", 14, MUTED)]], inset=0)
    s.rect(9.05, 4.45, 3.45, 0.015, LINE)
    facts = ["Papers drawn by seed; agent frozen first",
             "A row is one decision, not a cost error",
             "Every row judged by me"]
    for k, txt in enumerate(facts):
        y = 4.6 + k * 0.62
        status(s, "check", 9.2, y + 0.27, 0.26)
        s.text(9.45, y, 3.2, 0.55, [[R(txt, 14, TEXT)]], anchor="ctr", inset=0)
    caveat(s, "2 rows I marked unsure are left out of 97/99. Missed decisions (1, 3, 0) are not in the line; with "
              f"them, set 2 is 92.9 %. If laser steps were judged 'delete', the final test gives {LASER_DEL[2]:.1f} %.")
    source(s, "data/swap_check_swap_v4_final_score.csv, _laserdelete_score.csv, swap_check_swap_v3_test_score_FIRSTPASS.csv; "
              "test set 2 first pass and v2: notes/predictions.md, tea_README.md; pass level set by the supervisor; "
              "95 % Wilson interval computed from 97/99; papers drawn by seed 20261212; agent frozen at commit 156520b [C].")
    S.append(s)

    # 11 ---------------------------------------------------------- results table with citations (meeting 12-15)
    s = Slide(notes=(
        "[7:30-7:50]\n"
        "Here are the results for the three new papers, with their full references. For each cell design you see "
        "the most likely cost, the average and the range, all in 2025 dollars per square metre. The gold cell costs "
        "the most. In Tong's paper, the carbon contact is cheaper than silver. All are lower bounds."))
    frame(s, 11, 2, "Three new papers: the gold cell costs most, carbon the least")
    papers_t = [("[1] Cao et al. 2022", "Chem. Eng. J.", "cao2022a",
                 [("FAMA_x0.05", "gold contact (3 recipes, within 1 %)")]),
                ("[2] Tong et al. 2019", "Nano Energy", "tong2019a",
                 [("Ag", "silver contact"), ("carbon", "carbon contact")]),
                ("[3] Fan et al. 2024", "Adv. Mater.", "fan2024a",
                 [("Ag", "silver contact"), ("Au/Mo", "gold + molybdenum contact"),
                  ("Mo no ITO buffer", "molybdenum, no ITO buffer"), ("Ti/Mo", "titanium + molybdenum contact")])]
    score = {r["study_id"]: r for r in rows(DATA / "swap_check_swap_v4_final_score.csv")}
    # range chart, log axis: one bar per cell design (P10-P90), dot = most likely, tick = average
    import math
    ctop = 1.75
    px, dx, a0, a1, nx = X0 + 0.25, X0 + 2.5, X0 + 5.3, X0 + 9.65, X0 + 10.4
    vlo, vhi = 50.0, 1000.0

    def xv(v):
        return a0 + (a1 - a0) * math.log(v / vlo) / math.log(vhi / vlo)
    y0, rh, gap = ctop + 0.82, 0.4, 0.1
    heights = [max(rh * len(c), 0.74) for *_, c in papers_t]
    yend = y0 + sum(heights) + gap * (len(heights) - 1)
    cbot = yend + 0.42
    s.card(X0, ctop, CW, cbot - ctop)
    hd = ctop + 0.08
    s.text(px, hd, 2.2, 0.32, [[R("Paper", 13, MUTED, bold=True)]], inset=0)
    s.text(dx, hd, 2.7, 0.32, [[R("Cell design", 13, MUTED, bold=True)]], inset=0)
    s.text(a0, hd, a1 - a0, 0.32, [[R("Cost to make, 2025 USD per m² (log scale)", 13, MUTED, bold=True)]], inset=0)
    s.text(nx, hd, X0 + CW - 0.2 - nx, 0.32, [[R("Most likely · avg.", 13, MUTED, bold=True)]], align="r", inset=0)
    lg = ctop + 0.42
    s.rect(a0, lg + 0.07, 0.32, 0.15, TEAL_BG, line=TEAL, lw=0.75)
    s.text(a0 + 0.38, lg, 1.5, 0.3, [[R("8 in 10 runs", 12, MUTED)]], anchor="ctr", inset=0)
    s.rect(a0 + 1.6, lg + 0.06, 0.18, 0.18, TEAL, geom="ellipse")
    s.text(a0 + 1.84, lg, 1.2, 0.3, [[R("most likely", 12, MUTED)]], anchor="ctr", inset=0)
    s.rect(a0 + 3.05, lg + 0.02, 0.026, 0.26, DARK)
    s.text(a0 + 3.15, lg, 1.0, 0.3, [[R("average", 12, MUTED)]], anchor="ctr", inset=0)
    for v in (50, 100, 200, 500, 1000):
        s.rect(xv(v) - 0.004, y0 - 0.06, 0.008, yend - y0 + 0.12, LINE)
        s.text(xv(v) - 0.45, yend + 0.08, 0.9, 0.28, [[R(f"{v}", 12, MUTED)]], align="ctr", inset=0)
    y = y0
    for g, ((who, journal, sid, cases), gh) in enumerate(zip(papers_t, heights)):
        if g:
            s.rect(px, y - gap / 2 - 0.004, X0 + CW - 0.2 - px, 0.008, LINE)
        sc = score[sid]
        if int(sc["unsure"]):
            caveat(s, f"{who}: {sc['unsure']} rows I marked unsure are not counted in 'lines right'.")
        s.text(px, y + 0.02, 2.25, 0.74, [
            [R(who, 14, TEXT, bold=True)],
            [R(journal, 12, MUTED, italic=True)],
            [R(f"{sc['correct']} of {int(sc['rows']) - int(sc['unsure'])} lines right", 12, MUTED)]],
            inset=0, spc=0)
        for k, (case, label) in enumerate(cases):
            r = STATS[(sid, case)]
            ml, mean = float(r["most_likely_USD2025_per_m2"]), float(r["mean_USD2025_per_m2"])
            p10, p90 = float(r["p10"]), float(r["p90"])
            cy = y + k * rh + rh / 2
            s.text(dx, cy - rh / 2, 2.8, rh, [[R(label, 14, TEXT)]], anchor="ctr", inset=0)
            s.rect(xv(p10), cy - 0.09, xv(p90) - xv(p10), 0.18, TEAL_BG, line=TEAL, lw=0.75)
            s.rect(xv(mean) - 0.013, cy - 0.15, 0.026, 0.3, DARK)
            s.rect(xv(ml) - 0.095, cy - 0.095, 0.19, 0.19, TEAL, geom="ellipse", line=WHITE, lw=0.75)
            s.text(xv(p90) + 0.1, cy - rh / 2, 0.95, rh, [[R(f"{p10:.0f}–{p90:.0f}", 12, MUTED)]],
                   anchor="ctr", inset=0)
            s.text(nx, cy - rh / 2, X0 + CW - 0.2 - nx, rh, [[R(f"{ml:.0f}", 17, TEAL, bold=True),
                                                             R(f"  ·  {mean:.0f}", 14, MUTED)]],
                   align="r", anchor="ctr", inset=0)
        y += gh + gap
    y = cbot + 0.03
    s.text(X0, y, CW, 0.3, [[R("5,000 random runs per design. ", 12.5, MUTED),
                             R("All are lower bounds: ", 12.5, TEXT, bold=True),
                             R("a few small items had no price and are listed in each report.", 12.5, MUTED)]],
           inset=0)
    refs = ["[1] Cao, X. et al. (2022). Chemical Engineering Journal. doi:10.1016/j.cej.2022.135458",
            "[2] Tong, G. et al. (2019). Nano Energy. doi:10.1016/j.nanoen.2019.104015",
            "[3] Fan, R. et al. (2024). Advanced Materials. doi:10.1002/adma.202309844"]
    s.text(X0, y + 0.33, CW, 0.6, [[R(t, 11.5, TEXT)] for t in refs], inset=0, spc=0)
    source(s, "data/cost_stats_swap_v4.csv (cost_stats.py: the frozen agent's saved output re-costed with the same seeds; "
              "P10, median, P90 match *_swap_v4_cost.csv); lines right: swap_check_swap_v4_final_score.csv; references "
              "checked in OpenAlex 2026-12-15 [C].")
    S.append(s)

    # 11 ---------------------------------------------------------- testing
    s = Slide(notes=(
        "[7:50-8:25]\n"
        "I also tried to break it. I planted nine kinds of error in correct rows. For example: a wrong DOI, an "
        f"invented quote, a wrong page, wrong units. The gates stopped {CAUGHT} of {len(PLANTED)}. There was no "
        "false alarm on the correct rows. The one they miss: a value that contradicts its own quote. Every real "
        "error I found became a new gate. Remember the scaling mistake from the start? The scale gate now stops it."))
    frame(s, 12, 2, f"We tried to break it: the gates stopped {CAUGHT} of {len(PLANTED)} planted errors")
    short = {"wrong_doi": "wrong DOI", "invented_quote": "invented quote", "wrong_page": "wrong page",
             "value_not_in_quote": "value not in quote", "per_m2_read_as_per_W": "per m2 read as per W",
             "per_energy_unit": "per-kWh unit", "price_as_cost": "selling price as cost",
             "category_not_allowed": "value not allowed", "category_contradicts_quote": "value contradicts quote",
             "control_back_contact": "correct row: back contact", "control_tco": "correct row: TCO",
             "control_module_cost": "correct row: module cost"}
    s.card(X0, 1.95, 7.05, 4.75)
    s.text(X0 + 0.3, 2.05, 3.3, 0.35, [[R("12 test rows (song2017a)", 15, TEXT, bold=True, font=HEAD)]], inset=0)
    order = PLANTED + CONTROLS
    gate_x = X0 + 3.6
    ry0, rh = 2.6, 0.33
    s.rect(gate_x, ry0 - 0.08, 0.32, len(order) * rh + 0.1, DARK, geom="roundRect", adj={"adj": 30000})
    icon(s, "shield", gate_x + 0.16, ry0 - 0.32, 0.42, bg=DARK, fg=WHITE)
    for k, r in enumerate(order):
        y = ry0 + k * rh
        planted = r in PLANTED
        stopped = r["sent_to_person"] == "yes"
        s.rect(X0 + 0.3, y + 0.1, 0.14, 0.14, BRICK if planted else TEAL, geom="ellipse")
        s.text(X0 + 0.52, y, 2.75, rh, [[R(short.get(r["case"], r["case"]), 13, TEXT)]], anchor="ctr", inset=0)
        if stopped:
            s.arrow(X0 + 2.85, y + 0.165, gate_x - 0.05, y + 0.165, color=BRICK, lw=1.25)
        else:
            s.arrow(X0 + 2.85, y + 0.165, gate_x + 0.75, y + 0.165, color=TEAL if not planted else BRICK, lw=1.25)
            status(s, "cross" if planted else "check", gate_x + 0.92, y + 0.165, 0.26)
    s.text(gate_x + 1.25, 2.4, 2.1, 1.9, [[R(f"{CAUGHT}/{len(PLANTED)}", 36, BRICK, bold=True, font=HEAD)],
                                          [R("planted errors stopped and sent to a person", 14, TEXT)]],
           fill=BRICK_BG, geom="roundRect", adj={"adj": 8000}, inset=0.15, spc=2)
    s.text(gate_x + 1.25, 4.45, 2.1, 2.1, [[R(f"{FALSE_ALARM}/{len(CONTROLS)}", 36, TEAL, bold=True, font=HEAD)],
                                           [R("false alarms on correct rows", 14, TEXT)],
                                           [R("missed: a value that contradicts its own quote", 12, MUTED, italic=True)]],
           fill=TEAL_BG, geom="roundRect", adj={"adj": 8000}, inset=0.15, spc=2)
    rx = 7.95
    s.text(rx, 1.95, 4.78, 0.4, [[R("Real errors found in my checks  →  gate added", 15, TEXT, bold=True, font=HEAD)]],
           inset=0)
    fixes = [("Lab per-cell amount × 10,000: cost 58.5 → 700 USD/m²", "scale"),
             ("Price left empty although the library had it", "lookup"),
             ("A precursor salt put in the wrong factory step", "place"),
             ("A caesium source missing from the cost", "complete")]
    for k, (err, gate) in enumerate(fixes):
        y = 2.45 + k * 0.86
        s.card(rx, y, 3.35, 0.74)
        s.text(rx + 0.15, y, 3.1, 0.74, [[R(err, 14)]], anchor="ctr", inset=0)
        s.arrow(rx + 3.4, y + 0.37, rx + 3.62, y + 0.37, color=TEAL, lw=1.5)
        s.text(rx + 3.67, y + 0.12, 1.11, 0.5, [[R(gate, 14, WHITE, bold=True)]], fill=TEAL, geom="roundRect",
               adj={"adj": 50000}, align="ctr", anchor="ctr", inset=0)
    s.text(rx, 5.92, 4.78, 0.85, [[R("118 unit tests pass. ", 14, TEXT, bold=True),
                                  R("On 11 saved outputs the new gates caught 9 of 9 known errors and flagged 0 of 216 "
                                    "correct rows.", 14, MUTED)]], inset=0)
    caveat(s, "The 9 of 9 and 0 of 216 on the saved outputs are a development result.")
    source(s, "injected_errors.csv (extraction gates, song2017a); 118 tests in pilot/tests (2026-12-14); gates place, lookup, scale, "
              "complete: notes/tea_README.md 2026-12-12 [C].")
    S.append(s)

    # 12 ---------------------------------------------------------- impact + limits
    CK12 = next(r for r in rows(DATA / "swap_check_swap_v4_owncost_score.csv") if r["study_id"] == "ALL")
    SP12 = [max(x, 1 / x) for x in (float(r["ratio_agent_median_to_own"])
                                    for r in rows(DATA / "own_cost_check_v4_all.csv") if r["group"] == "module")]
    s = Slide(notes=(
        "[8:25-9:15]\n"
        "What is the impact? A lab gets a checked cost for its own cell from one command. Cost researchers get a "
        f"path to put the {tea} cost papers on one basis. That is my next year of research. It runs on a laptop "
        "today. Every new paper grows the price library. The same gates can check carbon next. Now the limits. "
        "The costs are lower bounds. The tests are small. One paper takes ten to twelve minutes. And a paper's own "
        f"cost and ours can differ up to {max(SP12):.1f} times. So we report a range."))
    frame(s, 13, 3, "It can grow to the whole literature; today's costs are lower bounds")
    s.text(X0, 1.75, 7.3, 0.35, [[R("Impact", 16, MUTED, bold=True)]], inset=0)
    tiles = [("flask", AMBER, "Labs", "a sourced cost for their own cell stack, from one command"),
             ("chart", TEAL, "Cost researchers", f"a path to put {tea} cost papers on one basis"),
             ("</>", DARK, "Feasible today", "a laptop, Python and NumPy, one command per paper"),
             ("book", TEAL, "Scales", "every paper grows the price library; same gates for carbon (LCA)")]
    tw12, th12 = 3.6, 1.65
    for k, (kind, col, head, body) in enumerate(tiles):
        x, y = X0 + (k % 2) * (tw12 + 0.18), 2.15 + (k // 2) * (th12 + 0.15)
        s.card(x, y, tw12, th12)
        icon(s, kind, x + 0.55, y + 0.52, 0.62, bg=col, fg=DARK if col == AMBER else WHITE)
        s.text(x + 1.0, y + 0.27, tw12 - 1.1, 0.5, [[R(head, 18, bold=True, font=HEAD)]], anchor="ctr", inset=0)
        s.text(x + 0.3, y + 0.92, tw12 - 0.5, 0.7, [[R(body, 15, TEXT)]], inset=0)
    lx12 = X0 + 2 * tw12 + 0.18 + 0.3
    lw12 = X0 + CW - lx12
    s.card(lx12, 2.15, lw12, 2 * th12 + 0.15)
    icon(s, "!", lx12 + 0.5, 2.62, 0.56, bg=BRICK, fg=WHITE)
    s.text(lx12 + 0.95, 2.35, lw12 - 1.1, 0.55, [[R("Limits", 20, bold=True, font=HEAD)]], anchor="ctr", inset=0)
    s.text(lx12 + 0.3, 3.0, lw12 - 0.45, 2.45, [
        B(R("Lower bounds: ", 14, bold=True), R("some prices missing (e.g. KCl, MACl, CsBr)", 14)),
        B(R("Small tests: ", 14, bold=True), R(f"3 papers; 95 % interval {CI_F[0]:.0f}-{CI_F[1]:.0f} %", 14)),
        B(R("Time: ", 14, bold=True), R("about 10-12 min per paper", 14)),
        B(R("After the freeze: ", 14, bold=True), R(f"{float(CK12['accuracy_pct']):.1f} % of rows right (4 papers); paper vs agent cost {min(SP12):.1f}-{max(SP12):.1f}x apart (slide 17)", 14))], inset=0, spc=4)
    caveat(s, f"Catalogue prices (flagged) are biased high; one judging rule gives {LASER_DEL[2]:.1f} %.")
    road = [("NOW", f"frozen agent: {FINAL[2]:.1f} % on 3 unseen papers", DARK, WHITE),
            ("NEXT", "a layer-map gate; more papers; Monte Carlo per cost component", TEAL, WHITE),
            ("THEN", f"same gates for carbon (LCA); the {tea} cost papers on one basis", AMBER, DARK)]
    rw = CW / 3 + 0.12
    for k, (lab, txt, col, tcol) in enumerate(road):
        x = X0 + k * (rw - 0.18)
        s.text(x, 5.78, rw, 1.0, [[R(lab, 12, tcol, bold=True)], [R(txt, 14, tcol)]], fill=col,
               geom="homePlate" if k == 0 else "chevron", adj={"adj": 28000}, anchor="ctr", inset=0.1, spc=0)
    source(s, f"search_rerun/ ({tea} papers); data/*_swap_v4_cost.csv (not_costed); score files in data/; own-cost "
              "check: data/own_cost_check_v4_all.csv [C].")
    S.append(s)

    # 13 ---------------------------------------------------------- takeaway
    s = Slide(DARK, notes=(
        "[9:15-9:55] Learn this by heart. Leave this slide up during questions.\n"
        "To sum up. A normal solar-cell paper goes in. A factory cost comes out. Every number can be traced to a "
        "page. Code gates keep it honest, with a person on the flagged rows. 98 percent of rows were correct on "
        "unseen papers. When a price is missing, it says so. It does not guess. The cost is marked as a lower "
        "bound. Thank you. I am happy to take your questions."))
    frame(s, 14, "Takeaway", "", dark=True)
    pts = [("1", "Paper in, factory cost out", "every number with its page and a verbatim quote"),
           ("2", f"{FINAL[2]:.1f} % of rows correct", f"{FINAL[0]}/{FINAL[1]} rows on 3 unseen papers; 95 % interval {CI_F[0]:.0f}-{CI_F[1]:.0f} %"),
           ("3", "It does not guess", "a missing price makes the cost a lower bound, and the report lists it")]
    for k, (n, head, sub) in enumerate(pts):
        y = 1.05 + k * 1.3
        s.text(X0, y, 0.9, 0.9, [[R(n, 30, DARK, bold=True, font=HEAD)]], fill=AMBER, geom="ellipse", align="ctr",
               anchor="ctr", inset=0)
        s.text(X0 + 1.2, y - 0.08, 7.0, 0.6, [[R(head, 28, WHITE, bold=True, font=HEAD)]], inset=0)
        s.text(X0 + 1.2, y + 0.52, 6.6, 0.45, [[R(sub, 16, LIGHT)]], inset=0)
    # right: where to try it (replaces the layer drawing, which repeated the cover)
    tx, tw = 8.55, X0 + CW - 8.55
    s.text(tx, 1.0, tw, 3.75, [], fill=DARK2, geom="roundRect", adj={"adj": 6000})
    s.text(tx + 0.3, 1.2, tw - 0.6, 0.4, [[R("TRY IT", 13, AMBER, bold=True)]], inset=0)
    s.text(tx + 0.3, 1.6, tw - 0.6, 0.55, [[R("paper2cost.pages.dev", 21, WHITE, bold=True, font=HEAD)]], inset=0)
    s.text(tx + 0.3, 2.2, tw - 0.6, 0.65, [[R("Upload a paper, get its cost. No install; runs in the browser.", 15,
                                             LIGHT)]], inset=0)
    s.rect(tx + 0.3, 3.05, tw - 0.6, 0.012, "3A4B6A")
    s.text(tx + 0.3, 3.25, tw - 0.6, 0.4, [[R("CODE", 13, AMBER, bold=True)]], inset=0)
    s.text(tx + 0.3, 3.62, tw - 0.6, 0.9, [[R("github.com/aqomalab/\ny2a_perov_tea_lca", 16, WHITE, bold=True)]],
           inset=0, spc=0)
    s.text(X0, 5.1, CW, 1.6, [
        [R("AI use (disclosed as the rules require). ", 14, AMBER, bold=True),
         R("Claude Code (Claude Opus 5.5) is the agent's model (claude -p) and wrote the agent code, which I reviewed. "
           "Claude also drafted these slides and the script at my request, with my supervisor's approval; I reviewed every "
           "sentence. Papers were downloaded with Claude in Chrome; I logged in to the library myself. Every result row "
           "was judged by me.", 14, LIGHT)]],
           fill=DARK2, geom="roundRect", adj={"adj": 6000}, inset=0.22, anchor="ctr")
    S.append(s)

    # 14 ---------------------------------------------------------- backup: gates
    s = Slide(notes="Backup for questions about the gates.")
    frame(s, 15, "Backup · the 12 gates", "Code checks every row in 11 ways and every case in one more")
    gates = [("names", "step and item exist in the factory"), ("quote", "verbatim quote on the stated page"),
             ("numbers", "every number appears in the quote"), ("range", "low ≤ nominal ≤ high"),
             ("unit", "price and usage units match"), ("tool", "new step has a sourced tool"),
             ("source", "source tier allowed (no lab synthesis)"), ("year", "price year stated or rule-based"),
             ("place", "precursor salt in the right step"), ("lookup", "no empty price the library has"),
             ("scale", "usage not above the factory line"), ("complete", "every perovskite ion has a cost line")]
    gw4 = (CW - 3 * 0.25) / 4
    for k, (g, what) in enumerate(gates):
        col, row = k % 4, k // 4
        x, y = X0 + col * (gw4 + 0.25), 1.95 + row * 1.6
        case_gate = g == "complete"
        s.card(x, y, gw4, 1.4)
        icon(s, "shield", x + 0.45, y + 0.45, 0.5, bg=AMBER if case_gate else TEAL, fg=DARK if case_gate else WHITE)
        s.text(x + 0.85, y + 0.2, gw4 - 0.95, 0.5, [[R(g, 18, bold=True)]], anchor="ctr", inset=0)
        s.text(x + 0.25, y + 0.78, gw4 - 0.35, 0.6, [[R(what, 14, TEXT)]], inset=0)
    s.text(X0, 6.62, CW, 0.34, [[R("■ ", 14, TEAL), R("row gates   ", 13, MUTED), R("■ ", 14, AMBER),
                               R("case gate", 13, MUTED)]], inset=0)
    source(s, "gate_* columns in data/*_swap_v4.csv; pilot/tea/run_swap_agent.py; notes/tea_README.md. Labels describe "
              "the code; check them against it [C].")
    S.append(s)

    # 15 ---------------------------------------------------------- backup: Sobol
    s = Slide(notes="Backup: what drives the uncertainty of a cost (Sobol total-order indices).")
    frame(s, 16, "Backup · what drives the cost range", "For a PCBM cell, one price explains about half of the cost range")
    SOB = {r["input"]: r for r in rows(HERE.parents[1] / "tea" / "results" / "sensitivity" /
                                         "sobol_chen2019a_etl_pcbm.csv")}
    sob = [("PCBM price", "Coat HTM | PCBM | price"),
           ("Silver evaporator: tool cost", "Evaporation of Silver contact | Evaporator | tool_cost_MUSD"),
           ("Silver evaporator: throughput", "Evaporation of Silver contact | Evaporator | throughput_m2_per_h"),
           ("Encapsulation materials: price", "Ribbon and encapsulate | Glass/Eva/Edge Seal | price"),
           ("FTO glass: price", "FTO Glass Receipt | FTO Glass | price"),
           ("All other inputs (group)", "all other inputs")]
    s.card(X0, 1.95, 8.6, 4.75)
    chart_head(s, X0 + 0.3, 2.07, 8.0, "Share of the cost variance explained by each input",
               "Sobol indices, chen2019a with PCBM, N = 2048; whiskers: 95 % confidence")
    s.rect(X0 + 0.3, 3.0, 0.22, 0.16, TEAL)
    s.text(X0 + 0.58, 2.93, 2.6, 0.3, [[R("ST total (with interactions)", 12.5, MUTED)]], anchor="ctr", inset=0)
    s.rect(X0 + 3.4, 3.0, 0.22, 0.16, "9DB6F5")
    s.text(X0 + 3.68, 2.93, 2.4, 0.3, [[R("S1 first order (alone)", 12.5, MUTED)]], anchor="ctr", inset=0)
    lx, pl, pr, vmax = X0 + 0.3, X0 + 3.55, X0 + 7.75, 0.6
    def xs_(v):
        return pl + (pr - pl) * max(0.0, v) / vmax
    ry, rstep = 3.42, 0.46
    yend = ry + len(sob) * rstep
    for gv in (0, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6):
        s.rect(xs_(gv) - 0.004, ry - 0.06, 0.008, yend - ry + 0.04, LINE if gv else MUTED)
        s.text(xs_(gv) - 0.35, yend + 0.02, 0.7, 0.28, [[R(f"{gv:.1f}", 12, MUTED)]], align="ctr", inset=0)
    for k, (lab, key) in enumerate(sob):
        r = SOB[key]
        st, stc = float(r["ST_N2048"]), float(r["ST_conf_N2048"] or 0)
        s1, s1c = float(r["S1_N2048"]), float(r["S1_conf_N2048"] or 0)
        y = ry + k * rstep
        top_in = k == 0
        s.text(lx, y - 0.02, pl - lx - 0.15, 0.42, [[R(lab, 14, TEXT, bold=top_in)]], align="r", anchor="ctr", inset=0)
        for j, (v, c, col) in enumerate([(st, stc, TEAL), (s1, s1c, "9DB6F5")]):
            by, bh = y + 0.02 + j * 0.19, 0.17
            s.rect(pl, by, max(0.02, xs_(v) - pl), bh, col)
            if c:
                s.rect(xs_(v - c), by + bh / 2 - 0.006, xs_(v + c) - xs_(v - c), 0.012, DARK)
                for cv in (v - c, v + c):
                    s.rect(xs_(cv) - 0.006, by + 0.02, 0.012, bh - 0.04, DARK)
        s.text(xs_(st + stc) + 0.1, y + 0.02, 0.8, 0.19, [[R(f"{st:.2f}", 12.5, TEXT, bold=True)]], anchor="ctr",
               inset=0)
    s.card(9.5, 1.95, 3.23, 4.75)
    icon(s, "gear", 9.95, 2.5, 0.6, bg=TEAL_BG, fg=TEAL)
    s.text(9.75, 3.05, 2.8, 3.55, [[R("What to do with it", 16, bold=True, font=HEAD)],
                                  [R("A better PCBM price would narrow the cost range the most.", 15)],
                                  [R("S1 is close to ST for the top inputs: they act mostly alone.", 15)],
                                  [R("Checked first on the Ishigami test function (SALib 1.6.0).", 13, MUTED)]],
           inset=0, spc=10)
    source(s, "pilot/tea/results/sensitivity/sobol_chen2019a_etl_pcbm.csv (run_sobol.py, seed 20261215, N = 1024 and 2048; notes/tea_README.md) [C].")
    S.append(s)

    # 16 ---------------------------------------------------------- backup: own cost vs the agent's range, all eligible papers
    OA = rows(DATA / "own_cost_check_v4_all.csv")
    MOD = [r for r in OA if r["group"] == "module"]
    SIDE = [r for r in OA if r["group"] == "side"]
    papers = sorted({r["study_id"] for r in MOD})
    SB = rows(DATA / "own_cost_check_chen2021a_same_boundary.csv")[0]     # same items as Chen's Table 1
    CK = next(r for r in rows(DATA / "swap_check_swap_v4_owncost_score.csv") if r["study_id"] == "ALL")
    ck_n = int(CK["rows"]) - int(CK["unsure"])
    def spr(r):
        x = float(r["ratio_agent_median_to_own"])
        return max(x, 1 / x)
    spread = [spr(r) for r in MOD]
    n_hi = len({r["study_id"] for r in MOD if float(r["ratio_agent_median_to_own"]) > 1})
    SIDE = SIDE + [{"study_id": "chen2021a", "comparison": "chen2021a, same items",
                    "own_USD2025": f"{SB['own_USD2025_nominal']}-{SB['own_USD2025_high']}", "agent_p10": SB["agent_p10"],
                    "agent_median": SB["agent_median"], "agent_p90": SB["agent_p90"], "agent_unit": "USD2025/m2",
                    "verdict": "sb", "ratio_agent_median_to_own": SB["ratio_agent_median_to_own"]}]
    s = Slide(notes=(
        "Backup for my supervisor's point 2. I read his answer this way: a paper's own cost is one source, not the right "
        "answer. The agent gives a second source: the same stack costed on the Chang 2017 factory. Together they make the "
        f"paper's cost range. I ran the frozen agent on every paper that passes a written rule and reports a module cost: "
        f"{len(papers)} papers. Paper and agent differ {min(spread):.1f} to {max(spread):.1f} times, and the agent is higher "
        f"for {n_hi} of them, likely because each paper models its own, cheaper factory. So the range is wide, and that "
        "width is the uncertainty to report. Next is a Monte Carlo per cost component, with each component's range taken "
        "from all sources, once my supervisor and I agree "
        f"which sources count. I checked every row of the first four runs: {float(CK['accuracy_pct']):.1f} percent correct. "
        "The four newer runs are not yet checked, and rolston2021a likely repeats an error I found before: new evaporators "
        "for C60 and BCP."))
    frame(s, 17, "Backup · own cost vs other sources",
          f"Cost range per paper: own cost and agent differ {min(spread):.1f}-{max(spread):.1f}x")
    top, rh = 1.8, 0.37
    s.card(X0, top, CW, 0.34 + rh * len(MOD) + 0.3 + rh * len(SIDE) + 0.06)
    cols = ((X0 + 0.3, 3.4, "Paper (module cost unless noted)"), (X0 + 3.75, 1.15, "Own, 2025 USD"),
            (X0 + 5.0, 4.3, "Own (diamond), agent P10-P90 (box); scale per row"), (X0 + 9.4, 2.6, "Range, 2025 USD"))
    for x, w, t in cols:
        s.text(x, top + 0.06, w, 0.28, [[R(t, 12, MUTED, bold=True)]], inset=0)
    ctx = {"weerasinghe2024a": "per W at 15.5 %, R2R", "liu2025a": "per W at 15 %, 100 MW",
           "martin2021a": "per W at 18 %, GW R2R", "song2017a": "per m2, 200 MW", "rolston2020a": "per m2, 100 MW",
           "rolston2021a": "per m2, same model as 2020a", "dauskardt2026a conventional": "per m2, 100 MW",
           "dauskardt2026a open-air": "per m2, 100 MW", "chen2021a": "materials only, per m2",
           "chen2021a, same items": "Chen's Table 1 items only"}
    cite = {"weerasinghe2024a": ("Weerasinghe et al. 2024", "Nat. Commun."),     # all checked in OpenAlex 2026-12-15
            "liu2025a": ("Liu et al. 2025", "Nano-Micro Lett."), "martin2021a": ("Martin et al. 2021", "Appl. Energy"),
            "song2017a": ("Song et al. 2017", "Energy Environ. Sci."), "rolston2020a": ("Rolston et al. 2020", "Joule"),
            "rolston2021a": ("Rolston et al. 2021", "Front. Energy Res."),
            "dauskardt2026a conventional": ("Dauskardt 2026, conventional", "DOE report"),
            "dauskardt2026a open-air": ("Dauskardt 2026, open-air", "DOE report"),
            "chen2021a": ("Chen et al. 2021", "Nat. Commun."), "chen2021a, same items": ("Chen et al. 2021, same items", "")}

    def row(r, y):
        comp = r.get("comparison") or r["study_id"]
        name, jr = cite[comp]
        s.text(X0 + 0.3, y + 0.05, 3.45, 0.27, [[R(name, 12.5, bold=True), R("  " + jr, 11, MUTED, italic=True)]],
               anchor="ctr", inset=0)
        own = [float(v) for v in r["own_USD2025"].split("-")]
        p10, med, p90 = float(r["agent_p10"]), float(r["agent_median"]), float(r["agent_p90"])
        perw = r["agent_unit"].endswith("/W")
        fmt = (lambda v: f"{v:.2f}") if perw else (lambda v: f"{v:.0f}")
        s.text(X0 + 3.75, y + 0.05, 1.15, 0.27, [[R("-".join(fmt(v) for v in own) + (" /W" if perw else " /m²"), 12.5)]],
               anchor="ctr", inset=0)
        hi = max(p90, own[-1]) * 1.1
        a0, a1, ay = X0 + 5.0, X0 + 8.85, y + 0.3
        def xv(v):
            return a0 + (a1 - a0) * v / hi
        s.rect(a0, ay, a1 - a0, 0.012, LIGHT)
        lo, hi_r = min(own[0], p10), max(own[-1], p90)
        s.rect(xv(lo), ay - 0.012, xv(hi_r) - xv(lo), 0.036, DARK)
        s.rect(xv(p10), ay - 0.2, xv(p90) - xv(p10), 0.17, TEAL_BG, line=TEAL, lw=0.75)
        s.rect(xv(med) - 0.01, ay - 0.23, 0.02, 0.22, TEAL)
        if len(own) == 2:
            s.rect(xv(own[0]), ay - 0.135, xv(own[1]) - xv(own[0]), 0.04, AMBER)
        for v in own:
            s.rect(xv(v) - 0.075, ay - 0.19, 0.15, 0.15, AMBER, geom="diamond", line=DARK, lw=0.5)
        side = r.get("group") != "module"
        s.text(X0 + 9.4, y + 0.05, 2.65, 0.27, [[R(f"{fmt(lo)}-{fmt(hi_r)}", 12.5, MUTED if side else TEXT, bold=True),
                                                 R(f"  {spr(r):.1f}x apart", 11, MUTED)]], anchor="ctr", inset=0)
    y = top + 0.34
    for k, r in enumerate(MOD):
        if k:
            s.rect(X0 + 0.3, y, CW - 0.6, 0.008, LIGHT)
        row(r, y)
        y += rh
    s.text(X0 + 0.3, y + 0.04, CW - 0.6, 0.24, [[R("Side comparison: Chen et al. 2021 reports materials only (drawn from an "
                                                   "agent row I had marked as not a module cost)", 11.5, MUTED, italic=True)]],
           inset=0)
    y += 0.3
    for r in SIDE:
        row(r, y)
        y += rh
    s.text(X0, y + 0.08, CW, 7.02 - y - 0.08, [
        B(R("The paper's own cost is one source and the agent's estimate another; together they make the range.", 12.5)),
        B(R(f"The agent's estimate is higher for {n_hi} of {len(papers)} papers.", 12.5)),
        B(R(f"Checked by me: first 4 runs, {float(CK['accuracy_pct']):.1f} % of rows right.", 12.5))],
           fill=BRICK_BG, geom="roundRect", adj={"adj": 5000}, inset=0.1, spc=0)
    caveat(s, "Reading of the supervisor's point 2. The agent is probably higher because it always starts from the "
              "Chang 2017 factory, while each paper models its own. Partly circular: Liu 2025 10/13, Chen 2021 4/11 "
              "rows. Song, Rolston x2 and Dauskardt not yet checked by me (Rolston 2021: likely wrong evaporators). "
              "Cost year assumed. Next: Monte Carlo per cost component, ranges from all sources.")
    source(s, "References: Weerasinghe, H. C. et al. (2024) Nature Communications, 10.1038/s41467-024-46016-1; "
              "Liu, Y. et al. (2025) Nano-Micro Letters, 10.1007/s40820-025-01744-x; Martin, B. et al. (2021) Applied "
              "Energy, 10.1016/j.apenergy.2021.118200; Song, Z. et al. (2017) Energy & Environmental Science, "
              "10.1039/c7ee00757d; Rolston, N. et al. (2020) Joule, 10.1016/j.joule.2020.11.001; Rolston, N. et al. "
              "(2021) Frontiers in Energy Research, 10.3389/fenrg.2021.684082; Dauskardt, R. H. (2026) DOE final "
              "technical report (OSTI), 10.2172/3377855; Chen, B. et al. (2021) Nature Communications, "
              "10.1038/s41467-021-26121-1. Row details: " + "; ".join(f"{k}: {v}" for k, v in ctx.items()) + ".")
    source(s, "data/own_cost_check_v4_all.csv (own_cost_table_all.py; frozen prompt_swap_v4, runs 2026-12-14); rule, "
              "prediction and fixed values: pilot/eval/own_cost_check_2026-12-14.md; CPI tea/cpi.py [C].")
    S.append(s)
    return S

# ---------------------------------------------------------------- package
NS_A = "http://schemas.openxmlformats.org/drawingml/2006/main"
NS_R = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
NS_P = "http://schemas.openxmlformats.org/presentationml/2006/main"
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
PKG = "http://schemas.openxmlformats.org/package/2006/relationships"
CT = "application/vnd.openxmlformats-officedocument.presentationml"
HDR = '<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
CLRMAP = ('<p:clrMap bg1="lt1" tx1="dk1" bg2="lt2" tx2="dk2" accent1="accent1" accent2="accent2" accent3="accent3" '
          'accent4="accent4" accent5="accent5" accent6="accent6" hlink="hlink" folHlink="folHlink"/>')
GRP = ('<p:nvGrpSpPr><p:cNvPr id="1" name=""/><p:cNvGrpSpPr/><p:nvPr/></p:nvGrpSpPr><p:grpSpPr><a:xfrm>'
       '<a:off x="0" y="0"/><a:ext cx="0" cy="0"/><a:chOff x="0" y="0"/><a:chExt cx="0" cy="0"/></a:xfrm></p:grpSpPr>')


def rels(items):
    return (f'{HDR}<Relationships xmlns="{PKG}">'
            + "".join(f'<Relationship Id="{i}" Type="{t}" Target="{g}"/>' for i, t, g in items) + "</Relationships>")


def theme(name="Paper2Cost"):
    fills = '<a:solidFill><a:schemeClr val="phClr"/></a:solidFill>' * 3
    lines = ''.join(f'<a:ln w="{w}"><a:solidFill><a:schemeClr val="phClr"/></a:solidFill></a:ln>' for w in (6350, 12700, 19050))
    eff = '<a:effectStyle><a:effectLst/></a:effectStyle>' * 3
    cols = dict(dk1="000000", lt1="FFFFFF", dk2=DARK, lt2=PANEL, accent1=AMBER, accent2=TEAL, accent3=BRICK,
                accent4=MUTED, accent5="3E5C76", accent6="8FB8AE", hlink="2F6F9F", folHlink="6E5A8A")
    clr = "".join(f'<a:{k}><a:srgbClr val="{v}"/></a:{k}>' if k not in ("dk1", "lt1") else
                  f'<a:{k}><a:sysClr val="{"windowText" if k == "dk1" else "window"}" lastClr="{v}"/></a:{k}>'
                  for k, v in cols.items())
    return (f'{HDR}<a:theme xmlns:a="{NS_A}" name="{name}"><a:themeElements>'
            f'<a:clrScheme name="{name}">{clr}</a:clrScheme>'
            f'<a:fontScheme name="{name}"><a:majorFont><a:latin typeface="{HEAD}"/><a:ea typeface="{EA}"/>'
            f'<a:cs typeface=""/></a:majorFont><a:minorFont><a:latin typeface="{BODY}"/><a:ea typeface="{EA}"/>'
            f'<a:cs typeface=""/></a:minorFont></a:fontScheme>'
            f'<a:fmtScheme name="{name}"><a:fillStyleLst>{fills}</a:fillStyleLst><a:lnStyleLst>{lines}'
            f'</a:lnStyleLst><a:effectStyleLst>{eff}</a:effectStyleLst><a:bgFillStyleLst>{fills}</a:bgFillStyleLst>'
            f'</a:fmtScheme></a:themeElements><a:objectDefaults/><a:extraClrSchemeLst/></a:theme>')


def ph_sp(i, name, ph, x, y, w, h, body=""):
    return (f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="{name}"/><p:cNvSpPr><a:spLocks noGrp="1"/></p:cNvSpPr>'
            f'<p:nvPr>{ph}</p:nvPr></p:nvSpPr><p:spPr><a:xfrm><a:off x="{x}" y="{y}"/><a:ext cx="{w}" cy="{h}"/>'
            f'</a:xfrm><a:prstGeom prst="rect"><a:avLst/></a:prstGeom></p:spPr>'
            + (f'<p:txBody><a:bodyPr/><a:lstStyle/>{body}</p:txBody>' if body is not None else "") + '</p:sp>')


def notes_master():
    sld = ph_sp(2, "Slide Image Placeholder 1", '<p:ph type="sldImg" idx="2"/>', 381000, 685800, 6096000, 3429000,
                body=None)
    body = ph_sp(3, "Notes Placeholder 2", '<p:ph type="body" sz="quarter" idx="3"/>', 685800, 4343400, 5486400,
                 4114800, body='<a:p><a:endParaRPr lang="en-GB"/></a:p>')
    style = ''.join(f'<a:lvl{k}pPr marL="{(k - 1) * 457200}" algn="l"><a:defRPr sz="1200"><a:solidFill>'
                    f'<a:schemeClr val="tx1"/></a:solidFill><a:latin typeface="+mn-lt"/><a:ea typeface="+mn-ea"/>'
                    f'<a:cs typeface="+mn-cs"/></a:defRPr></a:lvl{k}pPr>' for k in range(1, 10))
    return (f'{HDR}<p:notesMaster xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:cSld>'
            '<p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>'
            f'<p:spTree>{GRP}{sld}{body}</p:spTree></p:cSld>{CLRMAP}<p:notesStyle>{style}</p:notesStyle></p:notesMaster>')


def notes_slide(text):
    paras = "".join(f'<a:p><a:r><a:rPr lang="en-GB" dirty="0"/><a:t>{escape(t)}</a:t></a:r></a:p>'
                    for t in text.split("\n")) or '<a:p><a:endParaRPr lang="en-GB"/></a:p>'
    sld = ('<p:sp><p:nvSpPr><p:cNvPr id="2" name="Slide Image Placeholder 1"/><p:cNvSpPr><a:spLocks noGrp="1" '
           'noRot="1" noChangeAspect="1"/></p:cNvSpPr><p:nvPr><p:ph type="sldImg"/></p:nvPr></p:nvSpPr><p:spPr/></p:sp>')
    body = ('<p:sp><p:nvSpPr><p:cNvPr id="3" name="Notes Placeholder 2"/><p:cNvSpPr><a:spLocks noGrp="1"/>'
            '</p:cNvSpPr><p:nvPr><p:ph type="body" idx="1"/></p:nvPr></p:nvSpPr><p:spPr/>'
            f'<p:txBody><a:bodyPr/><a:lstStyle/>{paras}</p:txBody></p:sp>')
    return (f'{HDR}<p:notes xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:cSld><p:spTree>{GRP}{sld}{body}'
            '</p:spTree></p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:notes>')


def write(slides):
    n = len(slides)
    f = {}
    f["[Content_Types].xml"] = (
        f'{HDR}<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
        '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
        '<Default Extension="xml" ContentType="application/xml"/>'
        '<Default Extension="png" ContentType="image/png"/>'
        f'<Override PartName="/ppt/presentation.xml" ContentType="{CT}.presentation.main+xml"/>'
        f'<Override PartName="/ppt/slideMasters/slideMaster1.xml" ContentType="{CT}.slideMaster+xml"/>'
        f'<Override PartName="/ppt/slideLayouts/slideLayout1.xml" ContentType="{CT}.slideLayout+xml"/>'
        f'<Override PartName="/ppt/notesMasters/notesMaster1.xml" ContentType="{CT}.notesMaster+xml"/>'
        '<Override PartName="/ppt/theme/theme1.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
        '<Override PartName="/ppt/theme/theme2.xml" ContentType="application/vnd.openxmlformats-officedocument.theme+xml"/>'
        f'<Override PartName="/ppt/presProps.xml" ContentType="{CT}.presProps+xml"/>'
        f'<Override PartName="/ppt/viewProps.xml" ContentType="{CT}.viewProps+xml"/>'
        f'<Override PartName="/ppt/tableStyles.xml" ContentType="{CT}.tableStyles+xml"/>'
        '<Override PartName="/docProps/core.xml" ContentType="application/vnd.openxmlformats-package.core-properties+xml"/>'
        '<Override PartName="/docProps/app.xml" ContentType="application/vnd.openxmlformats-officedocument.extended-properties+xml"/>'
        + "".join(f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="{CT}.slide+xml"/>'
                  f'<Override PartName="/ppt/notesSlides/notesSlide{i}.xml" ContentType="{CT}.notesSlide+xml"/>'
                  for i in range(1, n + 1)) + '</Types>')
    f["_rels/.rels"] = rels([("rId1", f"{REL}/officeDocument", "ppt/presentation.xml"),
                             ("rId2", f"{PKG}/metadata/core-properties", "docProps/core.xml"),
                             ("rId3", f"{REL}/extended-properties", "docProps/app.xml")])
    f["docProps/core.xml"] = (
        f'{HDR}<cp:coreProperties xmlns:cp="http://schemas.openxmlformats.org/package/2006/metadata/core-properties" '
        'xmlns:dc="http://purl.org/dc/elements/1.1/" xmlns:dcterms="http://purl.org/dc/terms/" '
        'xmlns:xsi="http://www.w3.org/2001/XMLSchema-instance"><dc:title>Paper2Cost: competition pitch</dc:title>'
        '</cp:coreProperties>')
    f["docProps/app.xml"] = (
        f'{HDR}<Properties xmlns="http://schemas.openxmlformats.org/officeDocument/2006/extended-properties">'
        f'<Application>make_pitch.py</Application><Slides>{n}</Slides></Properties>')
    # rId1 master, rId2 notes master, rId3 theme, rId4 presProps, rId5 viewProps, rId6 tableStyles, rId7.. slides
    f["ppt/presentation.xml"] = (
        f'{HDR}<p:presentation xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}" saveSubsetFonts="1">'
        '<p:sldMasterIdLst><p:sldMasterId id="2147483648" r:id="rId1"/></p:sldMasterIdLst>'
        '<p:notesMasterIdLst><p:notesMasterId r:id="rId2"/></p:notesMasterIdLst><p:sldIdLst>'
        + "".join(f'<p:sldId id="{255 + i}" r:id="rId{i + 6}"/>' for i in range(1, n + 1))
        + f'</p:sldIdLst><p:sldSz cx="{e(W)}" cy="{e(H)}"/><p:notesSz cx="6858000" cy="9144000"/>'
        '<p:defaultTextStyle><a:defPPr><a:defRPr lang="en-GB"/></a:defPPr></p:defaultTextStyle></p:presentation>')
    f["ppt/_rels/presentation.xml.rels"] = rels(
        [("rId1", f"{REL}/slideMaster", "slideMasters/slideMaster1.xml"),
         ("rId2", f"{REL}/notesMaster", "notesMasters/notesMaster1.xml"),
         ("rId3", f"{REL}/theme", "theme/theme1.xml"), ("rId4", f"{REL}/presProps", "presProps.xml"),
         ("rId5", f"{REL}/viewProps", "viewProps.xml"), ("rId6", f"{REL}/tableStyles", "tableStyles.xml")]
        + [(f"rId{i + 6}", f"{REL}/slide", f"slides/slide{i}.xml") for i in range(1, n + 1)])
    f["ppt/presProps.xml"] = f'{HDR}<p:presentationPr xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"/>'
    f["ppt/viewProps.xml"] = f'{HDR}<p:viewPr xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"/>'
    f["ppt/tableStyles.xml"] = f'{HDR}<a:tblStyleLst xmlns:a="{NS_A}" def="{{5C22544A-7EE6-4342-B048-85BDC9FD1C3A}}"/>'
    f["ppt/theme/theme1.xml"] = theme()
    f["ppt/theme/theme2.xml"] = theme("Paper2Cost notes")
    empty_tree = f'<p:spTree>{GRP}</p:spTree>'
    f["ppt/slideMasters/slideMaster1.xml"] = (
        f'{HDR}<p:sldMaster xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}"><p:cSld>'
        f'<p:bg><p:bgRef idx="1001"><a:schemeClr val="bg1"/></p:bgRef></p:bg>{empty_tree}</p:cSld>{CLRMAP}'
        '<p:sldLayoutIdLst><p:sldLayoutId id="2147483649" r:id="rId1"/></p:sldLayoutIdLst></p:sldMaster>')
    f["ppt/slideMasters/_rels/slideMaster1.xml.rels"] = rels(
        [("rId1", f"{REL}/slideLayout", "../slideLayouts/slideLayout1.xml"), ("rId2", f"{REL}/theme", "../theme/theme1.xml")])
    f["ppt/slideLayouts/slideLayout1.xml"] = (
        f'{HDR}<p:sldLayout xmlns:a="{NS_A}" xmlns:r="{NS_R}" xmlns:p="{NS_P}" type="blank" preserve="1">'
        f'<p:cSld name="Blank">{empty_tree}</p:cSld><p:clrMapOvr><a:masterClrMapping/></p:clrMapOvr></p:sldLayout>')
    f["ppt/slideLayouts/_rels/slideLayout1.xml.rels"] = rels(
        [("rId1", f"{REL}/slideMaster", "../slideMasters/slideMaster1.xml")])
    f["ppt/notesMasters/notesMaster1.xml"] = notes_master()
    f["ppt/notesMasters/_rels/notesMaster1.xml.rels"] = rels([("rId1", f"{REL}/theme", "../theme/theme2.xml")])
    for i, s in enumerate(slides, 1):
        f[f"ppt/slides/slide{i}.xml"] = s.xml()
        f[f"ppt/slides/_rels/slide{i}.xml.rels"] = rels(
            [("rId1", f"{REL}/slideLayout", "../slideLayouts/slideLayout1.xml"),
             ("rId2", f"{REL}/notesSlide", f"../notesSlides/notesSlide{i}.xml")]
            + [(rid, f"{REL}/image", f"../media/s{i}_{rid}{p.suffix}") for rid, p in s.images])
        for rid, p in s.images:
            f[f"ppt/media/s{i}_{rid}{p.suffix}"] = p.read_bytes()
        f[f"ppt/notesSlides/notesSlide{i}.xml"] = notes_slide(s.notes)
        f[f"ppt/notesSlides/_rels/notesSlide{i}.xml.rels"] = rels(
            [("rId1", f"{REL}/notesMaster", "../notesMasters/notesMaster1.xml"),
             ("rId2", f"{REL}/slide", f"../slides/slide{i}.xml")])
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", f.pop("[Content_Types].xml"))
        for name, data in f.items():
            z.writestr(name, data)
    return OUT


if __name__ == "__main__":
    print(write(build()))
