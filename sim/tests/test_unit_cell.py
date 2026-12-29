"""PDK-free checks of the unit-cell decks and of the record's tables."""

import sys
import unittest
from pathlib import Path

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


if __name__ == "__main__":
    unittest.main()
