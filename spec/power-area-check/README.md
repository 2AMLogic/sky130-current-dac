# Inputs of the power and area roll-up (issue #7)

| File | What it is |
|---|---|
| `activity.py` | gate-level activity at the section 10 stimulus, then `klt sta` |
| `activity.json`, `sta.request.json`, `sta.report.json` | its output; the report carries its own `provenance` |
| `array.py` | runs `layout/gen_array.py` at the sized source device, and DRC |
| `array.json`, `drc.report.json` | its output; the GDS is scratch and is not committed |

Run on 2026-12-29 with klt `0710e2eb06af`, open_pdks
`f6eeac7dad085ffcc829ccfd721f7b4ce39edcf7`, pip `klayout` 0.30.14. That `klt`
is newer than the pin in `layout/toolchain.json`, because per-pin switching
activity (`constraints.power_activity_pins`) is needed.

A rerun rewrites the outputs in place. Commit changed results only with the
reason. [`../power-area.md`](../power-area.md) says what they do and do not
show.
