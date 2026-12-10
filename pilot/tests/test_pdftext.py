"""Tests for load_pages_with_si in pilot/tools/pdftext.py (SI pages come after the main text)."""
import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import pdftext  # noqa: E402


def save(path, pages):
    path.write_text(json.dumps({"source_pdf": path.name, "page_count": len(pages), "pages": pages}),
                    encoding="utf-8")


class LoadPagesWithSITest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)
        self.pdf = self.dir / "R9999.pdf"          # the PDF itself is not needed: the text is saved
        save(self.dir / "R9999.pages.json", ["main 1", "main 2"])

    def tearDown(self):
        self.tmp.cleanup()

    def test_without_si_same_as_load_pages(self):
        self.assertEqual(pdftext.load_pages_with_si(self.pdf), pdftext.load_pages(self.pdf))

    def test_si_pages_follow_the_main_text(self):
        save(self.dir / "R9999_SI.pages.json", ["SI 1", "SI 2", "SI 3"])
        pages = pdftext.load_pages_with_si(self.pdf)
        self.assertEqual(pages, ["main 1", "main 2", "SI 1", "SI 2", "SI 3"])
        self.assertEqual(pages[3 - 1], "SI 1")     # SI page 1 is page n + 1 = 3

    def test_si_file_name(self):
        self.assertEqual(pdftext.si_pages_file(Path("pilot/fulltext/R0130.pdf")).name, "R0130_SI.pages.json")


if __name__ == "__main__":
    unittest.main()
