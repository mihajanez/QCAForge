# Memorizing cell: cell update order and model

The ternary memorizing cell of `../designs/memory-cell.qcd` (pitch 60 nm),
scored with the memorizing-cell behaviour over the dot placement radius
(`geometry.dot_radius`, 14:1:18 nm), simulated with the ICHA model in the
sequential (`icha_seq`), reverse (`icha_rev`) and random (`icha_rand`, seed 0)
cell update order, with the coherence vector model (`cv`: hold-phase
tunnelling energy 0, temperature 0 K, QCAForge clock waveform, 20 samples per
input combination), and with the bistable model in the sequential, reverse,
random and simultaneous order (`bistable_seq`, `bistable_rev`, `bistable_rand`,
`bistable_sim`: relax-phase tunnelling energy 2 meV as in the ICHA model,
default hold energy, 20 samples per input combination).

| Model | Correctness over r = 14 to 18 nm |
|---|---|
| ICHA, sequential | 1.0 |
| ICHA, reverse | 0.56 to 0.94 |
| ICHA, random | 0.62 to 0.88 |
| Coherence vector | 0.78 to 0.83 |
| Bistable, sequential | 0.83 to 0.94 |
| Bistable, reverse | 0.83 to 0.89 |
| Bistable, random | 0.83 |
| Bistable, simultaneous | 0.83 |

Rerun a model with, e.g.,
`qca-sim robustness run -o runs/memory-cell_bistable_seq.json designs/memory-cell_bistable_seq.qcd runs/cfg_dot_radius.json`.
