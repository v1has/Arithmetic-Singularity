"""5 digits, even bases: the 'ghost' 2-cycle (b/2+1,0) <-> (b/2,b/2-1) at the centre of the four wells."""
from fast import *; from weights import weight
worst=0; big=0
for b in range(8,261):
    G,nx,dep,rec,lab,per,sz=solve(5,b); st=[tuple(map(int,g)) for g in G]; ix={g:i for i,g in enumerate(st)}
    gh=-1
    if b%2==0:
        i,j=ix[(b//2+1,0)],ix[(b//2,b//2-1)]; assert nx[i]==j and nx[j]==i,b; gh=lab[i]
        if b in (10,20,40,80,160,260):
            W=np.array([weight(g,5,b) for g in st],float); print(b,"ghost captures share of numbers",W[lab==gh].sum()/W.sum(),"charges",(lab==gh).sum(),"of",len(G))
    R=G[rec&(lab!=gh)&(G[:,0]>0)]; big=max(big,len(R))
    if len(R): c=-np.sort(-abs(2*R-b)/2,1); worst=max(worst,abs(c-b/6).max())
print("excluding ghost: worst distance from well",worst,"lattice units; largest attractor",big,"states; bases 8..260")
