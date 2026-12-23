#!/usr/bin/env python3
"""Writes supplement.tex (Supplementary Material) from the archived result tables."""
import csv, os
from supplement_tables import *
H = os.path.dirname(os.path.abspath(__file__)); E = f'{H}/../clock-zones-exact'; C = f'{H}/../clock-zones-controls'
tsv = lambda p: list(csv.DictReader(open(p), delimiter='\t'))
out = []; w = out.append
SIG = (.5, 1, 1.5, 2, 2.5, 3); SP = r'\addlinespace[3pt]'
st = lambda s: r'\st{%s}' % s
arrow = lambda a: '$' + st(a.split('>')[0]) + r'\!\to\!' + st(a.split('>')[1]) + '$'


def table(label, cap, cols, head, rows, size='small', sep=5):
    w(r'\begin{table}[H]\centering\caption{' + cap + r'}\label{' + label + r'}\vspace{3pt}\%s\setlength{\tabcolsep}{%gpt}' % (size, sep))
    w(r'\begin{tabular}{@{}' + cols + r'@{}}\toprule'); w(head + r'\\ \midrule')
    for r in rows: w(r if isinstance(r, str) else ' & '.join(map(str, r)) + r'\\')
    w(r'\bottomrule\end{tabular}\end{table}')


# name in the result files: (group, clock zones, description, cells moved)
LAYOUT = {
    'Wire': ('', '0000', 'Wire', '--'), 'Clocked wire': ('', '1234', 'Clocked wire', '--'), 'Orthogonal majority': ('', '00012', 'Orthogonal gate', '--'),
    'Diagonal, original': ('Diagonal gate', '000111', 'original', '--'), 'Diagonal, output cell': ('Diagonal gate', '000112', 'output cell delayed', '1'),
    'Diagonal, output arm': ('Diagonal gate', '000122', 'output arm delayed', '2'), 'Diagonal, 000123': ('Diagonal gate', '000123', 'output arm delayed, output cell delayed twice', '2'),
    'Inverter, original': ('Inverter', '011111111', 'original', '--'), 'Inverter, branch entrances': ('Inverter', '000111111', 'branch entrances advanced', '2'),
    'Inverter, entrances and output': ('Inverter', '000111122', 'entrances advanced, junction and output delayed', '4'),
    'Inverter, after the entrances': ('Inverter', '011222222', 'all cells after the entrances delayed', '6'),
    'Inverter, output later': ('Inverter', '011222223', 'as above, output cell delayed twice', '6')}


def grouped(items, ncol, cells):
    """Table rows with a heading per component; `cells(name)` returns one or more lists of cells."""
    rows, last = [], ''
    for n in items:
        g, z, d, _ = LAYOUT[n]
        if g != last: rows.append(SP + r'\multicolumn{%d}{@{}l}{\emph{%s}}\\' % (ncol, g)); last = g
        c_ = cells(n)
        if len(c_) > 1 and rows and not rows[-1:][0].__class__ is str: rows.append(r'\addlinespace[1.2pt]')
        for i, c in enumerate(c_): rows.append([(d if not g else r'\quad ' + z) if i == 0 else ''] + c)
    return rows


