from h import *
from concurrent.futures import ThreadPoolExecutor
import re
RET={'rt1':{(120,120):2},'rt2':{(60,60):2,(120,120):2}}
def setz(z):
    def f(dd):
        for c in dd['layers'][0]['cells']:
            t=tuple(c['position'])
            if t in z: c['clock_phase_shift']=90*z[t]
    return f
jobs=[(lay,N,k,o) for lay in ('orig','rt1','rt2') for (N,k) in ((80,1),(160,1),(20,8)) for o in range(4) if not (lay=='orig' and (N,k)==(20,8))]
def run1(j):
    lay,N,k,o=j; z=RET.get(lay,{})
    d=design('majority-diagonal',None,N=N,k=k,order=o,extra=setz(z))
    name=f'n_{lay}_{N}_{k}_{o}'; rows,log=run(name,d)
    oz=2 if lay!='orig' else 1
    dl,sc,nr=decode(name+'.qcs','majority-diagonal',oz,N)
    u=re.search(r'(\d+) of \d+ samples did not converge',log)
    return lay,N,k,o,sc[0],u.group(1) if u else 0
with ThreadPoolExecutor(1) as ex:
    for r in ex.map(run1,jobs): print(*r,sep='\t',flush=True)
