"""Writes Figure_6.tex (robustness) from the run files of the FRIDA campaign: python3 make_fig6.py <results/frida-2026-12>"""
import json,glob,sys,collections
R=sys.argv[1].rstrip('/')
run=lambda c,k: json.load(open(glob.glob(f'{R}/01-off-axis-circuits-*/p2_{c}_{k}/run.json')[0]))
code=lambda p: 'x' if p.get('invalid') else ('1' if p['accuracy']>=.9999 else '9' if p['accuracy']>=.9 else '7' if p['accuracy']>=.7 else '5' if p['accuracy']>=.5 else '2')
def rows(c,k,ylim=None):
    P={(p['x'],p['y']):code(p) for p in run(c,k)['points']}; xs=sorted({a for a,b in P}); ys=sorted({b for a,b in P if ylim is None or b>=ylim})
    return ''.join(r'\row{%d}{%s}'%(j,','.join(P[x,y] for x in xs)) for j,y in enumerate(ys))
def wil(k,n,z=1.959964):
    p=k/n; c=(p+z*z/2/n)/(1+z*z/n); h=z*(p*(1-p)/n+z*z/4/n/n)**.5/(1+z*z/n); return max(0,c-h),min(1,c+h)
cur=''
for c,col,mk,lab in (('latch8','c4','*','latch'),('counter8','qsel','square*','forward'),('counter8m','c2','triangle*','mirrored')):
    by=collections.defaultdict(list)
    for p in run(c,'mc-displacement')['points']: by[p['x']].append((p['accuracy'] or 0)>=.9999)
    S=sorted((x,sum(v),len(v)) for x,v in by.items())
    f=lambda L: ''.join('(%.3g,%.3f)'%q for q in L)
    cur+=r'\curve{%s}{%s}{%s}{%s}'%(col,mk,f([(x,k/n) for x,k,n in S]),f([(x,wil(k,n)[0]) for x,k,n in S]+[(x,wil(k,n)[1]) for x,k,n in S][::-1]))+'\n'
T=r'''\documentclass{standalone}\input{figstyle}\usetikzlibrary{plotmarks}\begin{document}\begin{tikzpicture}
\colorlet{acc1}{c4}\colorlet{acc9}{c2!75}\colorlet{acc7}{c2!55}\colorlet{acc5}{c2!38}\colorlet{acc2}{c2!16}\colorlet{accx}{gray!45}
\newcommand{\row}[2]{\foreach \h [count=\i from 0] in {#2} \fill[acc\h] (\i+.04,#1+.04) rectangle (\i+.96,#1+.96);}
\newcommand{\xt}[2]{\node[anchor=north,inner sep=2pt] at (#1,0) {$#2$};}\newcommand{\yt}[2]{\node[anchor=east,inner sep=2pt] at (0,#1) {$#2$};}
\newcommand{\geo}[1]{\foreach \i/\v in {0/50,4/60,8/70,12/80} {\xt{\i+.5}{\v}} \foreach \i/\v in {0/12,2/14,4/16,6/18,8/20} {\yt{\i+.5}{\v}}
 \draw[qsel,line width=1pt] (4,2) rectangle (5,3); \node[anchor=south,font=\fm] at (6.5,9) {#1}; \node[anchor=north,font=\fm] at (6.5,-.95) {cell pitch $d$ (nm)};}
\begin{scope}[x=.28cm,y=.3889cm]@A@\geo{(a) latch}\node[rotate=90,anchor=south,font=\fm] at (-1.5,4.5) {dot radius $r$ (nm)};\end{scope}
\begin{scope}[xshift=4.15cm,x=.28cm,y=.3889cm]@B@\geo{(b) forward counter}\end{scope}
\begin{scope}[xshift=8.85cm,x=.2059cm,y=.2059cm]@C@\foreach \i/\v in {0/-12,4/-6,8/0,12/6,16/12} {\xt{\i+.5}{\v}\yt{\i+.5}{\v}}
 \draw[qsel,line width=1pt] (8,8) rectangle (9,9); \node[anchor=south,font=\fm] at (8.5,17) {(c) placement of $Q$}; \node[anchor=north,font=\fm] at (8.5,-1.8) {$\Delta x_Q$ (nm)}; \node[rotate=90,anchor=south,font=\fm] at (-2.3,8.5) {$\Delta y_Q$ (nm)};\end{scope}
\begin{scope}[xshift=13.15cm,x=1.1cm,y=3.5cm]
\draw[gray!40] foreach \y in {.25,.5,.75} {(0,\y)--(3,\y)}; \draw[gray] (0,0) rectangle (3,1);
\newcommand{\curve}[4]{\fill[#1,opacity=.15] plot coordinates {#4}--cycle; \draw[#1,line width=.8pt] plot[mark=#2,mark size=1.2pt] coordinates {#3};}
@D@\foreach \x in {0,1,2,3} {\xt{\x}{\x}} \foreach \y/\v in {0/0,.5/0.5,1/1} {\yt{\y}{\v}}
\foreach \y/\c/\m/\l in {.93/c4/*/latch,.83/qsel/square*/forward,.73/c2/triangle*/mirrored} {\draw[\c,line width=.8pt] plot[mark=\m,mark size=1.2pt] coordinates {(1.5,\y)(1.72,\y)}; \node[anchor=west,inner sep=2pt] at (1.74,\y) {\l};}
\node[anchor=south,font=\fm] at (1.5,1) {(d) yield}; \node[anchor=north,font=\fm] at (1.5,-.105) {displacement $\sigma$ (nm)};\end{scope}
\node[anchor=west,inner sep=0] at (0,-1.45) {fraction of correct cycles:};
\foreach \i/\c/\l in {0/2/below 0.5,1/5/0.5 to 0.7,2/7/0.7 to 0.9,3/9/0.9 to 1,4/1/1 (all 24),5/x/overlapping dots} {\fill[acc\c] (3.5+2.05*\i,-1.56) rectangle ++(.35,.22); \node[anchor=west,inner sep=0] at (3.93+2.05*\i,-1.45) {\l};}
\end{tikzpicture}\end{document}
'''
open('Figure_6.tex','w').write(T.replace('@A@',rows('latch8','geometry',12)).replace('@B@',rows('counter8','geometry',12)).replace('@C@',rows('counter8','place-Q')).replace('@D@',cur))
