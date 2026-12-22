#!/usr/bin/env python3
"""Writes supplement.tex (Supplementary Material of Paper 3) from the archived result tables."""
import csv, os, re
from supplement_tables import *
H = os.path.dirname(os.path.abspath(__file__)); E = f'{H}/../paper3-exact'; C = f'{H}/../paper3-controls'
tsv = lambda p: list(csv.DictReader(open(p), delimiter='\t'))
out = []; w = out.append
def table(cap, cols, head, rows, long=False, size='small'):
    w(r'\begin{table}[htb!]\centering\caption{' + cap + r'}\vspace{4pt}\%s\setlength{\tabcolsep}{4.5pt}' % size)
    w(r'\begin{tabular}{@{}' + cols + r'@{}}\toprule'); w(head + r'\\ \midrule')
    for r in rows: w(r if isinstance(r, str) else ' & '.join(map(str, r)) + r'\\')
    w(r'\bottomrule\end{tabular}\end{table}')
st = lambda s: r'\st{%s}' % s
def wrongs(s, k):  # inputs>output list
    x = s.split()
    return ', '.join('$' + st(a.split('>')[0]) + r'\!\to\!' + st(a.split('>')[1]) + '$' for a in x) if x and len(x) <= k else ('--' if not x else f'{len(x)} rows, see the archive')
w(r'''\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}\usepackage[margin=2.2cm]{geometry}\usepackage{stix}\usepackage{booktabs,amsmath,xurl,microtype}
\usepackage[labelfont=bf,font=small]{caption}\usepackage[hidelinks]{hyperref}
\newcommand{\st}[1]{\mathsf{#1}}\renewcommand{\thetable}{S\arabic{table}}\renewcommand{\thesection}{S\arabic{section}}
\setlength{\parindent}{0pt}\setlength{\parskip}{5pt}\renewcommand{\topfraction}{.95}\renewcommand{\textfraction}{.03}\setcounter{totalnumber}{5}
\raggedbottom
\makeatletter\setlength{\@fptop}{0pt}\makeatother
\begin{document}
{\Large\bfseries Supplementary Material\par}\vspace{3pt}
{\large Clock-zone assignment and defect sensitivity of binary, ternary and quaternary logic in eight-dot quantum-dot cellular automata\par}\vspace{4pt}
Miha Jane\v{z}, Miha Krajnc, Miha Mraz, Iztok Lebar Bajec\\
University of Ljubljana, Faculty of Computer and Information Science, Ve\v{c}na pot 113, 1000 Ljubljana, Slovenia

\section{Run files}
All paths are relative to the folder \path{robustness-studies} of the QCAForge repository. $(N,k)$ gives the clock samples per period and the steps per sample. Truth tables list the majority inputs in the order $(Y,X,Z)$.
\begin{itemize}\setlength{\itemsep}{1pt}
\item \path{results/frida-2026-12-zones/05-*}: reference protocol, $(20,1)$ without hold latching, stored update order (QCASim~1.6.0). Source of Figs.~2--4 and of the reference columns.
\item \path{results/frida-2026-12-zones/04-*}: refined protocol, $(20,8)$ with hold latching, four update schemes (QCASim~1.6.0). The designs and sweep definitions are in \path{frida-2026-12-zones}. The two searches at $(80,1)$ and the searches in the bistable and coherence-vector models are part of this campaign.
\item \path{results/frida-1.4.0}: archived ternary sweeps in eight update orders and the fine geometry grid (QCASim~1.4.0).
\item \path{paper3-clockzones}: padded searches (\path{retime}), runs at $(80,1)$, $(160,1)$ and $(20,8)$, other models and mixing weights (QCASim~1.5.0 and~1.6.0).
\item \path{paper3-controls}: two-gate circuits, nominal controls, padded $(80,1)$ checks and mixing checks (QCASim~1.6.0), with the design and truth table of every run.
\item \path{paper3-exact}: scripts and results of the exact calculations.
\item \path{paper3-inverter}: designs and ICHA sweeps of inverter assignment 011222222 (QCASim~1.6.0).
\item \path{paper3-supplement}: scripts that write the figures and these tables.
\end{itemize}''')
SIG = (.5, 1, 1.5, 2, 2.5, 3)
w(r'\section{Defect sweeps}')
rows = []
for name, ref, new in (('Inverter', 'inverter', 'inverter-rt2'), ('Diagonal gate', 'majority-diagonal', 'majority-diagonal-rt2')):
    A = {(p['x'], p['y']): p for p in load(f'{R5}/p3ref_{ref}_mc')}; B = {(p['x'], p['y']): p for p in load(f'{R4}/p3z_{new}_mc')}
    for m in MODS:
        a = {(s, q): ok(A[s, q], m) for s in SIG for q in range(10)}; b = {(s, q): ok(B[s, q], m) for s in SIG for q in range(10)}
        rows.append([name if m == 'binary' else '', m[0].upper()] + [f'{sum(a[s,q] for q in range(10))}, {sum(b[s,q] for q in range(10))}' for s in SIG] + [sum(a[k] and not b[k] for k in a), sum(b[k] and not a[k] for k in a)])
