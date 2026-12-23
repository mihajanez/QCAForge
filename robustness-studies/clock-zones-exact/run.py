#!/usr/bin/env python3
"""Exact zero-tunnelling results for the layouts of the clock-zone study, next to the ICHA verdicts of campaign 04.

  python3 run.py      writes assignments.tsv, nominal.tsv, displacement.tsv, geometry.tsv, summary.tsv
"""
import collections, glob, itertools, json, os
from exact_groups import *

HERE = os.path.dirname(os.path.abspath(__file__))
STUDIES = os.path.dirname(HERE)
R4 = sorted(glob.glob(f'{STUDIES}/results/frida-2026-12-zones/04-*'))[-1]
DES = f'{STUDIES}/frida-2026-12-zones/designs/refined'
P3I = f'{STUDIES}/clock-zones-inverter'
SIGMA = (0.5, 1.0, 1.5, 2.0, 2.5, 3.0)
wire = lambda n: (lambda v: v[0] if v[0] in 'AB' or n % 2 == 0 else OPPOSITE[v[0]])
inverted = lambda v: OPPOSITE[v[0]]
LAYOUTS = [  # name, design, campaign tag, clock zones that replace those of the design (by position)
    ('Wire', 'line', 'p3z_line', None),
    ('Clocked wire', 'line-clocked', 'p3z_line-clocked', None),
    ('Orthogonal majority', 'majority', 'p3z_majority', None),
    ('Diagonal, original', 'majority-diagonal', 'p3z_majority-diagonal', None),
    ('Diagonal, output cell', 'majority-diagonal-rt1', 'p3z_majority-diagonal-rt1', None),
    ('Diagonal, output arm', 'majority-diagonal-rt2', 'p3z_majority-diagonal-rt2', None),
    ('Diagonal, 000123', 'majority-diagonal-rt2', None, {(120, 120): 3}),
    ('Inverter, original', 'inverter', 'p3z_inverter', None),
    ('Inverter, branch entrances', 'inverter-rt1', 'p3z_inverter-rt1', None),
    ('Inverter, entrances and output', 'inverter-rt2', 'p3z_inverter-rt2', None),
    ('Inverter, after the entrances', 'inverter-rt3', 'inverter-rt3', None),
    ('Inverter, output later', 'inverter-rt4', 'inverter-rt4', None),
]


def load(path):
    return json.load(open(path))


def passed(p):
    return p.get('accuracy') is not None and p['accuracy'] >= 1 - 1e-9 and not (p.get('sensitivity') or {}).get('sensitive')


def icha(tag, sweep):
    paths = [f'{R4}/{tag}_{sweep}/run.json'] + sorted(glob.glob(f'{P3I}/results/{sweep}*_{tag}.json')) if tag else []
    return {(p['x'], p['y']): passed(p) for path in paths if os.path.exists(path) for p in load(path)['points'] if not p.get('invalid')}


