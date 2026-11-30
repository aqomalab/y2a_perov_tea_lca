"""Turn a PDF into text, one string per PDF page, using macOS PDFKit.

The quote gate (gates.py) needs the paper's text to check that every quote the
agent copied is really in the paper. Python's standard library cannot read PDFs,
and we may not add packages without Havid (CLAUDE.md 1.4.7), so this file calls a
small Swift program (pdf_to_text.swift) that uses the PDF reader built into macOS.
If Havid later adds a Python PDF package (for example pypdf), only this file changes.

Usage (from the repo folder):
    python3 -I pilot/tools/pdftext.py pilot/fulltext/chang2017a.pdf
This writes pilot/fulltext/chang2017a.pages.json:
    {"source_pdf": "chang2017a.pdf", "page_count": n, "pages": ["page 1 text", ...]}
Page numbers in this project always mean the PDF page (1 = first page of the file),
not the journal page number printed on the paper.
"""
import json
import subprocess
import sys
from pathlib import Path

TOOLS = Path(__file__).resolve().parent
SWIFT_SRC = TOOLS / "pdf_to_text.swift"
BIN = TOOLS / "bin" / "pdf_to_text"  # compiled helper, not committed (see .gitignore)


def build_helper():
    """Compile the Swift helper (about 2 seconds). Rebuild only if the source changed."""
    if BIN.exists() and BIN.stat().st_mtime >= SWIFT_SRC.stat().st_mtime:
        return
    BIN.parent.mkdir(exist_ok=True)
    subprocess.run(["swiftc", "-O", str(SWIFT_SRC), "-o", str(BIN)], check=True)


def extract_pages(pdf_path):
    """Return a list of page texts: item 0 is PDF page 1."""
    build_helper()
    result = subprocess.run([str(BIN), str(pdf_path)], check=True, capture_output=True)
    return json.loads(result.stdout)["pages"]


def pages_file(pdf_path):
    """Where the page texts of a PDF are saved: same folder, .pages.json."""
    return Path(pdf_path).with_suffix(".pages.json")


def save_pages(pdf_path):
    pages = extract_pages(pdf_path)
    out = pages_file(pdf_path)
    record = {"source_pdf": Path(pdf_path).name, "page_count": len(pages), "pages": pages}
    out.write_text(json.dumps(record, ensure_ascii=False, indent=1), encoding="utf-8")
    return out


def load_pages(pdf_path):
    """Read the saved page texts, making them first if they do not exist yet."""
    out = pages_file(pdf_path)
    if not out.exists():
        save_pages(pdf_path)
    return json.loads(out.read_text(encoding="utf-8"))["pages"]


if __name__ == "__main__":
    if len(sys.argv) < 2:
        sys.exit("usage: python3 -I pilot/tools/pdftext.py <file.pdf> [more.pdf ...]")
    for pdf in sys.argv[1:]:
        out = save_pages(pdf)
        print(f"{pdf}: {len(load_pages(pdf))} pages -> {out}")
