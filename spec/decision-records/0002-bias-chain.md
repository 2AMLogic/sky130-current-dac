# DR-0002: Bias chain: divided reference, external resistor, sibling adoption

- **Status**: proposed
- **Date**: 2026-12-28
- **Issue**: #5
- **Decided by**: pending. No README spec row changes, but the record adds a
  bounded external `VREF` and new pin requirements, so ratifying it needs both
  an EE review and a market review of the ratifying head, then the operator.

DR-0001 is proposed in open PR #8, so this record takes the next number.

## Context

[`../bias-interface.md`](../bias-interface.md) tabulates the two siblings at
pinned commits and budgets full scale.

## Decision

1. **`sky130-bandgap`: declined at `86af3fd`.** It needs a 3.3 V rail this
   block does not have, which decides it on its own. Its schematic 3σ accuracy
   and its temperature coefficient fail its own targets, its newest post-layout
   output (1.207 to 1.233 V, superseding the earlier 1.00 V reading) reaches
   above its 1.224 V limit, and it rates no output load. No second bandgap is
   designed here. The block instead takes **`VREF` as a boundary input**. The
   source must hold 1.20 V ± 2 % over its use conditions while sourcing any DC
   current up to **2.6 µA** into the block's `VREF` pin. The divider draws 2.0 µA nominal and up to 2.49 µA
   over PDK corners and temperature. The voltage window is the sibling's own
   target, so a later revision can be adopted without changing the chain (the
   load and supply still have to be met).
2. **`sky130-opamp`: adopted for the bias loop** at
   `29f45cb18d762f447667613f4071e363fcca6bef` (`reuse.lock.json`). The adoption
   is of a schematic-level netlist and is conditional on loop stability with the
   pass-device gate at its output and the sense-node pad in the loop, on enough
   output swing for that gate, on offset over PVT, and on a source for its 5 µA
   `ibias`. It does not drive the array bias line: a PMOS mirror separates that
   line from the loop. `ibias` is a
   second boundary input until a bias schematic decides otherwise.
3. **Divide the reference by 4/5** to 0.960 V, inside the amplifier's common-mode
   window.
4. **Bias resistor off chip**: 49.3 kΩ, ± 0.5 %, ≤ 25 ppm/K, at most 100 nA of
   leakage at its node. `I_ref` is 19.47 µA nominal.

Full scale within ± 10 % is **not shown** by this record.

## Alternatives considered

- **Adopt the bandgap conditionally, as the gf180 sibling did with its own.**
  Rejected: the block has no 3.3 V rail. Its post-layout output would give
  1.884 to 2.171 mA, inside ± 10 % on unshown terms, so accuracy alone does not
  exclude it.
- **External `I_ref` input, no amplifier and no resistor.** Simplest, and it
  drops the offset term. Not chosen: it moves the whole V-to-I problem to the
  integrator. It remains the fallback if the loop cannot be made stable.
- **A loop without an amplifier** (resistor in a source follower). Not chosen:
  the set voltage would then include a transistor Vgs, which moves with process
  and temperature by far more than the ± 10 % allows.
- **On-chip resistor.** Rejected: −18 % / +22 % over corners and temperature.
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
