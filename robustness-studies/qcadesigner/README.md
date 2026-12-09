# Robustness of QCADesigner benchmark circuits

Operating regions of four example circuits of
[QCADesigner-E](https://github.com/FSillT/QCADesigner-E), imported from their
`.qca` files with `qca-sim convert` (QCADesigner's default bistable and
coherence vector settings), as a function of the cell pitch
(`geometry.cell_size`, 14:1:32 nm) and of the tunnelling energy in the hold
phase of the clock (`clock.amplitude_min`, 0.02 to 2 meV, 15 values on a
logarithmic grid), for the bistable and the coherence vector model; for the
majority gate `USE_charac_MAJ_classic` also against the temperature
(`model.temperature`, 0.5 to 60 K, coherence vector model).

Every variant is scored against the truth table of the nominal design
(expected behaviour *reference*), with a clock delay of one period for the
output and one extra settling period. The last truth-table row belongs to the
settling period, in which the inputs are unpolarized; a correctness of
0.875 (majority gates) or 0.75 (AND gate) with all other rows correct means
that only this row differs.

| Path | Content |
|---|---|
| `designs/` | the imported designs, with the output cell last, for the bistable and the coherence vector model |
| `runs/cfg_*.json` | sweep configurations |
| `runs/hold_*.json`, `runs/temperature_*.json` | run files (2-vCPU virtual machine, 2 worker threads); open in QCAForge under **Robustness → Open results** |

Reproduce a sweep with

```bash
qca-sim robustness run -o hold_USE_charac_and_bistable.json \
    designs/USE_charac_and_bistable.qcd runs/cfg_hold_USE_charac_and.json
```
