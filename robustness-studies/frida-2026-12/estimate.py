import json,sys,re
D=sys.argv[1]
T0={'p2/latch8':8,'p2/counter8':8,'p2/counter8m':8,'p3/line':1.7,'p3/line-clocked':1.7,'p3/inverter':2.7,'p3/majority':25,'p3/majority-diagonal':14,
    'p1/line':1,'p1/line-clocked':1,'p1/inverter':2.6,'p1/majority':9,'p1/majority-diagonal':6,'p1/memory-cell':14.5,'p1/ternary-flipflop-reset':128}
def vals(v):
    if isinstance(v,list): return [float(x) for x in v]
    a,b,s=map(float,v.split(':')); n=int(round((b-a)/s))+1; return [a+i*s for i in range(n)]
tot={}
for tsv in sorted(__import__('glob').glob(D+'/0*.tsv')):
    ch=0; mx=0
    for line in open(tsv):
        if line.startswith('#') or not line.strip(): continue
        nm,de,cf,*opt=line.split()
        key=re.sub(r'designs/(p\d/[^.]+?)(_nolatch|_random)?\.qcd',r'\1',de)
        dd=json.load(open(D+'/'+de))['design']['simulation_settings']['simulation_model_settings']['icha_model']
        base={'samples_per_input':dd['clock_generator_settings']['samples_per_input'],'time_substeps':dd['model_settings']['time_substeps'],'update_order':dd['model_settings'].get('update_order',0)}
        c=json.load(open(D+'/'+cf)); axes=[c['x_axis']]+([c['y_axis']] if c['y_axis'] else [])
        grid=[{}]
        for a in axes: grid=[dict(g,**{a['parameter'].split('.')[-1]:v}) for g in grid for v in vals(a['values'])]
        s=0; worst=0
        for g in grid:
            p=dict(base,**{k:v for k,v in g.items() if k in base})
            f=(p['samples_per_input']/20)*(max(p['time_substeps'],1)/4)*(3 if p['update_order']==3 else 1)
            s+=T0[key]*f; worst=max(worst,T0[key]*f)
        ch+=s/3600
        o=' '.join(opt); n=int(re.search(r'-n (\d+)',o).group(1)) if '-n ' in o else None; cpu=int(re.search(r'-c (\d+)',o).group(1))
        tasks=n or max(1,round(len(grid)/(4*cpu)))
        wall=s/(tasks*cpu); 
        mx=max(mx,wall/3600, worst/3600)
        lim=re.search(r'-t (\S+)',o).group(1)
        print(f'{nm:42s} pts {len(grid):5d} core-h {s/3600:6.2f} est.task-wall-h {max(wall,worst)/3600:5.2f} limit {lim}')
    tot[tsv]=ch; print(f'== {tsv.split("/")[-1]} {ch:.1f} core-h, longest task ~{mx:.2f} h\n')
print({k.split('/')[-1]:round(v,1) for k,v in tot.items()}, round(sum(tot.values()),1))
