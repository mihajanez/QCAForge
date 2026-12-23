import json
from concurrent.futures import ThreadPoolExecutor
from lib import *
def icha(uo,spi,sub=1,latch=True,seed=None):
    ms={"max_iterations":1000,"convergence_tolerance":1e-6,"relative_permitivity":12.9,"update_order":uo,"hold_latch_energy":0.0 if latch else -1.0,"time_substeps":sub}
    if seed is not None: ms['update_seed']=seed
    return ('icha_model',{"model_settings":ms,"clock_generator_settings":{"num_cycles":1,"amplitude_min":0,"amplitude_max":2,"extra_periods":1,"samples_per_input":spi}})
def bist(uo,latch): return ('bistable',{"model_settings":{"update_order":uo,"hold_latch":latch},"clock_generator_settings":{"extra_periods":1,"samples_per_input":20,"amplitude_max":2}})
def cvm(latch): return ('coherence_vector',{"model_settings":{"temperature":0,"max_iterations":1000,"hold_latch":latch},"clock_generator_settings":{"extra_periods":1,"samples_per_input":20,"amplitude_min":0,"waveform":0}})
cases=[]
for uo in range(4):
    for sub in (1,4): cases.append((f'icha_o{uo}_x{sub}',icha(uo,20,sub,True,5 if uo==2 else None)))
for uo in (0,1): cases.append((f'icha_o{uo}_160',icha(uo,160)))
for uo in (0,3): cases.append((f'bist_o{uo}',bist(uo,True)))
cases.append(('cv',cvm(True)))
for uo in (0,1):
    for sub in (1,4): cases.append((f'nolatch_icha_o{uo}_x{sub}',icha(uo,20,sub,False)))
for uo in (0,3): cases.append((f'nolatch_bist_o{uo}',bist(uo,False)))
cases.append(('nolatch_cv',cvm(False)))
jobs=[(k,t,m) for k in ('latch','forward','mirror') for t,m in cases]
def run(j):
    k,t,m=j; name=f'tab_{k}_{t}.qcd'; d=design(k,model=m); json.dump(d,open(name,'w'))
    seq=d['design']['simulation_settings']['custom_input_sequence']; h,r=table(sim(name)); e=expected(k,seq)
    return k,t,sum(a[2]==b[0] for a,b in zip(r,e)),sum(a[3]==b[1] for a,b in zip(r,e))
with ThreadPoolExecutor(2) as ex:
    for res in ex.map(run,jobs): print(*res,sep='\t',flush=True)
