"""Compose the unit-cell decks (issue #3). Standard library only, deterministic.

Models are named through ``$PDK_ROOT``, which the runner sets. W and L are in
um (the PDK library sets ``.option scale``).
"""

from __future__ import annotations

import math

LIB = "$PDK_ROOT/sky130A/libs.tech/combined/sky130.lib.spice"

PROCESS = ("tt", "ff", "ss", "fs", "sf")
TEMPS = (-40, 27, 125)
SUPPLIES = (1.62, 1.80, 1.98)  # 1.8 V devices; the 5 V-gate set uses x 11/6

# Unit currents in uA: 1.8 mA / 1023, 2.0 mA / 1023, 2.2 mA / 1023, and the
# 2 uA the issue names for gm/Id.
I_MIN, I_NOM, I_MAX, I_REF = 1.7595, 1.9550, 2.1505, 2.0
CELL_CURRENTS = (I_MIN, I_NOM, I_MAX)
DROPS = (0.0, 0.075, 0.15)  # output below the load rail, V (PMOS: above ground)
F_CAP = 45e6

# Sizes in um. ``src`` is the current source, ``cas`` the cascode, ``sw`` each
# of the two differential switches. ``vcas`` lists the cascode gate voltages
# tried, measured from the source device's rail.
CANDIDATES = {
    "n18": {"model": "sky130_fd_pr__nfet_01v8", "pol": "n", "supply": 1.0,
            "src": (3.8, 15.2), "cas": (2.0, 0.5), "sw": (1.0, 0.18),
            "vcas": (1.05, 1.10, 1.15, 1.20)},
    "p18": {"model": "sky130_fd_pr__pfet_01v8", "pol": "p", "supply": 1.0,
            "src": (3.0, 12.0), "cas": (4.0, 0.5), "sw": (2.0, 0.18),
            "vcas": (1.05, 1.15)},
    "n50": {"model": "sky130_fd_pr__nfet_g5v0d10v5", "pol": "n", "supply": 11 / 6,
            "src": (8.0, 20.0), "cas": (2.0, 0.6), "sw": (1.0, 0.5),
            "vcas": (1.50, 1.65, 1.80)},
}
CHOSEN_VCAS = 1.15  # n18, used by the mismatch decks
MM_CELLS = 1000
# Source/drain diffusion length, um: the PDK Xschem symbols' single-finger
# default. The model wrappers otherwise default AD, AS, PD and PS to zero.
DIFF_UM = 0.29


def _tag(value: float) -> str:
    return f"{round(value * 1000)}"


def _mos(name, d, g, s, b, model, wl) -> str:
    w, l = wl
    area, perim, squares = w * DIFF_UM, 2 * (w + DIFF_UM), DIFF_UM / w
    return (f"X{name} {d} {g} {s} {b} {model} w={w} l={l} "
            f"ad={area:.6g} as={area:.6g} pd={perim:.6g} ps={perim:.6g} "
            f"nrd={squares:.6g} nrs={squares:.6g}")


def _op(name, model, q) -> str:
    return f"@m.x{name}.m{model}[{q}]"


def _rails(c, vdd):
    """(source rail, output voltage for a drop, on gate, off gate)."""
    if c["pol"] == "n":
        return "0", lambda drop: vdd - drop, vdd, 0.0
    return "vr", lambda drop: drop, 0.0, vdd


def _replica(c, key, tag, ua, vcas, vdd) -> list[str]:
    """Diode-connected copy of the cell, fed by an ideal current: sets vb."""
    m, rail = c["model"], _rails(c, vdd)[0]
    on = _rails(c, vdd)[2]
    vc = vcas if c["pol"] == "n" else vdd - vcas
    t = f"{key}{tag}"
    current = (f"Ir{t} top vb{t} DC {ua}u" if c["pol"] == "n"
               else f"Ir{t} vb{t} 0 DC {ua}u")
    return [
        f"Vc{t} vc{t} 0 DC {vc:.4f}",
        f"Vg{t} on{t} 0 DC {on:.4f}",
        current.replace("top", f"v{key}"),
        _mos(f"rs{t}", f"ra{t}", f"vb{t}", rail, rail, m, c["src"]),
        _mos(f"rc{t}", f"rb{t}", f"vc{t}", f"ra{t}", rail, m, c["cas"]),
        _mos(f"rw{t}", f"vb{t}", f"on{t}", f"rb{t}", rail, m, c["sw"]),
        # Buffered copy, so the cells under test do not couple through vb.
        f"Eg{t} g{t} 0 vb{t} 0 1",
    ]


