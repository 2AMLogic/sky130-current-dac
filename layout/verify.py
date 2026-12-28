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


def misplaced_cells(gds: Path, params: dict, out: Path) -> list[str]:
    """Compare each extracted device's nets with the cell at its position.

    LVS cannot tell parallel cells apart, so swapping two cells' outputs
    passes it. This check uses the device coordinates instead.
    """
    netlist = out / "extracted.spice"
    klt(["extract", rel(gds), "--deck", "sky130", "-o", rel(netlist)], out / "extract.json")
    found = {}
    pattern = re.compile(r"^\* device instance \S+ \S+ \S+ ([-\d.]+),([-\d.]+) nfet\n"
                         r"M\S+ (\S+) (\S+) (\S+) (\S+) nfet", re.M)
    g = ga.Geom(params)
    for x, y, d, gate, s, b in pattern.findall(netlist.read_text()):
        key = (round((float(y) - g.w / 2) / g.py), round((float(x) - g.gx) / g.px))
        # source and drain are interchangeable in an extracted MOS
        found[key] = (gate, sorted((d, s)), b)
    bad = [c["name"] for c in ga.cells_of(params)
           if found.get((c["gr"], c["gc"])) != (c["g"], sorted((c["d"], c["s"])), "vss")]
    if len(found) != len(ga.cells_of(params)):
        bad.append(f"{len(found)} device positions, expected {len(ga.cells_of(params))}")
    return bad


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
         "lvs": lvs(gds, spice, out, p["top"]), "misplaced": misplaced_cells(gds, p, out)}
    n = (p["rows"] + 2 * p["dummy_ring"]) * (p["cols"] + 2 * p["dummy_ring"])
    check(f"{label}: DRC zero violations on all decks",
          all(v["violations"] == 0 for v in r["drc"].values()))
    check(f"{label}: npc covers every poly contact by 0.1 um", r["npc_uncovered_um2"] == 0)
    check(f"{label}: LVS match, {n} separate devices",
          r["lvs"]["status"] == "match" and r["lvs"]["devices"]["matched"] == n
          and r["lvs"]["devices"]["layout"] == n)
    check(f"{label}: every device has the nets of its cell", not r["misplaced"])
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
            r = {"lvs": lvs(gds, spice, d, p["top"]), "misplaced": misplaced_cells(gds, p, d)}
            if fault == "swap-live":
                check("negative swap-live: position check flags what LVS cannot",
                      r["lvs"]["status"] == "match" and len(r["misplaced"]) == 2)
            else:
                check(f"negative {fault}: LVS fails", r["lvs"]["status"] == "mismatch")
        result[fault] = r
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
    cap, lr = s["capacitance"], s["rails"]
    lines = [
        f"# Array piece check, {s['stamp']}", "",
        "Written by `layout/verify.py`. A 4 x 4 piece with a one-cell dummy ring,",
        "placeholder 5 x 5 um NFET cell. The sized cell is issue #3.", "",
        "## What this is not", "",
        "- A clean small piece gives **no evidence about linearity**: not for this",
        "  piece and not for the full array.",
        "- The only linearity numbers here (35.66 % row-by-row, 99.92 % inout-pairs)",
        "  come from the sizing model in `layout/order_model.py`, with an **assumed**",
        "  gradient and random direction per sample. Not a circuit simulation, not",
        "  process data, not silicon.",
        "- The target-spec section 6 yield run (8 fixed gradient directions, both",
        "  signs, at most 20 failures) is **outstanding**: that spec (PR #8) was not",
        "  merged when this was built.",
        "- No SPICE was run. The cell has no cascode and no switches; the split of",
        "  cells between `outp` and `outn` is static.", "",
        "## Results", "",
        f"Result: **{'all checks behaved as expected' if not s['failed'] else 'FAILED: ' + ', '.join(s['failed'])}**",
        "",
        f"- klt {s['toolchain']['klt']['version']}, KLayout module "
        f"{s['toolchain']['klt']['klayout_version']}; PDK decks ran on {s['klayout_app']}.",
        f"- open_pdks: {s['pdk_version']}",
        "- LVS: match, 36 of 36 devices, `combine_devices` off, no `m=`.",
        "- Negative controls: a narrow met1 shape, npc under-enclosure, one miswired",
        "  live cell, one miswired dummy and two swapped live cells were each caught",
        "  by the check named in `summary.json`. LVS alone **passes** the swap.",
        "- `--check`: 0 on the committed files, non-zero after a parameter or layout change.",
        "- W/L changed to 10 x 2.5 and 3 x 0.15 um with no code edit: DRC, LVS and",
        "  position check pass.", "",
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
        "pdk_version": " ".join(version.read_text().split()) if version.exists()
                       else PDK.resolve().parts[-2],
        "lydrc_source_sha256": lydrc_sha,
        "input_sha256": {f.name: hashlib.sha256(f.read_bytes()).hexdigest()
                         for f in (ga.PARAMS, gds, spice)},
        "piece": piece, "negative_controls": negatives, "resized": sizes,
        "stale_check": stale, "capacitance": cap,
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
                "lvs.json", "parasitics.spice"]
        for name in keep:
            shutil.copy(out / name, dest / name)
        print(f"record: {rel(dest)}")
    shutil.rmtree(WORK)
    print("FAILED: " + ", ".join(FAILED) if FAILED else "all checks passed")
    return 1 if FAILED else 0


if __name__ == "__main__":
    sys.exit(main())
