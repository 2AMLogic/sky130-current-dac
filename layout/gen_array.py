#!/usr/bin/env python3
"""Generate the small matched-array piece from layout/array.json.

    python3 layout/gen_array.py            # write array_piece.gds and .spice
    python3 layout/gen_array.py --check    # exit 1 if the committed files are stale
    python3 layout/gen_array.py --params P --out DIR [--fault F]   # scratch builds

Needs the pip `klayout` package (version in layout/toolchain.json). No PDK.

One NFET per cell. A rows x cols block of live cells inside `dummy_ring` rings
of dummy cells. Live cells: source to vss, gate to vbn, drain to one of two
output rails. Dummies: source, gate and drain all to vss. Which output a live
cell drives is a static split from the switching order: the first half of
sequence(rows, "inout-pairs") to outp, the rest to outn. There are no switches.

--fault injects one deliberate error, for negative controls only:
  miswire-live   one live cell's drain goes to the other output
  miswire-dummy  one dummy's gate goes to vbn instead of vss
  drc            one met1 shape below minimum width
  npc-offset     npc shifted 50 nm, so it under-encloses the poly contacts
  swap-live      one outp cell and one outn cell exchange outputs
"""

from __future__ import annotations

import argparse
import json
import sys
import tempfile
from pathlib import Path

import klayout.db as db

sys.path.insert(0, str(Path(__file__).resolve().parent))
from order_model import sequence  # noqa: E402

HERE = Path(__file__).resolve().parent
PARAMS = HERE / "array.json"

LAYERS = {
    "diff": (65, 20), "tap": (65, 44), "poly": (66, 20), "licon": (66, 44),
    "li": (67, 20), "mcon": (67, 44), "met1": (68, 20), "via": (68, 44),
    "met2": (69, 20), "via2": (69, 44), "met3": (70, 20), "nsdm": (93, 44),
    "psdm": (94, 20), "npc": (95, 20), "met3label": (70, 5),
}
# Fixed geometry (um). Only W, L and the array shape are parameters.
SD = 0.5            # diffusion beyond the gate, each side
CUT = {"licon": 0.17, "mcon": 0.17, "via": 0.15, "via2": 0.20}
PITCH = 0.40        # contact pitch along a strap
RAIL = 0.50         # vss / vbn rail and met3 trunk width
OUT_W = 0.32        # output rail width
TAP_Y = -0.705      # centre of the tap strip and of the vss rail
TAP_H = 0.41
CELL_GAP = 0.80     # x gap between neighbouring diffusions
ROW_GAP = 0.30
LIMITS = {"w_um": (1.2, 50.0), "l_um": (0.15, 50.0)}


def load_params(path: Path) -> dict:
    p = json.loads(path.read_text())
    for key, (lo, hi) in LIMITS.items():
        if not lo <= p[key] <= hi:
            raise SystemExit(f"{key}={p[key]} outside the supported range {lo}..{hi}")
        if abs(p[key] / 0.01 - round(p[key] / 0.01)) > 1e-6:
            raise SystemExit(f"{key}={p[key]} is not on a 0.01 um step")
    if p["rows"] != p["cols"] or p["rows"] < 2 or p["rows"] % 2:
        raise SystemExit("rows and cols must be equal and even")
    if p["dummy_ring"] < 1:
        raise SystemExit("dummy_ring must be at least 1")
    return p


def cells_of(p: dict) -> list[dict]:
    """Every cell of the piece: grid position (ring included), name and nets."""
    ring, rows, cols = p["dummy_ring"], p["rows"], p["cols"]
    order = sequence(rows, "inout-pairs")
    cells = []
    for gr in range(rows + 2 * ring):
        for gc in range(cols + 2 * ring):
            r, c = gr - ring, gc - ring
            if 0 <= r < rows and 0 <= c < cols:
                k = order.index(r * cols + c)
                out = "outp" if k < len(order) // 2 else "outn"
                cells.append({"name": f"u{k:02d}", "gr": gr, "gc": gc, "live": True,
                              "d": out, "g": "vbn", "s": "vss"})
            else:
                cells.append({"name": f"dum_r{gr}c{gc}", "gr": gr, "gc": gc,
                              "live": False, "d": "vss", "g": "vss", "s": "vss"})
    return cells


def netlist(p: dict) -> str:
    """Schematic-equivalent reference: one M card per cell, never m=."""
    cells = cells_of(p)
    lines = [f"* {p['top']}: written by layout/gen_array.py from {PARAMS.name}; do not edit",
             f"* one device per cell, {sum(c['live'] for c in cells)} live and "
             f"{sum(not c['live'] for c in cells)} dummy; model {p['model']}",
             f".subckt {p['top']} vss vbn outp outn"]
    lines += [f"M{c['name']} {c['d']} {c['g']} {c['s']} vss nfet "
              f"w={p['w_um']:g}u l={p['l_um']:g}u" for c in cells]
    return "\n".join(lines + [".ends", ""])


