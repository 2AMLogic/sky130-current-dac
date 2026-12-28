#!/usr/bin/env python3
"""Arithmetic behind spec/target-spec.md and DR-0001 (stdlib only).

Device numbers are read from the committed probe record; everything else is
an input named below. Run: python3 spec/calc.py
"""

import json
import math
from pathlib import Path

RECORD = Path(__file__).resolve().parent.parent / (
    "sim/device-op-probe/records/20261228-klt-sim-18f65eed18cb.json"
)

# PDK inputs: models_global.spice, threshold mismatch coefficient in V*um.
A_VT = {"n18": 3.356e-3, "p18": 5.856e-3, "n50": 8.2e-3, "p50": 1.2e-2}
MIN_RAIL = {"n18": 1.62, "p18": 1.62, "n50": 2.97, "p50": 2.97}
DROP_V = 0.15  # draft compliance: output within this of the load rail
MARGIN_V = 0.10  # assumed Vds allowance above Vdsat for source and cascode
SIGMA_SOURCE = 0.005
CELLS = 1023
MIRROR = 1023 / 10
IFS_NOM = 2.000e-3


def corners() -> dict:
    data = json.loads(RECORD.read_text(encoding="utf-8"))
    return {
        c["corner_id"].replace("/novdd", ""): {m["name"]: m["value"] for m in c["measurements"]}
        for c in data["corners"]
    }


def supply_table(data: dict) -> None:
    print("## Source device: area floor and mismatch")
    print("dev | max gm/Id (corner) | area floor um2 | 1023x mm2 | sigma_Vth mV at 41 um2 | sigma_I % at 41 um2")
    for k, a in A_VT.items():
        g, where = max((v[f"gmid_{k}min"], c) for c, v in data.items())
        area = (a * g / SIGMA_SOURCE) ** 2
        s_v = a / math.sqrt(41.0)
        print(f"{k} | {g:.2f} ({where}) | {area:.1f} | {area * CELLS / 1e6:.3f} | {s_v * 1e3:.2f} | {100 * g * s_v:.2f}")

    print("\n## Stack at minimum rail, worst temperature per process corner (V)")
    print("dev | process | src Vdsat | casc Vdsat | switch Vdsat | saturation margin | casc gate room | switch gate room")
    for k in A_VT:
        rail = MIN_RAIL[k]
        avail = rail - DROP_V
        for p in ("tt", "ff", "ss", "fs", "sf"):
            pts = [v for c, v in data.items() if c.split("/")[0] == p]
            src = max(v[f"vdsat_{k}src"] for v in pts)
            cas = max(v[f"vdsat_{k}cas"] for v in pts)
            # Gate voltage, measured from the source-side rail, needed by the
            # cascode (above V1) and the switch (above V2). The probed Vgs has
            # the source 0.45 V off its rail, so body effect is included
            # approximately.
            casc_room = min(
                rail - (v[f"vdsat_{k}src"] + MARGIN_V) - v[f"vgs_{k}cas"] for v in pts
            )
            sw_room = min(
                rail
                - (v[f"vdsat_{k}src"] + MARGIN_V)
                - (v[f"vdsat_{k}cas"] + MARGIN_V)
                - v[f"vgs_{k}cas"]
                for v in pts
            )
            margin = avail - src - 2 * cas
            print(f"{k} | {p} | {src:.3f} | {cas:.3f} | {cas:.3f} | {margin:.3f} | {casc_room:+.3f} | {sw_room:+.3f}")


def impedance() -> None:
    print("\n## SFDR-derived limits (first-order model)")
    for sfdr, fs in ((60, 100e6), (70, 200e6), (70, 100e6), (50, 50e6)):
        eps = 4 / 10 ** (sfdr / 20)
        z = CELLS * 50 / eps
        c = eps / (2 * math.pi * 0.45 * fs * 50)
        print(f"{sfdr} dBc at {0.45 * fs / 1e6:g} MHz: Zunit >= {z / 1e6:.2f} Mohm, dC <= {c * 1e15:.0f} fF")


def loaded_inl(z_unit: float) -> float:
    """Largest |INL| (LSB, endpoint) of identical cells driving 50 ohm."""
    g = 50 / z_unit
    return max(abs(k * (1 + CELLS * g) / (1 + k * g) - k) for k in range(CELLS + 1))


def load_inl() -> None:
    print("\n## INL from load and finite cell resistance alone")
    for z in (12.8e6, 26.2e6):
        print(f"Zunit {z / 1e6:g} Mohm: max INL {loaded_inl(z):.3f} LSB")


def full_scale() -> None:
    print("\n## Full-scale extremes (allocated limits, linear worst case)")
    ref, div, vos, res, leak, mirror = 0.02, 0.0025, 0.029, (0.005, 0.00245), 0.005, 0.02
    r_hi = (1 + res[0]) * (1 + res[1])
    r_lo = (1 - res[0]) * (1 - res[1])
    hi = (((1 + ref) * (1 + div) + vos) / r_lo + leak) * (1 + mirror)
    lo = (((1 - ref) * (1 - div) - vos) / r_hi - leak) * (1 - mirror)
    print(f"Iunit {IFS_NOM / CELLS * 1e6:.4f} uA, Iref {IFS_NOM / MIRROR * 1e6:.3f} uA, mirror {MIRROR}")
    print(f"low {IFS_NOM * lo * 1e3:.4f} mA, high {IFS_NOM * hi * 1e3:.4f} mA (limits 1.8 / 2.2)")


def binom_cdf(k: int, n: int, p: float) -> float:
    term = total = math.exp(n * math.log1p(-p))
    for i in range(1, k + 1):
        term *= (n - i + 1) / i * p / (1 - p)
        total += term
    return total


def yield_rule(n: int = 10_000, p_fail: float = 0.003) -> None:
    k = 0
    while binom_cdf(k + 1, n, p_fail) <= 0.05:
        k += 1
    print(f"\n## Yield rule: N={n}, allowed failures {k} (95% one-sided, fail rate <= {p_fail})")


if __name__ == "__main__":
    d = corners()
    assert len(d) == 15, "expected 5 process x 3 temperature corners"
    supply_table(d)
    impedance()
    load_inl()
    full_scale()
    yield_rule()