table(r'Ten-seed pilot (seeds 0--9) in stored update order. Each pair gives the layouts out of ten that pass with the original assignment in the reference protocol and with the retimed assignment (000111122 for the inverter and 000122 for the diagonal gate) in the refined protocol. The last two columns count the seed--level pairs that change from pass to fail and from fail to pass.', 'llcccccccc', r'Layout & Test & \multicolumn{6}{c}{$\sigma$ (nm)} & Lost & Gained\\ & & ' + ' & '.join(f'{s:g}' for s in SIG) + ' & &', rows)
rows = []; T = collections.Counter(); SW = {'e1': 'geometry', 'e2': 'single cell', 'e3': 'permittivity', 'mc': 'displacement', 'del': 'deletion'}
for name, n in LAY:
    first = True
    for sw in SW:
        if not os.path.exists(f'{R4}/p3z_{n}_{sw}/run.json'): continue
        P = [p for p in load(f'{R4}/p3z_{n}_{sw}') if not p.get('invalid')]
        c = [len(P), sum(map(f0, P)), sum(map(fa, P)), sum(f0(p) and fa(p) for p in P), sum(map(robust, P)), sum(robust(p) and (f0(p) or fa(p)) for p in P)]
        rows.append([name if first else '', SW[sw]] + c); T.update(dict(enumerate(c))); first = False
rows += [r'\midrule', ['Total', ''] + [T[i] for i in range(6)]]
table(r'Convergence audit of the refined component sweeps of campaign~04. A flag means that at least one sample or sub-step reached the iteration limit. The column Other flag refers to the reverse, shuffled and simultaneous updates. Passes are correct in Q under all four schemes.', 'llrrrrrr', r'Layout & Sweep & Evaluated & Stored flag & Other flag & Both & Passes & Flagged passes', rows, size='footnotesize')
rows = []
for name, n in LAY:
    q = [p for p in load(f'{R4}/p3z_{n}_e1') if not p.get('invalid') and robust(p) and (f0(p) or fa(p))]
    for i, p in enumerate(q): rows.append([name if i == 0 else '', f"{p['x']:g}", f"{p['y']:g}"] + [(p['unconverged_samples'] or 0)] + [c['unconverged'] for c in checks(p)])
