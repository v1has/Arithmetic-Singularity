from fast import *; from math import comb
print("even d=6,8: recurrent by odd base")
for d,bs in ((6,[7,9,11,13,15,17,21,25,31,35,41,10,14,18,22,26,30,34,20,28,40,50]),(8,[9,11,13,15,17,19,21,23,10,14,18,22])):
  for b in bs:
    G,nx,dep,rec,lab,per,sz=solve(d,b); v=(b&-b).bit_length()-1;q=b>>v
    print(d,b,"q",q,"rec",rec.sum(),"C",comb((q-1)//2,d//2),comb((q+1)//2,d//2),"frac",round(rec.mean(),4),"maxdep",dep.max(),"per",sorted(set(per)),len(per))
print("odd d infall scaling")
for d,bs in ((3,[200,1000,3000]),(5,[200,400,800,1600]),(7,[40,60,80,120,160]),(9,[16,20,30,40,50])):
  for b in bs:
    G,nx,dep,rec,lab,per,sz=solve(d,b); print(d,b,"maxdep/b",round(dep.max()/b,4),"mean/b",round(dep.mean()/b,4),"rec",rec.sum(),sorted(per))
