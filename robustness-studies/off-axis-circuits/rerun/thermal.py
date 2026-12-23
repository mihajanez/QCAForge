import json, sys
from concurrent.futures import ThreadPoolExecutor
from lib import *
def cv(T,gmin,frozen,step=0.1):
    return ('coherence_vector',{"model_settings":{"temperature":T,"max_iterations":1000,"hold_latch":frozen,"neighborhood_radius":90.0,"relaxation_time":1.0,"time_step":step,"integration_method":0,"relative_permitivity":12.9},
             "clock_generator_settings":{"num_cycles":1,"extra_periods":1,"samples_per_input":20,"amplitude_min":gmin,"amplitude_max":2.0,"waveform":0,"clock_period":10.0}})
cases=[('frozen',T,0,0.1) for T in (0,0.05,0.10,0.25)]+[('relax',0,g,0.1) for g in (0,1e-4,1e-3,1e-2)]+[('relax',T,g,0.1) for T in (0.05,0.10) for g in (0,1e-3)]
cases+=[('frozen',0.10,0,0.05),('frozen',0.25,0,0.05),('relax',0,1e-4,0.05),('relax',0,1e-3,0.05)]
def run(c):
    h,T,g,st=c; name=f'cv_{h}_T{T}_g{g}_s{st}.qcd'
    d=design('forward',model=cv(T,g,h=='frozen',st)); json.dump(d,open(name,'w'))
    seq=d['design']['simulation_settings']['custom_input_sequence']
    hd,r=table(sim(name)); e=expected('forward',seq)
    return c,sum(a[2]==b[0] for a,b in zip(r,e)), sum(a[3]==b[1] for a,b in zip(r,e)), sum(a[2] is None or a[3] is None for a in r)
with ThreadPoolExecutor(8) as ex:
    for res in ex.map(run,cases): print(*res,sep='\t',flush=True)
