from h import *
from concurrent.futures import ThreadPoolExecutor
import re
import sys
jobs=[(None if a=="None" else a,float(b)) for a,b in (x.split(":") for x in sys.argv[1:])] or [(rt,w) for rt in (None,"majority-diagonal") for w in (0.25,0.1)]
def f(j):
    rt,w=j; name=f'mix_{rt}_{w}'
    d=design('majority-diagonal',rt,N=160,k=1,order=3,iters=5000,mix=w); json.dump(d,open(name+'.qcd','w'))
    r=subprocess.run([Q,'sim','-o',name+'.qcs',name+'.qcd'],capture_output=True,text=True,env={**os.environ,'QCASIM_LIST_UNCONVERGED':'1'})
    rows,_=run(name,d) if False else (None,None)
    t=subprocess.run([Q,'truth',name+'.qcs'],capture_output=True,text=True).stdout.strip().split('\n')
    rows=[l.rstrip('\t').split('\t') for l in t[1:]]
    m=re.search(r'at most (\d+)',r.stdout+r.stderr)
    return rt,w,score('majority-diagonal',rows)[0],m.group(1) if m else None,re.findall(r'UNCONV (\d+)',r.stderr)
with ThreadPoolExecutor(2) as ex:
    for x in ex.map(f,jobs): print(*x,sep='\t',flush=True)
