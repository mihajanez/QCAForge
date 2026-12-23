import os,json,copy,math,subprocess,concurrent.futures as cf,os,re
Q=os.environ.get('QCASIM_BIN','qca-sim'); base=json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','latch_m.qcd')))
os.makedirs('map',exist_ok=True)
def mk(name,x,y,seq=(0,1,2,3)):
    d=copy.deepcopy(base); L=d['design']['layers'][0]; c=L['cells']
    a=copy.deepcopy(c[0]); a['position']=[0,0]; a['label']='X'
    b=copy.deepcopy(c[6]); b['position']=[x,y]; b['clock_phase_shift']=90; b['label']='Q'
    L['cells']=[a,b]; d['design']['simulation_settings']['custom_input_sequence']=[[s] for s in seq]
    f=f'map/{name}'; json.dump(d,open(f+'.qcd','w')); return f
def run(a):
    n,x,y=a; f=mk(n,x,y); subprocess.run([Q,'sim','-o',f+'.qcs',f+'.qcd'],capture_output=True)
    r=subprocess.run([Q,'truth',f+'.qcs'],capture_output=True,text=True); 
    return n,(r.stdout or r.stderr)
jobs=[]
t=-45.
while t<=45: jobs.append((f't{t}',60*math.cos(math.radians(t)),60*math.sin(math.radians(t)))); t+=2.5
for d in (50,52.5,55,60,65,70,75,80,85): jobs.append((f'S1_{d}',d*math.cos(math.radians(22.5)),d*math.sin(math.radians(22.5))))
for d in (73,75,76,77,80): jobs.append((f'S0_{d}',d,0))
jobs+=[('QF_ref',-73,2),('QF_x2',-76,2),('FM_ref',-5,-60),('NQ_ref',18,58),('NQ_145',15,58),('NQ_164',18,61),('NQ_181',18,55),('NQ_199',21,58)]
with cf.ThreadPoolExecutor(2) as ex:
    for n,o in ex.map(run,jobs):
        rows=re.findall(r'^([ABCD])\s+(\S+)',o,re.M); print(n,' '.join(a+b for a,b in rows) or o[:300])
