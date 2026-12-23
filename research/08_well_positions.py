"""Odd digit counts: do ALL recurrent non-zero states sit O(1) lattice units from the predicted centre? usage 08_well_positions.py d bmin bmax"""
import sys; from fast import *
d,b0,b1=map(int,sys.argv[1:]); m=d//2; worst=(0,0); mx=(0,0); far=[]
for b in range(b0,b1+1):
    G,nx,dep,rec,lab,per,sz=solve(d,b); R=G[rec]; R=R[R.max(1)>0]
    c=abs(2*R-b)/2; c=-np.sort(-c,1)                       # chamber coords, lattice units
    t=np.sort([abs(2*(i+1)/(m+1)-1)*b/2 for i in range(m)])[::-1]
    dist=abs(c-t).max(1).max() if len(R) else 0
    if dist>worst[0]: worst=(round(float(dist),2),b)
    if len(R)>mx[0]: mx=(len(R),b)
    if dist>6: far.append((b,round(float(dist),1)))
print("d",d,"b",b0,b1,"worst distance (lattice units)",worst,"largest attractor",mx,"bases with dist>6:",far[-12:],len(far))
