import time, math, importlib.metadata as im
t=time.time()
import sympy as sp
x,a,n=sp.symbols('x a n',integer=True,positive=True)
print('sympy', sp.__version__, '| gcd(a*n,n) ->', sp.gcd(a*n,n), '| solves 6x=4 mod 10:', sp.ntheory.residue_ntheory.primitive_root(23), '| linear congruence', __import__('sympy.ntheory.modular',fromlist=['x']).solve_congruence((2,3),(3,5)), '| periods', sp.n_order(3,40), round(time.time()-t,1),'s')
t=time.time()
import concepts
N=range(2,31); P=[(k,n) for n in range(2,13) for k in range(1,n)]
props={'k divides n':lambda k,n:n%k==0,'coprime':lambda k,n:math.gcd(k,n)==1,'kx a permutation':lambda k,n:len({k*x%n for x in range(n)})==n,'x+k one cycle':lambda k,n:n//math.gcd(k,n)==n,'0 the only fixed point of kx':lambda k,n:sum(k*x%n==x for x in range(n))==1,'k-1 coprime to n':lambda k,n:math.gcd(k-1,n)==1}
d=concepts.Definition()
for p in P: d.add_object(str(p),[q for q,f in props.items() if f(*p)])
c=concepts.Context(*d); print('FCA concepts', im.version('concepts'), 'lattice of', len(c.lattice),'; closure of "coprime":', c.intension(c.extension(['coprime'])), '; of "0 the only fixed point":', c.intension(c.extension(['0 the only fixed point of kx'])), round(time.time()-t,1),'s')
t=time.time()
import stitch_core
prog=['(all (lam (imp (and (div $0 k) (div $0 n)) (one $0))))','(all (lam (imp (and (div $0 n) (div $0 (dec k))) (one $0))))','(not (all (lam (imp (and (div $0 k) (div $0 (inc n))) (one $0)))))']
r=stitch_core.compress(prog,iterations=1,max_arity=2,silent=True) if True else None
print('stitch', im.version('stitch_core'), [str(a) for a in r.abstractions], r.rewritten, round(time.time()-t,2),'s')
