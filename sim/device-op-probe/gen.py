#!/usr/bin/env python3
"""Write probe.spice and request.json (stdlib only). Run from this directory."""

import json

# name -> (model, polarity, supply node, source-device W/L in um, cascode W/L in um)
DEVICES = {
    "n18": ("sky130_fd_pr__nfet_01v8", "n", "v18", (2.4, 9.6), (4.0, 0.5)),
    "p18": ("sky130_fd_pr__pfet_01v8", "p", "v18", (4.2, 16.9), (8.0, 0.5)),
    "n50": ("sky130_fd_pr__nfet_g5v0d10v5", "n", "v33", (7.0, 20.0), (4.0, 0.6)),
    "p50": ("sky130_fd_pr__pfet_g5v0d10v5", "p", "v33", (15.0, 20.0), (8.0, 0.6)),
}
SOURCE_UA = 2.0  # 20 uA into 10 reference units
MIN_UA = 1.7595  # 1.8 mA / 1023
RAISE_V = 0.45  # cascode source offset from its rail, for body effect


def main() -> None:
    deck = [
        "* Diode-connected device operating points (no mismatch, no stack).",
        "* klt sim adds .lib / .control / .end. W and L are in um (.option scale).",
        "V18 v18 0 DC 1.8",
        "V33 v33 0 DC 3.3",
    ]
    meas = []
    for key, (model, pol, rail, src, cas) in DEVICES.items():
        for tag, (w, l), ua, offset in (
            ("src", src, SOURCE_UA, 0.0),
            ("min", src, MIN_UA, 0.0),
            ("cas", cas, SOURCE_UA, RAISE_V),
        ):
            n = f"{key}{tag}"
            d = f"d{n}"
            s = "0" if pol == "n" else rail
            if offset:
                s = f"s{n}"
                if pol == "n":
                    deck.append(f"V{n} {s} 0 DC {offset}")
                else:
                    deck.append(f"V{n} {rail} {s} DC {offset}")
            bulk = "0" if pol == "n" else rail
            if pol == "n":
                deck.append(f"I{n} {rail} {d} DC {ua}u")
            else:
                deck.append(f"I{n} {d} 0 DC {ua}u")
            deck.append(f"X{n} {d} {d} {s} {bulk} {model} W={w} L={l}")
            m = f"@m.x{n}.m{model}"
            for q in ("vth", "vgs", "vdsat"):
                meas.append({"name": f"{q}_{n}", "expr": f"abs({m}[{q}])", "unit": "V"})
            meas.append({"name": f"gmid_{n}", "expr": f"abs({m}[gm]/{m}[id])", "unit": "1/V"})
    request = {
        "netlist": "probe.spice",
        "engine": "ngspice",
        "models": {"pdk": "sky130A", "lib": "libs.tech/combined/sky130.lib.spice"},
        "analysis": {"kind": "op", "args": ""},
        "measurements": meas,
        "options": {"timeout_s": 600, "keep_artifacts": False},
        "corners": {
            "process": [{"name": c, "sections": [c]} for c in ("tt", "ff", "ss", "fs", "sf")],
            "temperature_c": [-40, 27, 125],
        },
    }
    with open("probe.spice", "w", encoding="utf-8") as fh:
        fh.write("\n".join(deck) + "\n")
    with open("request.json", "w", encoding="utf-8") as fh:
        json.dump(request, fh, indent=2)
        fh.write("\n")


if __name__ == "__main__":
    main()
