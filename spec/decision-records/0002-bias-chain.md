# DR-0002: Bias chain: divided reference, external resistor, sibling adoption

- **Status**: proposed
- **Date**: 2026-12-28
- **Issue**: #5
- **Decided by**: pending review and operator ratification. No spec row or bound
  changes, but the block boundary does (a `VREF` input); a reviewer who reads
  that as a bound should ask for the market review too.

DR-0001 is proposed in open PR #8, so this record takes the next number.

## Context

[`../bias-interface.md`](../bias-interface.md) tabulates the two siblings at
pinned commits and budgets full scale.

## Decision

1. **`sky130-bandgap`: declined at `86af3fd`.** Its post-layout output is
   1.002 to 1.007 V at 27 °C against a 1.176 to 1.224 V target, its 3σ accuracy
   and temperature coefficient fail, it needs a 3.3 V rail this block does not
   have, and it rates no output load. No second bandgap is designed here. The
   block instead takes **`VREF` as a boundary input**, required to be
   1.20 V ± 2 % over its use conditions, with 2 µA of divider load. That is the
   sibling's own target, so a later revision can be adopted without changing the
   chain (the load and supply still have to be met).
2. **`sky130-opamp`: adopted for the bias loop** at
   `29f45cb18d762f447667613f4071e363fcca6bef` (`reuse.lock.json`). The adoption
   is of a schematic-level netlist and is conditional on stability into the
   bias line, offset over PVT, and a source for its 5 µA `ibias`. `ibias` is a
   second boundary input until a bias schematic decides otherwise.
3. **Divide the reference by 4/5** to 0.960 V, inside the amplifier's common-mode
   window.
4. **Bias resistor off chip**: 49.3 kΩ, ± 0.5 %, ≤ 25 ppm/K, at most 100 nA of
   leakage at its node. `I_ref` is 19.47 µA nominal.

Full scale within ± 10 % is **not shown** by this record.

## Alternatives considered

- **Adopt the bandgap conditionally, as the gf180 sibling did with its own.**
  Rejected: the post-layout output puts full scale outside ± 10 %, and the
  block has no 3.3 V rail.
- **External `I_ref` input, no amplifier and no resistor.** Simplest, and it
  drops the offset term. Not chosen: it moves the whole V-to-I problem to the
  integrator. It remains the fallback if the loop cannot be made stable.
- **A loop without an amplifier** (resistor in a source follower). Not chosen:
  the set voltage would then include a transistor Vgs, which moves with process
  and temperature by far more than the ± 10 % allows.
- **On-chip resistor.** Rejected: −17 % / +21 % over corners and temperature.
- **Divide by 3/4.** See section 3 of the interface document.

## Consequences

- The block gains pins for `VREF`, `ibias` and the resistor node.
- A 3.3 V rail is not needed.
- Adoption of the bandgap is revisited when sky130-bandgap
  [#956](https://github.com/2AMLogic/sky130-bandgap/issues/956),
  [#1000](https://github.com/2AMLogic/sky130-bandgap/issues/1000),
  [#1001](https://github.com/2AMLogic/sky130-bandgap/issues/1001) and
  [#1002](https://github.com/2AMLogic/sky130-bandgap/issues/1002) are resolved.
- The amplifier adoption is revisited on
  [sky130-opamp#613](https://github.com/2AMLogic/sky130-opamp/issues/613) and
  [#614](https://github.com/2AMLogic/sky130-opamp/issues/614).
