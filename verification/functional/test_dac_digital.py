"""Regression for `dac_digital`: 6-bit unary + 4-bit binary, one register bank.

Run through `klt functional-verification` (see ../README.md). The same module
runs on the RTL, the synthesized netlist and the routed as-built netlist. It is
a zero-delay functional check: no SDF is annotated and no timing is verified.

Adapted from the checks in `2AMLogic/gf180-current-dac`
`verification/functional/test_dac_digital.py` at commit 3a59d8d.

Schedule, per code: `din` changes on a falling edge; just before the next rising
edge both output buses must still hold the previous code; just after it both
must hold the new one.
"""

import cocotb
from cocotb.clock import Clock
from cocotb.triggers import FallingEdge, RisingEdge, Timer

N_CODES = 1024
N_THERMO = 63


def _expected(code):
    """`(t_q, b_q)` for `code`: `t_q[i] == (din[9:4] > i)`, `b_q == din[3:0]`."""
    thermo = sum(1 << i for i in range(N_THERMO) if (code >> 4) > i)
    return thermo, code & 0xF


def _outputs(dut, where):
    """Sample both buses at one instant; any X or Z bit fails."""
    values = []
    for name, width in (("t_q", N_THERMO), ("b_q", 4)):
        text = str(getattr(dut, name).value)
        assert len(text) == width and set(text) <= {"0", "1"}, (
            f"{name} is not {width} resolved bits ({text}) {where}"
        )
        values.append(int(text, 2))
    return tuple(values)


async def _start(dut):
    """Start the 10 ns clock and capture code 0 (the flops have no reset)."""
    cocotb.start_soon(Clock(dut.clk, 10, unit="ns").start())
    dut.din.value = 0
    await RisingEdge(dut.clk)
    await RisingEdge(dut.clk)
    await FallingEdge(dut.clk)


async def _step(dut, prev, code):
    """From a falling edge, apply `code` and check the capture of it."""
    dut.din.value = code
    await Timer(4, unit="ns")  # 1 ns before the capturing edge
    where = f"before the edge that captures code {code}"
    assert _outputs(dut, where) == _expected(prev), f"outputs moved early {where}"
    await RisingEdge(dut.clk)
    await Timer(1, unit="ns")
    where = f"after the edge that captures code {code}"
    got = _outputs(dut, where)
    want = _expected(code)
    assert got == want, (
        f"{where}: t_q={got[0]:#018x} b_q={got[1]}, "
        f"want t_q={want[0]:#018x} b_q={want[1]}"
    )
    await FallingEdge(dut.clk)
    return got


@cocotb.test()
async def test_all_codes_and_major_carries(dut):
    """All 1024 codes in order; each major carry adds exactly one line."""
    await _start(dut)
    prev_code, prev_t, carries = 0, 0, 0
    for code in range(N_CODES):
        got_t, _ = await _step(dut, prev_code, code)
        if code and code % 16 == 0:
            assert got_t ^ prev_t == 1 << (code // 16 - 1), (
                f"major carry at code {code} flipped {got_t ^ prev_t:#018x}"
            )
            carries += 1
        prev_code, prev_t = code, got_t
    assert carries == 63, f"exercised {carries} major carries, want 63"


@cocotb.test()
async def test_end_codes(dut):
    """Codes 0 and 1023 against literals, stepping between the two ends."""
    await _start(dut)
    literals = {0: (0, 0), 1023: ((1 << 63) - 1, 15)}
    prev = 0
    for code in (1023, 0, 1023):
        assert await _step(dut, prev, code) == literals[code], f"end code {code}"
        prev = code
