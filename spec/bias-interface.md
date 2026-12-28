# Bias chain: sibling interfaces and full-scale budget

- **Status**: proposed (issue #5). Decisions are in
  [DR-0002](decision-records/0002-bias-chain.md). No spec row is changed.
- **Date**: 2026-12-28
- **Evidence**: reading and arithmetic. No bias schematic exists and nothing
  here is a simulation of this block's chain. No silicon figure exists for
  this block or either sibling.
- **Reproduce**: `python3 spec/bias_budget.py`;
  `python3 spec/bias_budget.py --check` confirms the numbers table in section 6
  matches the script.

Pins read: [`sky130-bandgap@86af3fd`][bg], [`sky130-opamp@29f45cb`][oa],
[`gf180-current-dac@3a59d8d`][gf]. All three were the tips of `main` on the date
above.

## 1. Inputs that are assumptions

This repo has no ratified spec at this commit. These are carried as
assumptions.

| Input | Value | Source |
|---|---|---|
| Full-scale current | 2.000 mA nominal, 1.8 to 2.2 mA | README draft table (±10 %) |
| Supply, temperature | 1.8 V ± 10 %, −40 to 125 °C | README draft table |
| Reference current | 2.000 mA × 10 / 1023 = 19.55 µA | mirror 1023:10 as in [gf180][gfspec]; nominal as proposed in open PR #8 |
| Cell polarity | NMOS sinks, so the chain sources current into an NMOS diode | proposed in open PR #8 |

Issue #5 quotes about 20 µA, the gf180 value. 20 µA × 102.3 is 2.046 mA, which
wastes 2.3 % of the upper margin, so this budget centres on 2.000 mA.

## 2. Interface table

"Target" is a sibling's specified figure, "schematic" and "post-layout" are its
simulated figures. **fits** and **conflicts** cite the pinned file. Anything not
found there is **unknown**.

| ID | Item | This chain needs | The sibling publishes | Verdict |
|---|---|---|---|---|
| B1 | Bandgap output, target | about 1.2 V | **Target** 1.20 V ± 2 % untrimmed ([README][bg]) | fits (as a target only) |
| B2 | Bandgap output, post-layout | 1.176 to 1.224 V | **Post-layout** 1.002 to 1.007 V at 27 °C; 0.921 to 1.057 V over −40 to 125 °C ([record][bgpex]) | conflicts |
| B3 | Bandgap 3σ accuracy | the target window | **Schematic** mismatch MC: mean ± 3σ spans 1.164 to 1.238 V ([record][bgmc]) | conflicts |
| B4 | Bandgap temperature coefficient | inside the ± 2 % term | **Schematic** 142 to 159 ppm/°C and **post-layout** 651 to 797 ppm/°C, target < 50 ([README][bg]) | conflicts |
| B5 | Bandgap supply | 1.8 V ± 10 % | **Target** 3.3 V ± 10 %; 1.8 V variant not implemented ([README][bg], [report][bgrep] row 5d) | conflicts |
| B6 | Bandgap load | 2.0 µA DC (the divider) | No output-load row in the ratified table ([README][bg]) | unknown |
| B7 | Bandgap stability with that load | stable | not found | unknown |
| B8 | Bandgap current draw | a power budget this repo does not have | **Target** Iq < 50 µA ([README][bg]) | unknown |
| A1 | Op-amp supply and temperature | 1.62 to 1.98 V, −40 to 125 °C | **Target** 1.8 V ± 10 %, −40 to 125 °C ([spec][oaspec] §1) | fits |
| A2 | Op-amp input range, undivided | 1.176 to 1.224 V | **Schematic** common-mode window over 45 points: 0.7408 to 1.0853 V ([spec][oaspec], input common-mode row) | conflicts |
| A3 | Op-amp input range, divided by 4/5 | 0.941 to 0.979 V | same window; also inside the 0.888 to 1.024 V **target** | fits |
| A4 | Op-amp offset | bounded over supply and temperature | **Schematic** \|mean\| + 3σ 26.59 mV, at 27 °C and 1.8 V only, on the earlier DR-007 widths ([record][oamc]) | unknown |
| A5 | Op-amp output range | the gate voltage of the pass device | No bias schematic, so the needed voltage is not known | unknown |
| A6 | Op-amp bias current | a source for `ibias` | **Takes an external 5 µA**; it does not make its own ([DR-002][oadr2]) | conflicts |
| A7 | Op-amp stability | stable into a bias line of order 0.5 nF (estimate) | **Schematic** phase margin ≥ 60° stated only into 2 pF ([spec][oaspec]) | unknown |
| A8 | Op-amp PSRR and noise in this loop | no requirement set | benched in unity gain only ([spec][oaspec]) | unknown |

The 0.5 nF in A7 is about 1033 gates of about 54 µm² (the gf180 cell area) at
about 8 fF/µm². It is an order of magnitude, not an extraction.

### Needs filed on the siblings

| Need | Issue |
|---|---|
| B5: run from 1.8 V, or record that it will not | [sky130-bandgap#1000](https://github.com/2AMLogic/sky130-bandgap/issues/1000) |
| B6: state the DC load `vref` may drive | [sky130-bandgap#1001](https://github.com/2AMLogic/sky130-bandgap/issues/1001) |
| B2: post-layout output outside its target | [sky130-bandgap#1002](https://github.com/2AMLogic/sky130-bandgap/issues/1002) |
| B3: 3σ accuracy (already tracked) | [sky130-bandgap#956](https://github.com/2AMLogic/sky130-bandgap/issues/956) |
| A7: capacitive load range | [sky130-opamp#613](https://github.com/2AMLogic/sky130-opamp/issues/613) |
| A4: offset over temperature and supply | [sky130-opamp#614](https://github.com/2AMLogic/sky130-opamp/issues/614) |

A6 is not filed: an external `ibias` is the amplifier's interface, and this
block has to supply it. B4 is the sibling's own disclosed failure.

## 3. Common-mode conflict: divide the reference

The route is a divider of five equal 120 kΩ `res_high_po` units (W = 1 µm),
tapped after four, between the reference and ground.

- **Ratio**: 4/5. Set voltage 0.960 V nominal, 0.941 to 0.979 V over the
  1.176 to 1.224 V target.
- **Margin to the measured window**: 200 mV below, 106 mV above. The window is a
  CMRR-degradation criterion (≥ 40 dB) on a schematic netlist, not a
  saturation proof.
- **With the post-layout bandgap** the set voltage would be 0.737 to 0.846 V,
  whose low end is 4 mV under the 0.7408 V edge.
- **Load on the reference**: 2.0 µA at 1.2 V. Not known to be allowed (B6).
- **Added error**: ratio mismatch 0.073 % (3σ, from the PDK poly mismatch
  coefficients, equal units). Sheet and temperature terms cancel in the ratio.
  Gradient across the divider is not modelled.
- **Weight of the offset**: the same offset is 1/0.8 times larger as a fraction
  of 0.96 V than of 1.2 V: 2.77 %.

Why 4/5 and not 3/4 (0.90 V): 4/5 gives less offset weight and keeps the whole
target span inside the op-amp's 0.888 to 1.024 V target window. 3/4 gives
0.882 V at the low end, 6 mV outside it. 3/4 would give 60 mV more headroom to
the pass device, which no schematic has sized yet.

## 4. Resistor: off chip

`R_set` = 49.3 kΩ (E192) from the sense node to ground. Nominal
`I_ref` = 0.960 V / 49.3 kΩ = 19.47 µA, full scale 1.992 mA.

On-chip `res_high_po`, W = 1 µm, L = 150.6 µm, from
`libs.tech/combined/continuous/` at open_pdks
`f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`:

| Effect | Resistance change | Model source |
|---|---|---|
| `ll` / `hh` corners, 27 °C | −14.76 % / +13.84 % | `parameters_res_{low,high}.spice`: sheet 277 / 325 / 370 Ω/sq, head factor 0.875 / 1.0 / 1.125 |
| `tt`, −40 / 125 °C (from 27 °C) | −2.83 % / +6.11 % | `models_resistors.spice`: body `tc1` 0.514e-3, `tc2` 0.122e-5, `tnom` 30; head has none |
| Corners and temperature together | −17.17 % / +20.79 % | both |

The `tt` temperature figures were checked against ngspice-47 with
[`bias-check/r_high_po.cir`](bias-check/r_high_po.cir): 47 903, 49 300 and
52 312 Ω at −40, 27 and 125 °C. The older `libs.tech/ngspice/r+c/` corner files
give ± 12.5 % on the same resistor, which does not change the answer.
`res_xhigh_po` is worse: its body coefficient is −2.47e-3 /K.

External part, as the gf180 sibling requires: ± 0.5 % initial and ≤ 25 ppm/K,
which is −0.74 % / +0.75 % in resistance.

**Off chip.** With the on-chip resistor the budget below gives 1.528 to
2.582 mA, far outside ± 10 %. A trim could recover it, but no trim circuit or
test flow exists. The cost is that the sense node is on a pad, so pad and board
leakage add directly to `I_ref`.

## 5. Full-scale error budget

| Term | Size | Basis | State |
|---|---|---|---|
| Reference voltage | ± 2.0 % | bandgap **target**, used as the requirement on `VREF` | not shown by any source chosen |
| Divider ratio | ± 0.07 % | section 3, mismatch only | gradient not modelled |
| Op-amp offset | ± 2.77 % | 26.59 mV on 0.96 V | **unbounded** over temperature, supply and the current netlist |
| External resistor | +0.75 % / −0.74 % | part requirement | requirement |
| Nominal value | −0.40 % | E192 rounding, carried in the computed limits | exact |
| Leakage at the sense node | ± 0.51 % | at most 100 nA | **not shown**: no pad chosen |
| Mirrors: mismatch, Vds, gradient, IR drop | ± 2.0 % | allocation, includes the extra PMOS mirror that sources the NMOS diode | **not shown**, gradient and IR drop unbounded |

**Combination rule**: linear worst case. Reference and divider multiply, offset
adds in volts, the result is divided by the resistor extreme, leakage adds in
amperes, and the total is multiplied by the mirror extreme. No RSS is used:
several terms are systematic or unbounded.

| Case | Full scale | Against 1.8 to 2.2 mA |
|---|---|---|
| Bandgap **target** ± 2 % | 1.834 to 2.157 mA | inside, on unshown terms |
| Bandgap **schematic** MC 3σ | 1.815 to 2.181 mA | inside, on unshown terms |
| Bandgap **post-layout**, resistor re-chosen for 1.0045 V | 1.708 to 2.243 mA | outside |
| Bandgap **post-layout**, 49.3 kΩ | 1.423 to 1.871 mA | outside |
| Bandgap target, on-chip resistor | 1.528 to 2.582 mA | outside |

**Verdict: ± 10 % is not shown.** With the bandgap as measured post-layout it is
not met. With a reference that meets ± 2 % the arithmetic closes with
34 µA to spare at the low end, but the offset, leakage and mirror terms are not
demonstrated.

## 6. Computed numbers

| Quantity | Value |
|---|---|
| V_set nominal | 0.960 V |
| V_set over bandgap target | 0.941 to 0.979 V |
| V_set over post-layout | 0.737 to 0.846 V |
| margin to measured ICMR, low | 200 mV |
| margin to measured ICMR, high | 106 mV |
| divider load on reference | 2.0 uA |
| divider unit length | 368 um |
| divider ratio 3-sigma | 0.073 % |
| offset on V_set | 2.77 % |
| I_ref | 19.47 uA |
| nominal full scale | 1.992 mA |
| leakage term | 0.51 % |
| external R spread | -0.74 % / +0.75 % |
| on-chip length at W = 1 um | 150.6 um |
| on-chip corners at 27 C | -14.76 % / +13.84 % |
| on-chip tt at -40 / 125 C | -2.83 % / +6.11 % |
| on-chip total spread | -17.17 % / +20.79 % |
| full scale, bandgap target | 1.834 to 2.157 mA (inside) |
| full scale, bandgap schematic 3-sigma | 1.815 to 2.181 mA (inside) |
| full scale, bandgap post-layout, resistor retuned | 1.708 to 2.243 mA (outside) |
| full scale, bandgap post-layout, resistor as chosen | 1.423 to 1.871 mA (outside) |
| full scale, bandgap target, on-chip resistor | 1.528 to 2.582 mA (outside) |

## 7. Open for the bias schematic

- A source for the op-amp's 5 µA `ibias`.
- Headroom: at 1.62 V, a 0.96 V sense node leaves 0.66 V for the pass device
  and the PMOS mirror above it.
- Loop stability into the cell bias line (A7).
- Operation and offset over the whole PVT grid (A4).

[bg]: https://github.com/2AMLogic/sky130-bandgap/blob/86af3fd3258612497cf6efeda30b91d5470cc062/README.md
[bgrep]: https://github.com/2AMLogic/sky130-bandgap/blob/86af3fd3258612497cf6efeda30b91d5470cc062/design/block-characterization-report.md
[bgpex]: https://github.com/2AMLogic/sky130-bandgap/blob/86af3fd3258612497cf6efeda30b91d5470cc062/sim/output-voltage-tc-post-layout/records/20261124-181216-d436ab4c.md
[bgmc]: https://github.com/2AMLogic/sky130-bandgap/blob/86af3fd3258612497cf6efeda30b91d5470cc062/sim/monte-carlo-untrimmed/records/20261219-163028-d45bfd82-dr005-qualification.md
[oa]: https://github.com/2AMLogic/sky130-opamp/tree/29f45cb18d762f447667613f4071e363fcca6bef
[oaspec]: https://github.com/2AMLogic/sky130-opamp/blob/29f45cb18d762f447667613f4071e363fcca6bef/spec/target-spec.md
[oamc]: https://github.com/2AMLogic/sky130-opamp/blob/29f45cb18d762f447667613f4071e363fcca6bef/sim/offset-capability/records/campaign-20261009-offset-mc300.md
[oadr2]: https://github.com/2AMLogic/sky130-opamp/blob/29f45cb18d762f447667613f4071e363fcca6bef/spec/decision-records/DR-002-device-sizing.md
[gf]: https://github.com/2AMLogic/gf180-current-dac/tree/3a59d8d4296b3a35c6d0385a7bd5208b2ed54f0f
[gfspec]: https://github.com/2AMLogic/gf180-current-dac/blob/3a59d8d4296b3a35c6d0385a7bd5208b2ed54f0f/spec/target-spec.md