w(r'''\documentclass[11pt,a4paper]{article}
\usepackage[T1]{fontenc}\usepackage[margin=2.3cm]{geometry}\usepackage{stix}\usepackage{booktabs,titlesec,amsmath,array,float,microtype}
\usepackage[hyphens]{xurl}\usepackage[labelfont=bf,font=small,justification=justified,singlelinecheck=false]{caption}
\usepackage{fancyhdr,lastpage}\usepackage[hidelinks,pdftitle={Supplementary Material},pdfauthor={M. Janez, M. Krajnc, M. Mraz, I. Lebar Bajec}]{hyperref}
\newcommand{\st}[1]{\mathsf{#1}}\renewcommand{\thetable}{S\arabic{table}}\renewcommand{\thesection}{S\arabic{section}}
\setlength{\parindent}{0pt}\setlength{\parskip}{6pt}\setlength{\headheight}{14pt}\raggedbottom
\titlespacing*{\section}{0pt}{12pt}{3pt}
\pagestyle{fancy}\fancyhf{}\renewcommand{\headrulewidth}{.3pt}
\fancyhead[L]{\small Supplementary Material}\fancyhead[R]{\small Clock zones and defect sensitivity of eight-dot QCA}\fancyfoot[C]{\small\thepage\ of \pageref{LastPage}}
\begin{document}
\thispagestyle{plain}
{\LARGE\bfseries Supplementary Material\par}\vspace{6pt}
{\large\bfseries Clock-zone assignment and defect sensitivity of binary, ternary and quaternary logic in eight-dot quantum-dot cellular automata\par}\vspace{6pt}
Miha Jane\v{z}, Miha Krajnc, Miha Mraz, Iztok Lebar Bajec\\
{\small University of Ljubljana, Faculty of Computer and Information Science, Ve\v{c}na pot 113, 1000 Ljubljana, Slovenia}

\section{Overview and notation}
This document gives the detailed results behind the summary statements of the article.
\begin{center}\small\begin{tabular}{@{}lll@{}}\toprule
Section & Content & Supports\\ \midrule
\ref{s:pilot} & Ten-seed displacement pilot & Section 5.4\\
\ref{s:audit} & Convergence audit of the refined sweeps & Section 5.4\\
\ref{s:cascade} & Two-gate circuit & Section 4.2, Table 3\\
\ref{s:nominal} & Checks at nominal geometry & Sections 5.1--5.3 and 5.5\\
\ref{s:exact} & Exact ground states & Section 5.5, Table 12\\
\ref{s:data} & Location of the data and scripts & Data availability\\ \bottomrule\end{tabular}\end{center}
The terms are those of the article.
\begin{itemize}\setlength{\itemsep}{0pt}\setlength{\parskip}{2pt}\setlength{\topsep}{2pt}
\item $\st{A}$, $\st{B}$, $\st{C}$ and $\st{D}$ are the four cell states. B, T and Q are the binary, ternary and quaternary tests. Majority inputs are listed in the order $(Y,X,Z)$.
\item $(N,k)$ gives the clock samples per period and the steps per sample. The \emph{reference protocol} uses $(20,1)$ without hold latching and the stored update order. The \emph{refined protocol} uses $(20,8)$ with hold latching and all four update schemes: stored, reverse, shuffled and simultaneous.
\item A \emph{convergence flag} marks a run in which at least one sample or step reached the iteration limit.
\item $\sigma$ is the standard deviation of the displacement in each coordinate, $d$ the cell pitch and $r$ the dot placement radius. The nominal geometry is $d=60$\,nm and $r=14$\,nm.
\end{itemize}
Table~\ref{t:layouts} lists the layouts. A layout is named by the clock zones of its cells, one digit per cell. The cells are ordered as follows, with coordinates in units of $d$.
\begin{itemize}\setlength{\itemsep}{0pt}\setlength{\parskip}{2pt}\setlength{\topsep}{2pt}
\item Wires: from the input to the output.
\item Orthogonal gate: three input arms, centre, output.
\item Diagonal gate: input arms $(-1,-1)$, $(-1,1)$, $(1,-1)$, centre $(0,0)$, output arm $(1,1)$, output cell $(2,2)$.
\item Inverter: wire end $(-2,0)$, branch entrances $(-2,1)$, $(-2,-1)$, branch cells $(-1,-1)$, $(-1,1)$, $(0,-1)$, $(0,1)$, junction $(1,0)$, output cell $(2,0)$.
\end{itemize}''')
rows = []; last = ''
for n, (g, z, d, moved) in LAYOUT.items():
    if g != last: rows.append(SP); last = g; first = True
    rows.append([(g if first else '') if g else d, z, d if g else 'original', moved]); first = False
table('t:layouts', 'Layouts and clock-zone assignments. The last column gives the number of cells moved from their original zone.', 'lllc', 'Component & Clock zones & Assignment & Moved', rows)

