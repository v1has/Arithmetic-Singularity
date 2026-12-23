"""Share C_b of 4-digit strings reaching the fixed pair (3b/5,b/5), b=5*2^k, k even.
Theory: limits 1033/1125 (k=0 mod 4), 94/125 (k=2 mod 4). Devlin-Zeng (2020) suggested 3/4 (5*2^(4n)) and 15/16 (5*2^(4n+2))."""
import sys; sys.path.insert(0,'..')
import numpy as np
from fast import stepv
def exact(k):
    from fast import solve; from weights import weight
    b=5<<k; G,nx,dep,rec,lab,per,sz=solve(4,b); i=np.where((G==[3*b//5,b//5]).all(1))[0][0]
    x=G[:,0].astype(object); 
    good=np.where(lab==lab[i])[0]; return sum(weight((int(G[j,0]),int(G[j,1])),4,b) for j in good)/b**4
def mc(k,n,seed):
    b=5<<k; r=np.random.default_rng(seed); D=np.sort(r.integers(0,b,(n,4)),1)
    G=np.stack([D[:,3]-D[:,0],D[:,2]-D[:,1]],1)
    for _ in range(6*k+12): G=stepv(G,4,b)
    return ((G[:,0]==3*b//5)&(G[:,1]==b//5)).mean()
k=int(sys.argv[1]); L={0:1033/1125,2:94/125}[k%4]
if k<=8: print("k",k,"b",5<<k,"exact C_b = %.6f"%exact(k),"limit %.6f"%L)
else:
    n=2_000_000; p=np.mean([mc(k,n//4,s) for s in range(4)]); print("k",k,"b",5<<k,"sampled %.5f +- %.5f"%(p,(L*(1-L)/n)**.5),"limit %.6f"%L)
