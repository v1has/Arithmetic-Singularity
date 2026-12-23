"""Popper tasks from x -> ax+c mod m. Background: divides, order, numerals. The words gcd, coprime and prime are absent."""
import os,sys
N=16
def cyc(a,c,m):
    f=[(a*x+c)%m for x in range(m)]; s=set(range(m))
    for _ in range(m): s={f[x] for x in s}
    return len(set(f)),len(s),sum(f[x]==x for x in range(m))
def write(d,name,pos,neg,bk,bias):
    os.makedirs(d,exist_ok=True)
    open(d+'/exs.pl','w').write('\n'.join([f'pos({name}({",".join(map(str,p))})).' for p in pos]+[f'neg({name}({",".join(map(str,p))})).' for p in neg]))
    open(d+'/bk.pl','w').write(bk); open(d+'/bias.pl','w').write(bias)
num=range(0,N+1)
bk='\n'.join([f'div({d},{n}).' for d in num for n in num if (d and n%d==0)]+[f'gt1({n}).' for n in num if n>1]+['one(1).','zero(0).'])+'\n'+'\n'.join(f'succ_({n},{n+1}).' for n in range(N))
nd=bk+'\n'+'\n'.join(f'ndiv({d},{n}).' for d in range(1,N+1) for n in num if n%d)
P=[(a,m) for m in range(2,N+1) for a in range(m)]
B='body_pred(div,2).\nbody_pred(gt1,1).\nbody_pred(one,1).\nbody_pred(zero,1).\nbody_pred(succ_,2).\n'
def task(d,name,t,bk=bk,extra=''):
    write(d,name,[p for p in P if t(*p)],[p for p in P if not t(*p)],bk,f'head_pred({name},2).\n'+B+extra)
b=sys.argv[1]
task(b+'/lossy','lossy',lambda a,m:cyc(a,0,m)[0]<m)            # needs: common divisor > 1
task(b+'/perm','perm',lambda a,m:cyc(a,0,m)[0]==m)             # needs: coprime (a negation inside)
task(b+'/perm_nd','perm',lambda a,m:cyc(a,0,m)[0]==m,nd,'body_pred(ndiv,2).\n')
task(b+'/moving','moving',lambda a,m:cyc(a,0,m)[1]>1,nd,'body_pred(ndiv,2).\n')  # not every prime of m divides a
cop=nd+'\n'+'\n'.join(f'cop({a},{m}).' for a in num for m in num if __import__('math').gcd(a,m)==1)
task(b+'/moving_cop','moving',lambda a,m:cyc(a,0,m)[1]>1,cop,'body_pred(ndiv,2).\nbody_pred(cop,2).\n')
task(b+'/perm_cop','perm',lambda a,m:cyc(a,0,m)[0]==m,cop,'body_pred(ndiv,2).\nbody_pred(cop,2).\n')
