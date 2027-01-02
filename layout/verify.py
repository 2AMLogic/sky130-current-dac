#!/usr/bin/env python3
"""Check the committed array piece end to end and write a new record.

    python layout/verify.py                 # run everything, write layout/records/<stamp>/
    python layout/verify.py --no-record     # run everything, keep nothing

Needs klt, the pip `klayout` of layout/toolchain.json, and a sky130A PDK
($PDK_ROOT, else ~/.ciel). Single local process; no SPICE. Exit 1 if any
check does not behave as expected. Records are append-only.
"""

from __future__ import annotations

import argparse
import datetime
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path

import klayout.db as db

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import gen_array as ga  # noqa: E402
from toolchain_pin import check_toolchain  # noqa: E402

PDK = Path(os.environ.get("PDK_ROOT", Path.home() / ".ciel")) / "sky130A"
DECKS = PDK / "libs.tech/klayout/drc"
WORK = ROOT / ".verify-build"
FAILED: list[str] = []
LIVE_FULL = 1023
C_BOUND_FF = 283.0
AREA_BUDGET_UM2 = 0.35e6        # proposed, not ratified: spec/power-area.md, DR-0003
AREA_RECT = ROOT / "spec/power-area-check/array.json"


def check(name: str, ok: bool, detail: str = "") -> bool:
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
    if not ok:
        FAILED.append(name)
    return ok


def rel(path: Path) -> str:
    return os.path.relpath(path, ROOT)


def klt(args: list[str], report: Path) -> tuple[int, dict]:
    r = subprocess.run(["klt", *args, "--format", "json"], cwd=ROOT,
                       capture_output=True, text=True)
    try:
        data = json.loads(r.stdout)
    except ValueError:
        raise SystemExit(f"klt {' '.join(args)} exited {r.returncode}: {r.stderr[-2000:]}")
    report.write_text(r.stdout)
    return r.returncode, data


# ------------------------------------------------------------------ DRC

def feol_deck() -> tuple[Path, str]:
    """sky130A.lydrc ships with its FEOL section off; switch it on in a copy."""
    source = (DECKS / "sky130A.lydrc").read_bytes()
    patched, n = re.subn(rb"^FEOL    = false", b"FEOL    = true ", source, flags=re.M)
    if n != 1:
        raise SystemExit("sky130A.lydrc: the FEOL switch line was not found")
    path = WORK / "sky130A_feol.lydrc"
    path.write_bytes(patched)
    return path, hashlib.sha256(source).hexdigest()


def decks(lydrc: Path) -> dict[str, list[str]]:
    return {
        "curated": ["--deck", "sky130"],
        "pdk_mr": ["--engine", "klayout", "--deck-file", str(DECKS / "sky130A_mr.drc"),
                   "--deck-var", "feol=true", "--deck-var", "beol=true",
                   "--deck-var", "offgrid=true"],
        "pdk_lydrc_feol": ["--engine", "klayout", "--deck-file", str(lydrc)],
    }


def drc(gds: Path, out: Path, lydrc: Path) -> dict:
    result = {}
    for name, args in decks(lydrc).items():
        _, d = klt(["drc", rel(gds), *args, "--portable-paths"], out / f"drc_{name}.json")
        result[name] = {"status": d["status"], "violations": d["violation_count"],
                        "rules": d.get("rule_counts", {})}
    return result


def npc_uncovered_um2(gds: Path, top: str) -> float:
    """Area of (poly contact grown by 0.1 um) not covered by npc (licon.15)."""
    ly = db.Layout()
    ly.read(str(gds))
    region = lambda k: db.Region(ly.cell(top).begin_shapes_rec(ly.layer(*ga.LAYERS[k]))).merged()
    grown = (region("licon") & region("poly")).sized(round(0.1 / ly.dbu))
    return (grown - region("npc")).area() * ly.dbu ** 2


# ------------------------------------------------------------------ LVS

def lvs(gds: Path, spice: Path, out: Path, top: str) -> dict:
    request = out / "lvs_request.json"
    request.write_text(json.dumps({
        "layout": {"file": os.path.relpath(gds, out), "deck": "sky130", "top": top},
        "reference": {"netlist": os.path.relpath(spice, out), "top": top},
        "options": {"combine_devices": False},
    }, indent=2) + "\n")
    _, d = klt(["lvs", rel(request)], out / "lvs.json")
    return {"status": d["status"], "errors": d["error_count"],
            "categories": d["category_counts"], "devices": d["counts"]["devices"]}


