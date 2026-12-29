#!/usr/bin/env python3
"""Run the unit-cell decks on the batch fleet and keep the evidence.

    python3 unit-cell/run.py pvt
    python3 unit-cell/run.py mismatch ff:-40:1.7595 ss:-40:1.7595 ...
    python3 unit-cell/run.py all ff:-40:1.7595 ...      # both, as one job

(from ``sim/``). Writes a new ``unit-cell/records/<id>/`` and never
overwrites one.
"""

from __future__ import annotations

import datetime
import hashlib
import io
import json
import sys
import tarfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
# A 1000-cell mismatch deck peaks at 4.9 GiB (ngspice-47, measured), so a pool
# sized from cores alone is killed for memory.
MEM_PER_DECK_MB = 5500
sys.path[:0] = [str(HERE.parent), str(HERE)]

import gen  # noqa: E402
from harness import batch, pdk as pdk_mod  # noqa: E402
from harness.report import git_provenance  # noqa: E402


def main(argv: list[str]) -> None:
    phase = argv[0]
    if phase == "pvt":
        decks = gen.pvt_units()
    elif phase == "mismatch":
        corners = [(p, int(t), float(i)) for p, t, i in (a.split(":") for a in argv[1:])]
        decks = gen.mismatch_units(corners)
    elif phase == "all":  # one job: one wait for fleet capacity
        corners = [(p, int(t), float(i)) for p, t, i in (a.split(":") for a in argv[1:])]
        decks = {**gen.pvt_units(), **gen.mismatch_units(corners)}
    else:
        raise SystemExit(__doc__)
    gen_source = (HERE / "gen.py").read_bytes()  # as composed, not as at job end
    pdk = pdk_mod.find_pdk()
    git = git_provenance(HERE.parents[1])
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    record_id = f"{stamp}-{phase}-{git['commit'][:7]}"
    work = HERE.parent / "build" / f"unit-cell-{record_id}"
    work.mkdir(parents=True)
    job = batch.submit_decks(decks, pdk, work, timeout_s=900,
                             mem_per_worker_mb=MEM_PER_DECK_MB)
    bad = {u: job.rows.get(u, {}).get("status", "missing") for u in decks
           if job.rows.get(u, {}).get("status") != "pass"}
    if bad:
        raise SystemExit(f"job {job.id}: units not passing: {bad} (see {work})")

    bundle = HERE / "records" / record_id
    bundle.mkdir(parents=True)  # append only
    (bundle / "gen.py.frozen").write_bytes(gen_source)
    with tarfile.open(bundle / "logs.tar.gz", "w:gz") as tar:
        for unit in sorted(decks):
            data = job.output(unit).encode()
            info = tarfile.TarInfo(f"{unit}.log")
            info.size = len(data)
            tar.addfile(info, io.BytesIO(data))
    (bundle / "run.json").write_text(json.dumps({
        "phase": phase, "args": argv[1:], "job_id": job.id,
        "engine_version": f"ngspice-{job.engine_version}",
        "pdk_version": pdk.version, "git": git, "params": gen.run_params(),
        "deck_sha256": {u: hashlib.sha256(t.encode()).hexdigest()
                        for u, t in sorted(decks.items())},
    }, indent=1) + "\n")
    print(f"wrote {bundle}")


if __name__ == "__main__":
    main(sys.argv[1:])
