#!/usr/bin/env python3
"""Section 6 static linearity yield of the 6+4 array (issue #24).

    python3 static-linearity/score.py            # from sim/: run, write a record
    python3 static-linearity/score.py --verify RECORD_DIR   # re-run and compare

A MODEL, not a circuit simulation of the array and not silicon: independent
Gaussian cell errors and an ASSUMED gradient, loaded by 50 ohm with the
simulated one-cell resistance. Standard library plus a C compiler (``cc``).

Draws. ``random.Random(SEED)`` gives 1023 standard normals per draw, in order:
unary element k (turn-on order) takes cells 16k..16k+15, binary bit b takes
the next 2**b cells. The same draws serve every condition.

Gradient. Element sites are those of layout/switching_sequence.json: site =
row * 8 + col, row 0 at the bottom; x = (col - 3.5) / 3.5 and
y = (row - 3.5) / 3.5. theta is measured from +x toward +y. The relative
current error of a cell is

    GL * p / span(p) + q * GQ * (r2 - 2/3) / span(r2)

with p = x cos theta + y sin theta, r2 = x^2 + y^2, GL = 0.50 %, GQ = 0.20 %
and q = +1 or -1. span() is max minus min over the 63 unary sites, so each
component is exactly its section 6 figure peak to peak across the unary array
at every direction. All 16 cells of a unary element take its centre's value.
The binary block is the 64th site of the order; all 15 of its cells take the
same expression at that site.

Inputs that cannot be graded (non-finite values, a resistance that is not
positive, an output whose endpoint span is not positive) raise; an infinite
resistance is the ideal divider.
"""

from __future__ import annotations

import argparse
import array
import ctypes
import csv
import datetime
import gzip
import hashlib
import io
import json
import math
import random
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
SIM = HERE.parent
REPO = SIM.parent
sys.path[:0] = [str(SIM), str(SIM / "unit-cell")]

import analyze  # noqa: E402
from harness.report import git_provenance  # noqa: E402

SEED = 24
SAMPLES = 10000
CELLS, ELEMS, CODES = 1023, 67, 1024
LOAD = 50.0
SIGMA_FLOOR = 0.0075
GRAD_LINEAR, GRAD_QUADRATIC = 0.005, 0.002
THETAS = tuple(range(0, 360, 45))
SIGNS = (1, -1)
LIMIT = 0.5
MAX_FAILURES = 20
WEIGHTS = (16,) * 63 + (1, 2, 4, 8)
SEQUENCE = REPO / "layout" / "switching_sequence.json"


def committed_order() -> list[int]:
    order = json.loads(SEQUENCE.read_text())["order"]
    if sorted(order) != list(range(64)):
        raise SystemExit(f"{SEQUENCE.name}: order is not a permutation of 64 sites")
    return order


def raster_order() -> list[int]:
    return list(range(64))


