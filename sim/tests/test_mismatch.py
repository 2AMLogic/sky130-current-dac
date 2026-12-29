import csv
import io
import math
import os
import shutil
import statistics
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

from harness import cli, mismatch, testbench
from harness.pdk import Pdk
from harness.runner import PointResult


class InstanceMismatch(unittest.TestCase):
    def setUp(self):
        local = patch.dict(os.environ, {"KLT_SIM_BACKEND": ""})
        local.start()
        self.addCleanup(local.stop)

    def test_recorded_instance_comparison(self):
        """Recompute multiplicity and relative spread from the archived currents."""
        experiment = Path(__file__).resolve().parents[1] / "instance-mismatch"
        record_id = "20261229-005958-0db1faf"
        with (experiment / "corners" / record_id / "currents.csv").open() as f:
            rows = list(csv.DictReader(f))
        self.assertEqual([(int(r["seed"]), r["corner"]) for r in rows],
                         [(s, c) for s in range(1, 257) for c in ("tt_mm", "tt")])
        mm = [r for r in rows if r["corner"] == "tt_mm"]
        control = [r for r in rows if r["corner"] == "tt"]
        single = [float(r["single"]) for r in mm]
        mean_single = statistics.mean(single)
        cv_single = statistics.stdev(single) / mean_single
        self.assertGreater(cv_single, 0)
        for name, current_factor, cv_factor in (
            ("single", 1, 1), ("separate", 40, 1 / math.sqrt(40)),
            ("m40", 40, 1), ("mult40", 1, 1 / math.sqrt(40)),
        ):
            with self.subTest(branch=name):
                self.assertEqual(statistics.stdev(float(r[name]) for r in control), 0)
                currents = [float(r[name]) for r in mm]
                mean = statistics.mean(currents)
                self.assertAlmostEqual(mean / mean_single, current_factor,
                                       delta=0.01 * current_factor)
                self.assertAlmostEqual(statistics.stdev(currents) / mean / cv_single,
                                       cv_factor, delta=0.30 * cv_factor)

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

    def test_record_honors_local_evidence_policy(self):
        def simulate(tb, pdk, point, workdir, **kwargs):
            seed = int(tb.options[-1].removeprefix("seed="))
            current = 1.0 if point.corner.name == "tt" else 1 + seed / 100
            return PointResult(point, "ok", {k: current for k in tb.measure})

        with TemporaryDirectory() as tmp:
            bench = Path(tmp) / "sim" / "instance-mismatch"
            source = Path(__file__).resolve().parents[1] / bench.name / "testbench"
            shutil.copytree(source, bench / "testbench")
            pdk = Pdk("sky130", Path(tmp), "sky130A", "test", "models")
            with (patch.object(mismatch, "run_point", side_effect=simulate),
                  redirect_stdout(io.StringIO())):
                mismatch.run(testbench.load(bench), pdk, "ngspice-47", bench / "_build",
                             1, 2, 1, record=True, raw_evidence="local")
            (record,) = (bench / "records").glob("*.md")
            text = record.read_text()
            self.assertIn("local only", text)
            self.assertNotIn("](../corners/", text)

    def test_bad_evidence_policy_refused_before_reserving(self):
        with TemporaryDirectory() as tmp:
            (Path(tmp) / "evidence.json").write_text('{"raw_evidence": "typo"}')
            with (patch.object(cli, "SIM_DIR", Path(tmp)),
                  patch.object(cli, "_resolve_pdk"),
                  patch.object(cli, "_toolchain_preflight", return_value=("ngspice-47", {})),
                  patch.object(mismatch, "run") as run,
                  redirect_stderr(io.StringIO()) as diagnostic):
                self.assertEqual(cli.main(["mismatch", "--draws", "2", "--record"]), 1)
            self.assertIn("raw_evidence", diagnostic.getvalue())
            run.assert_not_called()
            self.assertEqual([p.name for p in Path(tmp).iterdir()], ["evidence.json"])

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
