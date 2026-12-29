#!/usr/bin/env python3
"""Digital power at the spec section 10 condition (issue #7).

    python3 spec/power-area-check/activity.py        # about a minute

Simulates the as-built netlist (Icarus, a unit delay on every cell) with a
full-scale sine at bin 461 of 1024 updates at 100 MS/s, counts the toggles on
every net, and hands them to `klt sta` per instance pin on the routed DEF and
SPEF at each Liberty corner of flow/request-sta.json. Writes activity.json,
sta.request.json and sta.report.json beside this file. One digital run on this
host; no SPICE. Needs iverilog, openroad, klt and a sky130A install.
"""

from __future__ import annotations

import json
import math
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
NETLIST = ROOT / "flow/results/dac_digital.asbuilt.v"
STAGE = HERE.parent / ".sta-stage"
CYCLES, BIN, PERIOD_NS = 1024, 461, 10.0
UNIT_DELAY_NS = 0.05  # per cell, so decoder glitches are counted (see delayed())
OUTPUT_PINS = {"X", "Y", "Q"}
sys.path.insert(0, str(HERE))
from evidence import matching_sta, publish  # noqa: E402


def codes() -> list[int]:
    return [round(511.5 + 511.5 * math.sin(2 * math.pi * BIN * n / CYCLES))
            for n in range(CYCLES)]


def pdk_root() -> Path:
    for p in (os.environ.get("PDK_ROOT"), "~/.volare", "~/.ciel"):
        if p and (Path(p).expanduser() / "sky130A").is_dir():
            return Path(p).expanduser()
    raise SystemExit("no sky130A install found")


def instances() -> list[tuple[str, dict[str, str]]]:
    """(instance name, {pin: net}) of every cell in the netlist."""
    out = []
    for m in re.finditer(r"^ *(sky130_fd_sc_hd__\w+) +(\\\S+ |\w+) *\((.*?)\);",
                         NETLIST.read_text(), re.M | re.S):
        pins = {p: n.strip() for p, n in re.findall(r"\.(\w+)\(([^()]*)\)", m[3])}
        out.append((m[2].strip().lstrip("\\"), pins))
    return out


def delayed(netlist: str) -> str:
    """The netlist with UNIT_DELAY_NS on every combinational cell output.

    The functional cell models apply `UNIT_DELAY` to flip-flops only; their
    gates switch in zero time, which hides glitches.
    """
    added: list[tuple[str, str]] = []  # (cell output, net)

    def one(m: re.Match) -> str:
        tmp = f"delay_tmp_{len(added)}"
        added.append((tmp, m[2].strip()))
        return f".{m[1]}({tmp})"

    body = re.sub(r"\.([XY])\(([^()]*)\)", one, netlist)
    wires = "".join(f" wire {tmp};\n" for tmp, _ in added)
    assigns = "".join(f" assign #{UNIT_DELAY_NS} {net} = {tmp};\n" for tmp, net in added)
    first = re.search(r"^ *sky130_fd_sc_hd__", body, re.M).start()
    head, end, tail = body[first:].rpartition("endmodule")
    return body[:first] + wires + head + assigns + end + tail


def norm(net: str) -> str:
    return net.replace("\\", "").replace(" ", "")


def simulate(work: Path) -> Path:
    stim = "\n".join(f"{c:03x}" for c in codes())
    (work / "stim.hex").write_text(stim + "\n")
    (work / "netlist.v").write_text(delayed(NETLIST.read_text()))
    # Two passes of the record: the first is warm-up, the second is dumped.
    (work / "tb.v").write_text(f"""`timescale 1ns/1ps
module tb;
  reg clk = 0; reg [9:0] din = 0; reg [9:0] mem [0:{CYCLES - 1}];
  wire [62:0] t_q; wire [3:0] b_q; integer n;
  dac_digital dut (.clk(clk), .b_q(b_q), .din(din), .t_q(t_q));
  always #{PERIOD_NS / 2} clk = ~clk;
  initial begin
    $readmemh("stim.hex", mem);
    for (n = 0; n < {2 * CYCLES}; n = n + 1) begin
      @(posedge clk);
      if (n == {CYCLES}) begin $dumpfile("dump.vcd"); $dumpvars(1, dut); end
      #3 din = mem[n % {CYCLES}];
    end
    @(posedge clk); $finish;
  end
endmodule
""")
    lib = pdk_root() / "sky130A/libs.ref/sky130_fd_sc_hd/verilog"
    subprocess.run(["iverilog", "-g2012", "-DFUNCTIONAL", f"-DUNIT_DELAY=#{UNIT_DELAY_NS}",
                    "-o", "tb.vvp", "tb.v", "netlist.v", str(lib / "primitives.v"),
                    str(lib / "sky130_fd_sc_hd.v")], cwd=work, check=True)
    subprocess.run(["vvp", "tb.vvp"], cwd=work, check=True, stdout=subprocess.DEVNULL)
    return work / "dump.vcd"


