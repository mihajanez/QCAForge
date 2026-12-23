# Figures and supplementary tables of the clock-zone study

* `make_figures.py` writes `Figure_1.tex` ... `Figure_6.tex` from the archived runs (set `STUDIES` to the folder
  `robustness-studies`); `figstyle.tex` is their shared preamble.
* `supplement_tables.py` prints the pilot comparison, the convergence audit and the flagged geometries.
* `make_supplement.py` writes `supplement.tex` from these runs and from `../clock-zones-exact` and `../clock-zones-controls`.
