"""New evaluation domains (none used before), and vocabularies whose words are drawn at random instead of chosen by us."""
import itertools, numpy as np
from gen import *
x, y, z = 0, 1, 2
def graphs(n=5, N=110):
    r = np.random.default_rng(20261224); A = np.zeros((N, n, n), bool)
    for i in range(N): u = np.triu(r.random((n, n)) < r.choice([.2, .4, .6, .8]), 1); A[i] = u | u.T
    return Dom('graphs', [n] * N, dict(E=A, eq=np.eye(n, dtype=bool)[None].repeat(N, 0)), dict(leaf=(1, ('ey', ('and', ('E', x, y), ('az', ('imp', ('E', x, z), ('eq', y, z)))))), universal=(1, ('ay', ('or', ('eq', x, y), ('E', x, y)))), common=(2, ('ez', ('and', ('E', x, z), ('E', z, y)))), twins=(2, ('az', ('and', ('imp', ('E', x, z), ('E', y, z)), ('imp', ('E', y, z), ('E', x, z))))),
        triangle=(2, ('and', ('E', x, y), ('ez', ('and', ('E', x, z), ('E', y, z))))), dominated=(2, ('az', ('imp', ('E', x, z), ('or', ('eq', y, z), ('E', y, z))))), trianglefree=(0, ('ax', ('ay', ('not', ('and', ('E', x, y), ('ez', ('and', ('E', x, z), ('E', y, z)))))))), diameter2=(0, ('ax', ('ay', ('or', ('or', ('eq', x, y), ('E', x, y)), ('ez', ('and', ('E', x, z), ('E', z, y)))))))))
def posets(n=5, N=110):
    r = np.random.default_rng(20261225); A = []
    while len(A) < N:
        R = np.triu(r.random((n, n)) < r.choice([.2, .4, .6, .8]), 1)
        for k in range(n): R |= R[:, k:k + 1] & R[k:k + 1]
        p = r.permutation(n); A.append((R | np.eye(n, dtype=bool))[np.ix_(p, p)])
    return Dom('posets', [n] * N, dict(le=np.array(A), eq=np.eye(n, dtype=bool)[None].repeat(N, 0)), dict(comparable=(2, ('or', ('le', x, y), ('le', y, x))), minimal=(1, ('ay', ('imp', ('le', y, x), ('le', x, y)))), maximal=(1, ('ay', ('imp', ('le', x, y), ('le', y, x)))), bottom=(1, ('ay', ('le', x, y))), covers=(2, ('and', ('not', ('eq', x, y)), ('and', ('le', x, y), ('az', ('imp', ('and', ('le', x, z), ('le', z, y)), ('or', ('eq', z, x), ('eq', z, y))))))),
        meets=(2, ('ez', ('and', ('le', z, x), ('le', z, y)))), chain=(0, ('ax', ('ay', ('or', ('le', x, y), ('le', y, x))))), directed=(0, ('ax', ('ay', ('ez', ('and', ('le', x, z), ('le', y, z))))))))
def groupoids(N=110):
    """groups, semigroups and random products on up to 4 points; mul(x, y, z): x y = z"""
    r = np.random.default_rng(20261226); T = []; n = 4
    for m in (2, 3, 4): T += [(m, lambda a, b, m=m: (a + b) % m), (m, lambda a, b, m=m: a * b % m), (m, lambda a, b: min(a, b)), (m, lambda a, b: max(a, b)), (m, lambda a, b: a), (m, lambda a, b: b)]
    T += [(4, lambda a, b: a ^ b), (4, lambda a, b: a & b), (4, lambda a, b: a | b)]; W = [(m, np.array([[f(a, b) for b in range(m)] for a in range(m)])) for m, f in T]
    while len(W) < N: m = int(r.integers(2, 5)); q = r.integers(0, m, (m, m)); u = r.random(); q = np.triu(q) + np.triu(q, 1).T if u < .35 else q; np.fill_diagonal(q, range(m)) if .2 < u < .6 else None; W.append((m, q))
    A = np.zeros((N, n, n, n), bool)
    for i, (m, q) in enumerate(W):
        for a in range(m):
            for b in range(m): A[i, a, b, q[a, b]] = True
    return Dom('groupoids', [m for m, _ in W], dict(mul=A, eq=np.array([np.eye(n, dtype=bool) & (np.arange(n) < m) for m, _ in W])), dict(central=(1, ('ay', ('ez', ('and', ('mul', x, y, z), ('mul', y, x, z))))), rdivides=(2, ('ez', ('mul', z, x, y))), commute=(2, ('ez', ('and', ('mul', x, y, z), ('mul', y, x, z)))), leftunit=(1, ('ay', ('mul', x, y, y))), absorbs=(1, ('ay', ('and', ('mul', x, y, x), ('mul', y, x, x)))), ldivides=(2, ('ez', ('mul', x, z, y))),
        commutative=(0, ('ax', ('ay', ('ez', ('and', ('mul', x, y, z), ('mul', y, x, z)))))), band=(0, ('ax', ('mul', x, x, x)))))
