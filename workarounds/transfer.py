"""Do words recovered in one domain help in another?   python transfer.py <dir with relations blocks> <target domain> <seed> <budget> <out.jsonl>
Formulas recovered over a bare relation R are read as statements about f (maps, dynamics) or p (permutations). The target starts from its base words only."""
import sys, json, glob, zlib
from methods import *; from verify import tup, free, size
src, name, seed, bud, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), int(sys.argv[4]), sys.argv[5]
d = {f.__name__: f for f in D.EVAL}[name](); r = np.random.default_rng([seed, 77, zlib.crc32(name.encode())]); sym = dict(maps='f', dynamics='f', permutations='p')[name]; full = Solver(d, d.vocab(), bud, seed); test = statements(d, full, r, 100)
RW = D.rel_words()
def expand(f, sub=None):
    """replace relation words by their definitions and R by the target's symbol; variables are kept apart by evaluating words as tables"""
    voc = {**d.base, 'R': d.base[sym]}
    for w, (k, g) in RW.items(): voc[w] = d.project(d.ev(g, voc), range(k))
    t = d.ev(f, voc); return d.project(t, sorted(free(f)))
rows = [json.loads(l) for q in sorted(glob.glob(src + '/relations-*-random-uniform.jsonl')) for l in open(q)]; got = {}
for x in rows:
    f = x['formula'].get('semmdl') if x['kind'] == 'hidden' else None
    if f: got.setdefault(x['seed'], []).append(tup(f))
def usable(ts):
    base = known_keys(d, d.base); o, seen = [], set(base)
    for t in ts:
        m = d.project(d.valid, range(t.ndim - 1)); k = d.key(t)
        if k not in seen and t.any() and not (t == m).all(): seen.add(k); o.append(t)
    return o
def cost(words): s = Solver(d, {**d.base, **{f'n{i}': t for i, t in enumerate(words)}}, bud, seed); q = [s.solve(p['t'], None) for p in test]; return float(np.mean([a[0] if a else 16 for a in q])), float(np.mean([a is not None for a in q]))
sd = sorted(got)[seed % len(got)]; W = usable([expand(f) for f in got[sd]]); k = len(W)
R0 = D.relations(); rs = Solver(R0, {'R': R0.base['R'], 'eq': R0.base['eq']}, 40000, seed); dep = rs.deps(); sizes = [size(f) for f in got[sd]]; rnd = []
for _ in range(200):          # random relation meanings of the same formula sizes and at most two arguments, carried over in the same way
    c = int(np.clip(sizes[int(r.integers(len(sizes)))], 2, rs.cost.max())); i = int(r.choice(np.flatnonzero((rs.cost == c) & np.isin(dep, (0, 1, 3))))); rnd = usable([*rnd, expand(rs.expr(i))])
    if len(rnd) >= k: break
json.dump(dict(target=name, seed=seed, words=k, none=cost([]), transferred=cost(W), random=cost(rnd[:k]), native=cost([t for w, t in d.words.items()][:k]), all_native=cost(list(d.words.values()))), open(out, 'w'))
