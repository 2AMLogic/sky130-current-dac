#!/usr/bin/env python3
"""Schematic static check of the transfer model: 1023 cells in ngspice (issue #24).

    python3 static-linearity/spice.py run              # from sim/: batch job, new record
    python3 static-linearity/spice.py check RECORD_DIR # recompute the table from the logs

Each cell is its own source, cascode and two switches. 63 unary signals drive
16 cells each and 4 binary signals drive 1, 2, 4 and 8. Loads are 50 ohm to the
positive rail. One ngspice process per deck, so one mismatch realization is
held through every operating point.

Order in each deck: (A) all cells on output p with the loads at 1 mohm, read
every p switch current; (B) the same on output n; then 50 ohm loads and the
code sweep, reading both load currents. The model uses the (A) currents for
both outputs:

    I_p(c) = sum(selected i_k) / (1 + 50 n / Z_u)
    I_n(c) = sum(other i_k)    / (1 + 50 (1023 - n) / Z_u)
"""

from __future__ import annotations

import csv
import datetime
import gzip
import hashlib
import io
import json
import math
import re
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
sys.path[:0] = [str(HERE), str(SIM), str(SIM / "unit-cell")]

import gen  # noqa: E402
import score  # noqa: E402
from harness import batch, pdk as pdk_mod  # noqa: E402
from harness.report import git_provenance  # noqa: E402

# Declared before any run of this bench; none of it is fitted to a result.
#
# Comparison tolerance: |direct - model| <= 0.01 endpoint LSB, each output and
# code. 0.01 LSB is 1/50 of the 0.5 LSB limit, so a disagreement within it
# could only change a verdict that had under 2 % of the limit in hand. The
# model's known approximations are smaller: at Z_u ~ 13 Gohm the whole divider
# term at full scale is 4e-6, 0.004 LSB, and switch leakage is not modeled.
TOLERANCE_LSB = 0.01
# Solver settings, and the largest per-cell relative range the plain-section
# control may show and still count as identical cells.
OPTIONS = "reltol=1e-6 abstol=1e-15 vntol=1e-10 gmin=1e-15"
PLAIN_RANGE_LIMIT = 1e-6
DETECT_SIGMA = 0.001  # the seeded arm must spread at least this much (relative)

SEED = 24
PROCESS, TEMP = "fs", 125  # the PVT of the smallest archived Z_u
SUPPLIES = (1.62, 1.80)
UNIT_POINTS = {
    f"{section}_{round(supply * 1000)}": (section, supply)
    for supply in SUPPLIES for section in (f"{PROCESS}_mm", PROCESS)
}
UNIT_UA, VCAS = gen.I_NOM, gen.CHOSEN_VCAS
CODE_LIST = (*range(17), 31, 32, 511, 512, 1022, 1023)
UNARY, BINARY, CELLS = 63, 4, 1023
LOAD = score.LOAD
MEM_MB = 7000


def signals(unary: int = UNARY) -> list[tuple[str, int]]:
    return [(f"u{k:02d}", 16) for k in range(unary)] + [(f"b{b}", 1 << b) for b in range(BINARY)]


def on_signals(code: int, unary: int = UNARY) -> set[str]:
    u, low = divmod(code, 16)
    return ({f"u{k:02d}" for k in range(min(u, unary))}
            | {f"b{b}" for b in range(BINARY) if low >> b & 1})


def cell_signals(unary: int = UNARY) -> list[str]:
    """Control signal of each cell, in cell-number order."""
    return [name for name, size in signals(unary) for _ in range(size)]


def deck(section: str, supply: float, seed: int = SEED, unary: int = UNARY,
         codes=CODE_LIST) -> str:
    c, vdd = gen.CANDIDATES["n18"], supply
    body = [f".option seed={seed}", f".option {OPTIONS}", f"Vn18 vn18 0 DC {vdd}",
            *gen._replica(c, "n18", "m", UNIT_UA, VCAS, vdd),
            f"Vload vl 0 DC {vdd}", f"Rp vl lp {LOAD:g}", "Vmp lp outp DC 0",
            f"Rn vl ln {LOAD:g}", "Vmn ln outn DC 0"]
    for name, _ in signals(unary):
        body += [f"Vt{name} t{name} 0 DC 0", f"Vf{name} f{name} 0 DC {vdd}"]
    for i, sig in enumerate(cell_signals(unary)):
        n = f"{i:04d}"
        body += [gen._mos(f"s{n}", f"a{n}", "gn18m", "0", "0", c["model"], c["src"]),
                 gen._mos(f"c{n}", f"b{n}", "vcn18m", f"a{n}", "0", c["model"], c["cas"]),
                 gen._mos(f"w{n}", "outp", f"t{sig}", f"b{n}", "0", c["model"], c["sw"]),
                 gen._mos(f"z{n}", "outn", f"f{sig}", f"b{n}", "0", c["model"], c["sw"])]
    cells = len(cell_signals(unary))
    control: list[str] = []

    def select(on: set[str]):
        for name, _ in signals(unary):
            control.extend([f"alter vt{name} dc = {vdd if name in on else 0}",
                            f"alter vf{name} dc = {0 if name in on else vdd}"])

    def read(label: str):
        control.append("op")
        for q, expr in (("ip", "i(vmp)"), ("in", "i(vmn)"), ("vp", "v(outp)"), ("vn", "v(outn)")):
            gen._emit(control, f"{q}_{label}", expr)

    everything = {name for name, _ in signals(unary)}
    control += ["alter rp = 1e-3", "alter rn = 1e-3"]
    for label, on, dev in (("alla", everything, "w"), ("allb", set(), "z")):
        select(on)
        read(label)
        for i in range(cells):
            gen._emit(control, f"{label}_{i:04d}",
                      gen._op(f"{dev}{i:04d}", c["model"], "id"))
    control += [f"alter rp = {LOAD:g}", f"alter rn = {LOAD:g}"]
    for code in codes:
        select(on_signals(code, unary))
        read(f"c{code:04d}")
    return gen._deck(f"6+4 static check {section} {TEMP} C {supply} V seed {seed}",
                     section, TEMP, body, control)


