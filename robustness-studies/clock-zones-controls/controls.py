#!/usr/bin/env python3
"""Nominal controls of the clock-zone study with the released QCASim 1.6.0.

  QCASIM_BIN=<qca-sim> python3 controls.py [cascade] [nominal] [n80] [mixing] [inverter]

Writes <name>.tsv, one line per simulation, and the truth table and design of every run to runs/<name>/."""
import copy, glob, itertools, json, os, re, subprocess, sys, tempfile
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, '..', 'clock-zones')
QCASIM = os.environ['QCASIM_BIN']
OPPOSITE = dict(zip('ABCD', 'BADC')); TAU = {'A': -1, 'B': 1, 'C': 0, 'D': 0}; ORDER = ['stored', 'reverse', 'shuffled', 'simultaneous']
BASE = json.load(open(f'{SRC}/retime/majority-diagonal_208.qcd'))
GATE = [(-60, -60), (-60, 60), (60, -60), (0, 0), (60, 60), (120, 120)]


def majority(v):
    for s in v:
        if v.count(s) >= 2:
            return s
    return next(s for s in v if OPPOSITE[s] not in v)


def settings(d, sequence, order, n, k, latch, extra, mixing=None, limit=None):
    s = d['design']['simulation_settings']
    if sequence is not None:
        s['custom_input_sequence'], s['use_custom_input_sequence'] = sequence, True
    m = s['simulation_model_settings']['icha_model']
    m['model_settings'].update(update_order=order, time_substeps=k, hold_latch_energy=0.0 if latch else -1.0)
    if mixing:
        m['model_settings']['update_mixing'] = mixing
    if limit:
        m['model_settings']['max_iterations'] = limit
    m['clock_generator_settings'].update(samples_per_input=n, extra_periods=extra)


def simulate(table, name, d, delays=()):
    out = f'{HERE}/runs/{table}'; os.makedirs(out, exist_ok=True)
    json.dump(d, open(f'{out}/{name}.qcd', 'w'), indent=1)
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([QCASIM, 'sim', '-o', f'{tmp}/a.qcs', f'{out}/{name}.qcd'], capture_output=True, text=True)
        text = r.stdout + r.stderr
        if r.returncode:
            raise RuntimeError(text)
        t = subprocess.run([QCASIM, 'truth', *(x for y in delays for x in ('-d', y)), f'{tmp}/a.qcs'], capture_output=True, text=True).stdout
    open(f'{out}/{name}.truth.tsv', 'w').write(t)
    u = re.search(r'(\d+) of \d+ samples did not converge', text)
    rows = [l.rstrip('\t').split('\t') for l in t.strip().split('\n')[1:]]
    return rows, int(u.group(1)) if u else 0, text


def score(rows, n, reference, shift=0):
    ok = seen = 0; wrong = []
    for i, r in enumerate(rows):
        if len(r) >= n and all(x in OPPOSITE for x in r[:n]):
            seen += 1
            o = rows[i + shift][n] if i + shift < len(rows) and len(rows[i + shift]) > n else ''
            good = o == reference(r[:n]); ok += good
            if not good:
                wrong.append(''.join(r[:n]) + '>' + (o or '-'))
    return ok, seen, wrong


