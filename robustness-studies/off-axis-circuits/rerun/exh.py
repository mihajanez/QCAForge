import json, subprocess, os
from concurrent.futures import ThreadPoolExecutor
from lib import *
seq=exhaustive_seq()
cases=[('fw_x5','forward',None,False,None),('fw_x4','forward',(4,60),False,None),('fw_x2','forward',(2,60),False,None),('mi_x2','mirror',(2,-60),False,None),
       ('fwW_x5','forward',None,True,None),('fwW_x2','forward',(2,60),True,None),
       ('fw_x2_40','forward',(2,60),False,40),('mi_x2_40','mirror',(2,-60),False,40),('fwW_x2_40','forward',(2,60),True,40)]
def run(c):
    n,k,F,w,s=c; name=f'exh_{n}.qcd'; d=design(k,F=F,wire=w,seq=seq,samples=s); json.dump(d,open(name,'w')); q=sim(name)
    v=subprocess.run([Q,'verify','--fsm',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..',f'{k}.fsm.json'),q],capture_output=True,text=True).stdout
    open(f'exh_{n}.verify.txt','w').write(v)
    h,r=table(q,['R1:1','R2:1'] if w else [])
    e=expected(k,seq); probes=sum(all((r[2*i+j][2],r[2*i+j][3])==e[2*i+j] for j in (0,1)) for i in range(64))
    wrong=[f'{L[seq[2*i][0]]}{L[seq[2*i+1][0]]}{L[seq[2*i+1][1]]}:M={r[2*i+1][2]}' for i in range(64) if (r[2*i+1][2],r[2*i+1][3])!=e[2*i+1]]
    rec=''
    if w:
        rec=sum(rr[4]==IG[S0(G[rr[3]])] and rr[5]==rr[3] for rr in r if rr[3])
    return n,probes,' '.join(wrong),rec,v.strip().splitlines()[-1]
with ThreadPoolExecutor(2) as ex:
    for res in ex.map(run,cases): print(*res,sep='\t',flush=True)
