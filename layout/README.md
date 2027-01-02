# layout

Physical verification (DRC/LVS) and its tooling.

## Small matched-array piece (issue #6)

A 4 x 4 block of unit cells with a one-cell dummy ring, one NFET per cell,
drawn to find out whether the tools can draw, check and extract the array.
The cell is the sized current source, 3.8 x 15.2 um
([`sim/unit-cell/RECORD.md`](../sim/unit-cell/RECORD.md)). The piece has **no
cascode and no switches**, and the full 1023-cell array is not drawn. **A clean
small piece says nothing about linearity.**

Latest record:
[`20270102-151640-piece`](records/20270102-151640-piece/record.md)
(DRC, LVS, extracted W/L, cell pitch and area). The earlier
[`20261228-210333-piece`](records/20261228-210333-piece/record.md) is for a
5 x 5 um cell drawn before the source was sized.

| file | what it is |
|---|---|
| `array.json` | the one parameter file (cell W/L, rows, ring) |
| `gen_array.py` | generator; writes the GDS and the LVS reference; `--check` fails when they are stale |
| `array_piece.gds`, `array_piece.spice` | committed output, not to be edited |
| `order_model.py`, `switching_sequence.json` | switching order and model yields, ported from `gf180-current-dac` |
| `verify.py` | DRC, LVS, extraction and negative controls; writes `records/<stamp>-piece/` |
| `toolchain.json`, `toolchain_pin.py` | tool versions and the check of them |
| `records/` | append-only evidence; start at `record.md` |

```bash
uv venv .venv && VIRTUAL_ENV=.venv uv pip install klayout==0.30.14
python3 layout/order_model.py --check       # stdlib only, about 10 s
.venv/bin/python layout/gen_array.py --check
.venv/bin/python layout/verify.py           # also needs klt, KLayout and sky130A; about 3 min
```

### The piece

- Live cells: source to `vss`, gate to `vbn`, drain to `outp` or `outn`.
  Which one is a static split: the first 8 cells of the 4 x 4 "inout-pairs"
  order drive `outp`, the other 8 `outn`. There are no switches or cascode.
- Dummies: source, gate and drain to `vss`. They carry no dummy marker, so
  they extract as devices and take part in LVS.
- Changing `w_um` / `l_um` in `array.json` and regenerating needs no code edit
  (W 1.2 to 50 um, L 0.15 to 50 um). `verify.py` also builds two other sizes.
- The LVS reference comes from the same script as the drawing. LVS therefore
  checks the drawing against the generator's intent, not an independent
  schematic.
