import json, glob, math, collections
import os, sys
R=(sys.argv[1] if len(sys.argv)>1 else '../results/frida-2026-12').rstrip('/')+'/'
def run(c,k): return json.load(open(glob.glob(R+f'01-off-axis-circuits-*/p2_{c}_{k}/run.json')[0]))
def grid(c,k):
    d=run(c,k); G={}
    for p in d['points']:
        G[(p['x'],p['y'])]= 'x' if p.get('invalid') else (None if p.get('error') else p['accuracy'])
    return G, sorted({k[0] for k in G}), sorted({k[1] for k in G})
def code(a):
    if a=='x': return 'x'
    if a is None: return 'u'
    return '1' if a>=0.9999 else ('9' if a>=0.9 else ('7' if a>=0.7 else ('5' if a>=0.5 else '2')))
L=[r'\begin{tikzpicture}[font=\sffamily\tiny]',
r'\colorlet{acc1}{c4}\colorlet{acc9}{c2!73!white}\colorlet{acc7}{c2!55!white}\colorlet{acc5}{c2!40!white}\colorlet{acc2}{c2!22!white}\colorlet{accu}{gray!30}\colorlet{accx}{gray!8}',
r'\def\hrow#1#2#3#4#5{\def\hx{#1}\def\hy{#2}\def\hw{#3}\def\hh{#4}\hrowi#5\relax}',
r'\def\hrowi#1{\ifx#1\relax\else\fill[acc#1] (\hx,\hy) rectangle ++({0.92*\hw},{0.92*\hh});\pgfmathsetmacro\hx{\hx+\hw}\expandafter\hrowi\fi}']
def heat(c,k,x0,y0,cw,ch,title,xlabel,ylabel,nom,xt=None,yt=None,yrange=None):
    G,xs,ys=grid(c,k)
    if yrange: ys=[y for y in ys if yrange[0]<=y<=yrange[1]]
    for j,y in enumerate(ys): L.append(r'\hrow{%.3f}{%.3f}{%.3f}{%.3f}{%s}'%(x0,y0+j*ch,cw,ch,''.join(code(G[(x,y)]) for x in xs)))
    i=xs.index(nom[0]); j=ys.index(nom[1])
    L.append(r'\draw[qsel,line width=0.7pt] (%.3f,%.3f) rectangle ++(%.3f,%.3f);'%(x0+i*cw-0.02,y0+j*ch-0.02,cw*0.92+0.04,ch*0.92+0.04))
    for i,x in enumerate(xs):
        if xt is None or x in xt: L.append(r'\node[anchor=north] at (%.3f,%.3f) {%g};'%(x0+i*cw+cw*0.46,y0-0.02,x))
    for j,y in enumerate(ys):
        if yt is None or y in yt: L.append(r'\node[anchor=east] at (%.3f,%.3f) {%g};'%(x0-0.02,y0+j*ch+ch*0.46,y))
    W=len(xs)*cw; H=len(ys)*ch
    L.append(r'\node[anchor=north,font=\sffamily\scriptsize] at (%.3f,%.3f) {%s};'%(x0+W/2,y0-0.28,xlabel))
    if ylabel: L.append(r'\node[anchor=south,rotate=90,font=\sffamily\scriptsize] at (%.3f,%.3f) {%s};'%(x0-0.42,y0+H/2,ylabel))
    L.append(r'\node[anchor=south,font=\sffamily\scriptsize] at (%.3f,%.3f) {%s};'%(x0+W/2,y0+H+0.02,title))
    return W,H
