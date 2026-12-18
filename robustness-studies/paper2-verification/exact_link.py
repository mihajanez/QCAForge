import sys, math
sys.path.insert(0,'/home/claude/work/qs/validation/exact')
import os; os.environ.setdefault('QCASIM','/home/claude/work/qs/target/release/qca-sim')
import offaxis as o
N=(60.0,0.0); Q0=(78.0,58.0); F=(5.0,60.0)
print("dxQ\tdyQ\tangle_from_vertical\tt\tdriver\texact_Q\texact_F\ticha_Q\ticha_F\t|dP|_Q\t|dP|_F")
for dx,dy in [(0,0),(-3,0),(3,0),(0,-3),(0,3)]:
    Q=(Q0[0]+dx,Q0[1]+dy)
    ang=math.degrees(math.atan2(Q[0]-N[0],Q[1]-N[1]))
    for t in (0.02,0.1):
        for s in 'ABCD':
            qd=o.charges(o.STATES[s])
            pos=[N,Q,F]
            e=o.exact_pair(pos,qd,t); q=o.qcasim_pair(pos,qd,t)
            d=[math.hypot(e[k][0]-q[k][0],e[k][1]-q[k][1]) for k in range(2)]
            print(f"{dx}\t{dy}\t{ang:.1f}\t{t}\t{s}\t{o.direction(*e[0])}\t{o.direction(*e[1])}\t{o.direction(*q[0])}\t{o.direction(*q[1])}\t{d[0]:.3f}\t{d[1]:.3f}",flush=True)
