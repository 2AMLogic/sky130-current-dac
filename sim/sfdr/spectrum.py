#!/usr/bin/env python3
"""Section 7 spectrum analyzer: exact Fourier lines of a PWL waveform.

    python3 sfdr/spectrum.py FILE --start T0 --bin 461      # from sim/

FILE holds one "time_s differential_volt" pair per line, at the simulator's
native time points; blank lines and lines starting with # are skipped. The
record is the 1024 updates of 10 ns (10.24 us) that begin at T0, the settled
record start. Line m is at m/T with amplitude
(2/T) |integral of v(t) exp(-j 2 pi m t / T) dt|, integrated exactly over the
straight segments between the points: no resampling, no window. A record
boundary between two points takes the value on their segment. Standard
library only.
"""

from __future__ import annotations

import argparse
import bisect
import cmath
import math
import sys
from pathlib import Path

UPDATE_PERIOD = 10e-9
UPDATES = 1024
DURATION = UPDATES * UPDATE_PERIOD
BINS = 512  # lines 1..512, up to 50 MHz; DC is not a line
STIMULUS_BINS = (461, 103)  # section 7
DURATION_TOLERANCE = 1e-6 * UPDATE_PERIOD  # maximum duration uncertainty


def record(times, volts, start: float, stop: float | None = None):
    """The points of [start, stop], times counted from ``start``.

    ``stop`` defaults to ``start`` + 1024 updates; any other duration is
    rejected, as is input that does not reach both ends. The number of points
    plays no part.
    """
    stop = start + DURATION if stop is None else stop
    if len(times) != len(volts) or len(times) < 2:
        raise ValueError("need equally many times and voltages, at least two")
    if not all(map(math.isfinite, (start, stop, *times, *volts))):
        raise ValueError("non-finite time or voltage")
    if any(b <= a for a, b in zip(times, times[1:])):
        raise ValueError("times are not strictly increasing")
    duration = stop - start
    # Decimal timestamps can round independently when read as floats.
    roundoff = max(math.ulp(start), math.ulp(stop), math.ulp(DURATION))
    if abs(duration - DURATION) > min(roundoff, DURATION_TOLERANCE):
        raise ValueError(f"record lasts {duration / UPDATE_PERIOD:.16g} updates, "
                         f"not {UPDATES}")
    if times[0] > start or times[-1] < stop:
        raise ValueError(f"input covers {times[0]} to {times[-1]} s, "
                         f"not {start} to {stop} s")

    def at(t):
        i = bisect.bisect_left(times, t)
        if times[i] == t:
            return volts[i]
        fraction = (t - times[i - 1]) / (times[i] - times[i - 1])
        return volts[i - 1] + fraction * (volts[i] - volts[i - 1])

    lo = bisect.bisect_right(times, start)
    hi = bisect.bisect_left(times, stop)
    return ([0.0, *(t - start for t in times[lo:hi]), duration],
            [at(start), *volts[lo:hi], at(stop)])


def amplitudes(times, volts, start: float, stop: float | None = None) -> list[float]:
    """Peak amplitude of lines 0..512 in volts; entry 0 (DC) is left at zero."""
    t, v = record(times, volts, start, stop)
    duration = t[-1]
    # A constant integrates to zero at every non-DC bin over the record.
    # Remove a reference level so a flat trace has exactly zero AC amplitude.
    reference = v[0]
    v = [value - reference for value in v]
    # Per segment: length h, midpoint, mean level and rise.
    segments = [(b - a, (a + b) / 2, (va + vb) / 2, vb - va)
                for a, b, va, vb in zip(t, t[1:], v, v[1:])]
    out = [0.0]
    for m in range(1, BINS + 1):
        w = 2 * math.pi * m / duration
        total = 0j
        for h, mid, mean, rise in segments:
            # With x = w h / 2 the segment integral is h exp(-j w mid)
            # [mean sin x / x - j rise/2 (sin x - x cos x) / x^2].
            x = w * h / 2
            if x < 1e-2:  # series: the closed form cancels for short segments
                even, odd = 1 - x * x / 6, x / 3 - x ** 3 / 30
            else:
                s = math.sin(x)
                even, odd = s / x, (s - x * math.cos(x)) / (x * x)
            total += h * cmath.exp(-1j * w * mid) * complex(mean * even, -rise / 2 * odd)
        out.append(2 / duration * abs(total))
    return out


def sfdr(lines: list[float], fundamental: int) -> dict:
    """Fundamental over the largest other line of 1..512, in dB."""
    if not 1 <= fundamental <= BINS:
        raise ValueError(f"fundamental bin {fundamental} is outside 1..{BINS}")
    if not lines[fundamental] > 0:
        raise ValueError(f"fundamental bin {fundamental} has no amplitude")
    spur = max((m for m in range(1, BINS + 1) if m != fundamental), key=lines.__getitem__)
    if not lines[spur] > 0:
        raise ValueError("largest other line has no amplitude")
    return {"fundamental_bin": fundamental, "fundamental_v": lines[fundamental],
            "spur_bin": spur, "spur_v": lines[spur],
            "sfdr_dbc": 20 * math.log10(lines[fundamental] / lines[spur])}


def read(path: Path):
    rows = [line.split() for line in path.read_text().splitlines()
            if line.strip() and not line.lstrip().startswith("#")]
    if any(len(r) != 2 for r in rows):
        raise ValueError(f"{path}: every line must hold a time and a voltage")
    return [float(r[0]) for r in rows], [float(r[1]) for r in rows]


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("file", type=Path)
    ap.add_argument("--start", type=float, required=True, help="settled record start, s")
    ap.add_argument("--stop", type=float, help="record end, s; must be start + 10.24 us")
    ap.add_argument("--bin", type=int, required=True, choices=STIMULUS_BINS,
                    help="bin of the applied section 7 stimulus")
    args = ap.parse_args(argv)
    try:
        lines = amplitudes(*read(args.file), args.start, args.stop)
        r = sfdr(lines, args.bin)
    except ValueError as exc:
        ap.error(str(exc))
    print(f"fundamental: bin {args.bin}, {r['fundamental_v']:.6g} V peak")
    print(f"largest other line: bin {r['spur_bin']}, {r['spur_v']:.6g} V peak")
    print(f"SFDR: {r['sfdr_dbc']:.3f} dBc")
    return 0


if __name__ == "__main__":
    sys.exit(main())
