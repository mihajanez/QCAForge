#!/usr/bin/env python3
"""Writes the FRIDA campaign frida-2026-12 (designs, sweeps, campaign tables)."""
import json, os, shutil, sys

W = '/home/claude/work/'  # sources: p2/rob8 (off-axis circuits), p3 (Paper 3), QCAForge/robustness-studies (Paper 1)
OUT = sys.argv[1] if len(sys.argv) > 1 else W + 'frida-2026-12'
STUD = W + 'QCAForge/robustness-studies/'
shutil.rmtree(OUT, ignore_errors=True)
for d in ('designs/p1', 'designs/p2', 'designs/p3', 'sweeps/p1', 'sweeps/p2', 'sweeps/p3', 'sweeps/conv'):
    os.makedirs(f'{OUT}/{d}')

TH = {"clock": 0.05, "logical": 0.05, "value": 0.8}


def icha(d):
    return d['design']['simulation_settings']['simulation_model_settings']['icha_model']


def design(src, dst, latch=0.0, sub=4, order=None, labels=None):
    d = json.load(open(src))
    m = icha(d)['model_settings']
    m['hold_latch_energy'] = latch
    m['time_substeps'] = sub
    if order is not None:
        m['update_order'] = order
    for pos, lab in (labels or {}).items():
        for c in d['design']['layers'][0]['cells']:
            if tuple(c['position']) == pos:
                c['label'] = lab
    json.dump(d, open(f'{OUT}/{dst}', 'w'), indent=1)


def sweep(path, x, xv, y=None, yv=None, beh='reference', delays=None):
    c = {"x_axis": {"parameter": x, "values": xv},
         "y_axis": {"parameter": y, "values": yv} if y else None,
         "expected_behavior": beh, "cell_clock_delays": delays or {}, "thresholds": TH}
    json.dump(c, open(f'{OUT}/{path}', 'w'), indent=1)


def n(v):
    if isinstance(v, list):
        return len(v)
    a, b, s = map(float, v.split(':'))
    return int(round((b - a) / s)) + 1


ORD = [0, 1, 2, 3]
# Convergence sweeps, shared by every structure (expected behaviour given per structure).
CONV = {
    'substeps': ('model.time_substeps', [1, 2, 4, 8], 'model.update_order', ORD, 'nominal'),
    'samples': ('clock.samples_per_input', [10, 20, 40, 80, 160], 'model.update_order', ORD, 'nominal'),
    'latch': ('model.hold_latch_energy', [-1, 0, 0.005, 0.01, 0.02, 0.05], 'model.update_order', ORD, 'nominal'),
    'nolatch-samples': ('clock.samples_per_input', [20, 40, 80, 160, 320], 'model.update_order', ORD, 'nolatch'),
    'random-seeds': ('model.update_seed', '1:20:1', 'model.time_substeps', [1, 4], 'random'),
}


def conv_sweeps(tag, beh, delays=None):
    for k, (x, xv, y, yv, _) in CONV.items():
        sweep(f'sweeps/conv/{tag}_{k}.json', x, xv, y, yv, beh, delays)


rows = {'p2': [], 'p3': [], 'p1': [], 'smoke': []}
points = {}


def row(tab, name, des, cfg, opts):
    rows[tab].append((name, des, cfg, opts))
    c = json.load(open(f'{OUT}/{cfg}'))
    points[(tab, name)] = n(c['x_axis']['values']) * (n(c['y_axis']['values']) if c['y_axis'] else 1)


def conv_rows(tab, tag, base, opts_light, opts_heavy, cfg_tag=None):
    for k, (_, _, _, _, var) in CONV.items():
        des = {'nominal': base, 'nolatch': base.replace('.qcd', '_nolatch.qcd'),
               'random': base.replace('.qcd', '_random.qcd')}[var]
        heavy = k in ('samples', 'nolatch-samples')
        row(tab, f'{tag}_conv-{k}', des, f'sweeps/conv/{cfg_tag or tag}_{k}.json', opts_heavy if heavy else opts_light)


def variants(src, dst, **kw):
    design(src, dst, **kw)
    design(src, dst.replace('.qcd', '_nolatch.qcd'), latch=-1.0, sub=1, **kw)
    design(src, dst.replace('.qcd', '_random.qcd'), order=2, **kw)


# ---------------- Off-axis sequential circuits: 8-cell latch and counters ----------------
P2 = {'latch8': ('latch8.qcd', {(60, 0): 'N', (0, 60): 'F'}),
      'counter8': ('counterB.qcd', {(60, 0): 'N', (5, 60): 'F'}),
      'counter8m': ('counterBm.qcd', {(60, 0): 'N', (5, -60): 'F'})}
for tag, (src, labels) in P2.items():
    variants(W + 'p2/rob8/' + src, f'designs/p2/{tag}.qcd', labels=labels)
