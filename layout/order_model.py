#!/usr/bin/env python3
"""Switching order of the unary array, and the model that compares orders.

    python3 layout/order_model.py            # write switching_sequence.json
    python3 layout/order_model.py --check    # exit 1 if the committed file differs

Ported from `sequence()` and `inl_dnl_samples()` of spec/sizing/size.py in
2AMLogic/gf180-current-dac at 3a59d8d (Apache-2.0). Stdlib only, seeded.

The yields are results of a sizing MODEL: independent Gaussian unit errors
plus an ASSUMED linear + quadratic gradient. They are not a circuit
simulation, not process data and not silicon. The conditions below are the
sibling's, so that its numbers can be reproduced; they are not this repo's
grading rule.
"""

from __future__ import annotations

import argparse
import json
import math
import random
import sys
from pathlib import Path

TABLE = Path(__file__).resolve().parent / "switching_sequence.json"
SEED = 20261017
SAMPLES = 10000
NBITS, UNARY_BITS, BINARY_BITS = 10, 6, 4
SIGMA_U = 0.0075          # unit current sigma, relative
GRAD = (0.005, 0.002)     # ASSUMED linear, quadratic peak-to-peak
INL_LIMIT = 0.5           # LSB


def sequence(side: int, kind: str) -> list[int]:
    """Turn-on order of the unary elements as grid sites (row * side + col)."""
    n = side * side
    if kind == "raster":
        return list(range(n))
    centre = (side - 1) / 2
    seen, pairs = set(), []
    for s in sorted(range(n), key=lambda s: (
            (s % side - centre) ** 2 + (s // side - centre) ** 2, s)):
        if s in seen:
            continue
        seen.update((s, n - 1 - s))       # point-symmetric partner
        pairs.append((s, n - 1 - s))
    if kind == "inout-pairs":
        # pairs taken alternately from the innermost and outermost radius
        lo, hi, out = 0, len(pairs) - 1, []
        while lo <= hi:
            out.extend(pairs[lo])
            lo += 1
            if lo <= hi:
                out.extend(pairs[hi])
                hi -= 1
        return out
    raise ValueError(kind)


def inl_yield(kind: str, samples: int = SAMPLES, seed: int = SEED) -> float:
    """Percent of samples with endpoint-fit max|INL| <= INL_LIMIT."""
    rng = random.Random(seed)
    nu, nsite = 2**UNARY_BITS - 1, 2**UNARY_BITS
    side = math.isqrt(nsite)
    xy = [((i % side) - (side - 1) / 2) / ((side - 1) / 2) for i in range(nsite)]
    yy = [((i // side) - (side - 1) / 2) / ((side - 1) / 2) for i in range(nsite)]
    order = sequence(side, kind)[:nu]
    wu, codes = 2**BINARY_BITS, 2**NBITS
    passed = 0
    for _ in range(samples):
        ang = rng.uniform(0, 2 * math.pi)
        gx, gy = math.cos(ang) * GRAD[0] / 2, math.sin(ang) * GRAD[0] / 2
        q = rng.choice((-1, 1)) * GRAD[1] / 2
        cum = [0.0]
        for s in order:
            field = gx * xy[s] + gy * yy[s] + q * (xy[s] ** 2 + yy[s] ** 2 - 2 / 3)
            cum.append(cum[-1] + rng.gauss(0, SIGMA_U * math.sqrt(wu)) + wu * field)
        bin_ = [rng.gauss(0, SIGMA_U * math.sqrt(2**b)) for b in range(BINARY_BITS)]
        btab = [sum(bin_[k] for k in range(BINARY_BITS) if b >> k & 1) for b in range(wu)]
        val = [c + cum[c // wu] + btab[c % wu] for c in range(codes)]
        gain = (codes - 1) / (val[-1] - val[0])
        base = val[0]
        if max(abs((v - base) * gain - c) for c, v in enumerate(val)) <= INL_LIMIT:
            passed += 1
    return 100.0 * passed / samples


def build() -> str:
    side = math.isqrt(2**UNARY_BITS)
    doc = {
        "description": "Switching sequence of the unary array and the model "
                       "yields that compare it with a row-by-row order. order[k] "
                       "is the site (row * 8 + col, row 0 at the bottom) of the "
                       "k-th unary element to turn on; the last entry is the "
                       "binary block, never switched as a unary. Written by "
                       "layout/order_model.py.",
        "sequence": "inout-pairs",
        "elements_per_side": side,
        "order": sequence(side, "inout-pairs"),
        "model": {
            "evidence": "sizing model with an assumed gradient; not a circuit "
                        "simulation, not silicon",
            "seed": SEED, "samples": SAMPLES, "nbits": NBITS,
            "unary_bits": UNARY_BITS, "binary_bits": BINARY_BITS,
            "sigma_u": SIGMA_U, "gradient_linear_pp": GRAD[0],
            "gradient_quadratic_pp": GRAD[1],
            "gradient_direction": "random direction and sign per sample",
            "inl_limit_lsb": INL_LIMIT,
            "inl_yield_percent": {k: round(inl_yield(k), 2)
                                  for k in ("raster", "inout-pairs")},
        },
    }
    return json.dumps(doc, indent=2) + "\n"


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    text = build()
    if args.check:
        if not TABLE.exists() or TABLE.read_text() != text:
            print(f"{TABLE.name} differs from a fresh run", file=sys.stderr)
            return 1
        print("ok")
        return 0
    TABLE.write_text(text)
    print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