def extracted_cells(gds: Path, params: dict, out: Path) -> dict:
    """Extract the devices and compare each with the cell at its position.

    LVS cannot tell parallel cells apart, so swapping two cells' outputs
    passes it. This check uses the device coordinates instead. `wrong_size`
    lists the cells whose extracted W/L is not the one in `params`.
    """
    netlist = out / "extracted.spice"
    klt(["extract", rel(gds), "--deck", "sky130", "-o", rel(netlist)], out / "extract.json")
    found = {}
    pattern = re.compile(r"^\* device instance \S+ \S+ \S+ ([-\d.]+),([-\d.]+) nfet\n"
                         r"M\S+ (\S+) (\S+) (\S+) (\S+) nfet L=([\d.]+)U W=([\d.]+)U ", re.M)
    g = ga.Geom(params)
    sizes = {}
    for x, y, d, gate, s, b, l, w in pattern.findall(netlist.read_text()):
        key = (round((float(y) - g.w / 2) / g.py), round((float(x) - g.gx) / g.px))
        # source and drain are interchangeable in an extracted MOS
        found[key] = (gate, sorted((d, s)), b)
        sizes[key] = (float(w), float(l))
    cells = ga.cells_of(params)
    bad = [c["name"] for c in cells
           if found.get((c["gr"], c["gc"])) != (c["g"], sorted((c["d"], c["s"])), "vss")]
    if len(found) != len(cells):
        bad.append(f"{len(found)} device positions, expected {len(cells)}")
    want = (params["w_um"], params["l_um"])
    counts = {}
    for c in cells:
        size = sizes.get((c["gr"], c["gc"]))
        kind = "live" if c["live"] else "dummy"
        label = f"{size[0]:g} x {size[1]:g}" if size else "not extracted"
        counts.setdefault(kind, {}).setdefault(label, 0)
        counts[kind][label] += 1
    return {"misplaced": bad, "sizes_w_x_l_um": counts,
            "wrong_size": [c["name"] for c in cells if sizes.get((c["gr"], c["gc"])) != want]}


# ------------------------------------------------------------------ area

def area(gds: Path, params: dict) -> dict:
    """Measure the drawn GDS, then scale it to 1023 cells (an estimate)."""
    ly = db.Layout()
    ly.read(str(gds))
    top = ly.cell(params["top"])
    at = [(i.dtrans.disp.x, i.dtrans.disp.y) for i in top.each_inst()]
    pitch = []
    for axis in zip(*at):
        v = sorted({round(a, 3) for a in axis})
        gaps = {round(b - a, 3) for a, b in zip(v, v[1:])}
        if len(gaps) != 1:
            raise SystemExit(f"cell pitch is not uniform: {sorted(gaps)}")
        pitch.append(gaps.pop())
    box = top.dbbox()
    live = params["rows"] * params["cols"]
    cell = pitch[0] * pitch[1]
    bbox = box.width() * box.height()
    rect = json.loads(AREA_RECT.read_text())
    if (rect["w_um"], rect["l_um"]) != (params["w_um"], params["l_um"]):
        raise SystemExit(f"{rel(AREA_RECT)} is for another cell size")
    um2 = {f"pitch area x {LIVE_FULL} live cells, no dummies": cell * LIVE_FULL,
           f"pitch area x {rect['cells_drawn']} cells, dummies and spares included":
               cell * rect["cells_drawn"],
           f"piece bounding box x {LIVE_FULL} / {live}": bbox / live * LIVE_FULL}
    return {"cell_pitch_um": pitch, "bbox_um": [round(box.width(), 3), round(box.height(), 3)],
            "bbox_area_um2": round(bbox, 1), "cells_drawn": len(at), "live_cells": live,
            "per_cell_um2": {"pitch": round(cell, 3),
                             "pitch_with_dummies": round(cell * len(at) / live, 1),
                             "bbox_per_live_cell": round(bbox / live, 1)},
            "recorded_rectangle": {k: rect[k] for k in ("cells_drawn", "bbox_um", "area_um2")},
            "full_array_estimate_um2": {k: round(v) for k, v in um2.items()}}


