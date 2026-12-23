"""Detectors and reconstruction methods. Each takes solved statements and returns a ranked list of candidate words [(score, key, table)]."""
import re, collections, itertools, numpy as np
from core import *
import stitch_core
def alpha(f, voc=None):
    """syntax up to renaming of variables: bound ones by depth, free ones by first use"""
    free = {}
    def go(f, env, d):
        if not any(isinstance(a, tuple) for a in f[1:]): return (f[0],) + tuple(('b', d - env[a]) if a in env else ('f', free.setdefault(a, len(free))) for a in f[1:])
        if f[0][0] in 'ea' and len(f[0]) == 2: return (f[0][0], go(f[1], {**env, 'xyz'.index(f[0][1]): d + 1}, d + 1))
        return (f[0],) + tuple(go(a, env, d) for a in f[1:])
    return go(f, {}, 0)
def lam(f, env=None, d=0):
    env = env or {}
    if not any(isinstance(a, tuple) for a in f[1:]): v = [f'${d - env[a] - 1}' if a in env else 'v' + 'xyz'[a] for a in f[1:]]; return f'(w_{f[0]} {" ".join(v)})' if v else f'w_{f[0]}'
    if f[0][0] in 'ea' and len(f[0]) == 2: return f'({f[0][0].upper()} (lam {lam(f[1], {**env, "xyz".index(f[0][1]): d}, d + 1)}))'
    return f'({f[0]} {" ".join(lam(a, env, d) for a in f[1:])})'
def parse(s):
    t = re.findall(r'[()]|[^\s()]+', s); i = 0
    def go():
        nonlocal i
        if t[i] == '(': i += 1; o = []; 
        else: i += 1; return t[i - 1]
        while t[i] != ')': o.append(go())
        i += 1; return o
    return go()
def table_of(d, voc, e):
    """word table of a Stitch abstraction whose holes are all variables, else None. Uses up to six named variables by brute numpy evaluation"""
    holes = sorted(set(re.findall(r'#\d', str(e)))); 
    if len(holes) > 3: return None
    known = {}
    def var(a, env): return env[-1 - int(a[1:])] if a[0] == '$' else a
    def go(e, env, depth):
        """returns (table [W, n^m], variable names)"""
        if isinstance(e, str):
            if not e.startswith('w_'): raise ValueError
            return voc[e[2:]], []
        h = e[0]
        if h in ('E', 'A'):
            if not (isinstance(e[1], list) and e[1][0] == 'lam'): raise ValueError
            v = f'b{depth}'; t, vs = go(e[1][1], env + [v], depth + 1)
            if v not in vs: return t, vs
            i = vs.index(v); m = np.arange(d.n)[None] < d.sizes[:, None]; m = m.reshape([d.W] + [d.n if j == i else 1 for j in range(len(vs))]); return ((t & m).any(i + 1) if h == 'E' else (t | ~m).all(i + 1)), vs[:i] + vs[i + 1:]
        if h == 'not': t, vs = go(e[1], env, depth); return ~t, vs
        if h in ('and', 'or', 'imp'):
            (a, va), (b, vb) = go(e[1], env, depth), go(e[2], env, depth); vs = list(dict.fromkeys(va + vb)); 
            def al(t, v): t = t.transpose([0] + [1 + i for i in sorted(range(len(v)), key=lambda i: vs.index(v[i]))]); return t.reshape([d.W] + [d.n if u in v else 1 for u in vs])
            a, b = al(a, va), al(b, vb); return np.broadcast_to(a & b if h == 'and' else a | b if h == 'or' else ~a | b, [d.W] + [d.n] * len(vs)), vs
        if isinstance(h, str) and h.startswith('w_') and all(isinstance(a, str) for a in e[1:]):
            t = voc[h[2:]]; a = [var(q, env) for q in e[1:]]; vs = list(dict.fromkeys(a)); ix = [np.arange(d.W).reshape([-1] + [1] * len(vs))] + [np.arange(d.n).reshape([1] + [d.n if u == q else 1 for u in vs]) for q in a]; return t[tuple(ix)], vs
        raise ValueError
    try: t, vs = go(e, [], 0)
    except (ValueError, IndexError, KeyError, TypeError): return None
    if len(vs) > 3 or any(v in ('vx', 'vy', 'vz') for v in vs) and len(vs) > 3: return None
    m = np.ones([d.W] + [d.n] * len(vs), bool)
    for i in range(len(vs)): m &= (np.arange(d.n)[None] < d.sizes[:, None]).reshape([d.W] + [d.n if j == i else 1 for j in range(len(vs))])
    t = t & m; drop = [i for i in range(len(vs)) if ((t.any(i + 1, keepdims=True) & m) == t).all()]
    t = t[tuple([slice(None)] + [0 if i in drop else slice(None) for i in range(len(vs))])]; mm = d.project(d.valid, range(t.ndim - 1)); return None if not t.any() or (t == mm).all() else t
