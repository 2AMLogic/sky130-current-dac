# rtl

Verilog sources.

| File | Contents |
|---|---|
| `dac_digital.v` | 6 + 4 segmentation and the one register bank on `clk` |
| `thermo_decoder.v` | 6-bit to 63-line thermometer decoder, combinational |

Interface: `clk`, `din[9:0]` in; `t_q[62:0]`, `b_q[3:0]` out, one cycle of
latency, no reset. The outputs are X until the first capturing edge. The 6 + 4
split comes from the draft spec; revisit it when issue #1 ratifies.

## Provenance

Both files are byte-identical copies of `rtl/dac_digital.v` and
`rtl/thermo_decoder.v` in
[`2AMLogic/gf180-current-dac`](https://github.com/2AMLogic/gf180-current-dac/tree/3a59d8d4296b3a35c6d0385a7bd5208b2ed54f0f/rtl)
at commit `3a59d8d4296b3a35c6d0385a7bd5208b2ed54f0f` (Apache-2.0). No edits.