def _cell(c, name, gates, vout, off_gate, vdd) -> list[str]:
    """One cell: source, cascode, switch on to ``p<name>``, switch off to ``n<name>``."""
    m, rail = c["model"], _rails(c, vdd)[0]
    return [
        f"Vo{name} p{name} 0 DC {vout:.4f} AC 0",
        f"Vn{name} n{name} 0 DC {vout:.4f} AC 0",
        f"Voff{name} off{name} 0 DC {off_gate:.4f}",
        _mos(f"s{name}", f"a{name}", f"g{gates}", rail, rail, m, c["src"]),
        _mos(f"c{name}", f"b{name}", f"vc{gates}", f"a{name}", rail, m, c["cas"]),
        _mos(f"w{name}", f"p{name}", f"on{gates}", f"b{name}", rail, m, c["sw"]),
        _mos(f"z{name}", f"n{name}", f"off{name}", f"b{name}", rail, m, c["sw"]),
    ]


def _deck(title, section, temp, body, control) -> str:
    return "\n".join([f"* {title}", f'.lib "{LIB}" {section}', f".temp {temp}", *body,
                      ".control", "set numdgt=12", *control, ".endc", ".end"]) + "\n"


def _emit(control, name, expr):
    control += [f"let {name} = {expr}", f"print {name}"]


def pvt_deck(process: str, temp: int, supply: float) -> str:
    body, control, cells, diodes = [], ["op"], [], []
    for key, c in CANDIDATES.items():
        vdd = round(supply * c["supply"], 4)
        body.append(f"V{key} v{key} 0 DC {vdd}")
        rail_node = "0"
        if c["pol"] == "p":
            body.append(f"Vrail vr 0 DC {vdd}")
            rail_node = "vr"
        _, out, _, off_gate = _rails(c, vdd)
        for ua in CELL_CURRENTS:
            for vcas in c["vcas"]:
                tag = f"i{_tag(ua)}v{_tag(vcas)}"
                body += _replica(c, key, tag, ua, vcas, vdd)
                for drop in DROPS:
                    name = f"{key}{tag}d{_tag(drop)}"
                    body += _cell(c, name, f"{key}{tag}", out(drop), off_gate, vdd)
                    body.append(f"Ib{name} 0 b{name} DC 0 AC 0")
                    cells.append((c, name))
        # Diode-connected source device alone, for gm/Id.
        for ua in (I_MIN, I_REF, I_MAX):
            name = f"{key}i{_tag(ua)}"
            body.append(f"Id{name} v{key} d{name} DC {ua}u" if c["pol"] == "n"
                        else f"Id{name} d{name} 0 DC {ua}u")
            body.append(_mos(f"d{name}", f"d{name}", f"d{name}", rail_node, rail_node,
                             c["model"], c["src"]))
            diodes.append((c, name))
    for c, name in diodes:
        d = f"d{name}"
        _emit(control, f"gmid_{name}", f"abs({_op(d, c['model'], 'gm')}/{_op(d, c['model'], 'id')})")
        for q in ("vth", "vgs", "vdsat"):
            _emit(control, f"{q}_{name}", f"abs({_op(d, c['model'], q)})")
    for c, name in cells:
        m = c["model"]
        for dev, x in (("src", "s"), ("cas", "c"), ("sw", "w")):
            _emit(control, f"vds{dev}_{name}", f"abs({_op(x + name, m, 'vds')})")
            _emit(control, f"vdsat{dev}_{name}", f"abs({_op(x + name, m, 'vdsat')})")
        _emit(control, f"gmid_{name}", f"abs({_op('s' + name, m, 'gm')}/{_op('s' + name, m, 'id')})")
        _emit(control, f"iout_{name}", f"abs(i(vo{name}))")
        _emit(control, f"vbias_{name}", f"v(vb{name.rsplit('d', 1)[0]})")
    # Output conductance at 1 Hz; then capacitances at F_CAP. The cells are
    # independent, so all are excited together.
    names = [n for _, n in cells]
    w = 2 * math.pi * F_CAP
    for label, sources, freq, expr in (
        ("g", "vo", "1", "-real(i(vo{n}))"),
        ("con", "vo", "45meg", f"-imag(i(vo{{n}}))/{w}"),
        ("coff", "vn", "45meg", f"-imag(i(vn{{n}}))/{w}"),
        ("csn", "ib", "45meg", f"imag(1/v(b{{n}}))/{w}"),
    ):
        control += [f"alter {sources}{n} ac = 1" for n in names]
        control.append(f"ac lin 1 {freq} {freq}")
        for n in names:
            _emit(control, f"{label}_{n}", expr.format(n=n))
        control += [f"alter {sources}{n} ac = 0" for n in names]
    return _deck(f"unit cell {process} {temp} C {supply} V", process, temp, body, control)


