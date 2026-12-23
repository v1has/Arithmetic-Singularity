"""Theorem: b=2^k, k>=2, 4 digits: one A-cycle & one B-cycle per unordered {v,k-v}; lengths k,k+2 (halved if v=k/2). total k^2-1 states."""
import sys; sys.path.insert(0,'..')
from kap import step
from fast import solve
def A(k,v): return (2**v+1,2**v-1)
def B(k,j): return (2**j,0)
def run(s,b):
    c=[s]; x=step(s,4,b)
    while x!=s and len(c)<10*b.bit_length(): c.append(x); x=step(x,4,b)
    return c if x==s else None
for k in range(2,61):
    b=2**k; seen=set(); L=[]
    for f in (A,B):
        for v in range(1,k):
            s=f(k,v); c=run(s,b); assert c is not None,(k,f.__name__,v)
            # leg structure
            t=s
            leg=(k-v) if f is A else (k-v+1)
            for _ in range(leg): t=step(t,4,b)
            assert t==f(k,k-v),(k,f.__name__,v,t)
            if s not in seen: L.append(len(c)); seen|=set(c)
    exp=sorted([k,k+2]*((k-1)//2)+([k//2,k//2+1] if k%2==0 else [])); assert sorted(L)==exp and len(seen)==k*k-1,(k,L)
    if k<=11: assert sorted(p for p in solve(4,b)[5])==sorted(L+[1]),k
print("explicit cycles verified k=2..60; they are ALL cycles for k=2..11")