w(r'\section{Ten-seed displacement pilot}\label{s:pilot}')
w(r'''Table~\ref{t:pilot} compares two cases on the same ten displaced layouts (seeds 0--9) in stored update order: the original assignment in the reference protocol, and the retimed assignment (000111122 for the inverter, 000122 for the diagonal gate) in the refined protocol. \emph{Lost} and \emph{Gained} count the changes from pass to fail and from fail to pass among the 60 combinations of seed and $\sigma$.''')
rows = []
for name, ref, new in (('Inverter', 'inverter', 'inverter-rt2'), ('Diagonal gate', 'majority-diagonal', 'majority-diagonal-rt2')):
    A = {(p['x'], p['y']): p for p in load(f'{R5}/p3ref_{ref}_mc')}; B = {(p['x'], p['y']): p for p in load(f'{R4}/p3z_{new}_mc')}
    rows.append((SP if rows else '') + r'\multicolumn{10}{@{}l}{\emph{%s}}\\' % name)
    for m in MODS:
        a = {(s, q): ok(A[s, q], m) for s in SIG for q in range(10)}; b = {(s, q): ok(B[s, q], m) for s in SIG for q in range(10)}
        rows.append([r'\quad ' + m[0].upper(), 'original'] + [sum(a[s, q] for q in range(10)) for s in SIG] + ['', ''])
        rows.append(['', 'retimed'] + [sum(b[s, q] for q in range(10)) for s in SIG] + [sum(a[k] and not b[k] for k in a), sum(b[k] and not a[k] for k in a)])
SIGHEAD = ' & '.join(f'{s:g}' for s in SIG)
table('t:pilot', 'Passing layouts out of ten in the pilot.', 'llrrrrrrrr', r'Test & Case & \multicolumn{6}{c}{$\sigma$ (nm)} & Lost & Gained\\ \cmidrule(lr){3-8} & & ' + SIGHEAD + ' & &', rows)

w(r'\section{Convergence audit of the refined sweeps}\label{s:audit}')
w(r'''Table~\ref{t:audit} counts the convergence flags in all component sweeps of the refined protocol. \emph{Flag, stored} refers to the stored order and \emph{Flag, other} to at least one of the other three schemes. \emph{Both} is their overlap, so that $39+586-36=589$ points have a flag. A point passes if its complete quaternary table is correct in all four schemes. Table~\ref{t:flagged} lists the geometries that pass with a flag.''')
rows = []; T = collections.Counter(); SW = {'e1': 'geometry', 'e2': 'single cell', 'e3': 'permittivity', 'mc': 'displacement', 'del': 'deletion'}
def cells(n):
    k = dict(LAY)[n]; r = []
    for sw in SW:
        if not os.path.exists(f'{R4}/p3z_{k}_{sw}/run.json'): continue
        P = [p for p in load(f'{R4}/p3z_{k}_{sw}') if not p.get('invalid')]
        c = [len(P), sum(map(f0, P)), sum(map(fa, P)), sum(f0(p) and fa(p) for p in P), sum(map(robust, P)), sum(robust(p) and (f0(p) or fa(p)) for p in P)]
        r.append([SW[sw]] + c); T.update(dict(enumerate(c)))
    return r
ORDER_ = [n for n in LAYOUT if n in dict(LAY)]
rows = grouped(ORDER_, 8, cells)
rows += [r'\midrule', ['Total', ''] + [T[i] for i in range(6)]]
assert [T[i] for i in range(6)] == [8452, 39, 586, 36, 2855, 89]
table('t:audit', 'Evaluated points, convergence flags and passes in the refined sweeps.', 'llrrrrrr', r'Layout & Sweep & Points & \multicolumn{3}{c}{Flag} & \multicolumn{2}{c}{Passes}\\ \cmidrule(lr){4-6}\cmidrule(l){7-8} & & & Stored & Other & Both & All & With flag', rows, 'footnotesize')
def cells(n):
    q = [p for p in load(f'{R4}/p3z_{dict(LAY)[n]}_e1') if not p.get('invalid') and robust(p) and (f0(p) or fa(p))]
    return [[f"{p['x']:g}", f"{p['y']:g}", p['unconverged_samples'] or 0] + [c['unconverged'] for c in checks(p)] for p in q]
flagged = [n for n in ORDER_ if cells(n)]
table('t:flagged', 'Geometries that pass in all four schemes with at least one convergence flag. The last four columns give the number of unconverged samples.', 'lrrrrrr', r'Layout & $d$ (nm) & $r$ (nm) & Stored & Reverse & Shuffled & Simultaneous', grouped(flagged, 7, cells))

