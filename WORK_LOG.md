# Work Log

Merged pull requests and closed issues, maintained by the Guide role.

## Entries

### 2027-01-01

- **PR #39**: Remove the unused live argument from layout make_cell
- **PR #41**: refactor: remove unused imports and PDK root constant
- **PR #40**: Skip SPICE deck generation when checking static-linearity log coverage
- **PR #38**: Remove the unused output directory binding from batch.run_units
- **Issue #33** (closed): Remove the unused live argument from layout make_cell
- **Issue #30** (closed): Remove two unused imports and the unused REPO_ROOT in sim/harness/pdk.py
- **Issue #36** (closed): Skip SPICE deck generation when checking static-linearity log coverage
- **Issue #29** (closed): Remove the unused output directory binding from batch.run_units

### 2026-12-31

- **PR #35**: Add the section 7 SFDR analyzer and a first model-level SFDR
- **Issue #34** (closed): Build the section 7 SFDR analyzer and record a first model-level SFDR

### 2026-12-30

- **PR #31**: flow: derive STA diagnostic requests from the timing baseline
- **PR #28**: Share the KLayout Tools capability check between digital and layout
- **PR #27**: Collect local PVT results directly from executor.map
- **PR #25**: sim: qualify 10-bit static INL/DNL yield under section 6 (issue #24)
- **Issue #13** (closed): Generate STA diagnostic requests from the timing baseline
- **Issue #16** (closed): Share one KLayout Tools capability check between the two runners
- **Issue #20** (closed): Collect local PVT results directly from executor.map
- **Issue #24** (closed): Qualify 10-bit static INL and DNL yield under the ratified section 6 impedance, endpoint and fixed-direction gradient rules

### 2026-12-29

- **PR #17**: spec: state that row 9 is the SFDR floor only; note gaps on rows 2, 6 and 8
- **PR #23**: sim: re-run unit-cell grid and mismatch draws at 3.8 x 15.2 um (#18)
- **PR #21**: Propose the block's power and area budgets (DR-0003)
- **PR #19**: sim: size the unit cell on sky130 data (nfet_01v8 source, 45-point run)
- **PR #12**: feat: verify sky130 corner switching and NFET mismatch
- **Issue #14** (closed): spec: row 9's impedance floor is about half of what row 4 needs
- **Issue #18** (closed): sim: re-run the unit-cell grid and mismatch draws at the recommended 3.8 x 15.2 um source
- **Issue #7** (closed): Set the block's power and area budgets from a netlist and a placed layout
- **Issue #3** (closed): Size the unit current cell at its worst corner on sky130 mismatch data
- **Issue #2** (closed): Run one smoke simulation and one mismatch run on sky130 through sim/harness
- **PR #8**: Propose the sky130 target specification and DR-0001
- **Issue #1** (closed): Take the draft target spec through EE and market review

### 2026-12-28

- **PR #10**: layout: generate a small matched array piece and check it end to end
- **PR #9**: spec: bias chain interfaces, sibling adoption and full-scale budget
- **PR #11**: Port decoder RTL and take it through synthesis and place-and-route on sky130
- **Issue #6** (closed): Generate a small matched array with the switching sequence and check it end to end
- **Issue #5** (closed): Check whether sky130-bandgap and sky130-opamp can bias the array, and write the budget
- **Issue #4** (closed): Port the decoder RTL and take it through synthesis and place-and-route on sky130
