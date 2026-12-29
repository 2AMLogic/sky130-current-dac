# DR-0003: State the scope of rows 2, 6, 8 and 9

- **Status**: RATIFIED (the wording of spec rows 2, 6, 8 and 9; no value
  changes). Effective when the operator ratifies the PR head and it merges.
- **Date**: 2026-12-29
- **Issue**: #14
- **Supersedes**: the wording of rows 2, 6, 8 and 9 as adopted by
  [DR-0001](0001-target-spec.md). Their values, and the rest of DR-0001, stand.
- **Decided by**: pending EE review, market review and operator ratification

## Context

Row 9 (≥ 12.8 MΩ) is derived from SFDR alone. Spec section 6 shows that row 4
needs about 26.2 MΩ per cell even with identical cells: the load term gives
1.020 LSB INL at 12.8 MΩ and 0.499 LSB at 26.2 MΩ (`python3 spec/calc.py`). A
designer reading row 9 alone would size the cell too small. The reviews of PR #8
raised this, and its market review also found rows 2, 6 and 8 to sit below
comparable parts without the spec saying so.

## Decision

No value changes. In [`spec/target-spec.md`](../target-spec.md):

| Row | Added | Where |
|---|---|---|
| 9 | SFDR floor only; row 4 requires at least 26.2 MΩ before mismatch and gradient, above both target and fallback | the row, note N9 |
| 2 | 100 MS/s is below the cited comparable parts | note N2 |
| 6 | 2.000 mA is the bottom of the comparable 2 to 20 mA adjustable range | note N6 |
| 8 | the window assumes 2 mA into 50 Ω; not a general compliance rating | the row, note N8 |

The README table is brought into line with the spec.

## Alternatives considered

- **Raise row 9 to 26.2 MΩ**: not taken. The figure is necessary, not
  sufficient, so a raised bound could be read as securing row 4. It would also
  replace the SFDR derivation with a number that depends on row 4's load term.
  Row 4, graded by spec section 6, already binds.
- **Justify 100 MS/s from an application**: not possible; the repository states
  no application requirement. The gap is stated instead.
- **Add a current trim or range**: a design change, outside issue #14.

## Consequences

- Meeting row 9 at its bound still passes row 9 while row 4 fails. The row now
  says so; the cell must be sized against row 4 (issue #3).
- The comparable-part figures are those cited by the PR #8 market review, not
  re-checked. That review could not reach analog.com, so they rest mainly on the
  DAC900 datasheet, and the ISL5761 is obsolete.

## Evidence

- `python3 spec/calc.py`, load INL section.
- [PR #8](https://github.com/2AMLogic/sky130-current-dac/pull/8) reviews.