class Pen:
    def __init__(self, ly: db.Layout):
        self.layer = {k: ly.layer(*v) for k, v in LAYERS.items()}

    def box(self, cell, layer, x0, y0, x1, y1):
        cell.shapes(self.layer[layer]).insert(db.DBox(x0, y0, x1, y1))

    def rect(self, cell, layer, x, y, w, h):
        """Box of size w x h centred at (x, y), on the 5 nm grid."""
        snap = lambda v: round(v / 0.005) * 0.005
        x0, y0 = snap(x - w / 2), snap(y - h / 2)
        self.box(cell, layer, x0, y0, x0 + snap(w), y0 + snap(h))

    def cut(self, cell, layer, x, y):
        self.rect(cell, layer, x, y, CUT[layer], CUT[layer])

    def label(self, cell, name, x, y):
        cell.shapes(self.layer["met3label"]).insert(db.DText(name, x, y))


def steps(lo: float, hi: float) -> list[float]:
    """Contact centres from lo towards hi at PITCH, centred; at least one."""
    n = max(1, int((hi - lo) / PITCH + 1e-6) + 1)
    start = (lo + hi - (n - 1) * PITCH) / 2
    return [start + i * PITCH for i in range(n)]


class Geom:
    def __init__(self, p: dict):
        self.w, self.l = p["w_um"], p["l_um"]
        self.dl = 2 * SD + self.l                      # diffusion length
        self.sx, self.dx = 0.2, self.dl - 0.2          # source / drain contact column
        self.gx = SD + self.l / 2
        self.gy = self.w + 0.35                        # gate contact row
        self.px = round((self.dl + CELL_GAP) / 0.005) * 0.005
        bottom, top = TAP_Y - RAIL / 2, self.gy + RAIL / 2
        self.py = round((top - bottom + ROW_GAP) / 0.005) * 0.005
        self.y_out = {"outp": round(self.w / 3 / 0.005) * 0.005,
                      "outn": round(2 * self.w / 3 / 0.005) * 0.005}


def make_cell(ly, pen, g: Geom, name: str, d: str, gate: str, live: bool) -> db.Cell:
    """One unit cell: device, contacts and local straps. Rails are drawn by the array."""
    c = ly.create_cell(name)
    pen.box(c, "diff", 0, 0, g.dl, g.w)
    pen.box(c, "nsdm", -0.13, -0.13, g.dl + 0.13, g.w + 0.13)
    # poly stripe, widened at the contact end when L is short
    pen.box(c, "poly", SD, -0.13, SD + g.l, g.gy + 0.17)
    half = max(g.l, 0.41) / 2
    pen.rect(c, "poly", g.gx, g.gy, 2 * half, 0.34)
    gxs = steps(g.gx - half + 0.2, g.gx + half - 0.2)
    for x in gxs:
        pen.cut(c, "licon", x, g.gy)
    pen.rect(c, "npc", g.gx, g.gy, max(gxs[-1] - gxs[0] + 0.37, 0.37), 0.37)

    # source and drain straps
    ys = steps(0.2, g.w - 0.2)
    shorted = gate == "vss"                 # dummy: tie gate to both straps on li
    for x, is_source in ((g.sx, True), (g.dx, False)):
        for y in ys:
            pen.cut(c, "licon", x, y)
            pen.cut(c, "mcon", x, y)
        top = g.gy + 0.085 if shorted else ys[-1] + 0.165
        pen.box(c, "li", x - 0.085, ys[0] - 0.165, x + 0.085, top)
        if is_source or d == "vss":         # straps on vss reach the ground rail
            pen.box(c, "met1", x - 0.16, TAP_Y, x + 0.16, ys[-1] + 0.16)
        else:
            pen.box(c, "met1", x - 0.16, ys[0] - 0.16, x + 0.16, ys[-1] + 0.16)

    # gate: li bar over the contacts, up to the vbn rail or across to the straps
    lo, hi = (g.sx - 0.085, g.dx + 0.085) if shorted else (gxs[0] - 0.165, gxs[-1] + 0.165)
    pen.box(c, "li", lo, g.gy - 0.085, hi, g.gy + 0.085)
    if gate == "vbn":
        pen.cut(c, "mcon", g.gx, g.gy)
    elif not shorted:                       # only the miswire-dummy fault
        raise ValueError("unsupported cell wiring")

    # drain to its output rail (rails are met2 at y_out)
    if d != "vss":
        pen.cut(c, "via", g.dx, g.y_out[d])
        pen.rect(c, "met2", g.dx, g.y_out[d], 0.32, 0.32)

    # substrate tap (the rail over it is drawn by the array)
    pen.box(c, "tap", 0, TAP_Y - TAP_H / 2, g.dl, TAP_Y + TAP_H / 2)
    for x in steps(0.2, g.dl - 0.2):
        pen.cut(c, "licon", x, TAP_Y)
        pen.cut(c, "mcon", x, TAP_Y)
    pen.box(c, "li", 0.0, TAP_Y - 0.085, g.dl, TAP_Y + 0.085)
    return c


