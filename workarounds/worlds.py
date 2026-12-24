"""Finite worlds, base words, derived words, and the solver.  Formulas are nested tuples over variables 0,1,2 (x, y, z)."""
import ctypes, itertools, os, subprocess, tempfile, hashlib, numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); SO = os.path.join(tempfile.gettempdir(), 'wk_' + hashlib.md5(open(HERE + '/engine.cpp', 'rb').read()).hexdigest()[:10] + '.so')
if not os.path.exists(SO): t = SO + str(os.getpid()); subprocess.check_call(['g++', '-O3', '-march=native', '-shared', '-fPIC', '-o', t, HERE + '/engine.cpp']); os.rename(t, SO)
L = ctypes.CDLL(SO); P = ctypes.c_void_p; I = ctypes.c_long; L.run.restype = P; L.run.argtypes = [ctypes.c_int, ctypes.c_int, P, ctypes.c_int, P, I, ctypes.c_int, ctypes.c_uint64, ctypes.c_int]; QC = int(os.environ.get('QC', '1'))
for f, r, a in (('size', I, [P]), ('tried', I, [P]), ('get', None, [P] * 5), ('deps', None, [P, P]), ('table', None, [P, I, P]), ('hash', ctypes.c_uint64, [P, P]), ('fit', ctypes.c_int, [P] * 5), ('split', ctypes.c_int, [P, P, ctypes.c_int, ctypes.c_int, ctypes.c_int, ctypes.c_uint64, P, P]), ('drop', None, [P])): getattr(L, f).restype = r; getattr(L, f).argtypes = a
OPS = ['atom', 'not', 'and', 'or', 'imp', 'ex', 'ey', 'ez', 'ax', 'ay', 'az']
def pack(t): b = np.packbits(t.reshape(-1), bitorder='little'); return np.concatenate([b, np.zeros(-len(b) % 8, np.uint8)]).view(np.uint64).copy()
class Dom:
    """worlds of size <= n; base: name -> table [W, n, ...]; words: name -> (arity, formula)"""
    def __init__(s, name, sizes, base, words):
        s.name, s.W, s.n = name, len(sizes), max(sizes); s.sizes = np.array(sizes); r = np.arange(s.n); m = r[None] < s.sizes[:, None]; s.valid = (m[:, :, None, None] & m[:, None, :, None] & m[:, None, None, :]); s.pv = pack(s.valid); s.base = {k: v.astype(bool) for k, v in base.items()}; s.base['eq'] = np.broadcast_to(np.eye(s.n, dtype=bool), (s.W, s.n, s.n)) & m[:, :, None] & m[:, None, :]
        s.defs = words; s.words = {}
        for w, (k, f) in words.items(): s.words[w] = s.project(s.ev(f, {**s.base, **s.words}), range(k))
    def inst(s, t, vs):
        """table [W, n^k] with arguments vs -> cylinder over (x, y, z)"""
        ix = [np.arange(s.W)[:, None, None, None]] + [np.arange(s.n).reshape([1] + [s.n if j == v else 1 for j in range(3)]) for v in vs]; return np.broadcast_to(t[tuple(ix)], s.valid.shape) & s.valid
    def project(s, c, vs): ix = [slice(None)] + [slice(None) if v in vs else 0 for v in range(3)]; return c[tuple(ix)].copy()
    def ev(s, f, voc):
        o = f[0]
        if o in voc: return s.inst(voc[o], f[1:])
        if o == 'not': return ~s.ev(f[1], voc) & s.valid
        if o in ('and', 'or', 'imp'): a, b = s.ev(f[1], voc), s.ev(f[2], voc); return a & b if o == 'and' else a | b if o == 'or' else (~a & s.valid) | b
        v = 'xyz'.index(o[1]) + 1; a = s.ev(f[1], voc); r = a.any(v, keepdims=True) if o[0] == 'e' else ~((~a & s.valid).any(v, keepdims=True)); return np.broadcast_to(r, s.valid.shape) & s.valid
    def vocab(s, drop=(), extra=()): v = {**s.base, **{k: t for k, t in s.words.items() if k not in drop}}; v.update(extra); return v
    def key(s, t, neg=True):
        """meaning of a word table up to argument order (and complement)"""
        k = t.ndim - 1; m = s.project(s.valid, range(k)); q = [t.transpose([0] + [1 + i for i in p]) for p in itertools.permutations(range(k))]; q = q + [~u & m for u in q] if neg else q; return bytes([k]) + min(np.packbits(u).tobytes() for u in q)
