# DR-0001: Initial target specification

- **Status**: partially RATIFIED (spec rows 1 to 6, 8 and 9, as requirements);
  rows 7 and 10 to 13 proposed. Effective when the operator ratifies the PR
  head and it merges.
- **Date**: 2026-12-28
- **Issue**: #1
- **Decided by**: pending EE review, market review and operator ratification

## Context

The README table was a draft of 13 rows, with supply provisional and four
values OPEN. No schematic, testbench or array model exists in this repository.

## Decision

Adopt [`spec/target-spec.md`](../target-spec.md). Departures from the draft
table and from the gf180 sibling proposal:

| Change | From | To | Reason |
|---|---|---|---|
| Supply and devices | 1.8 V "to be confirmed"; sibling 3.3 V | 1.8 V, `nfet_01v8` sinks | spec section 4: the only probed option that biases at 1.62 V |
| Compliance | OPEN | 0 to 0.15 V below the rail | section 5 headroom table |
| Full-scale nominal | 2 mA (sibling 2.046 mA) | 2.000 mA, I_ref 19.55 µA | symmetric room to the ±10 % limits |
| Yield scoring | point estimate (sibling) | ≤ 20 failures in 10 000 | a count that supports ≥ 99.7 % at 95 % confidence |
| Yield model | ideal cell current sources (sibling) | includes 50 Ω load and finite cell resistance | omitting it hides 1.02 LSB at 12.8 MΩ |
| Gradient direction | random per sample (sibling) | 8 fixed directions, both signs | a die has one direction |
| Gate area | OPEN, sibling 53.6 µm² | still OPEN; estimate 40.6 µm² | one probed geometry is not a sizing |

No README row value is relaxed.

## Alternatives considered

- **1.8 V PMOS**: rejected. Cascode and switch gate bias go below ground at
  1.62 V at the probed geometries.
- **3.3 V with `g5v0d10v5`, or mixed supplies**: rejected. 3.5 to 5 times the
  gate area, a second rail for the array, and level shifters when mixed. It
  remains the route back if the 1.8 V cascode cannot reach 12.8 MΩ.
- **On-chip bias resistor**: rejected; sheet and temperature spread exceed the
  full-scale limit.
- **Narrow the supply to 1.95 V maximum**: not taken here. Row 7 is left open.

## Consequences

- Rows 7, 10, 11, 12 and 13 stay open. Rows 1 to 6, 8 and 9 are marked RATIFIED as
  requirements, with no claim that they are met.
- Row 9 at 1.8 V is unproven; issue #3 may force a different device choice,
  which would need a superseding record.
- Row 4 needs a unit resistance of at least 26.2 MΩ before mismatch and
  gradient, about twice the row 9 floor. This is unproven (issue #3).
- Zero-code current and span are graded by no row.
- The headroom allocation is at 2.00 µA; it is 12.5 mV short of its 0.10 V
  source allowance at the 2.151 µA high-current endpoint (issue #3).
- The full-scale budget depends on a bandgap whose measured post-layout output
  is outside its own target, and on an unbounded amplifier offset (issue #5).

## Evidence

- [`sim/device-op-probe/`](../../sim/device-op-probe/README.md): 15 process and
  temperature corners, bare devices, batch job `klt-sim-18f65eed18cb`.
- `python3 spec/calc.py` reproduces the derived numbers.
