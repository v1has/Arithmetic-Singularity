"""Concrete integer witnesses: fixed points at distance ~ const*b from the well, d>=9 odd."""
import sys; sys.path.insert(0,'..')
from fractions import Fraction as Fr
from kap import step
from lines import families, rref
def fixed_particular(d,br,b):
    m=d//2; up=[[int(j==i) for j in range(m)]+[0] for i in range(m)]; up[m-1][m]=-1
    dn=[[-int(j==i) for j in range(m)]+[b-(1 if i else 0)] for i in range(m)]
    lev=[(up[m-L],dn[L-1]) for L in range(m,0,-1)]; S=[[0]*m+[b-1]]
    for (u,v),t in zip(lev,br): S+=[u,v] if t==0 else [v,u]
    gap=[[a-c for a,c in zip(S[i],S[d-1-i])] for i in range(m)]
    return rref([[Fr(int(i==j)-gap[i][j]) for j in range(m)]+[Fr(gap[i][m])] for i in range(m)])
if __name__=="__main__":
  for d in map(int,sys.argv[1:]):
    best=None; m=d//2
    for dim,br,v,strict in families(d):
        v=[Fr(x) for x in v]
        for b in (3000,3001,3002,3003,3004,3005):
            R,p=fixed_particular(d,br,b)
            if m in p: continue
            g0=[Fr(0)]*m
            for r,c in zip(R,p): g0[c]=r[m]
            well=[Fr((m-i)*b,m+1) for i in range(m)]
            f=[c for c in range(m) if c not in p]
            # start from fixed solution with free coords at the well, go along v
            def sol(free):
                g=[Fr(0)]*m
                for c,x in zip(f,free): g[c]=x
                for r,c in zip(R,p): g[c]=r[m]-sum(r[k]*g[k] for k in f)
                return g
            hits=0;far=0
            for t in range(0,4000):
                fr=[Fr(round(well[c]+v[c]/max(abs(x) for x in v)*t)) for c in f]; g=sol(fr)
                if any(x.denominator!=1 for x in g): continue
                g=tuple(int(x) for x in g)
                if all(g[i]>=g[i+1] for i in range(m-1)) and g[-1]>=0 and g[0]<b and step(g,d,b)==g:
                    hits+=1; dist=max(abs(float(x-w)) for x,w in zip(g,well)); far=max(far,dist)
            if hits and (best is None or far>best[0]): best=(round(far,1),b,hits,br)
    print("d",d,"best witness (max distance, base, #fixed points on that ray):",best, "ratio/b",round(best[0]/best[1],4) if best else None)
