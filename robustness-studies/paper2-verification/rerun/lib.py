import json, copy, subprocess, itertools, os
# qca-sim 1.5.0 (QCASIM_BIN or on PATH); designs of the FRIDA campaign
Q=os.environ.get('QCASIM_BIN','qca-sim')
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','..','frida-2026-12','designs','p2','')
G={'A':(0,0),'C':(0,1),'B':(1,1),'D':(1,0)}; IG={v:k for k,v in G.items()}
S0=lambda g:(g[1],g[0]); S1=lambda g:(g[0],1-g[1]); S1p=lambda g:(1-g[0],g[1])
LOOP={'latch':lambda g:g,'forward':lambda g:S1p(S0(g)),'mirror':lambda g:S1(S0(g))}
def maj(a,b,c): return int(a+b+c>=2)
SEQ24=[[0,0]]+[[0,1]]*5+[[1,1]]+[[0,1]]*5+[[2,2]]+[[0,1]]*5+[[3,3]]+[[0,1]]*5
L='ABCD'
def exhaustive_seq():
    s=[]
    for a,x,z in itertools.product(range(4),repeat=3): s+=[[a,a],[x,z]]
    return s
def design(kind, F=None, Qpos=None, wire=False, seq=None, model=None, samples=None, extra=None):
    src={'latch':'latch8.qcd','forward':'counter8.qcd','mirror':'counter8m.qcd'}[kind]
    d=json.load(open(SRC+src)); cells=d['design']['layers'][0]['cells']
    for c in cells:
        if c.get('label') in ('M',): c['typ']=2
        if c.get('label')=='F' and F: c['position']=list(F)
        if c.get('label')=='Q' and Qpos: c['position']=list(Qpos)
    if wire:
        q=[c for c in cells if c.get('label')=='Q'][0]
        for lab,dx,ph in (('R1',60,0),('R2',120,90)):
            r=copy.deepcopy(q); r['position']=[q['position'][0]+dx,q['position'][1]]; r['label']=lab; r['clock_phase_shift']=ph; r['typ']=2; cells.append(r)
    st=d['design']['simulation_settings']
    if seq: st['custom_input_sequence']=seq
    st['use_custom_input_sequence']=True
    if samples: st['simulation_model_settings']['icha_model']['clock_generator_settings']['samples_per_input']=samples
    if model:
        st['selected_simulation_model_id']=model[0]; st['simulation_model_settings'][model[0]]=model[1]
    return d
def expected(kind, seq):
    """M and Q after each row (strict, from loads)"""
    Lm=LOOP[kind]; st=None; out=[]
    for x,z in seq:
        x,z=L[x],L[z]
        if x==z: st=x
        elif st is not None:
            lq=Lm(G[st]); gx,gz=G[x],G[z]; st=IG[(maj(gx[0],gz[0],lq[0]),maj(gx[1],gz[1],lq[1]))]
        out.append((st, IG[Lm(G[st])] if st else None))
    return out
def sim(path):
    qcs=path.replace('.qcd','.qcs')
    if not os.path.exists(qcs): subprocess.run([Q,'sim','-o',qcs,path],check=True,capture_output=True)
    return qcs
def table(qcs, delays=()):
    args=[Q,'truth',qcs]
    for d in delays: args+=['-d',d]
    out=subprocess.run(args,check=True,capture_output=True,text=True).stdout.strip().split('\n')
    hdr=out[0].split('\t'); hdr=[h for h in hdr if h]
    rows=[[None if v=='NaN' else v for v in l.split('\t')[:len(hdr)]] for l in out[1:]]
    return hdr, rows
