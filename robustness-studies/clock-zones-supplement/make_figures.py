#!/usr/bin/env python3
"""Writes Figure_1.tex ... Figure_6.tex of the clock-zone study from the archived runs (QCAForge robustness-studies)."""
import collections, csv, glob, json, math, os, sys
S = os.environ.get('STUDIES', os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
R5 = sorted(glob.glob(S + '/results/frida-2026-12-zones/05-*'))[-1]
HEAD = r'\documentclass{standalone}\input{figstyle}\usetikzlibrary{plotmarks}\begin{document}\begin{tikzpicture}' + '\n'
TAIL = r'\end{tikzpicture}\end{document}' + '\n'
points = lambda n: json.load(open(f'{R5}/p3ref_{n}/run.json'))['points']
def ok(p, m): 
    a = (p.get('modality_accuracy') or {}).get(m); return a is not None and a >= 1 - 1e-9
def write(n, body): open(f'Figure_{n}.tex', 'w').write(HEAD + '\n'.join(body) + '\n' + TAIL)
NAMES = [('line', 'wire'), ('line-clocked', 'clocked wire'), ('inverter', 'inverter'), ('majority', 'orthogonal majority'), ('majority-diagonal', 'diagonal majority')]
STYLE = {'line': ('c4', 'solid', '*'), 'line-clocked': ('c2', 'dashed', 'square*'), 'inverter': ('cO', 'densely dotted', 'triangle*'), 'majority': ('cP', 'dash dot', 'x'), 'majority-diagonal': ('cG', 'densely dashed', 'diamond*')}
COL = r'\definecolor{cO}{HTML}{C8571B}\definecolor{cG}{HTML}{2F8F46}\definecolor{cP}{HTML}{8D4FA8}'

# ---- 1: layouts
SITE = r'''\tikzset{site/.style={draw=black!50,minimum size=4.7mm,inner sep=0pt,rounded corners=.8pt,font=\fm},fixed/.style={site,fill=qin,text=white,font=\fm\bfseries},
 tap/.style={site,draw=black,line width=1.1pt},moved/.style={site,draw=qsel,line width=1.1pt,font=\fm\bfseries}}
\colorlet{z0}{qc0!30}\colorlet{z1}{qc1!28}\colorlet{z2}{qc2!32}\colorlet{z3}{gray!30}'''
b = [SITE, r'\begin{scope}[x=5.6mm,y=5.6mm]']
def node(st, x, y, z, t=None): return rf'\node[{st}{"" if z is None else f",fill=z{z}"}] at ({x},{y}) {{{z if t is None else t}}};'
for x, y, v in [(0,0,'In'),(6,0,'In'),(12,0,'In'),(19,0,'$Y$'),(21,2,'$X$'),(21,-2,'$Z$'),(25,-2,'$Y$'),(25,2,'$X$'),(29,-2,'$Z$')]: b.append(node('fixed', x, y, None, v))
for x in (1,2,3,4): b += [node('tap', x, 0, 0), rf'\node[font=\fm] at ({x},.95) {{O{x}}};']
for x, y, z in [(7,0,1),(8,0,2),(9,0,3),(13,0,0),(13,1,1),(13,-1,1),(14,1,1),(14,-1,1),(15,1,1),(15,-1,1),(16,0,1),(20,0,0),(21,1,0),(21,-1,0),(21,0,1),(26,-1,0),(26,1,0),(28,-1,0),(27,0,1),(28,1,1)]: b.append(node('site', x, y, z))
for x, y, z in [(10,0,0),(17,0,1),(22,0,2),(29,2,1)]: b.append(node('tap', x, y, z))
b += [r'\node[font=\fm] at (15,1.95) {U};', r'\node[font=\fm] at (22.15,1.15) {M};\draw[thin] (21.42,.42)--(21.85,.85);', r'\node[font=\fm] at (27,1.35) {M};\draw[thin] (27,.46)--(27,.95);']
for x, t in [(2,'(a) wire'),(8,'(b) clocked wire'),(14.5,'(c) inverter'),(20.5,'(d) orthogonal majority'),(27,'(e) diagonal majority')]: b.append(rf'\node[font=\fm] at ({x},-3.1) {{{t}}};')
b.append(r'\end{scope}'); write(1, b)

# ---- 2: geometry maps
b = [COL, r'\colorlet{catQ}{c4}\colorlet{catT}{c2!50}\colorlet{catB}{cO!75}\colorlet{catN}{gray!18}\newcommand{\row}[2]{\foreach \q [count=\i from 0] in {#2} \fill[cat\q] (\i+.04,#1+.04) rectangle (\i+.96,#1+.96);}']
W, H = .218, .27
for k, (n, t) in enumerate(NAMES):
    ox, oy = (k % 3) * 5.82, -(k // 3) * 4.15; P = {(p['x'], p['y']): p for p in points(n + '_e1')}
    b.append(rf'\begin{{scope}}[shift={{({ox:.2f},{oy:.2f})}},x={W}cm,y={H}cm]')
    for j in range(9):
        q = ''.join('Q' if ok(p, 'quaternary') else 'T' if ok(p, 'ternary') else 'B' if ok(p, 'binary') else 'N' for p in (P[50. + 5 * i, 14. + 2 * j] for i in range(21)))
        b.append(rf'\row{{{j}}}{{{",".join(q)}}}')
        m = 0 if n == 'majority-diagonal' else sum(50 + 5 * i - 2 * (14 + 2 * j) < 10 for i in range(21))
        if m: b.append(rf'\foreach \i in {{0,...,{m-1}}} \draw[black!70,line width=.5pt] (\i+.12,{j}.12)--(\i+.88,{j}.88);')
    b.append(r'\draw[qsel,line width=1pt] (2,0) rectangle (3,1);')
    b += [rf'\node[anchor=north,inner sep=2pt] at ({i+.5},0) {{{50+5*i}}};' for i in (0, 5, 10, 15, 20)] + [rf'\node[anchor=east,inner sep=2pt] at (0,{j+.5}) {{{14+2*j}}};' for j in (0, 2, 4, 6, 8)]
    b += [rf'\node[anchor=south,font=\fm] at (10.5,9) {{({"abcde"[k]}) {t}}};', r'\node[anchor=north,font=\fm] at (10.5,-1.0) {pitch $d$ (nm)};']
    if k % 3 == 0: b.append(r'\node[rotate=90,anchor=south,font=\fm] at (-1.75,4.5) {radius $r$ (nm)};')
    b.append(r'\end{scope}')
b.append(r'\begin{scope}[shift={(12.05,-4.15)}]')
for y, c, t in ((2.15, 'catQ', 'binary, ternary and quaternary'), (1.72, 'catT', 'binary and ternary only'), (1.29, 'catB', 'binary only'), (.86, 'catN', 'fail in all three')): b.append(rf'\fill[{c}] (0,{y}) rectangle +(.3,.27);\node[anchor=west,font=\fm] at (.38,{y+.13}) {{{t}}};')
b += [r'\fill[gray!18] (0,.43) rectangle +(.3,.27);\draw[black!70,line width=.5pt] (.05,.47)--(.25,.66);\node[anchor=west,font=\fm] at (.38,.56) {overlapping dot discs};', r'\draw[qsel,line width=1pt] (0,0) rectangle +(.3,.27);\node[anchor=west,font=\fm] at (.38,.13) {nominal geometry};', r'\end{scope}']; write(2, b)

# ---- axes helper
def axes(ox, w, h, title, xl, xt, first, yt=(0, 25, 50, 75, 100), yl='Passing layouts (\\%)', tag=''):
    o = [rf'\begin{{scope}}[shift={{({ox},0)}},x={w}cm,y={h}cm]'] + [rf'\draw[gray!30] (0,{v/100})--(1,{v/100});' for v in yt] + [r'\draw[gray!80] (0,0) rectangle (1,1);']
    o += [rf'\draw[gray!80] ({x},0)--++(0,-.05cm);\node[anchor=north,inner sep=3pt] at ({x},0) {{{l}}};' for x, l in xt] + [rf'\node[anchor=east,inner sep=2pt] at (0,{v/100}) {{{v}}};' for v in yt]
    o += [rf'\node[anchor=south,font=\fm] at (.5,1) {{{title}}};', rf'\node[anchor=north,font=\fm] at (.5,-.36cm) {{{xl}}};']
    if first: o.append(rf'\node[rotate=90,anchor=south,font=\fm] at (-.62cm,.5) {{{yl}}};')
    return o
def legend(items, y):
    o = []
    for x, n, t in items:
        c, l, m = STYLE[n]; o.append(rf'\draw[{c},{l},line width=.9pt] ({x},{y})--++(.62,0);' + (rf'\draw[{c}] plot[mark={m},mark size=1.7pt] coordinates {{({x+.31},{y})}};') + rf'\node[anchor=west,font=\fm] at ({x+.66},{y}) {{{t}}};')
    return o
MODS = [('binary', '(a) binary'), ('ternary', '(b) ternary'), ('quaternary', '(c) quaternary')]
# ---- 3: displacement
b = [COL]
for k, (m, t) in enumerate(MODS):
    b += axes(k * 5.55, 4.72, 3.1, t, r'coordinate standard deviation $\sigma$ (nm)', [(s / 3, f'{s:g}') for s in (0, .5, 1, 1.5, 2, 2.5, 3)], k == 0)
    for n, _ in NAMES:
        g = collections.defaultdict(list)
        for p in points(n + '_mc'): g[p['x']].append(ok(p, m))
        c, l, mk = STYLE[n]; b.append(rf'\draw[{c},{l},line width=.9pt] plot[mark={mk},mark size=1.7pt,mark options=solid] coordinates {{' + ' '.join(f'({s/3:.4f},{sum(v)/len(v):.4f})' for s, v in sorted(g.items())) + '};')
    b.append(r'\end{scope}')
LEG = [(.35, 'line', 'wire'), (2.3, 'line-clocked', 'clocked wire'), (5.3, 'inverter', 'inverter'), (7.75, 'majority', 'orthogonal majority'), (11.9, 'majority-diagonal', 'diagonal majority')]
b += legend(LEG, -1.2); write(3, b)
# ---- 4: deletion yields
STYLE4 = dict(STYLE); b = [COL]
for k, (m, t) in enumerate(MODS):
    b += axes(k * 5.55, 4.72, 3.1, t, r'removal probability $p$', [(p / .3, f'{p:g}') for p in (0, .05, .1, .15, .2, .25, .3)], k == 0, yl=r'Yield (\%)')
    for n, _ in NAMES[1:]:
        P = points(n + '_del'); N = round(math.log2(len(P))); a = collections.Counter(bin(int(p['x'])).count('1') for p in P if ok(p, m))
        c, l, mk = STYLE[n]; ps = [.01 * i for i in range(31)]
        if m == 'ternary': print(n, N, [a[i] for i in range(N + 1)])
        b.append(rf'\draw[{c},{l},line width=.9pt] plot[domain=0:.3,samples=31] ({{\x/.3}},{{' + '+'.join(f'{a[i]}*\\x^{i}*(1-\\x)^{N-i}' for i in range(N + 1) if a[i]) + '});')
        b.append(rf'\draw[{c}] plot[only marks,mark={mk},mark size=1.7pt] coordinates {{' + ' '.join(f'({p/.3:.4f},{sum(a[i]*p**i*(1-p)**(N-i) for i in range(N+1)):.5f})' for p in ((.05,.15,.25) if n!='majority' else (.1,.2,.3))) + '};')
    b.append(r'\end{scope}')
b += legend([(1.35, 'line-clocked', 'clocked wire'), (4.65, 'inverter', 'inverter'), (7.4, 'majority', 'orthogonal majority'), (11.7, 'majority-diagonal', 'diagonal majority')], -1.2); write(4, b)

# ---- 5: retimed layouts
b = [SITE, r'\begin{scope}[x=5.6mm,y=5.6mm]']
for x, y, v in [(-2,-2,'$Y$'),(-2,2,'$X$'),(2,-2,'$Z$')]: b.append(node('fixed', x, y, None, v))
b += [node('site', x, y, z) for x, y, z in [(-1,-1,0),(-1,1,0),(1,-1,0),(0,0,1)]] + [node('moved', x, x, 2) for x in (1, 2)] + [r'\node[font=\fm] at (0,-3.05) {(a) diagonal majority};']
def inv(oy, z, moved, t):
    pos = {(-2,0):0,(-2,1):1,(-2,-1):1,(-1,1):1,(-1,-1):1,(0,1):1,(0,-1):1,(1,0):1,(2,0):1}; pos.update(z)
    o = [rf'\begin{{scope}}[shift={{(7.5,{oy})}}]', node('fixed', -3, 0, None, 'In')] + [node('moved' if p in moved else 'site', *p, v) for p, v in pos.items()]
    return o + [rf'\node[font=\fm] at (-.5,-1.85) {{{t}}};', r'\end{scope}']
e = {(-2,1):0,(-2,-1):0,(1,0):2,(2,0):2}; b += inv(2.1, e, e, '(b) inverter 000111122')
e = {(-1,1):2,(-1,-1):2,(0,1):2,(0,-1):2,(1,0):2,(2,0):2}; b += inv(-1.9, e, e, '(c) inverter 011222222')
b.append(r'\end{scope}'); write(5, b)

# ---- 6: ICHA and exact yields on the same layouts
Y = collections.defaultdict(lambda: [None] * 6); SIG = [.5, 1, 1.5, 2, 2.5, 3]
cnt = collections.Counter(); seen = collections.Counter()
for r in csv.DictReader(open(S + '/clock-zones-exact/displacement.tsv'), delimiter='\t'):
    k = (r['layout'], float(r['sigma_nm'])); cnt[k + ('exact',)] += int(r['exact'])
    if r['ICHA'] != '': cnt[k + ('ICHA',)] += int(r['ICHA']); seen[k] += 1
def curve(name, how, c, l, mk, fill=True):
    pts = [((s - .5) / 2.5, cnt[name, s, how] / 100) for s in SIG if how == 'exact' or seen[name, s] == 100]
    print(name, how, [round(100 * y) for _, y in pts])
    return rf'\draw[{c},{l},line width=.9pt] plot[mark={mk},mark size=1.8pt,mark options={{solid{"" if fill else ",fill=white"}}}] coordinates {{' + ' '.join(f'({x:.4f},{y:.4f})' for x, y in pts) + '};' if pts else ''
b = [COL]; XT = [((s - .5) / 2.5, f'{s:g}') for s in SIG]; XL = r'coordinate standard deviation $\sigma$ (nm)'
b += axes(0, 6.6, 4.0, '(a) diagonal majority', XL, XT, True)
for n, c, mk in (('Diagonal, output arm', 'c4', '*'), ('Diagonal, output cell', 'cO', 'square*')): b += [curve(n, 'ICHA', c, 'solid', mk), curve(n, 'exact', c, 'densely dashed', mk, False)]
b += [r'\node[c4,anchor=west,font=\fm] at (.63,.72) {output arm};', r'\node[cO,anchor=west,font=\fm] at (.16,.2) {output cell};', r'\end{scope}']
b += axes(8.1, 6.6, 4.0, '(b) inverter', XL, XT, False)
for n, c, mk in (('Inverter, entrances and output', 'cP', 'triangle*'), ('Inverter, after the entrances', 'cG', 'diamond*')): b += [curve(n, 'ICHA', c, 'solid', mk), curve(n, 'exact', c, 'densely dashed', mk, False)]
b += [r'\node[cP,anchor=west,font=\fm] at (.03,.07) {000111122};', r'\node[cG,anchor=west,font=\fm] at (.62,.7) {011222222};', r'\end{scope}']
b += [r'\draw[black!75,line width=.9pt] (3.6,-1.2)--++(.62,0);\draw[black!75] plot[mark=*,mark size=1.8pt] coordinates {(3.91,-1.2)};\node[anchor=west,font=\fm] at (4.26,-1.2) {ICHA, four update schemes};', r'\draw[black!75,densely dashed,line width=.9pt] (8.9,-1.2)--++(.62,0);\draw[black!75] plot[mark=*,mark size=1.8pt,mark options={fill=white}] coordinates {(9.21,-1.2)};\node[anchor=west,font=\fm] at (9.56,-1.2) {exact ground state};']
write(6, b)
