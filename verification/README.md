# verification

cocotb testbenches. Recorded results are append-only evidence.

## Digital regression (issue #4)

`functional/test_dac_digital.py`, run by `klt functional-verification`
(cocotb 2.0.1, Icarus 13.0). It applies all 1,024 codes in order and checks
`t_q[i] == (din[9:4] > i)` and `b_q == din[3:0]`; that both buses hold the
previous code 1 ns before the capturing rising edge and the new one 1 ns after
it; that each of the 63 major carries flips exactly one thermometer line; and
codes 0 and 1023 against literals.

| Netlist | Request | Verdict |
|---|---|---|
| RTL | `functional/rtl.request.json` | pass, 2/2 |
| Synthesized sky130 netlist | `functional/synth.request.json` | pass, 2/2 |
| Routed as-built netlist | `functional/asbuilt.request.json` | pass, 2/2 |

All three are **zero-delay functional runs**. No SDF is annotated, so none of
them says anything about timing; timing is static analysis, in
[`../flow/README.md`](../flow/README.md).

Mutation (`functional/mutation.proposals.json`): `assign t[i] = (code > i);`
becomes `(code > i) && (i != 0)`, which sticks `t[0]` low. Recorded verdict in
`functional/mutation.report.json`: `killed_count: 1`, `survived_count: 0`,
killed by `test_all_codes_and_major_carries`.

The pull-request workflow runs the RTL row's sources and testbench with cocotb
alone (`functional/run_rtl.py`); that run is a check, not a recorded verdict.

## Routed netlist checks (issue #4)

- `lvs/`: `klt extract` with standard cells abstracted, then `klt lvs` against
  the as-built Verilog. `status: match`, `power_connectivity.status: match`.
  This establishes placed-and-routed connectivity, not device-level LVS. The
  graded supply pins are `VPWR`, `VGND` and `VPB`; `VNB` (substrate) is not in
  the graded set.
- `erc/`: `klt erc` with the spec generated from the P&R report.
  `erc_status: clean`, no findings (so zero `missing_tie`), one island each for
  `VDD` and `VSS`. The only tie the spec checks is the n-well tap to `VDD`; the
  substrate tie to `VSS` is not checked. No antenna level is graded
  (`--findings-only`), so the report's `status` is `not_checked`.
