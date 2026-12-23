# FRIDA campaign 2026-12-zones: clock-zone assignment and defect sensitivity

Needs QCASim 1.6.0 or later (`zones.*` and `defects.mask` parameters).
`python3 gen.py` writes `designs/`, `sweeps/` and the two tables from the
five quaternary structures in `src/` (copies of `../frida-2026-12/designs/p3`).

| Table | Content | Sweeps |
|---|---|---|
| `04-clock-zones.tsv` | refined protocol: 20 samples x 8 sub-steps, hold-phase latching (`hold_latch_energy` 0); five structures and four retimed layouts | 73 |
| `05-clock-zones-reference.tsv` | the reference protocol (20 samples, one step, no latching), rerun with 1.6 | 29 |

Layouts (`designs/refined/`):

* the five structures `line`, `line-clocked`, `inverter`, `majority`,
  `majority-diagonal`;
* `majority-diagonal-rt1`: output cell (120, 120) in zone 2 (the smallest
  change that passes in every update order);
* `majority-diagonal-rt2`: output arm (60, 60) and (120, 120) in zone 2;
* `inverter-rt1`: branch entrances (-120, ±60) in zone 0;
* `inverter-rt2`: branch entrances in zone 0, junction (60, 0) and output
  (120, 0) in zone 2.

Sweeps of every layout (`sweeps/refined/`):

| Sweep | x | y | Numerical check |
|---|---|---|---|
| `zones-search` | every causal clock-zone assignment (`zones.assignment`) | update order 0-3 | |
| `zones-shift` | every movable cell (`zones.cell`) | shift -1, +1 quarter period | orders 1-3 |
| `e1` | cell pitch 50:5:150 nm | dot radius 14:2:30 nm | orders 1-3 |
| `e2` | pitch 60, 80, 100, 120 nm | offset of O2/U/M -24:4:24 nm | orders 1-3 |
| `e3` | relative permittivity 9:0.5:15 | | orders 1-3 |
| `mc` | displacement sigma 0.5:0.5:3 nm | 100 layouts | orders 1-3 |
| `del` | every deletion pattern of the normal cells (`defects.mask`) | | orders 1-3 |

"Orders 1-3": every point is also simulated with the reverse, random and
simultaneous update orders, and a point whose outputs change is marked
numerically sensitive (`robustness points`, column `sensitive`). A point
is order-robust when it is correct and not sensitive.

`designs/refined/majority-diagonal_n80.qcd` and `inverter_n80.qcd` repeat
the clock-zone search at 80 samples per period with one step (the output-cell
retiming of the diagonal gate passes at 20 x 8 and 160 x 1 but not there).

`designs/models/` holds the five structures in the bistable (latched, 8
sub-steps) and coherence vector (latched) models; their `zones-search`
sweeps check the clock-zone assignments in the two other models.

The wires are scored against their nominal design (an axial link
exchanges C and D, which the `wire` behaviour does not model); the clocked
wire's output is read one period later.

## Running

On the login node (exports needed in every session):

```bash
W=/shared/workspace/lrss/$USER
export QCASIM_RUNS=$W/qcasim-runs
~/QCASim/hpc/frida/install.sh --version v1.6.0 --prefix $W/qcasim-1.6.0
export QCASIM_BIN=$W/qcasim-1.6.0/bin/qca-sim-x86_64
$QCASIM_BIN --version        # qca-sim 1.6.0
cd $W/frida-2026-12-zones
~/QCASim/hpc/frida/submit-campaign.sh 05-clock-zones-reference.tsv
~/QCASim/hpc/frida/submit-campaign.sh 04-clock-zones.tsv
```

The results go to `$QCASIM_RUNS/<campaign>-<date>/`; copy them to
`robustness-studies/results/frida-2026-12-zones/`.

The results are in `04-clock-zones-20261221-151559` and `05-clock-zones-reference-20261221-151539`. The logs and
tables inside them show the paths at the time of the run, where the folders were named `04-paper3-zones-20261221-151559`
and `05-paper3-reference-20261221-151539`.
