# Static INL and DNL qualification record (issue #24)

- **Date**: 2026-12-30
- **Spec**: section 6 as ratified, for rows 1, 3 and 4. No spec row is changed.
- **Inputs**: the committed switching order
  ([`layout/switching_sequence.json`](../../layout/switching_sequence.json)) and
  the unit-cell run
  [`20261229-160730-all-fbe760d`](../unit-cell/records/20261229-160730-all-fbe760d/).

The yield numbers below are those of the run
`20261230-024724-yield-605cb19`. It **supersedes**
`20261230-012546-yield-87d0c10`, which is kept. The earlier run normalized the
gradient to outer element centres along x or y, so over the 63 unary sites the
linear term spanned 0.707 % at the diagonal directions and the quadratic term
0.196 % instead of section 6's 0.50 % and 0.20 %. Both runs pass every
condition; failure counts of individual conditions differ.

There are two kinds of evidence here. They are not interchangeable.

| Evidence | What it is | What it is not |
|---|---|---|
| Array yield | a **model**: independent cell errors, an **assumed** gradient, the simulated one-cell resistance | not a circuit simulation of the array, not silicon |
| Static check | a **schematic circuit simulation** of 1023 cells at 23 codes, `fs` 125 °C | no gradient, no layout, no parasitics, not a yield, not the other 1001 codes |

## Verdict 1: the model qualifies

**All 720 graded conditions pass** at a 0.75 % cell spread. The most failures
in any condition is **9 of 10 000** (limit 20): `tt`, −40 °C, 1.62 V, 270°,
quadratic sign −1.

| | Graded (σ = 0.75 %) | Sensitivity (σ = 0.446 %), not graded |
|---|---|---|
| Conditions failing | 0 of 720 | 0 of 720 |
| Failures per condition, least and most | 5 and 9 | 0 and 0 |
| Largest 99.7th percentile of a draw's max \|INL\| (LSB) | 0.458 | 0.289 |
| Largest max \|INL\| of any draw (LSB) | 0.632 | 0.400 |
| DNL over all draws (LSB) | −0.271 to +0.273 | −0.193 to +0.197 |

All failures are INL failures; no draw fails DNL or monotonicity.

- The graded spread is `max(0.75 %, measured)`. The largest measured whole-cell
  σ/mean is 0.429 %, so 0.75 % applies at every point. 0.446 % is the 95 % upper
  bound of the measured value and is used only for the sensitivity column. The
  measurement is threshold mismatch only, so it is likely optimistic.
- The margin is not large in INL: the 99.7th percentile reaches 0.458 LSB
  against 0.5.
- The 720 conditions are not 720 independent trials. The same draws serve every
  condition, and the smallest resistance (12 977 MΩ) makes the divider term
  negligible at every PVT point, so the results differ almost only by gradient.

### Model and conditions

For a draw, each output sums its selected cells and applies
`I = S / (1 + 50 Ω × k / Z_u)`, k being the number of selected cells. `Z_u` is
the smallest of the archived nine values (three currents, three output drops)
at that PVT point with the cascode gate at 1.15 V. The negative output holds
the other cells and is graded against 1023 − code. Each output fits its own
endpoints. A draw passes if both outputs have max |INL| ≤ 0.5, max |DNL| ≤ 0.5
and every DNL > −1 LSB.

- **Draws**: `random.Random(24)`, 1023 standard normals per draw; unary element
  k (turn-on order) takes cells 16k to 16k+15, binary bit b the next 2^b.
  SHA-256 of the per-element sums is in `run.json`.
- **Coordinates**: site = row × 8 + col, row 0 at the bottom;
  x = (col − 3.5) / 3.5, y = (row − 3.5) / 3.5. θ runs from +x toward +y.
- **Gradient**: relative cell error
  `0.0050 p / span(p) + q × 0.002 (r² − 2/3) / span(r²)`, with
  p = x cos θ + y sin θ, r² = x² + y², q = ±1.
- **Normalization**: span is max minus min over the 63 unary sites, so each
  component is exactly its section 6 figure peak to peak across the unary array
  at every direction and sign. `layout/order_model.py`, which chose the order,
  still uses the outer-centre normalization; its numbers are not comparable
  with these.
- **Binary block**: the 64th site of the order. All 15 binary cells take the
  same expression at that site's centre, as all 16 cells of a unary element take theirs. Gradient
  inside an element is not modeled.
- **Excluded**: ground and bias IR drop, extracted gradients, any layout effect,
  switching transients.

### Controls

| Case (no mismatch) | Peak INL, p / n (LSB) | Result |
|---|---|---|
| Identical cells, no gradient, Z_u = 12.8 MΩ | +1.020 / +1.020 | fails row 4 |
| **Raster order**, θ = 90°, q = +1, Z_u = 12 977 MΩ | −0.745 / +0.746 | **fails** |
| Committed order, same condition | +0.063 / −0.061 | passes |

### Invalid inputs

The scorer and the static analysis stop, without a verdict, on a non-finite
measurement or model input, a resistance or cell current that is not positive,
or an output whose endpoint span is not positive. An infinite resistance is
accepted as the ideal divider. The static record was made before this check; it
passes it unchanged.

