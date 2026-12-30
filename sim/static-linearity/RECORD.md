# Static INL and DNL qualification record (issue #24)

- **Date**: 2026-12-30
- **Spec**: section 6 as ratified, for rows 1, 3 and 4. No spec row is changed.
- **Inputs**: the committed switching order
  ([`layout/switching_sequence.json`](../../layout/switching_sequence.json)) and
  the unit-cell run
  [`20261229-160730-all-fbe760d`](../unit-cell/records/20261229-160730-all-fbe760d/).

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
| Largest max \|INL\| of any draw (LSB) | 0.632 | 0.399 |
| DNL over all draws (LSB) | −0.271 to +0.273 | −0.202 to +0.202 |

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
  `0.0025 (x cos θ + y sin θ) + q × 0.001 (x² + y² − 2/3)`, q = ±1.
- **Normalization**: that of `layout/order_model.py`. The 0.50 % linear figure
  is peak to peak between outer element centres along x or y. At the diagonal
  directions the corner-to-corner span is 0.707 %, which is the harsher reading
  of "peak to peak across the unary array". The other reading was not run.
- **Binary block**: the 64th site of the order. All 15 binary cells take that
  site's centre value, as all 16 cells of a unary element take theirs. Gradient
  inside an element is not modeled.
- **Excluded**: ground and bias IR drop, extracted gradients, any layout effect,
  switching transients.

### Controls

| Case (no mismatch) | Peak INL, p / n (LSB) | Result |
|---|---|---|
| Identical cells, no gradient, Z_u = 12.8 MΩ | +1.020 / +1.020 | fails row 4 |
| **Raster order**, θ = 90°, q = +1, Z_u = 12 977 MΩ | −0.744 / +0.745 | **fails** |
| Committed order, same condition | +0.063 / −0.061 | passes |

## Verdict 2: the schematic check

<!-- SPICE -->

## Reproduce

```sh
python3 layout/order_model.py --check                       # repository root
cd sim
python3 -m unittest discover -s tests -v                    # no PDK; needs cc
python3 static-linearity/score.py                           # new yield record, about 3 min
python3 static-linearity/score.py --verify static-linearity/records/20261230-012546-yield-87d0c10
python3 static-linearity/spice.py run                       # batch fleet; new record
python3 static-linearity/spice.py check static-linearity/records/<spice record>
```

## Records and pins

| Record | Holds |
|---|---|
| [`records/20261230-012546-yield-87d0c10/`](records/20261230-012546-yield-87d0c10/) | `run.json` (inputs, `Z_u` per point, seed, draw digest, controls, verdicts), `graded.csv.gz` and `sensitivity.csv.gz` (720 rows each: `Z_u`, spread, failure counts, verdict) |

- PDK: sky130A, open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`
  ([`../toolchain.json`](../toolchain.json)). The yield model reads no PDK file;
  it reads the archived unit-cell logs.
- Scorer: Python standard library and [`kernel.c`](kernel.c), built with `cc`.
  The Python and compiler versions are in `run.json`.
