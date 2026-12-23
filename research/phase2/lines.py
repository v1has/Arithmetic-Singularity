"""Which odd d have positive-dimensional families of fixed points through the well?
Near the well digits tie in pairs; each of 2^m tie-breaks gives an exact affine map g->Ag+c(b). Find kernels of I-A compatible with the order cone."""
import itertools, sys
from fractions import Fraction as Fr
def rref(M):
    M=[r[:] for r in M]; piv=[]; r=0
    for c in range(len(M[0])):
        p=next((i for i in range(r,len(M)) if M[i][c]!=0),None)
        if p is None: continue
        M[r],M[p]=M[p],M[r]; d=M[r][c]; M[r]=[v/d for v in M[r]]
        for i in range(len(M)):
            if i!=r and M[i][c]!=0: f=M[i][c]; M[i]=[a-f*b for a,b in zip(M[i],M[r])]
        piv.append(c); r+=1
        if r==len(M): break
    return M[:r],piv
def families(d):
    m=d//2; res=[]
    # digit forms: coefficient vector over g, + const*b(ignored) + unit const
    # G_i = g_i (i<m), g_m-1 ; middle b-1 ; comps b-1-g_i (i=2..m), b-g_1
    up=[[int(j==i) for j in range(m)]+[0,0] for i in range(m)]; up[m-1][m+1]=-1
    dn=[[-int(j==i) for j in range(m)]+[1,-1 if i else 0] for i in range(m)]
    # level value L=(m+1-i)/(m+1) for g_i (i=1..m); comp of g_i has value i/(m+1)
    lev=[]
    for L in range(m,0,-1): i=m-L; j=L-1; lev.append((up[i],dn[j]))   # g_{i+1} has value (m-i)/(m+1)=L ; comp of g_{j+1} value (j+1)/(m+1)=L
    for br in itertools.product((0,1),repeat=m):
        S=[[0]*m+[1,-1]]
        for (u,v),t in zip(lev,br): S+= [u,v] if t==0 else [v,u]
        gap=[[a-c for a,c in zip(S[i],S[d-1-i])] for i in range(m)]
        # g = A g + cb*b + cu ; unknown direction v: v=A v, cone: tied differences >=0
        M=[[Fr(int(i==j)-gap[i][j]) for j in range(m)] for i in range(m)]
        R,piv=rref(M); free=[c for c in range(m) if c not in piv]
        if not free: continue
        # consistency of constants for generic b and unit
        ok=True
        for col in (m,m+1):
            Mx=[r+[Fr(gap[i][col])] for i,r in enumerate(M)]; R2,p2=rref(Mx)
            if m in p2: ok=False if col==m else ok; unit_bad=(col==m+1)
            if m in p2 and col==m+1: ok=False
        if not ok: continue
        basis=[]
        for f in free:
            v=[Fr(0)]*m; v[f]=Fr(1)
            for r,p in zip(R,piv): v[p]=-r[f]
            basis.append(v)
        cone=[[ (u[j]-w[j]) if t==0 else (w[j]-u[j]) for j in range(m)] for (u,w),t in zip(lev,br)]
        rng=range(-4,5) if len(basis)<=3 else range(-1,2)
        for co in itertools.product(rng,repeat=len(basis)):
            if not any(co): continue
            v=[sum(c*bv[j] for c,bv in zip(co,basis)) for j in range(m)]
            ds=[sum(a*x for a,x in zip(c,v)) for c in cone]
            if all(x>=0 for x in ds): res.append((len(free),br,[str(x) for x in v],min(ds)>0)); break
    return res
if __name__=="__main__":
  for d in range(3,28,2):
      R=families(d); print("d",d,"orders with a feasible fixed family:",len(R),"dims",sorted({r[0] for r in R}),R[:2] if d<16 else '')