## Verdict 2: the schematic check

**The direct schematic currents agree with the model within 0.01 LSB at every
checked code, on both outputs, in all four decks.** The largest residual is
**0.00822 LSB (16.1 nA)**: output n, code 0, 1.62 V, plain section. This checks
the transfer at the listed codes only.

| Deck (`fs`, 125 °C) | Supply (V) | `Z_u` in model (MΩ) | Cell σ/mean | Largest residual (LSB / nA) | at code, output |
|---|---|---|---|---|---|
| `fs_mm`, seed 24 | 1.62 | 12 977 | 0.285 % | 0.00814 / 16.0 | 1023, p |
| `fs`, control | 1.62 | 12 977 | 6 × 10⁻¹³ | 0.00822 / 16.1 | 0, n |
| `fs_mm`, seed 24 | 1.80 | 16 621 | 0.285 % | 0.00784 / 15.4 | 1023, p |
| `fs`, control | 1.80 | 16 621 | 4 × 10⁻¹³ | 0.00791 / 15.5 | 0, n |

Every code, both outputs, with modeled and direct current and the residual in
amperes and LSB, is in `residuals.csv`.

**What the residual is.** It is mostly a constant offset. An output with no
cells selected carries 13.49 nA (0.0069 LSB) of switch-off and junction leakage
from the 1023 unselected switches; the model puts zero there. The endpoint fit
removes an offset. Across the checked codes the residual moves by at most
0.0013 LSB.

**The tolerance has little room.** The leakage term alone is 69 % of it. The
comment beside the tolerance in `spice.py` expected the unmodeled terms to be
smaller than they are. The limit was not changed after seeing this.

### What was run

- 1023 cells, each its own source (3.8 / 15.2), cascode (2.0 / 0.5) and two
  switches (1.0 / 0.18), with the source/drain geometry of the unit-cell decks.
  63 unary signals drive 16 cells each; 4 binary signals drive 1, 2, 4 and 8.
- Bias: a diode-connected copy of the cell fed by an ideal 1.955 µA source, an
  ideal 1.15 V cascode gate. Loads: 50 Ω from each output to the positive rail.
- Codes 0 to 16, 31, 32, 511, 512, 1022 and 1023.
- `fs` 125 °C is the point of the smallest archived `Z_u`, so the divider term
  is largest there. Its cell spread is smaller than the cold-corner spread that
  sets the yield model's inputs.
- One ngspice process per deck, so one mismatch realization holds through every
  code. The control deck differs from the seeded one only in the `.lib` section.
- **Same cell currents on both sides.** With the loads at 1 mΩ, the deck first
  puts every cell on output p and reads all 1023 switch currents, then does the
  same on output n. The model sums the p readings for both outputs. The two
  readings of a cell differ by at most 4.8 × 10⁻⁵ (seeded) and 2 × 10⁻¹²
  (plain).
- Controls, both met: the plain deck's per-cell relative range is at most
  4 × 10⁻¹² (limit 10⁻⁶); the seeded deck's cell σ/mean is 0.285 % (must be at
  least 0.1 %).
- **Tolerance**: |direct − model| ≤ 0.01 LSB, 1/50 of the row 4 limit, written
  in `spice.py` and committed (`87d0c10`) before the first recorded run. A
  31-cell local run to check the deck's syntax came between writing it and
  committing it; the value was not changed.
- Solver: `reltol=1e-6 abstol=1e-15 vntol=1e-10 gmin=1e-15`.

## Reproduce

```sh
python3 layout/order_model.py --check                       # repository root
cd sim
python3 -m unittest discover -s tests -v                    # no PDK; needs cc
python3 static-linearity/score.py                           # new yield record, about 3 min
python3 static-linearity/score.py --verify static-linearity/records/20261230-024724-yield-605cb19
python3 static-linearity/spice.py run                       # batch fleet; new record
python3 static-linearity/spice.py check static-linearity/records/20261230-021944-spice-01a4e6c
```

## Records and pins

| Record | Holds |
|---|---|
| [`records/20261230-024724-yield-605cb19/`](records/20261230-024724-yield-605cb19/) | `run.json` (inputs, `Z_u` per point, seed, draw digest, controls, verdicts), `graded.csv.gz` and `sensitivity.csv.gz` (720 rows each: `Z_u`, spread, failure counts, verdict) |
| [`records/20261230-012546-yield-87d0c10/`](records/20261230-012546-yield-87d0c10/) | superseded: gradient spans differed from section 6 (above) |
| [`records/20261230-021944-spice-01a4e6c/`](records/20261230-021944-spice-01a4e6c/) | batch job `klt-sim-ac8597ab8674`, ngspice-47: `run.json` (pins, seed, bias, deck hashes, unit-cell record), `decks.tar.gz`, `logs.tar.gz` (every cell current and load current), `residuals.csv`, `summary.json` |

- PDK: sky130A, open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`
  ([`../toolchain.json`](../toolchain.json)). The yield model reads no PDK file;
  it reads the archived unit-cell logs.
- Scorer: Python standard library and [`kernel.c`](kernel.c), built with `cc`.
  The Python and compiler versions are in `run.json`.
