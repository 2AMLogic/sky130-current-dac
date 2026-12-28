"""Run: python3 -m unittest discover -s spec"""

import copy
import json
import pathlib
import unittest

import bias_budget

REPORT = json.loads(
    (pathlib.Path(__file__).with_name("bias-check") / "r_high_po.report.json").read_text()
)


class BenchValues(unittest.TestCase):
    def problems(self, edit):
        report = copy.deepcopy(REPORT)
        edit(report)
        return bias_budget.bench_values(report)[1]

    def test_committed_report_is_complete(self):
        self.assertEqual(bias_budget.bench_values(REPORT)[1], [])

    def test_errored_report(self):
        self.assertTrue(self.problems(lambda r: r.update(status="error")))

    def test_errored_corner(self):
        self.assertTrue(self.problems(lambda r: r["corners"][1].update(status="error")))

    def test_missing_corner(self):
        self.assertTrue(self.problems(lambda r: r["corners"].pop(1)))

    def test_duplicated_corner(self):
        self.assertTrue(self.problems(lambda r: r["corners"].append(r["corners"][1])))

    def test_missing_measurement(self):
        self.assertTrue(self.problems(lambda r: r["corners"][1]["measurements"].pop()))


if __name__ == "__main__":
    unittest.main()
