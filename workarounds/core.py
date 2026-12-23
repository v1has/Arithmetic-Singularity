"""Sampling statements and reading their solutions."""
import numpy as np, collections
from worlds import *; import domains as D
def statements(d, s, rnd, k, avoid=(), costs=(3, 4, 5), weight=None):
    """k distinct statements from everything solver s can say: cost level uniform, then number of free variables uniform (0 or 1 where there are many worlds, else 1 or 2), then meaning uniform. weight: optional function of the formula's words (used to distort the generator)"""
    dep = s.__dict__.setdefault('_dep', s.deps()); ar = (0, 1) if d.W > 20 else (1, 3); pools = {(c, a): np.flatnonzero((dep == a) & (s.cost == c)) for c in costs for a in ar}; out, seen = [], set(avoid)
    for _ in range(60 * k):
        if len(out) == k: break
        c = costs[int(rnd.integers(len(costs)))], ar[int(rnd.integers(2))]
        if not len(pools[c]): continue
        i = int(pools[c][rnd.integers(len(pools[c]))]); t = s.table(i); q = t.sum() / d.valid.sum()
        if not .04 <= q <= .96: continue
        if weight and rnd.random() > weight(words_in(s.expr(i))): continue
        vs = [v for v in range(3) if dep[i] >> v & 1]; key = d.key(d.project(t, vs))
        if key in seen: continue
        seen.add(key); out.append(dict(key=key, t=pack(t), cost=int(s.cost[i]), arity=len(vs)))
    return out
def words_in(f): return [f[0]] if not any(isinstance(a, tuple) for a in f[1:]) else [w for a in f[1:] for w in words_in(a)]
def subs(f):
    """all proper and improper compound subformulas"""
    if any(isinstance(a, tuple) for a in f[1:]):
        yield f
        for a in f[1:]: yield from subs(a)
def meaning(d, f, voc):
    """(key up to argument order and complement, word table) of a subformula, or None if constant"""
    t = d.ev(f, voc); vs = [v for v in range(3) if (np.broadcast_to(t.any(v + 1, keepdims=True), t.shape) & d.valid != t).any()]; w = d.project(t, vs)
    if not t.any() or (t == d.valid).all(): return None
    return d.key(w), w
