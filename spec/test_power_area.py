"""The power and area roll-up matches its document and fits the proposed budgets."""

import unittest

import power_area as pa


class PowerArea(unittest.TestCase):
    def test_document_is_current(self):
        self.assertEqual(pa.rendered(), pa.DOC.read_text())

    def test_rollups_inside_budgets(self):
        self.assertLessEqual(sum(t["max"] for t in pa.power_terms()), pa.POWER_BUDGET_MW)
        blocks = sum(b[2] for b in pa.area_terms())
        self.assertLessEqual(blocks * pa.ROUTING_FACTOR / 1e6, pa.AREA_BUDGET_MM2)

    def test_array_was_drawn_at_the_current_cell(self):
        # A resized source device (issue #18) must not leave a stale rectangle.
        array = pa.load("array.json")
        self.assertEqual((array["w_um"], array["l_um"]), pa.gen.CANDIDATES["n18"]["src"])

    def test_spec_rows_carry_the_proposed_budgets(self):
        spec = (pa.HERE / "target-spec.md").read_text()
        self.assertIn(f"≤ {pa.POWER_BUDGET_MW:g} maximum", spec)
        self.assertIn(f"≤ {pa.AREA_BUDGET_MM2:g}", spec)


if __name__ == "__main__":
    unittest.main()
