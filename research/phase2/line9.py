"""9 digits: (x,2x-b,3x-2b,b-x) is fixed iff (4b-1)/5 <= x <= (5b-1)/6 (b>=4)."""
import sys; sys.path.insert(0,'..')
from kap import step
from fast import solve
import numpy as np
for b in range(4,700):
    F=[x for x in range(1,b) if min(2*x-b,3*x-2*b,b-x)>=1 and x>=2*x-b>=3*x-2*b>=b-x and step((x,2*x-b,3*x-2*b,b-x),9,b)==(x,2*x-b,3*x-2*b,b-x)]
    P=[x for x in range(1,b) if 5*x>=4*b-1 and 6*x<=5*b-1]; assert F==P,(b,F,P)
print("9-digit fixed line verified b=4..699; counts at 10,100,300,699:",[len([x for x in range(1,b) if 5*x>=4*b-1 and 6*x<=5*b-1]) for b in (10,100,300,699)])
for b in (10,20,30,38):
    G,nx,dep,rec,lab,per,sz=solve(9,b); print("all 9-digit fixed gaps, base",b,G[(nx==np.arange(len(nx)))].tolist())
