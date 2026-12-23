"""5-digit ghost: basin = {(h,0),(h+1,0),(h,h-1)}, N = 40b^2-80b-10 for even b=2h>=8. Exhaustive over the gap triangle."""
import sys; sys.path.insert(0,'..')
from kap import step, charges, weight_table
from weights import weight
def basin(b):
    h=b//2; pre={}
    for g in charges(5,b): pre.setdefault(step(g,5,b),[]).append(g)
    B={(h+1,0)}; todo=[(h+1,0)]
    while todo:
        for g in pre.get(todo.pop(),[]):
            if g not in B: B.add(g); todo.append(g)
    return B
for b in range(4,202,2):
    h=b//2; B=basin(b); N=sum(weight(g,5,b) for g in B); ok=B=={(h,0),(h+1,0),(h,h-1)}
    assert ok==(b>=8) and (b<8 or N==40*b*b-80*b-10),(b,B,N)
    if b<8: print("small base",b,"basin",sorted(B),"N",N,"formula",40*b*b-80*b-10)
print("exact basin and count: every even b, 8..200")
# independent digit-level brute force, no gap reduction at all
for b in (8,10,12,14):
    import itertools
    tot=0
    def K(D):
        s=sorted(D); lo=hi=0
        for x in s: lo=lo*b+x
        for x in reversed(s): hi=hi*b+x
        n=hi-lo; r=[]
        for _ in range(5): r.append(n%b); n//=b
        return tuple(sorted(r))
    h=b//2; g0=K((0,0,0,0,h+1)); ghost={g0,K(g0)}; assert K(K(g0))==g0
    from math import factorial as F; from collections import Counter
    for D in itertools.combinations_with_replacement(range(b),5):
        x=D
        for _ in range(60): 
            if x in ghost: break
            x=K(x)
        if x in ghost:
            w=120
            for c in Counter(D).values(): w//=F(c)
            tot+=w
    print("digit-level",b,tot,40*b*b-80*b-10); assert tot==40*b*b-80*b-10