pitch_ticks=[50,55,60,65,70,75,80]
W,H=heat('latch8','geometry',0,0,0.27,0.3,'(a) latch','cell pitch $d$ (nm)','dot radius $r$ (nm)',(60.0,14.0),xt=pitch_ticks,yrange=(12,20))
heat('counter8','geometry',W+0.55,0,0.27,0.3,'(b) forward counter','cell pitch $d$ (nm)','',(60.0,14.0),xt=pitch_ticks,yrange=(12,20))
y0=-17*0.2-1.75
W3,H3=heat('counter8','place-Q',0,y0,0.2,0.2,'(c) forward counter, placement of $Q$','offset of $Q$ in $x$ (nm)','offset of $Q$ in $y$ (nm)',(0.0,0.0),xt=[-12,-6,0,6,12],yt=[-12,-6,0,6,12])
def wilson(k,n,z=1.959964):
    p=k/n; c=(p+z*z/(2*n))/(1+z*z/n); h=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))/(1+z*z/n); return max(0,c-h),min(1,c+h)
gx=W3+1.0; gw=3.9; gh=H3
L.append(r'\draw[gray!60] (%.3f,%.3f) rectangle ++(%.3f,%.3f);'%(gx,y0,gw,gh))
for k in range(5): L.append(r'\draw[gray!25] (%.3f,%.3f)--++(%.3f,0); \node[anchor=east] at (%.3f,%.3f) {%g};'%(gx,y0+gh*k/4,gw,gx,y0+gh*k/4,k/4))
xmax=3.0
for n,(c,col,lab) in enumerate((('latch8','c4','latch'),('counter8','qsel','forward counter'),('counter8m','c2','mirrored counter'))):
    d=run(c,'mc-displacement'); by=collections.defaultdict(list)
    for p in d['points']: by[p['x']].append(1 if (p.get('accuracy') or 0)>=0.9999 else 0)
    pts=sorted((x,sum(v),len(v)) for x,v in by.items())
    lo=[(x,wilson(k,m)[0]) for x,k,m in pts]; hi=[(x,wilson(k,m)[1]) for x,k,m in pts]
    poly=' '.join('(%.3f,%.3f)'%(gx+gw*x/xmax,y0+gh*y) for x,y in hi+lo[::-1])
    L.append(r'\fill[%s,opacity=0.15] plot coordinates {%s} -- cycle;'%(col,poly))
    L.append(r'\draw[%s,line width=0.8pt] plot[mark=*,mark size=0.8pt] coordinates {%s};'%(col,' '.join('(%.3f,%.3f)'%(gx+gw*x/xmax,y0+gh*k/m) for x,k,m in pts)))
    L.append(r'\draw[%s,line width=0.8pt] (%.3f,%.3f)--++(0.3,0); \node[anchor=west] at (%.3f,%.3f) {%s};'%(col,gx+1.85,y0+gh-0.25-0.22*n,gx+2.2,y0+gh-0.25-0.22*n,lab))
for x in (0,0.5,1,1.5,2,2.5,3): L.append(r'\node[anchor=north] at (%.3f,%.3f) {%g};'%(gx+gw*x/xmax,y0,x))
L.append(r'\node[anchor=north,font=\sffamily\scriptsize] at (%.3f,%.3f) {standard deviation of the displacement (nm)};'%(gx+gw/2,y0-0.28))
L.append(r'\node[anchor=south,rotate=90,font=\sffamily\scriptsize] at (%.3f,%.3f) {yield};'%(gx-0.42,y0+gh/2))
L.append(r'\node[anchor=south,font=\sffamily\scriptsize] at (%.3f,%.3f) {(d) random displacement of every cell};'%(gx+gw/2,y0+gh+0.02))
lx=0.0; ly=-1.15
L.append(r'\node[anchor=west] at (%.3f,%.3f) {accuracy};'%(lx,ly+0.11))
for k,(c,t) in enumerate((('2','$<$0.5'),('5','0.5'),('7','0.7'),('9','0.9'),('1','1'),('x','overlapping dots'))):
    L.append(r'\fill[acc%s] (%.3f,%.3f) rectangle ++(0.3,0.22); \node[anchor=west] at (%.3f,%.3f) {%s};'%(c,lx+1.1+k*0.95,ly,lx+1.42+k*0.95,ly+0.11,t))
L.append(r'\end{tikzpicture}')
s='\n'.join(L)+'\n'; open('fig_rob.tex','w').write(s); print(len(s))
