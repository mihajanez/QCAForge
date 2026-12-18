import csv, itertools
R={}
for l in csv.reader(open('grids.tsv'),delimiter='\t'):
    R[tuple(map(int,l[:4]))]=(int(l[4]),int(l[5]),l[6],l[7])
F0=(5,60); Q0=(78,58); off=list(range(-12,13,3))
figA=[[8,8,3,5,5,6,5,7,7],[8,7,4,5,5,5,5,7,7],[8,8,4,7,6,6,5,6,6],[8,8,7,9,24,7,7,9,8],[9,10,12,24,24,10,10,9,8],[9,10,12,24,24,10,10,10,9],[9,10,10,12,24,10,10,10,9],[9,10,10,10,12,10,9,10,10],[9,10,10,10,10,9,10,10,10]]
figB=[[0,0,0,0,0,0,0,0,4],[1,1,1,1,1,1,1,3,4],[2,3,3,3,3,2,2,3,4],[9,10,24,24,24,10,10,9,8],[9,10,12,24,24,10,10,9,8],[9,9,10,24,24,10,10,9,8],[9,9,10,10,24,10,10,9,8],[9,9,9,10,10,10,10,9,8],[9,9,9,10,10,10,10,9,8]]
def get(k): return R[k][0] if k in R else None
A=[[get((F0[0]+dx,F0[1]+dy,*Q0)) for dx in off] for dy in off]
B=[[get((F0[0]+a,F0[1],Q0[0]+b,Q0[1])) for a in off] for b in off]
Qg=[[get((*F0,Q0[0]+dx,Q0[1]+dy)) for dx in off] for dy in off]
for nm,M,ref in (('A',A,figA),('B',B,figB)):
    print(nm,'same' if M==ref else 'DIFF'); 
    if M!=ref:
        for r1,r2 in zip(M,ref): print(r1,r2)
print('F grid pass',sum(v==24 for r in A for v in r if v is not None),'central',sum(A[i][j]==24 for i in (3,4,5) for j in (3,4,5)))
print('Q grid pass',sum(v==24 for r in Qg for v in r if v is not None),'central',sum(Qg[i][j]==24 for i in (3,4,5) for j in (3,4,5)))
for r in Qg[::-1]: print(r)
print('joint pass',sum(v==24 for r in B for v in r if v is not None))
loc=[get((F0[0]+a,F0[1]+b,Q0[0]+c,Q0[1]+e)) for a,b,c,e in itertools.product((-3,0,3),repeat=4)]
print('local4 pass',sum(v==24 for v in loc if v is not None),'of',sum(v is not None for v in loc))
print('xF', [(x,get((x,60,*Q0)), R.get((x,60,*Q0),(0,0))[1]) for x in range(2,9)])
print('F2 localQ', [((a,b),get((2,60,Q0[0]+a,Q0[1]+b))) for a,b in itertools.product((-3,0,3),repeat=2)])
print('done',len(R))
