"""Tests for pilot/tools/gates.py.

Run from the repo folder:
    python3 -I -m unittest discover -s pilot/tests -v
(pytest is not installed in this repo yet; these unittest tests also run under pytest later.)
They use small made-up rows and page texts, so they need no internet and no PDF.
"""
import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import gates  # noqa: E402

FIELDS = {
    "module_cost": {"field": "module_cost", "kind": "number", "allowed_values": ""},
    "production_volume": {"field": "production_volume", "kind": "number", "allowed_values": ""},
    "tco": {"field": "tco", "kind": "category", "allowed_values": "ITO|FTO|other|none|not stated"},
    "cost_items_included": {"field": "cost_items_included", "kind": "list",
                            "allowed_values": "materials|utilities|labour|depreciation|overhead|margin|other"},
}
UNITS = {"module_cost": {"USD/m2": (1.0, 2000.0), "USD/W": (0.01, 10.0)},
         "production_volume": {"m2/yr": (1.0, 1e9)}}
DOI = "10.1002/pip.2871"
DOI_INFO = {DOI: {"found": True}}

# Five fake PDF pages. Page 2 has a superscript, a ligature-free sentence and a word broken
# over a line end; page 4 has a ligature and a sentence that runs onto page 5.
PAGES = [
    "Cover sheet of the repository.",
    "A process sequence is estimated to cost US$107/m² (uncertainty range US$ 87 to 140 /m²), com-\n"
    "parable to silicon.",
    "Table 5 Factory Assumptions\nFactory Throughput (m2/year) 830,000 Relatively small",
    "The ﬁrst sentence ends on this page and continues",
    "on the next page as one quote.",
]


def row(**changes):
    base = {"study_id": "chang2017a", "doi": DOI, "field": "module_cost", "case": "Seq C",
            "value": "107", "value_low": "87", "value_high": "140", "unit_printed": "US$/m2",
            "unit": "USD/m2", "pdf_page": "2", "source_loc": "Abstract",
            "quote": "is estimated to cost US$107/m2 (uncertainty range US$ 87 to 140 /m2), comparable",
            "evidence": "quoted", "value_type": "agent_extracted", "extractor": "test",
            "check_status": "agent_only", "note": ""}
    base.update(changes)
    return base


def category_row(**changes):
    base = row(field="tco", value="FTO", value_low="", value_high="", unit="", unit_printed="")
    base.update(changes)
    return base


def check(r, pages=PAGES, doi_info=DOI_INFO, expected=DOI):
    return gates.check_row(r, FIELDS, UNITS, pages, doi_info, expected)


class TextHelperTests(unittest.TestCase):
    def test_compact_ignores_spaces_hyphens_case_ligatures_superscripts(self):
        self.assertEqual(gates.compact("The ﬁrst  com-\nparable m²"),
                         gates.compact("the first comparable m2"))

    def test_numbers_in_text(self):
        self.assertEqual(gates.numbers_in("830,000 at 12% and 0.70"), [830000.0, 12.0, 0.70])
        self.assertTrue(gates.number_in_text("830000", "Throughput 830,000 m2"))
        self.assertFalse(gates.number_in_text("83000", "Throughput 830,000 m2"))

    def test_clean_doi(self):
        self.assertEqual(gates.clean_doi("https://doi.org/10.1002/PIP.2871"), "10.1002/pip.2871")