def toggles(vcd: Path) -> tuple[dict[str, tuple[float, float]], int]:
    """{net: (transitions per cycle, duty)} over the dumped window."""
    names: dict[str, list[tuple[str, int]]] = {}  # id -> [(name, msb)]
    value: dict[str, str] = {}
    count: dict[tuple[str, int], int] = {}
    high: dict[tuple[str, int], float] = {}
    since: dict[str, float] = {}
    start = now = None
    widths: dict[str, int] = {}
    with vcd.open() as f:
        for line in f:
            tok = line.split()
            if not tok:
                continue
            if tok[0] == "$var":
                ident, ref = tok[3], tok[4]
                rng = re.match(r"\[(\d+):(\d+)\]", tok[5]) if tok[5] != "$end" else None
                widths[ident] = int(tok[2])
                names.setdefault(ident, []).append((norm(ref), int(rng[1]) if rng else -1))
            elif line.startswith("#"):
                now = float(line[1:]) / 1000.0  # ps -> ns
                start = now if start is None else start
            elif now is not None and line[0] in "01xzb":
                if line[0] == "b":
                    new, ident = tok[0][1:], tok[1]
                    pad = "0" if new[0] == "1" else new[0]
                    new = new.rjust(widths[ident], pad)
                else:
                    new, ident = line[0], line[1:].strip()
                old = value.get(ident)
                for name, msb in names[ident]:
                    for i, bit in enumerate(new):
                        key = (name, msb - i if msb >= 0 else -1)
                        if old is not None:
                            if old[i] == "1":
                                high[key] = high.get(key, 0.0) + now - since[ident]
                            if old[i] != bit and old[i] in "01" and bit in "01":
                                count[key] = count.get(key, 0) + 1
                value[ident], since[ident] = new, now
    span = now - start
    for ident, old in value.items():
        for name, msb in names[ident]:
            for i, bit in enumerate(old):
                if bit == "1":
                    key = (name, msb - i if msb >= 0 else -1)
                    high[key] = high.get(key, 0.0) + now - since[ident]
    out = {}
    for ident, refs in names.items():
        for name, msb in refs:
            for i in range(widths[ident]):
                key = (name, msb - i if msb >= 0 else -1)
                full = name if msb < 0 else f"{name}[{msb - i}]"
                out[full] = (count.get(key, 0) / (span / PERIOD_NS), high.get(key, 0.0) / span)
    return out, round(span / PERIOD_NS)


def main() -> None:
    cells = instances()
    with tempfile.TemporaryDirectory() as tmp:
        nets, cycles = toggles(simulate(Path(tmp)))
    # Instance output pins cover every internal net; din and clk are ports, so
    # they are named at the input pins they drive.
    driven = {norm(n) for _, pins in cells for p, n in pins.items() if p in OUTPUT_PINS}
    pins = []
    for inst, conn in cells:
        for pin, net in conn.items():
            key = norm(net)
            if pin in OUTPUT_PINS or key not in driven:
                activity, duty = nets[key]
                pins.append({"pins": [f"{inst}/{pin}"], "activity": round(activity, 5),
                             "duty": round(min(max(duty, 0.0), 1.0), 5)})
    q = [nets[f"t_q[{i}]"][0] for i in range(63)] + [nets[f"b_q[{i}]"][0] for i in range(4)]
    request = json.loads((ROOT / "flow/request-sta.json").read_text())
    request["def"] = "../../flow/results/dac_digital.def"
    request["spef"] = "../../flow/results/dac_digital.spef"
    request["constraints"].pop("report_ports")
    request["constraints"]["power_activity_pins"] = pins
    request_text = json.dumps(request, indent=1) + "\n"
    summary = json.dumps({
        "stimulus": {"updates": CYCLES, "bin": BIN, "period_ns": PERIOD_NS},
        "unit_delay_ns": UNIT_DELAY_NS, "cycles_counted": cycles,
        "pins_annotated": len(pins), "instances": len(cells),
        "output_transitions_per_cycle_mean": round(sum(q) / len(q), 5),
    }, indent=1) + "\n"
    # STA runs on a staged request, at the same depth as this directory so its
    # relative paths hold. The committed set changes only if the run succeeds.
    # The stage sits beside this directory so the request's relative paths hold.
    # Git ignores it, so the report carries no paths to its tool logs.
    STAGE.mkdir(exist_ok=True)
    staged = STAGE / "sta.request.json"
    staged.write_text(request_text)
    sta = subprocess.run(["klt", "sta", str(staged), "--pdk", "sky130A", "--format", "json"],
                         cwd=ROOT, capture_output=True, text=True)
    sys.stderr.write(sta.stderr)
    report = matching_sta(sta.returncode, sta.stdout, request)
    publish(HERE, {"sta.request.json": request_text, "sta.report.json": report,
                   "activity.json": summary})
    print(summary)


if __name__ == "__main__":
    main()
