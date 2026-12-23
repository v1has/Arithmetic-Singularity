# continuum limit of infall time; strobed flow; 5 digits
from fast import *; import sys, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
def tab(d,b):
    G,nx,dep,rec,lab,per,sz=solve(d,b); M=np.full((b,)*(d//2),-1); M[tuple(G.T)]=dep; return M,G,nx,dep,rec
rng=np.random.default_rng(1); U=np.sort(rng.random((40000,2)),axis=1)[:,::-1]
prev=None
for b in (100,200,400,800,1600):
    M,G,nx,dep,rec=tab(5,b); g=(U*b).astype(int); f=M[g[:,0],g[:,1]]/b
    if prev is not None: print("5-digit tau: base",b,"mean|diff from b/2|",abs(f-prev).mean().round(5),"99%",np.quantile(abs(f-prev),.99).round(4))
    prev=f
    if b==1600: i=dep.argmax(); print("deepest",G[i]/b,dep[i]/b); print("recurrent",G[rec].tolist())
for tag,m4 in (("4-digit",4),):
  prev=None
  for b in (200,400,800,1600):
    M,*_=tab(4,b); g=(U*b).astype(int); f=M[g[:,0],g[:,1]].astype(float)
    if prev is not None: print("4-digit corr with b/2:",b,np.corrcoef(f,prev)[0,1].round(3))
    prev=f
b=800; M,G,nx,dep,rec=tab(5,b)
for k in range(1,13):
    u=nx.copy()
    u0=u.copy()
    for _ in range(k): u=nx[u]
    D=np.abs(G[u]-G[u0]).max(1); print("strobe",k,"median hop",np.median(D),"95%",np.quantile(D,.95),"mean",D.mean().round(1))
