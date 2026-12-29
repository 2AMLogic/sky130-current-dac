"""Acceptance rules for the regenerated inputs of the roll-up (issue #7).

Standard library only, so the tests can exercise them without a PDK.
"""

from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path


def request_sha256(request: dict) -> str:
    """The digest `klt sta` records as `provenance.request_sha256`."""
    canonical = json.dumps(request, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(canonical.encode("utf-8")).hexdigest()


def clean_drc(returncode: int, stdout: str) -> str:
    """The report text, only if `klt drc` succeeded and found nothing."""
    try:
        report = json.loads(stdout)
        status, count = report["status"], report["violation_count"]
    except (ValueError, KeyError, TypeError):
        raise SystemExit(f"DRC exit {returncode} without a valid report")
    if returncode != 0 or status != "clean" or count != 0:
        raise SystemExit(f"DRC rejected: exit {returncode}, status {status}, "
                         f"{count} violation(s)")
    return stdout


def matching_sta(returncode: int, stdout: str, request: dict) -> str:
    """The report text, only if `klt sta` succeeded on exactly this request."""
    try:
        report = json.loads(stdout)
        status = report["status"]
        digest = report["provenance"]["request_sha256"]
    except (ValueError, KeyError, TypeError):
        raise SystemExit(f"STA exit {returncode} without a valid report")
    if returncode != 0 or status != "ok":
        raise SystemExit(f"STA rejected: exit {returncode}, status {status}")
    if digest != request_sha256(request):
        raise SystemExit("STA report belongs to a different request")
    return stdout


def publish(dest: Path, files: dict[str, str]) -> None:
    """Replace a set of files, writing all of them before renaming any."""
    staged = []
    for name, text in files.items():
        tmp = dest / f".{name}.tmp"
        tmp.write_text(text)
        staged.append((tmp, dest / name))
    for tmp, final in staged:
        os.replace(tmp, final)