def strings(n=6, lens=(3, 4, 5, 6)):
    """words over two letters, one of three lengths; lt: position order, a: letter at the position is 'a'"""
    W = [w for m in lens for w in itertools.product((0, 1), repeat=m)]; A = np.zeros((len(W), n), bool)
    for i, w in enumerate(W): A[i, :len(w)] = w
    s = np.array([len(w) for w in W]); k = np.arange(n); m = k[None] < s[:, None]; return Dom('strings', list(s), dict(lt=(k[:, None] < k)[None] & m[:, :, None] & m[:, None], a=A, eq=np.eye(n, dtype=bool)[None] & m[:, :, None]), dict(first=(1, ('ay', ('not', ('lt', y, x)))), last=(1, ('ay', ('not', ('lt', x, y)))), next=(2, ('and', ('lt', x, y), ('az', ('not', ('and', ('lt', x, z), ('lt', z, y)))))), same=(2, ('and', ('imp', ('a', x), ('a', y)), ('imp', ('a', y), ('a', x)))),
        seenbefore=(1, ('ey', ('and', ('lt', y, x), ('a', y)))), startsa=(0, ('ex', ('and', ('a', x), ('ay', ('not', ('lt', y, x)))))), sorted=(0, ('ax', ('ay', ('imp', ('and', ('lt', x, y), ('a', x)), ('a', y))))), inversion=(2, ('and', ('lt', x, y), ('and', ('a', x), ('not', ('a', y)))))))
EVAL2 = [graphs, posets, groupoids, strings]; ALL = {f.__name__: f for f in D.DEV + D.EVAL + EVAL2}
def domain(name, vocab, seed):
    """vocab 'textbook': our words. 'random': as many words, each a random meaning with a shortest base-language definition of 3 to 6 symbols"""
    d = ALL[name]()
    if vocab == 'textbook': return d
    b = Solver(d, d.base, 30000, 0); dep = b.deps(); r = np.random.default_rng([seed, 31]); known = set(known_keys(d, d.base)); words = {}; words_k = []
    for _ in range(5000):
        if len(words) == len(d.words): break
        k = int(r.integers(3)); c = int(r.integers(3, 7)); ix = np.flatnonzero((b.cost == c) & (dep == (1 << k) - 1))
        if not len(ix): continue
        i = int(ix[r.integers(len(ix))]); t = d.project(b.table(i), range(k)); q = t.sum() / d.project(d.valid, range(k)).sum(); key = d.key(t)
        if key in known or not .08 <= q <= .92: continue
        inst = known_keys(d, {'q': t})
        if inst & set(words_k): continue       # an existing word would be this one with arguments identified
        known |= inst; words_k.append(key); words[f'w{len(words)}'] = (k, b.expr(i))
    return Dom(name, list(d.sizes), d.base, words)
if __name__ == '__main__':      # structure only: definitions, leakage, how many statements exist. Nothing is scored.
    for n in ALL:
        for v in ('textbook', 'random'):
            d = domain(n, v, 0); ks = [d.key(t) for t in d.words.values()]; assert len(set(ks)) == len(ks), n
            for w, k in zip(d.words, ks): assert k not in known_keys(d, d.vocab((w,))), (n, v, w)
            for w, t in d.words.items(): m = d.project(d.valid, range(t.ndim - 1)); assert t.any() and not (t == m).all(), (n, w)
            s = Solver(d, d.vocab(), 60000); print(f"{n:13}{v:9} worlds {d.W:4} words {len(d.words)}  statements available {len(statements(d, s, np.random.default_rng(0), 500))}")
