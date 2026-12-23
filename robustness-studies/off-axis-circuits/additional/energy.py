"""Energy dissipated to the bath (coherence-vector model, frozen hold): total of the report in ENERGY.json per clock cycle."""
import json,sys,os,tarfile
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rerun'))
from lib import *
def cv(T,st,P): return ('coherence_vector',{"model_settings":{"temperature":T,"max_iterations":1000,"hold_latch":True,"neighborhood_radius":90.0,"relaxation_time":1.0,"time_step":st,"integration_method":0,"relative_permitivity":12.9},"clock_generator_settings":{"num_cycles":1,"extra_periods":1,"samples_per_input":20,"amplitude_min":0,"amplitude_max":2.0,"waveform":0,"clock_period":P}})
print('circuit','T_K','period_ps','step_fs','correct_Q','bath_meV_per_cycle','clock','neighbours','balance_meV','cycles',sep='\t')
cases=[(k,0.05,10.0,s) for k in ('latch','forward','mirror') for s in (0.1,0.05,0.02)]+[(k,T,10.0,0.05) for k in ('latch','forward') for T in (0,0.10)]+[(k,0.05,P,0.1) for k in ('latch','forward') for P in (20.0,50.0,100.0)]
from concurrent.futures import ThreadPoolExecutor
def run(c):
    k,T,P,st=c; n=f'en_{k}_T{T}_P{P:g}_s{st}.qcd'; d=design(k,model=cv(T,st,P)); json.dump(d,open(n,'w')); q=sim(n)
    r=json.load(tarfile.open(q).extractfile('ENERGY.json')); cy=r['cycles']; N=len(cy)
    seq=d['design']['simulation_settings']['custom_input_sequence']; h,t=table(q); e=expected(k,seq)
    b,cl,nb=(sum(x[f] for x in cy)/N for f in ('bath','clock','neighbours'))
    return k,T,P,st,sum(a[3]==x[1] for a,x in zip(t,e)),f'{b:.5f}',f'{cl:.5f}',f'{nb:.5f}',f'{b+cl+nb:.2e}',N
with ThreadPoolExecutor(2) as ex:
    for x in ex.map(run,cases): print(*x,sep='\t',flush=True)
