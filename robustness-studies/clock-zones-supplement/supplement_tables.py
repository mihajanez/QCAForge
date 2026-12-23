#!/usr/bin/env python3
"""Numbers of the Supplementary Material of the clock-zone study from the archived runs (campaigns 04 and 05)."""
import collections, glob, json, os
S = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'results', 'frida-2026-12-zones')
R4, R5 = (sorted(glob.glob(f'{S}/{k}-*'))[-1] for k in ('04', '05'))
load = lambda p: json.load(open(p + '/run.json'))['points']
MODS = ('binary', 'ternary', 'quaternary')
ok = lambda p, m: ((p.get('modality_accuracy') or {}).get(m) or 0) >= 1 - 1e-9
robust = lambda p: ok(p, 'quaternary') and not (p.get('sensitivity') or {}).get('sensitive')
f0 = lambda p: bool((p.get('unconverged_samples') or 0) + (p.get('unconverged_substeps') or 0))
checks = lambda p: (p.get('sensitivity') or {}).get('checks', [])
fa = lambda p: any(c.get('unconverged') for c in checks(p))
LAY = [('Wire', 'line'), ('Clocked wire', 'line-clocked'), ('Orthogonal majority', 'majority'), ('Diagonal, original', 'majority-diagonal'), ('Diagonal, output cell', 'majority-diagonal-rt1'),
       ('Diagonal, output arm', 'majority-diagonal-rt2'), ('Inverter, original', 'inverter'), ('Inverter, branch entrances', 'inverter-rt1'), ('Inverter, entrances and output', 'inverter-rt2')]

def main():
    print('# Pilot: seeds 0-9, stored order, passes of 10 in the reference and the refined protocol, pass->fail, fail->pass')
    for name, ref, new in (('Inverter', 'inverter', 'inverter-rt2'), ('Diagonal', 'majority-diagonal', 'majority-diagonal-rt2')):
        A = {(p['x'], p['y']): p for p in load(f'{R5}/p3ref_{ref}_mc')}; B = {(p['x'], p['y']): p for p in load(f'{R4}/p3z_{new}_mc')}
        for m in MODS:
            row = []; lost = gained = 0
            for s in (.5, 1, 1.5, 2, 2.5, 3):
                a = [ok(A[s, q], m) for q in range(10)]; b = [ok(B[s, q], m) for q in range(10)]
                row.append(f'{sum(a)}/{sum(b)}'); lost += sum(x and not y for x, y in zip(a, b)); gained += sum(y and not x for x, y in zip(a, b))
            print(name, m, *row, lost, gained, sep='\t')
    print('# Convergence audit: layout, sweep, evaluated, stored flag, other flag, both, passes, flagged passes')
    T = collections.Counter()
    for name, n in LAY:
        for sw in ('e1', 'e2', 'e3', 'mc', 'del'):
            if not os.path.exists(f'{R4}/p3z_{n}_{sw}/run.json'): continue
            P = [p for p in load(f'{R4}/p3z_{n}_{sw}') if not p.get('invalid')]
            c = [len(P), sum(map(f0, P)), sum(map(fa, P)), sum(f0(p) and fa(p) for p in P), sum(map(robust, P)), sum(robust(p) and (f0(p) or fa(p)) for p in P)]
            print(name, sw, *c, sep='\t'); T.update(dict(enumerate(c)))
    print('Total', '', *[T[i] for i in range(6)], sep='\t')
    print('# Flagged passing geometries')
    for name, n in LAY:
        for p in load(f'{R4}/p3z_{n}_e1'):
            if not p.get('invalid') and robust(p) and (f0(p) or fa(p)): print(name, p['x'], p['y'], p['unconverged_samples'], [c['unconverged'] for c in checks(p)], sep='\t')


if __name__ == '__main__':
    main()
