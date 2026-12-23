"""Checks: engine against plain evaluation, words against direct definitions, no leakage, methods find a planted word."""
import itertools, sys, numpy as np
from methods import *
r = np.random.default_rng(0); n = 0
for mk in D.DEV + D.EVAL:
    d = mk(); s = Solver(d, d.vocab(), 8000, 1)
    for i in r.integers(0, s.N, 60):
        for tie in (None, r): f = s.expr(i, tie); assert (d.ev(f, s.voc) == s.table(i)).all() and size(f) == s.cost[i], (d.name, f); n += 1
    for _ in range(12):      # two-step solutions are correct and cost what they say
        a, b = r.integers(0, s.N, 2); t = s.table(a) & s.table(b); q = s.solve(pack(t), r) if t.any() else None
        if q: assert (d.ev(q[1], s.voc) == t).all() and size(q[1]) == q[0]
    ks = {w: d.key(t) for w, t in d.words.items()}; assert len(set(ks.values())) == len(ks), d.name
    for w in d.words: assert ks[w] not in known_keys(d, d.vocab((w,))), (d.name, w, 'leaks')
d = D.arithmetic(); W = d.words; N = range(15); prime = lambda k: k > 1 and all(k % j for j in range(2, k))
assert all(W['even'][0, k] == (k % 2 == 0) and W['prime'][0, k] == prime(k) and W['two'][0, k] == (k == 2) for k in N) and all(W['coprime'][0, a, b] == (np.gcd(a, b) == 1) and W['leq'][0, a, b] == (a <= b) and W['succ'][0, a, b] == (b == a + 1) for a in N for b in N)
d = D.modular(); assert all(d.words['unit'][i, a] == (a < m and np.gcd(a, m) == 1) and d.words['square'][i, a] == (a in {x * x % m for x in range(m)}) for i, m in enumerate(d.sizes) for a in range(9))
d = D.maps(); f = d.base['f'].argmax(2); assert all(d.words['injective'][w] == (len(set(f[w])) == 4) and d.words['involution'][w] == all(f[w][f[w][x]] == x for x in range(4)) and d.words['idempotent'][w] == all(f[w][f[w][x]] == f[w][x] for x in range(4)) and d.words['constant'][w] == (len(set(f[w])) == 1) for w in range(d.W))
d = D.permutations(); p = d.base['p'].argmax(2); assert all(d.words['inversion'][w, a, b] == (a < b < d.sizes[w] and p[w][a] > p[w][b]) and d.words['derangement'][w] == all(p[w][i] != i for i in range(d.sizes[w])) for w in range(d.W) for a in range(5) for b in range(5))
d = D.dynamics(); f = d.base['f'].argmax(2); A = d.base['S']; assert all(d.words['invariant'][w] == all(A[w][f[w][x]] for x in range(4) if A[w][x]) for w in range(d.W))
d = D.relations(); voc = d.vocab(('symmetric',)); sy = ('ax', ('ay', ('imp', ('R', 0, 1), ('R', 1, 0)))); sy2 = ('ay', ('ax', ('imp', ('R', 0, 1), ('R', 1, 0)))); H = [('transitive',), ('serial',), ('reflexive',)]; k = d.key(d.words['symmetric'])
for F in ([('and', sy, h) for h in H * 2], [(o, sy, h) for o in ('and', 'or') for h in H]):       # one shared context, then mixed contexts
    c = Corpus(d, voc, F); assert c.semmdl(r)[0][1] == k and c.mdl(r)[0][1] == k and c.stitch(r)[0][1] == k
c = Corpus(d, voc, [('and', g, h) for g in (sy, sy2) for h in H]); assert c.semmdl(r)[0][1] == k and c.sem[k] == 6 and len(c.forms[k]) == 2 and max(c.syn[a] for a in c.forms[k]) == 3
print(n, 'formulas agree with plain evaluation; words match direct definitions; no leakage; planted words found')
