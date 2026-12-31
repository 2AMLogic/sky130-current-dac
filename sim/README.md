# sky130 simulation bring-up

From this directory, run the Python standard-library tests with
`python3 -m unittest discover -s tests -v`. For simulation, install ngspice
46 or later and the sky130A PDK revision in [toolchain.json](toolchain.json).
The harness finds a Ciel install in `~/.ciel`. To select another location,
set `SKY130_PDK_PATH` to the variant directory containing `SOURCES` and
`libs.tech/combined/sky130.lib.spice`.

## Cascoded source

The smoke bench measures the DC current of two stacked NFETs with ideal gate
biases. The default sweep uses tt/ff/ss/fs/sf, −40/27/125 °C and
1.62/1.80/1.98 V. The recorded smoke point uses typical process and nominal
bias. The self-test runs all 45 points twice and requires the process spread
to disappear when every model section is forced to typical.
The nominal smoke current was 13.013 µA. [Smoke record](cascode-smoke/records/20261229-005942-6637d29.md)

```sh
python3 -m harness.cli run cascode-smoke --corners tt --nominal-vt \
    --subset-reason "Model loading and conduction at the nominal bias point"
python3 -m harness.cli selftest cascode-smoke
```

## Instance mismatch

```sh
python3 -m harness.cli mismatch --seed 1 --draws 256 --record
```

The probe holds Vgs and Vds at 1 V and temperature at 27 °C for four branches
of 2 µm × 2 µm NFETs. Each ngspice process reads a deck with one seed. The
harness pairs the `tt_mm` and `tt` draws, checks the plain-corner spread is
exactly zero and replays the first mismatch seed. Without the batch backend,
`--jobs N` runs seed pairs concurrently on a host that permits local
simulations; keep it at 2 or lower on a shared host.

## Unit cell

[`unit-cell/RECORD.md`](unit-cell/RECORD.md) holds the sizing of the current
cell (issue #3): gm/Id, headroom, output resistance, capacitance and mismatch.
`gen.py` composes the decks, `run.py` submits them and `analyze.py` builds the
record's tables from the committed logs.

## Static linearity

[`static-linearity/RECORD.md`](static-linearity/RECORD.md) holds the section 6
INL/DNL qualification (issue #24). `score.py` is a yield **model** with an
assumed gradient (standard library plus `cc`, about 3 minutes). `spice.py`
checks the model's static transfer against a 1023-cell schematic on the batch
fleet.

```sh
python3 static-linearity/score.py
python3 static-linearity/spice.py run
```

## SFDR

[`sfdr/RECORD.md`](sfdr/RECORD.md) holds the section 7 analyzer and a first
model-level SFDR (issue #34), not a circuit transient. Standard library only.

```sh
python3 sfdr/model.py                               # the recorded model results
python3 sfdr/spectrum.py WAVE.txt --start 100e-9 --bin 461  # applied tone at bin 461
```

## Batch fleet

With `KLT_SIM_BACKEND=batch`, every grid of more than one point (the PVT
sweep, both self-test grids and the mismatch draws) is submitted through
`klt sim` as a list of the harness's own decks, waiting up to 600 s for fleet
capacity. The job must run on the pinned PDK revision and a permitted ngspice;
there is no local fallback. A single point still runs locally.

Under `tt_mm`, 40 explicit instances averaged to 0.128% relative spread
at 870.26 µA total. With `m=40`, relative spread stayed near the
single-device value. With `mult=40`, spread fell to 0.135% at a mean
of 21.76 µA. [256-draw comparison](instance-mismatch/records/20261229-005958-0db1faf.md)

Each record links the per-seed currents, frozen bench and a deck/log pair
from each arm. Omitting
`--record` leaves only scratch results. These probe circuits characterize
the harness and device models. Unit-cell sizing requires its own bias point
and worst-corner evidence.

See the [harness guide](harness/README.md) for PDK discovery, manifests,
and the append-only smoke record format.