def cascade():
    proto = BASE['design']['layers'][0]['cells'][3]
    def cell(x, y, zone, typ=0, label=None):
        c = copy.deepcopy(proto); c.update(position=[60 * x, 60 * y], clock_phase_shift=90 * (zone % 4), typ=typ); c.pop('label', None)
        return {**c, 'label': label} if label else c
    def run(job):
        h, order, n, k, latch = job
        cells = [cell(-h - 2, 0, 0, 1, 'Y'), cell(-h, 2, 0, 1, 'A'), cell(-h, -2, 0, 1, 'B'), cell(0, 2, 0, 1, 'X'), cell(0, -2, 0, 1, 'Z'),
                 cell(-h - 1, 0, 0), cell(-h, 1, 0), cell(-h, -1, 0), cell(-h, 0, 1)]
        cells += [cell(-h + i, 0, 2 if i <= 2 else 3) for i in range(1, h)]
        cells += [cell(0, 1, 3), cell(0, -1, 3), cell(0, 0, 0), cell(1, 0, 1), cell(2, 0, 1, 2, 'Out')]
        d = copy.deepcopy(BASE); d['design']['layers'][0]['cells'] = cells
        triples = list(itertools.product('ABC', repeat=3))
        labels = [c['label'] for c in cells if c['typ'] == 1]
        seq = [['ABCD'.index({'Y': y, 'A': 'A', 'B': 'B', 'X': x, 'Z': z}[q]) for q in labels] for y, x, z in triples for _ in (0, 1)]
        settings(d, seq, order, n, k, latch, 2)
        rows, flags, _ = simulate('cascade', f'links{h}_{ORDER[order]}_{n}x{k}{"_latched" if latch else ""}', d)
        wrong = []
        for i, (y, x, z) in enumerate(triples):
            o = rows[2 * i + 1][5] if len(rows[2 * i + 1]) > 5 else ''  # second period of the vector
            if TAU.get(o) != sorted((TAU[y], TAU[x], TAU[z]))[1]:
                wrong.append(y + x + z + '>' + (o or '-'))
        return h, ORDER[order], n, k, int(latch), 27 - len(wrong), flags, ' '.join(wrong)
    jobs = [(h, o, 20, 1, False) for h in (4, 5, 6) for o in (0, 1)] + [(6, o, 20, 4, True) for o in (0, 1)]
    return 'links order samples substeps latched correct_of_27 unconverged_samples wrong(YXZ>out)', run, jobs


LAYOUTS = {'line': (1, 0), 'line-clocked': (1, 1), 'majority': (3, 0), 'majority-diagonal': (3, 0), 'inverter': (1, 0)}  # inputs, readout delay


def reference(name):
    """Expected outputs of a layout for one input vector. An axial link exchanges C and D."""
    swap = lambda s, n: OPPOSITE[s] if s in 'CD' and n % 2 else s
    return {'line': lambda v: [swap(v[0], k) for k in (1, 2, 3, 4)], 'line-clocked': lambda v: [v[0]],
            'inverter': lambda v: [OPPOSITE[v[0]]]}.get(name, lambda v: [majority(v)])


def nominal():
    icha = BASE['design']['simulation_settings']['simulation_model_settings']['icha_model']
    def run(job):
        name, vectors, order, n, k, latch = job
        path = f'{SRC}/designs/q_{name}.qcd'
        d = json.load(open(path if os.path.exists(path) else f'{HERE}/../frida-2026-12-zones/designs/ref/{name}.qcd'))
        m, delay = LAYOUTS[name]
        s = d['design']['simulation_settings']
        s['simulation_model_settings']['icha_model'], s['selected_simulation_model_id'] = copy.deepcopy(icha), 'icha_model'
        seq = [list(x) for x in itertools.product(range(4), repeat=m)]
        seq = {'last-fastest': seq, 'first-fastest': [x[::-1] for x in seq], 'descending': seq[::-1]}[vectors]
        settings(d, seq, order, n, k, latch, 1)
        rows, flags, _ = simulate('nominal', f'{name}_{vectors}_{ORDER[order]}_{n}x{k}{"_latched" if latch else ""}', d, ['Out:1'] if delay else [])
        ok, wrong = 0, []
        for i, x in enumerate(seq):
            v = ['ABCD'[c] for c in x]
            assert rows[i][:m] == v, (name, rows[i], v)
            out = rows[i][m:]
            if out == reference(name)(v):
                ok += 1
            else:
                wrong.append(''.join(v) + '>' + (''.join(out) or '-'))
        return name, vectors, ORDER[order], n, k, int(latch), ok, len(seq), flags, ' '.join(wrong)
    jobs = []
    for s, (m, _) in LAYOUTS.items():
        jobs += [(s, v, o, 20, 1, False) for v in (('first-fastest', 'last-fastest', 'descending') if m == 3 else ('first-fastest', 'descending')) for o in (0, 1, 3)]
        jobs += [(s, 'first-fastest', o, 20, 4, True) for o in (0, 1)]
    jobs += [('inverter', 'first-fastest', 0, 20, 4, False), ('inverter', 'first-fastest', 0, 20, 1, True)]
    return 'layout vectors order samples substeps latched correct rows unconverged_samples wrong(inputs>out)', run, jobs


