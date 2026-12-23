#!/usr/bin/env python3
"""Writes the FRIDA campaign frida-2026-12-zones (clock-zone
assignment and defect sensitivity; QCASim 1.6.0 or later).

Run from this directory:  python3 gen.py  (reads src/, writes designs/,
sweeps/ and the campaign tables 04-*.tsv and 05-*.tsv).
"""
import json, os, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, 'src')
for d in ('designs', 'sweeps'):
    shutil.rmtree(os.path.join(HERE, d), ignore_errors=True)
for d in ('designs/ref', 'designs/refined', 'designs/models', 'sweeps/ref', 'sweeps/refined', 'sweeps/models'):
    os.makedirs(os.path.join(HERE, d))

TH = {"clock": 0.05, "logical": 0.05, "value": 0.8}
ORDERS = [0, 1, 2, 3]
OTHER_ORDERS = [1, 2, 3]

# Expected behaviour and clock delays of the five structures. The wires are
# scored against their nominal design (an axial link exchanges C and D).
STRUCT = {
    'line': ('reference', {}),
    'line-clocked': ('reference', {'Out': 1}),
    'inverter': ('inverter', {}),
    'majority': ('majority', {}),
    'majority-diagonal': ('majority', {}),
}
# Cell moved in the single-cell sweep (as in the paper).
OFFSET = {'line': 'geometry.cell_offset_y:O2', 'line-clocked': None, 'inverter': 'geometry.cell_offset_y:U',
          'majority': 'geometry.cell_offset_x:M', 'majority-diagonal': 'geometry.cell_offset_x:M'}
# Retimed layouts: clock zone (0-3) of the moved cells, by position.
RETIMED = {
    # the output cell one zone later (the smallest change the search finds)
    'majority-diagonal-rt1': ('majority-diagonal', {(120, 120): 2}),
    # the whole output arm one zone later (the layout of the earlier draft)
    'majority-diagonal-rt2': ('majority-diagonal', {(60, 60): 2, (120, 120): 2}),
    # the two branch entrances one zone earlier (smallest change)
    'inverter-rt1': ('inverter', {(-120, 60): 0, (-120, -60): 0}),
    # branch entrances earlier and junction and output later (earlier draft)
    'inverter-rt2': ('inverter', {(-120, 60): 0, (-120, -60): 0, (60, 0): 2, (120, 0): 2}),
}


def load(name):
    return json.load(open(os.path.join(SRC, f'{name}.qcd')))


def icha(d):
    return d['design']['simulation_settings']['simulation_model_settings']['icha_model']


def write_design(d, path):
    json.dump(d, open(os.path.join(HERE, path), 'w'), indent=1)


def protocol(d, refined, order=0):
    """Reference protocol of the paper (20 samples, one step, no latching)
    or the refined one (20 samples x 8 sub-steps, hold-phase latching)."""
    m = icha(d)['model_settings']
    m['update_order'] = order
    m['hold_latch_energy'] = 0.0 if refined else -1.0
    m['time_substeps'] = 8 if refined else 1
    icha(d)['clock_generator_settings']['samples_per_input'] = 20
    return d


def retime(d, zones):
    for c in d['design']['layers'][0]['cells']:
        z = zones.get(tuple(c['position']))
        if z is not None:
            c['clock_phase_shift'] = 90 * z
    return d


def other_model(d, model):
    ss = d['design']['simulation_settings']
    if model == 'bistable':
        ss['selected_simulation_model_id'] = 'bistable'
        ss['simulation_model_settings']['bistable'] = {
            "model_settings": {"update_order": 0, "hold_latch": True, "time_substeps": 8},
            "clock_generator_settings": {"extra_periods": 1, "samples_per_input": 20, "amplitude_max": 2}}
    else:
        ss['selected_simulation_model_id'] = 'coherence_vector'
        ss['simulation_model_settings']['coherence_vector'] = {
            "model_settings": {"temperature": 0, "max_iterations": 1000, "hold_latch": True},
            "clock_generator_settings": {"extra_periods": 1, "samples_per_input": 20, "amplitude_min": 0,
                                         "waveform": 0}}
    return d


def sweep(path, x, xv, y=None, yv=None, beh='reference', delays=None, orders=None):
    c = {"x_axis": {"parameter": x, "values": xv},
         "y_axis": {"parameter": y, "values": yv} if y else None,
         "expected_behavior": beh, "cell_clock_delays": delays or {}, "thresholds": TH}
    if orders:
        c["sensitivity"] = {"update_orders": orders}
    json.dump(c, open(os.path.join(HERE, path), 'w'), indent=1)