table(r'Geometries that pass in all four schemes with at least one convergence flag, and the number of unconverged samples in each scheme.', 'lrrrrrr', r'Layout & $d$ (nm) & $r$ (nm) & Stored & Reverse & Shuffled & Simultaneous', rows)
w(r'\section{Two-gate circuit}')
w(r'The first orthogonal gate receives $(Y,\st{A},\st{B})$ from the left, above and below. A horizontal route of $h$ links connects its centre at $x=-hd$ to the centre of the second gate at the origin, which receives $X$ from above and $Z$ from below. All inputs are two links from the respective centre. Clock zones: input arms of the first gate~0; its centre~1; the first two route cells~2; the other route cells and the vertical arms of the second gate~3; the second centre~0; the two output cells~1. Each of the 27 triples is applied for two periods and the second is scored against the ternary median. The first gate returned $Y$ on every row.')
table('Two-gate circuit: correct ternary outputs out of 27 and the wrong rows $(Y,X,Z)$ with the physical output. All samples converged.' , r'rlccrp{9.6cm}', r'Links & Order & $(N,k)$ & Latching & Correct & Wrong rows', [[r['links'], r['order'], f"({r['samples']},{r['substeps']})", 'yes' if r['latched'] == '1' else 'no', r['correct_of_27'], wrongs(r['wrong(YXZ>out)'], 12)] for r in tsv(f'{C}/cascade.tsv')])
assert all(r['unconverged_samples'] == '0' for r in tsv(f'{C}/cascade.tsv'))
w(r'\section{Nominal controls}')
V = {'first-fastest': r'$Y$ fastest', 'last-fastest': r'$Z$ fastest', 'descending': 'descending'}
table(r'Original diagonal gate and inverter at nominal geometry with different input sequences and numerical settings (QCASim~1.6.0). The wrong rows of the gate are in the archive.', 'lllccrrl', r'Layout & Inputs & Order & $(N,k)$ & Latching & Correct & Unconverged & Wrong rows', [[{'majority-diagonal': 'Diagonal gate', 'inverter': 'Inverter'}[r['layout']], V[r['vectors']] if r['layout'] != 'inverter' or r['vectors'] == 'descending' else 'ascending', r['order'], f"({r['samples']},{r['substeps']})", 'yes' if r['latched'] == '1' else 'no', f"{r['correct']}/{r['rows']}", r['unconverged_samples'], wrongs(r['wrong(inputs>out)'] or '', 4) if r['layout'] == 'inverter' else ''] for r in tsv(f'{C}/nominal.tsv') if not (r['layout'] == 'inverter' and r['vectors'] == 'last-fastest')], size='footnotesize')
w(r'With a mixing weight of 0.1 and a limit of 5000 iterations, the simultaneous scheme at $(160,1)$ gives ' + ' and '.join(f"{r['correct']} correct rows with {r['unconverged_samples']} unconverged samples and at most {r['largest_iteration_count']} iterations for assignment {r['zones']}" for r in tsv(f'{C}/mixing.tsv')) + '.')
Z = collections.OrderedDict()
for r in tsv(f'{C}/n80.tsv'): Z.setdefault(r['zones'], {})[r['order']] = r['correct'] + ('' if r['unconverged_samples'] == '0' else f" ({r['unconverged_samples']})")
table(r'Diagonal gate at $(80,1)$ with hold latching and two padding periods after the last input vector: correct rows out of 64, with the number of unconverged samples in parentheses. Zones follow the column order of Table~9 of the article.', 'lrrrr', 'Zones & Stored & Reverse & Shuffled & Simultaneous', [[z] + [Z[z][o] for o in ('stored', 'reverse', 'shuffled', 'simultaneous')] for z in Z])
w(r'\section{Exact ground states}')
w(r'''The calculation is defined in Section~3.5 of the article. In the tables, ``neutral'' and ``held'' refer to the treatment of cells released before the switching zone. For the diagonal gate we repeated the nominal calculation with all 64 two-electron configurations per cell instead of the four states. It gives the same correct rows and the same margins for released cells that keep their states.''')
nom = tsv(f'{E}/nominal.tsv'); summ = tsv(f'{E}/summary.tsv')
table(r'Nominal geometry: correct rows and smallest energy margin for both treatments of released cells.', 'lrrrr', r'Layout & \multicolumn{2}{c}{Neutral} & \multicolumn{2}{c}{Held}\\ & Rows & Margin ($\mu$eV) & Rows & Margin ($\mu$eV)', [[r['layout'], f"{r['correct_rows']}/{r['rows']}", r['smallest_margin_ueV'], f"{r['correct_rows_released_held']}/{r['rows']}", r['smallest_margin_released_held_ueV']] for r in nom])
S_ = {}
for r in summ: S_.setdefault(r['layout'], {})[r['test']] = r
table(r'Passing layouts out of 100 at each displacement level (seeds 0--99): exact calculation with neutral released cells, exact calculation with held released cells, ICHA under all four schemes. The last column gives the number of layouts with the same verdict in ICHA and in the exact calculation with neutral released cells.', 'lccccccr', r'Layout & \multicolumn{6}{c}{$\sigma$ (nm)} & Same\\ & ' + ' & '.join(f'{s:g}' for s in SIG) + ' & verdict', [[n] + [', '.join((d[f'sigma={float(s)}']['exact'], d[f'sigma={float(s)}']['exact_released_held'], d[f'sigma={float(s)}']['ICHA'] or '--')) for s in SIG] + [(lambda q: f"{sum(int(x.split('/')[0]) for x in q)}/{sum(int(x.split('/')[1]) for x in q)}" if q else '--')([d[f'sigma={float(s)}']['same_verdict'] for s in SIG if d[f'sigma={float(s)}']['same_verdict']])] for n, d in S_.items()], size='footnotesize')
geo = tsv(f'{E}/geometry.tsv'); rows = []
for n in S_:
    q = [r for r in geo if r['layout'] == n]; e = [r for r in q if r['exact'] == '1']; m = [float(r['smallest_margin_ueV']) for r in e]; has = any(r['ICHA'] != '' for r in q)
    rows.append([n, len(q), len(e), sum(x >= 1 for x in m), sum(x >= 5 for x in m), f'{max(m):.2f}', sum(r['ICHA'] == '1' for r in q) if has else '--', sum(r['ICHA'] == '1' and r['exact'] == '0' for r in q) if has else '--'])
