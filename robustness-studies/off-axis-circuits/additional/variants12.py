"""12-cell loops around a 3 x 3 cell square: correct M and Q cycles of 24."""
import json,copy,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rerun'))
from lib import *
from concurrent.futures import ThreadPoolExecutor
def icha(uo,spi,sub,latch): return ('icha_model',{"model_settings":{"max_iterations":1000,"convergence_tolerance":1e-6,"relative_permitivity":12.9,"update_order":uo,"hold_latch_energy":0.0 if latch else -1.0,"time_substeps":sub,**({"update_seed":5} if uo==2 else {})},"clock_generator_settings":{"num_cycles":1,"amplitude_min":0,"amplitude_max":2,"extra_periods":1,"samples_per_input":spi}})
def bist(uo): return ('bistable',{"model_settings":{"update_order":uo,"hold_latch":True},"clock_generator_settings":{"extra_periods":1,"samples_per_input":20,"amplitude_max":2}})
def cvm(): return ('coherence_vector',{"model_settings":{"temperature":0,"max_iterations":1000,"hold_latch":True},"clock_generator_settings":{"extra_periods":1,"samples_per_input":20,"amplitude_min":0,"waveform":0}})
cases=[(f'icha_o{u}_20x1_nolatch',icha(u,20,1,False)) for u in range(4)]+[(f'icha_o{u}_160x1_nolatch',icha(u,160,1,False)) for u in (0,1)]
cases+=[(f'icha_o{u}_20x{s}',icha(u,20,s,True)) for s in (1,4,8) for u in range(4)]+[(f'bist_o{u}',bist(u)) for u in (0,3)]+[('cv',cvm())]
def run(j):
    k,t,m=j; n=f'v12_{k}_{t}.qcd'; d=json.load(open(k+'12.qcd')); st=d['design']['simulation_settings']
    for c in d['design']['layers'][0]['cells']:
        if c.get('label')=='M': c['typ']=2
        if c.get('label')=='T': c.pop('label')
    st['selected_simulation_model_id']=m[0]; st['simulation_model_settings'][m[0]]=m[1]
    json.dump(d,open(n,'w')); h,r=table(sim(n)); kind='latch' if k=='latch' else 'forward'
    e=expected(kind,st['custom_input_sequence']); iM,iQ=h.index('M'),h.index('Q')
    q=''.join(x[iQ] or '-' for x in r); ms=''.join(x[iM] or '-' for x in r)
    return k,t,sum(a[iM]==b[0] for a,b in zip(r,e)),sum(a[iQ]==b[0] for a,b in zip(r,e)),sum(a[iQ]==S0Q(b[0]) for a,b in zip(r,e)),ms,q
S0Q=lambda s: IG[S0(G[s])] 
print('design','settings','M correct','Q=M','Q=S0(M)','M seq','Q seq',sep='\t')
with ThreadPoolExecutor(2) as ex:
    for x in ex.map(run,[(k,t,m) for k in ('latch','counter') for t,m in cases]): print(*x,sep='\t',flush=True)