def units() -> dict[str, str]:
    return {unit: deck(section, supply) for unit, (section, supply) in UNIT_POINTS.items()}


def parse(text: str) -> dict[str, float]:
    return {k: float(v) for k, v in re.findall(r"^(\w+) = (\S+)\s*$", text, re.M)}


def model_currents(cell_i: list[float], code: int, z_u: float) -> tuple[float, float]:
    on = on_signals(code)
    chosen = [s in on for s in cell_signals()]
    n = sum(chosen)
    sp = math.fsum(i for i, c in zip(cell_i, chosen) if c)
    sn = math.fsum(i for i, c in zip(cell_i, chosen) if not c)
    return sp / (1 + LOAD * n / z_u), sn / (1 + LOAD * (CELLS - n) / z_u)


def z_u_at(data: dict, supply: float) -> float:
    (z,) = [p["z_u_ohm"] for p in data["z_u"]
            if (p["process"], p["temp_c"], p["supply_v"]) == (PROCESS, TEMP, supply)]
    return z


def analyse(logs: dict[str, str], data: dict) -> tuple[list[dict], dict]:
    rows, decks = [], {}
    for unit, text in sorted(logs.items()):
        values = parse(text)
        invalid = sorted(k for k, v in values.items() if not math.isfinite(v))
        if invalid:
            raise SystemExit(f"{unit}: non-finite measurements: {invalid[:5]}")
        section, mv = unit.rsplit("_", 1)
        supply = int(mv) / 1000
        z_u = z_u_at(data, supply)
        cell_p = [values[f"alla_{i:04d}"] for i in range(CELLS)]
        cell_n = [values[f"allb_{i:04d}"] for i in range(CELLS)]
        if not all(i > 0 for i in cell_p + cell_n):
            raise SystemExit(f"{unit}: cell current not positive")
        mean = math.fsum(cell_p) / CELLS
        sigma = math.sqrt(math.fsum((i - mean) ** 2 for i in cell_p) / (CELLS - 1)) / mean
        # Load current is positive from the rail into the output.
        direct = {"p": {c: values[f"ip_c{c:04d}"] for c in CODE_LIST},
                  "n": {c: values[f"in_c{c:04d}"] for c in CODE_LIST}}
        lsb = {"p": (direct["p"][1023] - direct["p"][0]) / CELLS,
               "n": (direct["n"][0] - direct["n"][1023]) / CELLS}
        if not all(math.isfinite(v) and v > 0 for v in lsb.values()):
            raise SystemExit(f"{unit}: endpoint span not positive: {lsb}")
        worst = None
        for code in CODE_LIST:
            for side, model in zip("pn", model_currents(cell_p, code, z_u)):
                residual = direct[side][code] - model
                row = {"deck": unit, "code": code, "output": side,
                       "model_a": f"{model:.12e}", "direct_a": f"{direct[side][code]:.12e}",
                       "residual_a": f"{residual:.6e}",
                       "residual_lsb": f"{residual / lsb[side]:.6f}"}
                rows.append(row)
                if worst is None or abs(residual / lsb[side]) > abs(worst[0]):
                    worst = (residual / lsb[side], residual, code, side)
        decks[unit] = {
            "section": section, "supply_v": supply, "temp_c": TEMP, "z_u_mohm": z_u / 1e6,
            "lsb_p_a": lsb["p"], "lsb_n_a": lsb["n"],
            "cell_mean_a": mean, "cell_sigma_rel": sigma,
            "cell_range_rel": (max(cell_p) - min(cell_p)) / mean,
            "path_mismatch_rel_max": max(abs(b / a - 1) for a, b in zip(cell_p, cell_n)),
            "largest_residual_lsb": worst[0], "largest_residual_a": worst[1],
            "largest_residual_code": worst[2], "largest_residual_output": worst[3],
            "agrees": abs(worst[0]) <= TOLERANCE_LSB,
        }
        d = decks[unit]
        if section.endswith("_mm"):
            d["control_ok"] = sigma >= DETECT_SIGMA
        else:
            d["control_ok"] = d["cell_range_rel"] <= PLAIN_RANGE_LIMIT
    if decks.keys() != UNIT_POINTS.keys():
        raise SystemExit("record does not hold exactly the declared decks")
    summary = {"tolerance_lsb": TOLERANCE_LSB, "plain_range_limit": PLAIN_RANGE_LIMIT,
               "detect_sigma": DETECT_SIGMA, "solver_options": OPTIONS,
               "agrees": all(d["agrees"] for d in decks.values()),
               "controls_ok": all(d["control_ok"] for d in decks.values()), "decks": decks}
    return rows, summary


