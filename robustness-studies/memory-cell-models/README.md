# Memorizing cell: cell update order and model

The ternary memorizing cell of `../designs/memory-cell.qcd` (pitch 60 nm),
scored with the memorizing-cell behaviour over the dot placement radius
(`geometry.dot_radius`, 14:1:18 nm), simulated with the ICHA model in the
sequential (`icha_seq`), reverse (`icha_rev`) and random (`icha_rand`, seed 0)
cell update order, and with the coherence vector model (`cv`: hold-phase
tunnelling energy 0, temperature 0 K, QCAForge clock waveform, 20 samples per
input combination).

| Model | Correctness over r = 14 to 18 nm |
|---|---|
| ICHA, sequential | 1.0 |
| ICHA, reverse | 0.56 to 0.94 |
| ICHA, random | 0.62 to 0.88 |
| Coherence vector | 0.78 to 0.83 |
