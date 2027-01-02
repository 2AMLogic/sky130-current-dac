# Array piece check, 20270102-151640

Written by `layout/verify.py`. A 4 x 4 piece with a one-cell dummy ring,
one NFET per cell, W x L = 3.8 x 15.2 um: the current source sized in
`sim/unit-cell/RECORD.md`.

## What this is not

- A clean small piece gives **no evidence about linearity**: not for this
  piece and not for the full array.
- The only linearity numbers here (35.66 % row-by-row, 99.92 % inout-pairs)
  come from the sizing model in `layout/order_model.py`, with an **assumed**
  gradient and random direction per sample. Not a circuit simulation, not
  process data, not silicon.
- The target-spec section 6 yield run is a separate **model** result,
  `sim/static-linearity/RECORD.md` (issue #24). It uses nothing from this
  layout.
- No SPICE was run. The cell has no cascode and no switches; the split of
  cells between `outp` and `outn` is static.

## Results

Result: **all checks behaved as expected**

- klt 0.10.15.dev615+ga14b44f11295, KLayout module 0.30.14; PDK decks ran on KLayout 0.30.12.
- open_pdks: open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7
- LVS: match, 36 of 36 devices, `combine_devices` off, no `m=`.
- Extracted W x L [um] (`extracted.spice`): 20 dummy at 3.8 x 15.2; 16 live at 3.8 x 15.2.
- Negative controls: a narrow met1 shape, npc under-enclosure, one miswired
  live cell, one miswired dummy and two swapped live cells were each caught
  by the check named in `summary.json`. LVS alone **passes** the swap.
  A piece drawn 0.1 um too wide fails LVS and the extracted-size check.
- `--check`: 0 on the committed files, non-zero after a parameter or layout change.
- W/L changed to 10 x 2.5 and 3 x 0.15 um with no code edit: DRC, LVS,
  position and extracted-size checks pass.

## DRC coverage

| deck | status | violations | what it covers |
|---|---|---|---|
| curated | clean | 0 | 77 rules checked; 342 foundry rules not modelled (`curated_unmodeled_rules.txt`) |
| pdk_mr | coverage_unknown | 0 | PDK `sky130A_mr.drc`, unmodified, feol + beol + offgrid. Seal and floating-metal groups off. `klt` cannot tell which rules ran (`coverage_unknown`) |
| pdk_lydrc_feol | coverage_unknown | 0 | PDK `sky130A.lydrc` with its hardcoded `FEOL = false` switched on in a scratch copy (one line). `coverage_unknown` likewise |

Rules the curated deck does not cover include **npc over poly contacts**
(`licon.15`, klayout-tools#11397). `pdk_mr` does not check it outside
`areaid:core`. `pdk_lydrc_feol` flags an under-enclosed npc but **reports
nothing when npc is missing entirely** (an enclosure rule with no outer
shape), so `verify.py` also checks the coverage geometrically.

## Area

Measured on the committed GDS. Source device and wiring of the piece only.

| quantity | value |
|---|---|
| cell pitch, x by y | 17 x 5.655 um |
| piece bounding box, dummies and trunks included | 106.2 x 33.71 um = 3,580.0 um^2 |
| one cell: pitch x by pitch y | 96.135 um^2 |
| per live cell including dummies: pitch area x 36 / 16 | 216.3 um^2 |
| per live cell, bounding box / 16 | 223.8 um^2 |

**Full-array projection: an estimate by arithmetic, not a measurement.** No
1023-cell layout exists. The budget is the proposed 0.35 mm^2 of
`spec/power-area.md` (not ratified), which covers the whole block.

| estimate for the source array | um^2 | share of 0.35 mm^2 |
|---|---|---|
| pitch area x 1023 live cells, no dummies | 98,346 | 28.1 % |
| pitch area x 1156 cells, dummies and spares included | 111,132 | 31.8 % |
| piece bounding box x 1023 / 16 | 228,896 | 65.4 % |

`spec/power-area-check/array.json` already records a drawn rectangle of 1156
cells at this size: 582.2 x 192.05 um = 111,811.5 um^2 (31.9 % of the budget).
`spec/power-area.md` uses that rectangle as its source-array term. The pitch
estimate for the same cell count leaves out the trunks and the row and column
ends, and is 0.6 % below it, so this piece gives no reason to change that
term. The bounding-box scaling is high because this small piece has
20 dummies for 16 live cells. None of these figures includes cascodes,
switches, the switching order's routing or a guard ring.

## Wiring capacitance per output

`klt extract --parasitics` (curated coefficients). Wiring only.

| net | to ground [fF] | coupling [fF] | piece total [fF] | full-array estimate [fF] | / 283 fF |
|---|---|---|---|---|---|
| outp | 26.781 | 1.89 | 28.67 | 1833.1 | 6.48 |
| outn | 27.103 | 1.89 | 28.992 | 1853.7 | 6.55 |

**Scaling method**: piece total x 1023 / 16 (live-cell ratio). **Assumes**
that wire length per output grows with the number of cells, with the same
pitch, metals and widths, and that each output's wiring serves every cell
the way it serves the piece (rails across every live row, a tap on half the
cells). The full array's routing is not designed; this is an order of size,
not a bound. **Left out**: drain junction and device capacitance, switches,
contact-level and unmodelled cross-layer capacitance, and everything outside
the array. 283 fF bounds only the **code-dependent** part of the output
capacitance, and fixed wiring is not code dependent, so exceeding it is not
by itself a failure of the spec row. It does mean the total is not small.

## Rail resistance

Distributed network from `klt extract --resistance-graph` with a declared
port under (vss) or over (vbn) every cell. Full port-to-port matrix and port
positions: `rails.json`. From each net's trunk label, ohm:

**vbn** (the single lumped value `klt` also prints, 108583 ohm, is not a rail resistance)

| row | c0 | c1 | c2 | c3 | c4 | c5 |
|---|---|---|---|---|---|---|
| r0 | 10.31 | 14.51 | 18.71 | 22.91 | 27.11 | 31.31 |
| r1 | 10.83 | 15.03 | 19.23 | 23.43 | 27.63 | 31.83 |
| r2 | 11.36 | 15.56 | 19.76 | 23.96 | 28.16 | 32.36 |
| r3 | 11.89 | 16.09 | 20.29 | 24.49 | 28.69 | 32.89 |
| r4 | 12.42 | 16.62 | 20.82 | 25.02 | 29.22 | 33.42 |
| r5 | 12.95 | 17.15 | 21.35 | 25.55 | 29.75 | 33.95 |

Extractor diagnostics: floating_component, spreading_mesh_reduced.

**vss** (the single lumped value `klt` also prints, 197036 ohm, is not a rail resistance)

| row | c0 | c1 | c2 | c3 | c4 | c5 |
|---|---|---|---|---|---|---|
| r0 | 10.53 | 14.66 | 18.80 | 22.93 | 27.07 | 31.20 |
| r1 | 11.05 | 15.19 | 19.36 | 23.53 | 27.70 | 31.86 |
| r2 | 11.58 | 15.72 | 19.89 | 24.06 | 28.23 | 32.40 |
| r3 | 12.11 | 16.25 | 20.42 | 24.59 | 28.76 | 32.93 |
| r4 | 12.64 | 16.78 | 20.95 | 25.12 | 29.29 | 33.46 |
| r5 | 13.18 | 17.31 | 21.45 | 25.58 | 29.71 | 33.85 |

Extractor diagnostics: floating_component, spreading_mesh_reduced.

`spreading_mesh_reduced` means values near contacts may read high. No
current was applied, so these are resistances, not an IR drop.