sweep('sweeps/p2/geometry.json', 'geometry.cell_size', '50:80:2.5', 'geometry.dot_radius', '10:20:1')
sweep('sweeps/p2/place-Q.json', 'geometry.cell_offset_x:Q', '-12:12:1.5', 'geometry.cell_offset_y:Q', '-12:12:1.5')
sweep('sweeps/p2/place-F.json', 'geometry.cell_offset_x:F', '-12:12:1.5', 'geometry.cell_offset_y:F', '-12:12:1.5')
sweep('sweeps/p2/place-N.json', 'geometry.cell_offset_x:N', '-12:12:1.5', 'geometry.cell_offset_y:N', '-12:12:1.5')
sweep('sweeps/p2/mc-displacement.json', 'defects.displacement', '0:3:0.25', 'defects.seed', '0:199:1')
sweep('sweeps/p2/mc-missing.json', 'defects.missing', [0, 0.02, 0.05, 0.1, 0.2], 'defects.seed', '0:99:1')
sweep('sweeps/p2/permittivity-clock.json', 'model.relative_permitivity', '9:15:0.5', 'clock.amplitude_max', [1, 1.5, 2, 3, 4])
conv_sweeps('p2', 'reference')
for tag in P2:
    d = f'designs/p2/{tag}.qcd'
    row('p2', f'p2_{tag}_geometry', d, 'sweeps/p2/geometry.json', '-c 32 -t 04:00:00')
    for c in 'QFN':
        row('p2', f'p2_{tag}_place-{c}', d, f'sweeps/p2/place-{c}.json', '-c 32 -t 04:00:00')
    row('p2', f'p2_{tag}_mc-displacement', d, 'sweeps/p2/mc-displacement.json', '-n 8 -c 32 -t 04:00:00')
    row('p2', f'p2_{tag}_mc-missing', d, 'sweeps/p2/mc-missing.json', '-n 2 -c 32 -t 04:00:00')
    row('p2', f'p2_{tag}_permittivity-clock', d, 'sweeps/p2/permittivity-clock.json', '-n 1 -c 32 -t 04:00:00')
    conv_rows('p2', f'p2_{tag}', d, '-n 1 -c 20 -t 04:00:00', '-n 1 -c 20 -t 08:00:00', 'p2')

# ---------------- Paper 3: five quaternary structures ----------------
P3 = ['line', 'line-clocked', 'inverter', 'majority', 'majority-diagonal']
for s in P3:
    variants(W + f'p3/q_{s}.qcd', f'designs/p3/{s}.qcd')
    old = {e: (json.load(open(W + f'p3/cfg_{e}_{s}.json')) if os.path.exists(W + f'p3/cfg_{e}_{s}.json') else None)
           for e in ('e1', 'e2', 'e3', 'mc', 'miss')}
    beh = old['e1']['expected_behavior']
    for e, c in old.items():
        if c is None:
            continue
        c.pop('max_threads', None); c.pop('output_dir', None); c.pop('base_name', None)
        if e == 'mc':
            c['x_axis']['values'] = '0:3:0.25'; c['y_axis']['values'] = '0:99:1'
        if e == 'miss':
            c['x_axis']['values'] = [0, 0.02, 0.05, 0.1, 0.2, 0.3]; c['y_axis']['values'] = '0:99:1'
        json.dump(c, open(f'{OUT}/sweeps/p3/{e}_{s}.json', 'w'), indent=1)
    conv_sweeps(f'p3_{s}', beh)
    d = f'designs/p3/{s}.qcd'
    for e in ('e1', 'e2', 'e3', 'mc', 'miss'):
        if old[e] is None:
            continue
        opts = {'e1': '-c 32 -t 04:00:00', 'e2': '-n 1 -c 32 -t 04:00:00', 'e3': '-n 1 -c 13 -t 04:00:00',
                'mc': '-n 4 -c 32 -t 04:00:00', 'miss': '-n 2 -c 32 -t 04:00:00'}[e]
        row('p3', f'p3_{s}_{e}', d, f'sweeps/p3/{e}_{s}.json', opts)
    conv_rows('p3', f'p3_{s}', d, '-n 1 -c 20 -t 04:00:00', '-n 1 -c 20 -t 08:00:00')

# ---------------- Paper 1 check: ternary structures, memorizing cell, T flip-flop ----------------
P1 = ['line', 'line-clocked', 'inverter', 'majority', 'majority-diagonal', 'memory-cell', 'ternary-flipflop-reset']
for s in P1:
    variants(STUD + f'designs/{s}.qcd', f'designs/p1/{s}.qcd')
