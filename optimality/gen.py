"""Ways of producing solutions to the same statement, all over the exact solver of ../workarounds."""
import sys, os, hashlib, subprocess, tempfile, ctypes, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/../workarounds')
import methods as M; from methods import *; import worlds
_src = open(H + '/ways.cpp', 'rb').read() + open(H + '/../workarounds/engine.cpp', 'rb').read(); SO2 = os.path.join(tempfile.gettempdir(), 'ways_' + hashlib.md5(_src).hexdigest()[:10] + '.so')
if not os.path.exists(SO2): _t = SO2 + str(os.getpid()); subprocess.check_call(['g++', '-O3', '-march=native', '-shared', '-fPIC', '-o', _t, H + '/ways.cpp']); os.rename(_t, SO2)
Q = ctypes.CDLL(SO2); P_, I_ = ctypes.c_void_p, ctypes.c_long; Q.quants.argtypes = [P_, P_]; Q.pairs.restype = I_; Q.pairs.argtypes = [P_, P_, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint64, ctypes.c_int, P_, P_]
QN = ['ex', 'ey', 'ez', 'ax', 'ay', 'az']
def leaf(f): return not any(isinstance(a, tuple) for a in f[1:])
def tidy(f):
    """not not a -> a;  (not a) or b -> a implies b.  Only shortens."""
    if leaf(f): return f
    f = (f[0],) + tuple(tidy(a) for a in f[1:])
    if f[0] == 'not' and f[1][0] == 'not': return f[1][1]
    if f[0] == 'or' and f[1][0] == 'not': return ('imp', f[1][1], f[2])
    if f[0] == 'or' and f[2][0] == 'not': return ('imp', f[2][1], f[1])
    return f
