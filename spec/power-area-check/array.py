#!/usr/bin/env python3
"""Placed rectangles for the area estimate (issue #7).

    uv run --with klayout==0.30.14 python3 spec/power-area-check/array.py

Runs layout/gen_array.py at the sized source device (W and L read from
sim/unit-cell/gen.py) as a 32 x 32 block with one dummy ring, DRC-checks it
with `klt drc --deck sky130`, and writes array.json and drc.report.json beside
this file. The GDS is scratch: it is not the block's array (no cascode, no
switches, no array routing, two outputs only).

The `cell_pitch` entries for the cascode and switch are the generator's cell
pitch at their W and L, a proxy for devices nobody has drawn.
"""

import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path[:0] = [str(HERE), str(ROOT / "layout"), str(ROOT / "sim/unit-cell")]

import gen  # noqa: E402
import gen_array  # noqa: E402
from evidence import clean_drc, publish  # noqa: E402

SIDE, RING = 32, 1


def main(fault: str | None = None) -> None:
    cell = gen.CANDIDATES["n18"]
    base = json.loads((ROOT / "layout/array.json").read_text())
    w, l = cell["src"]
    params = dict(base, w_um=w, l_um=l, rows=SIDE, cols=SIDE, dummy_ring=RING)
    layout = gen_array.build(params, fault)
    box = layout.cell(params["top"]).dbbox()
    pitch = {}
    # The generator's narrowest W is 1.2 um; the switch is 1.0 um.
    for name, (dw, dl) in (("src", cell["src"]), ("cas", cell["cas"]), ("sw", cell["sw"])):
        used = max(dw, gen_array.LIMITS["w_um"][0])
        g = gen_array.Geom(dict(base, w_um=used, l_um=dl))
        pitch[name] = {"w_um": dw, "l_um": dl, "w_drawn_um": used,
                       "x_um": round(g.px, 3), "y_um": round(g.py, 3)}
    with tempfile.TemporaryDirectory() as tmp:
        gds = Path(tmp) / "array_piece.gds"
        gen_array.write(layout, gds)
        drc = subprocess.run(["klt", "drc", gds.name, "--deck", "sky130", "--format", "json"],
                             cwd=tmp, capture_output=True, text=True)
        sys.stderr.write(drc.stderr)
        report = clean_drc(drc.returncode, drc.stdout)  # exits before any write
    measured = json.dumps({
        "w_um": w, "l_um": l, "rows": SIDE, "cols": SIDE, "dummy_ring": RING,
        "cells_drawn": (SIDE + 2 * RING) ** 2,
        "bbox_um": [round(box.width(), 3), round(box.height(), 3)],
        "area_um2": round(box.width() * box.height(), 1),
        "drc_exit": drc.returncode, "cell_pitch": pitch,
    }, indent=1) + "\n"
    publish(HERE, {"drc.report.json": report, "array.json": measured})
    print(measured)


if __name__ == "__main__":
    # `--fault drc` is the negative control: it must exit nonzero and write nothing.
    main("drc" if sys.argv[1:] == ["--fault", "drc"] else None)
