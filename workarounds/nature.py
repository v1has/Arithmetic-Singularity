"""Statements that no vocabulary generated.
Arithmetic: behaviours of the 37 chosen and 401 mechanical maps of ../concepts, as truth tables in (k, n), n <= 14.
Relations, maps, permutations: comparisons between graph invariants computed by plain algorithms (counts, degrees, components, reachability)."""
import json, os, numpy as np
from core import *
def domain(name):
    d = {f.__name__: f for f in D.DEV + D.EVAL}[name]()
    if name == 'arithmetic': r = np.arange(d.n); d.base['range'] = ((r[:, None] >= 1) & (r[:, None] < r) & (r >= 3))[None]
    return d
def invariants(R, n):
    R = R[:n, :n]; I = np.eye(n, dtype=bool); T = R.copy()
    for k in range(n): T |= T[:, k:k + 1] & T[k:k + 1]
    U = R | R.T | I
    for k in range(n): U |= U[:, k:k + 1] & U[k:k + 1]
    TT = T | I; o, i = R.sum(1), R.sum(0); return dict(points=n, pairs=int(R.sum()), loops=int(np.trace(R)), mutual=int((R & R.T & ~I).sum() // 2), oneway=int((R & ~R.T).sum()), maxout=int(o.max()), minout=int(o.min()), maxin=int(i.max()), minin=int(i.min()), pieces=len(np.unique(U, axis=0)), strong=len(np.unique(TT & TT.T, axis=0)), reach=int(T.sum()), oncycle=int(np.trace(T)), hops=int(((R.astype(int) @ R) > 0).sum()), distinct=len(np.unique(R, axis=0)))
def pool(d):
    out, seen = [], set()
    def add(t, k, name):
        q = t.sum() / d.project(d.valid, range(k)).sum() if d.name != 'arithmetic' else t.sum() / 88; key = d.key(t)
        if not .04 <= q <= .96 or key in seen: return
        seen.add(key); out.append(dict(key=key, t=pack(d.inst(t, range(k))), arity=k, name=name))
    if d.name == 'arithmetic':
        here = os.path.dirname(os.path.abspath(__file__)) + '/../concepts/results/'
        for f in ('families', 'mechanical'):
            J = json.load(open(here + f + '.json'))
            for fam, v in J['families'].items():
                if v['group'] == 'null': continue
                a = np.array([r for r in v['rows'] if 3 <= r[1] < d.n])
                if len(a) < sum(n - 1 for n in range(3, d.n)): continue
                for b, beh in enumerate(J['behaviours']): t = np.zeros((1, d.n, d.n), bool); t[0, a[:, 0], a[:, 1]] = a[:, 2] >> b & 1; add(t, 2, f'{fam}: {beh}')
        return out
    R = d.base[dict(relations='R', maps='f', permutations='p')[d.name]]; V = [invariants(R[w], d.sizes[w]) for w in range(d.W)]; N = list(V[0]); A = {k: np.array([v[k] for v in V]) for k in N}
    for i, a in enumerate(N):
        for c in range(0, 10): add(A[a] == c, 0, f'{a} = {c}'); add(A[a] >= c, 0, f'{a} >= {c}')
        add(A[a] % 2 == 0, 0, f'{a} even')
        for b in N[i + 1:]: add(A[a] == A[b], 0, f'{a} = {b}'); add(A[a] < A[b], 0, f'{a} < {b}'); add(A[a] > A[b], 0, f'{a} > {b}')
    return out
if __name__ == '__main__':
    import sys, time
    for n in sys.argv[2:]:
        t = time.time(); d = domain(n); P = pool(d); s = Solver(d, d.vocab(), int(sys.argv[1])); r = [s.solve(p['t']) for p in P]; ok = [(q[0], p['name'], q[1]) for p, q in zip(P, r) if q]; print(f'{n}: {len(P)} natural statements, {len(ok)} solved with the full vocabulary, costs {np.bincount([o[0] for o in ok]).tolist()}, {time.time()-t:.0f}s')
        for o in sorted(ok, key=lambda o: o[0])[::max(1, len(ok) // 8)]: print('   ', o)
