#!/usr/bin/env bash
# Writes the large designs for the single-simulation scaling test
# (QCASim hpc/frida/qcasim-threads.sbatch) into this folder.
set -euo pipefail
cd "$(dirname "$0")"
R=..
python3 tile_design.py $R/designs/ternary-flipflop-reset.qcd icha-flipflop-u3.qcd --copies 1 --update-order 3
python3 tile_design.py $R/designs/majority.qcd icha-majority-x64-u3.qcd --copies 64 --update-order 3
python3 tile_design.py $R/qcadesigner/designs/USE_charac_MAJ_classic_coherence_vector.qcd cv-majority-x100.qcd --copies 100
python3 tile_design.py $R/qcadesigner/designs/USE_charac_MAJ_classic_bistable.qcd bistable-majority-x1600-u3.qcd --copies 1600 --update-order 3
