"""Tests for run_pipeline.py: the parts that do not call the model (agent code (Claude), 2026-12-10)."""
import csv
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import run_pipeline as rp  # noqa: E402


class RunPipelineTest(unittest.TestCase):
    def test_extract_columns_match_the_gates(self):
        """The CSV the runner writes has the columns gates.py and the check page read."""
        self.assertEqual(rp.EXTRACT_COLUMNS[:3], ["study_id", "doi", "field"])
        for c in ("quote", "pdf_page", "evidence", "check_status", "unit"):
            self.assertIn(c, rp.EXTRACT_COLUMNS)
        self.assertEqual(rp.EXTRACT_SCHEMA["properties"]["rows"]["items"]["required"], rp.EXTRACT_COLUMNS)

    def test_csv_writes_every_column_and_blanks_none(self):
        rows = [{"study_id": "a", "field": "efficiency", "value": 18.5, "pdf_page": 3, "note": None, "extra": "x"}]
        with tempfile.TemporaryDirectory() as d:
            path = Path(d) / "a_v3.csv"
            rp.write_extract_csv(path, rows)
            with open(path, newline="", encoding="utf-8") as f:
                got = list(csv.DictReader(f))
        self.assertEqual(list(got[0].keys()), rp.EXTRACT_COLUMNS)   # extra keys dropped, all columns present
        self.assertEqual((got[0]["value"], got[0]["pdf_page"], got[0]["note"]), ("18.5", "3", ""))

    def test_prompts_name_the_frozen_prompt_and_only_this_paper(self):
        paper = {"doi": "10.1/x", "fulltext_file": "fulltext/R0219.pdf"}
        ft = rp.fulltext_prompt("chen2019a", paper)
        self.assertIn("pilot/agent/prompt_fulltext_v1.md", ft)
        self.assertIn("pilot/fulltext/R0219.pages.json", ft)
        self.assertIn("record_id R0219", ft)
        ex = rp.extract_prompt("chen2019a", paper, "v3")
        self.assertIn("pilot/agent/prompt_extract_v3.md", ex)
        self.assertIn("structured output", ex)

    def test_si_pages_come_after_the_main_text(self):
        papers = rp.read_papers()
        if "chen2019a" not in papers or not (rp.PILOT / "fulltext" / "R0219_SI.pages.json").exists():
            self.skipTest("full text of chen2019a not on this computer (full texts are not in git)")
        _, line = rp.files_line(papers["chen2019a"])
        self.assertIn("R0219_SI.pages.json", line)
        self.assertIn("PDF page 7 + k", line)


class StackStepTest(unittest.TestCase):
    """Device-stack rows for the layer-swap cost (added 2026-12-11)."""

    def test_prompt_file_per_kind(self):
        self.assertEqual(rp.prompt_file("v3").name, "prompt_extract_v3.md")
        self.assertEqual(rp.prompt_file("stack_v1").name, "prompt_stack_v1.md")

    def test_stack_prompt_names_the_stack_rules(self):
        ex = rp.extract_prompt("chen2019a", {"doi": "10.1/x", "fulltext_file": "fulltext/R0219.pdf"}, "stack_v1")
        self.assertIn("prompt_stack_v1.md", ex)
        self.assertIn("stack_fields.csv", ex)
        self.assertNotIn("full-text agent included", ex)

    def test_role_gate(self):
        sys.path.insert(0, str(rp.TOOLS))
        import stack_gates as sg
        rows = [{"field": "layer_material", "case": "3. ETL"},
                {"field": "layer_thickness", "case": "3. ETL"},
                {"field": "layer_thickness", "case": "4. perovskite"},          # no material row for it
                {"field": "layer_material", "case": "3. ETL (alternative: PCBM)"},
                {"field": "layer_material", "case": "electron layer"},          # not the agreed form
                {"field": "layer_cost_statement", "case": "all"},
                {"field": "device_efficiency", "case": "champion cell"}]
        got = [r for r, _ in sg.role_gate(rows)]
        self.assertEqual(got, ["pass", "pass", "fail", "pass", "fail", "skip", "skip"])


if __name__ == "__main__":
    unittest.main()