def gate(zones, order, n, k, extra, table, name, mixing=None, limit=None):
    d = copy.deepcopy(BASE)
    for c in d['design']['layers'][0]['cells']:
        if tuple(c['position']) in GATE:
            c['clock_phase_shift'] = 90 * int(zones[GATE.index(tuple(c['position']))])
    settings(d, None, order, n, k, True, extra, mixing, limit)
    rows, flags, text = simulate(table, name, d)
    return score(rows, 3, majority) + (flags, text)


def n80():
    def run(job):
        zones, order = job
        ok, seen, wrong, flags, _ = gate(zones, order, 80, 1, 2, 'n80', f'{zones}_{ORDER[order]}_80x1')
        return zones, ORDER[order], 80, 1, ok, seen, flags, ' '.join(wrong)
    return 'zones order samples substeps correct rows unconverged_samples wrong(YXZ>out)', run, [
        (z, o) for z in ('000112', '000122', '000123', '001123', '010123', '111233') for o in range(4)]


def mixing():
    def run(job):
        name, zones, w = job
        ok, seen, wrong, flags, text = gate(zones, 3, 160, 1, 1, 'mixing', f'{name}_{w}', w, 5000)
        m = re.search(r'at most (\d+)', text)
        return name, zones, w, 5000, ok, seen, flags, m.group(1) if m else ''
    return 'layout zones mixing iteration_limit correct rows unconverged_samples largest_iteration_count', run, [
        ('original', '000111', 0.1), ('output-arm', '000122', 0.1)]


def inverter():
    zones = '011222222'
    def run(job):
        n, k, w, limit = job
        path = f'{SRC}/retime/inverter_208.qcd' if n == 20 else glob.glob(f'{HERE}/../results/frida-2026-12-zones/04-*/p3z_inverter_n80_zones-search/design.qcd')[0]
        d = json.load(open(path))
        free = [c for c in d['design']['layers'][0]['cells'] if c['typ'] != 1]
        order = [(-120, 0), (-120, 60), (-120, -60), (-60, -60), (-60, 60), (0, -60), (0, 60), (60, 0), (120, 0)]
        for c in free:
            c['clock_phase_shift'] = 90 * int(zones[order.index(tuple(c['position']))])
        d['design']['simulation_settings']['simulation_model_settings']['icha_model']['model_settings'].update(
            update_order=3, update_seed=0, update_mixing=w, max_iterations=limit)
        rows, flags, text = simulate('inverter', f'{zones}_{n}x{k}_{w}_{limit}', d)
        out = ''.join(r[1] for r in rows if len(r) > 1 and r[0] in OPPOSITE)[:4]
        q, u = re.search(r'at most (\d+)', text), re.search(r'(\d+) intermediate sub-steps did not converge', text)
        return zones, n, k, w, limit, out, flags, u.group(1) if u else 0, q.group(1) if q else ''
    return 'zones samples substeps mixing iteration_limit outputs_ABCD unconverged_samples unconverged_substeps largest_iteration_count', run, [
        (n, k, w, l) for w, l in ((0.5, 1000), (0.1, 1000), (0.1, 5000)) for n, k in ((20, 8), (80, 1))]


if __name__ == '__main__':
    for name in sys.argv[1:] or ('cascade', 'nominal', 'n80', 'mixing', 'inverter'):
        head, run, jobs = globals()[name]()
        with ThreadPoolExecutor(2) as ex, open(f'{HERE}/{name}.tsv', 'w') as f:
            print(*head.split(), sep='\t', file=f)
            for r in ex.map(run, jobs):
                print(*r, sep='\t', file=f); f.flush()
        print(name, len(jobs), 'runs', flush=True)
