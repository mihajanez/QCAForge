import json, itertools, copy
S='ABCD'; G={'A':(0,0),'C':(0,1),'B':(1,1),'D':(1,0)}; IG={v:k for k,v in G.items()}
S0=lambda u,v:(v,u); S1=lambda u,v:(u,1-v); S1p=lambda u,v:(1-u,v)
LOOPS={'latch':lambda u,v:(u,v),'forward':lambda u,v:S1p(*S0(u,v)),'mirror':lambda u,v:S1(*S0(u,v))}
def maj(a,b,c): return 1 if a+b+c>=2 else 0
def spec(name):
    L=LOOPS[name]
    tr=[{"equal":["X","Z"],"next":"$X"}]
    for q in S:
        for x in S:
            for z in S:
                if x==z: continue
                lq=L(*G[q]); gx=G[x]; gz=G[z]
                nxt=IG[(maj(gx[0],gz[0],lq[0]),maj(gx[1],gz[1],lq[1]))]
                tr.append({"from":q,"inputs":{"X":x,"Z":z},"next":nxt})
    out={q:{"M":q,"Q":IG[L(*G[q])]} for q in S}
    return {"name":f"{name} (bitwise majority, loop map)","inputs":["X","Z"],"outputs":["M","Q"],"states":list(S),"mode":"strict","transitions":tr,"output":out}
SRC='/home/claude/work/frida-2026-12/designs/p2/'
designs={'latch':('latch8.qcd',None),'forward':('counter8.qcd',None),'mirror':('counter8m.qcd',None),
         'forward_F2':('counter8.qcd',(2,60)),'mirror_F2':('counter8m.qcd',(2,-60))}
seq=[]
for s,x,z in itertools.product(range(4),repeat=3):
    seq+= [[s,s],[x,z]]
for name,(src,fpos) in designs.items():
    d=json.load(open(SRC+src))
    for c in d['design']['layers'][0]['cells']:
        if c.get('label')=='M': c['typ']=2
        if c.get('label')=='F' and fpos: c['position']=list(fpos)
    st=d['design']['simulation_settings']; st['custom_input_sequence']=seq; st['use_custom_input_sequence']=True
    json.dump(d,open(f'{name}_exh.qcd','w'))
    json.dump(spec(name.split('_')[0]),open(f'{name}.fsm.json','w'),indent=1)
