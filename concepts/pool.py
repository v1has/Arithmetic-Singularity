"""Concept pool. FERMAT (Tsoukalas et al., Apache-2.0) supplies the HR-style production rules and decides which applications are legal.
FERMAT only samples its concepts' values, so each concept is evaluated here exactly, on the universe 0..N.
usage: python pool.py <fermat clone> <out.npz>      The base has no gcd, coprime, prime or remainder."""
import sys, itertools, io, contextlib, random, time, json, logging, numpy as np
sys.path.insert(0, sys.argv[1]); sys.dont_write_bytecode = True; logging.disable(50)
from frame.knowledge_base import initial_concepts as I
from frame.productions.concepts import ExistsRule, ForallRule, NegateRule, SpecializeRule, MatchRule, ComposeRule, SizeRule
N = 40; S = N + 1; r = np.arange(S); a, b = np.meshgrid(r, r, indexing='ij')
class C:
    def __init__(s, obj, pred, t, cost, text): s.obj, s.pred, s.t, s.cost, s.text = obj, pred, t, cost, text
    @property
    def ar(s): return s.t.ndim
base = [C(I.create_divides_concept(), 1, np.where(a == 0, b == 0, b % np.maximum(a, 1) == 0), 1, 'divides'), C(I.create_equality_concept(), 1, a == b, 1, 'equal'), C(I.create_leq_than_concept(), 1, a <= b, 1, 'leq'), C(I.create_one_concept(), 0, np.array(1), 1, 'one')]
if 'two' in sys.argv: base.append(C(I.create_two_concept(), 0, np.array(2), 1, 'two'))      # post hoc attack: vocabulary with evenness in reach
RULES = [ExistsRule(), ForallRule(), NegateRule(), SpecializeRule(), MatchRule(), ComposeRule(), SizeRule()]
def joint(P, Q, m):
    """tables over [P-only, Q-only, shared] variables, FERMAT's order"""
    po = [i for i in range(P.ndim) if i not in m]; qo = [j for j in range(Q.ndim) if j not in m.values()]; sh = sorted(m)
    p = P.transpose(po + sh).reshape([S] * len(po) + [1] * len(qo) + [S] * len(sh)); q = Q.transpose(qo + [m[i] for i in sh]).reshape([1] * len(po) + [S] * len(qo) + [S] * len(sh)); return p, q
def ev(rule, xs, p):
    """exact meaning of one rule application, or None when it leaves our scope (joint arity above 3)"""
    x = xs[0]; n = rule.name
    if n == 'exists': return (1, x.t.any(axis=tuple(p['indices_to_quantify']))) if x.pred else None
    if n == 'size': return (0, np.minimum(x.t.sum(axis=tuple(p['indices_to_quantify'])), N)) if x.pred else None
    if n == 'negation': return 1, ~x.t
    if n == 'match':
        ix = p['indices_to_match']; t = x.t
        for i in reversed(ix[1:]): t = np.moveaxis(np.diagonal(t, axis1=ix[0], axis2=i), -1, ix[0])
        return x.pred, t
    if n == 'specialize':
        v = xs[1]
        if v.ar: return None
        i = p['index_to_specialize']; return (x.pred, np.take(x.t, int(v.t), axis=i)) if i < x.ar else (1, x.t == int(v.t))
    if n == 'forall':
        if len(xs) == 1: return (1, x.t.all(axis=tuple(p['indices_to_quantify']))) if x.pred else None
        y = xs[1]; m = p['indices_to_map']
        if not (x.pred and y.pred) or x.ar + y.ar - len(m) > 3: return None
        A, B = joint(x.t, y.t, m); t = ~A | B; po = [i for i in range(x.ar) if i not in m]; nq = y.ar - len(m)
        # FERMAT numbers quantified variables as: argument i of the first predicate, then x.ar + i-th unshared argument of the second
        q = tuple(sorted({(po.index(i) if i in po else len(po) + nq + sorted(m).index(i)) if i < x.ar else len(po) + i - x.ar for i in p['indices_to_quantify']})); return 1, (t.all(axis=q) if q else t)
    if n.startswith('compos'):
        y = xs[1]
        if x.pred and y.pred:
            m = p['shared_vars']
            if x.ar + y.ar - len(m) > 3: return None
            A, B = joint(x.t, y.t, m); t = A & B; po = [i for i in range(x.ar) if i not in m]; nq = y.ar - len(m); sh = sorted(m)
            return 1, t.transpose([po.index(i) if i in po else len(po) + nq + sh.index(i) for i in range(x.ar)] + [len(po) + i for i in range(nq)])   # FERMAT's order: first predicate's arguments, then the rest
        if not x.pred and x.ar:
            j = p['output_to_input_map'].get(0)
            if j is None or x.ar + y.ar - 1 > 3: return None
            return y.pred, np.take(np.moveaxis(y.t, j, 0), x.t, axis=0)
    return None
