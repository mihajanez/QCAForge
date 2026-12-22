# Exact ground states of the cells that switch together

Independent check of the clock-zone study (`frida-2026-12-zones`, `paper3-clockzones`) without the mean-field
approximation. The cells of one clock zone are minimized jointly in the field of the fixed inputs and of the cells of
the preceding zone, at zero tunnelling and with the charges of the ICHA Hamiltonian of QCASim.

* `exact_groups.py`: solver, four-state majority and the random displacement of QCASim (`defects.displacement`, `defects.seed`).
* `run.py` (numpy, about 2 minutes) writes
  * `assignments.tsv`: the 39 and 192 causal clock-zone assignments of the diagonal majority gate and of the inverter, with
    the correct rows, the smallest margin and the verdicts of ICHA (four update orders), bistable and coherence vector;
  * `nominal.tsv`, `displacement.tsv` (seeds 0-99, six levels), `geometry.tsv` and `summary.tsv` for twelve layouts, next
    to the ICHA verdicts of campaign 04 and of `../paper3-inverter`.
  The columns `released_held` repeat the calculation with released cells that keep their states instead of neutral ones.
* `tunnelling.py` -> `tunnelling.tsv`: exact ground state of three coupled cells at finite tunnelling energy. It needs scipy
  and the folder `validation/exact` of QCASim (`QCASIM_SRC`).