w(r'\section{Two-gate circuit}\label{s:cascade}')
w(r'''Two orthogonal gates lie on a horizontal axis at the nominal pitch, their centres $h$ links apart. The first gate receives $Y$ from the left and the constants $\st{A}$ and $\st{B}$ from above and below. A straight route takes its output to the second gate, which receives $X$ from above and $Z$ from below. Every input is two links from the centre of its gate. The clock zones are:
\begin{center}\small\begin{tabular}{@{}lc@{}}\toprule Cells & Zone\\ \midrule Input arms of the first gate & 0\\ Centre of the first gate & 1\\ First two cells of the route & 2\\ Other cells of the route, vertical arms of the second gate & 3\\ Centre of the second gate & 0\\ Two output cells & 1\\ \bottomrule\end{tabular}\end{center}
Each of the 27 triples of $\{\st{A},\st{B},\st{C}\}$ is applied for two periods, and the second period is compared with the ternary median. Table~\ref{t:cascade} lists every wrong row as inputs $\to$ physical output. For $h=5$ in stored order these are the four rows predicted from the odd number of links.''')
R = tsv(f'{C}/cascade.tsv'); assert all(r['unconverged_samples'] == '0' for r in R)
rows = []; last = None
for r in R:
    k = (r['links'], r['substeps'])
    if last and k != last: rows.append(SP)
    p = 'refined, $(20,4)$' if r['latched'] == '1' else 'reference'
    rows.append([r['links'] if k != last else '', ('latched, $(20,4)$' if r['latched'] == '1' else 'reference') if k != last else '', r['order'], r['correct_of_27'], ', '.join(map(arrow, r['wrong(YXZ>out)'].split())) or 'none']); last = k
table('t:cascade', 'Correct ternary outputs of the two-gate circuit out of 27, and all wrong rows. All samples converged.', r'clcr>{\raggedright\arraybackslash}p{9.9cm}', r'$h$ & Protocol & Order & Correct & Wrong rows $(Y,X,Z)\to$ output', rows)

w(r'\section{Checks at nominal geometry}\label{s:nominal}')
N = tsv(f'{C}/nominal.tsv')
inv = lambda k, l: {' '.join(sorted(r['wrong(inputs>out)'].split())) for r in N if r['layout'] == 'inverter' and r['substeps'] == k and int(r['correct']) < 4}
assert inv('1', 0) == {'A>A B>B'} and inv('4', 0) == {'A>C B>C'}
w(r'''\paragraph{Input sequence and numerical settings.} Table~\ref{t:nominal} tests the five original layouts with different orders of the input vectors. In the ascending sequence of a gate either $Y$ or $Z$ changes fastest. The descending sequence starts with $\st{DDD}$. The scores of a layout do not depend on the sequence. The inverter inverts $\st{C}$ and $\st{D}$ correctly in every run. Its two errors are $\st{A}\to\st{A}$ and $\st{B}\to\st{B}$ with one step per sample, and $\st{A}\to\st{C}$ and $\st{B}\to\st{C}$ with four.''')
V = [('first-fastest', '20', '1', '0'), ('last-fastest', '20', '1', '0'), ('descending', '20', '1', '0'), ('first-fastest', '20', '4', '1'), ('first-fastest', '20', '4', '0'), ('first-fastest', '20', '1', '1')]
rows = []
for n, t in (('line', 'Wire'), ('line-clocked', 'Clocked wire'), ('majority', 'Orthogonal gate'), ('majority-diagonal', 'Diagonal gate'), ('inverter', 'Inverter')):
    first = True
    if rows: rows.append(SP)
    for v, a, k, l in V:
        q = {r['order']: r for r in N if (r['layout'], r['vectors'], r['samples'], r['substeps'], r['latched']) == (n, v, a, k, l)}
        if not q: continue
        g = n.startswith('maj'); name = {'first-fastest': 'ascending' + (', $Y$ fastest' if g else ''), 'last-fastest': 'ascending, $Z$ fastest', 'descending': 'descending'}[v]
        rows.append([t if first else '', name, f'$({a},{k})$', 'yes' if l == '1' else 'no', next(iter(q.values()))['rows']] + [(q[o]['correct'] + (f" ({q[o]['unconverged_samples']})" if q[o]['unconverged_samples'] != '0' else '')) if o in q else '--' for o in ('stored', 'reverse', 'simultaneous')]); first = False
