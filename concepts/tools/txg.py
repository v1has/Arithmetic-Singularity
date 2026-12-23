import sys,math,time,pandas as pd,warnings; warnings.filterwarnings('ignore')
from txgraffiti.graffiti3.graffiti3 import Graffiti3
rows=[]
for m in range(2,17):
    for a in range(1,m):
        for c in (0,1):
            f=[(a*x+c)%m for x in range(m)]
            rows.append(dict(a=a,c=c,m=m,image=len(set(f)),fixed=sum(f[x]==x for x in range(m)),gcd_am=math.gcd(a,m),gcd_bm=math.gcd((a-1)%m,m)))
d=pd.DataFrame(rows)
for w in (True,False):
    x=d.assign(all_maps=True, translated=d.c==1) if w else d.drop(columns=['gcd_am','gcd_bm']).assign(all_maps=True, translated=d.c==1); t=time.time(); g=Graffiti3(x.copy()); r=g.conjecture(['image'],mode='fast',show=False) if True else None
    C=r.conjectures; print('WITH gcd' if w else 'WITHOUT gcd',round(time.time()-t,1),'s',len(C)); [print('   ',str(c)[:170],'touch',getattr(c,'touch_count',None)) for c in C[:7]]
