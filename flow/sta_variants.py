#!/usr/bin/env python3
"""Derive the two diagnostic STA requests from flow/request-sta.json.

usage: python3 -I flow/sta_variants.py

Writes request-sta-early0.json (earliest din arrival 0 ns) and
request-sta-arrival.json (rise and fall path to every reported output) beside
the baseline, because klt resolves `def` and `spef` against the request's own
directory. Both are untracked: edit the baseline, never these.
"""
import copy
import json
from pathlib import Path

FLOW = Path(__file__).resolve().parent
DIN = [f"din[{i}]" for i in range(10)]


def variants(base):
    early0 = copy.deepcopy(base)
    constraints = early0["constraints"]
    del constraints["report_ports"]
    latest = constraints.pop("input_delay_ns")
    constraints["input_delays"] = {p: {"min_ns": 0.0, "max_ns": latest} for p in DIN}

    arrival = copy.deepcopy(base)
    constraints = arrival["constraints"]
    constraints["report_paths"] = [
        {"from": "*", "to_port": port, "to_edge": edge, "max_paths": 1}
        for port in constraints.pop("report_ports")
        for edge in ("rise", "fall")
    ]
    return {"request-sta-early0.json": early0, "request-sta-arrival.json": arrival}


def main():
    base = json.loads((FLOW / "request-sta.json").read_text())
    for name, request in variants(base).items():
        (FLOW / name).write_text(json.dumps(request, indent=2) + "\n")


if __name__ == "__main__":
    main()
