# Target specification

- **Status**: partially RATIFIED: rows 1, 2, 3, 4, 5, 6, 8 and 9 only, as
  requirements. Rows 7, 10, 11, 12 and 13 stay proposed. The marks take effect
  when the operator ratifies the PR head and it merges.
- **Date**: 2026-12-28 (issue #1)
- **Decision record**: [DR-0001](decision-records/0001-target-spec.md);
  notes on rows 2, 6, 8 and 9: [DR-0003](decision-records/0003-row-scope-notes.md)
- **PDK**: sky130A, open_pdks `f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`,
  library `libs.tech/combined/sky130.lib.spice`

Nothing in this block is designed. No row below is shown to be met.

## 1. Evidence labels

- **[A]** assumption or allocation. A number we chose.
- **[C]** calculation, reproduced by `python3 spec/calc.py` or written out here.
- **[S]** circuit simulation of bare devices:
  [`sim/device-op-probe/`](../sim/device-op-probe/README.md). It is not a
  simulation of a unit cell, an array or this block.
- **[M]** silicon measurement. There is none.

Sources: **R** = the draft table in [README](../README.md) at `d6994e5`.
**G** = [`gf180-current-dac` proposed spec](https://github.com/2AMLogic/gf180-current-dac/blob/3a59d8d4296b3a35c6d0385a7bd5208b2ed54f0f/spec/target-spec.md),
itself not ratified and on another PDK.

## 2. Parameter table

The 13 rows are the 13 README rows, in order. **Target** is the graded tier.
Fallback and stretch are not graded unless a later record selects them.
"PVT" is the grid of section 3.

| # | Parameter | Target | Fallback | Stretch | Source and basis | Test condition and pass criterion | Corners |
|---|---|---|---|---|---|---|---|
| 1 **RATIFIED** | Resolution (bit) | 10 | 8 | 12, not sized | R, G. [A] | All 1024 codes, rising output from code 0 to 1023 (DNL > −1 LSB) | architecture; checked wherever row 4 is |
| 2 **RATIFIED** | Update rate (MS/s) | 100 (note N2) | 50 | 200, not sized | R, G. [A] | Setup and hold close on the routed design at a 10 ns period with the boundary model below this table; analog output meets row 5 at this rate | digital library corners (section 3); PVT for analog |
| 3 **RATIFIED** | Segmentation (bit) | 6 unary + 4 binary | 4 + 4 (8-bit) | none | R, G §3. [A]/[C] | 63 elements of 16 units and binary 1, 2, 4, 8 units; 1023 units in total | n/a |
| 4 **RATIFIED** | INL and DNL (LSB, max absolute) | ≤ 0.5 in ≥ 99.7 % of samples | ≤ 1 | ≤ 0.25, not sized | R, G §4. [A] | Section 6, including the 50 Ω load and finite cell impedance | PVT, mismatch, gradient |
| 5 **RATIFIED** | SFDR (dBc) | ≥ 60 | ≥ 50 | ≥ 70, not sized | R, G. [A] | Section 7 | PVT, mismatch |
| 6 **RATIFIED** | Full-scale current per output (mA) | 2.000 nominal; 1.8 to 2.2 (note N6) | — | — | R. Nominal and budget: section 8. [A]/[C] | Code 1023 (positive output), code 0 (negative output), 50 Ω to the rail, untrimmed, both extremes of every section 8 term | PVT, external resistor extremes |
| 7 | Supply (V) and temperature (°C) | 1.62 / 1.80 / 1.98; −40 to 125 | — | — | R. Device choice: section 4. [A] | All rows hold over the range. Every device stays inside its documented voltage limit (section 4, open item) | PVT |
| 8 **RATIFIED** | Output compliance (V below the load rail) | 0 to 0.15, assumes 2 mA into 50 Ω; not a general compliance rating (note N8) | — | — | R (OPEN), G value. Re-derived in section 5. [A]/[C] | Every stack device stays saturated with the output 0.15 V below the rail, at 1.62 V | PVT |
| 9 **RATIFIED** | DC output impedance of one unit cell (MΩ) | ≥ 12.8. **SFDR floor only:** row 4 requires at least 26.2 MΩ before mismatch and gradient, which also exceeds the fallback (note N9) | ≥ 4.04 (50 dBc) | ≥ 40.4 (70 dBc) | R, G §5. [C] | Small-signal resistance at the output node of one selected cell, output 0 to 0.15 V below the rail | PVT |
| 10 | Unit-cell current mismatch, source device alone (% 1σ) | ≤ 0.50 | 8-bit: not derived | 12-bit: not derived | R, G §4. [A] | Seeded Monte Carlo of the source device at the unit current, ≥ 500 draws, threshold mismatch only | worst gm/Id corner, at least ff and ss at −40 °C; `_mm` sections |
| 11 | Gate area of the source device (µm²) | **OPEN**; first estimate ≥ 40.6 | — | — | R (OPEN). [C] from [S]; section 9 | W × L such that row 10 holds at the drawn W and L | worst gm/Id corner |
| 12 | Power at full scale, 100 MS/s (mW) | ≤ 15 maximum (proposed) | none | none | R (OPEN). [A]; [DR-0003](decision-records/0003-power-area.md), [roll-up](power-area.md) | Section 10 | PVT; maximum is graded |
| 13 | Area (mm²) | ≤ 0.35 (proposed) | none | none | R (OPEN). [A]; [DR-0003](decision-records/0003-power-area.md), [estimate](power-area.md) | Section 10 | n/a |

Related limit derived with row 9, part of row 5 rather than a row of its own:
code-dependent capacitance per output ≤ 283 fF at 45 MHz [C].

Row 2 boundary model [A], provisional values from issue #4: 3.0 ns input
delay on each of the 10 `din` inputs and 3.0 ns output delay on each of the 67
data outputs (63 unary, 4 binary), relative to the rising edge of `clk`, each
applied to both the setup (max) and hold (min) analysis. A different model
needs a superseding record.

Notes to the table. They change no value. Comparable-part figures are as cited
by the [market review of PR #8](https://github.com/2AMLogic/sky130-current-dac/pull/8)
and were not re-checked here. That review could not reach analog.com, so its
comparison rests mainly on the TI DAC900 datasheet, and the Renesas ISL5761 it
also cites is obsolete.

- **N2, update rate.** 100 MS/s is below the comparable parts the review cites:
  DAC900 125 to 165 MSPS, AD9115 125 MSPS, ISL5761 130 MSPS. The figure comes
  from R and G. No application requirement in this repository justifies it, so
  the gap stands.
- **N6, full-scale current.** 2.000 mA is the bottom of the 2 to 20 mA
  adjustable range of the comparable parts. This block has one nominal current
  and no range or trim adjustment. Adding one would be a design change.
- **N8, output compliance.** The 0 to 0.15 V window assumes the 2 mA full scale
  into 50 Ω (0.10 V nominal). It is not a general compliance rating: it does not
  cover other loads or currents. The review cites −1.0 to +1.25 V for the
  comparable parts.
- **N9, cell impedance.** Row 9 is derived from SFDR (section 7). Row 4 sets the
  tighter requirement: at least 26.2 MΩ per cell (section 6). That figure is
  necessary, not sufficient. It assumes identical cells, with no mismatch or
  gradient, so a cell that meets it is not thereby shown to meet row 4. A cell
  at row 9's target or fallback cannot meet row 4's target.

## 3. PVT grid and exceptions

Grid: process `tt, ff, ss, fs, sf`; temperature −40, 27, 125 °C; supply 1.62,
1.80, 1.98 V. That is 45 points and matches the defaults in
`sim/harness/corners.py` [A].

| Exception | What is done instead |
|---|---|
| Local mismatch runs | the `tt_mm … sf_mm` sections, at the corners named in the row |
| Device operating-point probe | 5 process × 3 temperature. No supply axis: current-biased diode devices |
| Digital timing | `sky130_fd_sc_hd` liberty corners `ss_n40C_1v60`, `ss_100C_1v60`, `tt_025C_1v80`, `ff_n40C_1v95`. The library has no 125 °C set at these voltages, and 1.95 V is below 1.98 V. Both gaps stay open |
| External resistor and 50 Ω loads | not in the PDK corners. Resistor at both tolerance and drift extremes; loads exactly 50 Ω |
| Bandgap rail | 3.3 V ± 10 %, swept on its own if the bandgap is in the loop (section 8) |
| Resistor and capacitor corners | not applied while the drawn analog netlist is MOS only. Any on-chip passive on a graded path adds its corner sections |

## 4. Device, polarity and supply

### 4.1 Model inputs

| File under `libs.tech/combined/` | sha256 |
|---|---|
| `sky130.lib.spice` | `48de7c677e2c6e7d09b2559279de9f818be71010a4aa933d728eb4db3b133c84` |
| `continuous/models_global.spice` (mismatch coefficients) | `ac9df6f40a23e46d0aa65268e3006915e6da4e398017b562afbd17ce1d9e171f` |

The four FETs draw **threshold mismatch only**: σ(Vth) = A / √(W·L·mult), W
and L in µm. No mobility or oxide mismatch is active. Current mismatch is
derived from it: σ(I)/I = (gm/Id) × σ(Vth). A threshold spread is therefore not
a current mismatch, and simulated spreads are likely optimistic at high
overdrive.

`g5v0d10v5` PFET coefficient: the model file marks it "estimated, was zero".

### 4.2 Comparison

Source devices were probed at W/L ≈ 0.25 to 0.75 [S]: `nfet_01v8` 2.4/9.6,
`pfet_01v8` 4.2/16.9, `nfet_g5v0d10v5` 7/20, `pfet_g5v0d10v5` 15/20 (µm).

| | 1.8 V NMOS | 1.8 V PMOS | 5 V-gate NMOS at 3.3 V | 5 V-gate PMOS at 3.3 V |
|---|---|---|---|---|
| A (mV·µm) [PDK] | 3.356 | 5.856 | 8.2 | 12.0 (estimated) |
| σ(Vth) at 41 µm² (mV) [C] | 0.52 | 0.91 | 1.28 | 1.87 |
| Largest gm/Id at 1.76 µA (1/V) [S] | 9.49 | 4.76 | 7.23 | 6.01 |
| σ(I)/I at 41 µm² (%) [C] | 0.50 | 0.44 | 0.93 | 1.13 |
| Area floor for 0.50 % (µm²) [C] | 40.6 | 31.1 | 140.5 | 208.3 |
| 1023 × floor (mm², gate only) [C] | 0.042 | 0.032 | 0.144 | 0.213 |
| Source Vth range (V) [S] | 0.40 to 0.63 | 0.87 to 1.18 | 0.62 to 0.92 | 0.75 to 1.22 |
| Source Vgs at 2 µA, max (V) [S] | 0.84 | 1.61 | 1.20 | 1.56 |
| Source Vdsat, max (V) [S] | 0.30 | 0.49 | 0.36 | 0.41 |
| Lowest rail (V) | 1.62 | 1.62 | 2.97 | 2.97 |
| Cascode gate room, worst (V) [C] | +0.55 | **−0.10** | +1.52 | +1.25 |
| Switch gate room, worst (V) [C] | +0.36 | **−0.27** | +1.37 | +1.09 |

"Gate room" is what is left of the minimum rail after the source Vds and the
cascode (or switch) Vgs, with 0.10 V above each Vdsat [A]. Negative means the
gate would have to sit beyond the opposite rail.

**Mixed supplies** (1.8 V decoder, 3.3 V analog with 5 V-gate devices) has the
analog figures of the 3.3 V columns, keeps the 1.8 V digital library, and adds
67 level-shifted drivers, a second rail and the skew of those shifters.

Rails: the 1.8 V choice does not remove every second rail. `sky130-bandgap`
runs from 3.3 V ± 10 % at `86af3fd`. Adopting it (issue #5) means a 3.3 V pin
for the reference only.

### 4.3 Choice

**1.8 V ± 10 %, `nfet_01v8` current sinks, outputs loaded to the positive
rail** [A]. It keeps the README supply, is the only probed option that
biases at 1.62 V, and needs no level shifters. PMOS 1.8 V has a smaller area
floor but cannot bias a cascode at 1.62 V at these geometries. The 5 V-gate
devices need 3.5 to 5 times the gate area and another rail.

This departs from G, which uses 3.3 V devices with a 3.3 V supply. sky130 has
no standard-threshold 3.3 V pair; its `03v3` FET is a native NFET.

### 4.4 Device limits (open)

The [SkyWater device documentation](https://github.com/google/skywater-pdk/blob/main/docs/rules/device-details/nfet_01v8/index.rst)
gives 0 to 1.95 V for Vds and Vgs as the range where the `nfet_01v8` models are
valid. The supply row reaches 1.98 V, 30 mV above. A switch gate driven
to the rail sees 1.98 V gate to bulk. This is **not resolved**: either the
drivers or the row must change, or a reliability argument must be recorded.
Row 7 is therefore not ready for ratification. The row is not narrowed here.

## 5. Headroom and compliance

At 1.62 V with a 0.15 V load drop the stack has **1.47 V**. Proposed share for
the NMOS stack [A], sized on the largest Vdsat over PVT [S]:

| Device | Largest Vdsat (V) | Allocated Vds (V) | Spare above Vdsat (V) |
|---|---|---|---|
| Current source | 0.30 | 0.40 | 0.10 |
| Cascode | 0.083 | 0.19 | 0.11 |
| Switch (saturated when on) | 0.083 | 0.88 | 0.80 |
| Total | 0.47 | 1.47 | 1.00 |

Margins per process corner, worst temperature, from `spec/calc.py` [C]:

| Process | Saturation margin, 1.47 V − ΣVdsat (V) | Cascode gate room (V) | Switch gate room (V) |
|---|---|---|---|
| tt | 1.01 | 0.58 | 0.40 |
| ff | 1.01 | 0.60 | 0.42 |
| ss | 1.00 | 0.56 | 0.37 |
| fs | 1.01 | 0.55 | 0.36 |
| sf | 1.01 | 0.61 | 0.43 |

**Current of these margins.** The Vdsat values are at 2.00 µA. At the 2.2 mA
row 6 limit a unit carries 2.151 µA. A review repeat of the 15-point probe at
that current gave a largest `nfet_01v8` source Vdsat of 0.3125 V (ss, 125 °C),
against 0.3022 V here. The 0.40 V source share then leaves 0.0875 V, **short of
the assumed 0.10 V**. No committed record covers that current. The stack total
still has spare in the switch share, but the allocation must be redone and
verified at 2.151 µA by issue #3.

Limits of this table: the cascode and switch were probed as one 4/0.5 µm
device with its source 0.45 V above ground, so the body effect of a switch
source near 0.6 V is slightly understated. Source Vds differs from the probe's
diode connection. Mismatch and IR drop are not subtracted. It shows that the
0.15 V compliance leaves room for the stack; it does not size the stack
(issue #3).

## 6. Scoring INL and DNL

- **Output graded**: current into the positive output's 50 Ω load, static, all
  1024 codes. The negative output is graded the same way against (1023 − code).
- **Endpoint convention**: LSB = (I(1023) − I(0)) / 1023.
  DNL(k) = (I(k) − I(k−1)) / LSB − 1 for k = 1…1023.
  INL(k) = (I(k) − I(0)) / LSB − k.
- **Offset and gain**: the endpoint convention removes both. Row 6 grades only
  the full-current endpoint of each output. **Zero-code current and span
  (full current minus zero-code current) are graded by no row: open.**
- **Load and cell impedance**: with S(k) the sum of the unit currents steered
  to the output at code k, I(k) = S(k) / (1 + 50 Ω × k / Z_u). Z_u is the
  smallest row 9 resistance of one cell, simulated at the same PVT point over
  0 to 0.15 V. The negative output uses its own cells and count (1023 − k). A
  run without this term is a sizing estimate and cannot qualify row 4.
  With identical cells this term alone gives +1.02 LSB INL at Z_u = 12.8 MΩ,
  and 0.5 LSB needs Z_u ≥ 26.2 MΩ before any mismatch or gradient [C]. The
  row 9 bound comes from SFDR and is not sufficient for row 4.
- **Sample**: one draw of all unit errors for a whole array. It passes if
  max|INL| ≤ 0.5 **and** max|DNL| ≤ 0.5.
- **Unit errors**: 1023 independent cells. Unary elements are 16 cells, binary
  bit k is 2^k cells. No multiplier stands in for cells.
- **Total cell spread** σu: 0.75 % [A, from G]. It is the quadrature sum of the
  source-only 0.50 % (row 10) and 0.56 % for cascode, switch and local bias
  error. A model run uses the larger of 0.75 % and the simulated total cell
  spread.
- **Gradient** [A, from G; not process data]: linear 0.50 % and quadratic
  0.20 % peak to peak across the unary array. Graded at each of 8 directions
  (0° to 315° in 45° steps) with both quadratic signs, as separate conditions.
  G draws the direction at random instead; a fixed direction is stricter,
  because a die has one direction.
- **Switching order**: point-symmetric pairs taken alternately from the
  innermost and outermost radius on the 8 × 8 element grid ("inout-pairs", G
  §6), binary block in the unused site. The order file and its port are
  issue #6. Another order needs its own yield run.
- **Count and limit**: N = 10 000 samples per condition with a recorded seed,
  the same seed at every corner. **At most 20 failures.** That is the largest
  count whose one-sided 95 % upper bound on the failure rate is ≤ 0.3 % [C].
- **Aggregation**: every PVT point, gradient direction and sign passes on its
  own. Samples are never pooled across conditions. A model run may stand for
  several PVT points only by using the largest σu among them.
- **Modeled and simulated**: unit current spread and gm/Id are circuit
  simulation, as is Z_u. Array INL and DNL are a model fed by them, with an
  assumed gradient. Ground and bias IR drop and extracted gradients are not in
  the model until post-layout extraction provides them. Every linearity number
  must say which of these it includes.

## 7. SFDR measurement

- Differential output voltage, each side 50 Ω to the positive rail, no added
  external capacitance, extracted parasitics when they exist.
- 100 MS/s, single tone, coherent record of 1024 updates: bin 461
  (45.02 MHz) and bin 103 (10.06 MHz). Amplitudes 0 dBFS and −6 dBFS.
- Spectrum from the simulator's native transient time points, so glitches and
  settling count. After start-up has settled, take one record of length
  T = 1024 updates. Line m is at m/T, with amplitude
  (2/T)·|∫ v(t)·exp(−j2πmt/T) dt|, integrated exactly over the piecewise-linear
  waveform between native points. No resampling, no window. SFDR = fundamental
  (m = 461 or 103) over the largest other line, m = 1 to 512 (50 MHz).
- **Convergence**: repeat with the maximum time step halved and `reltol`
  divided by 10. The SFDR must change by ≤ 0.5 dB, otherwise refine again. An
  unconverged run is not a result. The lower of the last two values is graded.
- Mismatch: all 45 PVT points with one fixed seed, and 10 seeded arrays at the
  worst of those points. Every run meets the limit. This is not a yield claim.
- All [A]. No block simulation exists, and the cost of this transient on 1023
  cells is unknown; a reduced model must be named as such and justified.

The first-order bound behind row 9 [C]: with per-unit impedance Z_u, ε =
50 Ω × 1023 / Z_u and SFDR = 20·log10(4/ε), single ended. No credit is taken
for differential cancellation. 60 dBc gives ε = 0.004 and Z_u ≥ 12.8 MΩ, and
for capacitance ε / (2π × 45 MHz × 50 Ω) = 283 fF.

## 8. Full-scale current budget

Nominal: **I_unit = 2.000 mA / 1023 = 1.955 µA**. Mirror 1023 array units to
10 reference units (102.3), so I_ref = 19.55 µA from an external resistor [A].
G uses 20 µA, giving 2.046 mA, which has 12 % of room below and 7.5 % above.
Centring on 2.000 mA costs only the resistor value.

| Term | Allocation on current | Basis | State |
|---|---|---|---|
| Reference voltage | ±2.0 % | `sky130-bandgap` target 1.20 V ± 2 % at [`86af3fd`](https://github.com/2AMLogic/sky130-bandgap/blob/86af3fd3258612497cf6efeda30b91d5470cc062/README.md) | **not demonstrated** |
| Divider ratio (if the reference is divided to fit the amplifier) | ±0.25 % | [A] | no divider designed |
| Amplifier offset | ±2.9 % | 3 × 8.7 mV on an assumed 0.9 V set voltage; σ from [`sky130-opamp@29f45cb`](https://github.com/2AMLogic/sky130-opamp/blob/29f45cb18d762f447667613f4071e363fcca6bef/spec/target-spec.md), 27 °C, 1.8 V, earlier sizing | **unbounded** over temperature and supply, and for the current sizing |
| External resistor, initial and drift | +0.75 % / −0.74 % | ±0.5 %, ≤ 25 ppm/K (G) | part requirement |
| Leakage at the resistor node | ±0.5 % (≈ 98 nA) | [A] | **not shown** |
| Mirror: mismatch, Vds, gradient, IR drop | ±2.0 % | [A] | gradient and IR drop **unbounded** |

**Combination rule**: linear worst case. Voltage terms (reference × divider,
plus offset) are divided by the resistor extreme, leakage is added, and the
result is multiplied by the mirror extreme [C]:

- low: **1.836 mA** (limit 1.8 mA)
- high: **2.171 mA** (limit 2.2 mA)

The allocation fits. **The row is not shown.** Three findings weigh against it:

- The bandgap README reports 1.002 to 1.007 V post-layout at 27 °C against the
  1.176 to 1.224 V target. With a resistor chosen for 1.20 V, full scale would
  be about 16 % low. It also reports that the 3σ mismatch qualification fails.
- The bandgap's 1.2 V is above the amplifier's input range. The divided route
  and its 0.9 V are assumptions until issue #5 settles them.
- On-chip bias resistors do not fit: `res_high_po` sheet corners are about
  −15 % / +14 % and the body temperature terms give −3 % / +6 % over
  −40 to 125 °C (`parameters_res_{low,high}.spice`, `models_resistors.spice`).
  Hence the external resistor.

The amplifier also needs its own bias current. That source is not budgeted
(issue #5).

## 9. Gate area and layout area

**Gate area** is W × L of the current-source device. The 40.6 µm² estimate uses
gm/Id probed at one geometry (W/L = 0.25) on bare devices. gm/Id depends on
W/L, and the floor moves with its square. Row 11 is settled by issue #3:
gm/Id at the drawn W and L over PVT, and a seeded `_mm` run of the cell.

**Layout area** is not gate area. Row 13 is several times larger and unknown.

## 10. Power and area boundaries

**Power** [A]: the sum of V × I over every supply rail of the block, including
the output current drawn through the two 50 Ω loads, the bias mirror, the
amplifier, the reference (3.3 V rail), switch drivers, decoder and registers.
Excluded: external test equipment. Condition: 100 MS/s, full-scale sine at
45.02 MHz. Typical at tt, 27 °C, 1.80 V; maximum over PVT.

Known part [C]: output current ≤ 2.2 mA × 1.98 V = 4.36 mW, **on the condition
that the two load currents sum to ≤ 2.2 mA**. Row 6 bounds each output only at
its full-current code, and no row grades the residual current of the off side
(section 6), so this is not a graded bound. The roll-up of every term, most of
them not simulated, is in [`power-area.md`](power-area.md) (issue #7).

**Area** [A]: the bounding rectangle of the block layout, including array,
dummies, bias mirror, amplifier, switches, drivers, decoder, routing and guard
rings. Excluded: pads, ESD, external resistor and loads, and the bandgap. The
estimate is in [`power-area.md`](power-area.md) (issue #7). Only part of it is
placed layout.

## 11. Readiness

| Rows | State | What is missing |
|---|---|---|
| 1, 2, 3, 4, 5, 6, 8, 9 | marked RATIFIED **as requirements** | evidence that they are met. None exists |
| 7 | open | the 1.95 V device limit at 1.98 V (section 4.4), issue #3 |
| 10 | open | yield run under the section 6 gradient rule (#6) and total cell spread (#3) |
| 11 | open | issue #3 |
| 12, 13 | proposed (DR-0003) | review and ratification; switch drivers, bias circuit and block layout |

Also open, with no row: zero-code current and span (section 6). Adding criteria
needs a decision record.

Ratifying a requirement does not claim it is achievable. Any later change goes
through a superseding decision record.
