"""Closed form for 5-digit falling time. triple (p,r,q), c=b/2. Excludes only the 3 ghost charges and zero."""
import sys; sys.path.insert(0,'..')
from fast import *; from triple import tau_limit
for b in map(int,sys.argv[1:]):
    G,nx,dep,rec,lab,per,sz=solve(5,b); h=b//2
    ok=(G[:,0]>0)
    if b%2==0: ok&=~(((G[:,1]==0)&((G[:,0]==h)|(G[:,0]==h+1)))|((G[:,0]==h)&(G[:,1]==h-1)))
    p,r=abs(2*G[:,0]/b-1),abs(2*G[:,1]/b-1); e=dep-tau_limit(p,r)*b/2; e=e[ok]; g=G[ok]
    core=(p+r<=1)[ok]&(g[:,1]>0)
    i=abs(e).argmax(); print(b,"all: max|err|",abs(e).max().round(2),"at",g[i],"/sqrt b",(abs(e).max()/b**.5).round(3)," core p+r<=c: min,max",e[core].min().round(2),e[core].max().round(2),"mean",e[core].mean().round(2))
