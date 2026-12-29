"""Run harness-composed decks on the batch fleet as one ``klt sim`` deck list.

The harness keeps composing and grading its own decks; ``klt`` only carries
them. Each deck names the models through the runner's ``$PDK_ROOT`` and
includes a copy of the testbench fragment shipped beside it.
"""

from __future__ import annotations

import json
import os
import shutil
import subprocess
from dataclasses import dataclass
from pathlib import Path

from . import toolchain
from .corners import PvtPoint
from .pdk import Pdk
from .testbench import Testbench

CAPACITY_WAIT_S = 600
SIM_DIR = Path(__file__).resolve().parents[1]


class BatchError(ValueError):
    """The job could not be run, collected or vouched for."""


@dataclass(frozen=True)
class Unit:
    id: str
    tb: Testbench
    point: PvtPoint
    workdir: Path
    log_dir: Path | None


def selected() -> bool:
    return os.environ.get("KLT_SIM_BACKEND") == "batch"


@dataclass(frozen=True)
class Job:
    id: str
    engine_version: str
    rows: dict  # unit id -> klt report row
    out: Path  # the rows' stdout/stderr paths are relative to this

    def output(self, unit_id: str) -> str:
        row = self.rows.get(unit_id, {})
        streams = [self.out / row[k] for k in ("stdout", "stderr") if row.get(k)]
        return "\n".join(p.read_text(errors="replace") for p in streams if p.is_file())


def submit_decks(decks: dict[str, str], pdk: Pdk, directory: Path,
                 timeout_s: int = 300, mem_per_worker_mb: int | None = None) -> Job:
    """Submit composed decks (id -> text) as one job from ``directory``.

    The directory must exist; files the decks include must already be in it.
    Nothing is submitted unless the local PDK is the pinned one, and the job is
    refused unless its worker had that PDK and a permitted ngspice. Give
    ``mem_per_worker_mb`` for large decks: the worker's pool is sized from its
    cores alone, and lowers itself to what that footprint allows.
    """
    pins = toolchain.load_pins(SIM_DIR)
    drifts = toolchain.check(pdk.version, "", "",
                             {k: v for k, v in pins.items() if k == "pdk_version"})
    if drifts:
        raise BatchError(toolchain.format_drifts(drifts))
    entries = []
    for unit_id, text in decks.items():
        (directory / f"{unit_id}.spice").write_text(text)
        entries.append({"id": unit_id, "deck": f"{unit_id}.spice", "timeout_s": timeout_s})
    request = directory / "request.json"
    body = {"models": {"pdk": pdk.variant}, "decks": entries}
    if mem_per_worker_mb:
        body["options"] = {"mem_per_worker_mb": mem_per_worker_mb}
    request.write_text(json.dumps(body, indent=1) + "\n")

    out, report_path = directory / "out", directory / "report.json"
    command = ["klt", "sim", str(request), "--backend", "batch",
               "--wait-for-capacity", str(CAPACITY_WAIT_S), "--require-pdk-match",
               "-o", str(out), "--report-out", str(report_path), "--format", "json"]
    proc = subprocess.run(command, capture_output=True, text=True, check=False)
    (directory / "klt.stderr").write_text(proc.stderr)
    try:
        report = json.loads(report_path.read_text())
        rows = {row["id"]: row for row in report["units"]}
    except (OSError, ValueError, KeyError, TypeError) as exc:
        raise BatchError(f"klt sim exit {proc.returncode} returned no deck report; "
                         f"see {directory}: {proc.stderr.strip()[-600:]}") from exc
    env = report.get("environment") or {}
    job = (env.get("remote") or {}).get("job_id")
    version = env.get("engine_version")
    print(f"batch job {job}: {len(decks)} units, klt exit {proc.returncode}")
    # The local preflight only vouches for this host's ngspice.
    pins = {k: v for k, v in pins.items() if k == "ngspice_min_major"}
    drifts = toolchain.check("", f"ngspice-{version}", "", pins)
    if drifts:
        raise BatchError(f"batch job {job}: {toolchain.format_drifts(drifts)}")
    # --require-pdk-match compares against klt's own PDK lookup, which need not
    # be the install this harness resolved and will name in its record.
    worker = ((env.get("remote") or {}).get("worker_environment") or {}).get("pdk") or {}
    if worker.get("stamp_text", "").strip() != pdk.version:
        raise BatchError(f"batch job {job}: worker PDK {worker.get('stamp_text')!r} "
                         f"is not {pdk.version!r}")
    return Job(job, version, rows, out)


def run_units(units: list[Unit], pdk: Pdk, directory: Path, timeout_s: int = 300,
              extra_subckts=None) -> list:
    """Submit ``units`` as one job; return a PointResult per unit, in order.

    Raises ``BatchError`` when the job cannot be run or collected. There is no
    local fallback.
    """
    from .runner import compose_deck, grade_output

    directory.mkdir(parents=True)  # one job per directory: never mix outputs
    model_lib = f"$PDK_ROOT/{pdk.variant}/{pdk.model_lib_rel}"
    decks = {}
    for unit in units:
        if pdk.design_include is not None:
            raise BatchError("batch decks do not support a PDK design include")
        # Flat copy beside the decks: the frozen fragment of a recorded run
        # lives in the evidence bundle, outside this directory.
        fragment = Path(unit.tb.include_path)
        shutil.copyfile(fragment, directory / fragment.name)
        decks[unit.id] = compose_deck(unit.tb, pdk, unit.point, extra_subckts=extra_subckts,
                                      model_lib_ref=model_lib, include_ref=fragment.name)
    job = submit_decks(decks, pdk, directory, timeout_s)
    rows, out, version = job.rows, job.out, job.engine_version

    results = []
    for unit in units:
        row = rows.get(unit.id, {})
        output = job.output(unit.id)
        log_dir = unit.log_dir or unit.workdir
        log_dir.mkdir(parents=True, exist_ok=True)
        deck_path = log_dir / f"{unit.point.corner_id}.spice"
        log_path = log_dir / f"{unit.point.corner_id}.log"
        shutil.copyfile(directory / f"{unit.id}.spice", deck_path)
        log_path.write_text(output)
        result = grade_output(
            unit.tb, unit.point, output, row.get("exit_code"), row.get("duration_s") or 0.0,
            {"deck": deck_path.name, "log": log_path.name,
             "deck_path": deck_path, "log_path": log_path})
        # A unit klt marks bad (timeout, PDK stamp mismatch) is never "ok",
        # however complete its printed values look.
        if row.get("status") != "pass":
            codes = ", ".join(d.get("code", "?") for d in row.get("diagnostics", []))
            result.status = "error"
            result.message = f"batch unit {row.get('status', 'missing')}: {codes}"
        result.engine = f"ngspice-{version} (batch fleet, job {job.id})"
        results.append(result)
    return results
