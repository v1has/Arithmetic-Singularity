from kap import *
from collections import Counter
# sanity: brute force d=4,b=10
def K(n,d=4): s=''.join(sorted(str(n).zfill(d))); return int(s[::-1])-int(s)
for d in (2,3,4,5,6):
    for n in range(0,10**d,7 if d<6 else 101):
        s=sorted(map(int,str(n).zfill(d)),reverse=True); g=[s[i]-s[d-1-i] for i in range(d//2)]
        assert int(''.join(map(str,digits_of_K(g,d,10))))==K(n,d)
print("reduction ok")
print("distinct images b=10:",{d:len({K(n,d) for n in range(10**d)}) for d in (2,3,4,5,6)})
# tent law for even d
def tent(g,b): return tuple(sorted((abs(2*x-b) for x in g),reverse=True))
for d in (4,6):
  for b in (10,20,40,64) if d==4 else (10,20,30):
    C=list(charges(d,b)); ok=[step(g,d,b)==tent(g,b) for g in C]; 
    bad=[g for g,o in zip(C,ok) if not o]
    print("tent exact",d,b,sum(ok),len(C),"bad examples",bad[:4],bad[-3:],
      "interior bad:",sum(1 for g in bad if min(g)>0), "maxerr interior", max([max(abs(p-q) for p,q in zip(step(g,d,b),tent(g,b))) for g in bad if min(g)>0] or [0]))
print("4-digit: b, v2, #charges(nonzero), recurrent, ratio, *4^(v2+1), maxdepth, cycles")
for b in list(range(3,42))+[48,64,80,96,128,160]:
    C,nx,dep,att,cyc=analyse(4,b); N=len(C)-1; R=sum(len(c) for c in cyc)-1; v=(b&-b).bit_length()-1
    cs=Counter(len(c) for c in cyc if C[c[0]]!=(0,0))
    fp=[C[c[0]] for c in cyc if len(c)==1 and C[c[0]]!=(0,0)]
    print(b,v,N,R,round(R/N,4),round(R/N*4**(v+1),2),max(dep),dict(cs),fp)
