"""Size scaling of the forward counter: all lengths x s, relative permittivity e, energies x k=(1/s)(12.9/e), times x 1/k (coherence vector)."""
import json,copy,sys,os
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','rerun'))
from lib import *
def scaled(s,eps,model):
    d=design('forward',model=model)
    for c in d['design']['layers'][0]['cells']: c['position']=[p*s for p in c['position']]
    a=d['design']['cell_architectures']['tri_state_60']
    a['side_length']*=s; a['dot_diameter']*=s; a['dot_positions']=[[x*s,y*s] for x,y in a['dot_positions']]
    return d
def cv(T,k,s,eps): return ('coherence_vector',{"model_settings":{"temperature":T,"max_iterations":1000,"hold_latch":True,"neighborhood_radius":90.0*s,"relaxation_time":1.0/k,"time_step":0.1/k,"integration_method":0,"relative_permitivity":eps},"clock_generator_settings":{"num_cycles":1,"extra_periods":1,"samples_per_input":20,"amplitude_min":0,"amplitude_max":2.0*k,"waveform":0,"clock_period":10.0/k}})
def icha(k,eps): return ('icha_model',{"model_settings":{"max_iterations":1000,"convergence_tolerance":1e-6,"relative_permitivity":eps,"update_order":0,"hold_latch_energy":0.0,"time_substeps":4},"clock_generator_settings":{"num_cycles":1,"amplitude_min":0,"amplitude_max":2*k,"extra_periods":1,"samples_per_input":20}})
for s,eps in ((0.5,12.9),(1/30,1.0)):
    k=12.9/eps/s
    for tag,m in [('icha',icha(k,eps))]+[(f'cv T={T*k:.3g} K',cv(T*k,k,s,eps)) for T in (0.10,0.25)]:
        n=f'sc_{s:.3f}_{tag.replace(" ","_").replace("=","")}.qcd'; d=scaled(s,eps,m); json.dump(d,open(n,'w'))
        seq=d['design']['simulation_settings']['custom_input_sequence']; h,r=table(sim(n)); e=expected('forward',seq)
        print(f'pitch {60*s:.3g} nm eps {eps} k={k:.4g}',tag,sum(a[2]==b[0] for a,b in zip(r,e)),sum(a[3]==b[1] for a,b in zip(r,e)),sum(a[3] is None for a in r[:24]),flush=True)