for s in P1[:5]:
    c = json.load(open(STUD + f'runs/cfg_e1_{s}.json'))
    for k in ('max_threads', 'output_dir', 'base_name'):
        c.pop(k, None)
    json.dump(c, open(f'{OUT}/sweeps/p1/e1_{s}.json', 'w'), indent=1)
    row('p1', f'p1_{s}_e1', f'designs/p1/{s}.qcd', f'sweeps/p1/e1_{s}.json', '-c 32 -t 04:00:00')
    conv_sweeps(f'p1_{s}', c['expected_behavior'])
    conv_rows('p1', f'p1_{s}', f'designs/p1/{s}.qcd', '-n 1 -c 20 -t 04:00:00', '-n 1 -c 20 -t 08:00:00')
sweep('sweeps/p1/e5_memory-cell.json', 'geometry.cell_size', '50:150:10', 'geometry.dot_radius', '14:30:4', 'memory_cell')
sweep('sweeps/p1/fine_memory-cell.json', 'geometry.cell_size', '50:80:2.5', 'geometry.dot_radius', '10:20:1', 'memory_cell')
row('p1', 'p1_memory-cell_e5', 'designs/p1/memory-cell.qcd', 'sweeps/p1/e5_memory-cell.json', '-n 1 -c 55 -t 04:00:00')
row('p1', 'p1_memory-cell_fine', 'designs/p1/memory-cell.qcd', 'sweeps/p1/fine_memory-cell.json', '-c 32 -t 04:00:00')
conv_sweeps('p1_memory-cell', 'memory_cell')
conv_rows('p1', 'p1_memory-cell', 'designs/p1/memory-cell.qcd', '-n 1 -c 20 -t 04:00:00', '-n 1 -c 20 -t 08:00:00')
FD = {"R": 1, "Q": 1}
sweep('sweeps/p1/t2_ternary-flipflop.json', 'geometry.cell_size', '50:80:2.5', 'geometry.dot_radius', '12:18:1',
      'ternary_flipflop', FD)
row('p1', 'p1_ternary-flipflop_t2', 'designs/p1/ternary-flipflop-reset.qcd', 'sweeps/p1/t2_ternary-flipflop.json',
    '-n 1 -c 91 -t 04:00:00')
conv_sweeps('p1_ternary-flipflop', 'ternary_flipflop', FD)
conv_rows('p1', 'p1_ternary-flipflop', 'designs/p1/ternary-flipflop-reset.qcd', '-n 1 -c 40 -t 04:00:00',
          '-n 1 -c 20 -t 06:00:00')

# ---------------- Smoke test (dev partition, about 10 minutes) ----------------
row('smoke', 'smoke_p2_latch8_conv-substeps', 'designs/p2/latch8.qcd', 'sweeps/conv/p2_substeps.json',
    '-p dev -n 1 -c 16 -t 00:30:00')
row('smoke', 'smoke_p3_inverter_conv-latch', 'designs/p3/inverter.qcd', 'sweeps/conv/p3_inverter_latch.json',
    '-p dev -n 1 -c 24 -t 00:30:00')
row('smoke', 'smoke_p1_memory-cell_conv-substeps', 'designs/p1/memory-cell.qcd',
    'sweeps/conv/p1_memory-cell_substeps.json', '-p dev -n 1 -c 16 -t 00:30:00')

HEAD = {
    'smoke': 'Smoke test on the dev partition: checks that qca-sim knows hold_latch_energy and time_substeps.',
    'p2': 'Off-axis sequential circuits: 8-cell latch, counter and mirrored counter, ICHA with hold-phase latching and 4 sub-steps.',
    'p3': 'Paper 3 (Microelectronics Reliability): five quaternary structures, campaign of the paper rerun with latching and 4 sub-steps, 100 random layouts per level.',
    'p1': 'Paper 1 (Array) check: ternary building blocks, memorizing cell and T flip-flop with latching and sub-steps.',
}
FILES = {'smoke': '00-smoke.tsv', 'p2': '01-off-axis-circuits.tsv', 'p3': '02-paper3.tsv', 'p1': '03-paper1-check.tsv'}
for tab, fn in FILES.items():
    with open(f'{OUT}/{fn}', 'w') as f:
        f.write(f'# {HEAD[tab]}\n# Submit from this directory:  ~/QCASim/hpc/frida/submit-campaign.sh {fn}\n')
        f.write(f'# {"name":<42} {"design":<46} {"configuration":<48} options\n')
        for nm, de, cf, op in rows[tab]:
            assert os.path.exists(f'{OUT}/{de}'), de
            assert os.path.exists(f'{OUT}/{cf}'), cf
            f.write(f'{nm:<44} {de:<46} {cf:<48} {op}\n')
json.dump({f'{t}/{k}': v for (t, k), v in points.items()}, open(f'{OUT}/.points.json', 'w'), indent=0)
for tab in FILES:
    print(tab, len(rows[tab]), 'sweeps', sum(v for (t, _), v in points.items() if t == tab), 'points')
