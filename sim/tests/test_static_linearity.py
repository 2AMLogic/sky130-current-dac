"""PDK-free checks of the section 6 scorer, the static deck and their records.

Needs a C compiler (``cc``), which builds the scorer's kernel.
"""

import csv
import gzip
import io
import json
import math
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

HERE = Path(__file__).resolve().parents[1] / "static-linearity"
sys.path.insert(0, str(HERE))

import score  # noqa: E402
import spice  # noqa: E402

KERNEL = score.Kernel()
IDEAL = [float(w) for w in score.WEIGHTS]


def one(elements, z_u=math.inf):
    return KERNEL.score(score.array.array("d", elements), [z_u])[0][0]


def altered(changes):
    out = list(IDEAL)
    for index, delta in changes.items():
        out[index] += delta
    return out


class Scorer(unittest.TestCase):
    def test_ideal_array_is_linear_and_passes(self):
        stats = one(IDEAL)
        self.assertLess(max(map(abs, stats)), 1e-9)
        self.assertEqual(score.draw_fails(stats), (False, False, False))

    def test_identical_cells_at_12_8_mohm_fail_on_inl_only(self):
        stats = one(IDEAL, 12.8e6)
        self.assertAlmostEqual(stats[0], 1.020, places=3)
        self.assertAlmostEqual(stats[3], 1.020, places=3)
        self.assertEqual(score.draw_fails(stats), (True, False, False))

    def test_the_two_outputs_hold_complementary_cells(self):
        # Unary element 0 is in output p from code 16 up, and in output n for
        # selected counts above 1023 - 16.
        sp, sn = one(altered({0: 0.8}))[0:3], one(altered({0: 0.8}))[3:6]
        self.assertGreater(sp[0], 0.7)
        self.assertLess(sn[0], -0.7)
        # INL(k) of n mirrors p: -INL_p(1023 - k) once both endpoints are fitted.
        self.assertAlmostEqual(sn[0], -sp[0], places=6)

    def test_each_output_is_graded(self):
        stats = (0.1, 0.1, -0.1, 0.6, 0.1, -0.1)
        self.assertEqual(score.draw_fails(stats), (True, False, False))
        stats = (0.1, 0.1, -0.1, 0.1, 0.1, -0.6)
        self.assertEqual(score.draw_fails(stats), (False, True, False))

    def test_dnl_failure_without_inl_failure(self):
        # +0.4 then -0.4 LSB on neighbouring binary bits: the 7 -> 8 major step.
        stats = one(altered({63: 0.14, 64: 0.14, 65: 0.14, 66: -0.42}))
        self.assertLessEqual(abs(stats[0]), 0.5)
        self.assertLess(stats[2], -0.5)
        self.assertEqual(score.draw_fails(stats), (False, True, False))

    def test_non_monotonic_step(self):
        stats = one(altered({66: -1.5}))
        self.assertLessEqual(stats[2], -1.0)
        self.assertTrue(score.draw_fails(stats)[2])

    def test_twenty_failures_pass_and_twenty_one_fail(self):
        for bad, expected in ((20, "pass"), (21, "fail")):
            rows = altered({66: -1.5}) * bad + IDEAL * (50 - bad)
            draws = KERNEL.score(score.array.array("d", rows), [math.inf])[0]
            summary = score.summarize(draws)
            self.assertEqual((summary["failures"], summary["verdict"]), (bad, expected))

    def test_raster_order_fails_at_a_fixed_gradient_the_committed_order_passes(self):
        controls = score.controls(KERNEL, 12977.18e6)
        raster = controls["raster_fixed_gradient"]
        self.assertFalse(raster["passes"])
        self.assertAlmostEqual(raster["inl_p_lsb"], -0.7445, places=3)
        self.assertTrue(controls["committed_order_same_gradient"]["passes"])

    def test_draws_have_one_error_per_cell_and_are_reproducible(self):
        self.assertEqual(sum(score.WEIGHTS), 1023)
        self.assertEqual(score.element_noise(2, 5), score.element_noise(2, 5))
        rng = score.random.Random(5)
        z = [rng.gauss(0, 1) for _ in range(1023)]
        self.assertAlmostEqual(score.element_noise(1, 5)[0][1], math.fsum(z[16:32]))


def record(kind):
    found = sorted((HERE / "records").glob(f"*-{kind}-*"))
    if not found:
        raise AssertionError(f"no committed {kind} record")
    return found[-1]


