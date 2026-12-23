"""5-digit normal form. c=b/2, p=|x-c|, r=|y-c|, q=c-p-r. Check exact step and tau ~ (2/3)(max-min)."""
import sys; sys.path.insert(0,'..')
from fast import *
def nf2(p,r,b2):   # doubled integers: p,r,c scaled by 2; b2=b (c doubled)
    c=b2
    P=np.where(p>r,p-2,np.where(p==r,p,r)); R=np.where(p>r,abs(p+r+2-c),np.where(p==r,abs(p+r-c),abs(p+r-2-c)))
    return abs(P),R
def check():
  for b in range(5,140):
      G=simplex(2,b); G=G[G[:,1]>0]
      G=G[~((2*G[:,0]==b)&(2*G[:,1]==b))]; H=stepv(G,5,b)   # (h,h)->(h,1) is the single exception
      P,R=nf2(abs(2*G[:,0]-b),abs(2*G[:,1]-b),b)
      assert (abs(2*H[:,0]-b)==P).all() and (abs(2*H[:,1]-b)==R).all(),b
  print("normal form exact for y>=1 except (h,h), b=5..139")
def tau_limit(p,r):  # c=1 units; returns limit tau in units of c
    p=p.copy();r=r.copy()
    for _ in range(4000):
        m=p+r>1
        if not m.any(): break
        P=np.maximum(p,r); R=abs(p+r-1); p=np.where(m,P,p); r=np.where(m,R,r)
    q=1-p-r; M=np.maximum(np.maximum(p,r),q); m=np.minimum(np.minimum(p,r),q); return 2/3*(M-m)
if __name__=="__main__":
  if sys.argv[1]=="check": check(); sys.exit()
  for b in map(int,sys.argv[1:]):
      G,nx,dep,rec,lab,per,sz=solve(5,b); ok=(G[:,0]>0)&(G[:,1]>0)   # y=0 is a separate stratum: see INVESTIGATION_2.md
      t=tau_limit(abs(2*G[:,0]/b-1),abs(2*G[:,1]/b-1))*b/2; e=(dep-t)[ok]
      print(b,"error dep-tau: mean",e.mean().round(2),"min",e.min().round(2),"max",e.max().round(2),"max/sqrt b",(abs(e).max()/b**.5).round(3), "maxdep-b/3",(dep.max()-b/3).round(2))
  