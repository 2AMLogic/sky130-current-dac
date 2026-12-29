"""Run from sim/ with python3 -m unittest discover -s tests."""

import io
import itertools
import json
import unittest
from contextlib import redirect_stderr
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from harness import cli, corners, report, runner, testbench, toolchain
from harness.pdk import Pdk

SIM = Path(__file__).resolve().parents[1]
SMOKE = SIM / "cascode-smoke"
PIN = "open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7"


class Bringup(unittest.TestCase):
    def test_model_and_toolchain_pins(self):
        config = json.loads((SIM / "pdk.json").read_text())
        self.assertEqual(config["default_variant"], "sky130A")
        self.assertEqual(config["model_lib"], "libs.tech/combined/sky130.lib.spice")
        pins = toolchain.load_pins(SIM)
        self.assertEqual(pins["pdk_version"], PIN)
        self.assertEqual(toolchain.check(PIN, "ngspice-47", "3.11", pins), [])

    def test_wrong_pdk_refused_before_ngspice(self):
        with TemporaryDirectory() as path:
            pdk = Pdk("sky130", Path(path), "sky130A", "test", "models")
            (pdk.path / "SOURCES").write_text("open_pdks different-revision\n")
            with (patch.object(cli, "_resolve_pdk", return_value=pdk),
                  patch.object(cli, "ngspice_version") as version,
                  patch.object(cli, "run_grid") as grid,
                  redirect_stderr(io.StringIO()) as diagnostic):
                for args in (["run", str(SMOKE), "--no-write"],
                             ["selftest", str(SMOKE)], ["mismatch"]):
                    self.assertEqual(cli.main(args), 3)
                self.assertIn("different-revision", diagnostic.getvalue())
                version.assert_not_called()
                grid.assert_not_called()

    def test_mismatch_mode_is_not_another_process(self):
        """Enabling mismatch alone satisfies neither coverage nor the self-test."""
        tb = testbench.load(SMOKE)
        for name in ("tt", "ff", "ss", "fs", "sf"):
            variant = f"{name}_mm"
            other = "ff" if name != "ff" else "ss"
            with self.subTest(corner=variant):
                points = corners.build_grid(
                    corners.resolve_corners([name, variant, other]), tb.temperatures_c,
                    corners.supply_points(tb.nominal_supply_v, tb.supply_tolerance),
                )
                matrix = report.matrix_conformance(tb, points)
                self.assertFalse(matrix["full"])
                self.assertIn("only 2 corner(s)", "; ".join(matrix["missing"]))

                # A draw moves the current, but not along the process axis.
                results = [
                    runner.PointResult(p, "ok", {"id_a": 2.0 if p.corner.mismatch_of else 1.0})
                    for p in points if p.corner.name != other
                ]
                axis = report.axis_sensitivity(results, ["id_a"])["id_a"]["process"]
                self.assertEqual(axis["levels"], 1)
                self.assertIsNone(axis["max_pct"])

                with (patch.object(cli, "_resolve_pdk") as resolve,
                      redirect_stderr(io.StringIO()) as diagnostic):
                    self.assertEqual(cli.main(
                        ["selftest", str(SMOKE), "--corners", f"{name},{variant}"]), 2)
                self.assertIn("mismatch variants do not count", diagnostic.getvalue())
                resolve.assert_not_called()

    def test_full_matrix_composes(self):
        tb = testbench.load(SMOKE)
        config = json.loads((SIM / "pdk.json").read_text())
        pdk = Pdk("sky130", Path("/unused"), "sky130A", "test", config["model_lib"])
        points = corners.build_grid(
            corners.resolve_corners(tb.corners), tb.temperatures_c,
            corners.supply_points(tb.nominal_supply_v, tb.supply_tolerance),
        )
        expected = set(itertools.product(
            ("tt", "ff", "ss", "fs", "sf"), (-40, 27, 125), (1.62, 1.8, 1.98),
        ))
        self.assertEqual(len(points), 45)
        self.assertEqual({(p.corner.name, p.temp_c, p.vdd) for p in points}, expected)
        self.assertEqual(len({p.corner_id for p in points}), 45)
        for point in points:
            deck = runner.compose_deck(tb, pdk, point).splitlines()
            self.assertIn(f'.lib "{pdk.model_lib}" {point.corner.name}', deck)
            self.assertIn(f".temp {point.temp_c}", deck)
            self.assertIn(f".param vdd_val={point.vdd}", deck)
