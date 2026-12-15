"""Put the slides of make_pitch.py onto the Microsoft 'Northern lights' template.

Content (text, numbers, notes, positions) comes unchanged from make_pitch.build(). This script only:
- uses the template's master, theme and layouts (title and closing slides get a glowing layout, the rest the
  black 'Title Only' layout), and drops each slide's own background so the layout shows;
- on the light content slides, keeps every card as it is and recolours only what sits directly on the slide
  background (titles, tracker, captions, sources, lines) so it reads on black.

Template: template/northern_lights.pptx, from Microsoft Create ('Northern lights', pitch deck templates),
downloaded 2026-12-15, sha256 a74fda3a6052f5b9aee8825b00c39a138204c283dfd1e53c47403a33a869ab1a.
Build: python3 -I make_pitch_template.py  ->  pitch_deck_template.pptx
"""
import re
import sys
import zipfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import make_pitch as mp  # noqa: E402

TEMPLATE = HERE / "template" / "northern_lights.pptx"
OUT = HERE / "pitch_deck_template.pptx"

# template layout per slide number (1-based); others use TITLE_ONLY
TITLE_ONLY = 47
LAYOUT = {1: 4, 13: 41}

# colours of things that sit straight on the black background (light slides only)
TEXT_ON_BLACK = {mp.TEXT: "F2F4F6", mp.DARK: "F2F4F6", mp.MUTED: "AEB8C2", "9AA5AF": "8A97A3",
                 mp.TEAL: "5FB3A5", mp.BRICK: "E0826B", mp.DARK2: "C9D3DC", mp.LIGHT: "AEB8C2"}
LINE_ON_BLACK = {mp.LINE: "4A5560", mp.MUTED: "8A97A3", mp.DARK: "C9D3DC", mp.TEXT: "C9D3DC",
                 mp.LIGHT: "6B7782", "C3CBD2": "6B7782"}
FILL_ON_BLACK = {mp.DARK: "22323F", mp.LINE: "4A5560"}


def lum(hexcol):
    r, g, b = (int(hexcol[k:k + 2], 16) / 255 for k in (0, 2, 4))
    return 0.2126 * r + 0.7152 * g + 0.0722 * b


def box(shape):
    m = re.search(r'<a:off x="(-?\d+)" y="(-?\d+)"/><a:ext cx="(\d+)" cy="(\d+)"/>', shape)
    return tuple(int(v) for v in m.groups()) if m else None


def own_fill(shape):
    """Fill colour of a shape (None if no fill)."""
    sp = re.search(r"<p:spPr>(.*?)</p:spPr>", shape, re.S)
    if not sp:
        return None
    body = re.sub(r"<a:ln\b.*?</a:ln>", "", sp.group(1), flags=re.S)
    m = re.search(r'<a:solidFill><a:srgbClr val="(\w{6})"/></a:solidFill>', body)
    return m.group(1) if m else None


def inside(pt, b):
    x, y = pt
    return b[0] <= x <= b[0] + b[2] and b[1] <= y <= b[1] + b[3]


def recolour(shape, table, where):
    """Swap srgbClr values found in the text runs ('text') or in the outline ('line') of one shape."""
    def sub(m):
        return f'<a:srgbClr val="{table.get(m.group(1), m.group(1))}"/>'
    if where == "text":
        def runs(t):
            return re.sub(r'<a:srgbClr val="(\w{6})"/>', sub, t.group(0))
        return re.sub(r"<a:rPr\b.*?</a:rPr>", runs, shape, flags=re.S)
    def lines(t):
        return re.sub(r'<a:srgbClr val="(\w{6})"/>', sub, t.group(0))
    return re.sub(r"<a:ln\b.*?</a:ln>", lines, shape, flags=re.S)


def restyle_light(s):
    surfaces, out = [], []
    for shape in s.shapes:
        b = box(shape)
        fill = own_fill(shape) if not shape.startswith("<p:pic") else "FFFFFF"
        centre = (b[0] + b[2] / 2, b[1] + b[3] / 2) if b else (0, 0)
        on_surface = any(inside(centre, sb) for sb in surfaces)
        if fill and b:
            surfaces.append(b)            # a card, badge or icon circle: what is drawn on it stays as it is
        if not on_surface and not (fill and lum(fill) > 0.7):
            shape = recolour(shape, TEXT_ON_BLACK, "text")
            shape = recolour(shape, LINE_ON_BLACK, "line")
            if fill in FILL_ON_BLACK and shape.startswith("<p:sp>"):
                shape = shape.replace(f'<a:solidFill><a:srgbClr val="{fill}"/></a:solidFill><a:ln',
                                      f'<a:solidFill><a:srgbClr val="{FILL_ON_BLACK[fill]}"/></a:solidFill><a:ln', 1)
        out.append(shape)
    s.shapes = out


