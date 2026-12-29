"""The power and area roll-up matches its document and fits the proposed budgets."""

import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import power_area as pa
import evidence  # on the path once power_area is imported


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

    def test_report_for_another_request_is_rejected(self):
        request = pa.load("sta.request.json")
        request["constraints"]["clock_period_ns"] = 9.0
        real = pa.load
        with mock.patch.object(pa, "load",
                               lambda n: request if n == "sta.request.json" else real(n)):
            with self.assertRaises(ValueError):
                pa.digital_mw()


class DigitalCorner(unittest.TestCase):
    def test_maximum_is_chosen_after_voltage_scaling(self):
        # The raw maximum (1v95) is not the largest once all are at 1.98 V.
        report = {"corners": [
            {"corner": "tt_025C_1v80", "estimated_power_mw": 0.8},
            {"corner": "ss_100C_1v60", "estimated_power_mw": 0.7},
            {"corner": "ff_100C_1v95", "estimated_power_mw": 0.9},
        ]}
        with mock.patch.object(pa, "sta_report", lambda: report):
            typ, top, worst = pa.digital_mw()
        self.assertEqual((typ, worst), (0.8, "ss_100C_1v60"))
        self.assertAlmostEqual(top, 0.7 * (1.98 / 1.60) ** 2)


class Evidence(unittest.TestCase):
    def test_only_a_successful_clean_drc_is_accepted(self):
        clean = json.dumps({"status": "clean", "violation_count": 0})
        dirty = json.dumps({"status": "violations", "violation_count": 1})
        self.assertEqual(evidence.clean_drc(0, clean), clean)
        for code, out in ((3, dirty), (0, dirty), (1, clean), (0, ""), (0, "{}")):
            with self.assertRaises(SystemExit):
                evidence.clean_drc(code, out)

    def test_only_a_successful_sta_on_this_request_is_accepted(self):
        request = {"a": 1}
        digest = evidence.request_sha256(request)
        ok = json.dumps({"status": "ok", "provenance": {"request_sha256": digest}})
        self.assertEqual(evidence.matching_sta(0, ok, request), ok)
        for code, out, req in ((1, ok, request), (0, "", request), (0, ok, {"a": 2})):
            with self.assertRaises(SystemExit):
                evidence.matching_sta(code, out, req)

    def test_publish_replaces_the_whole_set(self):
        with tempfile.TemporaryDirectory() as tmp:
            evidence.publish(Path(tmp), {"a": "1", "b": "2"})
            self.assertEqual(sorted(p.name for p in Path(tmp).iterdir()), ["a", "b"])


if __name__ == "__main__":
    unittest.main()