def count(v):
    if isinstance(v, list):
        return len(v) or None
    a, b, s = map(float, v.split(':'))
    return int(round((b - a) / s)) + 1


rows = {'04': [], '05': []}


def row(tab, name, design, cfg, opts):
    rows[tab].append((name, design, cfg, opts))


def normal_cells(d):
    return sum(1 for c in d['design']['layers'][0]['cells'] if c['typ'] == 0)


GEOM = ('geometry.cell_size', '50:150:5', 'geometry.dot_radius', '14:30:2')
MC = ('defects.displacement', [0.5, 1, 1.5, 2, 2.5, 3], 'defects.seed', '0:99:1')

# ---------------- 05: reference protocol of the paper (rerun with 1.6) ----------------
for s, (beh, delays) in STRUCT.items():
    d = protocol(load(s), refined=False)
    des = f'designs/ref/{s}.qcd'
    write_design(d, des)
    sweep(f'sweeps/ref/e1_{s}.json', *GEOM, beh, delays)
    row('05', f'p3ref_{s}_e1', des, f'sweeps/ref/e1_{s}.json', '-c 32 -t 02:00:00')
    if OFFSET[s]:
        sweep(f'sweeps/ref/e2_{s}.json', 'geometry.cell_size', [60, 80, 100, 120], OFFSET[s], '-24:24:4', beh, delays)
        row('05', f'p3ref_{s}_e2', des, f'sweeps/ref/e2_{s}.json', '-n 1 -c 32 -t 02:00:00')
    sweep(f'sweeps/ref/e3_{s}.json', 'model.relative_permitivity', '9:15:0.5', beh=beh, delays=delays)
    row('05', f'p3ref_{s}_e3', des, f'sweeps/ref/e3_{s}.json', '-n 1 -c 13 -t 02:00:00')
    sweep(f'sweeps/ref/mc_{s}.json', 'defects.displacement', [0, 0.5, 1, 1.5, 2, 2.5, 3], 'defects.seed', '0:9:1',
          beh, delays)
    row('05', f'p3ref_{s}_mc', des, f'sweeps/ref/mc_{s}.json', '-n 1 -c 32 -t 02:00:00')
    n = normal_cells(d)
    if n:
        sweep(f'sweeps/ref/del_{s}.json', 'defects.mask', f'0:{2 ** n - 1}:1', beh=beh, delays=delays)
        row('05', f'p3ref_{s}_del', des, f'sweeps/ref/del_{s}.json', '-n 1 -c 32 -t 02:00:00')
    # update order and time resolution at nominal geometry
    sweep(f'sweeps/ref/numerics_{s}.json', 'model.update_order', ORDERS, 'clock.samples_per_input', [20, 80, 160],
          beh, delays)
    row('05', f'p3ref_{s}_numerics', des, f'sweeps/ref/numerics_{s}.json', '-n 1 -c 12 -t 02:00:00')
# the expanded displacement sample of the orthogonal gate
sweep('sweeps/ref/mc2_majority.json', 'defects.displacement', [2], 'defects.seed', '0:99:1', 'majority')
row('05', 'p3ref_majority_mc2', 'designs/ref/majority.qcd', 'sweeps/ref/mc2_majority.json', '-n 1 -c 32 -t 02:00:00')