def size(f): return (QC if len(f[0]) == 2 and f[0] in OPS else 1) + sum(size(a) for a in f[1:] if isinstance(a, tuple))
def lookup(s, t):
    """index of a stored meaning, or -1. Holds the array while C++ reads it: with pack(...).ctypes.data NumPy may free the table first (it did for tables over 1024 bytes)"""
    return s.find(L.hash(s.h, t.ctypes.data))
class Solver:
    """all meanings a vocabulary can express, cheapest first, up to a budget of distinct meanings"""
    def __init__(s, dom, voc, budget, seed=0, maxcost=12):
        s.d, s.voc = dom, voc; s.atoms, T, seen = [], [], set()
        for w, t in voc.items():
            for vs in itertools.product(range(3), repeat=t.ndim - 1):
                c = pack(dom.inst(t, vs)); h = c.tobytes()
                if h not in seen: seen.add(h); s.atoms.append((w,) + vs); T.append(c)
        s.B = len(dom.pv); T = np.array(T); s.h = L.run(dom.W, dom.n, dom.pv.ctypes.data, len(T), T.ctypes.data, budget, maxcost, seed, QC); s.N = L.size(s.h); s.tried = L.tried(s.h); s.cost = np.empty(s.N, np.int32); s.hs = np.empty(s.N, np.uint64); s.dv = np.empty((s.N, 6, 3), np.int32); s.seen = np.empty(s.N, np.int32); L.get(s.h, s.cost.ctypes.data, s.hs.ctypes.data, s.dv.ctypes.data, s.seen.ctypes.data); s.ix = {int(h): i for i, h in enumerate(s.hs)}
    def __del__(s): 
        if getattr(s, 'h', None): L.drop(s.h); s.h = None
    def deps(s): o = np.empty(s.N, np.uint8); L.deps(s.h, o.ctypes.data); return o
    def table(s, i): o = np.empty(s.B, np.uint64); L.table(s.h, int(i), o.ctypes.data); return np.unpackbits(o.view(np.uint8), bitorder='little')[:s.d.valid.size].reshape(s.d.valid.shape).astype(bool)
    def find(s, h): return s.ix.get(int(h), -1)
    def expr(s, i, rnd=None):
        """one cheapest formula: the first found (rnd None) or a random one among the stored derivations, chosen anew at every node"""
        k = 0 if rnd is None else int(rnd.integers(min(6, s.seen[i]))); o, a, b = s.dv[i, k]
        if o == 0: return s.atoms[a]
        return (OPS[o], s.expr(a, rnd)) if b < 0 else (OPS[o], s.expr(a, rnd), s.expr(b, rnd))
    def fit(s, t, m): c, g = I(), I(); r = L.fit(s.h, t.ctypes.data, m.ctypes.data, ctypes.addressof(c), ctypes.addressof(g)); return r, c.value, g.value
    def solve(s, t, rnd=None, cap=6000, bound=15):
        """cheapest formula found for the packed table t: a stored meaning, or the AND / OR of two, or the negation of one of these. returns (cost, formula) or None"""
        i = s.find(L.hash(s.h, t.ctypes.data)); r = np.random.default_rng(0) if rnd is None else rnd
        if i >= 0: return int(s.cost[i]), s.expr(i, rnd)
        best, ways = bound, []; nt = ~t & s.d.pv
        for neg, q in ((0, t), (1, nt)):
            if neg and (j := s.find(L.hash(s.h, nt.ctypes.data))) >= 0:
                if s.cost[j] + 1 < best: best, ways = int(s.cost[j]) + 1, []
                if s.cost[j] + 1 == best: ways.append(('not', j))
            for m in (0, 1):
                o = np.empty(12, np.int32); k = ctypes.c_int(); c = L.split(s.h, q.ctypes.data, m, cap, best - neg, int(r.integers(1 << 60)), o.ctypes.data, ctypes.addressof(k))
                if c < 0: continue
                if c + neg < best: best, ways = c + neg, []
                ways += [(neg, m, int(o[2 * v]), int(o[2 * v + 1])) for v in range(k.value)]
        if not ways: return None
        w = ways[0] if rnd is None else ways[int(rnd.integers(len(ways)))]
        if w[0] == 'not': return best, ('not', s.expr(w[1], rnd))
        f = ('or' if w[1] else 'and', s.expr(w[2], rnd), s.expr(w[3], rnd)); return best, ('not', f) if w[0] else f
