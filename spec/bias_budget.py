#!/usr/bin/env python3
"""Arithmetic behind spec/bias-interface.md (issue #5). Stdlib only.

    python3 spec/bias_budget.py            # print every derived number
    python3 spec/bias_budget.py --check    # exit 1 if the document disagrees

This is a calculation from published figures and model-file constants. It is
not a simulation of the bias chain, which does not exist.
"""

import math
import pathlib
import sys

# --- assumptions (nothing here is ratified) ---------------------------------
I_FS = 2.000e-3  # A, nominal full scale
I_FS_LIMITS = (1.8e-3, 2.2e-3)  # README row, 2 mA +/-10 %
MIRROR = 1023 / 10  # array units : reference units
V_REF = 1.20  # V, sky130-bandgap target
DIV_N, DIV_D = 4, 5  # divider taps 4 of 5 equal units
R_DIV_UNIT = 120e3  # ohm
R_EXT = 49.3e3  # ohm, E192 value
R_TOL, R_TCR, DT_MAX = 0.005, 25e-6, 98.0  # part requirement
I_LEAK = 100e-9  # A, requirement
E_MIRROR = 0.02  # allocation

# --- sibling figures --------------------------------------------------------
BG_TARGET = (1.176, 1.224)  # README @86af3fd, target
BG_MC = (1.164231, 1.238448)  # DR-005 qualification, schematic, mean -/+ 3 sigma
BG_PEX = (0.921166, 1.05692)  # record 20261124-181216, post-layout, -40..125 C
BG_PEX_27 = 1.0045  # mid of 1.002..1.007 V
OA_VOS = 26.59e-3  # V, |mean| + 3 sigma, 27 C, 1.8 V, DR-007 widths
OA_ICMR = (0.7408, 1.0853)  # V, intersection of 45 points, 40 dB CMRR criterion
OA_ICMR_TARGET = (0.888, 1.024)  # V

# --- PDK constants, libs.tech/combined/continuous @ open_pdks f6eeac7 -------
RS_HIGH_PO = {"ll": 277.0, "tt": 325.0, "hh": 370.0}  # ohm/sq
HEAD_FACTOR = {"ll": 0.875, "tt": 1.0, "hh": 1.125}
RHEAD_PS = 345.8312
TC1, TC2, TNOM = 0.514e-3, 0.122e-5, 30.0  # body only; head has none
W = 1.0  # um
WEFF = W - 0.001
MM_BODY, MM_HEAD = 2.060e-2, 6.300e-2  # models_global.spice


def r_high_po(length, corner="tt", temp=27.0):
    head = RHEAD_PS * HEAD_FACTOR[corner] / (WEFF + 0.1558)
    body = RS_HIGH_PO[corner] * (length + 0.247) / WEFF
    dt = temp - TNOM
    return head + body * (1 + TC1 * dt + TC2 * dt * dt)


def length_for(ohm):
    """Drawn length giving `ohm` at tt, 27 C."""
    r0, r1 = r_high_po(0.0), r_high_po(1.0)
    return (ohm - r0) / (r1 - r0)


def divider_mismatch_3sigma():
    length = length_for(R_DIV_UNIT)
    head = RHEAD_PS / (WEFF + 0.1558)
    s_head = head * MM_HEAD / math.sqrt(W)
    s_body = (r_high_po(length) - head) * MM_BODY / math.sqrt(W * length)
    s_unit = math.hypot(s_head, s_body) / R_DIV_UNIT
    # ratio k = Rb/(Rt+Rb), Rb = DIV_N units, Rt = DIV_D - DIV_N units
    k = DIV_N / DIV_D
    s_k = (1 - k) * s_unit * math.sqrt(1 / DIV_N + 1 / (DIV_D - DIV_N))
    return 3 * s_k


def external_extremes():
    lo = (1 - R_TOL) * (1 - R_TCR * DT_MAX)
    hi = (1 + R_TOL) * (1 + R_TCR * DT_MAX)
    return lo, hi


def onchip_extremes():
    """Resistance relative to tt/27 C over ll/hh and -40..125 C."""
    length = length_for(R_EXT)
    values = [r_high_po(length, c, t) / R_EXT for c in RS_HIGH_PO for t in (-40, 27, 125)]
    return min(values), max(values)


