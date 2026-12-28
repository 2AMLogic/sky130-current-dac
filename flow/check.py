#!/usr/bin/env python3
"""Gate the committed digital-baseline reports. Exit 1 on the first failure.

usage: python3 -I flow/check.py   (from the repository root)
"""
import json
import sys


def load(path):
    with open(path) as handle:
        return json.load(handle)


def gate(ok, what):
    if not ok:
        sys.exit(f"FAIL: {what}")
    print(f"ok: {what}")


def main():
    par = load("flow/results/par.report.json")
    gate(par["status"] == "ok" and par["stage_reached"] == "route", "route completed")
    gate(par["route_drc_violation_count"] == 0, "no router DRC violations")
    gate(par["power"]["pdn"] is True and par["power"]["tapcell_master"], "PDN and tapcell")

    sta = load("flow/results/sta.report.json")
    for corner in sta["corners"]:
        name = corner["corner"]
        gate(
            corner["timing_status"] == "constrained"
            and corner["constraint_completeness"]["status"] == "complete",
            f"{name}: all endpoints constrained",
        )
        gate(
            corner["setup_violation_count"] == 0 and corner["hold_violation_count"] == 0,
            f"{name}: setup {corner['worst_slack_ns']} ns, "
            f"hold {corner['worst_hold_slack_ns']} ns",
        )

    for name in ("rtl", "synth", "asbuilt"):
        report = load(f"verification/functional/{name}.report.json")
        gate(
            report["status"] == "pass" and report["passed_count"] == 2,
            f"regression on {name}",
        )
    mutation = load("verification/functional/mutation.report.json")["mutation_testing"]
    gate(mutation["killed_count"] == 1 and mutation["survived_count"] == 0, "mutant killed")

    lvs = load("verification/lvs/report.json")
    gate(lvs["status"] == "match", "LVS signal match")
    gate(lvs["power_connectivity"]["status"] == "match", "LVS power match")

    erc = load("verification/erc/report.json")
    gate(erc["erc_status"] == "clean" and not erc["erc_findings"], "ERC: no findings")
    islands = {net["name"]: net["matched_islands"] for net in erc["nets"]}
    gate(islands.get("VDD") == 1 and islands.get("VSS") == 1, "one island per supply")


if __name__ == "__main__":
    main()
