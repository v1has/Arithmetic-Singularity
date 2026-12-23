"""Finite part of the 5-digit theorem. Away from the walls the triple map commutes with translation, so it acts on
differences (d1,d2)=(p-r,r-q) with 2*d1+d2 = b (mod 3). Check every difference state in a box: terminal cycles, and time vs (2/3)*spread."""
def step(d1,d2):
    r=0; p=d1; q=-d2
    if p<r: p,r,q=r,q+1,p-1
    elif p>r: p,r,q=p-1,q-1,r+2
    else: p,r,q=p,q,r
    return (p-r,r-q)
def spread(d1,d2): v=(d1,0,-d2); return max(v)-min(v)
N=240; dep={}; cyc=[]
for a in range(-N,N+1):
    for c in range(-N,N+1):
        path=[];s=(a,c);on={}
        while s not in dep and s not in on: on[s]=len(path); path.append(s); s=step(*s)
        if s not in dep:
            L=path[on[s]:]; cyc.append(L); 
            for x in L: dep[x]=0
            path=path[:on[s]]
        for x in reversed(path): dep[x]=dep[step(*x)]+1
from collections import defaultdict
by=defaultdict(list)
for L in cyc: by[(2*L[0][0]+L[0][1])%3].append((len(L),max(spread(*x) for x in L)))
print("terminal cycles by b mod 3 (length, spread):",dict(by))
e=[dep[(a,c)]-2/3*spread(a,c) for a in range(-N,N+1) for c in range(-N,N+1)]
print("all",(2*N+1)**2,"difference states absorbed; time - (2/3)spread in [%.2f, %.2f]"%(min(e),max(e)))