# ------------------------------------------------------------------ parasitics

def capacitance(gds: Path, out: Path, params: dict) -> dict:
    nets = ["outp", "outn", "vss", "vbn"]
    spice = out / "parasitics.spice"
    flags = [a for n in nets for a in ("--critical-net", n)]
    klt(["extract", rel(gds), "--deck", "sky130", "--parasitics", *flags,
         "-o", rel(spice)], out / "parasitics.json")
    ground, coupling = {}, []
    for line in spice.read_text().splitlines():
        if line.startswith("C"):
            name, a, b, value = line.split()
            if b == "vsubs":
                ground[a] = float(value) * 1e15
            else:
                coupling.append((a, b, float(value) * 1e15))
    live = params["rows"] * params["cols"]
    result = {}
    for net in ("outp", "outn"):
        coupled = sum(v for a, b, v in coupling if net in (a, b))
        total = ground[net] + coupled
        full = total * LIVE_FULL / live
        result[net] = {"to_ground_fF": round(ground[net], 3),
                       "coupling_fF": round(coupled, 3),
                       "total_fF": round(total, 3),
                       "full_array_estimate_fF": round(full, 1),
                       "estimate_over_283fF": round(full / C_BOUND_FF, 2)}
    return result


def rail_ports(params: dict) -> dict[str, list[dict]]:
    """Tap points: under / over every cell of every row, plus the trunk label."""
    g = ga.Geom(params)
    ring = params["dummy_ring"]
    nr, nc = params["rows"] + 2 * ring, params["cols"] + 2 * ring
    ports = {}
    for net, dy, trunk_x in (("vss", ga.TAP_Y, -2.5), ("vbn", g.gy, -1.5)):
        ports[net] = [{"name": f"{net}_pin", "layer": "metal3",
                       "at": (trunk_x, dy)}]
        ports[net] += [{"name": f"{net}_r{r}c{c}", "layer": "metal1",
                        "at": (c * g.px + g.gx, r * g.py + dy)}
                       for r in range(nr) for c in range(nc)]
    return ports


def rails(gds: Path, out: Path, params: dict) -> dict:
    ports = rail_ports(params)
    flags = []
    for net, items in ports.items():
        for q in items:
            x, y = q["at"]
            box = ":".join(f"{v:.3f}" for v in (x - 0.1, y - 0.25, x + 0.1, y + 0.25))
            flags += ["--resistance-port",
                      f"name={q['name']},net={net},layer={q['layer']},box={box}"]
    _, d = klt(["extract", rel(gds), "--deck", "sky130", "--parasitics",
                "--resistance-graph", "--no-netlist",
                "--resistance-graph-max-terminals", "200",
                "--resistance-graph-max-cells", "40000",
                "--resistance-graph-max-nodes", "400000",
                "--resistance-graph-max-edges", "800000", *flags],
               WORK / "resistance_graph_full.json")
    result = {}
    for n in d["parasitics"]["nets"]:
        net = n["net"]
        if net not in ports:
            continue
        rg = n.get("resistance_graph") or {}
        entry = {"status": rg.get("status"), "lumped_scalar_ohm": n["resistance_ohm"],
                 "diagnostics": rg.get("diagnostics", [])}
        if rg.get("status") == "ok":
            t, m = rg["terminals"], rg["pair_resistance_ohm"]
            i = t.index(f"{net}_pin")
            entry["ohm_from_pin"] = {name: round(m[i][j], 3)
                                     for j, name in enumerate(t) if j != i}
            entry["ports_um"] = {q["name"]: [q["layer"], round(q["at"][0], 3),
                                             round(q["at"][1], 3)] for q in ports[net]}
            entry["terminals"], entry["pair_resistance_ohm"] = t, m
        result[net] = entry
    (out / "rails.json").write_text(json.dumps(result, indent=1) + "\n")
    return result


# ------------------------------------------------------------------ main

def build(params_path: Path, name: str, fault: str | None = None) -> tuple[Path, Path, Path]:
    d = WORK / name
    gds, spice = ga.generate(params_path, d, fault)
    return d, gds, spice