# ---------------- 04: refined protocol, clock zones, original and retimed layouts ----------------
layouts = {s: (s, {}) for s in STRUCT}
layouts.update(RETIMED)
for name, (base, zones) in layouts.items():
    beh, delays = STRUCT[base]
    if base.startswith('line'):
        # reference: the nominal design of this very layout
        pass
    d = retime(protocol(load(base), refined=True), zones)
    des = f'designs/refined/{name}.qcd'
    write_design(d, des)
    tag = f'p3z_{name}'
    # clock zones: every causal assignment in every order, every one-zone move of every cell
    sweep(f'sweeps/refined/zones-search_{name}.json', 'zones.assignment', [], 'model.update_order', ORDERS,
          beh, delays)
    row('04', f'{tag}_zones-search', des, f'sweeps/refined/zones-search_{name}.json', '-n 1 -c 32 -t 02:00:00')
    sweep(f'sweeps/refined/zones-shift_{name}.json', 'zones.cell', [], 'zones.shift', [-1, 1], beh, delays,
          OTHER_ORDERS)
    row('04', f'{tag}_zones-shift', des, f'sweeps/refined/zones-shift_{name}.json', '-n 1 -c 32 -t 02:00:00')
    # geometry, displacement and deletions, each point also in the three other orders
    sweep(f'sweeps/refined/e1_{name}.json', *GEOM, beh, delays, OTHER_ORDERS)
    row('04', f'{tag}_e1', des, f'sweeps/refined/e1_{name}.json', '-n 2 -c 32 -t 02:00:00')
    sweep(f'sweeps/refined/mc_{name}.json', *MC, beh, delays, OTHER_ORDERS)
    row('04', f'{tag}_mc', des, f'sweeps/refined/mc_{name}.json', '-n 6 -c 32 -t 02:00:00')
    n = normal_cells(d)
    if n:
        sweep(f'sweeps/refined/del_{name}.json', 'defects.mask', f'0:{2 ** n - 1}:1', beh=beh, delays=delays,
              orders=OTHER_ORDERS)
        row('04', f'{tag}_del', des, f'sweeps/refined/del_{name}.json', '-n 1 -c 32 -t 02:00:00')
    if OFFSET[base]:
        sweep(f'sweeps/refined/e2_{name}.json', 'geometry.cell_size', [60, 80, 100, 120], OFFSET[base], '-24:24:4',
              beh, delays, OTHER_ORDERS)
        row('04', f'{tag}_e2', des, f'sweeps/refined/e2_{name}.json', '-n 1 -c 32 -t 02:00:00')
    sweep(f'sweeps/refined/e3_{name}.json', 'model.relative_permitivity', '9:15:0.5', beh=beh, delays=delays,
          orders=OTHER_ORDERS)
    row('04', f'{tag}_e3', des, f'sweeps/refined/e3_{name}.json', '-n 1 -c 13 -t 02:00:00')
    # the other two models (latched): bistable in every order, coherence vector
    for model in ('bistable', 'cv'):
        dm = other_model(retime(protocol(load(base), refined=True), zones), model)
        mdes = f'designs/models/{name}_{model}.qcd'
        write_design(dm, mdes)
        if model == 'bistable':
            sweep(f'sweeps/models/zones-search_{name}_{model}.json', 'zones.assignment', [], 'model.update_order',
                  ORDERS, beh, delays)
        else:
            sweep(f'sweeps/models/zones-search_{name}_{model}.json', 'zones.assignment', [], beh=beh, delays=delays)
        if name in STRUCT:  # the search covers the retimed layouts too
            row('04', f'{tag}_{model}_zones-search', mdes, f'sweeps/models/zones-search_{name}_{model}.json',
                '-n 1 -c 32 -t 02:00:00')

# The clock-zone search at a coarser time resolution: 80 samples, one step.
for name in ('majority-diagonal', 'inverter'):
    beh, delays = STRUCT[name]
    d = protocol(load(name), refined=True)
    icha(d)['model_settings']['time_substeps'] = 1
    icha(d)['clock_generator_settings']['samples_per_input'] = 80
    des = f'designs/refined/{name}_n80.qcd'
    write_design(d, des)
    sweep(f'sweeps/refined/zones-search_{name}_n80.json', 'zones.assignment', [], 'model.update_order', ORDERS,
          beh, delays)
    row('04', f'p3z_{name}_n80_zones-search', des, f'sweeps/refined/zones-search_{name}_n80.json',
        '-n 2 -c 32 -t 02:00:00')

HEAD = {
    '04': 'Clock-zone study: refined protocol (20 samples x 8 sub-steps, hold-phase latching), clock-zone search and sensitivity, '
          'geometry, single-cell offsets, permittivity, Monte Carlo displacement and every deletion pattern of the five '
          'structures and of the retimed diagonal gate and inverter; every defect point also in the three other update '
          'orders; bistable and coherence-vector clock-zone searches.',
    '05': "Clock-zone study: reference protocol (20 samples, one step, no latching) rerun with QCASim 1.6.",
}
FILES = {'04': '04-clock-zones.tsv', '05': '05-clock-zones-reference.tsv'}
for tab, lines in rows.items():
    with open(os.path.join(HERE, FILES[tab]), 'w') as f:
        f.write(f'# {HEAD[tab]}\n# Submit from this directory:  ~/QCASim/hpc/frida/submit-campaign.sh {FILES[tab]}\n')
        f.write(f'# {"name":<44} {"design":<46} {"configuration":<52} options\n')
        for name, des, cfg, opts in lines:
            f.write(f'{name:<46} {des:<46} {cfg:<52} {opts}\n')
    print(FILES[tab], len(lines), 'sweeps')