table('t:nominal', 'Correct quaternary rows of the original layouts. Numbers in parentheses give unconverged samples. A dash marks a combination that was not run.', 'lllcrrrr', r'Layout & Input sequence & $(N,k)$ & Latched & Rows & Stored & Reverse & Simult.', rows)
w(r'''\paragraph{Clock-zone assignments at a second time resolution.} Table~\ref{t:n80} repeats six assignments of the diagonal gate at $(80,1)$ with hold latching. Two additional clock periods after the last input vector make its response available also for outputs in zone~3. All assignments except 000112 give the complete table in every scheme.''')
Z = collections.OrderedDict()
for r in tsv(f'{C}/n80.tsv'): Z.setdefault(r['zones'], {})[r['order']] = r['correct'] + ('' if r['unconverged_samples'] == '0' else f" ({r['unconverged_samples']})")
table('t:n80', 'Correct rows out of 64 for the diagonal gate at $(80,1)$. Numbers in parentheses give unconverged samples.', 'lrrrr', 'Clock zones & Stored & Reverse & Shuffled & Simultaneous', [[z] + [Z[z][o] for o in ('stored', 'reverse', 'shuffled', 'simultaneous')] for z in Z])
M = tsv(f'{C}/mixing.tsv'); I = tsv(f'{C}/inverter.tsv'); assert all(r['outputs_ABCD'] == 'BADC' for r in I)
w(r'''\paragraph{Mixing weight and iteration limit.} The simultaneous scheme leaves some samples unconverged with its default mixing weight of 0.5. Table~\ref{t:mixing} shows runs with other settings, all with hold latching. A weight of 0.1 and a limit of 5000 iterations remove every flag. The truth tables do not change.''')
rows = [r'\multicolumn{7}{@{}l}{\emph{Diagonal gate}}\\'] + [[r'\quad ' + r['zones'], '$(160,1)$', r['mixing'], r['iteration_limit'], r['unconverged_samples'], r['largest_iteration_count'], f"{r['correct']}/64"] for r in M]
rows += [SP + r'\multicolumn{7}{@{}l}{\emph{Inverter}}\\'] + [[r'\quad ' + r['zones'], f"$({r['samples']},{r['substeps']})$", r['mixing'], r['iteration_limit'], r['unconverged_samples'] + (f" + {r['unconverged_substeps']}" if r['unconverged_substeps'] != '0' else ''), r['largest_iteration_count'], '4/4'] for r in sorted(I, key=lambda r: int(r['samples']))]
table('t:mixing', 'Simultaneous scheme with different mixing weights and iteration limits. The unconverged column counts recorded samples; a number after the plus sign counts intermediate steps between samples.', 'llrrrrr', r'Layout & $(N,k)$ & Weight & Limit & Unconverged & Most iterations & Correct', rows)

w(r'\section{Exact ground states}\label{s:exact}')
w(r'''Section~3.5 of the article defines the calculation. It minimizes the charge energy of all cells of a clock zone jointly over the four states of each cell, for specified states of the surrounding cells. The cells of the preceding zone hold their states. Cells released earlier are \emph{neutral} in the main calculation. In a second calculation they \emph{keep} their states. The margin is the energy above the ground state of the lowest configuration in which at least one cell of the group has a different state. This change need not alter the logical output.''')
nom = {r['layout']: r for r in tsv(f'{E}/nominal.tsv')}; summ = tsv(f'{E}/summary.tsv')
w(r'''\paragraph{Nominal geometry.} Table~\ref{t:exactnom} shows that the treatment of released cells changes some margins but no truth table. For the diagonal gate we repeated the second calculation with all 64 two-electron configurations per cell instead of the four states. The correct rows and the margins are the same.''')
table('t:exactnom', 'Correct quaternary rows and smallest margins at nominal geometry.', 'lrrrrr', r'Layout & Rows & \multicolumn{2}{c}{Released cells neutral} & \multicolumn{2}{c}{Released cells keep state}\\ \cmidrule(lr){3-4}\cmidrule(l){5-6} & & Correct & Margin ($\mu$eV) & Correct & Margin ($\mu$eV)',
      grouped(LAYOUT, 6, lambda n: [[nom[n]['rows'], nom[n]['correct_rows'], nom[n]['smallest_margin_ueV'], nom[n]['correct_rows_released_held'], nom[n]['smallest_margin_released_held_ueV']]]))