def build(p: dict, fault: str | None = None) -> db.Layout:
    g = Geom(p)
    ly = db.Layout()
    ly.dbu = 0.001
    pen = Pen(ly)
    top = ly.create_cell(p["top"])
    cells = cells_of(p)
    if fault == "miswire-live":
        c = next(c for c in cells if c["live"])
        c["d"] = "outn" if c["d"] == "outp" else "outp"
    if fault == "swap-live":
        a = next(c for c in cells if c["live"] and c["d"] == "outp")
        b = next(c for c in cells if c["live"] and c["d"] == "outn" and c["gr"] == a["gr"])
        a["d"], b["d"] = "outn", "outp"
    if fault == "miswire-dummy":
        next(c for c in cells if not c["live"])["g"] = "vbn"
    made: dict[tuple, db.Cell] = {}
    for c in cells:
        key = (c["d"], c["g"], c["live"])
        if key not in made:
            name = f"unit_{c['d']}" if c["live"] else "dummy"
            if not c["live"] and c["g"] == "vbn":
                name = "dummy_fault"
            made[key] = make_cell(ly, pen, g, name, c["d"], c["g"], c["live"])
        top.insert(db.DCellInstArray(made[key].cell_index(),
                                     db.DTrans(c["gc"] * g.px, c["gr"] * g.py)))

    ring, rows, cols = p["dummy_ring"], p["rows"], p["cols"]
    nr, nc = rows + 2 * ring, cols + 2 * ring
    x_end = (nc - 1) * g.px + g.dl
    trunk = {"vss": -2.5, "vbn": -1.5, "outp": x_end + 1.0, "outn": x_end + 2.0}
    spans: dict[str, list[float]] = {k: [] for k in trunk}

    for gr in range(nr):
        y0 = gr * g.py
        # continuous tap implant and ground rail along the row
        pen.box(top, "tap", 0, y0 + TAP_Y - TAP_H / 2, x_end, y0 + TAP_Y + TAP_H / 2)
        pen.box(top, "psdm", -0.125, y0 + TAP_Y - 0.33, x_end + 0.125, y0 + TAP_Y + 0.33)
        for net, y, right in (("vss", y0 + TAP_Y, x_end), ("vbn", y0 + g.gy, x_end)):
            x = trunk[net]
            pen.box(top, "met1", x - RAIL / 2, y - RAIL / 2, right, y + RAIL / 2)
            pen.cut(top, "via", x, y)
            pen.rect(top, "met2", x, y, RAIL, RAIL)
            pen.cut(top, "via2", x, y)
            spans[net].append(y)
        if ring <= gr < ring + rows:
            for net in ("outp", "outn"):
                x, y = trunk[net], y0 + g.y_out[net]
                first = min(c["gc"] for c in cells if c["gr"] == gr and c["d"] == net) \
                    if any(c["gr"] == gr and c["d"] == net for c in cells) else None
                if first is None:
                    continue
                pen.box(top, "met2", first * g.px + g.dx - 0.16, y - OUT_W / 2,
                        x + 0.25, y + OUT_W / 2)
                pen.rect(top, "met2", x, y, 0.5, 0.40)
                pen.cut(top, "via2", x, y)
                spans[net].append(y)

    for net, x in trunk.items():
        ys = spans[net]
        pen.box(top, "met3", x - RAIL / 2, min(ys) - RAIL / 2, x + RAIL / 2, max(ys) + RAIL / 2)
        pen.label(top, net, x, min(ys))

    if fault == "drc":
        pen.box(top, "met1", -5.0, 0.0, -4.9, 2.0)    # 0.10 um wide, min 0.14
    if fault == "npc-offset":
        for cell in made.values():
            cell.shapes(pen.layer["npc"]).transform(db.Trans(0, round(0.05 / ly.dbu)))
    return ly


def write(ly: db.Layout, path: Path) -> None:
    opt = db.SaveLayoutOptions()
    opt.format = "GDS2"
    opt.gds2_write_timestamps = False
    ly.write(str(path), opt)


def generate(params: Path, out: Path, fault: str | None = None) -> tuple[Path, Path]:
    p = load_params(params)
    out.mkdir(parents=True, exist_ok=True)
    gds, spice = out / f"{p['top']}.gds", out / f"{p['top']}.spice"
    write(build(p, fault), gds)
    spice.write_text(netlist(p))          # the reference never carries the fault
    return gds, spice


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--params", type=Path, default=PARAMS)
    ap.add_argument("--out", type=Path, default=HERE)
    ap.add_argument("--fault", choices=("miswire-live", "miswire-dummy", "drc", "npc-offset",
                                    "swap-live"))
    args = ap.parse_args()
    if args.fault and args.out.resolve() == HERE:
        ap.error("--fault needs --out: a faulted layout is never committed")
    if not args.check:
        gds, spice = generate(args.params, args.out, args.fault)
        print(f"wrote {gds} and {spice}")
        return 0
    with tempfile.TemporaryDirectory() as tmp:
        stale = []
        for fresh in generate(args.params, Path(tmp)):
            have = args.out / fresh.name
            if not have.exists() or have.read_bytes() != fresh.read_bytes():
                stale.append(fresh.name)
    if stale:
        print(f"stale: {', '.join(stale)}; run python3 layout/gen_array.py", file=sys.stderr)
        return 1
    print("ok")
    return 0


if __name__ == "__main__":
    sys.exit(main())
