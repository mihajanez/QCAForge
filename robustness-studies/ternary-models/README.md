# Elementary ternary structures in the three simulation models

`run_models.py` simulates the elementary ternary structures of `../designs`
(wire, clocked wire, inverter, majority and diagonal majority gate; eight-dot
cells, pitch 60 nm) and the ternary memorizing cell with the ICHA,
coherence-vector and bistable models of QCASim and compares their truth tables
with those of the ICHA model:

```sh
QCASIM=/path/to/qca-sim ./run_models.py
```

Settings (20 samples per input combination, one extra period):

* ICHA: sequential cell update, tunnelling energy 0 to 2 meV;
* coherence vector: hold-phase tunnelling energy 0 and temperature 0 K, because
  the kink energies of 60 nm cells are much smaller than those of QCADesigner's
  20 nm cells;
* bistable: relax-phase tunnelling energy 2 meV as in the ICHA model (its default
  hold energy, 1e-25 J, is close to zero), sequential (`bistable_seq`) and
  simultaneous (`bistable_sim`) cell update. With the model's default relax energy
  of 1e-19 J (624 meV), released eight-dot cells lose their polarization
  completely, and the clocked wire does not propagate its input.

`results/` holds the truth tables (`qca-sim truth`, default thresholds, no clock
delays) and `comparison.tsv`:

| Structure | Rows | Coherence vector | Bistable, sequential | Bistable, simultaneous |
|---|---|---|---|---|
| Wire | 4 | 4 | 4 | 4 |
| Clocked wire | 4 | 4 | 4 | 4 |
| Inverter | 4 | 4 | 4 | 4 |
| Majority gate | 27 | 27 | 27 | 27 |
| Diagonal majority gate | 27 | 27 | 27 | 27 |
| Memorizing cell | 16 | 9 (13 with C = D) | 15 | 13 |

Rows equal to the ICHA model (sequential update). Both models reproduce the
ICHA truth tables of all five elementary structures, including the alternation
of the zero states C and D along the wire. The memorizing cell, scored with its
expected behaviour, is compared in `../memory-cell-models`.
