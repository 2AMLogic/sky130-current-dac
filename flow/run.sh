#!/usr/bin/env bash
# Digital baseline, end to end: synthesis, P&R, timing, regression, LVS, ERC.
# Rewrites flow/results/ and the reports under verification/, then gates them
# with flow/check.py. Run from anywhere; needs yosys, openroad, iverilog and a
# sky130A install. klt is the commit pinned in layout/toolchain.json, run
# through uvx so no host tool is touched. Single-corner engine runs only.
set -euo pipefail
cd "$(dirname "$0")/.."

pin="$(python3 -I -c 'import json;print(json.load(open("layout/toolchain.json"))["klt_install"])')"
klt() { uvx --python 3.13 --from "$pin" --with klayout==0.30.14 --with cocotb==2.0.1 klt "$@"; }
for c in synthesize place-and-route sta functional-verification extract lvs erc; do
  klt --help | grep -qw -- "$c" || { echo "pinned klt lacks '$c'" >&2; exit 1; }
done

rm -rf flow/build
mkdir -p flow/build flow/results verification/lvs verification/erc
res=flow/results
json=(--format json)

klt synthesize flow/request-synth.json --pdk sky130A "${json[@]}" > $res/synth.report.json
cp flow/build/synth/dac_digital_synth.v $res/

klt place-and-route flow/request-par.json --pdk sky130A "${json[@]}" > $res/par.report.json
cp flow/build/par/dac_digital.def flow/build/par/dac_digital.gds $res/
cp flow/build/par/dac_digital.v $res/dac_digital.asbuilt.v
cp flow/build/par/dac_digital_route.spef $res/dac_digital.spef

# The two diagnostic requests exist only for this run (see flow/README.md).
trap 'rm -f flow/request-sta-early0.json flow/request-sta-arrival.json' EXIT
python3 -I flow/sta_variants.py
klt sta flow/request-sta.json --pdk sky130A --work-dir flow/build/sta "${json[@]}" > $res/sta.report.json
klt sta flow/request-sta-early0.json --pdk sky130A --work-dir flow/build/sta-early0 "${json[@]}" > $res/sta-early0.report.json
klt sta flow/request-sta-arrival.json --pdk sky130A --work-dir flow/build/sta-arrival "${json[@]}" > flow/build/sta-arrival.report.json
python3 -I flow/arrivals.py flow/build/sta-arrival.report.json $res/arrivals.csv | tee $res/arrivals.summary.txt
gzip -n -9 -c flow/build/sta-arrival.report.json > $res/sta-arrival.report.json.gz

fv=verification/functional
for n in rtl synth asbuilt; do
  klt functional-verification $fv/$n.request.json -o "$PWD/flow/build/fv-$n" "${json[@]}" > $fv/$n.report.json
done
klt functional-verification $fv/rtl.request.json --mutations $fv/mutation.proposals.json \
  -o "$PWD/flow/build/fv-mutation" "${json[@]}" > $fv/mutation.report.json

klt extract $res/dac_digital.gds --deck sky130 --abstract-cells 'sky130_fd_sc_hd__*' \
  --def-net-names --def-pins $res/dac_digital.def --rename-declared-pins --pdk sky130A \
  -o verification/lvs/dac_digital.gate.spice "${json[@]}" > verification/lvs/extract.report.json
klt lvs verification/lvs/request.json "${json[@]}" > verification/lvs/report.json

klt erc --pnr-response $res/par.report.json "${json[@]}" > verification/erc/spec.json
# Exit 4 is `status: not_checked` (no antenna level graded with
# --findings-only); check.py gates on erc_status instead.
klt erc $res/dac_digital.gds verification/erc/spec.json --findings-only "${json[@]}" \
  > verification/erc/report.json || [ $? -eq 4 ]

python3 -I flow/check.py