def peel(c, e):
    best, bs = None, 0
    def go(e, depth):
        nonlocal best, bs
        if not isinstance(e, list): return
        if e[0] in ('E', 'A', 'and', 'or', 'imp', 'not') and not isinstance(e[0], list):
            txt = str(e); 
            if len(txt) > bs:
                t = table_of(c.d, c.voc, close(e, 0, {}))
                if t is not None and c.d.key(t) not in c.wordkeys: best, bs = t, len(txt)
        for q in e: go(q, depth)
    def close(e, d, m):
        """variables bound outside the part become its arguments"""
        if isinstance(e, str): return m.setdefault(int(e[1:]) - d, f'#{len(m) + 5}') if e[0] == '$' and int(e[1:]) >= d else e
        return [e[0], close(e[1], d + 1, m)] if e[0] == 'lam' and len(e) == 2 else [close(q, d, m) for q in e]
    go(e, 0); return best
def known_keys(d, voc):
    """meanings that already cost one symbol: every word, with any arguments identified"""
    out = set()
    for t in voc.values():
        for vs in itertools.product(range(3), repeat=t.ndim - 1):
            used = sorted(set(vs)); q = d.project(d.inst(t, vs), used); out.add(d.key(q))
    return out
STITCH = dict(cost_prim_default=100, cost_app=1, cost_lam=1, cost_var=1, cost_ivar=1)   # one symbol = 100, variables almost free: our cost
class Corpus:
    """solutions: list of formulas or None (unsolved)"""
    def __init__(s, d, voc, sols):
        s.d, s.voc, s.sols = d, voc, sols; s.wordkeys = known_keys(d, voc); s.syn, s.sem, s.tab, s.cheap, s.forms = collections.Counter(), collections.Counter(), {}, {}, collections.defaultdict(set); s.s2m = {}; s.formula = {}; cache = {}
        s.per = []
        for f in sols:
            sy, se = {}, {}
            for g in (subs(f) if f else ()):
                a = alpha(g)
                if a not in cache: cache[a] = meaning(d, g, voc)
                m = cache[a]
                if m is None or m[0] in s.wordkeys: continue
                k, t = m; z = size(g); sy[a] = z; se[k] = min(z, se.get(k, 99)); s.tab[k] = t; s.formula[k] = g if z < s.cheap.get(k, 99) else s.formula[k]; s.cheap[k] = min(z, s.cheap.get(k, 99)); s.forms[k].add(a); s.s2m[a] = k
            s.per.append((sy, se)); s.syn.update(sy.keys()); s.sem.update(se.keys())
        s.symsize = {a: z for sy, _ in s.per for a, z in sy.items()}; s.total = sum(size(f) for f in sols if f)
    def ranked(s, pairs):
        out, seen = [], set()
        for sc, k in sorted(pairs, key=lambda q: -q[0]):
            if k not in seen: seen.add(k); out.append((sc, k, s.tab[k]))
        return out
    def random(s, r): L = list(s.syn); return s.ranked([(r.random(), s.s2m[a]) for a in L])
    def freq(s, r): return s.ranked([(n + 1e-3 * r.random(), s.s2m[a]) for a, n in s.syn.items()])
    def mdl(s, r): return s.ranked([((n * (s.symsize[a] - 1) - s.symsize[a]) / max(1, s.total) + 1e-6 * r.random(), s.s2m[a]) for a, n in s.syn.items()])
    def semfreq(s, r): return s.ranked([(n + 1e-3 * r.random(), k) for k, n in s.sem.items()])
    def semmdl(s, r):
        g = collections.Counter()
        for _, se in s.per: 
            for k, z in se.items(): g[k] += z - 1
        return s.ranked([((g[k] - s.cheap[k]) / max(1, s.total) + 1e-6 * r.random(), k) for k in g])
    def diversity(s, r): return s.ranked([(len(v) + 1e-3 * r.random(), k) for k, v in s.forms.items()])
    def stitch(s, r, canon=None, it=4):
        """Stitch, run once for each largest arity 0 to 3. Its word-shaped abstractions (holes filled by variables) are ranked by its own utility; templates with formula-shaped holes cannot be words here and are counted in s.templates"""
        pr = ['(lam (lam (lam ' + lam(canon(f) if canon else f, {0: 0, 1: 1, 2: 2}, 3) + ')))' for f in s.sols if f]; best = {}; s.templates = 0
        if not pr: return []
        for ar in range(4):
            q = stitch_core.compress(pr, iterations=it, max_arity=ar, silent=True, **STITCH); body = {a.name: a.body for a in q.abstractions}
            for a, j in zip(q.abstractions, q.json['abstractions']):
                b = a.body
                try:
                    for _ in range(8):
                        if 'fn_' not in b: break
                        b = inline(b, body)
                    e = parse(b); t = table_of(s.d, s.voc, e)
                    if t is None: s.templates += 1; t = peel(s, e)      # a template with formula-shaped holes: credit the largest word-shaped part inside it
                except IndexError: t = None
                if t is None: continue
                k = s.d.key(t)
                if k not in s.wordkeys: s.tab.setdefault(k, t); best[k] = max(best.get(k, 0), j['utility'] / q.json['original_cost'])
        return s.ranked([(u + 1e-6 * r.random(), k) for k, u in best.items()])
    def excess(s, null, r, by='llr'):
        """proposed: recurrence of a meaning beyond what the vocabulary's own habits predict. null: a Corpus of the vocabulary's own random statements"""
        n0 = max(1, sum(f is not None for f in null.sols)); n1 = max(1, sum(f is not None for f in s.sols)); out = []
        for k, n in s.sem.items():
            lam_ = (null.sem.get(k, 0) + .5) / (n0 + 1) * n1; llr = n * np.log(n / lam_) - (n - lam_) if n > lam_ else 0; out.append((llr + 1e-6 * r.random(), k))
        return s.ranked(out)
