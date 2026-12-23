"""4 digits, b=2^k q, q>1 odd: anomalous (non-regular) cycles from a jump map on borrow-line states. Compared with brute force."""
import sys; sys.path.insert(0,'..')
from kap import step
from fast import solve
from collections import defaultdict
def v2(n): return (n&-n).bit_length()-1
def fold(s,b): s%=2*b; s=min(s,2*b-s); return b-s      # class s -> gap x
def jump(st,b,k,q):
    """st=('A',alpha) means gaps (alpha+1,alpha-1); ('B',x) means (x,0). returns (next line state, steps) or None if it becomes a regular orbit."""
    typ,x=st
    s1,s2=(b-x-1,b-x+1) if typ=='A' else (None,None)
    pre=0
    if typ=='B':
        M=max(x-1,b-x); s1,s2=b-M,1+M; pre=1        # (M,b-1-M)
    # earliest i>=0 with 2^i s = b (zero gap) or 2^{i+1}(s1±s2)=0 mod 2b (equal widths)
    for i in range(k+2):
        a,c=pow(2,i)*s1%(2*b),pow(2,i)*s2%(2*b)
        ga,gc=fold(a,b),fold(c,b)
        if min(ga,gc)==0: return (('B',max(ga,gc)),pre+i) if max(ga,gc) else None
        al,be=abs(2*ga-b),abs(2*gc-b)
        if al==be: return (('A',al),pre+i+1) if al else (('X',0),0)
    return None
def anomalous(b):
    k=v2(b); q=b>>k; img=set(); 
    # after one jump the states are few: seed from every line state
    states=[('A',a) for a in range(2 if b%2==0 else 1,b-1,2 if b%2==0 else 2)]+[('B',x) for x in range(1,b)]
    nxt={s:jump(s,b,k,q) for s in states}
    seen={};cyc=[]
    for s in states:
        path=[];u=s
        while u is not None and u in nxt and u not in seen: seen[u]=s; path.append(u); r=nxt[u]; u=r[0] if r else None
        if u in path: 
            loop=path[path.index(u):]; cyc.append((sum(nxt[w][1] for w in loop),loop))
    return cyc
if __name__=="__main__":
    bad=0; tab=defaultdict(dict)
    for b in range(6,361):
        k=v2(b);q=b>>k
        if q==1 or b%2: continue
        G,nx,dep,rec,lab,per,sz=solve(4,b); x,y=G[:,0],G[:,1]; reg=(y>0)&(abs(2*x-b)!=abs(2*y-b))
        import numpy as np
        L=sorted(p for i,p in enumerate(per) if G[rec&(lab==i)].max()>0 and not reg[rec&(lab==i)].all())
        A=sorted(l for l,_ in anomalous(b)); assert A==L,(b,A,L)
    print("jump map reproduces every anomalous cycle, even b<=360, q>1")
    for q in range(3,70,2):
        row=[]
        for k in range(1,13):
            b=q<<k
            if b>20000: break
            c=anomalous(b)
            if c: row.append((k,sorted(l for l,_ in c)))
        o=1; 
        while pow(2,o,q) not in (1,q-1): o+=1
        if row: print("q",q,"ord(2 mod ±)",o,"+" if pow(2,o,q)==1 else "-",row)
    for b in (20,56,240): print(b,anomalous(b))
