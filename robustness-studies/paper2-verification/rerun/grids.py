import json, itertools
from concurrent.futures import ThreadPoolExecutor
from lib import *
F0=(5,60); Q0=(78,58); off=range(-12,13,3)
L={}
for dx,dy in itertools.product(off,off): L[(F0[0]+dx,F0[1]+dy,*Q0)]=1
for dx,dy in itertools.product(off,off): L[(*F0,Q0[0]+dx,Q0[1]+dy)]=1
for a,b in itertools.product(off,off): L[(F0[0]+a,F0[1],Q0[0]+b,Q0[1])]=1
for a,b,c,e in itertools.product((-3,0,3),repeat=4): L[(F0[0]+a,F0[1]+b,Q0[0]+c,Q0[1]+e)]=1
for x in range(2,9):
    L[(x,60,*Q0)]=1
for a,b in itertools.product((-3,0,3),repeat=2): L[(2,60,Q0[0]+a,Q0[1]+b)]=1
lay=sorted(L); print(len(lay),flush=True)
def run(p):
    fx,fy,qx,qy=p; name=f'g/pl_{fx}_{fy}_{qx}_{qy}.qcd'
    d=design('forward',F=(fx,fy),Qpos=(qx,qy)); json.dump(d,open(name,'w'))
    seq=d['design']['simulation_settings']['custom_input_sequence']; h,r=table(sim(name)); e=expected('forward',seq)
    both=sum(a[2]==b[0] and a[3]==b[1] for a,b in zip(r,e))
    first=next((i for i,(a,b) in enumerate(zip(r,e)) if (a[2],a[3])!=b),-1)
    return p,both,first,''.join(a[2] or '?' for a in r),''.join(a[3] or '?' for a in r)
import os; os.makedirs('g',exist_ok=True)
with ThreadPoolExecutor(2) as ex, open('grids.tsv','w') as f:
    for p,both,first,m,q in ex.map(run,lay): print(*p,both,first,m,q,sep='\t',file=f,flush=True)
