# FRIDA campaign 2026-12: hold-phase latching and adiabatic sub-steps

Sweeps for the FRIDA cluster that repeat the robustness studies with the
quasi-static ICHA model in its physically consistent setting (QCASim commit
9d55369 or later):

* `hold_latch_energy = 0` meV: a cell whose own clock zone is at hold (zero
  tunnelling energy) in two consecutive samples keeps its charge state;
* `time_substeps = 4`: the clock is interpolated between the recorded samples
  and the circuit relaxes after every sub-step (80 relaxation steps per clock
  period instead of 20).

Every design in `designs/` carries these settings. `*_nolatch.qcd` has the
earlier settings (no latching, one sub-step) and `*_random.qcd` uses the
random cell update order; both are only used by the convergence sweeps.

| Table | Content | Sweeps | Points | Core-h* |
|---|---|---|---|---|
| `00-smoke.tsv` | three short sweeps on `dev`; checks that the binary knows the new settings | 3 | 56 | 0.2 |
| `01-off-axis-circuits.tsv` | 8-cell latch, counter, mirrored counter | 36 | 12,885 | 29 |
| `02-quaternary-components.tsv` | five quaternary structures, 100 random layouts per level | 49 | 11,318 | 30 |
| `03-ternary-check.tsv` | ternary building blocks, memorizing cell, T flip-flop with reset | 43 | 2,074 | 15 |

\* measured on a 2-vCPU cloud VM; FRIDA's `amd` node is about 1.4 times faster.
No task should run longer than about one hour.

## Sweeps

Off-axis sequential circuits (`sweeps/p2/`), for `latch8`, `counter8` (Q at (78, 58) nm, F at (5, 60) nm) and `counter8m` (mirrored):

* `geometry`: cell pitch 50:2.5:80 nm × dot radius 10:1:20 nm;
* `place-Q`, `place-F`, `place-N`: displacement of one cell, x and y −12:1.5:12 nm;
* `mc-displacement`: every cell displaced by a random vector of length up to 0:0.25:3 nm, 200 layouts per level;
* `mc-missing`: each cell missing with probability 0, 0.02, 0.05, 0.1, 0.2, 100 layouts per level;
* `permittivity-clock`: relative permittivity 9:0.5:15 × maximum clock tunnelling energy 1, 1.5, 2, 3, 4 meV.

All sweeps of these circuits score against the nominal design (`reference`).

Quaternary components (`sweeps/p3/`): the sweeps e1 (geometry), e2 (one cell), e3
(permittivity), mc (displacement 0:0.25:3 nm, 100 layouts) and miss (missing
cells, 100 layouts) of the paper. They are scored afterwards in the binary,
ternary and quaternary modalities from the stored truth tables.

Ternary check (`sweeps/p1/`): e1 geometry sweeps of the five ternary structures, the
memorizing cell (e5 grid and a fine grid 50:2.5:80 × 10:1:20 nm) and the
13 × 7 geometry grid of the T flip-flop with reset.

Convergence sweeps (`sweeps/conv/`, for every structure of every table):

| Sweep | x | y | Design |
|---|---|---|---|
| `conv-substeps` | sub-steps 1, 2, 4, 8 | update order 0–3 | nominal |
| `conv-samples` | samples per input 10, 20, 40, 80, 160 | update order 0–3 | nominal |
| `conv-latch` | latch threshold −1 (off), 0, 0.005, 0.01, 0.02, 0.05 meV | update order 0–3 | nominal |
| `conv-nolatch-samples` | samples per input 20, 40, 80, 160, 320 | update order 0–3 | `_nolatch` |
| `conv-random-seeds` | update seed 1–20 | sub-steps 1, 4 | `_random` |

Update orders: 0 sequential, 1 reverse, 2 random, 3 simultaneous.

## Running

QCASim 1.5.0 (or later) is needed: it knows the latching and sub-step
settings, marks variants with overlapping quantum dots as physically invalid
(not simulated; e.g. dot radii below about 13 nm for the eight-dot cell, so
the lower rows of the geometry grids), scores every point in every logic
modality and stores the polarization and energy margins. With an older
binary the new settings would be ignored without an error.

See `hpc/frida/README.md` of QCASim. In short, on the login node:

```bash
W=/shared/workspace/lrss/$USER
export QCASIM_RUNS=$W/qcasim-runs
~/QCASim/hpc/frida/install.sh --version v1.5.0 --prefix $W/qcasim-1.5.0
export QCASIM_BIN=$W/qcasim-1.5.0/bin/qca-sim-x86_64
cd $W/frida-2026-12
~/QCASim/hpc/frida/submit-campaign.sh 00-smoke.tsv          # then the other three tables
```

`summary.tsv` in each campaign directory lists every sweep (from 1.5 also
the invalid, unconverged and numerically sensitive points, the fully
correct points per logic modality and the smallest margins); `run.json` of
a sweep opens in QCAForge (Robustness → Open results), and
`scripts/publication.py` of QCASim turns the run files into figures and a
LaTeX table.

## Results

`../results/frida-2026-12/` holds one folder per table. The logs and tables inside show the paths at the time of the
run, where the folders were named `01-paper2-20261218-073748`, `02-paper3-20261218-073810` and
`03-paper1-check-20261218-073858`.
