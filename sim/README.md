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
exactly zero and replays the first mismatch seed. Use `--jobs N` to run seed
pairs concurrently on a host that permits local simulations.

The [mismatch records](instance-mismatch/records/) give total current and its
relative standard deviation side by side. Both matter when comparing
`m=40` and `mult=40` with 40 explicit instances. Each record links the
per-seed currents, frozen bench and a deck/log pair from each arm. Omitting
`--record` leaves only scratch results. These probe circuits characterize
the harness and device models. Unit-cell sizing requires its own bias point
and worst-corner evidence.

See the [harness guide](harness/README.md) for PDK discovery, manifests,
and the append-only smoke record format.