def geometry_checks(params_path: Path, gds: Path, spice: Path, out: Path,
                    lydrc: Path, label: str) -> dict:
    """DRC, npc coverage, LVS and per-cell connectivity for one layout."""
    p = ga.load_params(params_path)
    r = {"drc": drc(gds, out, lydrc), "npc_uncovered_um2": npc_uncovered_um2(gds, p["top"]),
         "lvs": lvs(gds, spice, out, p["top"]), **extracted_cells(gds, p, out)}
    n = (p["rows"] + 2 * p["dummy_ring"]) * (p["cols"] + 2 * p["dummy_ring"])
    check(f"{label}: DRC zero violations on all decks",
          all(v["violations"] == 0 for v in r["drc"].values()))
    check(f"{label}: npc covers every poly contact by 0.1 um", r["npc_uncovered_um2"] == 0)
    check(f"{label}: LVS match, {n} separate devices",
          r["lvs"]["status"] == "match" and r["lvs"]["devices"]["matched"] == n
          and r["lvs"]["devices"]["layout"] == n)
    check(f"{label}: every device has the nets of its cell", not r["misplaced"])
    check(f"{label}: every device extracts at W={p['w_um']:g} L={p['l_um']:g}",
          not r["wrong_size"])
    return r


def negative_controls(lydrc: Path) -> dict:
    result = {}
    for fault in ("drc", "npc-offset", "miswire-live", "miswire-dummy", "swap-live"):
        d, gds, spice = build(ga.PARAMS, f"fault-{fault}", fault)
        p = ga.load_params(ga.PARAMS)
        if fault == "drc":
            r = drc(gds, d, lydrc)
            check("negative drc: every deck flags it", all(v["violations"] for v in r.values()))
        elif fault == "npc-offset":
            r = {"drc": drc(gds, d, lydrc), "npc_uncovered_um2": npc_uncovered_um2(gds, p["top"])}
            check("negative npc-offset: lydrc(FEOL) and the coverage check flag it",
                  r["drc"]["pdk_lydrc_feol"]["violations"] > 0 and r["npc_uncovered_um2"] > 0)
        else:
            r = {"lvs": lvs(gds, spice, d, p["top"]), **extracted_cells(gds, p, d)}
            if fault == "swap-live":
                check("negative swap-live: position check flags what LVS cannot",
                      r["lvs"]["status"] == "match" and len(r["misplaced"]) == 2)
            else:
                check(f"negative {fault}: LVS fails", r["lvs"]["status"] == "mismatch")
        result[fault] = r
    # a layout drawn 0.1 um too wide, judged against the committed parameters
    p = ga.load_params(ga.PARAMS)
    path = WORK / "params_wrong_size.json"
    path.write_text(json.dumps(dict(p, w_um=round(p["w_um"] + 0.1, 2))))
    d, gds, _ = build(path, "fault-wrong-size")
    r = {"lvs": lvs(gds, HERE / f"{p['top']}.spice", d, p["top"]), **extracted_cells(gds, p, d)}
    check("negative wrong-size: LVS fails and every device is flagged",
          r["lvs"]["status"] == "mismatch" and len(r["wrong_size"]) == len(ga.cells_of(p)))
    result["wrong-size"] = r
    return result


def resized() -> dict:
    """Change only W and L in a copy of the parameter file."""
    result = {}
    for w, l in ((10.0, 2.5), (3.0, 0.15)):
        p = json.loads(ga.PARAMS.read_text())
        p.update(w_um=w, l_um=l)
        path = WORK / f"params_{w:g}x{l:g}.json"
        path.write_text(json.dumps(p))
        d, gds, spice = build(path, f"w{w:g}l{l:g}")
        lydrc = WORK / "sky130A_feol.lydrc"
        result[f"W={w:g} L={l:g}"] = geometry_checks(path, gds, spice, d, lydrc, f"W={w:g} L={l:g}")
    return result


