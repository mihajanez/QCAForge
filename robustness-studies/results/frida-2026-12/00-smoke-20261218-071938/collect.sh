#!/usr/bin/env bash
set -uo pipefail
source /shared/home/miha.janez/QCASim/hpc/frida/qcasim-env.sh
QCASIM_IMAGE=''
QCASIM_BIN=/shared/workspace/lrss/miha.janez/qcasim-1.5.0/bin/qca-sim-x86_64
cd /shared/workspace/lrss/miha.janez/qcasim-runs/00-smoke-20261218-071938
present=()
for f in /shared/workspace/lrss/miha.janez/qcasim-runs/00-smoke-20261218-071938/smoke_p2_latch8_conv-substeps/run.json /shared/workspace/lrss/miha.janez/qcasim-runs/00-smoke-20261218-071938/smoke_p3_inverter_conv-latch/run.json /shared/workspace/lrss/miha.janez/qcasim-runs/00-smoke-20261218-071938/smoke_p1_memory-cell_conv-substeps/run.json ; do
    if [[ -f $f ]]; then present+=("$f"); else echo "missing $f (see its merge log)" >&2; fi
done
qcasim_step "/shared/workspace/lrss/miha.janez/qcasim-runs/00-smoke-20261218-071938" robustness summary --header "${present[@]}" > summary.tsv
column -t -s $'\t' summary.tsv 2>/dev/null || cat summary.tsv
