"""Run the RTL regression of rtl.request.json with cocotb alone (no klt, no PDK).

This is the pull-request check; recorded verdicts still come from
`klt functional-verification`. Usage: python3 run_rtl.py <build-dir>
"""

import json
import sys
from pathlib import Path

from cocotb_tools.check_results import get_results
from cocotb_tools.runner import get_runner

HERE = Path(__file__).resolve().parent


def main(build_dir):
    request = json.loads((HERE / "rtl.request.json").read_text())
    top = request["hdl_toplevel"]
    build_dir = Path(build_dir).resolve()
    runner = get_runner(request["engine"])
    runner.build(sources=[HERE / s for s in request["sources"]], hdl_toplevel=top,
                 build_dir=build_dir, timescale=("1ns", "1ps"))
    results = runner.test(hdl_toplevel=top, test_module=request["testbench"]["module"],
                          test_dir=HERE, build_dir=build_dir,
                          results_xml=str(build_dir / "results.xml"))
    tests, failed = get_results(results)
    return 0 if tests and not failed else 1


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1]))