class QuoteGateTests(unittest.TestCase):
    def test_good_row_passes_all_gates(self):
        res = check(row())
        self.assertEqual((res["gate_doi"], res["gate_quote"], res["gate_unit"]), ("pass", "pass", "pass"))
        self.assertEqual(res["check_status"], "agent_only")

    def test_quote_on_wrong_page_fails(self):
        res = check(row(pdf_page="3"))
        self.assertEqual(res["gate_quote"], "fail")
        self.assertIn("PDF page 2", res["gate_notes"])
        self.assertEqual(res["check_status"], "needs_human_check")

    def test_paraphrased_quote_fails(self):
        res = check(row(quote="the sequence costs about US$107 per square metre"))
        self.assertEqual(res["gate_quote"], "fail")
        self.assertIn("not found", res["gate_notes"])

    def test_value_missing_from_quote_fails(self):
        res = check(row(value="108"))
        self.assertEqual(res["gate_quote"], "fail")
        self.assertIn("value 108", res["gate_notes"])

    def test_thousands_separator_in_quote(self):
        res = check(row(field="production_volume", value="830000", value_low="", value_high="",
                        unit="m2/yr", pdf_page="3", source_loc="Table 5",
                        quote="Factory Throughput (m2/year) 830,000 Relatively small"))
        self.assertEqual((res["gate_quote"], res["gate_unit"]), ("pass", "pass"))

    def test_quote_running_onto_next_page_passes(self):
        res = check(category_row(pdf_page="4",
                                 quote="The first sentence ends on this page and continues on the next page"))
        self.assertEqual(res["gate_quote"], "pass")

    def test_ellipsis_and_short_quotes_fail(self):
        self.assertEqual(check(row(quote="estimated to cost ... 140 /m2"))["gate_quote"], "fail")
        self.assertEqual(check(row(quote="US$107/m2"))["gate_quote"], "fail")

    def test_no_full_text_fails(self):
        res = check(row(), pages=None)
        self.assertEqual(res["gate_quote"], "fail")


class UnitGateTests(unittest.TestCase):
    def test_unit_not_on_list_fails(self):
        self.assertEqual(check(row(unit="USD/cm2"))["gate_unit"], "fail")

    def test_value_outside_plausible_range_fails(self):
        res = check(row(value="5000", value_low="", value_high=""))
        self.assertEqual(res["gate_unit"], "fail")
        self.assertIn("plausible range", res["gate_notes"])

    def test_range_must_contain_value(self):
        self.assertEqual(check(row(value_low="120"))["gate_unit"], "fail")

    def test_category_not_on_list_fails(self):
        self.assertEqual(check(category_row(value="AZO"))["gate_unit"], "fail")

    def test_list_values_pass_but_inferred_goes_to_human(self):
        res = check(category_row(field="cost_items_included", value="materials; labour", evidence="inferred"))
        self.assertEqual(res["gate_unit"], "pass")
        self.assertEqual(res["check_status"], "needs_human_check")


class EvidenceAndStatusTests(unittest.TestCase):
    def test_not_reported_row_skips_quote_and_unit(self):
        res = check(row(evidence="not_reported", value="", value_low="", value_high="",
                        quote="", pdf_page="", source_loc=""))
        self.assertEqual((res["gate_quote"], res["gate_unit"]), ("skip", "skip"))
        self.assertEqual(res["check_status"], "agent_only")

    def test_not_reported_row_with_a_value_fails(self):
        res = check(row(evidence="not_reported", quote="", value_low="", value_high=""))
        self.assertEqual(res["gate_unit"], "fail")

    def test_figure_label_goes_to_human_even_if_caption_found(self):
        res = check(row(evidence="figure_label", value="330", value_low="", value_high="", pdf_page="3",
                        quote="Factory Throughput (m2/year) 830,000 Relatively small"))
        self.assertEqual(res["gate_quote"], "pass")
        self.assertEqual(res["check_status"], "needs_human_check")

    def test_unknown_evidence_type_fails(self):
        self.assertEqual(check(row(evidence="guessed"))["gate_quote"], "fail")

    def test_doi_not_found_or_different_fails(self):
        self.assertEqual(check(row(), doi_info={})["gate_doi"], "fail")
        self.assertEqual(check(row(), expected="10.1039/c7ee00757d")["gate_doi"], "fail")

    def test_agent_self_flag_is_kept(self):
        self.assertEqual(check(row(check_status="needs_human_check"))["check_status"], "needs_human_check")


