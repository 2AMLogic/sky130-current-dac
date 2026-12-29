import io
import json
import os
import subprocess
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import PropertyMock, patch

from harness import batch, corners, runner, testbench, toolchain
from harness.pdk import Pdk

BENCH = Path(__file__).resolve().parents[1] / "cascode-smoke"
PINNED_PDK = toolchain.load_pins()["pdk_version"]


class BatchGrid(unittest.TestCase):
    def grid(self, tmp, rows=None, version="47", stamp=PINNED_PDK, local=PINNED_PDK):
        """Run a two-point grid against a stand-in for ``klt sim``."""
        calls = []

        def klt(command, **kwargs):
            self.assertEqual(command[:2], ["klt", "sim"], "no local simulator")
            calls.append(command)
            request = Path(command[2])
            out = Path(command[command.index("-o") + 1])
            units = []
            for i, deck in enumerate(json.loads(request.read_text())["decks"]):
                text = (request.parent / deck["deck"]).read_text()
                self.assertIn('.lib "$PDK_ROOT/sky130A/models" ', text)
                self.assertNotIn(str(tmp), text)
                stdout = out / deck["id"] / "stdout.bin"
                stdout.parent.mkdir(parents=True)
                stdout.write_text("m_id_a = 1.5e-05\n")
                units.append({"id": deck["id"], "status": (rows or ["pass"] * 2)[i],
                              "exit_code": 0, "stdout": f"{deck['id']}/stdout.bin"})
            Path(command[command.index("--report-out") + 1]).write_text(json.dumps(
                {"units": units,
                 "environment": {"engine_version": version, "remote": {
                     "job_id": "j1",
                     "worker_environment": {"pdk": {"stamp_text": stamp}}}}}))
            return subprocess.CompletedProcess(command, 0, "", "")

        pdk = Pdk("sky130", Path(tmp), "sky130A", "test", "models")
        points = [corners.PvtPoint(c, 27, 1.8) for c in corners.resolve_corners(["tt", "ff"])]
        with (patch.object(Pdk, "version", new_callable=PropertyMock, return_value=local),
              patch.dict(os.environ, {"KLT_SIM_BACKEND": "batch"}),
              patch.object(batch.subprocess, "run", side_effect=klt),
              redirect_stdout(io.StringIO())):
            results = runner.run_grid(testbench.load(BENCH), pdk, points, Path(tmp) / "work")
        self.assertEqual(len(calls), 1)
        self.assertEqual(calls[0][calls[0].index("--wait-for-capacity") + 1], "600")
        self.assertIn("--require-pdk-match", calls[0])
        return results

    def test_grid_is_one_portable_job(self):
        with TemporaryDirectory() as tmp:
            results = self.grid(tmp)
        self.assertEqual([r.status for r in results], ["ok", "ok"])
        self.assertEqual(results[0].measurements, {"id_a": 1.5e-05})
        self.assertIn("job j1", results[0].engine)

    def test_unit_klt_rejects_is_not_ok(self):
        with TemporaryDirectory() as tmp:
            results = self.grid(tmp, rows=["pass", "error"])
        self.assertEqual([r.status for r in results], ["ok", "error"])

    def test_other_fleet_pdk_is_refused(self):
        with TemporaryDirectory() as tmp, self.assertRaisesRegex(batch.BatchError, "worker PDK"):
            self.grid(tmp, stamp="other")

    def test_unpinned_pdk_is_not_submitted_even_if_the_worker_matches(self):
        other = "open_pdks different-revision"
        with TemporaryDirectory() as tmp, patch.object(batch.subprocess, "run") as klt:
            pdk = Pdk("sky130", Path(tmp), "sky130A", "test", "models")
            (Path(tmp) / "sky130A").mkdir()
            with (patch.object(Pdk, "version", new_callable=PropertyMock, return_value=other),
                  self.assertRaisesRegex(batch.BatchError, "toolchain drift")):
                batch.submit_decks({"a": "* a\n"}, pdk, Path(tmp))
            klt.assert_not_called()

    def test_old_fleet_simulator_is_refused(self):
        with TemporaryDirectory() as tmp, self.assertRaisesRegex(batch.BatchError, "ngspice"):
            self.grid(tmp, version="45")


if __name__ == "__main__":
    unittest.main()
