# Bias chain: sibling interfaces and full-scale budget

- **Status**: proposed (issue #5). Decisions are in
  [DR-0002](decision-records/0002-bias-chain.md). No spec row is changed.
- **Date**: 2026-12-28
- **Evidence**: reading and arithmetic. No bias schematic exists and nothing
  here is a simulation of this block's chain. No silicon figure exists for
  this block or either sibling.
- **Reproduce**: `python3 spec/bias_budget.py`;
  `python3 spec/bias_budget.py --check` confirms the numbers table in section 6
  matches the script, and that the script's resistor extremes and divider load
  match the committed ngspice corners (all 15 must be present and passing) in
  [`bias-check/r_high_po.report.json`](bias-check/r_high_po.report.json).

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
| B2 | Bandgap output, post-layout | 1.176 to 1.224 V | **Post-layout** 1.227 to 1.229 V at 27 °C; 1.207 to 1.233 V over −40 to 125 °C, 15 process and supply corners at 3.3 V ([record][bgpex], which supersedes the 1.00 V figures the sibling README still quotes) | conflicts (top is 9 mV high) |
| B3 | Bandgap 3σ accuracy | the target window | **Schematic** mismatch MC: mean ± 3σ spans 1.164 to 1.238 V ([record][bgmc]) | conflicts |
| B4 | Bandgap temperature coefficient | inside the ± 2 % term | **Schematic** 142 to 159 ppm/°C ([README][bg]) and **post-layout** 105 to 125 ppm/°C ([record][bgpex]), target < 50 | conflicts |
| B5 | Bandgap supply | 1.8 V ± 10 % | **Target** 3.3 V ± 10 %; 1.8 V variant not implemented ([README][bg], [report][bgrep] row 5d) | conflicts |
| B6 | Bandgap load | up to 2.49 µA DC over corners (the divider; 2.0 µA nominal). Require the source to supply up to 2.6 µA into `VREF` | No output-load row in the ratified table ([README][bg]) | unknown |
| B7 | Bandgap stability with that load | stable | not found | unknown |
| B8 | Bandgap current draw | a power budget this repo does not have | **Target** Iq < 50 µA ([README][bg]) | unknown |
| A1 | Op-amp supply and temperature | 1.62 to 1.98 V, −40 to 125 °C | **Target** 1.8 V ± 10 %, −40 to 125 °C ([spec][oaspec] §1) | fits |
| A2 | Op-amp input range, undivided | 1.176 to 1.224 V | **Schematic** common-mode window over 45 points: 0.7408 to 1.0853 V ([spec][oaspec], input common-mode row) | conflicts |
| A3 | Op-amp input range, divided by 4/5 | 0.941 to 0.979 V | same window; also inside the 0.888 to 1.024 V **target** | fits |
| A4 | Op-amp offset | bounded over supply and temperature | **Schematic** \|mean\| + 3σ 26.59 mV, at 27 °C and 1.8 V only, on the earlier DR-007 widths ([record][oamc]) | unknown |
| A5 | Op-amp output range | the gate voltage of the pass device; no bias schematic, so not known | **Schematic** unity-buffer swing 0.254 to 1.203 V at SS, −40 °C, 1.62 V into 2 pF ([spec][oaspec], output swing row) | unknown |
| A6 | Op-amp bias current | a source for `ibias` | **Takes an external 5 µA**; it does not make its own ([DR-002][oadr2]) | conflicts |
| A7 | Op-amp stability | stable in the loop of section 3: output loaded by the pass-device gate, sense node loaded by a pad | **Schematic** phase margin ≥ 60° stated only into 2 pF ([spec][oaspec]) | unknown |
| A8 | Op-amp PSRR and noise in this loop | no requirement set | benched in unity gain only ([spec][oaspec]) | unknown |

**What the amplifier drives.** The amplifier output drives only the gate of an
NMOS pass device (plus any compensation). The pass device's source is the sense
node, on top of `R_set`, and that node is the feedback to the amplifier. Its
drain current goes through a PMOS mirror into a diode-connected NMOS, whose gate
is the array bias line. So:

- **Direct output load**: the pass-device gate. Unsized, so unknown.
- **In the loop**: the sense node, with pad and board capacitance. Unknown.
- **Outside the loop**: the array bias line, of order 0.5 nF (about 1033 gates
  of about 54 µm², the gf180 cell area, at about 8 fF/µm²; an order of
  magnitude, not an extraction). The PMOS mirror separates it from the
  amplifier. It sets how fast the bias line settles, not what the amplifier
  drives.

**Output range (A5).** An NMOS pass gate sits at the sense voltage plus its Vgs.
From 0.96 V, the published 1.203 V upper edge leaves about 0.24 V for Vgs at
that corner. This may become a conflict once the device is sized. The sibling's
own diagnostic attributes the unity-buffer edges partly to the input stage, so
the figure is not a pure output-stage limit.

### Needs filed on the siblings

| Need | Issue |
|---|---|
| B5: run from 1.8 V, or record that it will not | [sky130-bandgap#1000](https://github.com/2AMLogic/sky130-bandgap/issues/1000) |
| B6: state the DC load `vref` may drive | [sky130-bandgap#1001](https://github.com/2AMLogic/sky130-bandgap/issues/1001) |
| B2: publish the current post-layout output | [sky130-bandgap#1002](https://github.com/2AMLogic/sky130-bandgap/issues/1002) |
| B3: 3σ accuracy (already tracked) | [sky130-bandgap#956](https://github.com/2AMLogic/sky130-bandgap/issues/956) |
| A7: capacitive load range (filed for a direct 0.5 nF load, which the topology above does not impose) | [sky130-opamp#613](https://github.com/2AMLogic/sky130-opamp/issues/613) |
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
- **With the post-layout bandgap** the set voltage would be 0.966 to 0.986 V,
  inside both the measured and the target windows.
- **Load on the reference**: 2.0 µA nominal; 1.60 to 2.49 µA over the VREF
  window and the PDK corners `ss_ll` to `ff_hh`, −40 to 125 °C. The source
  must be able to supply up to 2.6 µA into the `VREF` pin. Not known to be allowed (B6).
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
| `ss` / `ff` transistor corner (poly width) | about −1.1 % / +1.1 % on top of `ll` / `hh` | `parameters_fet_{ss,ff}.spice`: `sw_polycd` ±5.5e-9 |
| `tt`, −40 / 125 °C (from 27 °C) | −2.83 % / +6.11 % | `models_resistors.spice`: body `tc1` 0.514e-3, `tc2` 0.122e-5, `tnom` 30; head has none |
| `ss_ll` to `ff_hh`, −40 to 125 °C | −18.07 % / +22.14 % (40.39 to 60.21 kΩ) | all of the above |

These figures, and the divider load, were checked against ngspice-47 over `tt`,
`ll`, `hh`, `ss_ll` and `ff_hh` at −40, 27 and 125 °C
([request](bias-check/r_high_po.request.json),
[report](bias-check/r_high_po.report.json)). The older `libs.tech/ngspice/r+c/`
corner files give ± 12.5 % on the same resistor, which does not change the
answer.
`res_xhigh_po` is worse: its body coefficient is −2.47e-3 /K.

External part, as the gf180 sibling requires: ± 0.5 % initial and ≤ 25 ppm/K,
which is −0.74 % / +0.75 % in resistance.

**Off chip.** With the on-chip resistor the budget below gives 1.511 to
2.611 mA, far outside ± 10 %. A trim could recover it, but no trim circuit or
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
| Bandgap **post-layout**, resistor re-chosen for 1.228 V | 1.848 to 2.131 mA | inside, on unshown terms |
| Bandgap **post-layout**, 49.3 kΩ | 1.884 to 2.171 mA | inside, on unshown terms |
| Bandgap target, on-chip resistor | 1.511 to 2.611 mA | outside |

**Verdict: ± 10 % is not shown.** With a reference that meets ± 2 % the
arithmetic closes with 34 µA to spare at the low end. The post-layout bandgap
figures also land inside (29 µA to spare at the top), although their upper end
is above the ± 2 % window. Those figures cover process and supply corners and
temperature, not mismatch. In every case the offset, leakage and mirror terms
are not demonstrated.

## 6. Computed numbers

| Quantity | Value |
|---|---|
| V_set nominal | 0.960 V |
| V_set over bandgap target | 0.941 to 0.979 V |
| V_set over post-layout | 0.966 to 0.986 V |
| margin to measured ICMR, low | 200 mV |
| margin to measured ICMR, high | 106 mV |
| divider load on reference, nominal | 2.0 uA |
| divider load over VREF window and corners | 1.60 to 2.49 uA |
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
| on-chip total spread | -18.07 % / +22.14 % |
| full scale, bandgap target | 1.834 to 2.157 mA (inside) |
| full scale, bandgap schematic 3-sigma | 1.815 to 2.181 mA (inside) |
| full scale, bandgap post-layout, resistor retuned | 1.848 to 2.131 mA (inside) |
| full scale, bandgap post-layout, resistor as chosen | 1.884 to 2.171 mA (inside) |
| full scale, bandgap target, on-chip resistor | 1.511 to 2.611 mA (outside) |

## 7. Open for the bias schematic

- A source for the op-amp's 5 µA `ibias`.
- Headroom: at 1.62 V, a 0.96 V sense node leaves 0.66 V for the pass device
  and the PMOS mirror above it.
- Loop stability with the pass gate and the sense-node pad capacitance (A7),
  and settling of the cell bias line outside the loop.
- Pass-device Vgs against the amplifier's output swing (A5).
- Operation and offset over the whole PVT grid (A4).

[bg]: https://github.com/2AMLogic/sky130-bandgap/blob/86af3fd3258612497cf6efeda30b91d5470cc062/README.md
[bgrep]: https://github.com/2AMLogic/sky130-bandgap/blob/86af3fd3258612497cf6efeda30b91d5470cc062/design/block-characterization-report.md
[bgpex]: https://github.com/2AMLogic/sky130-bandgap/blob/86af3fd3258612497cf6efeda30b91d5470cc062/sim/output-voltage-tc-post-layout/records/20261227-191637-333be490.md
[bgmc]: https://github.com/2AMLogic/sky130-bandgap/blob/86af3fd3258612497cf6efeda30b91d5470cc062/sim/monte-carlo-untrimmed/records/20261219-163028-d45bfd82-dr005-qualification.md
[oa]: https://github.com/2AMLogic/sky130-opamp/tree/29f45cb18d762f447667613f4071e363fcca6bef
[oaspec]: https://github.com/2AMLogic/sky130-opamp/blob/29f45cb18d762f447667613f4071e363fcca6bef/spec/target-spec.md
[oamc]: https://github.com/2AMLogic/sky130-opamp/blob/29f45cb18d762f447667613f4071e363fcca6bef/sim/offset-capability/records/campaign-20261009-offset-mc300.md
[oadr2]: https://github.com/2AMLogic/sky130-opamp/blob/29f45cb18d762f447667613f4071e363fcca6bef/spec/decision-records/DR-002-device-sizing.md
[gf]: https://github.com/2AMLogic/gf180-current-dac/tree/3a59d8d4296b3a35c6d0385a7bd5208b2ed54f0f
[gfspec]: https://github.com/2AMLogic/gf180-current-dac/blob/3a59d8d4296b3a35c6d0385a7bd5208b2ed54f0f/spec/target-spec.md
