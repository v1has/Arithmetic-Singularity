"""Do recovered words mean the same as the hidden ones beyond the worlds seen?   python verify.py <dir>
1. Fresh, larger worlds (finite check). 2. Z3: equivalence in every structure satisfying the domain's axioms (proof, no size limit), or a counter-model."""
import sys, json, glob, itertools, collections, numpy as np, z3
from core import *
def fresh(name):
    r = np.random.default_rng(99)
    if name == 'arithmetic': return D.arithmetic(33)
    if name == 'modular': return D.modular(tuple(range(2, 15)))
    if name == 'relations': return mixed(r)
    if name == 'maps': A = [tuple(r.integers(0, r.integers(1, 7), 6)) for _ in range(250)] + [tuple(r.permutation(6)) for _ in range(50)]; return Dom('maps', [6] * 300, dict(f=D.fn(A, 6)), D.map_words())
    if name == 'permutations': A = [tuple(r.permutation(k)) for k in (3, 6, 7) for _ in range(60)] + [tuple(range(k)) for k in (3, 6, 7)]; a = np.arange(7); return Dom('permutations', [len(p) for p in A], dict(p=D.fn(A, 7), lt=np.array([(a[:, None] < a) & (a < len(p)) for p in A])), PW)
    A = [(tuple(r.integers(0, r.integers(1, 7), 6)), r.random(6) < r.random()) for _ in range(300)]; return Dom('dynamics', [6] * 300, dict(f=D.fn([a for a, _ in A], 6), S=np.array([s for _, s in A])), DW)
def mixed(r):
    """relations on 5 points, some made symmetric, reflexive, transitive or left-unique so that these properties occur"""
    out = []
    for i in range(300):
        R = r.random((5, 5)) < r.choice([.1, .3, .5, .8])
        if i % 5 == 1: R |= R.T
        if i % 5 == 2: R |= np.eye(5, dtype=bool)
        if i % 5 == 3:
            for k in range(5): R |= R[:, k:k + 1] & R[k:k + 1]
        if i % 5 == 4: R &= np.cumsum(R, 0) == 1
        out.append(R)
    return Dom('relations', [5] * 300, dict(R=np.array(out)), D.rel_words())
PW = D.permutations().defs; DW = D.dynamics().defs
U = z3.DeclareSort('U'); VS = z3.Consts('x y z', U)
def z(f, env, defs, base):
    o = f[0]
    if o in defs: k, g = defs[o]; fr = [z3.FreshConst(U) for _ in range(3)]; return z(g, [env[a] for a in f[1:]] + fr[len(f) - 1:], defs, base)
    if o == 'eq': return env[f[1]] == env[f[2]]
    if o in base: return base[o](*[env[a] for a in f[1:]])
    if o == 'not': return z3.Not(z(f[1], env, defs, base))
    if o in ('and', 'or', 'imp'): return dict([('and', z3.And), ('or', z3.Or), ('imp', z3.Implies)])[o](z(f[1], env, defs, base), z(f[2], env, defs, base))
    v = 'xyz'.index(o[1]); q = z3.FreshConst(U); e = list(env); e[v] = q; return (z3.Exists if o[0] == 'e' else z3.ForAll)([q], z(f[1], e, defs, base))
def axioms(name, B):
    x, y, w = VS; tot = lambda f: [z3.ForAll([x], z3.Exists([y], f(x, y))), z3.ForAll([x, y, w], z3.Implies(z3.And(f(x, y), f(x, w)), y == w))]
    if name == 'relations': return []
    if name in ('maps', 'dynamics'): return tot(B['f'])
    p, l = B['p'], B['lt']; return tot(p) + [z3.ForAll([y], z3.Exists([x], p(x, y))), z3.ForAll([x, y, w], z3.Implies(z3.And(p(x, w), p(y, w)), x == y)), z3.ForAll([x], z3.Not(l(x, x))), z3.ForAll([x, y, w], z3.Implies(z3.And(l(x, y), l(y, w)), l(x, w))), z3.ForAll([x, y], z3.Or(l(x, y), x == y, l(y, x)))]
def prove(name, defs, bases, g, h, k):
    """is g equivalent to h up to argument order and complement, in every structure?"""
    B = {n: z3.Function(n, *([U] * a + [z3.BoolSort()])) for n, a in bases.items()}; fv = sorted(free(g)); s0 = 'counter-model'
    if len(fv) < k: return 'different arity'
    for q in itertools.permutations(fv, k):       # variables left over must not matter: they stay arbitrary
        env = [z3.FreshConst(U) for _ in range(3)]
        for i, v in enumerate(q): env[v] = VS[i]
        a = z(g, env, defs, B); b = z(h, list(VS), defs, B)
        for neg in (0, 1):
            s = z3.Solver(); s.set('timeout', 4000); s.add(axioms(name, B)); s.add(z3.Xor(a, z3.Not(b) if neg else b)); r = s.check()
            if r == z3.unsat: return 'proved'
            if r == z3.unknown: s0 = 'undecided'
    return s0
def free(f):
    if not any(isinstance(a, tuple) for a in f[1:]): return set(f[1:])
    s = set().union(*[free(a) for a in f[1:]]); return s - {'xyz'.index(f[0][1])} if f[0][0] in 'ea' and len(f[0]) == 2 else s
def matter(d, t, vs):
    """drop variables the meaning does not depend on"""
    for v in list(vs):
        o = [u for u in vs if u != v]
        if (d.inst(d.project(t, o), o) == t).all(): vs = o
    return vs
def tup(f): return tuple(tup(a) if isinstance(a, list) else a for a in f)
if __name__ == '__main__':
    rows = [json.loads(l) for f in sorted(glob.glob(sys.argv[1] + '/*.jsonl')) for l in open(f)]; seen = {}; F = {}
    for r in rows:
        if r['kind'] != 'hidden': continue
        for m in ('semmdl', 'search'):
            if r['rank'].get(m) == 0 and r['formula'].get(m): seen.setdefault((r['domain'], r['word'], tup(r['formula'][m])), 0); seen[r['domain'], r['word'], tup(r['formula'][m])] += 1
    T = collections.Counter(); bad = []
    for (dn, w, g), n in seen.items():
        d = F.setdefault(dn, fresh(dn)); voc = d.vocab(); t = d.ev(g, voc); same = d.key(d.project(t, matter(d, t, sorted(free(g))))) == d.key(d.words[w]); z_ = prove(dn, d.defs, {b: v.ndim - 1 for b, v in d.base.items() if b != 'eq'}, g, d.defs[w][1], d.defs[w][0]) if dn not in ('arithmetic', 'modular') else 'finite check only'
        T[dn, 'holds on fresh worlds' if same else 'FAILS on fresh worlds', z_] += 1
        if not same or z_ in ('counter-model', 'undecided'): bad.append((dn, w, g, same, z_))
    print(len(seen), 'distinct recovered formulas'); [print('  ', *k, n) for k, n in sorted(T.items())]; print('not settled or wrong:'); [print('  ', b) for b in bad[:25]]