class Sampler:
    """random formulas for a table whose size is at most (shortest + slack). At each step: choose a kind of step (quantifier, and, or, not) evenly, then a way of that kind evenly; leftover slack is split at random"""
    def __init__(s, solver, cap=4000, K=60):
        s.s, s.cap, s.K, s.memo = solver, cap, K, {}; q = np.empty((solver.N, 6), np.uint64); Q.quants(solver.h, q.ctypes.data); q = q.reshape(-1); o = np.argsort(q, kind='stable'); s.qh, s.qi = q[o], o
    def ways(s, t, h, opt, slack, neg=False):
        key = (h, opt, slack, neg)
        if key in s.memo: return s.memo[key]
        S, b, kinds = s.s, opt + slack, []; i = S.find(h); g = np.random.default_rng(h % (1 << 32))
        if i >= 0 and S.cost[i] == 1: kinds.append([('atom', i, 1)])
        lo, hi = np.searchsorted(s.qh, np.uint64(h), 'left'), np.searchsorted(s.qh, np.uint64(h), 'right'); q = s.qi[lo:hi]; q = [(QN[x % 6], int(x // 6), 1 + int(S.cost[x // 6])) for x in q if 1 + S.cost[x // 6] <= b and x // 6 != i]
        if q: kinds.append([q[k] for k in g.permutation(len(q))[:s.K]])
        nt = ~t & S.d.pv; j = S.find(L.hash(S.h, nt.ctypes.data))
        if j >= 0 and 1 + S.cost[j] <= b: kinds.append([('not', j, 1 + int(S.cost[j]))])
        for m, op, b in ((0, 'and', opt + slack), (1, 'or', opt + slack + 1)):       # (not a) or b becomes a implies b, one symbol shorter: allow one more here, check sizes at the end
            o = np.empty(2 * s.K, np.int32); k = ctypes.c_int(); Q.pairs(S.h, t.ctypes.data, m, s.cap, b, int(g.integers(1 << 60)), s.K, o.ctypes.data, ctypes.addressof(k)); w = [(op, (int(o[2 * v]), int(o[2 * v + 1])), 1 + int(S.cost[o[2 * v]]) + int(S.cost[o[2 * v + 1]])) for v in range(k.value)]
            if w: kinds.append(w)
        if j < 0 and not neg and opt > 2:       # t = not u, with u itself not stored
            u = s.ways(nt, L.hash(S.h, nt.ctypes.data), opt - 1, slack, True)
            if u: kinds.append([('nt', nt, opt)])
        s.memo[key] = kinds; return kinds
    def packed(s, i): o = np.empty(s.s.B, np.uint64); L.table(s.s.h, int(i), o.ctypes.data); return o
    def node(s, i, slack, r): return s.draw(s.packed(i), int(s.s.hs[i]), int(s.s.cost[i]), slack, r)
    def draw(s, t, h, opt, slack, r, neg=False):
        kinds = s.ways(t, h, opt, slack, neg)
        if not kinds: return None
        w = kinds[int(r.integers(len(kinds)))]; op, a, c = w[int(r.integers(len(w)))]; left = max(0, opt + slack - c)
        if op == 'nt': u = s.draw(a, L.hash(s.s.h, a.ctypes.data), opt - 1, slack, r, True); return None if u is None else ('not', u)
        if op == 'atom': return s.s.atoms[s.s.dv[a, 0][1]]
        if isinstance(a, tuple):
            x = int(r.integers(left + 1)); a = a if r.random() < .5 else a[::-1]; u, v = s.node(a[0], x, r), s.node(a[1], left - x, r); return None if u is None or v is None else (op, u, v)
        u = s.node(a, left, r); return None if u is None else (op, u)
    def sample(s, t, opt, slack, r, k, tries=6):
        """up to k distinct formulas"""
        h = L.hash(s.s.h, t.ctypes.data); out = []
        for _ in range(tries * k):
            f = s.draw(t, h, opt, slack, r); f = f and tidy(f)
            if f and size(f) <= opt + slack and f not in out: out.append(f)
            if len(out) == k: break
        return out
def parts(f, path=()):
    yield path, f
    for i, a in enumerate(f[1:], 1):
        if isinstance(a, tuple): yield from parts(a, path + (i,))
def put(f, path, g): return g if not path else f[:path[0]] + (put(f[path[0]], path[1:], g),) + f[path[0] + 1:]
def pad(f, target, r):
    """longer, but with no new meanings: random parts become (a and a), (a or a) or (not not a)"""
    while size(f) < target:
        P = [(p, g) for p, g in parts(f) if size(g) + 1 <= target - size(f) + 2]; p, g = P[int(r.integers(len(P)))]; f = put(f, p, [('and', g, g), ('or', g, g), ('not', ('not', g))][int(r.integers(3))] if size(g) + 1 <= target - size(f) else ('not', ('not', g)))
    return f
def peephole(s, f, window, r):
    """replace any part of at most `window` symbols by a shortest formula of the same meaning, until nothing changes"""
    while True:
        P = list(parts(f)); done = True
        for k in r.permutation(len(P)):
            p, g = P[k]
            if size(g) > window or leaf(g): continue
            i = s.find(L.hash(s.h, pack(s.d.ev(g, s.voc)).ctypes.data))
            if i >= 0 and s.cost[i] < size(g): f = put(f, p, s.expr(i, r)); done = False; break
        if done: return f
def subst(f, m):
    """replace free variables by m, renaming bound ones where they would capture"""
    if leaf(f): return (f[0],) + tuple(m[a] for a in f[1:])
    if f[0] in worlds.OPS[5:]:
        b = 'xyz'.index(f[0][1]); used = {m[v] for v in fv(f[1]) - {b}}; n = b if b not in used else min({0, 1, 2} - used); return (f[0][0] + 'xyz'[n], subst(f[1], {**m, b: n}))
    return (f[0],) + tuple(subst(a, m) for a in f[1:])
def fv(f): return set(f[1:]) if leaf(f) else set().union(*[fv(a) for a in f[1:]]) - ({'xyz'.index(f[0][1])} if f[0] in worlds.OPS[5:] else set())
def spell(f, word, body):
    """an author who thinks with the word but must write its definition out"""
    if leaf(f): return subst(body, {i: f[1 + i] if i + 1 < len(f) else 0 for i in range(3)}) if f[0] == word else f
    return (f[0],) + tuple(spell(a, word, body) for a in f[1:])
class Greedy:
    """top-down decision tree on cheap meanings (cost <= 3), split by information gain: the setting in which FRINGE saw repeated tests"""
    def __init__(s, solver, maxcost=3): s.s = solver; s.dep = solver.__dict__.setdefault('_dep', solver.deps()); s.ix = np.flatnonzero(solver.cost <= maxcost); s.cols = {}
    def cols_for(s, vs):
        if vs not in s.cols:
            m = sum(1 << v for v in vs); ix = [i for i in s.ix if int(s.dep[i]) & ~m == 0]; dom = s.s.d.project(s.s.d.valid, vs); s.cols[vs] = ix, np.array([s.s.d.project(s.s.table(i), vs)[dom] for i in ix]), dom
        return s.cols[vs]
    def solve(s, t, vs, r=None, leaves=16):
        ix, X, dom = s.cols_for(vs); y = s.s.d.project(t, vs)[dom]; n = [0]
        def H(p): p = np.clip(p, 1e-12, 1 - 1e-12); return -p * np.log(p) - (1 - p) * np.log(1 - p)
        def go(mask):
            k = y[mask]
            if k.all(): return True
            if not k.any(): return False
            n[0] += 1
            if n[0] >= leaves: raise OverflowError
            A = X[:, mask]; a = A.sum(1); N = mask.sum(); ap = (A & k).sum(1); b = N - a; bp = k.sum() - ap; ok = (a > 0) & (b > 0); g = np.full(len(ix), np.inf); g[ok] = (a[ok] * H(ap[ok] / a[ok]) + b[ok] * H(bp[ok] / b[ok])) / N; g = g + 1e-9 * s.s.cost[ix] + (0 if r is None else 1e-12 * r.random(len(g)))
            j = int(np.argmin(g)) if r is None else int(np.argsort(g)[int(r.integers(3))])
            if not np.isfinite(g[j]): raise OverflowError
            q = s.s.expr(ix[j], r); u, v = go(mask & X[j]), go(mask & ~X[j])
            if u is True: return q if v is False else ('or', q, v)
            if u is False: return ('not', q) if v is True else ('and', ('not', q), v)
            if v is True: return ('imp', q, u)
            if v is False: return ('and', q, u)
            return ('or', ('and', q, u), ('and', ('not', q), v))
        try: f = go(np.ones(len(y), bool)); return tidy(f) if isinstance(f, tuple) else None
        except OverflowError: return None
