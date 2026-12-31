#!/usr/bin/env python3
"""Model-level SFDR of the 6+4 array (issue #34). See RECORD.md.

    python3 sfdr/model.py            # from sim/; under a minute

A MODEL, not a circuit transient and not silicon: one seeded draw of cell
errors, an ASSUMED gradient, the one-cell DC resistance of the unit-cell run,
and code updates drawn as straight 100 ps edges. No glitches, no settling, no
layout. It cannot show row 5. Standard library only.
"""

from __future__ import annotations

import math
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE), str(HERE.parent / "static-linearity")]

import score  # noqa: E402
import spectrum  # noqa: E402

SEED = 24  # the first draw of the static-linearity yield run
SIGMA = score.SIGMA_FLOOR
THETA, SIGN = 270, -1  # direction of the worst static-linearity yield condition
EDGE = 100e-12  # assumed duration of one code update
UNIT_CURRENT = 2.0e-3 / score.CELLS
BINS = spectrum.STIMULUS_BINS
LEVELS_DBFS = (0, -6)


def cell_resistance() -> dict:
    """The smallest archived one-cell DC resistance and its PVT point."""
    return min(score.inputs()["z_u"], key=lambda p: p["z_u_ohm"])


def array_elements() -> list[float]:
    """The 67 element currents of the modeled array, in nominal cells."""
    field = score.gradient(score.committed_order(), THETA, SIGN)
    return list(score.elements(score.element_noise(1, SEED), SIGMA, field))


def transfer(elements: list[float], z_u: float) -> list[float]:
    """Differential voltage p - n at codes 0..1023.

    Output p holds unary elements 0..(code>>4)-1 and the set bits of code&15,
    output n holds all other cells. Each side is loaded by 50 ohm to the rail,
    so v_side = rail - 50 I_side and the rail cancels in the difference.
    """
    divider = score.divider(z_u)
    total = math.fsum(elements)
    out = []
    for code in range(score.CODES):
        on = math.fsum(elements[:code >> 4]
                       + [elements[63 + b] for b in range(4) if code >> b & 1])
        i_p = on * divider[code]
        i_n = (total - on) * divider[score.CODES - 1 - code]
        out.append(-score.LOAD * UNIT_CURRENT * (i_p - i_n))
    return out


def codes(tone_bin: int, level_dbfs: float) -> list[int]:
    """1024 codes of the coherent tone, rounded to the nearest code. The half
    sample of phase keeps every sample off the zero crossing's rounding tie."""
    peak = 511.5 * 10 ** (level_dbfs / 20)
    return [math.floor(511.5 + peak * math.sin(
        2 * math.pi * (tone_bin * n % 1024) / 1024 + math.pi / 1024) + 0.5)
        for n in range(1024)]


def waveform(volts_of_code: list[float], sequence: list[int]):
    """PWL points: each update holds the old level, ramps for EDGE, then holds.

    The sequence repeats, so the record starting at time 0 is already settled.
    """
    period = spectrum.UPDATE_PERIOD
    times, volts = [-period / 2], [volts_of_code[sequence[-1]]]
    for n in range(len(sequence) + 1):
        times += [n * period, n * period + EDGE]
        volts += [volts_of_code[sequence[n - 1]], volts_of_code[sequence[n % len(sequence)]]]
    return times, volts


def measure(volts_of_code: list[float], tone_bin: int, level_dbfs: float) -> dict:
    times, volts = waveform(volts_of_code, codes(tone_bin, level_dbfs))
    return spectrum.sfdr(spectrum.amplitudes(times, volts, 0.0), tone_bin)


def main() -> int:
    point = cell_resistance()
    print(f"cell resistance {point['z_u_ohm'] / 1e6:.3f} Mohm at {point['process']}, "
          f"{point['temp_c']} C, {point['supply_v']:.2f} V")
    arrays = (
        ("modeled array", transfer(array_elements(), point["z_u_ohm"])),
        ("control: identical cells, no gradient, ideal sources",
         transfer([float(w) for w in score.WEIGHTS], math.inf)),
    )
    for name, levels in arrays:
        print(f"\n{name}\n bin  dBFS  fundamental_mV  spur_bin  sfdr_dbc")
        for tone_bin in BINS:
            for dbfs in LEVELS_DBFS:
                r = measure(levels, tone_bin, dbfs)
                print(f"{tone_bin:4d}  {dbfs:4d}  {1e3 * r['fundamental_v']:14.3f}  "
                      f"{r['spur_bin']:8d}  {r['sfdr_dbc']:8.2f}", flush=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())
