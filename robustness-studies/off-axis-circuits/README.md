# Off-axis sequential circuits: verification with QCASim 1.5.0

Computed with QCASim 1.5.0 (commit 12fdb64); every simulation uses the ICHA
settings of the designs (hold-phase latching, four sub-steps, 20 samples).

* `make.py` writes the exhaustive single-step designs `*_exh.qcd` (128 input
  pairs: prepare `(s,s)`, probe `(x,z)` for all 64 triples; M stored as an
  output) and the finite-state-machine specifications `latch.fsm.json`,
  `forward.fsm.json`, `mirror.fsm.json` (next state = bitwise majority of the
  inputs and the loop map of the stored state; outputs M and Q = L(M); strict
  mode). `forward_F2`/`mirror_F2` move F to x = 2 nm (mirror: y = -60 nm).

  ```bash
  qca-sim sim -o forward_exh.qcs forward_exh.qcd
  qca-sim verify forward_exh.qcs --fsm forward.fsm.json
  ```
  Results (`*.verify.txt`): latch 128/128 rows, forward and mirror 125/128
  (the three exceptions of each counter in the table of single-step probes), forward_F2 and mirror_F2 128/128.
* `*_m.qcd`: the 24-cycle traces with M, N and F stored as outputs;
  `python margins.py *_m.qcs` prints the smallest and median energy margin
  (ueV) of each loop cell in its hold window (Table "Energy margins").
* `exact_link.py`: exact two-cell ground state versus ICHA for the
  sub-structure N -> Q -> F at the reference geometry and with Q moved by
  +-3 nm (`exact_link.tsv`); needs `validation/exact` of QCASim.
* `c8d.qcd` + `def.json`: single-defect enumeration of the forward counter
  (`c8def.json`; `qca-sim robustness criticality c8def.json`): every defect of
  every normal cell breaks the trace.

* `additional/`: 12-cell variants, coupling map, energy dissipation, size
  scaling, defect enumeration of the latch and the mirrored counter, and the
  sources of the figures (see `additional/README.md`).
* `rerun/`: the wire, temperature and full-circuit placement tests and the
  cross-model table, recomputed with the released QCASim 1.5.0 (see
  `rerun/README.md`).

## FRIDA campaign (robustness-studies/results/frida-2026-12)

The runs are in `01-off-axis-circuits-20261218-073748`. The logs and tables inside it show the path at the
time of the run, where the folder was named `01-paper2-20261218-073748`.

* `fsm_score.py [results dir]` rescores every sweep of these circuits against the
  intended 24-cycle sequence (the convergence sweeps on the `_nolatch` and
  `_random` designs were scored by the campaign against their own nominal
  design, which is not the intended sequence).
* `fig_rob_frida.py [results dir]` writes `fig_rob.tex` (Fig. "Robustness"
  in the article) from the run files.
