import z3,time,sys
s=z3.Solver(); s.set('timeout',15000); a,m,d,x,y=z3.Ints('a m d x y')
def cop(a,m): return z3.ForAll([d],z3.Implies(z3.And(d>1,d<=m,m%d==0),a%d!=0))
t=time.time(); s.add(m>1,a>=0,a<m,cop(a,m),x>=0,x<y,y<m,(a*x)%m==(a*y)%m); print('unbounded coprime => injective:',s.check(),round(time.time()-t,1))
t=time.time(); bad=0; n=0
for M in range(2,25):
    s=z3.Solver(); s.set('timeout',4000); A,X,Y=z3.Ints('A X Y'); s.add(A>=0,A<M,X>=0,X<Y,Y<M,*[z3.Not(z3.And(M%k==0,A%k==0)) for k in range(2,M+1)] if False else [A%k!=0 for k in range(2,M+1) if M%k==0],(A*(Y-X))%M==0); r=s.check(); n+=1; bad+=r!=z3.unsat
    if time.time()-t>30: break
print('bounded m=2..',M,'not proved:',bad,'of',n,round(time.time()-t,1),'s')
