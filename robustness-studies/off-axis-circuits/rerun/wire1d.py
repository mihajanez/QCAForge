import json
from concurrent.futures import ThreadPoolExecutor
from lib import *
def run(x):
    name=f'g/wire_{x}.qcd'; d=design('forward',F=(x,60),wire=True); json.dump(d,open(name,'w'))
    seq=d['design']['simulation_settings']['custom_input_sequence']; h,r=table(sim(name),['R1:1','R2:1']); e=expected('forward',seq)
    both=sum(a[2]==b[0] and a[3]==b[1] for a,b in zip(r,e)); rec=sum(a[4]==IG[S0(G[b[1]])] and a[5]==b[1] for a,b in zip(r,e))
    return x,both,rec
with ThreadPoolExecutor(2) as ex:
    for res in ex.map(run,range(2,9)): print(*res,sep='\t',flush=True)
