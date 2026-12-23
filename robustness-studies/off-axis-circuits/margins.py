import tarfile, json, sys, numpy as np
def load(p):
    t=tarfile.open(p); meta=json.load(t.extractfile('METADATA.json')); des=json.load(t.extractfile('DESIGN.json'))
    mar=json.load(t.extractfile('MARGINS.json')); raw=np.frombuffer(t.extractfile('DATA.bin').read(),'<f8')
    ns=meta['num_samples']; clocks=raw[:4*ns].reshape(4,ns)
    return des,meta,mar,clocks
for p in sys.argv[1:]:
    des,meta,mar,clocks=load(p)
    cells=des['layers'][0]['cells']
    out=[]
    for m in mar:
        c=cells[m['index']['cell']]; lab=c.get('label') or str(m['index'])
        if lab in ('X','Z'): continue
        z=int(round(c['clock_phase_shift']/90))%4
        cl=clocks[z]; hi,lo=cl.max(),cl.min(); hold=cl>hi-(hi-lo)*0.05
        v=np.array([x if x is not None else np.nan for x in m['margins']])[hold]
        v=v[np.isfinite(v)]*1000  # ueV
        out.append(f"{lab}: min {v.min():.1f} med {np.median(v):.1f}")
    print(p.split('_m.')[0], ' | '.join(out))
