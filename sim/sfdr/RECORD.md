# First model-level SFDR (issue #34)

- **Date**: 2026-12-31
- **Spec**: section 7, for row 5. No spec row is changed.
- **Evidence**: a **model**. It is not a circuit transient, not a layout result
  and not silicon. **It does not show that row 5 is met.**
- **Inputs**: the committed switching order
  ([`layout/switching_sequence.json`](../../layout/switching_sequence.json)) and
  the unit-cell run
  [`20261229-160730-all-fbe760d`](../unit-cell/records/20261229-160730-all-fbe760d/).

## Reproduce

From `sim/`, with Python 3 alone (no PDK, no simulator; a few seconds):

```sh
python3 sfdr/model.py
```

## Results

100 MS/s, coherent record of 1024 updates. SFDR is the fundamental over the
largest other line of bins 1 to 512; DC is excluded.

| Tone bin | Level (dBFS) | Fundamental (mV peak, differential) | Strongest spur bin | SFDR (dBc) |
|---|---|---|---|---|
| 461 | 0 | 69.846 | 253 | 73.86 |
| 461 | −6 | 35.014 | 243 | 66.91 |
| 103 | 0 | 98.354 | 93 | 78.27 |
| 103 | −6 | 49.306 | 39 | 69.09 |

The same command prints a control: identical cells, no gradient, ideal current
sources, with the same codes and edges.

| Tone bin | Level (dBFS) | Control SFDR (dBc) | Control spur bin |
|---|---|---|---|
| 461 | 0 | 73.95 | 253 |
| 461 | −6 | 66.99 | 243 |
| 103 | 0 | 77.34 | 309 |
| 103 | −6 | 69.16 | 39 |

**Read this before quoting a number.** The control is within 1 dB of the
modeled array in every case. These figures are set mainly by 10-bit
quantization of the tone (with the hold response), not by the mismatch,
gradient or cell resistance in the model. The margin over 60 dBc says nothing
about the effects that usually limit SFDR at speed, all of which are omitted.

## The reduced model

Each update is a static code level: the DC output of the 67-element array,
joined by a straight edge. It is the array model of the
[static-linearity record](../static-linearity/RECORD.md) driven by a tone.

**Why this reduction**: a transient of 1023 cells over 1024 updates has an
unknown and probably large cost (spec section 7), and no switch driver or
layout exists to put in it. This model holds only what the repository has
evidence or a stated assumption for. It gives a baseline that a circuit
transient can be compared with.

| Input | Value |
|---|---|
| Mismatch seed | 24: the first draw of `random.Random(24)`, 1023 standard normals, one per cell, as in the static-linearity record. One array only |
| Cell spread σ | 0.75 % [assumption, spec section 6], not the simulated 0.429 % |
| Gradient | **included**, assumed, not process data: linear 0.50 % and quadratic 0.20 % peak to peak, θ = 270°, quadratic sign −1 (the direction of the worst static-linearity yield condition; not searched for SFDR) |
| Cell DC resistance | 12 977 MΩ (12.977 GΩ): the smallest of the archived 45-point grid, `nfet_01v8`, at `fs`, 125 °C, 1.62 V. It is a simulated DC value. Row 9's 12.8 MΩ floor is **not** used |
| Unit current | 2.000 mA / 1023, the same at every level; no reference or mirror error |
| Differential output | v = v_p − v_n with v_side = rail − 50 Ω × I_side, so v = −50 Ω × (I_p − I_n). Output p holds the selected cells, output n all the others. Each side has its own load term, I = S / (1 + 50 Ω × k / Z_u), k being the cells that side holds |
| Codes | `floor(511.5 + A sin(2π m n / 1024 + π/1024) + 0.5)`, A = 511.5 × 10^(dBFS/20) |
| Between points | each output holds the old level, then moves linearly to the new one in 100 ps [assumption] from the update instant, and holds. All elements switch at once |
| Analyzer | [`spectrum.py`](spectrum.py): exact integral over the PWL segments, no resampling, no window |

The fundamental at bin 461 is about 3 dB below that at bin 103 because a held
code has a sinc-shaped response. Section 7 scores the waveform as it is, so
this droop is part of the SFDR.

## Omitted

- **Switching glitches**: no driver skew, charge feedthrough, crossing-point
  error or unequal edges.
- **Circuit settling**: no capacitance at the output or at the switch nodes,
  no code-dependent output impedance at frequency, no supply or bias
  disturbance. Only the DC resistance is used.
- **Layout effects**: no extracted parasitics, ground or bias IR drop, clock
  skew or extracted gradient. No 1023-cell layout exists.

## Why this cannot establish row 5

Row 5 is graded on section 7: the spectrum of a simulator transient, where
glitches and settling count, over PVT and mismatch. This record has no circuit
transient, one assumed array and one resistance value. What remains:

- a circuit transient of the DAC with drivers, loaded as section 7 says, and
  with extracted parasitics when they exist, at bins 461 and 103 and 0 and
  −6 dBFS;
- mismatch at all 45 PVT points with one fixed seed, and 10 seeded arrays at the
  worst of those points, every run meeting the limit;
- the convergence check: repeat with the maximum time step halved and `reltol`
  divided by 10; SFDR must change by ≤ 0.5 dB, otherwise refine again; the
  lower of the last two values is graded;
- a justification of any reduced circuit model used for it.

## Scoring a transient

Supply "time differential-voltage" pairs at native times, the settled record
start, and the bin of the applied tone (461 or 103).

```sh
python3 sfdr/spectrum.py WAVE.txt --start 100e-9 --bin 461
```

The input must cover both ends of the 1024-update record. A stronger harmonic
gives a negative SFDR. A constant output has zero fundamental amplitude, so
the command reports an error. Run time grows with the number of points times 512.