class Component:
    def __init__(self, design, zones):
        path = next(p for p in (f'{DES}/{design}.qcd', f'{P3I}/designs/{design}.qcd') if os.path.exists(p))
        cells = load(path)['design']['layers'][0]['cells']
        self.inputs = [tuple(c['position']) for c in cells if c['typ'] == 1]
        free = [(i, c) for i, c in enumerate(cells) if c['typ'] != 1]
        self.index = [i for i, _ in free]
        self.pos = [tuple(c['position']) for _, c in free]
        self.phase = [int(c['clock_phase_shift']) // 90 for _, c in free]
        for p, z in (zones or {}).items():
            self.phase[self.pos.index(p)] = z
        if design == 'line-clocked':  # the last cell, phase 0, switches one full period later: zone 4
            self.phase[max(range(len(self.pos)), key=lambda k: self.pos[k][0])] += 4
        self.outputs = [k for k, (_, c) in enumerate(free) if c['typ'] == 2]
        k = len(self.inputs)
        if k == 3:
            self.reference = [majority]
        elif design.startswith('inverter'):
            self.reference = [inverted]
        else:  # an axial link exchanges C and D; the wires start next to the input
            self.reference = [wire(round((self.pos[o][0] - self.inputs[0][0]) / 60)) for o in self.outputs]

    def test(self, layout, released=False):
        ok, margin = 0, float('inf')
        for v in itertools.product(STATES, repeat=len(self.inputs)):
            s, m = layout.solve(self.phase, v, released)
            ok += all(s[o] == f(v) for o, f in zip(self.outputs, self.reference))
            margin = min(margin, m)
        return ok, margin

    def displaced(self, sigma, seed):
        return Layout(self.inputs, [(p[0] + sigma * normal(seed, 0, i, 0), p[1] + sigma * normal(seed, 0, i, 1))
                                    for p, i in zip(self.pos, self.index)])

    def scaled(self, d, r):
        f = d / 60
        return Layout([(x * f, y * f) for x, y in self.inputs], [(x * f, y * f) for x, y in self.pos], r)


def searches():
    out = open(f'{HERE}/assignments.tsv', 'w')
    print('gate\tzones\tcorrect_rows\tsmallest_margin_ueV\tcorrect_rows_released_held\tICHA\tbistable\tcoherence_vector', file=out)
    for gate, n in (('majority-diagonal', 3), ('inverter', 1)):
        def verdicts(path):
            r = load(path)
            good = collections.defaultdict(list)
            for p in r['points']:
                rows = p['truth_table']['rows']
                bad = [i for i, (q, a) in enumerate(zip(rows, p['row_accuracy'])) if a < 1 - 1e-9 and any(v is not None for v in q[:n])]
                good[int(p['x'])].append(not bad or (bad == [len(rows) - 1] and rows[-1][-1] is None))
            return r, {k for k, v in good.items() if all(v)}
        r, a_icha = verdicts(f'{STUDIES}/clock-zones/retime/{gate}.retime.json')
        other = [verdicts(f'{R4}/p3z_{gate}_{m}_zones-search/run.json')[1] for m in ('bistable', 'cv')]
        pos = [tuple(c['position']) for c in r['zone_cells']]
        c = Component(gate, None)
        layout = Layout(c.inputs, c.pos)
        both = exact = 0
        for a in r['zone_assignments']:
            z = dict(zip(pos, a['absolute_zones']))
            c.phase = [z[p] for p in c.pos]
            ok, m = c.test(layout)
            ok2, _ = c.test(layout, True)
            k = a['ordinal']
            exact += ok == 4 ** n
            both += ok == 4 ** n and k in a_icha
            print(gate, ''.join(map(str, a['absolute_zones'])), ok, f'{m:.2f}', ok2,
                  *('pass' if k in s else 'fail' for s in [a_icha] + other), sep='\t', file=out)
        print(f'{gate}: {len(r["zone_assignments"])} assignments, exact {exact}, ICHA {len(a_icha)}, both {both}')


def main():
    searches()
    nom, dis, geo, summ = (open(f'{HERE}/{f}.tsv', 'w') for f in ('nominal', 'displacement', 'geometry', 'summary'))
    print('layout\tcorrect_rows\trows\tsmallest_margin_ueV\tcorrect_rows_released_held\tsmallest_margin_released_held_ueV', file=nom)
    print('layout\tsigma_nm\tseed\texact\tsmallest_margin_ueV\texact_released_held\tICHA', file=dis)
    print('layout\tpitch_nm\tradius_nm\texact\tsmallest_margin_ueV\tICHA', file=geo)
    print('layout\ttest\tlayouts\texact\texact_released_held\tICHA\tsame_verdict', file=summ)
    for name, design, tag, zones in LAYOUTS:
        c = Component(design, zones)
        rows = 4 ** len(c.inputs)
        a, b = c.test(Layout(c.inputs, c.pos)), c.test(Layout(c.inputs, c.pos), True)
        print(name, a[0], rows, f'{a[1]:.2f}', b[0], f'{b[1]:.2f}', sep='\t', file=nom)
        ref = icha(tag, 'mc')
        for s in SIGMA:
            n = n2 = same = seen = ic = 0
            for seed in range(100):
                L = c.displaced(s, seed)
                (ok, m), (ok2, _) = c.test(L), c.test(L, True)
                e, i = ok == rows, ref.get((s, seed))
                n, n2 = n + e, n2 + (ok2 == rows)
                if i is not None:
                    seen, same, ic = seen + 1, same + (i == e), ic + i
                print(name, s, seed, int(e), f'{m:.2f}', int(ok2 == rows), '' if i is None else int(i), sep='\t', file=dis)
            print(name, f'sigma={s}', 100, n, n2, ic if seen else '', f'{same}/{seen}' if seen else '', sep='\t', file=summ)
        ref = icha(tag, 'e1')
        base = {'maj': 'majority-diagonal' if 'diagonal' in design else 'majority', 'inv': 'inverter'}.get(design[:3], design)
        points = sorted(icha(f'p3z_{base}', 'e1'))
        n = same = ic = 0
        for d, r in points:
            ok, m = c.test(c.scaled(d, r))
            e, i = ok == rows, ref.get((d, r))
            n += e
            if i is not None:
                same, ic = same + (i == e), ic + i
            print(name, d, r, int(e), f'{m:.2f}', '' if i is None else int(i), sep='\t', file=geo)
        print(name, 'geometry', len(points), n, '', ic if ref else '', f'{same}/{len(points)}' if ref else '', sep='\t', file=summ)
        print(name, a, flush=True)


if __name__ == '__main__':
    main()