table(r'Geometry grid: geometries that pass the exact calculation, those among them with a margin of at least 1 and 5\,$\mu$eV, the largest margin, the passes in ICHA under all four schemes, and the ICHA passes that fail the exact calculation.', 'lrrrrrrr', r'Layout & Points & Exact & $\ge1\,\mu$eV & $\ge5\,\mu$eV & Max. ($\mu$eV) & ICHA & ICHA only', rows, size='footnotesize')
R = [r for r in tsv(f'{E}/assignments.tsv') if r['gate'] == 'inverter']; g = lambda f: ', '.join(r['zones'] for r in R if f(r))
w(r'\paragraph{Inverter assignments.} Zones are listed in the order $(-2,0)$, $(-2,1)$, $(-2,-1)$, $(-1,-1)$, $(-1,1)$, $(0,-1)$, $(0,1)$, $(1,0)$, $(2,0)$. The 17 assignments that pass in ICHA under all four schemes and fail the exact calculation are ' + g(lambda r: r['ICHA'] == 'pass' and r['correct_rows'] != '4') + r'. The six that pass only the exact calculation are ' + g(lambda r: r['ICHA'] == 'fail' and r['correct_rows'] == '4') + r'. The file \path{paper3-exact/assignments.tsv} lists the correct rows, the margin and the verdicts of all models for the 39 gate and 192 inverter assignments.')
f = lambda s: '(' + ', '.join(f'{float(x):.2f}'.replace('-0.00', '0.00').replace('-', '$-$') for x in s.split(',')) + ')'
rows = []; last = None
for r in tsv(f'{E}/tunnelling.tsv'):
    k = (r['group'], r['input'])
    if last and k != last: rows.append(r'\midrule')
    rows.append([({'gate': 'M, output arm', 'junction': 'junction'}[k[0]] + f' ($\\st{{{k[1]}}}$)') if k != last else '', r['tunnelling_meV'], f"{float(r['gap_ueV']):.1f}", f(r['cell1']), f(r['cell2']), f(r['cell3'])]); last = k
table(r'Exact ground state of three coupled cells at finite tunnelling energy $t$: gap to the first excited state and polarization $(P_1,P_2)$ of each cell. The states are $\st{A}=(-1,0)$, $\st{B}=(1,0)$, $\st{C}=(0,1)$ and $\st{D}=(0,-1)$. The basis is restricted to states that are symmetric under exchange of the two electrons of a cell. The first group contains the central cell and both output-arm cells of the original diagonal gate for the input $(Y,X,Z)=\st{BCA}$; $\st{BAD}$ is its mirror image with $\st{C}$ and $\st{D}$ exchanged. The second contains the wire end and both branch entrances of the inverter for input $\st{A}$.', 'lrrccc', r'Group & $t$ (meV) & Gap ($\mu$eV) & Cell 1 & Cell 2 & Cell 3', rows, size='footnotesize')
w(r'\end{document}')
open(f'{H}/supplement.tex', 'w').write('\n'.join(out) + '\n')
