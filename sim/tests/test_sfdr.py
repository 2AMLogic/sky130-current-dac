"""PDK-free checks of the section 7 analyzer, the reduced model and its record."""

import math
import random
import re
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parents[1] / "sfdr"
sys.path.insert(0, str(HERE))

import model  # noqa: E402  (also puts static-linearity on the path)
import spectrum  # noqa: E402

T = spectrum.DURATION
SAMPLES = 2048  # uniform points per record; the images fall above bin 512


def pwl(tones, offset=0.0, extra=0, seed=1):
    """PWL through uniform samples of the tones, a little over one record.

    ``extra`` adds that many points per interval at random places ON the
    straight segments: the waveform is unchanged, the timestamps are not uniform.
    """
    rng = random.Random(seed)
    h = T / SAMPLES

    def sample(i):
        return offset + sum(a * math.sin(2 * math.pi * m * i / SAMPLES + 0.3 * m)
                            for m, a in tones.items())

    times, volts = [], []
    for i in range(-2, SAMPLES + 3):
        a, b = sample(i), sample(i + 1)
        for f in [0.0, *sorted(rng.uniform(0.01, 0.99) for _ in range(extra))]:
            times.append((i + f) * h)
            volts.append(a + (b - a) * f)
    return times, volts


def analytic(tones):
    """Linear interpolation of uniform samples scales line m by sinc^2(m/N)."""
    return {m: a * (math.sin(math.pi * m / SAMPLES) / (math.pi * m / SAMPLES)) ** 2
            for m, a in tones.items()}


def db(x, y):
    return 20 * math.log10(x / y)


class Analyzer(unittest.TestCase):
    def check_levels(self, tones, lines):
        for m, level in analytic(tones).items():
            self.assertLess(abs(db(lines[m], level)), 0.01, f"line {m}")

    def test_pure_coherent_tone(self):
        for m in (461, 103):
            lines = spectrum.amplitudes(*pwl({m: 0.1}, offset=0.7), 0.0)
            self.check_levels({m: 0.1}, lines)
            self.assertEqual(len(lines), 513)
            self.assertEqual(lines[0], 0.0)  # DC, here 0.7 V, is excluded
            self.assertGreater(spectrum.sfdr(lines, m)["sfdr_dbc"], 200)
        # The interpolation loss is large enough for the check above to see it.
        self.assertLess(db(analytic({461: 1.0})[461], 1.0), -1.4)

    def test_tone_plus_harmonic(self):
        tones = {103: 0.1, 309: 0.001}
        r = spectrum.sfdr(spectrum.amplitudes(*pwl(tones), 0.0), 103)
        self.check_levels(tones, {103: r["fundamental_v"], 309: r["spur_v"]})
        levels = analytic(tones)
        self.assertEqual(r["spur_bin"], 309)
        self.assertLess(abs(r["sfdr_dbc"] - db(levels[103], levels[309])), 0.01)

    def test_cli_scores_the_stimulus_even_when_a_harmonic_is_larger(self):
        tones = {103: 10e-6, 309: 0.1}
        levels = analytic(tones)
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wave.txt"
            path.write_text("".join(f"{t} {v}\n" for t, v in zip(*pwl(tones))))
            command = [sys.executable, str(HERE / "spectrum.py"), str(path), "--start", "0"]
            run = subprocess.run(command + ["--bin", "103"], capture_output=True,
                                 text=True, check=True)
            self.assertIn("fundamental: bin 103,", run.stdout)
            self.assertIn("largest other line: bin 309,", run.stdout)
            self.assertIn(f"SFDR: {db(levels[103], levels[309]):.3f} dBc", run.stdout)
            for args in ([], ["--bin", "0"], ["--bin", "309"]):
                with self.subTest(args=args):
                    run = subprocess.run(command + args, capture_output=True, text=True)
                    self.assertNotEqual(run.returncode, 0)
                    self.assertIn("--bin", run.stderr)
                    self.assertNotIn("SFDR:", run.stdout)

    def test_non_uniform_times_and_a_boundary_between_samples(self):
        tones = {103: 0.1, 309: 0.001}
        times, volts = pwl(tones, extra=2)
        start = 0.37 * T / SAMPLES
        self.assertNotIn(start, times)
        r = spectrum.sfdr(spectrum.amplitudes(times, volts, start), 103)
        self.check_levels(tones, {103: r["fundamental_v"], 309: r["spur_v"]})
        levels = analytic(tones)
        self.assertLess(abs(r["sfdr_dbc"] - db(levels[103], levels[309])), 0.01)

    def test_boundary_takes_the_pwl_value(self):
        t, v = spectrum.record([-1e-9, 1e-9, T - 1e-9, T + 1e-9], [0.0, 2.0, 4.0, 8.0], 0.0)
        self.assertEqual(t[0], 0.0)
        self.assertEqual(t[-1], T)
        self.assertAlmostEqual(v[0], 1.0)
        self.assertAlmostEqual(v[-1], 6.0)

    def test_edges_just_inside_either_boundary(self):
        width = 5e-15
        for times, volts in (([0.0, width, T], [0.0, 0.1, 0.1]),
                             ([0.0, T - width, T], [0.1, 0.1, 0.0])):
            with self.subTest(knot=times[1]):
                self.assertEqual(spectrum.record(times, volts, 0.0), (times, volts))
                # The missing triangle is so short that bin 1 sees its area.
                line = spectrum.amplitudes(times, volts, 0.0)[1]
                self.assertAlmostEqual(line, 0.1 * width / T, delta=1e-15)

    def test_record_is_1024_updates_whatever_the_sample_count(self):
        two = ([0.0, T], [0.0, 1.0])
        self.assertEqual(len(spectrum.record(*two, 0.0)[0]), 2)
        many = ([i * T / 1024 for i in range(2049)], [0.0] * 2049)
        for times, volts in (two, many):
            for updates in (1023, 1023.5, 1025, 2048):
                with self.assertRaisesRegex(ValueError, "updates"):
                    spectrum.record(times, volts, 0.0, updates * 10e-9)
        # 1024 samples that are not 1024 updates long.
        with self.assertRaisesRegex(ValueError, "covers"):
            spectrum.record([i * 5e-9 for i in range(1024)], [0.0] * 1024, 0.0)

    def test_explicit_stop_allows_only_timestamp_roundoff(self):
        # Decimal endpoints exactly 1024 updates apart can round independently.
        start, stop = 5e-9, 10.245e-6
        t, _ = spectrum.record([start, stop], [0.0, 1.0], start, stop)
        self.assertEqual(t, [0.0, stop - start])
        for end in (stop - 5e-15, stop + 5e-15):
            with self.subTest(end=end), self.assertRaisesRegex(ValueError, "updates"):
                spectrum.record([start, end], [0.0, 1.0], start, end)

    def test_uncovered_and_unusable_input_is_rejected(self):
        for times, start in (([0.0, T - 10e-9], 0.0), ([1e-9, T + 1e-9], 0.0),
                             ([0.0, T], 1e-9), ([5e-15, T], 0.0), ([0.0, T - 5e-15], 0.0)):
            with self.subTest(times=times), self.assertRaisesRegex(ValueError, "covers"):
                spectrum.record(times, [0.0, 1.0], start)
        for times, volts, message in (([0.0, 0.0, T], [0.0] * 3, "increasing"),
                                      ([0.0, T], [0.0, math.nan], "non-finite"),
                                      ([0.0, T], [0.0], "equally many")):
            with self.assertRaisesRegex(ValueError, message):
                spectrum.record(times, volts, 0.0)

    def test_dc_only_record_has_no_fundamental(self):
        for intervals in (1, 1024):
            with self.subTest(intervals=intervals):
                times = [i * T / intervals for i in range(intervals + 1)]
                lines = spectrum.amplitudes(times, [0.1] * len(times), 0.0)
                self.assertEqual(max(lines), 0.0)
                with self.assertRaisesRegex(ValueError, "fundamental"):
                    spectrum.sfdr(lines, 103)

    def test_file_input(self):
        with tempfile.TemporaryDirectory() as tmp:
            path = Path(tmp) / "wave.txt"
            path.write_text("# time v\n0 0.0\n\n1e-9 0.5\n")
            self.assertEqual(spectrum.read(path), ([0.0, 1e-9], [0.0, 0.5]))
            path.write_text("0 0.0 1.0\n")
            with self.assertRaises(ValueError):
                spectrum.read(path)


