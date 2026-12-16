"""Build the competition pitch deck (pitch_deck.pptx) with the Python standard library only.

Usage, from this folder:  python3 -I make_pitch.py
Reads every chart number from data/, injected_errors.csv and search_rerun/ (named on each slide). Numbers that exist
only in notes/tea_README.md (Chang 2017 rebuild, Sobol, run time) are typed here with that file named as the source.
Slide text and speaker notes drafted by Claude Code (Claude Opus 5.5), 2026-12-12, at the student's request, with
the supervisor's approval as reported by the student; the student reviews every sentence.
v6 (2026-12-15, Claude Code at the student's request): one main message per slide, details moved to the
speaker notes; fewer cards and big-number tiles; cover photo of a real perovskite module (NREL, public domain).
v5 (2026-12-15, Claude Code at the student's request): no story tracker; real screenshots (check page row 33,
Chang 2017 p. 12 row, website); fewer words on slide 6; fixes: slide 8 counts decision rows only (no source_only rows),
slide 5/7/8 price sources (Agent 2 searches the cost papers itself; 36 tier-1/2 papers), 514 = search hits, web caveat.
v4 (2026-12-14): corrections from the update pack (118 tests, 11+1 gates, 10-12 min per paper,
95 % intervals, architecture diagram from update_2026-12-14/pipeline_diagram.png).
v2 (same day): new visual layer (cards, icons, layer-stack drawing, line chart, gate diagram); numbers unchanged.
Charts and icons are drawn shapes, not PowerPoint chart objects.
v11 (2026-12-16, Claude Code at the student's request): less 'AI look'. Icons only on the Agent 2 flow; tables
instead of tick badges, the arrow drawing and the shield grid; old slides 7 and 8 merged (16 slides); plain timeline;
one-sentence takeaway with a QR code; titles in plain spoken style for the student to edit; no text removed (moved
text is in the speaker notes); larger logo on slides 2 to 16.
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
SUN = "FFF5B0"     # light bright yellow for text on dark slides; shapes and images keep AMBER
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
# decision rows only: source_only rows are extra quotes of a row above, they pass through no gate (v5 fix)
FLAGGED = {s: sum(1 for x in rows(DATA / f"{s}_swap_v4.csv") if x["check_status"] == "needs_human_check")
           for s in ("cao2022a", "tong2019a", "fan2024a")}
AGENT_ROWS = {s: sum(1 for x in rows(DATA / f"{s}_swap_v4.csv") if x["action"] != "source_only")
              for s in ("cao2022a", "tong2019a", "fan2024a")}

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
        if isinstance(fill, dict):
            fill_xml = grad_xml(fill)
        else:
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
            f'<a:prstGeom prst="{geom}"><a:avLst>{av}</a:avLst></a:prstGeom>{fill_xml}{ln}{shadow_xml(shadow)}'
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
        if isinstance(fill, dict):
            fill_xml = grad_xml(fill)
        else:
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


def mix(c1, c2, f):
    """Blend hex colour c1 towards c2 by fraction f (0 = c1, 1 = c2)."""
    a, b = [int(c1[k:k + 2], 16) for k in (0, 2, 4)], [int(c2[k:k + 2], 16) for k in (0, 2, 4)]
    return "".join(f"{round(x + (y - x) * f):02X}" for x, y in zip(a, b))


def grad_xml(spec):
    """spec: dict(stops=[(pos 0-100, hex)], ang=degrees) for a linear fill, or radial=(l, t, r, b) in % for a
    sphere-like fill whose light centre sits in that box."""
    gs = "".join(f'<a:gs pos="{int(pos * 1000)}"><a:srgbClr val="{c}"/></a:gs>' for pos, c in spec["stops"])
    if "radial" in spec:
        l, t, r, b = spec["radial"]
        shade = (f'<a:path path="circle"><a:fillToRect l="{l * 1000}" t="{t * 1000}" r="{r * 1000}" '
                 f'b="{b * 1000}"/></a:path>')
    else:
        shade = f'<a:lin ang="{int(spec.get("ang", 90) * 60000)}" scaled="0"/>'
    return f'<a:gradFill rotWithShape="1"><a:gsLst>{gs}</a:gsLst>{shade}</a:gradFill>'


def shadow_xml(shadow):
    """Soft drop shadow below a shape; shadow = True or a strength 0-1."""
    if not shadow:
        return ""
    k = 0.3 if shadow is True else float(shadow)
    return (f'<a:effectLst><a:outerShdw blurRad="{e(0.07)}" dist="{e(0.035)}" dir="5400000" algn="t" '
            f'rotWithShape="0"><a:srgbClr val="0B1F3A"><a:alpha val="{int(k * 100000)}"/></a:srgbClr>'
            '</a:outerShdw></a:effectLst>')


def sphere(col):
    """Fill that makes a circle look like a lit ball: light top-left, darker rim."""
    return dict(stops=[(0, mix(col, "FFFFFF", 0.45)), (55, col), (100, mix(col, "000000", 0.28))],
                radial=(30, 22, 70, 62))


def bar_fill(col, vertical=True):
    """Fill that makes a bar look like a rounded rod: light band near one edge, darker far edge."""
    return dict(stops=[(0, mix(col, "000000", 0.12)), (28, mix(col, "FFFFFF", 0.32)), (60, col),
                       (100, mix(col, "000000", 0.3))], ang=0 if vertical else 90)


def bar3d(s, x, y, w, h, col, vertical=True):
    s.rect(x, y, w, h, bar_fill(col, vertical), shadow=0.28)


def R(t, size=16, color=TEXT, bold=False, italic=False, font=BODY):
    return (t, dict(size=size, color=color, bold=bold, italic=italic, font=font))


def B(*runs):
    return dict(runs=list(runs), bullet=True)


# ---------------------------------------------------------------- icons (drawn from shapes, no image files)
def tile(col):
    """Fill that makes a flat tile look raised: light top, darker bottom."""
    return dict(stops=[(0, mix(col, "FFFFFF", 0.38)), (45, col), (100, mix(col, "000000", 0.25))], ang=90)


def icon(s, kind, cx, cy, d, bg=TEAL, fg=WHITE, shape="hex"):
    """A glyph of the given kind centred at (cx, cy) on a raised tile about d wide (no tile if bg is None).
    shape: 'hex' (hexagon, for the big idea icons) or 'badge' (rounded square, for small ticks and crosses)."""
    if bg:
        if shape == "badge":
            s.rect(cx - d / 2, cy - d / 2, d, d, tile(bg), geom="roundRect", adj={"adj": 22000}, shadow=0.3,
                   name=f"Icon {kind}")
        else:
            hw, hh = d * 1.06, d * 0.92          # regular hexagon: width / height = 2 / sqrt(3)
            s.rect(cx - hw / 2, cy - hh / 2, hw, hh, tile(bg), geom="hexagon", adj={"adj": 25000, "vf": 115470},
                   shadow=0.32, name=f"Icon {kind}")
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


def gear_outline(s, cx, cy, ro, teeth, depth, fill, line, lw=0.75, name="background gear"):
    """A toothed disc as one freeform shape (custGeom): `teeth` trapezoid teeth, tooth depth as a share of ro."""
    import math
    ri = ro * (1 - depth)
    sz = 2 * ro
    k = 100000 / sz                        # path units per inch
    pts = []
    for t in range(teeth):
        a0 = 2 * math.pi * t / teeth
        step = 2 * math.pi / teeth
        for frac, r in ((0.0, ri), (0.12, ro), (0.42, ro), (0.54, ri)):
            ang = a0 + frac * step
            pts.append((ro + r * math.sin(ang), ro - r * math.cos(ang)))
    path = "".join((f'<a:moveTo><a:pt x="{int(x * k)}" y="{int(y * k)}"/></a:moveTo>' if j == 0 else
                    f'<a:lnTo><a:pt x="{int(x * k)}" y="{int(y * k)}"/></a:lnTo>') for j, (x, y) in enumerate(pts))
    i = s._id()
    fx = f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill>' if fill else "<a:noFill/>"
    ln = (f'<a:ln w="{int(lw * 12700)}"><a:solidFill><a:srgbClr val="{line}"/></a:solidFill></a:ln>' if line
          else "<a:ln><a:noFill/></a:ln>")
    s.shapes.append(
        f'<p:sp><p:nvSpPr><p:cNvPr id="{i}" name="{name}"/><p:cNvSpPr/><p:nvPr/></p:nvSpPr><p:spPr>'
        f'<a:xfrm><a:off x="{e(cx - ro)}" y="{e(cy - ro)}"/><a:ext cx="{e(sz)}" cy="{e(sz)}"/></a:xfrm>'
        '<a:custGeom><a:avLst/><a:gdLst/><a:ahLst/><a:cxnLst/><a:rect l="0" t="0" r="r" b="b"/><a:pathLst>'
        f'<a:path w="100000" h="100000">{path}<a:close/></a:path></a:pathLst></a:custGeom>{fx}{ln}</p:spPr>'
        '<p:txBody><a:bodyPr/><a:lstStyle/><a:p><a:endParaRPr lang="en-GB"/></a:p></p:txBody></p:sp>')


def gears(s, specs, dark=False):
    """Background gears in a few styles (student, 2026-12-16, after a reference sheet of drawn gears);
    drawn behind everything on the slide. specs: (cx, cy, d, style, teeth, rot_deg).
    style: 'holes' (disc, hub hole, ring of round holes), 'spokes' (rim, spokes, hub), 'ring' (toothed ring only),
    'plain' (disc, hub hole, one inner ring line)."""
    import math
    n0 = len(s.shapes)
    bg = DARK if dark else BG
    col, edge = ("1B3359", "2A4672") if dark else ("DCE4EF", "BFCADA")
    for cx, cy, d, style, teeth, rot in specs:
        ro = d / 2
        depth = 0.07 if teeth >= 30 else 0.11
        gear_outline(s, cx, cy, ro, teeth, depth, col, edge)
        if rot:
            s.shapes[-1] = s.shapes[-1].replace("<a:xfrm>", f'<a:xfrm rot="{int(rot * 60000)}">', 1)
        ri = ro * (1 - depth)

        def disc(r, fill, line=None, lw=0.75):
            s.rect(cx - r, cy - r, 2 * r, 2 * r, fill, geom="ellipse", line=line, lw=lw)
        if style == "holes":
            disc(ro * 0.17, bg, edge)
            for k in range(6):
                ang = math.radians(rot + 30 + 60 * k)
                hx, hy = cx + ri * 0.62 * math.sin(ang), cy - ri * 0.62 * math.cos(ang)
                s.rect(hx - ro * 0.1, hy - ro * 0.1, ro * 0.2, ro * 0.2, bg, geom="ellipse", line=edge, lw=0.75)
        elif style == "spokes":
            disc(ri * 0.82, bg, edge)
            n = 5 if teeth % 2 else 6
            for k in range(n):
                th = rot + 360 * k / n
                ang = math.radians(th)
                L, t = ri * 0.82, ro * 0.08
                mx, my = cx + L / 2 * math.sin(ang), cy - L / 2 * math.cos(ang)
                s.rect(mx - t / 2, my - L / 2, t, L, col, line=edge, lw=0.75)
                s.shapes[-1] = s.shapes[-1].replace("<a:xfrm>", f'<a:xfrm rot="{int((th % 360) * 60000)}">', 1)
            disc(ro * 0.2, col, edge)
            disc(ro * 0.08, bg, edge)
        elif style == "ring":
            disc(ri * 0.86, bg, edge)
        else:   # plain
            disc(ri * 0.8, None, edge, 1.0)
            disc(ro * 0.25, bg, edge)
    import re
    s.shapes[n0:] = [re.sub(r'name="[^"]*"', 'name="background gear"', x, count=1) for x in s.shapes[n0:]]
    s.shapes[:] = s.shapes[n0:] + s.shapes[:n0]


FRAME_NAMES = {"Title", "Section", "Slide number", "AQOMA LAB logo", "background gear"}


def balance(s):
    """v12 (student, 2026-12-16): move the slide content up or down so the space under the title equals the space
    at the bottom of the slide. Frame parts (title, logo, number, section label) and background gears stay."""
    import re
    if getattr(s, "ty", None) is None:
        return
    boxes = []
    for k, x in enumerate(s.shapes):
        nm = re.search(r'name="([^"]*)"', x)
        if nm and nm.group(1) in FRAME_NAMES:
            continue
        m = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"/><a:ext cx="(\d+)" cy="(\d+)"/>', x)
        if m:
            y0, hh = int(m.group(2)) / EMU, int(m.group(4)) / EMU
            boxes.append((k, y0, y0 + hh))
    if not boxes:
        return
    top, bottom = s.ty + 0.78, H
    lo, hi = min(b[1] for b in boxes), max(b[2] for b in boxes)
    dy = (top + bottom) / 2 - (lo + hi) / 2
    dy = max(dy, top + 0.22 - lo)          # never closer than 0.22 in to the title
    dy += getattr(s, "nudge", 0.0)
    for k, *_ in boxes:
        s.shapes[k] = re.sub(r'<a:off x="(-?\d+)" y="(-?\d+)"/>',
                             lambda m: f'<a:off x="{m.group(1)}" y="{int(m.group(2)) + int(round(dy * EMU))}"/>',
                             s.shapes[k], count=1)


def face(s, cx, cy, d, mood, col):
    """Simple line drawing of a face (student, 2026-12-16): mood 'sad', 'cry' (sad with tears) or 'happy';
    outline, two dots, one arc."""
    lw = max(1.5, d * 4.2)
    s.rect(cx - d / 2, cy - d / 2, d, d, None, geom="ellipse", line=col, lw=lw, name=f"{mood} face")
    ed = d * 0.11
    for sx in (-1, 1):
        s.rect(cx + sx * d * 0.17 - ed / 2, cy - d * 0.13 - ed / 2, ed, ed, col, geom="ellipse")
    mw, mh = d * 0.5, d * 0.4
    if mood == "happy":      # lower part of an ellipse: angles 20 to 160 degrees (clockwise from 3 o'clock)
        s.rect(cx - mw / 2, cy - d * 0.2, mw, mh, None, geom="arc", line=col, lw=lw,
               adj={"adj1": 20 * 60000, "adj2": 160 * 60000})
    else:                    # upper part of an ellipse: 200 to 340 degrees
        s.rect(cx - mw / 2, cy + d * 0.12, mw, mh, None, geom="arc", line=col, lw=lw,
               adj={"adj1": 200 * 60000, "adj2": 340 * 60000})
    if mood == "cry":        # one tear under each eye: a teardrop turned so its point is at the top
        td = d * 0.15
        for sx in (-1, 1):
            s.rect(cx + sx * d * 0.21 - td / 2, cy - d * 0.04, td, td * 1.2, "4A90E2", geom="teardrop",
                   adj={"adj": 100000}, name="tear")
            s.shapes[-1] = s.shapes[-1].replace("<a:xfrm>", '<a:xfrm rot="18900000">', 1)


def status(s, kind, cx, cy, d=0.3):
    col = {"check": TEAL, "cross": BRICK, "dash": AMBER}[kind]
    icon(s, kind, cx, cy, d, bg=col, shape="badge")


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


def frame(s, num, step, title, dark=False, ty=0.45):
    """step: index into STORY, or a label such as 'Backup · the 12 gates'."""
    col = LIGHT if dark else MUTED
    if isinstance(step, int):
        runs = []
        for k, name in enumerate(STORY):
            if k:
                runs.append(R("   ›   ", 11, "C3CBD2"))
            runs.append(R(name.upper(), 11, (SUN if dark else TEAL) if k == step else ("8A97A3" if dark else "9AA5AF"), bold=(k == step)))
        pass   # story tracker removed in v5 (it made every slide look like a template)
    elif step:   # v11: sentence case, not small capitals
        s.text(X0, 0.32, 9.0, 0.35, [[R(step, 12, col)]], inset=0, name="Section")
    s.text(12.23, 0.32, 0.5, 0.35, [[R(str(num), 11, col)]], align="r", inset=0, name="Slide number")
    if num != "":   # the cover already carries the large logo
        lw = 1.9         # student, 2026-12-16: larger than before (1.45), smaller than the cover logo (2.3)
        s.image(12.08 - lw, 0.2, lw, lw * 411 / 1670,
                ASSETS / ("aqoma_lab_logo_dark.png" if dark else "aqoma_lab_logo.png"),
                name="AQOMA LAB logo")
    if title:
        s.ty = ty        # v12: balance() centres the content between the title and the bottom edge
        s.text(X0, ty, CW, 1.1, [[R(title, 25, WHITE if dark else TEXT, bold=True, font=HEAD)]], anchor="ctr",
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
    gears(s, [(6.6, 6.85, 3.9, "spokes", 48, 10), (4.15, 7.05, 1.8, "holes", 18, 0)], dark=True)
    # v6: a real perovskite module photo fills the right side (NREL, public domain, Wikimedia Commons)
    s.image(7.6, 0, W - 7.6, H, ASSETS / "real_perovskite_module_nrel.jpg",
            name="Photo: an NREL researcher holds a flexible perovskite module")
    s.text(7.75, 7.0, 4.45, 0.32, [[R("A perovskite module. Photo: Dennis Schroeder / NREL (public domain)", 10, WHITE)]],
           fill=DARK, inset=0.06)
    s.text(X0, 1.55, 6.8, 1.2, [[R("Paper2Cost", 66, SUN, bold=True, font=HEAD)]], inset=0, name="Project name")
    s.text(X0, 2.85, 6.6, 1.6, [[R("An AI agent that reads a solar-cell paper and works out what the cell would "
                                  "cost to make in a factory.", 24, WHITE)]], inset=0, name="Tagline")
    s.text(X0, 4.65, 6.8, 0.45, [[R("Zhao Qianhui", 20, SUN, bold=True)]], inset=0, name="Presenter")
    s.text(X0, 5.1, 6.8, 0.4, [[R("New Energy Science and Engineering, Xiamen University Malaysia", 15, LIGHT)]],
           inset=0, name="Programme")
    s.text(X0, 5.5, 6.8, 0.4, [[R("Supervisor: Havid Aqoma", 15, LIGHT)]], inset=0, name="Supervisor")
    s.image(X0, 6.35, 2.3, 2.3 * 411 / 1670, ASSETS / "aqoma_lab_logo_dark.png",
            name="AQOMA LAB, Xiamen University Malaysia")
    source(s, "Cover photo: 'Perovskite solar cell.jpg', Wikimedia Commons, public domain (US DOE / NREL), NREL researcher "
              "Mengjin Yang holds a PET perovskite module, 2021; downloaded 2026-12-15, sha1 "
              "b4ef346bc0e2907e5d41be8aebec775f4975c098; cropped. It is not one of the cells costed in this talk.")
    S.append(s)

    # 2 ----------------------------------------------------------- problem: a paper is a recipe with no prices
    s = Slide(notes=(
        "[0:30-1:15]\n"
        "First, what is a perovskite solar cell? It is a new kind of solar cell. It is made from cheap materials, "
        "in thin layers. Labs publish new designs all the time. "
        "A lab paper is like a recipe. It lists the layers, how much of each material, the steps, and how well "
        "the cell works. But it has no price list. It never says what the cell would cost to make in a factory. "
        f"Some researchers do work out costs: a search this month finds {tea} papers on perovskite costs. Those that "
        "work out a cost each use their own prices, factory size and year, so their answers cannot be compared. "
        "So labs choose their materials without knowing the cost."))
    frame(s, 2, 0, "A solar-cell paper reads like a recipe, but it never gives the prices")
    # v11: no tick list; the real paper is the main picture, the same facts as plain sentences on the left
    s.text(X0, 2.0, 5.3, 4.6, [
        [R("A lab paper tells you the layers and the materials, how much of each material, the steps to make it, "
           "and how well the cell turns sunlight into power.", 20, TEXT)],
        [R("It does not tell you what the cell would cost to make in a factory.", 20, BRICK, bold=True)],
        [R("So labs choose their materials without knowing the cost.", 20, TEXT)]], inset=0, spc=18)
    face(s, X0 + 0.45, 5.85, 0.85, "sad", BRICK)
    mw, mx = 5.9, X0 + CW - 5.9
    mh = mw * 1123 / 1400
    s.rect(mx - 0.03, 1.95 - 0.03, mw + 0.06, mh + 0.06, WHITE, line="C9D2DE", lw=0.75, shadow=0.45)
    s.image(mx, 1.95, mw, mh, ASSETS / "real_methods_weerasinghe2024.jpg",
            name="Methods paragraph of Weerasinghe et al. 2024: materials and suppliers, no prices")
    s.text(mx + mw - 1.5, 2.01, 1.4, 0.33, [[R("No prices", 14, WHITE, bold=True)]],
           fill=BRICK, align="ctr", anchor="ctr", inset=0.04)
    s.text(mx, 1.95 + mh + 0.1, mw, 0.34, [[R("The materials paragraph of a real paper (Nature Communications, 2024)",
                                            13, MUTED, italic=True)]], inset=0)
    source(s, f"OpenAlex title-and-abstract search, 2026-12-12, query of notes/CLAUDE.md A11 (search_rerun/, [C]). "
              "'Cannot be compared': supervisor's scan found no harmonised perovskite cost study, 2026-10-25 "
              "(CLAUDE.md A3, [C]). Picture: Methods, Materials paragraph, p. 8 of Weerasinghe et al. 2024, "
              "Nature Communications 15:1656, doi 10.1038/s41467-024-46016-1, CC BY 4.0 (licence checked in OpenAlex, "
              "2026-12-16); cropped from pilot/fulltext/weerasinghe2024a.pdf. It lists materials and suppliers, "
              "but no prices.")
    S.append(s)

    # 3 ----------------------------------------------------------- users and why it is hard (plain words)
    s = Slide(notes=(
        "[1:15-1:55]\n"
        "Who needs a cost? First, lab researchers. They make new solar cells and ask: is my new cell cheap to "
        "make? Their papers give no cost. Second, cost researchers, like my supervisor's group. They compare "
        "many studies. Today they type every price in by hand. Why is it hard? To cost one cell by hand, you must "
        "find 171 numbers in papers: prices, amounts, machines and staff. And it is easy to get wrong. In my "
        "tests, one small scaling slip made a cell look twelve times too expensive."))
    frame(s, 3, 0, "To cost one cell by hand, you need 171 numbers from papers")
    s.text(X0, 1.85, 5.8, 1.9, [[R("171", 120, DARK, bold=True, font=HEAD)]], anchor="b", inset=0)
    face(s, 4.25, 2.85, 0.95, "cry", BRICK)
    s.text(X0, 3.85, 5.0, 1.0, [[R("numbers to find in papers to cost one cell by hand. It is slow, and easy to "
                                   "get wrong.", 20, TEXT)]], inset=0)
    # v11: no icons and no invented quotes; who needs the cost, as plain statements
    users = [("Lab researchers", "want to know if a new cell is cheap to make. Their papers give no cost."),
             ("Cost researchers", "want to know which design is cheapest. They type every price in by hand.")]
    for k, (who, what) in enumerate(users):
        s.text(X0, 5.05 + k * 0.85, 5.6, 0.8, [[R(who + " ", 17, TEXT, bold=True), R(what, 17, TEXT)]], inset=0)
    hw = 6.35
    hx = X0 + CW - hw
    s.rect(hx - 0.03, 1.95 - 0.03, hw + 0.06, hw * 824 / 1800 + 0.06, WHITE, line="C9D2DE", lw=0.75, shadow=0.45)
    s.image(hx, 1.95, hw, hw * 824 / 1800, ASSETS / "real_hand_sheet_chang2017.jpg",
            name="My hand sheet: Chang 2017 materials, amounts, prices and page of each")
    s.text(hx, 1.95 + hw * 824 / 1800 + 0.12, hw, 0.6,
           [[R("My hand sheet for one paper, 25 of its rows. Every amount and price is typed in, with its page.", 14,
               MUTED, italic=True)]], inset=0)
    s.notes += ("\n\nThe picture is my own sheet hand/chang2017_materials.xlsx (sheet "
                "'materials', rows 2-26 of 40, columns shown: step, material, amount, unit, price, unit, source page); "
                "display copy with wider columns, values unchanged."
                "\n\nOn the slide face before v6, now said aloud only: both groups need a cost that is fast and that "
                "anyone can check, number by number; 12 times too high: in my tests a lab amount for one tiny cell was "
                "wrongly used for a whole panel.")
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
    frame(s, 4, 1, "A chatbot gives a number. Paper2Cost shows where it came from")
    cols = [("By hand", "person"), ("Chatbot alone", "AI"), ("Paper2Cost", "shield")]
    rowsx = [("How fast?", [("cross", "Slow"), ("check", "Seconds"), ("check", "10-12 min per paper")]),
             ("Where is each number from?", [("dash", "If the expert notes it"), ("cross", "No source"),
                                             ("check", "Page and exact quote")]),
             ("Who checks it?", [("dash", "The same person"), ("cross", "Nobody"),
                                 ("check", "Code, then me")])]
    lx, cw0, cw = X0, 2.6, 3.12
    tx = lx + cw0 + 2 * (cw + 0.12)
    s.rect(tx, 1.95, cw, 4.75, TEAL_BG)
    for j, (c, kind) in enumerate(cols):
        x = lx + cw0 + j * (cw + 0.12)
        hl = j == 2
        s.text(x, 1.95, cw, 0.7, [[R(c, 19, WHITE if hl else TEXT, bold=True, font=HEAD)]],
               fill=DARK if hl else None, align="ctr", anchor="ctr")
        face(s, x + 0.36, 2.3, 0.42, "happy" if hl else "sad", SUN if hl else BRICK)
    for i, (lab, cells) in enumerate(rowsx):
        y = 2.85 + i * 1.28
        s.rect(lx, y + 1.2, cw0 + 3 * cw + 0.24, 0.012, LINE)
        s.text(lx, y, cw0 - 0.15, 1.15, [[R(lab, 16, MUTED, bold=True)]], anchor="ctr", inset=0)
        for j, (st, c) in enumerate(cells):      # v11: plain text, no tick or cross badges
            x = lx + cw0 + j * (cw + 0.12)
            s.text(x + 0.3, y, cw - 0.5, 1.15, [[R(c, 19, TEXT if j == 2 else MUTED, bold=(j == 2))]],
                   anchor="ctr", inset=0)
    source(s, "Run time: fan2024a, file times in pilot/out/, 2026-12-12: about 10-12 min per paper (update pack "
              "2026-12-14) [C]; checks: pilot/tea/run_swap_agent.py (GATES, completeness()). By hand and chatbot columns: my judgement.")
    S.append(s)

    # 5 ----------------------------------------------------------- the whole system, in plain words
    a3 = acc_total("v3_set3_all")
    s = Slide(notes=(
        "[2:35-3:15]\n"
        "Here is the whole system. First, AI finds research papers and sorts out the useful ones. "
        "Then two AI agents share the work. Agent 1 reads papers that already have a cost. It copies every "
        "number, with the page and the sentence it came from. "
        "Agent 2 takes a paper about a new cell, which has no cost. It swaps the new layers into a known "
        "factory, finds each price in those same cost papers, and quotes the page. A program checks every line. I check only the "
        "doubtful ones. I checked both agents by hand: 96 % and 98 % of their numbers were right. "
        "Here is Agent 2 at work."))
    frame(s, 5, 1, "Agent 1 reads the cost papers, and Agent 2 uses them to price a new cell")
    gears(s, [(12.35, 6.55, 3.9, "spokes", 49, 0), (9.85, 7.2, 1.8, "plain", 18, 8)])
    yt, yb, bh = 2.15, 4.55, 1.45          # top row, bottom row, box height (v6: no card, no stat tiles)

    def box(x, y, w, h, paras, fill, line=None):
        s.text(x, y, w, h, paras, fill=fill, line=line, lw=0.75, geom="roundRect", adj={"adj": 10000},
               align="ctr", anchor="ctr", inset=0.08, spc=2)

    ym = (yt + yb + bh) / 2 - bh / 2
    x = X0
    box(x, ym, 1.55, bh, [[R("Find", 17, TEXT, bold=True)], [R("511 papers", 14, TEXT)]], PANEL, line=LINE)
    s.arrow(x + 1.6, ym + bh / 2, x + 1.9, ym + bh / 2, color=MUTED)
    box(x + 1.95, ym, 1.55, bh, [[R("AI sorts", 17, TEXT, bold=True)], [R("useful or not", 14, TEXT)]], PANEL,
        line=LINE)
    jx = x + 3.75
    s.arrow(x + 3.55, ym + bh / 2, jx, ym + bh / 2, color=MUTED, head=False)
    s.arrow(jx, yt + bh / 2, jx, yb + bh / 2, color=MUTED, head=False)
    rows5 = [(yt, "Cost papers", "have prices", "Agent 1", "copies every number, with its page",
              f"{a3[2]:.0f} % right", TEAL, "Cost table", "values with sources"),
             (yb, "New-cell papers", "no cost", "Agent 2", "swaps the new layers into a known factory",
              f"{FINAL[2]:.0f} % right", DARK, "Factory cost", "USD per m² and per W")]
    pw, aw, ow = 1.95, 3.0, 2.0
    for y, pa, pb, ag, ad, acc, col, oa, ob in rows5:
        s.arrow(jx, y + bh / 2, jx + 0.25, y + bh / 2, color=MUTED)
        box(jx + 0.3, y, pw, bh, [[R(pa, 17, TEXT, bold=True)], [R(pb, 14, MUTED)]], WHITE, line=LINE)
        ax = jx + 0.3 + pw + 0.4
        s.arrow(ax - 0.35, y + bh / 2, ax - 0.05, y + bh / 2, color=MUTED)
        box(ax, y, aw, bh, [[R(ag, 18, WHITE, bold=True)], [R(ad, 13, WHITE)], [R(acc, 15, SUN, bold=True)]], col)
        ox = ax + aw + 0.4
        s.arrow(ox - 0.35, y + bh / 2, ox - 0.05, y + bh / 2, color=MUTED)
        box(ox, y, ow, bh, [[R(oa, 17, TEXT, bold=True)], [R(ob, 13, TEXT)]], WHITE, line=MUTED)
    # agent 2 looks up its prices in the same cost papers (page texts of the tier-1/2 papers, run_swap_agent.py)
    px = jx + 0.3 + pw / 2
    a2x = jx + 0.3 + pw + 0.4 + aw / 2
    ymid = (yt + bh + yb) / 2
    s.arrow(px, yt + bh + 0.05, px, ymid, color=TEAL, lw=1.5, dash=True, head=False)
    s.arrow(px, ymid, a2x, ymid, color=TEAL, lw=1.5, dash=True, head=False)
    s.arrow(a2x, ymid, a2x, yb - 0.05, color=TEAL, lw=1.5, dash=True)
    s.text(a2x + 0.1, ymid - 0.36, 3.0, 0.32, [[R("Agent 2 finds its prices here", 12, TEAL, italic=True)]], inset=0)
    s.notes += ("\n\nSaid aloud, no longer on the slide face: a program checks every line and doubtful lines go to me; "
                f"Agent 1: {a3[0]} of {a3[1]} numbers right on 5 papers, all checked by hand; Agent 2: {FINAL[0]} of "
                f"{FINAL[1]} cost lines right on 3 papers it had never seen.")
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
    frame(s, 6, 1, "Here is a gold-contact cell the agent had never seen", dark=True)
    # left: one line of the cost, as real screenshots (v5); v6: straight on the dark slide, no card, no panel
    iw = 7.0
    s.text(X0, 1.85, iw, 0.3, [[R("One line of the cost, on my check page", 13, LIGHT, italic=True)]], inset=0)
    s.rect(X0 - 0.03, 2.2 - 0.03, iw + 0.06, iw * 656 / 2000 + 0.06, WHITE, line="C9D2DE", lw=0.75, shadow=0.7)
    s.image(X0, 2.2, iw, iw * 656 / 2000, ASSETS / "real_check_card_cao33.png",
            name="Screenshot of the check page, cao2022a row 33 (silver to gold)")
    s.text(X0, 4.65, iw, 0.3, [[R(f"Where the price came from: Chang 2017, page {GOLD['source_page']}", 13, LIGHT, italic=True)]],
           inset=0)
    s.rect(X0 - 0.03, 5.0 - 0.03, iw + 0.06, iw * 374 / 4416 + 0.06, WHITE, line="C9D2DE", lw=0.75, shadow=0.7)
    s.image(X0, 5.0, iw, iw * 374 / 4416, ASSETS / "real_chang2017_p12_gold.png",
            name="Chang et al. 2017, page 12, gold row highlighted")
    status(s, "check", X0 + 0.17, 5.98, 0.32)
    s.text(X0 + 0.45, 5.81, iw - 0.5, 0.34, [[R("Checked by me: ", 15, LIGHT), R(GOLD_VERDICT, 15, SUN, bold=True)]],
           anchor="ctr", inset=0)
    rx, rw = 8.3, X0 + CW - 8.3
    st = STATS[("cao2022a", "FAMA_x0.05")]
    s.text(rx, 2.35, rw, 0.4, [[R("Most likely cost to make the whole cell", 18, LIGHT)]], inset=0)
    s.text(rx, 2.8, rw, 1.1, [[R(f"≈ {float(st['most_likely_USD2025_per_m2']):.0f} USD", 48, SUN, bold=True,
                                 font=HEAD)]], anchor="ctr", inset=0)
    s.text(rx, 3.9, rw, 0.4, [[R("per m², in 2025 money", 18, LIGHT)]], inset=0)
    s.text(rx, 4.75, rw, 0.4, [[R(f"8 in 10 runs: {float(st['p10']):.0f} to {float(st['p90']):.0f}", 18, WHITE)]],
           inset=0)
    s.text(rx, 5.2, rw, 0.4, [[R("A lower bound: ", 18, WHITE, bold=True), R(f"{n_missing} items had no price", 18, LIGHT)]],
           inset=0)
    s.text(X0, 6.6, CW, 0.4, [[R("Live demo  ", 16, SUN, bold=True), R("paper2cost.pages.dev", 16, WHITE, bold=True)]],
           inset=0)
    s.notes += ("\n\nNot on the slide face: the average is "
                f"{float(st['mean_USD2025_per_m2']):.0f} USD per m² (a few costly runs pull it up); gold usage could be "
                f"{GOLD['new_usage_low']} to {GOLD['new_usage_high']} g per m², price {GOLD['new_price_low']} to "
                f"{GOLD['new_price_high']} USD per g; {len(GOLD_PASS)} code gates passed on this line. The website is the "
                "web version of Agent 2; the accuracy tests used the offline agent.")
    source(s, "data/cao2022a_swap_v4.csv (row L_Au, gate_* columns), cao2022a_swap_v4_cost.csv and cost_stats_swap_v4.csv (case "
              "FAMA_x0.05; most likely = peak of a kernel density of 5,000 Monte Carlo runs; range = P10-P90); left: real screenshots of check_pages/swap_check_page_swap_v4_final.html (row 33) and of Chang et al. 2017 (10.1002/pip.2871) p. 12, gold row highlighted, 2026-12-15; "
              "verdict: data/swap_check_swap_v4_final.csv; demo: python3 -I pilot/run_demo.py, run 2026-12-14 [C].", dark=True)
    S.append(s)

    # 7 ----------------------------------------------------------- inside agent 2 and who decides (v11: old 7 + 8)
    n_rows, n_flag = sum(AGENT_ROWS.values()), sum(FLAGGED.values())
    s = Slide(notes=(
        "[5:15-6:25]\n"
        "Inside Agent 2 there are five steps. One: the AI reads the paper and lists every layer, with a quote. "
        "Two: it swaps those layers into a published factory model, Chang 2017, with prices it finds in the cost papers. "
        "Three: a program checks every line. Lines that fail go back to the AI once to be fixed. "
        "Four: I check only the doubtful lines. Five: a program, not the AI, adds up the cost in 2025 dollars, "
        "and gives a likely range. The AI is Claude Opus 5.5. It can read files but not change them, and every "
        "step is logged.\n"
        "So who does what? The agent works alone. It decides which layers change. It finds each price and repairs its "
        "own failed rows. Code makes the trust decision. When a price cannot be found, code marks the cost as a "
        f"lower bound. It does not guess. I set the rules. I judge only the flagged rows: in the final test, "
        f"{n_flag} of {n_rows}. The agent does the work. A person signs off."))
    frame(s, 7, 1, "Four real lines the agent wrote for one paper, and who checked each part")
    # v12 (student, 2026-12-16): real rows of data/cao2022a_swap_v4.csv instead of five step icons
    sw = rows(DATA / "cao2022a_swap_v4.csv")
    pick = [("replace_item", "Gold"), ("replace_item", "FAI"), ("add_line", "MACl"),
            ("replace_item", "Spiro-OMeTAD (layer cost)")]
    show = [next(r for r in sw if r["action"] == a_ and r["new_item"] == n_) for a_, n_ in pick]
    gcols = ["gate_names", "gate_quote", "gate_numbers", "gate_range", "gate_unit", "gate_tool", "gate_source",
             "gate_year", "gate_place", "gate_lookup", "gate_scale"]
    src_name = {"chang2017a": "Chang 2017a", "chang2017b": "Chang 2017b", "cao2022a": "Cao 2022 (this paper)",
                "bhati2025a": "Bhati 2025"}
    me_why = {"MACl": "No price in any cost paper, so the cost becomes a lower bound",
              "Spiro-OMeTAD (layer cost)": "The AI was unsure: this price may already include the dopants"}

    def num(v):
        return f"{float(v):g}"

    cols7 = [("Change", 1.85), ("Amount/m²", 1.05), ("Price (year)", 1.5), ("Source", 1.45),
             ("Quote the AI copied", 2.95), ("Gates", 1.33), ("Sent to me?", 2.0)]
    xs7 = [X0]
    for _, w in cols7[:-1]:
        xs7.append(xs7[-1] + w)
    gy = 1.5      # student, 2026-12-16: whole slide moved up
    for lab, c0, c1, col in (("Written by the AI", 0, 4, DARK), ("The code", 5, 5, TEAL),
                             ("Me", 6, 6, "8A6A00")):
        x0, x1 = xs7[c0], xs7[c1] + cols7[c1][1] - 0.15
        s.text(x0, gy, x1 - x0, 0.34, [[R(lab, 15, col, bold=True)]], inset=0)
        s.rect(x0, gy + 0.38, x1 - x0, 0.025, col)
    hy = gy + 0.5
    for (t, w), x in zip(cols7, xs7):
        s.text(x, hy, w - 0.15, 0.32, [[R(t, 12, MUTED, bold=True)]], inset=0)
    s.rect(X0, hy + 0.36, CW, 0.012, MUTED)
    rh = 0.92
    for k, r in enumerate(show):
        y = hy + 0.46 + k * rh
        if k:
            s.rect(X0, y - 0.08, CW, 0.008, LINE)
        change = (f"{r['item']} → {r['new_item']}" if r["action"] == "replace_item" else f"add {r['new_item']}")
        change = change.replace(" (layer cost)", "")
        unit = r["new_usage_unit"]
        if r["new_usage_nominal"]:
            amount = "whole layer" if unit == "m2" else f"{num(r['new_usage_nominal'])} {unit}"
        else:
            amount = "none found"
        price = (f"{num(r['new_price_nominal'])} {r['new_price_unit'].replace('m2', 'm²')} ({r['new_price_year']})"
                 if r["new_price_nominal"] else "none found")
        src = f"{src_name.get(r['source_study'], r['source_study'])}, p. {r['source_page']}"
        fails = [g[5:] for g in gcols if str(r[g]).startswith("fail")]
        gates_txt = "all passed" if not fails else "failed: " + ", ".join(fails)
        sent = r["check_status"] == "needs_human_check"
        cells = [(change, 14, TEXT, True, BODY), (amount, 13, TEXT if r["new_usage_nominal"] else BRICK, False, BODY),
                 (price, 13, TEXT if r["new_price_nominal"] else BRICK, False, BODY), (src, 13, TEXT, False, BODY),
                 ("\u201c" + r["source_quote"] + "\u201d", 11, MUTED, False, "Courier New"),
                 (gates_txt, 13, BRICK if fails else TEAL, bool(fails), BODY)]
        for (t, sz, col, bold, font), x, (_, w) in zip(cells, xs7, cols7):
            s.text(x, y, w - 0.15, rh - 0.1, [[R(t, sz, col, bold=bold, font=font)]], inset=0, anchor="ctr")
        me = ([R("Yes. ", 13, TEXT, bold=True), R(me_why[r["new_item"]], 12, TEXT)] if sent
              else [R("No", 13, MUTED)])
        s.text(xs7[6], y, cols7[6][1], rh - 0.1, [me], inset=0, anchor="ctr")
    # what happens after the lines, and the final-test count (flat bar, no gradient)
    n_rows, n_flag = sum(AGENT_ROWS.values()), sum(FLAGGED.values())
    n_ok = n_rows - n_flag
    ty = hy + 0.46 + 4 * rh + 0.05
    s.text(X0, ty, CW, 0.36, [[R("Then the code, not the AI, adds up every line in 2025 dollars. ", 15, TEXT, bold=True),
                               R(f"In the final test the AI wrote {n_rows} lines for 3 papers; {n_flag} came to me.",
                                 15, TEXT)]], inset=0)
    by = ty + 0.48
    s.text(X0, by, CW * n_ok / n_rows, 0.4, [[R(f"{n_ok} passed", 13, WHITE, bold=True)]], fill=TEAL,
           anchor="ctr", inset=0.12)
    s.text(X0 + CW * n_ok / n_rows, by, CW * n_flag / n_rows, 0.4, [[R(f"{n_flag} sent to me", 13, DARK, bold=True)]],
           fill=AMBER_BG, line="E8C64A", lw=0.75, anchor="ctr", align="r", inset=0.12)
    s.notes += ("\n\nThe four rows on the slide are copied by the generator from data/cao2022a_swap_v4.csv (actions "
                "replace_item Gold and FAI, add_line MACl, replace_item Spiro-OMeTAD layer cost): change, usage, price, "
                "price year, source page, quote, gate columns and check_status, unchanged. A row comes to me when a "
                "gate fails or when the AI itself sets needs_human_check (run_swap_agent.py, gate_rows). Gate columns "
                "marked n/a are not shown. Slide redrawn in v12 (2026-12-16) at the student's request: real rows "
                "instead of five icons.")
    s.notes += ("\n\nDetail moved from the slide face (v6, v11): Claude Opus 5.5 with read-only tools; prices from 36 "
                "cost papers; 5,000 Monte Carlo runs; 118 unit tests. The AI reads the paper but cannot change any file, "
                "and every tool call is logged. It may take prices from 36 cost papers, each quoted with its page, and "
                "starts from a published factory model, Chang 2017. OpenAlex finds papers; US CPI and World Bank "
                "exchange rates turn old prices into 2025 dollars. The program works out the cost 5,000 times with "
                "different likely prices. Slides 7 and 8 of v10 were merged into this slide in v11.")
    source(s, "pilot/tea/run_paper_tea.py, run_swap_agent.py (claude -p, read-only tools, audited tool calls), model.py "
              "(seed 20261211, 5000 runs); 36 = tier 1 and 2 papers in pilot/agent/source_tiers.csv (18 + 18; tier 3 never gives a price); price index: US BLS CPI-U; notes/tea_README.md; 118 tests in pilot/tests, "
              "run 2026-12-14 (run_demo_output.txt) [C].")
    source(s, "data/cao2022a_swap_v4.csv, tong2019a_swap_v4.csv, fan2024a_swap_v4.csv (rows with action other than source_only; column check_status) [C].")
    S.append(s)

    # 9 ----------------------------------------------------------- engine validation
    s = Slide(notes=(
        "[6:25-6:55]\n"
        "Before trusting any new cost, I tested the cost engine itself. With no layer changed, it must reproduce "
        "Chang 2017. It does. The median is 107.5 against 107 dollars per square metre. That is half a percent "
        "apart. The nominal cost is 0.8 percent apart. The low and high ends match too. Some formulas are not "
        "printed in the paper. They were rebuilt and labelled as assumptions."))
    frame(s, 8, 2, "First I tested the cost engine on Chang 2017. It matches within 1 %")
    # v11: a plain table instead of three pairs of almost equal bars
    s.card(X0, 1.95, CW, 4.75)
    chart_head(s, X0 + 0.3, 2.07, 11.0, "Published vs rebuilt factory cost, Chang 2017 sequence C",
               "USD per m², in the paper's own dollars; no layer changed")
    trows = [("Nominal cost", 90.0, 90.7), ("Low end (P10)", 87.0, 87.0), ("Median", 107.0, 107.5),
             ("High end (P90)", 140.0, 140.1)]
    cx = [X0 + 0.5, X0 + 3.3, X0 + 6.0, X0 + 8.7]      # v12: number columns moved left (student)
    cwd = [2.8, 2.6, 2.4, 2.2]
    hy = 3.05
    s.rect(X0 + 0.3, hy - 0.06, CW - 0.6, 0.52, DARK)          # v12: dark header band
    for x, w, t in zip(cx, cwd, ["", "Chang 2017 (paper)", "Paper2Cost rebuild", "Difference"]):
        s.text(x, hy, w, 0.4, [[R(t, 15, WHITE, bold=True)]], align="l" if x == cx[0] else "r", anchor="ctr",
               inset=0)
    for k, (lab, pap, mod) in enumerate(trows):
        y = hy + 0.62 + k * 0.72
        if k:
            s.rect(X0 + 0.5, y - 0.06, CW - 1.0, 0.008, LINE)
        d = 100 * (mod - pap) / pap
        cells = [(lab, TEXT, True), (f"{pap:g}", TEXT, False), (f"{mod:.1f}", TEXT, False),
                 (f"{d:+.1f} %", TEAL, True)]
        for (t, col, bold), x, w in zip(cells, cx, cwd):
            s.text(x, y, w, 0.6, [[R(t, 22, col, bold=bold)]], align="l" if x == cx[0] else "r", anchor="ctr",
                   inset=0)
    s.notes += ("\n\nNot on the slide face (v6): median difference +0.5 % (107.5 vs 107 USD per m², paper dollars); "
                "nominal cost 90.7 vs 90 (+0.8 %); rebuilt from Tables 5-8 of the paper; ten other seeds give a median "
                "of 107.0-108.1.")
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
    frame(s, 9, 2, f"I froze the agent and gave it three new papers. It got {FINAL[0]} of {FINAL[1]} rows right")
    s.card(X0, 1.95, CW, 4.75)
    chart_head(s, X0 + 0.3, 2.07, 9.0, "Rows judged correct by me, per agent version",
               "% of rows, first pass; whiskers: 95 % interval; red line: pass level 95 %")
    pts = [("v2", "first 5 papers", V2), ("v3", "test set 1, 3 new", T1), ("v4", "test set 2, 3 new", T2),
           ("Final, frozen", "3 new papers", FINAL)]
    lo, hi = 70, 100
    px0, px1, py_top, py_bot = X0 + 1.05, X0 + CW - 0.4, 3.35, 5.7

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
        s.rect(xs[k] - d / 2, yv(p) - d / 2, d, d, sphere(col), geom="ellipse", line=DARK, lw=1.0, shadow=0.3)
        s.text(xs[k] - 0.9, yv(chi) - 0.36, 1.8, 0.32, [[R(f"{p:.1f} %", 16 if last else 15, TEXT, bold=True),
                                                         R(f"  {c}/{n}", 12, MUTED)]], align="ctr", anchor="b",
               inset=0, spc=0)
        s.text(xs[k] - 0.9, py_bot + 0.1, 1.8, 0.65, [[R(ver, 14, TEXT, bold=True)], [R(sub, 12, MUTED)]],
               align="ctr", inset=0, spc=0)
    # v11: one real mistake, in the empty space next to v2 (notes/tea_README.md, "Student check of v2")
    s.text(xs[0] + 0.25, yv(85.5), xs[1] - xs[0] - 0.55, 0.95, [
        [R("What v2 got wrong most: ", 12, TEXT, bold=True),
         R("in 10 rows it took a lab's price when a factory price was in the library. I wrote a rule for price "
           "sources, and two new gates check it.", 12, TEXT)]], fill=WHITE, line=LINE, lw=0.75, inset=0.08)
    s.notes += ("\n\nNot on the slide face (v6): before the test I predicted 90 %; the result was "
                f"{FINAL[2]:.1f} %. 95 % interval {CI_F[0]:.0f}-{CI_F[1]:.0f} %. Papers drawn by seed and the agent frozen "
                "first; a row is one decision, not a cost error; every row judged by me.")
    source(s, "v2 mistake: notes/tea_README.md, 'Student check of v2 (2026-12-11)': main error the source of a price "
              "(10 rows: lab synthesis cost, literature table or pilot-line list chosen while bhati2025a Table 2 gives a "
              "factory value); fix in v3: source tiers and gates source and year [C].")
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
    frame(s, 10, 2, "The gold-contact cell costs the most, and carbon the least")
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
    ctop = 1.4    # student, 2026-12-16: whole slide moved up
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
    s.rect(a0 + 1.6, lg + 0.06, 0.18, 0.18, sphere(TEAL), geom="ellipse", shadow=0.3)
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
            s.rect(xv(ml) - 0.095, cy - 0.095, 0.19, 0.19, sphere(TEAL), geom="ellipse", line=WHITE, lw=0.75,
                   shadow=0.3)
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
    frame(s, 11, 2, f"I planted {len(PLANTED)} errors on purpose. The gates stopped {CAUGHT} of them")
    short = {"wrong_doi": "wrong DOI", "invented_quote": "invented quote", "wrong_page": "wrong page",
             "value_not_in_quote": "value not in quote", "per_m2_read_as_per_W": "per m2 read as per W",
             "per_energy_unit": "per-kWh unit", "price_as_cost": "selling price as cost",
             "category_not_allowed": "value not allowed", "category_contradicts_quote": "value contradicts quote",
             "control_back_contact": "correct row: back contact", "control_tco": "correct row: TCO",
             "control_module_cost": "correct row: module cost"}
    # v11: a plain table from injected_errors.csv instead of the arrow drawing
    tw = 7.1
    s.card(X0, 1.95, tw, 4.75)
    s.text(X0 + 0.3, 2.05, tw - 0.6, 0.35, [[R("12 test rows from song2017a", 15, TEXT, bold=True, font=HEAD)]],
           inset=0)
    c1, c2, c3 = X0 + 0.3, X0 + 3.55, X0 + 5.55
    hy = 2.5
    s.rect(c1 - 0.12, hy - 0.04, tw - 0.36, 0.38, DARK)          # v12: dark header band
    for x, w, t in ((c1, 3.2, "Row"), (c2, 1.9, "Gate that failed"), (c3, 1.3, "Sent to me?")):
        s.text(x, hy, w, 0.3, [[R(t, 12, WHITE, bold=True)]], inset=0, anchor="ctr")
    rh = 0.315
    for k, r in enumerate(PLANTED + CONTROLS):
        y = hy + 0.38 + k * rh
        if k == len(PLANTED):
            s.rect(c1, y - 0.02, tw - 0.6, 0.008, LINE)
        planted = r in PLANTED
        sent = r["sent_to_person"] == "yes"
        ok = sent == planted
        gate = r["gates_failed"] if r["gates_failed"] != "none" else "none"
        s.text(c1, y, 3.2, rh, [[R(short.get(r["case"], r["case"]), 13, TEXT if planted else MUTED)]],
               anchor="ctr", inset=0)
        s.text(c2, y, 1.9, rh, [[R(gate, 13, TEXT)]], anchor="ctr", inset=0)
        s.text(c3, y, 1.3, rh, [[R("yes" if sent else "no", 13, TEXT if ok else BRICK, bold=not ok)]],
               anchor="ctr", inset=0)
    rx, rw = X0 + tw + 0.45, CW - tw - 0.45
    s.text(rx, 1.95, rw, 1.55, [                                   # v12: dark result panel
        [R(f"{CAUGHT} of {len(PLANTED)}", 24, SUN, bold=True, font=HEAD), R("  planted errors stopped", 16, WHITE)],
        [R(f"{FALSE_ALARM} of {len(CONTROLS)}", 24, SUN, bold=True, font=HEAD), R("  false alarms on correct rows", 16, WHITE)],
        [R("Missed: a value that contradicts its own quote.", 14, LIGHT, italic=True)]], fill=DARK, inset=0.2, spc=6)
    s.text(rx, 3.75, rw, 2.9, [
        [R("Real mistakes I found, and the gate each one added", 15, TEXT, bold=True)],
        [R("A lab amount for one tiny cell used for a whole panel (58.5 became 700 USD/m²) → ", 13, TEXT),
         R("scale", 13, TEAL, bold=True)],
        [R("A price left empty although the library had it → ", 13, TEXT), R("lookup", 13, TEAL, bold=True)],
        [R("A precursor salt in the wrong factory step → ", 13, TEXT), R("place", 13, TEAL, bold=True)],
        [R("A caesium source missing from the cost → ", 13, TEXT), R("complete", 13, TEAL, bold=True)]],
        inset=0, spc=7)
    s.notes += ("\n\nNot on the slide face (v6), real errors I found and the gate each one added: a lab per-cell amount "
                "x 10,000 (cost 58.5 to 700 USD/m²) -> scale; a price left empty although the library had it -> lookup; "
                "a precursor salt in the wrong factory step -> place; a caesium source missing from the cost -> complete. "
                "118 unit tests pass. On 11 saved outputs the new gates caught 9 of 9 known errors and flagged 0 of 216 "
                "correct rows.")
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
        "path to put the published cost studies on one basis. That is my next year of research. It runs on a laptop "
        "today. Every new paper grows the price library. The same gates can check carbon next. Now the limits. "
        "The costs are lower bounds. The tests are small. One paper takes ten to twelve minutes. And a paper's own "
        f"cost and ours can differ up to {max(SP12):.1f} times. So we report a range."))
    frame(s, 12, 3, "Who could use it, and what it cannot do yet")
    gears(s, [(11.95, 6.25, 3.7, "holes", 52, 0), (9.45, 7.05, 1.7, "plain", 18, 10)])
    # v11: two plain columns, no icons
    cols13 = [("Who gains", TEXT, [("Labs:", "a checked cost for their own cell"),
                                   ("Cost researchers:", "published studies on one basis"),
                                   ("Anyone:", "a laptop and one command per paper")]),
              ("Limits", BRICK, [("Lower bounds:", "some prices are missing, so the real cost is at least this"),
                                 ("Small tests:", "3 papers"),
                                 ("Slow:", "about 10-12 minutes per paper")])]
    for c, (head, hcol, items) in enumerate(cols13):
        x = X0 + c * 6.25
        s.text(x, 1.9, 5.8, 0.45, [[R(head, 20, hcol, bold=True, font=HEAD)]], inset=0)
        s.text(x, 2.5, 5.7, 2.6, [[R(lead + " ", 18, TEXT, bold=True), R(txt, 18, TEXT)] for lead, txt in items],
               inset=0, spc=14)
    s.notes += ("\n\nNot on the slide face (v6): every paper grows the price library, and the same gates can check carbon "
                f"(LCA); next steps also include a Monte Carlo per cost component. After the freeze: {float(CK12['accuracy_pct']):.1f} % of rows right on 4 papers; a paper's own "
                f"cost and the agent's are {min(SP12):.1f}-{max(SP12):.1f} times apart (slide 16). Missing prices include "
                f"KCl, MACl and CsBr; 95 % interval of the final test {CI_F[0]:.0f}-{CI_F[1]:.0f} %.")
    caveat(s, f"Catalogue prices (flagged) are biased high; one judging rule gives {LASER_DEL[2]:.1f} %.")
    # v11: a plain timeline instead of chevron arrows
    road = [("Now, December 2026", f"frozen agent: {FINAL[2]:.1f} % of rows right on 3 unseen papers"),
            ("Next", "more papers; a layer-map gate"),
            ("Later", "the same gates for carbon (LCA)")]
    ly = 5.35
    s.rect(0, ly - 0.85, W, 1.9, DARK, name="Timeline band")     # v12: dark band, drawn over the background gears
    s.rect(X0, ly, CW, 0.02, LIGHT)
    seg = CW / 3
    for k, (lab, txt) in enumerate(road):
        x = X0 + k * seg
        s.rect(x - 0.0, ly - 0.09, 0.2, 0.2, SUN if k == 0 else DARK, geom="ellipse", line=SUN if k == 0 else WHITE,
               lw=1.5)
        s.text(x, ly - 0.55, seg - 0.2, 0.38, [[R(lab, 15, SUN if k == 0 else WHITE, bold=True)]], inset=0, anchor="b")
        s.text(x, ly + 0.25, seg - 0.25, 0.7, [[R(txt, 15, WHITE)]], inset=0)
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
    frame(s, 13, "", "", dark=True)
    gears(s, [(0.45, 0.85, 4.1, "ring", 46, 0), (3.1, 1.7, 1.7, "holes", 18, 0)], dark=True)
    # v11: one sentence and two plain lines instead of three numbered circles; all three points kept
    s.text(X0, 1.5, 6.5, 2.4, [[R("Give it a solar-cell paper, and it returns a factory cost with a page and a "
                                  "quote for every number.", 30, WHITE, bold=True, font=HEAD)]], inset=0, anchor="b")
    s.text(X0, 4.2, 6.4, 2.6, [
        [R(f"{FINAL[0]} of {FINAL[1]} rows were right on three papers it had never seen ({FINAL[2]:.1f}\u00a0%, "
           f"95\u00a0% interval {CI_F[0]:.0f}-{CI_F[1]:.0f}\u00a0%).", 18, LIGHT)],
        [R("When a price is missing, it does not guess. ", 18, SUN, bold=True),
         R("The cost becomes a lower bound, and the report lists what is missing.", 18, LIGHT)]],
        inset=0, spc=14)
    # right: where to try it, with a QR code
    tx, tw = 7.45, X0 + CW - 7.45      # v11b: wider panel, larger screenshot (student, 2026-12-16)
    s.text(tx, 1.4, tw, 5.4, [], fill=DARK2, geom="roundRect", adj={"adj": 5000})
    s.text(tx + 0.3, 1.55, tw - 0.6, 0.35, [[R("Try it", 15, SUN, bold=True)]], inset=0)
    s.text(tx + 0.3, 1.87, tw - 0.6, 0.5, [[R("paper2cost.pages.dev", 21, WHITE, bold=True, font=HEAD)]], inset=0)
    s.rect(tx + 0.27, 2.39, tw - 0.54, (tw - 0.6) * 800 / 1800 + 0.06, WHITE, line="C9D2DE", lw=0.75, shadow=0.7)
    s.image(tx + 0.3, 2.42, tw - 0.6, (tw - 0.6) * 800 / 1800, ASSETS / "real_web_home.png",
            name="Screenshot of paper2cost.pages.dev")
    q = 1.45
    s.rect(tx + 0.3, 4.95, q, q, WHITE)
    s.image(tx + 0.36, 5.01, q - 0.12, q - 0.12, ASSETS / "qr_paper2cost.png",
            name="QR code for https://paper2cost.pages.dev")
    s.text(tx + 0.3 + q + 0.2, 4.95, tw - q - 0.8, 0.6, [[R("Scan to open the demo", 13, LIGHT, italic=True)]],
           inset=0)
    s.text(tx + 0.3 + q + 0.2, 5.45, tw - q - 0.8, 0.3, [[R("Code", 13, SUN, bold=True)]], inset=0)
    s.text(tx + 0.3 + q + 0.2, 5.75, tw - q - 0.8, 0.8, [[R("github.com/aqomalab/\ny2a_perov_tea_lca", 13, WHITE,
                                                         bold=True)]], inset=0, spc=0)
    s.notes += ("\n\nQR code: assets/qr_paper2cost.png, made 2026-12-16 with macOS CoreImage (CIQRCodeGenerator, level M) "
                "for https://paper2cost.pages.dev; scan it once with a phone before the talk.")
    s.notes += ("\n\nAI use (not on the slide face, at the student's request 2026-12-15; say it if asked): Claude Code "
                "(Claude Opus 5.5) is the agent's model (claude -p) and wrote the agent code, which I reviewed. Claude also "
                "drafted these slides and the script at my request, with my supervisor's approval; I reviewed every sentence. "
                "The web version calls the same model through the Anthropic API. Papers were downloaded with Claude in "
                "Chrome; I logged in to the library myself. Every result row was judged by me.")
    S.append(s)

    # 14 ---------------------------------------------------------- backup: gates
    s = Slide(notes="Backup for questions about the gates.")
    frame(s, 14, "Backup: the 12 gates", "Twelve checks the code runs before I see a single line")
    gates = [("names", "step and item exist in the factory"), ("quote", "verbatim quote on the stated page"),
             ("numbers", "every number appears in the quote"), ("range", "low ≤ nominal ≤ high"),
             ("unit", "price and usage units match"), ("tool", "new step has a sourced tool"),
             ("source", "source tier allowed (no lab synthesis)"), ("year", "price year stated or rule-based"),
             ("place", "precursor salt in the right step"), ("lookup", "no empty price the library has"),
             ("scale", "usage not above the factory line"), ("complete", "every perovskite ion has a cost line")]
    # v11: a two-column table instead of 12 identical shield icons
    half = (CW - 0.5) / 2
    for c in range(2):
        x = X0 + c * (half + 0.5)
        s.rect(x, 1.9, half, 0.42, DARK)                              # v12: dark header band
        s.text(x + 0.12, 1.9, 1.6, 0.42, [[R("Gate", 13, WHITE, bold=True)]], inset=0, anchor="ctr")
        s.text(x + 1.7, 1.9, half - 1.7, 0.42, [[R("What the code checks", 13, WHITE, bold=True)]], inset=0,
               anchor="ctr")
        for k, (g, what) in enumerate(gates[c * 6:(c + 1) * 6]):
            y = 2.45 + k * 0.68
            if k:
                s.rect(x, y - 0.06, half, 0.008, LINE)
            case_gate = g == "complete"
            s.text(x, y, 1.7, 0.56, [[R(g, 18, "8A6A00" if case_gate else TEAL, bold=True)]], anchor="ctr", inset=0)
            s.text(x + 1.7, y, half - 1.7, 0.56, [[R(what + (" (on the whole cell)" if case_gate else ""), 16, TEXT)]],
                   anchor="ctr", inset=0)
    s.text(X0, 6.65, CW, 0.34, [[R("11 gates run on every line; ", 14, MUTED),
                                R("complete", 14, "8A6A00", bold=True), R(" runs once on the whole cell.", 14, MUTED)]],
           inset=0)
    source(s, "gate_* columns in data/*_swap_v4.csv; pilot/tea/run_swap_agent.py; notes/tea_README.md. Labels describe "
              "the code; check them against it [C].")
    S.append(s)

    # 15 ---------------------------------------------------------- backup: Sobol
    s = Slide(notes="Backup: what drives the uncertainty of a cost (Sobol total-order indices).")
    frame(s, 15, "Backup: what drives the cost range", "For a PCBM cell, one price explains about half of the cost range")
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
    bar3d(s, X0 + 0.3, 3.0, 0.22, 0.16, TEAL, vertical=False)
    s.text(X0 + 0.58, 2.93, 2.6, 0.3, [[R("ST total (with interactions)", 12.5, MUTED)]], anchor="ctr", inset=0)
    bar3d(s, X0 + 3.4, 3.0, 0.22, 0.16, "9DB6F5", vertical=False)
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
            bar3d(s, pl, by, max(0.02, xs_(v) - pl), bh, col, vertical=False)
            if c:
                s.rect(xs_(v - c), by + bh / 2 - 0.006, xs_(v + c) - xs_(v - c), 0.012, DARK)
                for cv in (v - c, v + c):
                    s.rect(xs_(cv) - 0.006, by + 0.02, 0.012, bh - 0.04, DARK)
        s.text(xs_(st + stc) + 0.1, y + 0.02, 0.8, 0.19, [[R(f"{st:.2f}", 12.5, TEXT, bold=True)]], anchor="ctr",
               inset=0)
    s.card(9.5, 1.95, 3.23, 4.75)
    s.text(9.75, 2.2, 2.8, 4.4, [[R("What to do with it", 16, bold=True, font=HEAD)],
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
    frame(s, 16, "Backup: own cost vs other sources",
          f"A paper's own cost and the agent's estimate differ by {min(spread):.1f} to {max(spread):.1f} times")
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
            s.rect(xv(v) - 0.075, ay - 0.19, 0.15, 0.15, sphere(AMBER), geom="diamond", line=DARK, lw=0.5,
                   shadow=0.3)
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
    s.text(X0, y + 0.1, CW, 7.1 - y - 0.1, [   # v11: plain sentences, no coloured box, no bullets
        [R("The paper's own cost is one source and the agent's estimate is another. Together they make the range. "
           f"The agent's estimate is higher for {n_hi} of {len(papers)} papers. I checked the first 4 runs: "
           f"{float(CK['accuracy_pct']):.1f} % of rows were right.", 13, TEXT)]], inset=0, spc=0)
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
    for s in S:
        balance(s)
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
