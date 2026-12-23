"""Ghost survey: starts restricted to z zero inner gaps. usage strata.py d b"""
import sys; sys.path.insert(0,'..')
from fast import stepv; import numpy as np; from collections import Counter
d,b=map(int,sys.argv[1:]); m=d//2; rng=np.random.default_rng(1); well=np.sort(abs(2*np.arange(1,m+1)/(m+1)-1))[::-1]*b/2
found={}
for z in range(1,m+1):
    k=m-z; n=1500
    if k==0: continue
    G=np.zeros((n,m),int); G[:,:k]=-np.sort(-rng.integers(1,b,(n,k)),1)
    # include near-equal and near-centre starts, where thin basins live
    G[:n//2,:k]=np.minimum(b-1,np.maximum(1,-np.sort(-(rng.integers(1,b,(n//2,1))+rng.integers(-1,2,(n//2,k))),1)))
    G[:n//4,:k]=np.minimum(b-1,-np.sort(-(b//2+rng.integers(-1,2,(n//4,k))),1))
    for _ in range(6*b): G=stepv(G,d,b)
    U,c=np.unique(G,axis=0,return_counts=True)
    for g,w in zip(U,c):
        if g[0]==0: continue
        cyc=[tuple(map(int,g))]; x=stepv(np.array([cyc[0]]),d,b)[0]
        while tuple(map(int,x))!=cyc[0] and len(cyc)<300: cyc.append(tuple(map(int,x))); x=stepv(x[None],d,b)[0]
        if any(s[-1]==0 for s in cyc): found.setdefault(min(cyc),[len(cyc),z,0,cyc])[2]+=int(w)
print("d",d,"b",b,"attractors touching the zero-gap boundary:",len(found))
for g,(L,z,w,c) in sorted(found.items(),key=lambda q:q[1][0])[:5]: print("    length",L,"zeros at start",z,"hits",w,c[:4])
