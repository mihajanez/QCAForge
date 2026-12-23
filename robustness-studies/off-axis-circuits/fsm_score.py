import json, glob, os, sys
G={'A':(0,0),'C':(0,1),'B':(1,1),'D':(1,0)}; IG={v:k for k,v in G.items()}
S0=lambda u,v:(v,u); S1=lambda u,v:(u,1-v); S1p=lambda u,v:(1-u,v)
LOOP={'latch8':lambda g:g,'counter8':lambda g:S1p(*S0(*g)),'counter8m':lambda g:S1(*S0(*g))}
def maj(a,b,c): return int(a+b+c>=2)
def expected(circ, rows):
    L=LOOP[circ]; st=None; out=[]
    for x,z,_ in rows:
        if x is None or z is None: st=None; out.append(None); continue
        if x==z: st=x
        elif st is None: out.append(None); continue
        else:
            lq=L(G[st]); gx,gz=G[x],G[z]; st=IG[(maj(gx[0],gz[0],lq[0]),maj(gx[1],gz[1],lq[1]))]
        out.append(IG[L(G[st])])   # Q = L(M) (latch: identity)
    return out
def score(circ, table):
    exp=expected(circ, table)
    ok=[e is not None and row[2]==e for e,row in zip(exp,table)]
    return sum(ok)/len(ok)
def load(path):
    return json.load(open(path))
if __name__=='__main__':
    for path in sorted(glob.glob((sys.argv[1] if len(sys.argv)>1 else '../results/frida-2026-12')+'/01-off-axis-circuits-*/p2_*/run.json')):
        name=path.split('/')[-2]; circ=name.split('_')[1]
        r=load(path); pts=[p for p in r['points'] if p.get('truth_table')]
        acc=[score(circ,p['truth_table']['rows']) for p in pts]
        ok=sum(a==1 for a in acc); ref_ok=sum((p['accuracy'] or 0)>=1-1e-9 for p in pts)
        inv=sum(1 for p in r['points'] if p.get('invalid'))
        print(f"{name:38s} sim {len(pts):5d} invalid {inv:3d} fsm_ok {ok:5d} ref_ok {ref_ok:5d} mean {sum(acc)/max(1,len(acc)):.3f}")
