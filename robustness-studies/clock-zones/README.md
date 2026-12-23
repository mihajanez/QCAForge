# Clock-zone study: convergence at 160 samples, other models, clock-zone scan (QCASim 1.5.0 and 1.6.0)

Designs: `designs/q_majority-diagonal.qcd`, `designs/q_inverter.qcd` (four-state
tables, nominal d = 60 nm, r = 14 nm). `h.py` builds variants (model, N samples,
k sub-steps, latching, update order 0-3 = stored/reverse/shuffled/simultaneous,
mixing, iteration limit, clock zones), simulates with `qca-sim` (QCASIM_BIN)
and scores against the four-state majority G or the complete inverter; `decode()`
is a model-independent hold-window decoder (5 % clock threshold, |P| > 0.9,
80 % of the window).

* `conv160.py` -> `conv160.tsv`: ICHA (160,1), latched, four orders, 1000 and
  5000 iterations, original and retimed layouts (columns: structure, retiming,
  order, limit, correct rows, (mean, max iterations), warning).
* `mix.py` -> `mix.tsv`: simultaneous update with mixing 0.25 / 0.1 (unconverged
  sample indices listed with a debug build; the release build prints the count).
* `xmodel.py` -> `xmodel.tsv`: bistable ((20,8) four orders, (160,1) three
  orders, without latching) and coherence vector (latched and not).
* `icha_nolatch.py` -> `icha_nolatch.tsv`: retimed layouts in ICHA without latching.
* `scan.py` -> `scan.tsv`: every causal clock assignment (zones non-decreasing
  along the signal path, steps of at most one quarter period), ICHA (20,8),
  latched, four orders. Zone strings: diagonal gate (-60,-60) (-60,60) (0,0)
  (60,-60) (60,60) (120,120); inverter (-120,-60) (-120,60) (-60,-60) (-60,60)
  (0,-60) (0,60) (60,0) (120,0). Original: 001011 and 11111111.

## Clock-zone search and resolution check (QCASim 1.6.0)

* `retime/`: `qca-sim retime` of the two failing components at 20 samples x 8
  sub-steps with latching (designs `*_208.qcd`), every causal clock-zone
  assignment in the four update orders:

  ```bash
  qca-sim retime retime/majority-diagonal_208.qcd -b majority -o retime/majority-diagonal.retime.json --all
  qca-sim retime retime/inverter_208.qcd -b inverter -o retime/inverter.retime.json --all
  ```
  `*.assignments.tsv` are the printed tables (zones of the movable cells
  in signal order, as listed in their first line). Diagonal gate: 11 of 39
  assignments pass in every order.
* `resolution.py` -> `resolution.tsv`: the original diagonal gate, the
  output cell moved to zone 2 (`rt1`) and the output arm moved to zone 2
  (`rt2`) at 80 x 1, 160 x 1 and 20 x 8 in the four orders (columns: layout,
  samples, sub-steps, order, correct rows of 64, unconverged samples).
  `rt1` loses rows at 80 x 1 in the reverse and random orders; `rt2` passes
  there (its 160 x 1 and 20 x 8 runs are in `conv160.tsv` and `scan.tsv`).
