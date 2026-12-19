from h import *
from concurrent.futures import ThreadPoolExecutor
import re
jobs=[(s,rt,o,it) for s,rt in (('majority-diagonal',None),('majority-diagonal','majority-diagonal'),('inverter','inverter-out'),('inverter','inverter')) for o in range(4) for it in (1000,5000)]
def f(j):
    s,rt,o,it=j; name=f'c160_{s}_{rt}_o{o}_i{it}'
    rows,log=run(name,design(s,rt,N=160,k=1,order=o,iters=it))
    m=re.search(r'Iterations per relaxation step: ([\d.]+) on average, at most (\d+)',log)
    u=re.findall(r'(\d+) (?:of \d+ )?samples? (?:did not converge|unconverged)[^\n]*',log)
    return s,rt,o,it,score(s,rows)[0],m.groups() if m else None,[l for l in log.splitlines() if 'onverg' in l and 'Iterations' not in l][:2]
with ThreadPoolExecutor(2) as ex:
    for r in ex.map(f,jobs): print(*r,sep='\t',flush=True)
