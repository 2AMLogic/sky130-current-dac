import csv
import io
import shutil
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from harness import mismatch, testbench
from harness.pdk import Pdk
from harness.runner import PointResult


class InstanceMismatch(unittest.TestCase):
    def test_record_pairs_seeds_and_replays_first_draw(self):
        """Exercise record generation with a deterministic simulator stand-in."""
        def simulate(tb, pdk, point, workdir, **kwargs):
            self.assertTrue(tb.frozen_netlist.is_file())
            seed = int(tb.options[-1].removeprefix("seed="))
            current = 1.0 if point.corner.name == "tt" else 1 + seed / 100
            return PointResult(point, "ok", {k: current for k in tb.measure})

        with TemporaryDirectory() as tmp:
            bench = Path(tmp) / "sim" / "instance-mismatch"
            source = Path(__file__).resolve().parents[1] / bench.name / "testbench"
            shutil.copytree(source, bench / "testbench")
            tb = testbench.load(bench)
            pdk = Pdk("sky130", Path(tmp), "sky130A", "test", "models")
            scratch = bench / "_build"
            scratch.mkdir()
            with (patch.object(mismatch, "run_point", side_effect=simulate) as sim,
                  redirect_stdout(io.StringIO())):
                for _ in range(2):
                    mismatch.run(tb, pdk, "ngspice-47", scratch, 19, 3, 2, record=True)
            self.assertEqual(sim.call_count, 2 * (3 * 2 + 1))
            records = list((bench / "records").glob("*.md"))
            self.assertEqual(len(records), 2)
            for record in records:
                bundle = bench / "corners" / record.stem
                self.assertFalse((bundle / "INCOMPLETE").exists())
                with (bundle / "currents.csv").open() as f:
                    rows = list(csv.DictReader(f))
                self.assertEqual([(int(r["seed"]), r["corner"]) for r in rows],
                                 [(s, c) for s in (19, 20, 21) for c in ("tt_mm", "tt")])
                self.assertEqual([float(r["single"]) for r in rows],
                                 [1.19, 1.0, 1.2, 1.0, 1.21, 1.0])

    def test_control_must_be_exactly_constant_and_mismatch_must_move(self):
        for mismatch_arm, control, error in (
            ((1, 1.01), (1, 1.0000000001), "control has nonzero spread"),
            ((1, 1), (1, 1), "mismatch produced zero spread"),
        ):
            rows = [{"corner": corner, "single": value}
                    for corner, values in (("tt_mm", mismatch_arm), ("tt", control))
                    for value in values]
            with self.subTest(error=error), self.assertRaisesRegex(ValueError, error):
                mismatch.summary(rows, ["single"])
