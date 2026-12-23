# Off-axis sequential circuits: reruns with QCASim 1.5.0

The wire, temperature and full-circuit placement tests and the cross-model
table, recomputed with the released `qca-sim` 1.5.0 (no build changes). The
designs are generated from `../../frida-2026-12/designs/p2/` (`latch8.qcd`,
`counter8.qcd`, `counter8m.qcd`); M is stored as an output and the scripts
compare M and Q with the intended sequence (bitwise majority of the inputs and
the loop map; strict, from the loads).

Run from this folder (two simulations in parallel; designs and `.qcs` files
are written here, `g/` for the placement grids):

```bash
export QCASIM_BIN=/path/to/qca-sim      # or put qca-sim on PATH
python3 models.py   > models.tsv        # Table "models": correct M and Q cycles of 24
python3 thermal.py  > thermal.tsv       # Table "thermal": coherence-vector model, forward counter
python3 grids.py                        # grids.tsv: 289 layouts (F grid, Q grid, joint x grid,
                                        # local 4-coordinate grid, x_F = 2..8, local Q grid at F = (2,60))
python3 cmp.py                          # counts and the maps of Fig. "feedbackmap"
python3 exh.py      > exh.tsv           # 64-probe single-step tests (x_F = 5, 4, 2; wire; 40 samples)
python3 wire1d.py   > wire1d.tsv        # forward counter with the two-cell wire, x_F = 2..8
```

Columns: `models.tsv` circuit, settings, correct M, correct Q;
`thermal.tsv` (hold, T [K], minimum tunnelling energy [meV], step [fs]),
correct M, correct Q, undecoded cycles; `grids.tsv` x_F, y_F, x_Q, y_Q
[nm], cycles with M and Q correct, first wrong cycle (-1 = none), M and Q
sequences; `exh.tsv` case, passing probes, failing probes, receiver rows
matching (R1 = S0(Q), R2 = Q), verify summary; `wire1d.tsv` x_F, cycles
with M and Q correct, cycles with correct receivers.

All results agree with the numbers in the paper.
