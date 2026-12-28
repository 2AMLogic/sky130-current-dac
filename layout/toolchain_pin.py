"""Check layout/toolchain.json before any layout/ runner does anything."""

from __future__ import annotations

import json
import subprocess
from pathlib import Path

PIN = Path(__file__).resolve().parent / "toolchain.json"


def check_toolchain() -> dict:
    """Fail loudly if klt lacks a required command; return the versions in use."""
    pin = json.loads(PIN.read_text())
    help_text = subprocess.run(["klt", "--help"], capture_output=True, text=True,
                               check=True).stdout
    listed = {line.split()[0] for line in help_text.splitlines()
              if line.startswith("    ") and line.split()}
    missing = [c for c in pin["klt_required_commands"] if c not in listed]
    if missing:
        raise SystemExit(f"klt lacks {missing}; install {pin['klt_install']}")
    version = json.loads(subprocess.run(["klt", "version", "--format", "json"],
                                        capture_output=True, text=True,
                                        check=True).stdout)
    return {"klt": version, "pinned_commit": pin["klt_last_verified_commit"]}
