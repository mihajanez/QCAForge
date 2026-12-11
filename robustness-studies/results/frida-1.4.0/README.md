# FRIDA runs with QCASim 1.4.0 (December 2026)

Run files and summaries of the robustness campaigns and tests on the FRIDA
cluster (UL FRI), made with the release binaries of QCASim 1.4.0 and the
scripts in `QCASim/hpc/frida`. Checkpoints, partial run files and variant
files are not included. Every `run.json` opens in the QCAForge Robustness view.

| Directory | Content |
|---|---|
| `frida-campaign-20261210-110919/` | `frida-campaign.tsv` on partition `amd`: 23 sweeps, 5,523 simulations; `summary.tsv`, `jobs.tsv`, `sacct.txt` (job submit/start/end times), `compare-qcasim-1.0.txt` (point-by-point comparison with the QCASim 1.0 run in `../frida-campaign/`) |
| `frida-order-campaign-20261210-110940/` | `frida-order-campaign.tsv` on `amd`: 48 sweeps, 10,469 simulations |
| `frida-platforms-20261210-154449/` | `frida-platforms.tsv` on partition `nxt` (aarch64 Grace Hopper): 1,000 simulations; `compare-amd.txt`, `compare-vm.txt` (identical to the `amd` run and to `../vm-1.4.0/`) |
| `frida-paper1-tests-20261211-105754/` | `frida-paper1-tests.tsv` on `amd`: strong scaling (`scale_*`, the 693-point grid of the ternary majority gate on 1 to 128 CPUs and as 4, 16, 128 tasks) and Monte Carlo yield studies (`mc_*`, with `yield.tsv` per study from `qca-sim robustness summary --per-x`) |
| `threads-amd/threads.tsv` | `qcasim-threads.sbatch`: single simulations of four large designs (`scaling/make_designs.sh`) with 1 to 64 threads; `data_md5` is identical for all thread counts |
| `resume-test2/` | Interrupted sweep: tasks 0-3 of 8 cancelled after two minutes, resumed with `submit-sweep.sh --resume`; `compare.txt` against the campaign (identical); log in `resume-test.log` |
| `resume-test/` | The same sweep run once more without interruption (identical to the campaign) |
| `submitted.txt` | Submission times and number of queued jobs on `amd` |

Against QCASim 1.0 (`compare-qcasim-1.0.txt`), the truth tables differ in 4 of
5,523 variants: three wire variants with overlapping dots (dot radius 28-30 nm
at 50-60 nm pitch, physically invalid) and one variant of the diagonal majority
gate close to an operating boundary (pitch 53.125 nm, dot radius 21.5 nm;
correctness 0.556 instead of 0.593). All per-sweep statistics in `summary.tsv`
are equal to those of QCASim 1.0.
