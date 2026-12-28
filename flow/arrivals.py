#!/usr/bin/env python3
"""Per-pin clock-to-output arrivals from a `klt sta` report with report_paths.

usage: python3 -I flow/arrivals.py REPORT.json OUT.csv

Arrival is `path_ns` at the output port: time from the rising edge of `clk` at
the `clk` port, through the routed clock tree and the launching flop, to the pin.
Fails unless every corner has a rise and a fall arrival for all 67 outputs.
"""
import csv
import json
import sys

PINS = [f"b_q[{i}]" for i in range(4)] + [f"t_q[{i}]" for i in range(63)]


def main(report_path, csv_path):
    with open(report_path) as handle:
        report = json.load(handle)
    rows = []
    for corner in report["corners"]:
        seen = {}
        for path in corner["selected_paths"]:
            stage = path["worst_paths"]["setup"][0]["stages"]["stages"][-1]
            if stage["pin"] != path["to_port"]:
                sys.exit(f"path for {path['to_port']} ends at {stage['pin']}")
            seen[path["to_port"], path["to_edge"]] = stage
        if set(seen) != {(p, e) for p in PINS for e in ("rise", "fall")}:
            sys.exit(f"{corner['corner']}: incomplete pin/edge coverage")
        for edge in ("rise", "fall"):
            arrival = {p: seen[p, edge]["path_ns"] for p in PINS}
            first = min(arrival, key=arrival.get)
            last = max(arrival, key=arrival.get)
            print(
                f"{corner['corner']} {edge}: earliest {first} {arrival[first]:.3f} ns, "
                f"latest {last} {arrival[last]:.3f} ns, "
                f"spread {arrival[last] - arrival[first]:.3f} ns"
            )
            rows += [
                (corner["corner"], edge, p, seen[p, edge]["path_ns"], seen[p, edge]["slew_ns"])
                for p in PINS
            ]
    with open(csv_path, "w", newline="") as handle:
        out = csv.writer(handle, lineterminator="\n")
        out.writerow(("corner", "edge", "pin", "arrival_ns", "slew_ns"))
        out.writerows(rows)


if __name__ == "__main__":
    main(*sys.argv[1:])
