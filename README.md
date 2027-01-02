# sky130-current-dac

A current-output digital-to-analog converter on the [sky130](https://github.com/google/skywater-pdk) open PDK,
designed by AI agents driving
[klayout-tools](https://github.com/2AMLogic/klayout-tools) and the open-source
flow — cocotb + Icarus and Yosys/OpenROAD on the digital side, xschem + ngspice
on the analog side.

It is meant to turn a 10-bit number into a proportional output current by
switching an array of small, equal current sources to one of two outputs. It is
the sky130 version of
[`gf180-current-dac`](https://github.com/2AMLogic/gf180-current-dac).

## Status

```
Area (measured, post-layout): not yet measured
Design stage: spec
```

<!-- The two fields above are correct as they stand for a repo where nothing is
     built yet, so there is nothing to fill in here — only to keep current. They
     are a fixed-location summary a chip-level integrator reads without parsing
     the prose below, so the keys, their spelling, and their order do not change.

     Area (measured, post-layout): the as-built area of a DRC-clean,
     LVS-matched layout, as a number with units (e.g. 1.059 mm²), taken from
     this repo's own committed measurement. Never a target, a plan, or an
     estimate — the ratified bound is the AREA row of the target-specification
     table below. Until a layout exists, the literal "not yet measured".

     Design stage: exactly one token, from this ladder, in order —
     spec | schematic-sim | layout-DRC-LVS-clean | extracted-verified | silicon
     — describing what this repo has produced and recorded evidence for, never
     what it is aiming at. One token; not a range, not a hedge, not prose. -->

**Specification phase, with a digital baseline.** The 6 + 4 decoder RTL is
ported, and it has been synthesized, routed and checked on sky130 under
provisional pin order and boundary timing ([`flow/README.md`](flow/README.md)).
Nothing has been taped out or measured.

**Analog bring-up.** The harness runs a cascoded-source smoke bench across
sky130 process, temperature and supply corners. A separate seeded NFET
experiment measures how instance multiplicity affects current mismatch.
The unit cell is sized in schematic simulation
([record](sim/unit-cell/RECORD.md)); block layout is still pending. `layout/`
holds a 4 × 4 piece of the sized current source, without cascode or switches,
that passes DRC and LVS ([layout notes](layout/README.md)). It supports no
linearity claim. [Simulation
records and reproduction commands](sim/README.md)

**Static linearity (10-bit, 6 + 4).**
[Qualification record](sim/static-linearity/RECORD.md). A **model** with
independent cell mismatch and an **assumed** gradient meets the section 6 yield
rule in all 720 conditions (at most 9 failures in 10 000; limit 20). It is not
a circuit simulation of the array and includes no layout effects. The record
reports the separate schematic check of the model's static transfer.

**SFDR (first model result, not row 5 compliance).**
[Record](sim/sfdr/RECORD.md). A **model** of static code levels with 100 ps
edges, one seeded array, an assumed gradient and the simulated one-cell DC
resistance gives:

| Tone bin | 0 dBFS | −6 dBFS |
|---|---|---|
| 461 (45.02 MHz) | 73.9 dBc | 66.9 dBc |
| 103 (10.06 MHz) | 78.3 dBc | 69.1 dBc |

These are set mainly by 10-bit quantization. The model omits switching
glitches, circuit settling and layout effects, so it does not show that the
ratified 60 dBc is met.

**Not being built yet, and what it waits on:**

- **The reference voltage and the bias amplifier.** The proposed
  [DR-0002](spec/decision-records/0002-bias-chain.md) adopts
  [`sky130-opamp`](https://github.com/2AMLogic/sky130-opamp) for the loop and
  declines [`sky130-bandgap`](https://github.com/2AMLogic/sky130-bandgap) at
  its current state, taking `VREF` as an input. This repo does not design a
  second one of either. Full scale within ± 10 % is
  [not shown](spec/bias-interface.md).
- **The full array layout.** No 1023-cell layout exists, so no linearity number
  includes extracted gradients or IR drop.
- **A row 5 SFDR result.** It needs a circuit transient over PVT and mismatch,
  with the section 7 convergence check. None has been run.
- **An output filter or an output buffer.** Not this block.

## Built agent-native

Every specification, decision record, testbench, and line of documentation in
this repo is produced by AI agents working from a ratified spec and an
append-only evidence trail — not human-authored work that agents merely
assisted with. Verification is the product: every claim traces to a recorded
result. Where the agents hit friction with the open-source tooling — most often
[klayout-tools](https://github.com/2AMLogic/klayout-tools) — that friction gets
filed as a public issue against the tool itself, so the fix benefits everyone
using sky130, not just this repo.

## Target specification (partially ratified; nothing shown to be met)

The testable version of this table, with its evidence and open items, is
[`spec/target-spec.md`](spec/target-spec.md). Where they differ, the spec file
governs. It marks rows 1 to 6, 8 and 9 as ratified requirements; the other rows
are still proposed.

| Parameter | Target | Stretch | Source |
|---|---|---|---|
| Resolution | 10 bits | 12 bits | [`gf180-current-dac` proposed spec](https://github.com/2AMLogic/gf180-current-dac/blob/3a59d8d4296b3a35c6d0385a7bd5208b2ed54f0f/spec/target-spec.md) (fallback 8 bits) |
| Update rate | 100 MS/s; below comparable parts ([note N2](spec/target-spec.md#2-parameter-table)) | 200 MS/s | same (fallback 50 MS/s) |
| Segmentation | 6 bits unary + 4 bits binary | — | same; architecture choice, does not depend on the process |
| INL and DNL, simulated with mismatch | ≤ 0.5 LSB in ≥ 99.7 % of samples | ≤ 0.25 LSB | same (fallback ≤ 1 LSB) |
| SFDR near 0.45 × update rate, simulated | ≥ 60 dBc | ≥ 70 dBc | same (fallback ≥ 50 dBc) |
| Full-scale current | 2.000 mA nominal (1.8–2.2 mA) per output, into 50 Ω; bottom of the comparable parts' 2–20 mA range | — | same |
| Supply | 1.8 V ± 10 % (1.62–1.98 V), −40 °C to 125 °C | — | Same as `sky130-opamp`. The sibling runs at 3.3 V; [spec §4](spec/target-spec.md#4-device-polarity-and-supply) chooses 1.8 V devices. The supply row is still proposed |
| Output compliance | 0 to 0.15 V below the load rail; assumes 2 mA into 50 Ω, not a general compliance rating | — | same value; re-derived at 1.62 V ([spec §5](spec/target-spec.md#5-headroom-and-compliance)) |
| Output impedance of one LSB cell (DC) | ≥ 12.8 MΩ, SFDR floor only; INL/DNL requires at least 26.2 MΩ before mismatch and gradient (fallback ≥ 4.04 MΩ) | ≥ 40.4 MΩ | same spec §5; the floor follows from 60 dBc, 50 Ω and 1023 cells, not from the process |
| Current mismatch of one cell | ≤ 0.50 % (1 σ), source device alone, worst corner | — | same spec §4 |
| Gate area of one cell | OPEN. Sibling value 53.6 µm² | — | same spec; re-derive from sky130 mismatch data (issue #3) |
| Power at full scale, 100 MS/s | ≤ 15 mW maximum, proposed ([DR-0003](spec/decision-records/0003-power-area.md)); sibling budget 30 mW at 3.3 V | — | [`spec/power-area.md`](spec/power-area.md) |
| Area | ≤ 0.35 mm², proposed ([DR-0003](spec/decision-records/0003-power-area.md)) | — | [`spec/power-area.md`](spec/power-area.md); no sibling target exists |

`OPEN` means no value is proposed yet. A sibling value is quoted to show what
has to be re-derived; it is not a target of this repo. The sibling's spec is
itself proposed, not ratified.

A change to a ratified row goes through a decision record and review. A
separate EE reviewer and a separate market reviewer, neither the author of the
PR or of the design, read centrally pinned
instructions and record their reviews against the PR's current head; the
operator then ratifies, and the `2am/ratification` status turns green. The
review instructions are not stored in this repo, and a new push to the PR
starts the reviews over.

## Repo layout

```
design/        schematics (xschem)
flow/          synthesis + place-and-route (Yosys, OpenROAD)
layout/        physical verification (DRC/LVS) + its tooling; artifact locations set by the adopted flow
measurements/  silicon characterization (empty until tape-out)
rtl/           Verilog sources
sim/           analog testbenches + PVT corner results
spec/          ratified spec + decision records
verification/  cocotb testbenches
WORK_PLAN.md   backlog snapshot from GitHub labels
WORK_LOG.md    merged pull requests and closed issues
```

## License

Apache License 2.0 — see [LICENSE](LICENSE).