def slide_xml(s):
    """make_pitch's slide XML without its own background (the layout's background shows)."""
    return re.sub(r"<p:bg>.*?</p:bg>", "", s.xml(), count=1, flags=re.S)


def build_deck():
    slides = mp.build()
    for s in slides:
        if s.bg != mp.DARK:
            restyle_light(s)
    return slides


def write(slides):
    src = zipfile.ZipFile(TEMPLATE)
    f = {n: src.read(n) for n in src.namelist()
         if not n.startswith(("ppt/slides/", "ppt/notesSlides/", "[trash]/"))}
    R = mp.REL
    # presentation: our slides instead of the template's one
    pres = f["ppt/presentation.xml"].decode()
    ids = "".join(f'<p:sldId id="{300 + i}" r:id="rId{1000 + i}"/>' for i in range(1, len(slides) + 1))
    pres = re.sub(r"<p:sldIdLst>.*?</p:sldIdLst>", f"<p:sldIdLst>{ids}</p:sldIdLst>", pres, flags=re.S)
    f["ppt/presentation.xml"] = pres.encode()
    prel = f["ppt/_rels/presentation.xml.rels"].decode()
    prel = re.sub(r'<Relationship [^>]*Type="[^"]*/slide" [^>]*/>', "", prel)
    prel = prel.replace("</Relationships>", "".join(
        f'<Relationship Id="rId{1000 + i}" Type="{R}/slide" Target="slides/slide{i}.xml"/>'
        for i in range(1, len(slides) + 1)) + "</Relationships>")
    f["ppt/_rels/presentation.xml.rels"] = prel.encode()
    ct = f["[Content_Types].xml"].decode()
    ct = re.sub(r'<Override PartName="/ppt/(slides|notesSlides)/[^"]*"[^>]*/>', "", ct)
    ct = ct.replace("</Types>", "".join(
        f'<Override PartName="/ppt/slides/slide{i}.xml" ContentType="{mp.CT}.slide+xml"/>'
        f'<Override PartName="/ppt/notesSlides/notesSlide{i}.xml" ContentType="{mp.CT}.notesSlide+xml"/>'
        for i in range(1, len(slides) + 1)) + "</Types>")
    f["[Content_Types].xml"] = ct.encode()
    core = f.get("docProps/core.xml", b"").decode()
    core = re.sub(r"<dc:title>.*?</dc:title>", "<dc:title>TraceCost: competition pitch</dc:title>", core)
    core = re.sub(r"<dc:creator>.*?</dc:creator>", "<dc:creator>Zhao Qianhui</dc:creator>", core)
    core = re.sub(r"<cp:lastModifiedBy>.*?</cp:lastModifiedBy>", "<cp:lastModifiedBy>Zhao Qianhui</cp:lastModifiedBy>", core)
    f["docProps/core.xml"] = core.encode()
    for i, s in enumerate(slides, 1):
        lay = LAYOUT.get(i, TITLE_ONLY)
        f[f"ppt/slides/slide{i}.xml"] = slide_xml(s).encode()
        f[f"ppt/slides/_rels/slide{i}.xml.rels"] = mp.rels(
            [("rId1", f"{R}/slideLayout", f"../slideLayouts/slideLayout{lay}.xml"),
             ("rId2", f"{R}/notesSlide", f"../notesSlides/notesSlide{i}.xml")]
            + [(rid, f"{R}/image", f"../media/s{i}_{rid}{p.suffix}") for rid, p in s.images]).encode()
        for rid, p in s.images:
            f[f"ppt/media/s{i}_{rid}{p.suffix}"] = p.read_bytes()
        f[f"ppt/notesSlides/notesSlide{i}.xml"] = mp.notes_slide(s.notes).encode()
        f[f"ppt/notesSlides/_rels/notesSlide{i}.xml.rels"] = mp.rels(
            [("rId1", f"{R}/notesMaster", "../notesMasters/notesMaster1.xml"),
             ("rId2", f"{R}/slide", f"../slides/slide{i}.xml")]).encode()
    with zipfile.ZipFile(OUT, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", f.pop("[Content_Types].xml"))
        for name, data in f.items():
            z.writestr(name, data)
    return OUT


if __name__ == "__main__":
    print(write(build_deck()))
