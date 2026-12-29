# DR-0003: Power and area budgets

- **Status**: proposed
- **Date**: 2026-12-29
- **Issue**: #7
- **Decided by**: pending. Rows 12 and 13 are spec rows, so ratifying needs an
  EE review and a market review of the ratifying head, then the operator.

## Context

Spec rows 12 (power) and 13 (area) were OPEN. Section 10 fixes both
boundaries. The roll-up and its labels are in
[`../power-area.md`](../power-area.md). The block has a routed decoder, a sized
unit cell (simulated, not drawn) and a small array generator. It has no switch
drivers, bias circuit or block layout.

## Decision

1. **Row 12**: at most **15 mW**, maximum over PVT, at the section 10
   condition. No typical value is graded. The rolled-up maximum is 9.86 mW and
   the typical 6.45 mW; 4.32 mW of the maximum is assumed terms, of which the
   switch drivers are 4.06 mW.
2. **Row 13**: at most **0.35 mm²**, the bounding rectangle of section 10. The
   estimate is 0.248 mm², of which 0.119 mm² is measured rectangles.
3. **Reference term.** Section 10 lists a 3.3 V reference inside the power
   boundary, while DR-0002 (proposed) takes `VREF` as a boundary input. The
   boundary is not changed here. 0.18 mW is reserved for a reference in the
   total, and the `VREF` divider current is counted as well.

No other row changes. No fallback or stretch value is proposed.

## Why these values

- About 4.4 mW of the maximum is the output current that rows 6 and 7 already
  imply, so the budget leaves about 10.6 mW for everything else against a
  rolled-up 5.5 mW. The margin (1.5 × on the total) is judgement. It is there
  mainly for the drivers: their term can grow by about 2.2 × before the row
  fails.
- The area value lets the overhead factor on the listed blocks reach 2.1
  against the 1.5 assumed. That is judgement, not data: no block has been
  floorplanned.

## Alternatives considered

- **Keep both rows OPEN until drivers and a floorplan exist.** Rejected: a
  proposed ceiling gives those designs a number to meet. Ratification can wait.
- **Set the budgets at the rolled-up figures.** Rejected: nearly half of the
  power maximum outside the output current, and over half of the area, rests on
  assumed or estimated terms.
- **Take the sibling's 30 mW.** Rejected: it is for a 3.3 V supply and another
  PDK.

## Consequences

- Meeting either row is **not shown**. Row 12 needs a simulation with drivers
  and bias; row 13 needs a DRC-clean, LVS-matched block layout.
- A resized source device (issue #18) changes the area estimate; the tests
  fail until the array rectangle is regenerated.
- The power figure depends on the two load currents summing to at most 2.2 mA,
  which no row grades (section 6).
- A change to either value after ratification needs a superseding record.
