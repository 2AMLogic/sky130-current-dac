"""Paired seeded DC measurements for the sky130 instance-mismatch bench."""

import csv
import math
import statistics
import sys
from concurrent.futures import ThreadPoolExecutor
from dataclasses import replace

from . import batch
from .corners import PvtPoint, resolve_corners
from .report import (
    RAW_EVIDENCE_COMMITTED,
    RAW_EVIDENCE_LOCAL,
    finalize_bundle,
    git_provenance,
    reserve_record_id,
)
from .runner import run_point
from .testbench import freeze


def seeded(tb, seed):
    # ngspice evaluates the device's AGAUSS during deck loading. The seed
    # belongs in the deck options, before the operating-point analysis.
    return replace(tb, options=(*tb.options, f"seed={seed}"))


def row(result, seed):
    if result.status != "ok":
        raise ValueError(f"{result.point.corner.name}, seed {seed}: "
                         f"{result.message} ({result.log_path})")
    return {"seed": seed, "corner": result.point.corner.name, **result.measurements}


def draw(tb, pdk, point, seed, workdir, log_dir=None):
    return row(run_point(seeded(tb, seed), pdk, point, workdir,
                         log_dir=log_dir, num_threads=1), seed)


def simulate(tb, pdk, points, seeds, workdir, bundle, jobs):
    """Rows for every (seed, point) pair, plus a replay of the first draw.

    One example deck/log per arm (the first seed) is retained in ``bundle``
    next to the CSV and frozen inputs; every other draw changes only the seed.
    """
    first_seed = seeds[0]
    if batch.selected():
        units = [batch.Unit(f"{p.corner_id}-s{seed}", seeded(tb, seed), p,
                            workdir / str(seed), bundle if seed == first_seed else None)
                 for seed in seeds for p in points]
        units.append(batch.Unit("replay", seeded(tb, first_seed), points[0],
                                workdir / "replay", None))
        results = batch.run_units(units, pdk, workdir / "batch")
        engine = results[0].engine
        rows = [row(r, int(u.tb.options[-1].removeprefix("seed=")))
                for u, r in zip(units, results)]
        return rows[:-1], rows[-1], engine

    def pair(seed):
        log_dir = bundle if seed == first_seed else None
        return [draw(tb, pdk, p, seed, workdir / str(seed), log_dir) for p in points]

    workers = ThreadPoolExecutor(max_workers=jobs)
    try:
        rows = [r for pair_rows in workers.map(pair, seeds) for r in pair_rows]
    finally:
        workers.shutdown(cancel_futures=True)
    return rows, draw(tb, pdk, points[0], first_seed, workdir / "replay"), ""


def summary(rows, names):
    """Report sample standard deviation and CV of branch total current."""
    lines = [
        "| Corner | Branch | Mean (µA) | Sample SD (µA) | CV (%) | Mean / single | CV / single | Relative spread |",
        "|---|---|---:|---:|---:|---:|---:|---|",
    ]
    for corner in ("tt_mm", "tt"):
        arm = [r for r in rows if r["corner"] == corner]
        single = [r["single"] for r in arm]
        reference_mean = statistics.mean(single)
        reference_sd = statistics.stdev(single)
        for name in names:
            values = [r[name] for r in arm]
            if not all(math.isfinite(v) and v > 0 for v in values):
                raise ValueError(f"{corner}/{name}: expected positive, finite drain currents")
            mean = statistics.mean(values)
            sd = statistics.stdev(values)
            if corner == "tt" and sd != 0:
                raise ValueError(f"tt/{name}: plain-corner control has nonzero spread")
            if corner == "tt_mm" and sd == 0:
                raise ValueError(f"tt_mm/{name}: mismatch produced zero spread")
            cv = sd / mean
            cv_ratio = "—"
            interpretation = "constant"
            if corner == "tt_mm":
                ratio = cv / (reference_sd / reference_mean)
                cv_ratio = f"{ratio:.4f}"
                if abs(ratio * math.sqrt(40) - 1) <= 0.30:
                    interpretation = "reduced as for 40 independent draws"
                elif abs(ratio - 1) <= 0.30:
                    interpretation = "single-device spread"
                else:
                    interpretation = "outside both comparison bands"
            lines.append(f"| {corner} | {name} | {mean*1e6:.7g} | {sd*1e6:.7g} "
                         f"| {cv*100:.5g} | {mean/reference_mean:.4f} | {cv_ratio} | {interpretation} |")
    return "\n".join(lines)


def run(tb, pdk, ngspice, workdir, first_seed, draws, jobs, record,
        raw_evidence=RAW_EVIDENCE_COMMITTED):
    points = [PvtPoint(c, tb.temperatures_c[0], tb.nominal_supply_v)
              for c in resolve_corners(["tt_mm", "tt"])]
    experiment = tb.experiment_dir
    repo = experiment.parent.parent
    git = git_provenance(repo)
    bundle = None
    if record:
        record_id, bundle = reserve_record_id(repo, experiment, git=git)
    freeze(tb, (bundle or workdir) / "frozen")

    seeds = range(first_seed, first_seed + draws)
    rows, replay, engine = simulate(tb, pdk, points, seeds, workdir, bundle, jobs)
    if replay != rows[0]:
        raise ValueError(f"tt_mm seed {first_seed} did not reproduce its original currents")

    table = summary(rows, tb.measure)
    print(table)
    if not record:
        return

    with (bundle / "currents.csv").open("x", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=["seed", "corner", *tb.measure], lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    records = experiment / "records"
    records.mkdir(exist_ok=True)
    path = records / f"{record_id}.md"
    if raw_evidence == RAW_EVIDENCE_LOCAL:
        files = (f"The per-seed currents, first-seed decks, logs and frozen inputs are local only,\n"
                 f"not committed. They stay on the machine that ran this record, under\n"
                 f"`sim/{experiment.name}/corners/{record_id}/`.")
    else:
        files = (f"The [per-seed currents in amperes](../corners/{record_id}/currents.csv),\n"
                 f"[first-seed decks, logs and frozen inputs](../corners/{record_id}/) "
                 "accompany this record.")
    text = f"""# NFET instance mismatch

At {points[0].temp_c:g} °C, Vgs = Vds = {points[0].vdd:g} V and W = L = 2 µm,
compare one NFET, 40 explicit parallel instances, one instance with `m=40`,
and one with `mult=40`. Each row measures total branch drain current.

{draws} draws per corner, using the same ngspice seeds {first_seed}–{seeds[-1]}
inclusive. Replaying the first mismatch seed reproduced all four printed currents.
CV is sample standard deviation (N−1) divided by the mean. The comparison bands
are within 30% of the single-device CV or of that CV divided by √40.

{table}

{files}

- Models: `{pdk.variant}/{pdk.model_lib_rel}`, `{pdk.version}`
- Simulator: {engine or ngspice}
- Python: {sys.version.split()[0]}
- Source commit: `{git['commit']}` (working tree dirty: {git['dirty']})
"""
    with path.open("x") as f:
        f.write(text)
    finalize_bundle(bundle)
    print(f"wrote {path}")
