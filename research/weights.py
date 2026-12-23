from math import factorial as F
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