def key(pred, t):
    """same concept up to argument order, and up to negation for predicates"""
    v = [t] if t.ndim < 2 else [t.transpose(q) for q in itertools.permutations(range(t.ndim))]
    if pred: v += [~u for u in v]
    return bytes([pred, t.ndim]) + min(np.packbits(u).tobytes() if pred else u.astype(np.int16).tobytes() for u in v)
def params(rule, objs):
    with contextlib.redirect_stdout(io.StringIO()):
        try: return rule.get_valid_parameterizations(*objs)
        except Exception: return []
def grow(src, known, out_arity, build, new_only=None):
    out = []; tried = 0
    for R in RULES:
        for k in (1, 2):
            for xs in itertools.product(src, repeat=k):
                if new_only and not any(id(x) in new_only for x in xs): continue
                if k == 2 and (R.name in ('exists', 'negation', 'match', 'size') or (xs[0].ar == 0)): continue
                for p in params(R, [x.obj for x in xs]):
                    e = ev(R, xs, p)
                    if e is None: continue
                    tried += 1; pred, t = e; t = np.asarray(t)
                    if t.ndim > out_arity or (t.ndim == 0) or t.min() == t.max(): continue
                    h = key(pred, t); cost = 1 + sum(x.cost for x in xs)
                    if h in known:
                        if known[h].cost > cost: known[h].cost = cost; known[h].text = f'{R.name}({", ".join(x.text for x in xs)}; {list(p.values())})'
                        continue
                    o = None
                    if build:
                        try:
                            with contextlib.redirect_stdout(io.StringIO()): o = R.apply(*[x.obj for x in xs], **p)
                        except Exception: continue
                    c = C(o, pred, t, cost, f'{R.name}({", ".join(x.text for x in xs)}; {list(p.values())})'); known[h] = c; out.append(c)
    return out, tried
if __name__ == '__main__':
    random.seed(0); t0 = time.time(); known = {key(c.pred, c.t): c for c in base}
    l1, n1 = grow(base, known, 3, True); print(f'level 1: {n1} legal applications, {len(l1)} distinct new concepts, {time.time()-t0:.1f}s', flush=True)
    l2, n2 = grow(base + l1, known, 2, False, {id(c) for c in l1}); print(f'level 2: {n2} legal applications, {len(l2)} distinct new concepts, {time.time()-t0:.1f}s', flush=True)
    P = [c for c in known.values() if c.pred and 1 <= c.ar <= 2]; g = np.gcd(a, b); T = {key(1, g == 1): 'coprime', key(1, np.array([n > 1 and all(n % d for d in range(2, n)) for n in range(S)])): 'prime'}
    for c in P:
        k = key(1, c.t)
        if k in T: print('contains', T[k], 'cost', c.cost, c.text)
    print(len(P), 'unary and binary predicates; arities', [sum(c.ar == i for c in P) for i in (1, 2)])
    np.savez_compressed(sys.argv[2], unary=np.array([c.t for c in P if c.ar == 1]), binary=np.packbits(np.array([c.t for c in P if c.ar == 2]).reshape(-1, S * S), axis=1), cost1=[c.cost for c in P if c.ar == 1], cost2=[c.cost for c in P if c.ar == 2], text1=[c.text for c in P if c.ar == 1], text2=[c.text for c in P if c.ar == 2])