def stale_check() -> dict:
    def run(*extra):
        return subprocess.run([sys.executable, str(HERE / "gen_array.py"), "--check", *extra],
                              capture_output=True).returncode
    changed = json.loads(ga.PARAMS.read_text())
    changed["w_um"] += 0.5
    path = WORK / "stale_params.json"
    path.write_text(json.dumps(changed))
    top = changed["top"]
    copy = WORK / "stale_layout"
    copy.mkdir()
    shutil.copy(HERE / f"{top}.spice", copy)
    ly = db.Layout()
    ly.read(str(HERE / f"{top}.gds"))
    ly.cell(top).shapes(ly.layer(*ga.LAYERS["met1"])).insert(db.DBox(-9, 0, -8, 1))
    ga.write(ly, copy / f"{top}.gds")
    r = {"committed": run(), "parameter_changed": run("--params", str(path)),
         "layout_changed": run("--out", str(copy))}
    check("stale check: 0 committed, non-zero after parameter or layout change",
          r["committed"] == 0 and r["parameter_changed"] != 0 and r["layout_changed"] != 0, str(r))
    return r


def record_text(s: dict) -> str:
    cap, lr, ar, p = s["capacitance"], s["rails"], s["area"], s["params"]
    size = f"{p['w_um']:g} x {p['l_um']:g} um"
    devices, per = s["piece"]["lvs"]["devices"], ar["per_cell_um2"]
    rect, budget = ar["recorded_rectangle"], AREA_BUDGET_UM2
    cell_sum = per["pitch"] * rect["cells_drawn"]
    lines = [
        f"# Array piece check, {s['stamp']}", "",
        "Written by `layout/verify.py`. A 4 x 4 piece with a one-cell dummy ring,",
        f"one NFET per cell, W x L = {size}: the current source sized in",
        "`sim/unit-cell/RECORD.md`.", "",
        "## What this is not", "",
        "- A clean small piece gives **no evidence about linearity**: not for this",
        "  piece and not for the full array.",
        "- The only linearity numbers here (35.66 % row-by-row, 99.92 % inout-pairs)",
        "  come from the sizing model in `layout/order_model.py`, with an **assumed**",
        "  gradient and random direction per sample. Not a circuit simulation, not",
        "  process data, not silicon.",
        "- The target-spec section 6 yield run is a separate **model** result,",
        "  `sim/static-linearity/RECORD.md` (issue #24). It uses nothing from this",
        "  layout.",
        "- No SPICE was run. The cell has no cascode and no switches; the split of",
        "  cells between `outp` and `outn` is static.", "",
        "## Results", "",
        f"Result: **{'all checks behaved as expected' if not s['failed'] else 'FAILED: ' + ', '.join(s['failed'])}**",
        "",
        f"- klt {s['toolchain']['klt']['version']}, KLayout module "
        f"{s['toolchain']['klt']['klayout_version']}; PDK decks ran on {s['klayout_app']}.",
        f"- open_pdks: {s['pdk_version']}",
        f"- LVS: {s['piece']['lvs']['status']}, {devices['matched']} of {devices['layout']} "
        "devices, `combine_devices` off, no `m=`.",
        "- Extracted W x L [um] (`extracted.spice`): "
        + "; ".join(f"{n} {kind} at {z}" for kind, c in s["piece"]["sizes_w_x_l_um"].items()
                    for z, n in c.items()) + ".",
        "- Negative controls: a narrow met1 shape, npc under-enclosure, one miswired",
        "  live cell, one miswired dummy and two swapped live cells were each caught",
        "  by the check named in `summary.json`. LVS alone **passes** the swap.",
        "  A piece drawn 0.1 um too wide fails LVS and the extracted-size check.",
        "- `--check`: 0 on the committed files, non-zero after a parameter or layout change.",
        "- W/L changed to 10 x 2.5 and 3 x 0.15 um with no code edit: DRC, LVS,",
        "  position and extracted-size checks pass.", "",
        "## DRC coverage", "",
        "| deck | status | violations | what it covers |",
        "|---|---|---|---|"]
    cover = {
        "curated": f"{s['curated_rules_checked']} rules checked; "
                   f"{len(s['curated_unmodeled'])} foundry rules not modelled "
                   "(`curated_unmodeled_rules.txt`)",
        "pdk_mr": "PDK `sky130A_mr.drc`, unmodified, feol + beol + offgrid. Seal and floating-"
                  "metal groups off. `klt` cannot tell which rules ran (`coverage_unknown`)",
        "pdk_lydrc_feol": "PDK `sky130A.lydrc` with its hardcoded `FEOL = false` switched on in a "
                          "scratch copy (one line). `coverage_unknown` likewise"}
    for name, v in s["piece"]["drc"].items():
        lines.append(f"| {name} | {v['status']} | {v['violations']} | {cover[name]} |")
    lines += [
        "", "Rules the curated deck does not cover include **npc over poly contacts**",
        "(`licon.15`, klayout-tools#11397). `pdk_mr` does not check it outside",
        "`areaid:core`. `pdk_lydrc_feol` flags an under-enclosed npc but **reports",
        "nothing when npc is missing entirely** (an enclosure rule with no outer",
        "shape), so `verify.py` also checks the coverage geometrically.", "",
        "## Area", "",
        "Measured on the committed GDS. Source device and wiring of the piece only.", "",
        "| quantity | value |", "|---|---|",
        f"| cell pitch, x by y | {ar['cell_pitch_um'][0]:g} x {ar['cell_pitch_um'][1]:g} um |",
        f"| piece bounding box, dummies and trunks included | {ar['bbox_um'][0]:g} x "
        f"{ar['bbox_um'][1]:g} um = {ar['bbox_area_um2']:,.1f} um^2 |",
        f"| one cell: pitch x by pitch y | {per['pitch']:g} um^2 |",
        f"| per live cell including dummies: pitch area x {ar['cells_drawn']} / "
        f"{ar['live_cells']} | {per['pitch_with_dummies']:g} um^2 |",
        f"| per live cell, bounding box / {ar['live_cells']} | {per['bbox_per_live_cell']:g} um^2 |",
        "", "**Full-array projection: an estimate by arithmetic, not a measurement.** No",
        f"{LIVE_FULL}-cell layout exists. The budget is the proposed 0.35 mm^2 of",
        "`spec/power-area.md` (not ratified), which covers the whole block.", "",
        "| estimate for the source array | um^2 | share of 0.35 mm^2 |", "|---|---|---|"]
    lines += [f"| {name} | {v:,} | {100 * v / budget:.1f} % |"
              for name, v in ar["full_array_estimate_um2"].items()]
    lines += [
        "", f"`spec/power-area-check/array.json` already records a drawn rectangle of "
        f"{rect['cells_drawn']}", f"cells at this size: {rect['bbox_um'][0]:g} x "
        f"{rect['bbox_um'][1]:g} um = {rect['area_um2']:,.1f} um^2 "
        f"({100 * rect['area_um2'] / budget:.1f} % of the budget).",
        "`spec/power-area.md` uses that rectangle as its source-array term. The pitch",
        "estimate for the same cell count leaves out the trunks and the row and column",
        f"ends, and is {100 * (1 - cell_sum / rect['area_um2']):.1f} % below it, so this piece gives "
        "no reason to change that",
        "term. The bounding-box scaling is high because this small piece has",
        f"{ar['cells_drawn'] - ar['live_cells']} dummies for {ar['live_cells']} live cells. "
        "None of these figures includes cascodes,",
        "switches, the switching order's routing or a guard ring.", "",
        "## Wiring capacitance per output", "",
        "`klt extract --parasitics` (curated coefficients). Wiring only.", "",
        "| net | to ground [fF] | coupling [fF] | piece total [fF] | full-array estimate [fF] | / 283 fF |",
        "|---|---|---|---|---|---|"]
    for net, c in cap.items():
        lines.append(f"| {net} | {c['to_ground_fF']} | {c['coupling_fF']} | {c['total_fF']} | "
                     f"{c['full_array_estimate_fF']} | {c['estimate_over_283fF']} |")
    lines += [
        "",
        "**Scaling method**: piece total x 1023 / 16 (live-cell ratio). **Assumes**",
        "that wire length per output grows with the number of cells, with the same",
        "pitch, metals and widths, and that each output's wiring serves every cell",
        "the way it serves the piece (rails across every live row, a tap on half the",
        "cells). The full array's routing is not designed; this is an order of size,",
        "not a bound. **Left out**: drain junction and device capacitance, switches,",
        "contact-level and unmodelled cross-layer capacitance, and everything outside",
        "the array. 283 fF bounds only the **code-dependent** part of the output",
        "capacitance, and fixed wiring is not code dependent, so exceeding it is not",
        "by itself a failure of the spec row. It does mean the total is not small.", "",
        "## Rail resistance", "",
        "Distributed network from `klt extract --resistance-graph` with a declared",
        "port under (vss) or over (vbn) every cell. Full port-to-port matrix and port",
        "positions: `rails.json`. From each net's trunk label, ohm:", ""]
    for net, r in lr.items():
        v = r["ohm_from_pin"]
        lines += [f"**{net}** (the single lumped value `klt` also prints, "
                  f"{r['lumped_scalar_ohm']:.0f} ohm, is not a rail resistance)", "",
                  "| row | " + " | ".join(f"c{c}" for c in range(6)) + " |",
                  "|---" * 7 + "|"]
        for row in range(6):
            lines.append(f"| r{row} | " + " | ".join(f"{v[f'{net}_r{row}c{c}']:.2f}"
                                                     for c in range(6)) + " |")
        codes = sorted({d["code"] for d in r["diagnostics"]})
        lines += ["", f"Extractor diagnostics: {', '.join(codes) or 'none'}.", ""]
    lines += [
        "`spreading_mesh_reduced` means values near contacts may read high. No",
        "current was applied, so these are resistances, not an IR drop.", ""]
    return "\n".join(lines)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-record", action="store_true")
    args = ap.parse_args()
    toolchain = check_toolchain()
    shutil.rmtree(WORK, ignore_errors=True)
    WORK.mkdir()
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    out = WORK / "record"
    out.mkdir()
    lydrc, lydrc_sha = feol_deck()
    p = ga.load_params(ga.PARAMS)
    gds, spice = HERE / f"{p['top']}.gds", HERE / f"{p['top']}.spice"

    check("order and model match the committed table",
          subprocess.run([sys.executable, str(HERE / "order_model.py"), "--check"]).returncode == 0)
    stale = stale_check()
    piece = geometry_checks(ga.PARAMS, gds, spice, out, lydrc, "piece")
    negatives = negative_controls(lydrc)
    sizes = resized()
    cap = capacitance(gds, out, p)
    check("capacitance extracted for outp and outn", all(c["total_fF"] > 0 for c in cap.values()))
    rail = rails(gds, out, p)
    for net, r in rail.items():
        values = set(r.get("ohm_from_pin", {}).values())
        check(f"{net} rail is a distributed network",
              r["status"] == "ok" and len(values) > 1 and min(values) > 0)

    curated = json.loads((out / "drc_curated.json").read_text())["coverage"]
    unmodeled = sorted(u if isinstance(u, str) else u.get("id", json.dumps(u))
                       for u in curated["unmodeled_rules"])
    app = subprocess.run(["klayout", "-v"], capture_output=True, text=True).stdout.strip()
    version = PDK / "SOURCES"
    summary = {
        "stamp": stamp, "failed": FAILED, "toolchain": toolchain, "klayout_app": app,
        "params": {k: v for k, v in p.items() if not k.startswith("_")},
        "pdk_version": " ".join(version.read_text().split()) if version.exists()
                       else PDK.resolve().parts[-2],
        "lydrc_source_sha256": lydrc_sha,
        "input_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
                         for f in (ga.PARAMS, gds, spice)},
        "piece": piece, "negative_controls": negatives, "resized": sizes,
        "stale_check": stale, "capacitance": cap,
        "area": area(gds, p),
        "curated_rules_checked": len(curated["rules_checked"]),
        "curated_unmodeled": unmodeled, "rails": rail,
    }
    text = record_text(summary)
    summary["rails"] = "rails.json"
    summary["curated_unmodeled"] = "curated_unmodeled_rules.txt"
    (out / "summary.json").write_text(json.dumps(summary, indent=2) + "\n")
    (out / "curated_unmodeled_rules.txt").write_text("\n".join(unmodeled) + "\n")
    (out / "record.md").write_text(text)
    if not args.no_record:
        dest = HERE / "records" / f"{stamp}-piece"
        dest.mkdir(parents=True)
        keep = ["record.md", "summary.json", "rails.json", "curated_unmodeled_rules.txt",
                "drc_curated.json", "drc_pdk_mr.json", "drc_pdk_lydrc_feol.json",
                "lvs.json", "extracted.spice", "parasitics.spice"]
        for name in keep:
            shutil.copy(out / name, dest / name)
        print(f"record: {rel(dest)}")
    shutil.rmtree(WORK)
    print("FAILED: " + ", ".join(FAILED) if FAILED else "all checks passed")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
