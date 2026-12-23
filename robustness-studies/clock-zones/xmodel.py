from h import *
from concurrent.futures import ThreadPoolExecutor
import re, sys
L=[('majority-diagonal',None),('majority-diagonal','majority-diagonal'),('inverter',None),('inverter','inverter-out'),('inverter','inverter')]
jobs=[]
for s,rt in L:
    for o in range(4): jobs.append((s,rt,'bistable',20,8,True,o))
    for o in (0,1,3): jobs.append((s,rt,'bistable',160,1,True,o))
    jobs.append((s,rt,'bistable',20,8,False,0))
    jobs.append((s,rt,'cv',20,1,True,0)); jobs.append((s,rt,'cv',20,1,False,0))
def f(j):
    s,rt,m,N,k,lat,o=j; name=f'xm_{s}_{rt}_{m}_{N}_{k}_{int(lat)}_o{o}'
    rows,log=run(name,design(s,rt,model=m,N=N,k=k,latch=lat,order=o))
    dl,sc,nr=decode(name+'.qcs',s,1 if rt is None else 2,N); rows=[0]*nr; u=re.search(r'(\d+) of \d+ samples did not converge',log)
    return s,rt or 'orig',m,f'({N},{k})','latch' if lat else 'nolatch',o,sc[0],len(rows),u.group(1) if u else 0,' '.join(sc[1][:5])
with ThreadPoolExecutor(int(sys.argv[1]) if len(sys.argv)>1 else 2) as ex:
    for x in ex.map(f,jobs): print(*x,sep='\t',flush=True)
