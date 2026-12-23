"""5-digit cycles by b mod 6 in triple coordinates (deviation*6)."""
import sys; sys.path.insert(0,'..')
from fast import *; from collections import defaultdict
T=defaultdict(set); first={}
for b in range(5,320):
    G,nx,dep,rec,lab,per,sz=solve(5,b); cyc={}
    for i in np.where(rec)[0]:
        x,y=map(int,G[i]); 
        if x: cyc.setdefault(int(lab[i]),[]).append((6*abs(2*x-b)//2-b, 6*abs(2*y-b)//2-b))   # 6p-b, 6r-b  (=0 at well)
    sig=tuple(sorted(tuple(sorted(v)) for v in cyc.values() if min(abs(a)+abs(c) for a,c in v)<b*.9))
    T[b%6].add(sig); first.setdefault((b%6,sig),[b,b]); first[(b%6,sig)][1]=b
for (m,s),(lo,hi) in sorted(first.items()): print("b mod 6 =",m,"bases",lo,"..",hi,"cycle lengths",[len(c) for c in s],s if hi>300 else '')