A = [r for r in tsv(f'{E}/assignments.tsv') if r['gate'] == 'inverter']
only = [r for r in A if r['ICHA'] == 'pass' and r['correct_rows'] != '4']; ex = [r for r in A if r['ICHA'] == 'fail' and r['correct_rows'] == '4']
assert len(only) == 17 and len(ex) == 6 and {(r['correct_rows'], r['smallest_margin_ueV']) for r in only} == {('2', '7.18')} and all(len(set(r['zones'][:3])) == 1 for r in only)
w(r'''\paragraph{Clock-zone assignments of the inverter.} ICHA and the exact calculation agree on 60 passing assignments out of 192. Table~\ref{t:assign} lists the 23 on which they differ. In all 17 assignments that pass only in ICHA, the first three digits are equal, so the wire end and both branch entrances switch together. Each gives two correct rows of four in the exact calculation, with a margin of 7.18\,$\mu$eV.''')
grid = lambda L, c=5: [L[i:i + c] + [''] * (c - len(L[i:i + c])) for i in range(0, len(L), c)]
table('t:assign', r'Inverter assignments with different verdicts. The numbers in parentheses are exact margins in $\mu$eV.', 'lllll', r'\multicolumn{5}{@{}l}{Pass in ICHA under all four schemes, fail in the exact calculation (17)}', grid([r['zones'] for r in only]) + [r'\midrule \multicolumn{5}{@{}l}{Pass in the exact calculation, fail in ICHA (6)}\\ \midrule'] + grid([f"{r['zones']} ({r['smallest_margin_ueV']})" for r in ex]), sep=9)
S_ = {}
for r in summ: S_.setdefault(r['layout'], {})[r['test']] = r
def cells(n):
    d = [S_[n][f'sigma={float(s)}'] for s in SIG]; r = [['exact, neutral'] + [x['exact'] for x in d] + [''], ['exact, keep state'] + [x['exact_released_held'] for x in d] + ['']]
    v = [x['same_verdict'].split('/') for x in d if x['same_verdict']]
    if v: r.append(['ICHA'] + [x['ICHA'] or '--' for x in d] + [f'{sum(int(a) for a, _ in v)}/{sum(int(b) for _, b in v)}'])
    return r
w(r'''\paragraph{Displaced layouts.} Table~\ref{t:exactmc} compares the methods on the same 100 displaced layouts per level (seeds 0--99). An ICHA pass requires a correct table in all four schemes. \emph{Agreement} counts the layouts with the same verdict in ICHA and in the exact calculation with neutral released cells. Assignments 000123 and 011222223 were not tested in ICHA, and 011222222 at three levels only.''')
table('t:exactmc', 'Passing layouts out of 100 under Gaussian displacement.', 'llrrrrrrr', r'Layout & Method & \multicolumn{6}{c}{$\sigma$ (nm)} & Agreement\\ \cmidrule(lr){3-8} & & ' + SIGHEAD + ' &', grouped(LAYOUT, 9, cells), 'footnotesize')
geo = tsv(f'{E}/geometry.tsv')
def cells(n):
    q = [r for r in geo if r['layout'] == n]; m = [float(r['smallest_margin_ueV']) for r in q if r['exact'] == '1']; has = any(r['ICHA'] != '' for r in q)
    return [[len(q), len(m), sum(x >= 1 for x in m), sum(x >= 5 for x in m), f'{max(m):.2f}'] + ([sum(r['ICHA'] == '1' for r in q), sum(r['ICHA'] == '1' and r['exact'] == '0' for r in q)] if has else ['--', '--'])]
w(r'''\paragraph{Geometry grid.} Table~\ref{t:exactgeo} covers all tested geometries without overlapping dots. It also counts the exact passes with a margin of at least 1 and 5\,$\mu$eV. The original diagonal gate and the gate with a delayed output cell have no pass with a margin of 1\,$\mu$eV. A dash marks a layout without an ICHA geometry sweep.''')
table('t:exactgeo', 'Passing geometries in the exact calculation and in ICHA. The last column counts the ICHA passes that fail the exact calculation.', 'lrrrrrrr', r'Layout & Points & \multicolumn{4}{c}{Exact calculation} & \multicolumn{2}{c}{ICHA}\\ \cmidrule(lr){3-6}\cmidrule(l){7-8} & & Pass & $\ge1\,\mu$eV & $\ge5\,\mu$eV & Largest ($\mu$eV) & Pass & ICHA only', grouped(LAYOUT, 8, cells))
w(r'''\paragraph{Finite tunnelling.} Table~\ref{t:tunnel} follows the exact ground state of three coupled cells as the tunnelling energy $t$ decreases. The basis contains the states that are symmetric under exchange of the two electrons of a cell. The first group consists of the centre and the two output-arm cells of the original diagonal gate for the input $\st{BCA}$, where the correct output is $\st{C}$. With decreasing $t$ the three cells approach $\st{A}$, $\st{B}$ and $\st{A}$, so the output is wrong. The input $\st{BAD}$ gives the mirror image with $\st{C}$ and $\st{D}$ exchanged. The second group consists of the wire end and both branch entrances of the inverter for input $\st{A}$. All three cells first follow the input and then change to $\st{C}$, $\st{D}$, $\st{D}$. As $t$ approaches zero, the gaps approach the zero-tunnelling margins of 1.20 and 7.18\,$\mu$eV.''')
def pol(s):
    return [(lambda v: '0.00' if v in ('0.00', '-0.00') else v.replace('-', '$-$'))(f'{float(x):.2f}') for x in s.split(',')]
