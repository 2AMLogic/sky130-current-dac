# Unit-cell sizing record (issues #3, #18)

- **Date**: 2026-12-29
- **Evidence**: circuit simulation of one cell and of bare devices, with
  schematic devices only. No layout parasitics, no array, no transient, no
  silicon. **No array linearity claim is made.**
- **Spec on `main` at the time** (`6d02524`): row 9 says ≥ 12.8 MΩ; section 6
  says row 4 needs ≥ 26.2 MΩ before mismatch and gradient. Both are reported
  below. No spec row is changed here.

## What the tables come from

One batch job (issue #18) ran the 45-point grid and the mismatch draws with the
recommended 3.8 × 15.2 µm source, and with every transistor given the Xschem
symbols' single-finger source/drain geometry (AD = AS = 0.29 µm × W). It
replaces the earlier evidence, which was taken at a 3.4 × 13.6 µm source with
zero junction area and with local mismatch runs. Those record directories are
kept under [`records/`](records/).

| Evidence | Where |
|---|---|
| 45-point grid: gm/Id, headroom, DC resistance, capacitance; all three candidates | batch fleet |
| Mismatch and plain-section control: `ff` −40 °C and `ss` −40 °C at 1.7595 µA, `ff` −40 °C at 1.955 µA | batch fleet, same job |
| Same-seed replay of the `ff_mm` −40 °C, 1.7595 µA deck | batch fleet, same job |

## Why the source area was raised

The floor is the area at which A × gm/Id × k / √(W L) = 0.005, where k is the
W/L-dependent factor the `nfet_01v8` wrapper puts on the threshold draw (1.034
at 3.4 × 13.6 µm, 1.026 at 3.8 × 15.2 µm). The first run, at 3.4 × 13.6 µm,
gave a floor of 44.7 µm². At its 46.2 µm² the calculation gives 0.491 %, but
1000 drawn sources gave 0.510 %, over the 0.50 % limit. An earlier version of
this record omitted k and gave a floor of 41.7 µm². 57.8 µm² was chosen for
margin, which the limit on unmodeled current-factor mismatch also favors. The
grid at 57.8 µm² puts the floor at 45.1 µm².

## Recommendation

The re-run at the recommended size does not change it. Row 10 (source alone,
≤ 0.50 %) is within its limit in all three draws: 0.455 % at `ff` −40 °C
(95 % upper 0.472 %), 0.448 % at `ss` −40 °C and 0.432 % at `ff` −40 °C,
1.955 µA. The whole cell is at most 0.429 % against 0.75 %. This is threshold
mismatch only (see the limits below), and it ratifies nothing.

**1.8 V ± 10 %, NMOS current sinks, `sky130_fd_pr__nfet_01v8`**, outputs loaded
to the positive rail. Each cell is a source, a cascode and a differential pair
of switches.

| Device | W / L (µm) | Gate bias | State of the value |
|---|---|---|---|
| Current source | 3.8 / 15.2 (57.8 µm²) | from a diode-connected copy of the cell | area **derived** floor 45.1 µm², then **raised by judgement** (previous section); W/L = 0.25 **assumed** |
| Cascode | 2.0 / 0.5 | 1.15 V above ground | size **assumed**; bias **chosen** from four simulated values |
| Each switch (two) | 1.0 / 0.18 | rail when on, 0 V when off | size **assumed** |

### Everything assumed rather than derived

- W/L of the source (0.25). A longer, narrower device would lower gm/Id and the
  modeled area floor at the cost of headroom. It was not optimized: the models
  carry no current-factor mismatch, so that direction is the optimistic one.
- W and L of the cascode and of the switches. They are checked for headroom,
  resistance and capacitance, not optimized, and no switching transient,
  driver, glitch or settling was simulated.
- The cascode gate voltage is an **ideal 1.15 V source**. No bias circuit
  exists; its tolerance comes straight out of the source margin, about 1 mV per
  mV in the four-value sweep below.
- The reference copy is fed by an ideal current source, and the output loads
  are ideal voltages.
- 0.15 V compliance, 0.50 % source spread, 0.75 % cell spread, 0.10 V
  saturation allowance, 12.8 MΩ, 26.2 MΩ and 283 fF are taken from the spec.
- Unit currents: 1.7595, 1.955 and 2.1505 µA (1.8, 2.0 and 2.2 mA / 1023).
- The PMOS and 5 V-gate candidates use the sizes in [`gen.py`](gen.py); only
  their source areas follow from a floor.

### Limits on reading these numbers

- **The mismatch is likely optimistic.** The models draw threshold mismatch
  only. No current-factor mismatch is simulated, and its share grows with
  overdrive. The gate-area floor carries the same limit.
- The resistance is a DC small-signal value of the model in the GΩ range. It
  has no wiring or layout leakage. It says the DC requirement has a large
  margin; it says nothing about impedance at 45 MHz.
- **Capacitance is reported two ways.** "Output C, on − off" is the change at
  one output when a cell switches, which is the code-dependent capacitance
  spec section 7 defines; it is scaled by 1023 (every cell switching). "Switch
  node C" is all capacitance on the node between cascode and switches, times
  1023, as if the switch hid none of it. The second exceeds 283 fF for every
  candidate. Neither includes wiring, which will add to both, so neither shows
  row 5 is met.
- **The 1.95 V device limit is still open** (spec section 4.4). At 1.98 V an
  on switch has 1.98 V from gate to bulk. This record does not resolve it.
- `pfet_01v8` rows marked "fail" need a source gate below ground, or deliver
  under 90 % of the current. Its least margins in the summary cover only the
  cases that can be biased.

## Against the criteria (`nfet_01v8`, 3.8 × 15.2 µm source)

| Quantity | Result | Criterion |
|---|---|---|
| Source current spread, three draws | ≤ 0.455 % (95 % upper ≤ 0.472 %) | passes ≤ 0.50 % |
| Whole-cell current spread, three draws | ≤ 0.429 % (95 % upper ≤ 0.446 %) | passes ≤ 0.75 % |
| Smallest DC resistance, 45 points | 13.0 GΩ | passes both ≥ 12.8 MΩ and ≥ 26.2 MΩ |
| Output capacitance change × 1023 | 173 fF | below 283 fF |
| Switch node capacitance × 1023 | 4071 fF | **above** 283 fF |
| Least saturation margin at compliance | 0.108 V (source) | passes 0.10 V |

`pfet_01v8` **fails** headroom (cannot be biased at many points) and therefore
resistance, and its output capacitance change (334 fF) is above 283 fF.
`nfet_g5v0d10v5` at 2.97 V passes headroom and resistance but needs 160 µm² of
source gate and a second rail.

## Headroom allocation redone at 2.151 µA

Spec section 5 allocated 0.40 V to the source from a 2.00 µA probe, and left
this to issue #3. In the whole cell at 2.1505 µA, 1.62 V and the output at
1.47 V, the source Vdsat reaches 0.314 V (`ss`, 125 °C). With the cascode gate
at 1.15 V the source keeps at least 0.108 V above Vdsat at every one of the 15
process and temperature points, the cascode at least 0.27 V and the switch at
least 0.48 V (tables below). The fixed 0.40 V share is replaced by the cascode
gate voltage, which sets the source Vds at each point.

## How to reproduce

```sh
cd sim
# grid and draws as one batch job; writes a new record directory
python3 unit-cell/run.py all ff:-40:1.7595 ss:-40:1.7595 ff:-40:1.955
python3 unit-cell/analyze.py --write    # tables below, from the record it names
python3 unit-cell/analyze.py --check    # also run by the tests
```

Each mismatch deck holds 1000 whole cells and 1000 bare source devices, each
its own instance with its own draw, never a multiplier. One seed (1) is used;
the plain section with the same deck and seed is the zero-spread control (cells
agree to within solver rounding), and one deck is run twice as a replay check.
A bare source's drain is held at the source Vds of the reference copy. Supply
1.62 V, output 1.47 V. One mismatch deck peaks at 4.9 GiB, so `run.py` declares
that to the batch worker.

## Results

<!-- generated by analyze.py: begin -->

### Runs

- [`records/20261229-160730-all-fbe760d/`](records/20261229-160730-all-fbe760d/): batch job `klt-sim-8ee9845839b0`, ngspice-47, open_pdks f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7, 52 decks

### Transconductance per ampere

**`nfet_01v8`, W/L = 3.8/15.2 µm, diode-connected** (gm/Id, 1/V)

| I (µA) | Process | −40 °C | 27 °C | 125 °C |
|---|---|---|---|---|
| 1.7595 | tt | 9.58 | 7.97 | 6.57 |
| 1.7595 | ff | 9.67 | 8.04 | 6.63 |
| 1.7595 | ss | 9.50 | 7.90 | 6.51 |
| 1.7595 | fs | 9.55 | 7.94 | 6.55 |
| 1.7595 | sf | 9.62 | 7.99 | 6.59 |
| 2 | tt | 9.00 | 7.45 | 6.12 |
| 2 | ff | 9.08 | 7.52 | 6.17 |
| 2 | ss | 8.92 | 7.38 | 6.06 |
| 2 | fs | 8.97 | 7.42 | 6.10 |
| 2 | sf | 9.03 | 7.47 | 6.14 |
| 2.1505 | tt | 8.68 | 7.17 | 5.87 |
| 2.1505 | ff | 8.76 | 7.23 | 5.93 |
| 2.1505 | ss | 8.60 | 7.10 | 5.82 |
| 2.1505 | fs | 8.65 | 7.14 | 5.85 |
| 2.1505 | sf | 8.71 | 7.19 | 5.89 |

**`pfet_01v8`, W/L = 3.0/12.0 µm, diode-connected** (gm/Id, 1/V)

| I (µA) | Process | −40 °C | 27 °C | 125 °C |
|---|---|---|---|---|
| 1.7595 | tt | 4.70 | 4.13 | 3.58 |
| 1.7595 | ff | 4.75 | 4.18 | 3.62 |
| 1.7595 | ss | 4.66 | 4.09 | 3.54 |
| 1.7595 | fs | 4.73 | 4.16 | 3.61 |
| 1.7595 | sf | 4.67 | 4.11 | 3.56 |
| 2 | tt | 4.40 | 3.87 | 3.35 |
| 2 | ff | 4.44 | 3.90 | 3.38 |
| 2 | ss | 4.36 | 3.83 | 3.31 |
| 2 | fs | 4.43 | 3.89 | 3.37 |
| 2 | sf | 4.37 | 3.84 | 3.32 |
| 2.1505 | tt | 4.24 | 3.72 | 3.22 |
| 2.1505 | ff | 4.28 | 3.76 | 3.25 |
| 2.1505 | ss | 4.19 | 3.68 | 3.18 |
| 2.1505 | fs | 4.26 | 3.75 | 3.24 |
| 2.1505 | sf | 4.21 | 3.70 | 3.20 |

**`nfet_g5v0d10v5`, W/L = 8.0/20.0 µm, diode-connected** (gm/Id, 1/V)

| I (µA) | Process | −40 °C | 27 °C | 125 °C |
|---|---|---|---|---|
| 1.7595 | tt | 7.69 | 6.23 | 4.89 |
| 1.7595 | ff | 7.71 | 6.25 | 4.91 |
| 1.7595 | ss | 7.66 | 6.20 | 4.87 |
| 1.7595 | fs | 7.68 | 6.22 | 4.87 |
| 1.7595 | sf | 7.69 | 6.24 | 4.90 |
| 2 | tt | 7.22 | 5.85 | 4.59 |
| 2 | ff | 7.25 | 5.87 | 4.61 |
| 2 | ss | 7.20 | 5.83 | 4.57 |
| 2 | fs | 7.22 | 5.84 | 4.58 |
| 2 | sf | 7.23 | 5.86 | 4.60 |
| 2.1505 | tt | 6.97 | 5.65 | 4.43 |
| 2.1505 | ff | 6.99 | 5.67 | 4.45 |
| 2.1505 | ss | 6.95 | 5.62 | 4.41 |
| 2.1505 | fs | 6.96 | 5.64 | 4.41 |
| 2.1505 | sf | 6.98 | 5.66 | 4.44 |

### Area floor (gm/Id of the 45-point run)

| Device | Largest gm/Id (1/V) | At | Largest in the cell (1/V) | Area floor, 0.50 % (µm²) | Source W × L (µm²) | Calculated σ(I)/I (%) | 1023 × source gate (mm²) |
|---|---|---|---|---|---|---|---|
| `nfet_01v8` | 9.67 | ff, -40 °C, diode | 9.64 | 45.1 | 3.8 × 15.2 = 57.8 | 0.438 | 0.059 |
| `pfet_01v8` | 4.75 | ff, -40 °C, diode | 2.37 | 30.9 | 3.0 × 12.0 = 36.0 | 0.463 | 0.037 |
| `nfet_g5v0d10v5` | 7.71 | ff, -40 °C, diode | 7.69 | 160.0 | 8.0 × 20.0 = 160.0 | 0.500 | 0.164 |

### Mismatch draws, recommended 3.8 × 15.2 µm source

| Section | °C | I (µA) | What | Mean (µA) | σ/mean (%) | 95 % upper (%) | Plain-section relative range | Allocation (%) |
|---|---|---|---|---|---|---|---|---|
| ff_mm | -40 | 1.76 | source alone | 1.7453 | 0.455 | 0.472 | 0 | ≤ 0.50 |
| ff_mm | -40 | 1.76 | whole cell | 1.7456 | 0.429 | 0.446 | 7e-12 | ≤ 0.75 |
| ff_mm | -40 | 1.955 | source alone | 1.9400 | 0.432 | 0.449 | 0 | ≤ 0.50 |
| ff_mm | -40 | 1.955 | whole cell | 1.9404 | 0.408 | 0.424 | 5e-12 | ≤ 0.75 |
| ss_mm | -40 | 1.76 | source alone | 1.7456 | 0.448 | 0.465 | 0 | ≤ 0.50 |
| ss_mm | -40 | 1.76 | whole cell | 1.7459 | 0.423 | 0.439 | 7e-12 | ≤ 0.75 |

Same-seed replay `replay_mm_ff_mm_-40_i1760`: all 2001 printed values are identical to the first run of that deck.

gm/Id of the first bare 3.8 × 15.2 µm source of each draw (one drawn device, not the mean) and the σ(I)/I calculated from it:

| Section | °C | I (µA) | gm/Id (1/V) | Calculated σ(I)/I (%) |
|---|---|---|---|---|
| ff_mm | -40 | 1.76 | 9.69 | 0.439 |
| ff_mm | -40 | 1.955 | 9.20 | 0.417 |
| ss_mm | -40 | 1.76 | 9.52 | 0.431 |

### The smaller 3.4 × 13.6 µm source tried first (no control)

| Section | °C | Source W × L (µm²) | What | σ/mean (%) |
|---|---|---|---|---|
| ff_mm | -40 | 3.4 × 13.6 = 46.2 | source alone | 0.510 |
| ff_mm | -40 | 3.4 × 13.6 = 46.2 | whole cell | 0.482 |

### Headroom (sizes of the 45-point run)

| Device | Cascode gate (V) | Least source | Least cascode | Least switch | Cases that cannot be biased |
|---|---|---|---|---|---|
| `nfet_01v8` | 1.05 | 0.022 | 0.360 | 0.479 | 0 of 135 |
| `nfet_01v8` | 1.10 | 0.065 | 0.318 | 0.479 | 0 of 135 |
| `nfet_01v8` | 1.15 | 0.108 | 0.276 | 0.479 | 0 of 135 |
| `nfet_01v8` | 1.20 | 0.150 | 0.234 | 0.479 | 0 of 135 |
| `pfet_01v8` | 1.05 | -0.728 | 0.582 | 0.441 | 112 of 135 |
| `pfet_01v8` | 1.15 | -0.648 | 0.447 | 0.441 | 89 of 135 |
| `nfet_g5v0d10v5` | 1.50 | 0.122 | 1.126 | 0.731 | 0 of 135 |
| `nfet_g5v0d10v5` | 1.65 | 0.241 | 1.007 | 0.731 | 0 of 135 |
| `nfet_g5v0d10v5` | 1.80 | 0.361 | 0.886 | 0.731 | 0 of 135 |

**`nfet_01v8`: rail 1.62 V, output 1.47 V, 2.1505 µA, cascode gate 1.15 V from the source rail** (margin = Vds − Vdsat, V)

| Process | °C | Source | Cascode | Switch | Delivered (%) | Result |
|---|---|---|---|---|---|---|
| tt | -40 | 0.178 (Vdsat 0.188) | 0.314 | 0.679 | 100.0 | pass |
| tt | 27 | 0.164 (Vdsat 0.239) | 0.307 | 0.617 | 100.0 | pass |
| tt | 125 | 0.138 (Vdsat 0.311) | 0.296 | 0.537 | 100.0 | pass |
| ff | -40 | 0.197 (Vdsat 0.186) | 0.336 | 0.642 | 100.0 | pass |
| ff | 27 | 0.184 (Vdsat 0.237) | 0.328 | 0.583 | 100.0 | pass |
| ff | 125 | 0.158 (Vdsat 0.309) | 0.312 | 0.508 | 100.0 | pass |
| ss | -40 | 0.159 (Vdsat 0.189) | 0.294 | 0.712 | 100.0 | pass |
| ss | 27 | 0.145 (Vdsat 0.240) | 0.289 | 0.649 | 100.0 | pass |
| ss | 125 | 0.117 (Vdsat 0.314) | 0.281 | 0.566 | 100.0 | pass |
| fs | -40 | 0.148 (Vdsat 0.188) | 0.293 | 0.729 | 100.0 | pass |
| fs | 27 | 0.134 (Vdsat 0.239) | 0.287 | 0.667 | 100.0 | pass |
| fs | 125 | 0.108 (Vdsat 0.312) | 0.276 | 0.588 | 100.0 | pass |
| sf | -40 | 0.208 (Vdsat 0.187) | 0.334 | 0.628 | 100.0 | pass |
| sf | 27 | 0.194 (Vdsat 0.238) | 0.328 | 0.567 | 100.0 | pass |
| sf | 125 | 0.168 (Vdsat 0.311) | 0.317 | 0.487 | 100.0 | pass |

**`pfet_01v8`: rail 1.62 V, output 0.15 V, 2.1505 µA, cascode gate 1.15 V from the source rail** (margin = Vds − Vdsat, V)

| Process | °C | Source | Cascode | Switch | Delivered (%) | Result |
|---|---|---|---|---|---|---|
| tt | -40 | — | — | — | 33 | **fail: delivers 33 %** |
| tt | 27 | — | — | — | 100 | **fail: source gate at -0.65 V** |
| tt | 125 | — | — | — | 100 | **fail: source gate at -0.02 V** |
| ff | -40 | — | — | — | 44 | **fail: delivers 44 %** |
| ff | 27 | — | — | — | 100 | **fail: source gate at -0.47 V** |
| ff | 125 | -0.363 (Vdsat 0.622) | 0.515 | 0.461 | 100.0 | **fail** |
| ss | -40 | — | — | — | 24 | **fail: delivers 24 %** |
| ss | 27 | — | — | — | 100 | **fail: source gate at -0.91 V** |
| ss | 125 | — | — | — | 100 | **fail: source gate at -0.08 V** |
| fs | -40 | — | — | — | 99 | **fail: source gate at -1.74 V** |
| fs | 27 | — | — | — | 100 | **fail: source gate at -0.25 V** |
| fs | 125 | -0.306 (Vdsat 0.592) | 0.498 | 0.447 | 100.0 | **fail** |
| sf | -40 | — | — | — | 18 | **fail: delivers 18 %** |
| sf | 27 | — | — | — | 99 | **fail: source gate at -1.91 V** |
| sf | 125 | — | — | — | 100 | **fail: source gate at -0.19 V** |

**`nfet_g5v0d10v5`: rail 2.97 V, output 2.82 V, 2.1505 µA, cascode gate 1.65 V from the source rail** (margin = Vds − Vdsat, V)

| Process | °C | Source | Cascode | Switch | Delivered (%) | Result |
|---|---|---|---|---|---|---|
| tt | -40 | 0.329 (Vdsat 0.220) | 1.102 | 1.033 | 100.0 | pass |
| tt | 27 | 0.337 (Vdsat 0.272) | 1.074 | 0.958 | 100.0 | pass |
| tt | 125 | 0.352 (Vdsat 0.345) | 1.032 | 0.851 | 100.0 | pass |
| ff | -40 | 0.376 (Vdsat 0.219) | 1.126 | 0.967 | 100.0 | pass |
| ff | 27 | 0.384 (Vdsat 0.270) | 1.098 | 0.893 | 100.0 | pass |
| ff | 125 | 0.400 (Vdsat 0.343) | 1.057 | 0.786 | 100.0 | pass |
| ss | -40 | 0.284 (Vdsat 0.221) | 1.079 | 1.096 | 100.0 | pass |
| ss | 27 | 0.291 (Vdsat 0.273) | 1.050 | 1.022 | 100.0 | pass |
| ss | 125 | 0.304 (Vdsat 0.346) | 1.008 | 0.914 | 100.0 | pass |
| fs | -40 | 0.241 (Vdsat 0.220) | 1.076 | 1.147 | 100.0 | pass |
| fs | 27 | 0.248 (Vdsat 0.272) | 1.049 | 1.073 | 100.0 | pass |
| fs | 125 | 0.261 (Vdsat 0.346) | 1.007 | 0.965 | 100.1 | pass |
| sf | -40 | 0.418 (Vdsat 0.219) | 1.127 | 0.918 | 100.0 | pass |
| sf | 27 | 0.427 (Vdsat 0.271) | 1.099 | 0.844 | 100.0 | pass |
| sf | 125 | 0.442 (Vdsat 0.343) | 1.056 | 0.736 | 100.0 | pass |

### DC output resistance (sizes of the 45-point run)

| Device | Smallest R over 45 points (MΩ) | ≥ 12.8 MΩ | ≥ 26.2 MΩ |
|---|---|---|---|
| `nfet_01v8` | 12977 | pass | pass |
| `pfet_01v8` | not biasable at some points | **fail** | **fail** |
| `nfet_g5v0d10v5` | 16476 | pass | pass |

Smallest over three currents and three output drops (MΩ):

| Process | °C | Supply (V, 1.8 V set) | `nfet_01v8` | `pfet_01v8` | `nfet_g5v0d10v5` |
|---|---|---|---|---|---|
| tt | -40 | 1.62 | 27042 | no bias | 38094 |
| tt | -40 | 1.80 | 32210 | no bias | 42118 |
| tt | -40 | 1.98 | 34373 | no bias | 45699 |
| tt | 27 | 1.62 | 24217 | no bias | 32836 |
| tt | 27 | 1.80 | 29431 | no bias | 36434 |
| tt | 27 | 1.98 | 32570 | no bias | 39548 |
| tt | 125 | 1.62 | 18685 | no bias | 28018 |
| tt | 125 | 1.80 | 23336 | 405 | 31335 |
| tt | 125 | 1.98 | 26346 | 428 | 34169 |
| ff | -40 | 1.62 | 26486 | no bias | 43744 |
| ff | -40 | 1.80 | 30958 | no bias | 48224 |
| ff | -40 | 1.98 | 33484 | no bias | 52263 |
| ff | 27 | 1.62 | 24906 | no bias | 37544 |
| ff | 27 | 1.80 | 29688 | no bias | 41453 |
| ff | 27 | 1.98 | 32569 | no bias | 44869 |
| ff | 125 | 1.62 | 20005 | 324 | 31800 |
| ff | 125 | 1.80 | 24558 | 352 | 35327 |
| ff | 125 | 1.98 | 27496 | 372 | 38353 |
| ss | -40 | 1.62 | 26295 | no bias | 31876 |
| ss | -40 | 1.80 | 30002 | no bias | 35391 |
| ss | -40 | 1.98 | 30961 | no bias | 38476 |
| ss | 27 | 1.62 | 23078 | no bias | 27636 |
| ss | 27 | 1.80 | 28627 | no bias | 30852 |
| ss | 27 | 1.98 | 31775 | no bias | 33613 |
| ss | 125 | 1.62 | 16891 | no bias | 23806 |
| ss | 125 | 1.80 | 21511 | 463 | 26831 |
| ss | 125 | 1.98 | 24509 | 489 | 29411 |
| fs | -40 | 1.62 | 21039 | no bias | 21214 |
| fs | -40 | 1.80 | 24391 | no bias | 23724 |
| fs | -40 | 1.98 | 25503 | no bias | 25999 |
| fs | 27 | 1.62 | 18011 | no bias | 18641 |
| fs | 27 | 1.80 | 22403 | no bias | 20913 |
| fs | 27 | 1.98 | 25048 | 279 | 22917 |
| fs | 125 | 1.62 | 12977 | 471 | 16476 |
| fs | 125 | 1.80 | 16621 | 511 | 18616 |
| fs | 125 | 1.98 | 18984 | 540 | 20475 |
| sf | -40 | 1.62 | 32256 | no bias | 58063 |
| sf | -40 | 1.80 | 37747 | no bias | 63616 |
| sf | -40 | 1.98 | 40846 | no bias | 68441 |
| sf | 27 | 1.62 | 30116 | no bias | 49711 |
| sf | 27 | 1.80 | 35883 | no bias | 54681 |
| sf | 27 | 1.98 | 39353 | no bias | 58896 |
| sf | 125 | 1.62 | 24863 | no bias | 41575 |
| sf | 125 | 1.80 | 30388 | no bias | 46137 |
| sf | 125 | 1.98 | 33957 | 343 | 49974 |

### Capacitance at 45 MHz (with source/drain junction geometry)

| Device | Output C, on − off (fF/cell) | × 1023 (fF) | vs 283 fF | Switch node C (fF/cell) | × 1023 (fF) | vs 283 fF |
|---|---|---|---|---|---|---|
| `nfet_01v8` | 0.169 | 173 | below | 3.98 | 4071 | **above** |
| `pfet_01v8` | 0.326 | 334 | **above** | 5.35 | 5478 | **above** |
| `nfet_g5v0d10v5` | 0.174 | 178 | below | 3.72 | 3806 | **above** |

<!-- generated by analyze.py: end -->
