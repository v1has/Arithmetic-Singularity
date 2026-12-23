from fast import *; import sys
for d in (3,5,7):
  for b in ([10,11,16,20,21,40,64,100,101,128,160] if d<7 else [10,11,16,20,32,40]):
    G,nx,dep,rec,lab,per,sz=solve(d,b)
    print(d,b,"N",len(G),"rec",rec.sum(),"frac",round(rec.mean(),4),"maxdep",dep.max(),"periods",sorted(per)[-8:],len(per))
