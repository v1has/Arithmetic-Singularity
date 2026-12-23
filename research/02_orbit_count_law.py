import sys; from fast import *; from collections import Counter
from math import comb
print("== theorem check + anomalies, 4 digits, b<=400")
an={}
for b in range(4,401):
    G,nx,dep,rec,lab,per,sz=solve(4,b); v=(b&-b).bit_length()-1; q=b>>v
    x,y=G[:,0],G[:,1]; A=abs(2*x-b);B=abs(2*y-b); H=G[nx]
    reg=(y>0)&(A!=B); wall=(y>0)&(A==B)&(A>0); 
    assert (H[reg,0]==np.maximum(A,B)[reg]).all() and (H[reg,1]==np.minimum(A,B)[reg]).all()
    assert (H[wall,0]==A[wall]+1).all() and (H[wall,1]==A[wall]-1).all()
    # regular cycles = cycles that never touch y=0 or A==B
    anom=0; ps=[]
    for i,p in enumerate(per):
        st=rec&(lab==i)
        if G[st].max()==0: continue
        if not reg[st].all(): anom+=p; ps.append(p)
    tot=rec.sum()-1
    assert tot-anom==comb((q-1)//2,2),(b,tot,anom)
    if anom: an[b]=ps
print("LAW regular recurrent = C((q-1)/2,2): holds for all 4<=b<=400")
print("bases with anomalous cycles:",an)
print("nonzero attractor is a single fixed point:",[b for b in range(4,401) if (lambda r:len(r[5])==2 and max(r[5])==1)(solve(4,b))])
