# flow

Synthesis and place-and-route recipes (Yosys, OpenROAD), driven through klt.

## Structural power delivery (T1 item 11)

**Every `klt place-and-route` request in this directory carries a `power`
block, and every digital claim built on one is gated on three reads, not
one.** Without `request.power`, `klt place-and-route` still reaches
`target_stage: "route"` and reports `status: "ok"` having run no `tapcell`,
no `global_connect`, no `pdngen` and no filler placement — the routed DEF
has no `SPECIALNETS` section at all, and gate-level LVS still reports
`match`, because a signal-only compare has nothing to say about power. That
is the exact shape `sky130-fpga#41` and `sky130-usb2-phy#59` shipped with.

**`power.row_rail.emitted: true` in a response is not evidence of a PDN
either.** It is a `sky130_fd_sc_hd`-only routing-obstruction fallback
(klayout-tools issue #1442): a real, drawn row-rail shape that keeps the
router from treating a standard cell's own `VPWR`/`VGND` rail as open space
even when `request.power` was omitted entirely. It draws no strap grid, runs
no `tapcell`, and inserts no filler — `emitted: true` only means the
fallback fired, never that a PDN exists.

The three gates, and where each is read:

1. **`power.pdn: true`** in the P&R response, with a named tapcell master.
2. **`power_connectivity.status: "match"`** in a `klt lvs` response — which
   requires `reference.form: "gate-level-verilog"`, the only reference form
   for which `klt lvs` runs the power/ground half of the compare at all.
   Gate on **both** `status` and `power_connectivity.status`; the exit code
   reflects the signal verdict only.
3. **A `klt erc` supply read** declaring `power_net`/`ground_net` as
   `"kind": "supply"` over every strap layer, reporting one electrical
   island per supply and zero `missing_tie`.

## Digital baseline (issue #4)

```sh
flow/run.sh                  # regenerate everything, then gate it
python3 -I flow/check.py     # gate the committed reports only
```

`run.sh` runs `klt synthesize` -> `place-and-route` -> `sta` -> the regression
-> `extract`/`lvs`/`erc`, with the klt commit pinned in
[`../layout/toolchain.json`](../layout/toolchain.json). A rerun rewrites the
records in place: commit changed results only together with the reason.

`request-sta.json` is the only tracked timing request. `run.sh` derives
`request-sta-early0.json` and `request-sta-arrival.json` from it with
[`sta_variants.py`](sta_variants.py) and deletes them on exit. To replay one
timing run on its own, generate them (they are gitignored and go stale when the
baseline changes, so regenerate before each use):

```sh
python3 -I flow/sta_variants.py
pin="$(python3 -I -c 'import json;print(json.load(open("layout/toolchain.json"))["klt_install"])')"
uvx --python 3.13 --from "$pin" --with klayout==0.30.14 \
  klt sta flow/request-sta-early0.json --pdk sky130A \
  --work-dir flow/build/sta-early0 --format json > flow/build/sta-early0.report.json
```

Use `sta-arrival` in place of `sta-early0` for the per-pin run, then
`python3 -I flow/arrivals.py flow/build/sta-arrival.report.json flow/build/arrivals.csv`.

Recorded with: PDK sky130A, open_pdks
`f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`; library `sky130_fd_sc_hd`; Yosys
0.67+post; OpenROAD `26Q3-1510-g6cb3f2b704`; Icarus 13.0; cocotb 2.0.1;
KLayout 0.30.14. Every report carries its own `provenance` block.

| Artifact in `results/` | What it is |
|---|---|
| `dac_digital_synth.v`, `synth.report.json` | synthesized netlist |
| `dac_digital.def`, `dac_digital.gds` | routed geometry |
| `dac_digital.asbuilt.v` | netlist of that geometry (with clock tree and buffers) |
| `dac_digital.spef` | wire parasitics of that geometry |
| `par.report.json` | P&R response |
| `sta.report.json`, `sta-early0.report.json` | timing on the routed geometry |
| `arrivals.csv`, `arrivals.summary.txt`, `sta-arrival.report.json.gz` | per-pin clock-to-output |

### Constraints and boundary model (all provisional)

- Clock: 10.0 ns on `clk`, propagated through the routed clock tree in the
  timing runs. No clock uncertainty or derate is applied.
- Inputs: `input_delay_ns: 3.0` on all ten `din` bits. One number, so it is
  both the latest arrival (setup) and the **earliest** arrival (hold): the
  source is assumed not to change `din` sooner than 3.0 ns after the edge.
- Outputs: `output_delay_ns: 3.0` on all 67 outputs, likewise for both checks.
  Setup requires arrival by 7.0 ns. The hold side requires arrival later than
  -3.0 ns, so it cannot fail and says nothing about a receiver's hold time.
- `clk` is driven by `sky130_fd_sc_hd__buf_2`; `din` transition 0.1 ns; 0.02 pF
  on every output, standing in for a switch-driver gate that does not exist yet.
  P&R itself does not take the transition and load values; `sta` does.
- Wire model: `klt extract` SPEF at the nominal interconnect corner only. No
  min/max RC corner is run.
- P&R also sets `max_fanout: 10`. Without it a decoder net exceeded the
  library's max transition at `ss_n40C_1v60`.

### Results

Route: completed, 0 router DRC violations, 0 antenna violations, die 7629 um2.

Timing on the routed geometry (`request-sta.json`), every data endpoint
constrained (`constraint_completeness: complete`), no failing path, no max
transition violation:

| Liberty corner | Worst setup slack (ns) | Worst hold slack (ns) |
|---|---|---|
| `ss_n40C_1v60` | 5.203 | 2.371 |
| `ss_100C_1v60` | 5.473 | 2.455 |
| `tt_025C_1v80` | 6.186 | 2.700 |
| `ff_n40C_1v95` | 6.457 | 2.793 |
| `ff_100C_1v95` | 6.460 | 2.790 |

**Failing paths under other assumptions.**

- Those hold margins rest on the 3.0 ns earliest input arrival. With the
  earliest arrival at 0 ns instead (`request-sta-early0.json`), hold fails at
  all five corners: 26 to 31 endpoints, worst -0.629 ns at `ss_n40C_1v60`
  (`din[9]` to `t_q[31]`'s flop). Setup is unchanged. The clock tree delay is
  not covered by the input data paths, so integration must either guarantee an
  input hold time or have the flow repair these paths.
- The P&R report's own sweep covers every Liberty corner of the library. Its
  worst setup slack is -0.270 ns at `ss_n40C_1v28`, a 1.28 V corner far below
  the draft 1.62 V minimum supply.

### Pin order and arrival spread

All 67 outputs are on the south edge, `b_q[0..3]` then `t_q[0..62]` by
increasing x. `clk` and `din` are on the north edge. This order is provisional;
change the lists in `io.pin_constraints` of `request-par.json` for issue #6.

Time from the rising edge at the `clk` port to each output pin, under the load
and transition conditions above (`results/arrivals.csv` has every pin):

| Corner | Edge | Earliest (ns) | Latest (ns) | Spread (ns) |
|---|---|---|---|---|
| `ss_n40C_1v60` | rise | 1.651 `t_q[45]` | 1.749 `b_q[2]` | 0.098 |
| `ss_n40C_1v60` | fall | 1.401 `t_q[56]` | 1.436 `t_q[31]` | 0.035 |
| `ss_100C_1v60` | rise | 1.455 `t_q[45]` | 1.527 `b_q[2]` | 0.072 |
| `ss_100C_1v60` | fall | 1.335 `t_q[56]` | 1.379 `b_q[2]` | 0.044 |
| `tt_025C_1v80` | rise | 0.769 `t_q[45]` | 0.814 `b_q[2]` | 0.046 |
| `tt_025C_1v80` | fall | 0.708 `t_q[56]` | 0.731 `b_q[2]` | 0.023 |
| `ff_n40C_1v95` | rise | 0.508 `t_q[45]` | 0.543 `b_q[2]` | 0.034 |
| `ff_n40C_1v95` | fall | 0.467 `t_q[56]` | 0.483 `b_q[2]` | 0.016 |
| `ff_100C_1v95` | rise | 0.509 `t_q[45]` | 0.540 `b_q[2]` | 0.031 |
| `ff_100C_1v95` | fall | 0.490 `t_q[56]` | 0.510 `b_q[2]` | 0.020 |

These are digital pin arrivals at the driver boundary. They say nothing about
the analog switching transient, and the final array order and loads may move
them.
