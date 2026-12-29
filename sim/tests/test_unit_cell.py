"""PDK-free checks of the unit-cell decks and of the record's tables."""

import shutil
import sys
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest.mock import patch

UNIT_CELL = Path(__file__).resolve().parents[1] / "unit-cell"
sys.path.insert(0, str(UNIT_CELL))

import analyze  # noqa: E402
import gen  # noqa: E402


class Decks(unittest.TestCase):
    def test_pvt_is_the_45_point_grid(self):
        self.assertEqual(len(gen.pvt_units()), 45)

    def test_every_mismatch_cell_is_its_own_instance(self):
        deck = gen.mismatch_deck("ff_mm", -40, 1, gen.I_MIN, cells=3)
        cells = [line for line in deck.splitlines() if line.startswith(("Xs0", "Xb0"))]
        self.assertEqual(len(cells), 6)
        self.assertNotIn(" m=", deck)
        self.assertNotIn(" mult=", deck)

    def test_control_arm_differs_only_in_the_section(self):
        units = gen.mismatch_units([("ff", -40, gen.I_MIN)])
        drawn = units["mm_ff_mm_-40_i1760"].splitlines()[1:]
        plain = units["mm_ff_-40_i1760"].splitlines()[1:]
        changed = [(a, b) for a, b in zip(drawn, plain) if a != b]
        self.assertEqual(len(drawn), len(plain))
        self.assertEqual(len(changed), 1)
        self.assertIn(".lib", changed[0][0])


class Record(unittest.TestCase):
    def test_tables_match_the_committed_logs(self):
        analyze.main(["--check"])

    def test_a_sizing_change_or_newer_record_does_not_relabel_the_tables(self):
        before = analyze.generated()
        resized = {**gen.CANDIDATES, "n18": {**gen.CANDIDATES["n18"], "src": (9.0, 36.0)}}
        with TemporaryDirectory() as tmp, patch.object(gen, "CANDIDATES", resized):
            for name in (analyze.RUN_RECORD, "20261229-local-ff-40-small-source"):
                shutil.copytree(analyze.RECORDS / name, Path(tmp) / name)
            (Path(tmp) / "20991231-000000-all-decoy").mkdir()
            with patch.object(analyze, "RECORDS", Path(tmp)):
                self.assertEqual(analyze.generated(), before)

    def test_a_generator_that_did_not_make_the_decks_is_refused(self):
        with TemporaryDirectory() as tmp:
            bundle = Path(tmp) / "record"
            shutil.copytree(analyze.RECORDS / analyze.RUN_RECORD, bundle)
            frozen = bundle / "gen.py.frozen"
            text = frozen.read_text()
            self.assertIn("(3.8, 15.2)", text)
            frozen.write_text(text.replace("(3.8, 15.2)", "(3.8, 15.3)"))
            with self.assertRaisesRegex(SystemExit, "does not reproduce"):
                analyze.load_generator(bundle, analyze.run_decks)

    def test_a_replay_that_differs_or_is_absent_is_refused(self):
        first, again = "mm_ff_mm_-40_i1760", "replay_mm_ff_mm_-40_i1760"
        analyze.replay_check({first: {"a": 1.0}, again: {"a": 1.0}})
        for units in ({first: {"a": 1.0}, again: {"a": 1.1}}, {first: {"a": 1.0}}):
            with self.assertRaisesRegex(SystemExit, "replay"):
                analyze.replay_check(units)

    def test_area_floor_includes_the_model_geometry_factor(self):
        self.assertAlmostEqual(analyze.vth_factor("n18", 3.4, 13.6), 1.03386, places=5)
        self.assertAlmostEqual(analyze.spread("n18", 9.61678, 3.4, 13.6), 0.00491, places=5)
        self.assertAlmostEqual(analyze.area_floor("n18", 9.61678, 3.4, 13.6), 44.7, places=1)

    def test_decks_carry_the_symbol_junction_geometry(self):
        line = gen._mos("a", "d", "g", "s", "b", "m", (1.0, 0.18))
        self.assertIn("ad=0.29 as=0.29 pd=2.58 ps=2.58 nrd=0.29 nrs=0.29", line)


if __name__ == "__main__":
    unittest.main()
