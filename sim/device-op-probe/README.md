# device-op-probe

Operating points of bare sky130 FETs, used to choose the device and supply in
[`spec/target-spec.md`](../../spec/target-spec.md) (issue #1).

**It is not** a unit-cell, array or block simulation. No mismatch, no cascoded
stack, no layout parasitics. Each device is diode-connected and current-biased:
`src` at 2.0 µA, `min` (same geometry) at 1.7595 µA, and `cas` (short channel,
source 0.45 V off its rail, for body effect) at 2.0 µA. Keys `n18`, `p18`,
`n50`, `p50` are `nfet_01v8`, `pfet_01v8`, `nfet_g5v0d10v5`,
`pfet_g5v0d10v5`; the geometries are in `gen.py`.

```
cd sim/device-op-probe
python3 gen.py                                   # probe.spice, request.json
klt sim request.json --wait-for-capacity 600     # 15 corners, batch fleet
```

Records (append only):

| Record | Result | PDK | Engine |
|---|---|---|---|
| [`records/20261228-klt-sim-18f65eed18cb.json`](records/20261228-klt-sim-18f65eed18cb.json) | 15/15 corners completed; no limits are applied | open_pdks `f6eeac7` | ngspice 47; client klt 0.10.15.dev615, runner klt 0.10.0 |