class ReducedModel(unittest.TestCase):
    def test_transfer_is_the_static_linearity_model(self):
        """Each side's endpoint INL equals the scorer kernel's for this array."""
        score = model.score
        elements = model.array_elements()
        z_u = 12.8e6  # large enough load error to be visible
        stats = score.Kernel().score(score.array.array("d", elements), [z_u])[0][0]
        divider = score.divider(z_u)
        p = [math.fsum(elements[:c >> 4]
                       + [elements[63 + b] for b in range(4) if c >> b & 1]) * divider[c]
             for c in range(1024)]
        inl = [(x - p[0]) * 1023 / (p[-1] - p[0]) - k for k, x in enumerate(p)]
        self.assertAlmostEqual(max(inl, key=abs), stats[0], places=9)
        # The n output holds the other cells: recovered from the difference.
        total, scale = math.fsum(elements), score.LOAD * model.UNIT_CURRENT
        diff = model.transfer(elements, z_u)
        for c in (0, 1, 512, 1023):
            n = p[c] + diff[c] / scale
            self.assertAlmostEqual(n, (total - p[c] / divider[c]) * divider[1023 - c],
                                   places=9)

    def test_codes_use_the_requested_level(self):
        full, half = model.codes(461, 0), model.codes(461, -6)
        self.assertEqual((min(full), max(full)), (0, 1023))
        self.assertEqual((min(half), max(half)), (255, 768))

    def test_record_table_is_reproduced(self):
        rows = re.findall(r"^\| (461|103) \| (0|−6) \| ([\d.]+) \| (\d+) \| ([\d.]+) \|",
                          (HERE / "RECORD.md").read_text(), re.M)
        self.assertEqual(len(rows), 4)
        point = model.cell_resistance()
        self.assertEqual((point["process"], point["temp_c"], point["supply_v"]),
                         ("fs", 125, 1.62))
        levels = model.transfer(model.array_elements(), point["z_u_ohm"])
        for tone, dbfs, mv, spur, sfdr in rows:
            dbfs = int(dbfs.replace("−", "-"))
            r = model.measure(levels, int(tone), dbfs)
            self.assertEqual(r["spur_bin"], int(spur))
            self.assertAlmostEqual(1e3 * r["fundamental_v"], float(mv), delta=0.002)
            self.assertAlmostEqual(r["sfdr_dbc"], float(sfdr), delta=0.01)


if __name__ == "__main__":
    unittest.main()
