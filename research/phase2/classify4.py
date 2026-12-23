"""Theorem (4 digits, even b=2^k q, q odd). Non-regular nonzero cycles are exactly:
 q=1 : for each unordered {v,k-v}, 1<=v<=k-1: lengths k and k+2 (k/2 and k/2+1 if v=k/2)
 q=3 : k odd -> one, 3k+3 ; k even -> two, k+1 and 2k+2
 q=5 : k=0 mod 4 -> one, k+1 ; k=2 mod 4 -> one, 2k+2 ; k odd -> none
 q>=7: one of length k+1, through (2^k,0), iff q | 2^k-1 ; else none."""
import sys; sys.path.insert(0,'..')
import numpy as np
from kap import step
from fast import solve
from automaton4 import anomalous
def predict(k,q):
    if q==1: return sorted([k,k+2]*((k-1)//2)+([k//2,k//2+1] if k%2==0 else []))
    if q==3: return [3*k+3] if k%2 else [k+1,2*k+2]
    if q==5: return [] if k%2 else ([k+1] if k%4==0 else [2*k+2])
    return [k+1] if pow(2,k,q)==1 else []
def split(b): k=(b&-b).bit_length()-1; return k,b>>k
def main(lo,hi):
    tot=0
    for b in range(lo,hi+1,2):
        k,q=split(b); G,nx,dep,rec,lab,per,sz=solve(4,b); x,y=G[:,0],G[:,1]; irr=rec&~((y>0)&(abs(2*x-b)!=abs(2*y-b)))&(x>0)
        L=sorted(per[i] for i in np.unique(lab[irr])); assert L==predict(k,q),(b,L,predict(k,q)); tot+=1
        # Hasse-Prichett corollary
        assert (len(per)==2 and max(per)==1)==(q==5 and k%2==1),b
    print("full brute force agrees for",tot,"even bases",lo,"..",hi)
if __name__=="__main__":
    if sys.argv[1]=='brute': main(int(sys.argv[2]),int(sys.argv[3]))
    else:
        n=0
        K=list(map(int,sys.argv[2:]))
        for k in K:
            for q in range(3,2000,2):
                b=q<<k
                if b>12000 and pow(2,k,q)!=1: continue
                if b>60000: continue
                assert sorted(l for l,_ in anomalous(b))==predict(k,q),(k,q); n+=1
        print("jump-map agrees for",n,"further (k,q)")
        for k in (range(2,41) if 1 in K else ()):   # direct iteration at huge bases
            for q in {(1<<k)-1}|{d for d in range(7,400,2) if pow(2,k,d)==1}:
                if q<7: continue
                b=q<<k; s=(1<<k,0); t=s
                for i in range(k+1): t=step(t,4,b)
                assert t==s,(k,q)
        print("explicit (2^k,0) cycles of length k+1 iterated exactly up to b ~ 2^80")
