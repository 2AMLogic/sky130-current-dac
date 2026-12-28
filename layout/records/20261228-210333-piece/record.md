# Array piece check, 20261228-210333

Written by `layout/verify.py`. A 4 x 4 piece with a one-cell dummy ring,
placeholder 5 x 5 um NFET cell. The sized cell is issue #3.

## What this is not

- A clean small piece gives **no evidence about linearity**: not for this
  piece and not for the full array.
- The only linearity numbers here (35.66 % row-by-row, 99.92 % inout-pairs)
  come from the sizing model in `layout/order_model.py`, with an **assumed**
  gradient and random direction per sample. Not a circuit simulation, not
  process data, not silicon.
- The target-spec section 6 yield run (8 fixed gradient directions, both
  signs, at most 20 failures) is **outstanding**: that spec (PR #8) was not
  merged when this was built.
- No SPICE was run. The cell has no cascode and no switches; the split of
  cells between `outp` and `outn` is static.

## Results

Result: **all checks behaved as expected**

- klt 0.10.15.dev615+ga14b44f11295, KLayout module 0.30.14; PDK decks ran on KLayout 0.30.12.
- open_pdks: open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7
- LVS: match, 36 of 36 devices, `combine_devices` off, no `m=`.
- Negative controls: a narrow met1 shape, npc under-enclosure, one miswired
  live cell, one miswired dummy and two swapped live cells were each caught
  by the check named in `summary.json`. LVS alone **passes** the swap.
- `--check`: 0 on the committed files, non-zero after a parameter or layout change.
- W/L changed to 10 x 2.5 and 3 x 0.15 um with no code edit: DRC, LVS and
  position check pass.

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

## Wiring capacitance per output

`klt extract --parasitics` (curated coefficients). Wiring only.

| net | to ground [fF] | coupling [fF] | piece total [fF] | full-array estimate [fF] | / 283 fF |
|---|---|---|---|---|---|
| outp | 17.214 | 2.126 | 19.34 | 1236.6 | 4.37 |
| outn | 17.536 | 2.126 | 19.662 | 1257.2 | 4.44 |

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

**vbn** (the single lumped value `klt` also prints, 35507 ohm, is not a rail resistance)

| row | c0 | c1 | c2 | c3 | c4 | c5 |
|---|---|---|---|---|---|---|
| r0 | 9.03 | 10.68 | 12.33 | 13.98 | 15.63 | 17.28 |
| r1 | 9.66 | 11.31 | 12.96 | 14.61 | 16.26 | 17.91 |
| r2 | 10.31 | 11.96 | 13.61 | 15.26 | 16.91 | 18.56 |
| r3 | 10.95 | 12.60 | 14.25 | 15.90 | 17.55 | 19.20 |
| r4 | 11.60 | 13.25 | 14.90 | 16.55 | 18.20 | 19.85 |
| r5 | 12.24 | 13.89 | 15.54 | 17.19 | 18.84 | 20.49 |

Extractor diagnostics: floating_component, spreading_mesh_reduced.

**vss** (the single lumped value `klt` also prints, 83454 ohm, is not a rail resistance)

| row | c0 | c1 | c2 | c3 | c4 | c5 |
|---|---|---|---|---|---|---|
| r0 | 9.28 | 10.91 | 12.55 | 14.19 | 15.82 | 17.46 |
| r1 | 9.91 | 11.55 | 13.19 | 14.84 | 16.48 | 18.12 |
| r2 | 10.55 | 12.19 | 13.84 | 15.48 | 17.12 | 18.77 |
| r3 | 11.20 | 12.84 | 14.48 | 16.12 | 17.77 | 19.41 |
| r4 | 11.84 | 13.48 | 15.12 | 16.77 | 18.41 | 20.05 |
| r5 | 12.49 | 14.12 | 15.76 | 17.40 | 19.04 | 20.67 |

Extractor diagnostics: floating_component, spreading_mesh_reduced.

`spreading_mesh_reduced` means values near contacts may read high. No
current was applied, so these are resistances, not an IR drop.