def gradient(order: list[int], theta: float, sign: int,
             linear: float = GRAD_LINEAR, quadratic: float = GRAD_QUADRATIC) -> list[float]:
    """Relative gradient error of each of the 67 elements."""
    c, s = math.cos(math.radians(theta)), math.sin(math.radians(theta))

    def parts(site):
        x, y = (site % 8 - 3.5) / 3.5, (site // 8 - 3.5) / 3.5
        return x * c + y * s, x * x + y * y - 2 / 3

    unary = [parts(order[k]) for k in range(63)]
    span_p, span_q = (max(v) - min(v) for v in zip(*unary))

    def field(p, r):
        return linear * p / span_p + sign * quadratic * r / span_q

    return [field(*u) for u in unary] + [field(*parts(order[63]))] * 4


def element_noise(samples: int, seed: int) -> list[list[float]]:
    """Per draw, the sum of each element's own standard-normal cell errors."""
    rng = random.Random(seed)
    out = []
    for _ in range(samples):
        z = [rng.gauss(0.0, 1.0) for _ in range(CELLS)]
        row, at = [], 0
        for w in WEIGHTS:
            row.append(math.fsum(z[at:at + w]))
            at += w
        out.append(row)
    return out


def elements(noise, sigma: float, field: list[float]) -> array.array:
    base = [w * (1.0 + f) for w, f in zip(WEIGHTS, field)]
    out = array.array("d")
    for row in noise:
        out.extend(b + sigma * n for b, n in zip(base, row))
    return out


def divider(z_u: float) -> list[float]:
    """1 / (1 + 50 k / Z_u) for k selected cells; ``z_u`` in ohm."""
    return [1.0 / (1.0 + LOAD * k / z_u) for k in range(CODES)]


class Kernel:
    def __init__(self):
        self._tmp = tempfile.TemporaryDirectory()
        lib = Path(self._tmp.name) / "kernel.so"
        subprocess.run(["cc", "-O2", "-ffp-contract=off", "-shared", "-fPIC", "-o",
                        str(lib), str(HERE / "kernel.c"), "-lm"], check=True)
        self._score = ctypes.CDLL(str(lib)).score

    def score(self, elems: array.array, z_us: list[float]) -> list[list[tuple]]:
        """Per Z_u, per draw: (maxINL_p, maxDNL_p, minDNL_p, ..._n)."""
        n = len(elems) // ELEMS
        if not all(map(math.isfinite, elems)):
            raise ValueError("non-finite element current")
        if not all(z > 0 for z in z_us):  # false for NaN; inf is the ideal divider
            raise ValueError(f"cell resistance not positive: {z_us}")
        dividers = array.array("d", [d for z in z_us for d in divider(z)])
        out = array.array("d", bytes(8 * 6 * n * len(z_us)))
        ptr = lambda a: ctypes.cast(a.buffer_info()[0], ctypes.POINTER(ctypes.c_double))
        if self._score(n, ptr(elems), len(z_us), ptr(dividers), ptr(out)):
            raise ValueError("output with a non-finite current or a non-positive "
                             "endpoint span")
        return [[tuple(out[(z * n + d) * 6:(z * n + d) * 6 + 6]) for d in range(n)]
                for z in range(len(z_us))]


def draw_fails(stats: tuple) -> tuple[bool, bool, bool]:
    """(INL, DNL magnitude, monotonicity) failure of one draw, either output."""
    ip, hp, lp, in_, hn, ln = stats
    return (abs(ip) > LIMIT or abs(in_) > LIMIT,
            max(hp, -lp, hn, -ln) > LIMIT,
            min(lp, ln) <= -1.0)


def summarize(draws: list[tuple]) -> dict:
    flags = [draw_fails(s) for s in draws]
    failures = sum(any(f) for f in flags)
    inl = sorted(max(abs(s[0]), abs(s[3])) for s in draws)
    return {
        "failures": failures,
        "fail_inl": sum(f[0] for f in flags),
        "fail_dnl": sum(f[1] for f in flags),
        "fail_monotonic": sum(f[2] for f in flags),
        "inl_p997_lsb": inl[math.ceil(0.997 * len(inl)) - 1],
        "inl_max_lsb": inl[-1],
        "dnl_max_lsb": max(max(s[1], s[4]) for s in draws),
        "dnl_min_lsb": min(min(s[2], s[5]) for s in draws),
        "verdict": verdict(failures),
    }


def verdict(failures: int) -> str:
    return "pass" if failures <= MAX_FAILURES else "fail"


def positive(value: float, what: str) -> float:
    if not (math.isfinite(value) and value > 0):
        raise SystemExit(f"invalid measurement: {what} = {value}")
    return value


def inputs() -> dict:
    """Z_u per PVT point and the mismatch spread, from the archived unit-cell run."""
    bundle = analyze.RECORDS / analyze.RUN_RECORD
    gen = analyze.gen = analyze.load_generator(bundle, analyze.run_decks)
    units = analyze.read_logs(bundle)
    pvt = analyze.Pvt(analyze.of_phase(units, "pvt"))
    vcas = gen.CHOSEN_VCAS
    z_u = []
    for p in gen.PROCESS:
        for t in gen.TEMPS:
            for v in gen.SUPPLIES:
                values = []
                for ua in gen.CELL_CURRENTS:
                    if pvt.margins("n18", p, t, v, ua, vcas) is None:
                        raise SystemExit(f"cell cannot be biased at {p} {t} {v}")
                    for d in gen.DROPS:
                        name = f"g_{pvt.cell('n18', ua, vcas, d)}"
                        g = positive(pvt.v(p, t, v, name), f"{name} at {p} {t} {v}")
                        values.append(1 / g)
                z_u.append({"process": p, "temp_c": t, "supply_v": v, "z_u_ohm": min(values)})
    spreads = {}
    mm = analyze.of_phase(units, "mm")
    for name in sorted(u for u in mm if u.startswith("mm_") and "_mm_" in u):
        x = [positive(mm[name][f"cell_{i:04d}"], f"{name} cell {i}")
             for i in range(gen.MM_CELLS)]
        mean = math.fsum(x) / len(x)
        spreads[name] = math.sqrt(math.fsum((v - mean) ** 2 for v in x) / (len(x) - 1)) / mean
    cv = max(spreads.values())
    upper = cv * math.sqrt((gen.MM_CELLS - 1) / analyze.chi2_low(gen.MM_CELLS - 1))
    return {"unit_cell_record": analyze.RUN_RECORD, "z_u": z_u,
            "measured_sigma": cv, "measured_sigma_upper95": upper,
            "graded_sigma": max(SIGMA_FLOOR, cv)}


FIELDS = ("process", "temp_c", "supply_v", "theta_deg", "quadratic_sign", "z_u_mohm",
          "spread_pct", "failures", "fail_inl", "fail_dnl", "fail_monotonic",
          "inl_p997_lsb", "inl_max_lsb", "dnl_max_lsb", "dnl_min_lsb", "verdict")


def campaign(kernel: Kernel, noise, z_u: list[dict], sigma: float, order: list[int],
             thetas=THETAS, signs=SIGNS) -> list[dict]:
    rows = {}
    for theta in thetas:
        for sign in signs:
            elems = elements(noise, sigma, gradient(order, theta, sign))
            results = kernel.score(elems, [p["z_u_ohm"] for p in z_u])
            for point, draws in zip(z_u, results):
                s = summarize(draws)
                key = (point["process"], point["temp_c"], point["supply_v"], theta, sign)
                rows[key] = {
                    "process": point["process"], "temp_c": point["temp_c"],
                    "supply_v": f"{point['supply_v']:.2f}", "theta_deg": theta,
                    "quadratic_sign": f"{sign:+d}",
                    "z_u_mohm": f"{point['z_u_ohm'] / 1e6:.3f}",
                    "spread_pct": f"{100 * sigma:.4f}",
                    **{k: (f"{v:.5f}" if isinstance(v, float) else v) for k, v in s.items()}}
            print(f"sigma {100 * sigma:.3f} %: theta {theta}, sign {sign:+d} done", flush=True)
    order_of = {(p["process"], p["temp_c"], p["supply_v"]): i for i, p in enumerate(z_u)}
    return [rows[k] for k in sorted(rows, key=lambda k: (order_of[k[:3]], k[3], -k[4]))]


def csv_text(rows: list[dict]) -> str:
    out = io.StringIO()
    writer = csv.DictWriter(out, FIELDS, lineterminator="\n")
    writer.writeheader()
    writer.writerows(rows)
    return out.getvalue()


def deterministic_case(kernel: Kernel, z_u: float, order: list[int], theta: float,
                       sign: int, linear: float, quadratic: float) -> dict:
    """One array with no mismatch."""
    field = gradient(order, theta, sign, linear, quadratic)
    stats = kernel.score(elements([[0.0] * ELEMS], 0.0, field), [z_u])[0][0]
    inl_fail, dnl_fail, mono_fail = draw_fails(stats)
    return {"z_u_mohm": z_u / 1e6, "theta_deg": theta, "quadratic_sign": sign,
            "gradient_linear_pp": linear, "gradient_quadratic_pp": quadratic,
            "inl_p_lsb": stats[0], "inl_n_lsb": stats[3],
            "passes": not (inl_fail or dnl_fail or mono_fail)}


def controls(kernel: Kernel, z_min: float) -> dict:
    return {
        "identical_cells_at_12.8_mohm": deterministic_case(
            kernel, 12.8e6, committed_order(), 0, 1, 0.0, 0.0),
        "raster_fixed_gradient": deterministic_case(
            kernel, z_min, raster_order(), 90, 1, GRAD_LINEAR, GRAD_QUADRATIC),
        "committed_order_same_gradient": deterministic_case(
            kernel, z_min, committed_order(), 90, 1, GRAD_LINEAR, GRAD_QUADRATIC),
    }


def draws_digest(noise) -> str:
    return hashlib.sha256(array.array("d", [v for row in noise for v in row]).tobytes()).hexdigest()


def run() -> tuple[dict, str, str]:
    data = inputs()
    kernel = Kernel()
    order = committed_order()
    noise = element_noise(SAMPLES, SEED)
    graded = campaign(kernel, noise, data["z_u"], data["graded_sigma"], order)
    sensitivity = campaign(kernel, noise, data["z_u"], data["measured_sigma_upper95"], order)
    meta = {
        "evidence": "model with an assumed gradient; not an array circuit simulation, "
                    "not silicon. No ground or bias IR drop, no extracted gradient, "
                    "no layout parasitics.",
        "seed": SEED, "samples_per_condition": SAMPLES, "draws_sha256": draws_digest(noise),
        "conditions": len(graded), "max_failures": MAX_FAILURES, "inl_dnl_limit_lsb": LIMIT,
        "load_ohm": LOAD, "gradient_linear_pp": GRAD_LINEAR,
        "gradient_quadratic_pp": GRAD_QUADRATIC, "thetas_deg": THETAS, "signs": SIGNS,
        "switching_sequence_sha256": hashlib.sha256(SEQUENCE.read_bytes()).hexdigest(),
        **{k: v for k, v in data.items()},
        "graded": overall(graded), "sensitivity": overall(sensitivity),
        "controls": controls(kernel, min(p["z_u_ohm"] for p in data["z_u"])),
    }
    return meta, csv_text(graded), csv_text(sensitivity)


def overall(rows: list[dict]) -> dict:
    worst = max(rows, key=lambda r: r["failures"])
    failing = sum(r["verdict"] == "fail" for r in rows)
    return {"spread_pct": rows[0]["spread_pct"], "conditions_failing": failing,
            "qualifies": failing == 0, "worst_condition": worst}


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--verify", type=Path)
    args = ap.parse_args(argv)
    meta, graded, sensitivity = run()
    if args.verify:
        bad = [name for name, text in (("graded", graded), ("sensitivity", sensitivity))
               if gzip.decompress((args.verify / f"{name}.csv.gz").read_bytes()).decode() != text]
        recorded = json.loads((args.verify / "run.json").read_text())
        if any(recorded.get(k) != v for k, v in json.loads(json.dumps(meta)).items()):
            bad.append("run.json")
        print(f"differs: {bad}" if bad else "record reproduced: both tables, and run.json "
              "apart from git, Python and compiler provenance")
        return 1 if bad else 0
    git = git_provenance(REPO)
    stamp = datetime.datetime.now(datetime.timezone.utc).strftime("%Y%m%d-%H%M%S")
    bundle = HERE / "records" / f"{stamp}-yield-{git['commit'][:7]}"
    bundle.mkdir(parents=True)  # append only
    cc = subprocess.run(["cc", "--version"], capture_output=True, text=True).stdout.splitlines()[0]
    meta.update(git=git, python=sys.version.split()[0], cc=cc)
    (bundle / "run.json").write_text(json.dumps(meta, indent=1) + "\n")
    for name, text in (("graded", graded), ("sensitivity", sensitivity)):
        (bundle / f"{name}.csv.gz").write_bytes(gzip.compress(text.encode(), mtime=0))
    print(json.dumps({k: meta[k] for k in ("graded", "sensitivity", "controls")}, indent=1))
    print(f"wrote {bundle}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
