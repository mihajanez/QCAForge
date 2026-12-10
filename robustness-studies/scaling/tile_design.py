#!/usr/bin/env python3
"""Tiles a QCD design into a large design for scaling tests of one simulation.

The first copy keeps its input and output cells. In the other copies the
inputs become fixed cells (polarized A or B, alternating from copy to copy)
and the outputs become normal cells, so that the number of input
combinations, and hence of samples, stays that of the original design.
Copies are placed on a grid with a gap larger than the radius of effect, so
that they do not interact.

    tile_design.py in.qcd out.qcd --copies 100 [--gap 200]
                   [--update-order 3] [--model icha_model]
"""
import argparse
import copy
import json
import math

p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
p.add_argument("design")
p.add_argument("output")
p.add_argument("--copies", type=int, required=True)
p.add_argument("--gap", type=float, default=200.0, help="nm between copies (default 200)")
p.add_argument("--update-order", type=int, help="model_settings.update_order of the selected model")
p.add_argument("--model", help="selected_simulation_model_id")
a = p.parse_args()

d = json.load(open(a.design))
design = d["design"]
cells = [c for layer in design["layers"] for c in layer["cells"]]
xs = [c["position"][0] for c in cells]
ys = [c["position"][1] for c in cells]
width = max(xs) - min(xs) + a.gap
height = max(ys) - min(ys) + a.gap
columns = math.ceil(math.sqrt(a.copies))

for layer in design["layers"]:
    base = layer["cells"]
    tiled = list(base)
    for k in range(1, a.copies):
        dx, dy = (k % columns) * width, (k // columns) * height
        for c in base:
            c2 = copy.deepcopy(c)
            c2["position"] = [c["position"][0] + dx, c["position"][1] + dy]
            if c2["typ"] == 1:  # input -> fixed, state A or B
                n = len(c2["dot_probability_distribution"])
                # two electrons on opposite dots, as the fixed cells of the
                # ternary designs: dots 1 and 5 or 3 and 7 of eight, 0 and 2
                # or 1 and 3 of four
                first = (1 if k % 2 else 3) if n == 8 else k % 2
                c2["dot_probability_distribution"] = [
                    1.0 if i in (first, first + n // 2) else 0.0 for i in range(n)
                ]
                c2["typ"] = 3
                c2.pop("label", None)
            elif c2["typ"] == 2:  # output -> normal
                c2["typ"] = 0
                c2.pop("label", None)
            tiled.append(c2)
    layer["cells"] = tiled

settings = design["simulation_settings"]
if a.model:
    settings["selected_simulation_model_id"] = a.model
if a.update_order is not None:
    model = settings["selected_simulation_model_id"]
    settings["simulation_model_settings"][model]["model_settings"]["update_order"] = a.update_order
json.dump(d, open(a.output, "w"))
print(f"{a.output}: {sum(len(l['cells']) for l in design['layers'])} cells, "
      f"model {settings['selected_simulation_model_id']}")
