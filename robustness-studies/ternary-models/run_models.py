#!/usr/bin/env python3
"""Simulate the elementary ternary structures of ../designs and the ternary
memorizing cell with the ICHA, coherence-vector and bistable models of QCASim
and compare their truth tables.

Usage: QCASIM=/path/to/qca-sim ./run_models.py   (writes work/ and results/)
"""
import json, os, subprocess, sys

Q = os.environ.get("QCASIM", "qca-sim")
HERE = os.path.dirname(os.path.abspath(__file__))
DESIGNS = os.path.join(HERE, "..", "designs")
WORK = os.path.join(HERE, "work")
RESULTS = os.path.join(HERE, "results")
STRUCTURES = ["line", "line-clocked", "inverter", "majority", "majority-diagonal", "memory-cell"]

# Clock and model settings: 20 samples per input combination, one extra period.
# ICHA: sequential update, tunnelling energy 0-2 meV. Coherence vector: hold-phase
# tunnelling energy and temperature 0 (60 nm cells couple much more weakly than
# QCADesigner's 20 nm cells). Bistable: the same 2 meV relax energy as ICHA (its
# default hold energy, 1e-25 J, is close to zero), sequential and simultaneous update.
CLK = {"extra_periods": 1, "samples_per_input": 20}
MODELS = {
    "icha": ("icha_model", {"model_settings": {"max_iterations": 1000, "convergence_tolerance": 1e-6,
                                               "relative_permitivity": 12.9, "update_order": 0},
                            "clock_generator_settings": dict(CLK, num_cycles=1, amplitude_min=0, amplitude_max=2)}),
    "cv": ("coherence_vector", {"model_settings": {"temperature": 0, "max_iterations": 1000},
                                "clock_generator_settings": dict(CLK, amplitude_min=0, waveform=0)}),
    "bistable_seq": ("bistable", {"model_settings": {"update_order": 0},
                                  "clock_generator_settings": dict(CLK, amplitude_max=2)}),
    "bistable_sim": ("bistable", {"model_settings": {"update_order": 3},
                                  "clock_generator_settings": dict(CLK, amplitude_max=2)}),
}


def truth(structure, model):
    model_id, settings = MODELS[model]
    d = json.load(open(os.path.join(DESIGNS, structure + ".qcd")))
    s = d["design"].setdefault("simulation_settings", {})
    s["selected_simulation_model_id"] = model_id
    s.setdefault("simulation_model_settings", {})[model_id] = settings
    base = os.path.join(WORK, f"{structure}__{model}")
    json.dump(d, open(base + ".qcd", "w"))
    subprocess.run([Q, "sim", "-o", base + ".qcs", base + ".qcd"], check=True, capture_output=True)
    out = subprocess.run([Q, "truth", base + ".qcs"], check=True, capture_output=True, text=True).stdout
    open(os.path.join(RESULTS, f"{structure}__{model}.truth"), "w").write(out)
    rows = [l.rstrip("\t").split("\t") for l in out.strip().splitlines()]
    return rows[1:]


def main():
    os.makedirs(WORK, exist_ok=True)
    os.makedirs(RESULTS, exist_ok=True)
    ternary = lambda r: [x.replace("D", "C") for x in r]
    lines = ["structure\trows\tmodel\trows equal to ICHA\trows equal to ICHA (C = D)"]
    for st in STRUCTURES:
        ref = truth(st, "icha")
        for m in ("cv", "bistable_seq", "bistable_sim"):
            t = truth(st, m)
            eq = sum(a == b for a, b in zip(t, ref))
            eqt = sum(ternary(a) == ternary(b) for a, b in zip(t, ref))
            lines.append(f"{st}\t{len(ref)}\t{m}\t{eq}\t{eqt}")
            print(lines[-1], flush=True)
    open(os.path.join(RESULTS, "comparison.tsv"), "w").write("\n".join(lines) + "\n")


if __name__ == "__main__":
    sys.exit(main())
