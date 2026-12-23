"""Counterexample family to 'one well': (h,h,h,0) for d=9, b=2h; and generally the 495 family d=3k -> gaps (h^k,0..)."""
import sys; sys.path.insert(0,'..')
from kap import step
for d in range(3,34,3):
    k=d//3; res=[]
    for b in range(4,60,2):
        h=b//2; g=tuple([h]*k+[0]*(d//2-k)); res.append(step(g,d,b)==g)
    print("d",d,"(h^%d,0^%d) fixed for all even b in 4..58:"%(k,d//2-k),all(res))
