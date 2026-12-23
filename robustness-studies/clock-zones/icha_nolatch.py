from h import *
from concurrent.futures import ThreadPoolExecutor
jobs=[(s,rt,o) for s,rt in (('majority-diagonal','majority-diagonal'),('inverter','inverter')) for o in range(4)]
def f(j):
    s,rt,o=j; name=f'nl_{s}_{rt}_o{o}'
    rows,log=run(name,design(s,rt,N=20,k=8,latch=False,order=o))
    return s,rt,o,score(s,rows)[0],len([r for r in rows if all(x in G for x in r[:-1])]),score(s,rows)[1][:4]
with ThreadPoolExecutor(1) as ex:
    for x in ex.map(f,jobs): print(*x,sep='\t',flush=True)