def full_scale(vref, r_rel, r_set=R_EXT):
    """Linear worst case (low, high) full-scale current in A."""
    k = DIV_N / DIV_D
    e_div = divider_mismatch_3sigma()
    lo = (vref[0] * k * (1 - e_div) - OA_VOS) / (r_set * r_rel[1]) - I_LEAK
    hi = (vref[1] * k * (1 + e_div) + OA_VOS) / (r_set * r_rel[0]) + I_LEAK
    return lo * MIRROR * (1 - E_MIRROR), hi * MIRROR * (1 + E_MIRROR)


def cases():
    ext = external_extremes()
    r_retuned = BG_PEX_27 * DIV_N / DIV_D / (I_FS / MIRROR)
    return {
        "bandgap target": full_scale(BG_TARGET, ext),
        "bandgap schematic 3-sigma": full_scale(BG_MC, ext),
        "bandgap post-layout, resistor retuned": full_scale(BG_PEX, ext, r_retuned),
        "bandgap post-layout, resistor as chosen": full_scale(BG_PEX, ext),
        "bandgap target, on-chip resistor": full_scale(BG_TARGET, onchip_extremes()),
    }


def report():
    k = DIV_N / DIV_D
    i_ref = V_REF * k / R_EXT
    ext, chip = external_extremes(), onchip_extremes()
    length = length_for(R_EXT)
    pct = lambda x: f"{100 * x:+.2f} %"
    out = {
        "V_set nominal": f"{V_REF * k:.3f} V",
        "V_set over bandgap target": f"{BG_TARGET[0] * k:.3f} to {BG_TARGET[1] * k:.3f} V",
        "V_set over post-layout": f"{BG_PEX[0] * k:.3f} to {BG_PEX[1] * k:.3f} V",
        "margin to measured ICMR, low": f"{1000 * (BG_TARGET[0] * k - OA_ICMR[0]):.0f} mV",
        "margin to measured ICMR, high": f"{1000 * (OA_ICMR[1] - BG_TARGET[1] * k):.0f} mV",
        "divider load on reference": f"{1e6 * V_REF / (DIV_D * R_DIV_UNIT):.1f} uA",
        "divider unit length": f"{length_for(R_DIV_UNIT):.0f} um",
        "divider ratio 3-sigma": f"{100 * divider_mismatch_3sigma():.3f} %",
        "offset on V_set": f"{100 * OA_VOS / (V_REF * k):.2f} %",
        "I_ref": f"{1e6 * i_ref:.2f} uA",
        "nominal full scale": f"{1e3 * i_ref * MIRROR:.3f} mA",
        "leakage term": f"{100 * I_LEAK / i_ref:.2f} %",
        "external R spread": f"{pct(ext[0] - 1)} / {pct(ext[1] - 1)}",
        "on-chip length at W = 1 um": f"{length:.1f} um",
        "on-chip corners at 27 C": f"{pct(r_high_po(length, 'll') / R_EXT - 1)} / {pct(r_high_po(length, 'hh') / R_EXT - 1)}",
        "on-chip tt at -40 / 125 C": f"{pct(r_high_po(length, temp=-40) / R_EXT - 1)} / {pct(r_high_po(length, temp=125) / R_EXT - 1)}",
        "on-chip total spread": f"{pct(chip[0] - 1)} / {pct(chip[1] - 1)}",
    }
    for name, (lo, hi) in cases().items():
        inside = lo >= I_FS_LIMITS[0] and hi <= I_FS_LIMITS[1]
        out[f"full scale, {name}"] = (
            f"{1e3 * lo:.3f} to {1e3 * hi:.3f} mA ({'inside' if inside else 'outside'})"
        )
    return out


def main(argv):
    out = report()
    if "--check" not in argv:
        for key, value in out.items():
            print(f"{key}: {value}")
        return 0
    doc = pathlib.Path(__file__).with_name("bias-interface.md").read_text()
    missing = [f"| {k} | {v} |" for k, v in out.items() if f"| {k} | {v} |" not in doc]
    for row in missing:
        print(f"not in bias-interface.md: {row}", file=sys.stderr)
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