class YieldRecord(unittest.TestCase):
    def test_every_condition_is_present_and_graded_by_its_count(self):
        bundle = record("yield")
        meta = json.loads((bundle / "run.json").read_text())
        for name in ("graded", "sensitivity"):
            text = gzip.decompress((bundle / f"{name}.csv.gz").read_bytes()).decode()
            rows = list(csv.DictReader(io.StringIO(text)))
            keys = {(r["process"], r["temp_c"], r["supply_v"], r["theta_deg"],
                     r["quadratic_sign"]) for r in rows}
            self.assertEqual((len(rows), len(keys)), (720, 720))
            for r in rows:
                self.assertEqual(r["verdict"], score.verdict(int(r["failures"])))
            self.assertEqual(score.overall(
                [{**r, "failures": int(r["failures"])} for r in rows])["qualifies"],
                meta[name]["qualifies"])

    def test_one_condition_reproduces_from_the_recorded_seed(self):
        bundle = record("yield")
        meta = json.loads((bundle / "run.json").read_text())
        text = gzip.decompress((bundle / "graded.csv.gz").read_bytes()).decode()
        worst = meta["graded"]["worst_condition"]
        data = score.inputs()
        point = [p for p in data["z_u"]
                 if (p["process"], p["temp_c"], f"{p['supply_v']:.2f}")
                 == (worst["process"], worst["temp_c"], worst["supply_v"])]
        noise = score.element_noise(meta["samples_per_condition"], meta["seed"])
        self.assertEqual(score.draws_digest(noise), meta["draws_sha256"])
        (row,) = score.campaign(KERNEL, noise, point, data["graded_sigma"],
                                score.committed_order(), (worst["theta_deg"],),
                                (int(worst["quadratic_sign"]),))
        self.assertIn(score.csv_text([row]).splitlines()[1], text.splitlines())


class Gradient(unittest.TestCase):
    def test_each_component_spans_its_figure_at_every_direction(self):
        order = score.committed_order()
        for theta in score.THETAS:
            for sign in score.SIGNS:
                for linear, quadratic in ((score.GRAD_LINEAR, 0.0),
                                          (0.0, score.GRAD_QUADRATIC)):
                    unary = score.gradient(order, theta, sign, linear, quadratic)[:63]
                    self.assertAlmostEqual(max(unary) - min(unary), linear + quadratic,
                                           places=12)


class InvalidInputs(unittest.TestCase):
    def test_scorer_rejects_what_it_cannot_grade(self):
        for bad in (math.nan, math.inf):
            with self.assertRaises(ValueError):
                one(altered({5: bad}))
        for z_u in (math.nan, 0.0, -1e6, -math.inf):
            with self.assertRaises(ValueError):
                one(IDEAL, z_u)
        with self.assertRaises(ValueError):  # zero endpoint span
            one([0.0] * score.ELEMS)
        with self.assertRaises(ValueError):  # negative endpoint span
            one([-w for w in IDEAL])

    def test_static_analysis_rejects_a_bad_measurement(self):
        bundle = record("spice")
        logs, data = spice.read_logs(bundle), score.inputs()
        for name, value in (("ip_c0511", "nan"), ("in_c0000", "inf"),
                            ("alla_0007", "nan"), ("allb_0007", "0"),
                            ("ip_c1023", "0")):
            text, count = spice.re.subn(rf"(?m)^{name} = \S+", f"{name} = {value}",
                                        logs["fs_1620"])
            self.assertEqual(count, 1)
            with self.subTest(name=name), self.assertRaises(SystemExit):
                spice.analyse({**logs, "fs_1620": text}, data)


class StaticDeck(unittest.TestCase):
    def test_every_cell_is_its_own_four_instances(self):
        deck = spice.deck("fs_mm", 1.62)
        cells = [l for l in deck.splitlines() if l.startswith(("Xs0", "Xs1", "Xc0", "Xc1",
                                                               "Xw0", "Xw1", "Xz0", "Xz1"))]
        self.assertEqual(len(cells), 4 * 1023)
        self.assertNotIn(" m=", deck)
        self.assertNotIn(" mult=", deck)

    def test_switching_selects_as_many_cells_as_the_code(self):
        sizes = dict(spice.signals())
        for code in spice.CODE_LIST:
            self.assertEqual(sum(sizes[s] for s in spice.on_signals(code)), code)

    def test_control_arm_differs_only_in_the_section(self):
        units = spice.units()
        pairs = list(zip(units["fs_mm_1620"].splitlines()[1:], units["fs_1620"].splitlines()[1:]))
        changed = [(a, b) for a, b in pairs if a != b]
        self.assertEqual(len(changed), 1)
        self.assertIn(".lib", changed[0][0])


class StaticRecord(unittest.TestCase):
    def test_table_and_verdict_recompute_from_the_logs(self):
        with patch.object(spice, "deck", side_effect=AssertionError("replay rendered a deck")):
            self.assertEqual(spice.check(record("spice")), 0)


if __name__ == "__main__":
    unittest.main()