def _excess_mdl(s, null, r):
    """compression by meaning, counting only the part of the recurrence that the null does not predict"""
    n0 = max(1, sum(f is not None for f in null.sols)); n1 = max(1, sum(f is not None for f in s.sols)); g = collections.Counter()
    for _, se in s.per:
        for k, z in se.items(): g[k] += z - 1
    return s.ranked([((g[k] * max(0, 1 - (null.sem.get(k, 0) + .5) / (n0 + 1) * n1 / s.sem[k]) - s.cheap[k]) / max(1, s.total) + 1e-6 * r.random(), k) for k in g])
Corpus.excess_mdl = _excess_mdl
def inline(b, body):
    """expand fn_i calls inside an abstraction body"""
    def sub(e, args): return args[int(e[1:])] if isinstance(e, str) and e[0] == '#' else [sub(q, args) for q in e] if isinstance(e, list) else e
    def go(e):
        if isinstance(e, str): return parse(body[e]) if e.startswith('fn_') else e
        if isinstance(e[0], str) and e[0].startswith('fn_'): return sub(parse(body[e[0]]), [go(q) for q in e[1:]])
        return [go(q) for q in e]
    def st(e): return e if isinstance(e, str) else '(' + ' '.join(st(q) for q in e) + ')'
    return st(go(parse(b)))
