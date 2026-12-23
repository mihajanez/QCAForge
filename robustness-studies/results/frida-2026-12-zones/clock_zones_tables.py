#!/usr/bin/env python3
"""Tables of the clock-zone study from the FRIDA campaigns 04 (refined protocol, clock
zones) and 05 (reference protocol). Run in this folder:

    python3 clock_zones_tables.py

Scoring rules applied here, on top of the run files:
* a point is order-robust when its quaternary truth table is correct in
  stored order and its numerical check (reverse, random and simultaneous
  orders) changed no output (`sensitivity.sensitive` false);
* clock-zone searches: an assignment whose output is in absolute zone 3 or
  later is read one period after its input; the sweeps simulated no period
  after the last vector, so a table whose only wrong row is the undecoded
  last one counts as correct;
* bistable and coherence-vector searches: rows read after the last input
  vector (all inputs undecoded) are disregarded.
"""
import collections
import glob
import json

R4 = glob.glob('04-clock-zones-*')[0]
R5 = glob.glob('05-clock-zones-reference-*')[0]


def load(path):
    return json.load(open(path + '/run.json'))


def ok(p, mod='quaternary'):
    if p.get('accuracy') is None:
        return False
    m = p.get('modality_accuracy') or {}
    v = m.get(mod, p['accuracy'] if mod == 'quaternary' else None)
    return v is not None and v >= 1 - 1e-9


def sens(p):
    return bool((p.get('sensitivity') or {}).get('sensitive'))


def robust(p):
    return ok(p) and not sens(p)


def search(name, inputs):
    r = load(f'{R4}/p3z_{name}_zones-search')
    a = {x['ordinal']: x for x in r['zone_assignments']}
    res = collections.defaultdict(list)
    for p in r['points']:
        rows, ra = p['truth_table']['rows'], p['row_accuracy']
        bad = [i for i, (row, acc) in enumerate(zip(rows, ra))
               if acc < 1 - 1e-9 and any(v is not None for v in row[:inputs])]
        if bad == [len(ra) - 1] and rows[-1][-1] is None and a[int(p['x'])]['output_latency'] >= 3:
            bad = []
        res[int(p['x'])].append(not bad)
    return a, {k for k, v in res.items() if all(v)}


LAYOUTS = [('Wire', 'line', 0), ('Clocked wire', 'line-clocked', 3), ('Orthogonal majority', 'majority', 5),
           ('Diagonal, original', 'majority-diagonal', 5), ('  output cell', 'majority-diagonal-rt1', 5),
           ('  output arm', 'majority-diagonal-rt2', 5), ('Inverter, original', 'inverter', 8),
           ('  branch entrances', 'inverter-rt1', 8), ('  entrances and output', 'inverter-rt2', 8)]

print('Table tab:refined (geometry stored/robust, robust MC at sigma 1, 2, 3, robust masks, robust permittivity)')
for label, name, n in LAYOUTS:
    e1 = [p for p in load(f'{R4}/p3z_{name}_e1')['points'] if not p.get('invalid')]
    mc = collections.defaultdict(list)
    for p in load(f'{R4}/p3z_{name}_mc')['points']:
        mc[p['x']].append(p)
    masks = '--'
    if n:
        dl = load(f'{R4}/p3z_{name}_del')['points']
        masks = f'{sum(robust(p) for p in dl)}/{2 ** n}'
    e3 = load(f'{R4}/p3z_{name}_e3')['points']
    print(f'{label:24} {sum(ok(p) for p in e1)}/{sum(robust(p) for p in e1)} of {len(e1)}  '
          + '  '.join(str(sum(robust(p) for p in mc[s])) for s in (1.0, 2.0, 3.0))
          + f'  {masks}  {sum(robust(p) for p in e3)}')

print('\nClock-zone searches (assignments passing in every order)')
for name, inputs in (('majority-diagonal', 3), ('majority-diagonal_n80', 3), ('inverter', 1),
                     ('inverter_n80', 1), ('majority', 3)):
    a, passing = search(name, inputs)
    print(f'{name:24} {len(passing)}/{len(a)}')
for base, inputs in (('majority-diagonal', 3), ('inverter', 1), ('majority', 3)):
    a, icha = search(base, inputs)
    for model in ('bistable', 'cv'):
        _, other = search(f'{base}_{model}', inputs)
        print(f'{base:18} {model:9} passes {len(other)}/{len(a)}; '
              f'ICHA-passing assignments also passing: {len(icha & other)}/{len(icha)}')

print('\nReference protocol (campaign 05): geometry B/T/Q, deletion masks Q by size')
for name in ('line', 'line-clocked', 'inverter', 'majority', 'majority-diagonal'):
    e1 = [p for p in load(f'{R5}/p3ref_{name}_e1')['points'] if not p.get('invalid')]
    line = f'{name:18} ' + '/'.join(str(sum(ok(p, m) for p in e1)) for m in ('binary', 'ternary', 'quaternary'))
    try:
        dl = load(f'{R5}/p3ref_{name}_del')['points']
        size = collections.Counter(bin(int(p['x'])).count('1') for p in dl if ok(p))
        line += '  masks Q ' + ','.join(str(size[k]) for k in range(max(int(p['x']) for p in dl).bit_length() + 1))
    except FileNotFoundError:
        pass
    print(line)
