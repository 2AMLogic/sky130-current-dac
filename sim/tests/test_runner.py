import os
import threading
import unittest
from pathlib import Path
from unittest.mock import patch

from harness import corners, runner


class LocalGrid(unittest.TestCase):
    def test_out_of_order_completion_keeps_grid_order_and_failures(self):
        points = [corners.PvtPoint(c, 27, 1.8) for c in corners.resolve_corners(["tt", "ff"])]
        second_reported = threading.Event()
        reported = []

        def run_point(tb, pdk, point, workdir, **kwargs):
            if point is points[1]:
                return runner.PointResult(point=point, status="failed")
            # Holds the first worker until the second has been called back.
            if not second_reported.wait(timeout=10):
                raise AssertionError("no callback while the first point was running")
            return runner.PointResult(point=point, status="ok")

        def on_result(result):
            reported.append(result)
            if result.point is points[1]:
                second_reported.set()

        with (patch.dict(os.environ, {"KLT_SIM_BACKEND": "local"}),
              patch.object(runner, "run_point", side_effect=run_point)):
            results = runner.run_grid(
                None, None, points, Path("work"), jobs=2, on_result=on_result)

        self.assertEqual([r.point for r in results], points)
        self.assertEqual([r.status for r in results], ["ok", "failed"])
        self.assertEqual(reported, [results[1], results[0]])


if __name__ == "__main__":
    unittest.main()
