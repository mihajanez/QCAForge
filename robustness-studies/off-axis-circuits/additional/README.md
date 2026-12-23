# Off-axis sequential circuits: additional verification (QCASim 1.5.0)

Set `QCASIM_BIN` to `qca-sim` 1.5.0 (or put it on PATH). The scripts use
`../rerun/lib.py` and write their designs and `.qcs` files to the current folder.

* `variants12.py` -> `variants12.tsv`: 12-cell latch and forward counter
  (`latch12.qcd`, `counter12.qcd`; loop around a 3 x 3 cell square, two cells
  per clock zone) in the ICHA model without and with hold-phase latching, for
  the four update orders (o0 sequential, o1 reverse, o2 random, o3
  simultaneous) and several time resolutions, and in the latched bistable and
  coherence-vector models. Columns: correct M, Q = M, Q = S0(M) (cycles of 24),
  decoded sequences.
* `coupling_map.py` -> `coupling_map.txt`: state of a driven cell for the driver
  states A, B, C, D (e.g. `AC` = driver A, driven cell C) for directions from
  -45 to 45 degrees at 60 nm (`t...`), class S1 at 22.5 degrees and class S0 on
  the axis for other distances (`S1_...`, `S0_...`, nm), and the isolated links
  of the counter (`QF`, `FM`, `NQ`; `NQ_145` to `NQ_199`: tilt of 14.5 to 19.9
  degrees).
* `energy.py` -> `energy.tsv`: energy dissipated to the bath, given to the clock
  and to the neighbours per clock cycle (meV; coherence-vector model, frozen
  hold) for several temperatures, clock periods and time steps.
* `scaling.py` -> `scaling.tsv`: forward counter with scaled cell size and
  permittivity (energies and temperature x k, times x 1/k); columns: correct M,
  correct Q, undecoded outputs.
* `defects_latch8.tsv`, `defects_counter8m.tsv`: single-defect enumeration of the
  latch and the mirrored counter (`../def.json`; the forward counter is in
  `../c8def.json`).
* `figures/`: sources of the figures of the paper (`pdflatex Figure_n.tex`);
  `python3 make_fig6.py ../../../results/frida-2026-12` writes `Figure_6.tex`
  from the run files.