class MeaningGateTest(unittest.TestCase):
    """Gate 4 (2026-12-10): module_cost rows whose words show a price, a materials subtotal or a unit with no basis."""

    def test_plain_module_cost_passes(self):
        out = check(row())
        self.assertEqual((out["gate_meaning"], out["check_status"]), ("pass", "agent_only"))

    def test_msp_is_flagged_without_agent_flag(self):
        r = {"field": "module_cost", "evidence": "quoted", "value": "0.21", "unit": "USD/W",
             "quote": "the calculated MSP of Module A is 21.07 cents per W", "case": "Module A", "source_loc": "p. 7"}
        self.assertTrue(gates.meaning_problems(r))
        r["quote"] = "the minimum sustainable selling price is 0.32 USD/Wp"
        self.assertTrue(gates.meaning_problems(r))

    def test_materials_subtotal_is_flagged(self):
        r = {"field": "module_cost", "evidence": "quoted", "value": "24.8", "unit": "USD/m2",
             "quote": "the total material cost of the module is $24.8 /m2", "case": "Table 1", "source_loc": "p. 8"}
        self.assertTrue(gates.meaning_problems(r))

    def test_unit_without_basis_or_per_energy_is_flagged(self):
        r = {"field": "module_cost", "evidence": "quoted", "value": "18", "unit": "$",
             "quote": "the cost is 18 $ per unit area of device", "case": "S2", "source_loc": "p. 9"}
        self.assertTrue(any("no basis" in p for p in gates.meaning_problems(r)))
        r["unit"] = "EUR/kWh"
        self.assertTrue(any("energy" in p for p in gates.meaning_problems(r)))

    def test_only_module_cost_rows_with_a_value(self):
        self.assertIsNone(gates.meaning_problems({"field": "efficiency", "value": "20", "quote": "MSP"}))
        self.assertIsNone(gates.meaning_problems({"field": "module_cost", "evidence": "not_reported", "value": ""}))

    def test_same_number_called_msp_elsewhere_is_flagged(self):
        r = {"field": "module_cost", "evidence": "quoted", "value": "0.21", "unit": "USD/W",
             "quote": "The average production cost for Module A is US$ 0.21 per W", "case": "Module A",
             "source_loc": "p. 7"}
        pages = ["are expected to offer minimum sustainable prices (MSPs) of $ 0.21 W-1", "no price here 0.21"]
        self.assertTrue(any("page(s) 1" in p for p in gates.meaning_problems(r, pages)))
        self.assertEqual(gates.meaning_problems(r, ["the production cost is 0.21 per W", "0.215 MSP"]), [])
        song = ["We calculate the direct manufacturing cost ($0.21 per m2) and the minimum sustainable price (MSP)"]
        self.assertEqual(gates.meaning_problems(r, song), [])

    def test_label_nearest_the_number_decides(self):
        r = {"field": "module_cost", "evidence": "quoted", "value": "57.2", "unit": "USD/m2", "case": "base",
             "source_loc": "p. 6",
             "quote": "material costs are 60 % of the total; the module manufacturing cost is 57.2 USD/m2"}
        self.assertEqual(gates.meaning_problems(r), [])
        r["quote"] = "the module manufacturing cost is high; the material cost is 57.2 USD/m2"
        self.assertTrue(any("materials" in p for p in gates.meaning_problems(r)))

    def test_table_with_cost_and_msp_columns_is_not_a_pure_price_context(self):
        r = {"field": "module_cost", "evidence": "quoted", "value": "0.326", "unit": "USD/Wp", "case": "A 2T",
             "source_loc": "Table 3", "quote": "A 0.326 0.338 0.411 0.426"}
        table = ["Manufacturing cost MSP Cell design 2T($/Wp) 4T($/Wp) 2T($/Wp) 4T($/Wp) A 0.326 0.338 0.411"]
        self.assertEqual(gates.meaning_problems(r, table), [])

    def test_agent_note_is_not_read(self):
        r = {"field": "module_cost", "evidence": "quoted", "value": "36.6", "unit": "USD/m2",
             "quote": "the module manufacturing cost is $36.60/m2", "case": "9-step", "source_loc": "p. 5",
             "note": "this might be an MSP or a materials cost"}
        self.assertEqual(gates.meaning_problems(r), [])


if __name__ == "__main__":
    unittest.main()
