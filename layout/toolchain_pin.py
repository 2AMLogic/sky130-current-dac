"""Check layout/toolchain.json. As a script, read pinned klt help for flow/run.sh."""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

PIN = Path(__file__).resolve().parent / "toolchain.json"


def check_commands(help_text: str, pin: dict, *, layout: bool = False) -> None:
    # argparse indents command names four spaces and may wrap the description.
    listed = set(re.findall(r"^    ([\w-]+)(?: {2,}|$)", help_text, re.MULTILINE))
    required = pin["klt_required_commands"]
    if layout:
        required = required + pin["klt_layout_only_commands"]
    missing = [c for c in required if c not in listed]
    if missing:
        raise SystemExit(f"klt lacks {missing}; install {pin['klt_install']}")


def check_toolchain() -> dict:
    """Check the host klt for layout verification and return its provenance."""
    pin = json.loads(PIN.read_text())
    help_text = subprocess.check_output(["klt", "--help"], text=True)
    check_commands(help_text, pin, layout=True)
    version = subprocess.check_output(["klt", "version", "--format", "json"], text=True)
    return {"klt": json.loads(version), "pinned_commit": pin["klt_last_verified_commit"]}


if __name__ == "__main__":
    check_commands(sys.stdin.read(), json.loads(PIN.read_text()))
