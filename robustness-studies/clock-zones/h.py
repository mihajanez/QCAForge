import json, copy, subprocess, os, re, itertools
Q=os.environ.get('QCASIM_BIN','qca-sim')
SRC=os.path.join(os.path.dirname(os.path.abspath(__file__)),'designs','')
L='ABCD'; G={'A':(0,0),'C':(0,1),'B':(1,1),'D':(1,0)}; IG={v:k for k,v in G.items()}
def maj(a,b,c): return int(a+b+c>=2)
def Gq(x,y,z):
    gx,gy,gz=G[x],G[y],G[z]; return IG[(maj(gx[0],gy[0],gz[0]),maj(gx[1],gy[1],gz[1]))]
INV={'A':'B','B':'A','C':'D','D':'C'}
RETIME={'majority-diagonal':{(60,60):180,(120,120):180},
        'inverter':{(-120,60):0,(-120,-60):0,(60,0):180,(120,0):180},
        'inverter-out':{(60,0):180,(120,0):180}}
def design(struct, retime=None, model='icha', N=20, k=1, latch=True, order=0, seed=0, mix=0.5, iters=1000, extra=None):
    base='inverter' if struct.startswith('inverter') else struct
    d=json.load(open(SRC+f'q_{base}.qcd')); dd=d['design']
    if retime:
        for c in dd['layers'][0]['cells']:
            t=tuple(c['position'])
            if t in RETIME[retime]: c['clock_phase_shift']=RETIME[retime][t]
    ss=dd['simulation_settings']
    if model=='icha':
        ss['selected_simulation_model_id']='icha_model'
        ss['simulation_model_settings']['icha_model']={"model_settings":{"max_iterations":iters,"convergence_tolerance":1e-6,"relative_permitivity":12.9,"update_order":order,"update_seed":seed,"update_mixing":mix,"hold_latch_energy":0.0 if latch else -1.0,"time_substeps":k},
            "clock_generator_settings":{"num_cycles":1,"amplitude_min":0,"amplitude_max":2,"extra_periods":1,"samples_per_input":N}}
    elif model=='bistable':
        ss['selected_simulation_model_id']='bistable'
        ss['simulation_model_settings']['bistable']={"model_settings":{"update_order":order,"hold_latch":latch,"time_substeps":k,"max_iterations":iters},"clock_generator_settings":{"extra_periods":1,"samples_per_input":N,"amplitude_max":2}}
    elif model=='cv':
        ss['selected_simulation_model_id']='coherence_vector'
        ss['simulation_model_settings']['coherence_vector']={"model_settings":{"temperature":0,"max_iterations":1000,"hold_latch":latch},"clock_generator_settings":{"extra_periods":1,"samples_per_input":N,"amplitude_min":0,"waveform":0}}
    if extra: extra(dd)
    return d
def run(name, d, delay=None):
    json.dump(d,open(name+'.qcd','w'))
    r=subprocess.run([Q,'sim','-o',name+'.qcs',name+'.qcd'],capture_output=True,text=True)
    log=r.stdout+r.stderr
    args=[Q,'truth',name+'.qcs']+(['-d',f'Out:{delay}'] if delay is not None else [])
    t=subprocess.run(args,capture_output=True,text=True).stdout.strip().split('\n')
    rows=[l.rstrip('\t').split('\t') for l in t[1:]]
    return rows, log
def score(struct, rows):
    ok=0; bad=[]
    for r in rows:
        ins=r[:-1]; out=r[-1]
        if any(x not in G for x in ins): continue
        exp=Gq(*ins) if 'majority' in struct else INV[ins[0]]
        if out==exp: ok+=1
        else: bad.append(''.join(ins)+'->'+out)
    return ok,bad
def unconv(log):
    m=re.findall(r'[Uu]nconverged[^\n]*',log); return m

def state(p1,p2,th=0.9):
    if p1<-th: return 'A'
    if p1>th: return 'B'
    if p2>th: return 'C'
    if p2<-th: return 'D'
    return None
def decode(qcs, struct, zone_of_out, N):
    import csv
    subprocess.run([Q,'export','-o',qcs+'.csv',qcs],capture_output=True)
    r=list(csv.reader(open(qcs+'.csv'))); h=r[0]; data=[list(map(float,x)) for x in r[1:]]
    col={k:i for i,k in enumerate(h)}
    ins=['Y','X','Z'] if 'majority' in struct else ['In']
    clk=[abs(x[col[f'clock{zone_of_out}']]) for x in data]; mx=max(clk)
    hold=[c<=0.05*mx for c in clk]
    wins=[]; s=None
    for i,hh in enumerate(hold+[False]):
        if hh and s is None: s=i
        if not hh and s is not None: wins.append((s,i)); s=None
    out=[]
    wins=[(a,b) for a,b in wins if a>0 and b<len(data)]
    for a,b in wins:
        st=[state(data[i][col['Out_P1']],data[i][col['Out_P2']]) for i in range(a,b)]
        best=max(set(st),key=st.count); sym=best if best and st.count(best)>=0.8*len(st) else None
        vin=[state(data[a][col[f'{n}_P1']],data[a][col[f'{n}_P2']]) for n in ins]
        out.append((a,vin,sym))
    best=None
    for delay in (0,1):
        rows=[]
        for k,(a,vin,sym) in enumerate(out):
            src=[o for o in out if o[0]<=a-delay*N]
            v = vin if delay==0 else (src[-1][1] if src else [None])
            # with delay, inputs at window start of the period before
            if delay==1:
                prev=[x for x in data if False]
                v=[state(data[max(0,a-N)][col[f'{n}_P1']],data[max(0,a-N)][col[f'{n}_P2']]) for n in ins]
            if None in v: continue
            rows.append(v+[sym if sym else 'NaN'])
        # unique vectors only: keep first occurrence of each input vector
        seen={}; 
        for rr in rows:
            seen.setdefault(tuple(rr[:-1]),rr)
        rows=list(seen.values())
        sc=score(struct,rows)
        if best is None or sc[0]>best[1][0]: best=(delay,sc,len(rows))
    return best
