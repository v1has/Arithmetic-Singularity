"""Extract the far cycles for d=9 and look for a parametrised family."""
import sys; sys.path.insert(0,'..')
from fast import stepv; import numpy as np; from collections import Counter,defaultdict
def far(d,b,n,T,thr=6,seed=5):
    m=d//2; rng=np.random.default_rng(seed); D=-np.sort(-rng.integers(0,b,(n,d)),1); G=(D-D[:,::-1])[:,:m]
    for _ in range(T): G=stepv(G,d,b)
    G=np.unique(G,axis=0); out={}
    well=np.sort(abs(2*np.arange(1,m+1)/(m+1)-1))[::-1]*b/2
    for g in G:
        c=[tuple(map(int,g))]; x=stepv(np.array([c[0]]),d,b)[0]
        while tuple(map(int,x))!=c[0] and len(c)<200: c.append(tuple(map(int,x))); x=stepv(x[None],d,b)[0]
        r=max(abs(-np.sort(-abs(2*np.array(s)-b)/2)-well).max() for s in c)
        if r>thr: k=c.index(min(c)); out[tuple(c[k:]+c[:k])]=r
    return out
for b in (300,301,302,303,304,305):
    F=far(9,b,2500,1500); print(b,"distinct far cycles",len(F),"periods",Counter(len(c) for c in F),"max r/b",round(max(F.values(),default=0)/b,3))
    if b in (300,301):
        for c,r in sorted(F.items(),key=lambda z:(len(z[0]),z[1]))[:7]: print("   ",round(float(r),1),c)