def table_text(rows: list[dict]) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, list(rows[0]), lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def read_logs(bundle: Path) -> dict[str, str]:
    with tarfile.open(bundle / "logs.tar.gz") as tar:
        return {m.name.removesuffix(".log"): tar.extractfile(m).read().decode()
                for m in tar.getmembers()}


def check_decks(bundle: Path):
    """The archived decks are those whose hashes run.json records."""
    recorded = json.loads((bundle / "run.json").read_text())["deck_sha256"]
    with tarfile.open(bundle / "decks.tar.gz") as tar:
        found = {m.name.removesuffix(".spice"):
                 hashlib.sha256(tar.extractfile(m).read()).hexdigest()
                 for m in tar.getmembers()}
    if found != recorded:
        raise SystemExit("archived decks differ from the hashes in run.json")


def add(tar, name: str, text: str):
    data = text.encode()
    info = tarfile.TarInfo(name)
    info.size = len(data)
    tar.addfile(info, io.BytesIO(data))


def run() -> int:
    data = score.inputs()
    decks = units()
    pdk = pdk_mod.find_pdk()
    git = git_provenance(SIM.parent)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    record_id = f"{stamp}-spice-{git['commit'][:7]}"
    work = SIM / "build" / f"static-{record_id}"
    work.mkdir(parents=True)
    job = batch.submit_decks(decks, pdk, work, timeout_s=1800, mem_per_worker_mb=MEM_MB)
    bad = {u: job.rows.get(u, {}).get("status", "missing") for u in decks
           if job.rows.get(u, {}).get("status") != "pass"}
    if bad:
        raise SystemExit(f"job {job.id}: units not passing: {bad} (see {work})")
    bundle = HERE / "records" / record_id
    bundle.mkdir(parents=True)  # append only
    logs = {u: job.output(u) for u in sorted(decks)}
    with tarfile.open(bundle / "logs.tar.gz", "w:gz") as tar:
        for unit, text in logs.items():
            add(tar, f"{unit}.log", text)
    with tarfile.open(bundle / "decks.tar.gz", "w:gz") as tar:
        for unit, text in sorted(decks.items()):
            add(tar, f"{unit}.spice", text)
    meta = {"job_id": job.id, "engine_version": f"ngspice-{job.engine_version}",
            "pdk_version": pdk.version, "git": git, "seed": SEED, "process": PROCESS,
            "temp_c": TEMP, "supplies_v": SUPPLIES, "unit_current_ua": UNIT_UA,
            "cascode_gate_v": VCAS, "codes": CODE_LIST,
            "unit_cell_record": data["unit_cell_record"],
            "deck_sha256": {u: hashlib.sha256(t.encode()).hexdigest()
                            for u, t in sorted(decks.items())}}
    rows, summary = analyse(logs, data)
    (bundle / "run.json").write_text(json.dumps(meta, indent=1) + "\n")
    (bundle / "residuals.csv").write_text(table_text(rows))
    (bundle / "summary.json").write_text(json.dumps(summary, indent=1) + "\n")
    print(json.dumps(summary, indent=1))
    print(f"wrote {bundle}")
    return 0


def check(bundle: Path) -> int:
    check_decks(bundle)
    rows, summary = analyse(read_logs(bundle), score.inputs())
    ok = ((bundle / "residuals.csv").read_text() == table_text(rows)
          and json.loads((bundle / "summary.json").read_text()) == json.loads(json.dumps(summary)))
    print("ok: residuals.csv and summary.json recompute from the logs; decks match "
          "run.json (simulator not re-run)" if ok else "record differs from its logs")
    return 0 if ok else 1


if __name__ == "__main__":
    if sys.argv[1] == "run":
        sys.exit(run())
    sys.exit(check(Path(sys.argv[2])))