def mismatch_deck(section: str, temp: int, seed: int, ua: float,
                  cells: int = MM_CELLS) -> str:
    """``cells`` whole cells and ``cells`` bare source devices, one instance each.

    Lowest supply, output at the compliance limit. A bare source's drain is
    held at the source Vds of the replica, so it shows the source's own spread.
    """
    key, c = "n18", CANDIDATES["n18"]
    vdd, drop, tag = SUPPLIES[0], DROPS[-1], "m"
    body = [f".option seed={seed}", f"V{key} v{key} 0 DC {vdd}",
            *_replica(c, key, tag, ua, CHOSEN_VCAS, vdd),
            f"Ea ma 0 ra{key}{tag} 0 1"]
    control = ["op"]
    for i in range(cells):
        name = f"{i:04d}"
        body += _cell(c, name, f"{key}{tag}", vdd - drop, 0.0, vdd)
        body += [f"Va{name} d{name} ma DC 0",
                 _mos(f"b{name}", f"d{name}", f"g{key}{tag}", "0", "0", c["model"], c["src"])]
    for i in range(cells):
        _emit(control, f"cell_{i:04d}", f"-i(vo{i:04d})")
        _emit(control, f"src_{i:04d}", f"abs({_op(f'b{i:04d}', c['model'], 'id')})")
    _emit(control, "gmid_first", f"abs({_op('b0000', c['model'], 'gm')}/{_op('b0000', c['model'], 'id')})")
    return _deck(f"unit cell mismatch {section} {temp} C seed {seed} {ua} uA",
                 section, temp, body, control)


def run_params() -> dict:
    """What a record freezes so its tables can be labelled without this file."""
    return {"candidates": {k: {d: list(c[d]) for d in ("src", "cas", "sw")}
                           for k, c in CANDIDATES.items()},
            "chosen_vcas": CHOSEN_VCAS, "mm_cells": MM_CELLS, "diff_um": DIFF_UM}


def pvt_units() -> dict[str, str]:
    return {f"pvt_{p}_{t}_{_tag(v)}": pvt_deck(p, t, v)
            for p in PROCESS for t in TEMPS for v in SUPPLIES}


def mismatch_units(corners, seed: int = 1) -> dict[str, str]:
    """``corners`` is (process, temperature, unit current) triples.

    Each runs under ``<process>_mm`` and under the plain section with the same
    seed (zero-spread control); the first is replayed.
    """
    units = {}
    for process, temp, ua in corners:
        for section in (f"{process}_mm", process):
            units[f"mm_{section}_{temp}_i{_tag(ua)}"] = mismatch_deck(section, temp, seed, ua)
    first = next(iter(units))
    units["replay_" + first] = units[first]
    return units
