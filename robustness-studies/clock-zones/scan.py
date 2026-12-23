from h import *
from concurrent.futures import ThreadPoolExecutor
import itertools, sys
def diag_assign():
    out=[]
    for a in itertools.product((0,1),repeat=3):
        for M in range(max(a),min(a)+2):
            for o1 in (M,M+1):
                for o2 in (o1,o1+1):
                    if o2<=3: out.append({(-60,-60):a[0],(-60,60):a[1],(60,-60):a[2],(0,0):M,(60,60):o1,(120,120):o2})
    return out
def inv_assign():
    out=[]
    for b1 in (0,1):
        for b2 in (b1,b1+1):
            for b3 in (b2,b2+1):
                for j in (b3,b3+1):
                    for o in (j,j+1):
                        if o<=3: out.append({(-120,60):b1,(-120,-60):b1,(-60,60):b2,(-60,-60):b2,(0,60):b3,(0,-60):b3,(60,0):j,(120,0):o})
    return out
def setz(zmap):
    def f(dd):
        for c in dd['layers'][0]['cells']:
            t=tuple(c['position'])
            if t in zmap: c['clock_phase_shift']=90*zmap[t]
    return f
jobs=[]
for k,z in enumerate(diag_assign()):
    for o in range(4): jobs.append(('majority-diagonal',k,z,o))
for k,z in enumerate(inv_assign()):
    for o in range(4): jobs.append(('inverter',k,z,o))
def f(j):
    s,k,z,o=j; name=f'scan/{s}_{k}_o{o}'
    d=design(s,None,N=20,k=8,order=o,extra=setz(z))
    rows,log=run(name,d)
    oz=z[(120,120)] if s.startswith('majority') else z[(120,0)]
    dl,sc,nr=decode(name+'.qcs',s,oz,20)
    unc='did not converge' in log
    return s,k,o,''.join(str(z[p]) for p in sorted(z)),dl,sc[0],nr,int(unc)
os.makedirs('scan',exist_ok=True)
print(len(jobs),file=sys.stderr)
with ThreadPoolExecutor(2) as ex:
    for x in ex.map(f,jobs): print(*x,sep='\t',flush=True)
