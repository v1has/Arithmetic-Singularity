"""How much of the 9-digit world misses the central well as b grows? Random digit strings (true number-weighted measure).
usage: share9.py d b n"""
import sys; sys.path.insert(0,'..')
import numpy as np; from fast import stepv
d,b,n=map(int,sys.argv[1:]); m=d//2; r=np.random.default_rng(d*b)
D=np.sort(r.integers(0,b,(n,d)),1); G=np.stack([D[:,d-1-i]-D[:,i] for i in range(m)],1)
for _ in range(8*b): G=stepv(G,d,b)
well=np.array([(m-i)*b/(m+1) for i in range(m)]); R=np.zeros(n)
for _ in range(200): R=np.maximum(R,abs(G-well).max(1)); G=stepv(G,d,b)
print(f"d={d} b={b} n={n}: farthest {R.max():.1f} units ({R.max()/b:.4f} b); share ending >12 units away {(R>12).mean():.4f}")
