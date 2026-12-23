# Controls of the clock-zone study with the released QCASim 1.6.0

`QCASIM_BIN=<qca-sim> python3 controls.py` writes one table per control. `runs/` holds the design (`.qcd`) and the truth
table of every run.

* `cascade.tsv`: two orthogonal majority gates connected by 4, 5 and 6 links, 27 ternary input triples.
* `nominal.tsv`: the five original layouts with different input sequences, update orders, sub-steps and latching.
* `n80.tsv`: six clock-zone assignments of the diagonal gate at 80 samples per period, one step, latched, with two padding
  periods (response to the last input vector included).
* `mixing.tsv`: simultaneous update at 160 samples per period with a mixing weight of 0.1.
* `inverter.tsv`: inverter assignment 011222222 in the simultaneous scheme at two time resolutions, with mixing weights of
  0.5 and 0.1 and limits of 1000 and 5000 iterations.
