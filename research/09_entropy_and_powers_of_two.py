"""exact weights + entropy ledger; powers of two; chamber-invariance; slopes"""
from fast import *; from kap import weight_table; from math import factorial as F, log2
def weight(g,d,b):
    # exact number of d-digit strings with gap vector g (runs of equal digits handled)
    m=len(g); tot=0
    def rec(i,top,bot,den,cnt):
        nonlocal tot
        if i==m:
            if g[-1]==0: tot+=cnt*F(d)//(den*F(top+bot+(d%2)))       # everything inside merged
            elif d%2:
                tot+=cnt*F(d)//(den*F(top+1)*F(bot))+cnt*F(d)//(den*F(top)*F(bot+1))+cnt*(g[-1]-1)*F(d)//(den*F(top)*F(bot))
            else: tot+=cnt*F(d)//(den*F(top)*F(bot))
            return
        k=g[i-1]-g[i]
        if g[i-1]==0: return rec(i+1,top+1,bot+1,den,cnt)
        if k==0: return rec(i+1,top+1,bot+1,den,cnt)
        rec(i+1,top+1,1,den*F(bot),cnt); rec(i+1,1,bot+1,den*F(top),cnt)
        if k>1: rec(i+1,1,1,den*F(top)*F(bot),cnt*(k-1))
    rec(1,1,1,1,b-g[0]); return tot
for d,b in ((2,10),(3,10),(4,10),(5,10),(6,10),(7,8),(8,6),(9,5)):
    T=weight_table(d,b); assert all(weight(g,d,b)==w for g,w in T.items()) and sum(T.values())==b**d
print("weight formula exact")
def H(M): p=M[M>0]/M.sum(); return float(-(p*np.log2(p)).sum())
for d,b in ((4,10),(4,40),(4,41),(5,10),(5,40),(5,160),(7,24)):
    G,nx,dep,rec,lab,per,sz=solve(d,b); M=np.array([weight(tuple(map(int,g)),d,b) for g in G],float); h=[d*log2(b),H(M)]
    for _ in range(dep.max()): N=np.zeros_like(M); np.add.at(N,nx,M); M=N; h.append(H(M))
    s=max(1,len(h)//12); print(d,b,"bits by step",[round(x,2) for x in h[:4]],"...every",s,[round(x,2) for x in h[::s]],"end",round(h[-1],3))
    if (d,b)==(4,10): 
        W=np.array([weight(tuple(map(int,g)),d,b) for g in G]); print("numbers by steps to 6174 (gap depth+1):",[int(W[(dep==k)&(G[:,0]>0)].sum()) for k in range(7)])
for k in range(3,11):
    b=2**k; per=solve(4,b)[5]; print("2^%d"%k,sorted(per,reverse=True))
