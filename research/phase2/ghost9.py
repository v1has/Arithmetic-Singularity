"""Basin of the 9-digit ghost fixed point (h,h,h,0): count charges and numbers, fit polynomial in b."""
import sys; sys.path.insert(0,'..')
from fast import solve; from weights import weight; import numpy as np
from fractions import Fraction as Fr
v={}
for b in range(8,37,2):
    G,nx,dep,rec,lab,per,sz=solve(9,b); h=b//2; i=np.where((G==[h,h,h,0]).all(1))[0][0]; B=np.where(lab==lab[i])[0]
    v[b]=(len(B),sum(weight(tuple(map(int,G[j])),9,b) for j in B)); print(b,"charges",v[b][0],"numbers",v[b][1],"share",v[b][1]/b**9)