rows = []; last = None
for r in tsv(f'{E}/tunnelling.tsv'):
    k = r['group']
    if k != last: rows.append((SP if last else '') + r'\multicolumn{8}{@{}l}{\emph{%s}}\\' % {'gate': r'Diagonal gate 000111, inputs $\st{BCA}$: centre, output-arm cell, output cell', 'junction': r'Inverter with one-zone junction, input $\st{A}$: wire end, branch entrances'}[k]); last = k
    rows.append([r'\quad ' + r['tunnelling_meV'], f"{float(r['gap_ueV']):.1f}"] + pol(r['cell1']) + pol(r['cell2']) + pol(r['cell3']))
table('t:tunnel', r'Gap to the first excited state and polarization of each cell. The states are $\st{A}$: $P_1=-1$, $\st{B}$: $P_1=+1$, $\st{C}$: $P_2=+1$ and $\st{D}$: $P_2=-1$.', 'lrrrrrrr', r'$t$ (meV) & Gap ($\mu$eV) & \multicolumn{2}{c}{Cell 1} & \multicolumn{2}{c}{Cell 2} & \multicolumn{2}{c}{Cell 3}\\ \cmidrule(lr){3-4}\cmidrule(lr){5-6}\cmidrule(l){7-8} & & $P_1$ & $P_2$ & $P_1$ & $P_2$ & $P_1$ & $P_2$', rows, 'footnotesize')

w(r'''\clearpage
\section{Location of the data and scripts}\label{s:data}
All data are in the folder \path{robustness-studies} of the QCAForge repository (\url{https://github.com/mihajanez/QCAForge}). The folder names are those of version 1.5.4, archived on Zenodo (\href{https://doi.org/10.5281/zenodo.24394041}{10.5281/zenodo.24394041}). Table~\ref{t:data} lists the subfolders. Their README files describe the file formats and give the commands to repeat the runs.''')
P = lambda s: r'\path{%s}' % s
table('t:data', 'Subfolders, their content and the version of QCASim that produced the results.', r'>{\raggedright\arraybackslash}p{6.6cm}>{\raggedright\arraybackslash}p{7.4cm}l', 'Subfolder & Content & QCASim', [
    [P('results/frida-2026-12-zones/05-*'), 'Sweeps in the reference protocol (Figs.~2--4 of the article)', '1.6.0'],
    [P('results/frida-2026-12-zones/04-*'), 'Sweeps in the refined protocol; searches at $(20,8)$ and $(80,1)$ and in the bistable and coherence-vector models', '1.6.0'],
    [P('frida-2026-12-zones'), 'Designs and sweep definitions of these two campaigns', '--'],
    [P('results/frida-1.4.0'), 'Earlier ternary sweeps in eight update orders; fine geometry grid', '1.4.0'],
    [P('clock-zones'), 'Searches with an additional readout period; time resolution; other models', '1.5.0, 1.6.0'],
    [P('clock-zones-controls'), r'Two-gate circuit and checks at nominal geometry (Tables~\ref{t:cascade}--\ref{t:mixing}), with the design and truth table of every run', '1.6.0'],
    [P('clock-zones-exact'), r'Exact calculations (Tables~\ref{t:exactnom}--\ref{t:tunnel}); all 39 and 192 assignments with the verdicts of all models', '--'],
    [P('clock-zones-inverter'), 'ICHA sweeps of inverter assignment 011222222', '1.6.0'],
    [P('clock-zones-supplement'), 'Scripts for the figures of the article and for this document', '--']])
w(r'\end{document}')
open(f'{H}/supplement.tex', 'w').write('\n'.join(out) + '\n')
