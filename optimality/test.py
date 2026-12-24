"""python test.py   every generator returns formulas with exactly the statement's meaning, of the promised size; scores behave on planted cases"""
from exp import *; import report
r = np.random.default_rng(1); n = collections.Counter()
for name in ALL:
    for v in ('textbook', 'random'):
        d = domain(name, v, 1); full = Solver(d, d.vocab(), 20000, 1); w = list(d.words)[int(r.integers(len(d.words)))]; s = Solver(d, d.vocab((w,)), 20000, 1); voc = s.voc; z = Sampler(s); g = Greedy(s); i = lookup(s, pack(d.inst(d.words[w], range(d.words[w].ndim - 1)))); body = s.expr(i, r) if i >= 0 else d.defs[w][1]
        for p in statements(d, full, r, 8):
            tt = np.unpackbits(p['t'].view(np.uint8), bitorder='little')[:d.valid.size].reshape(d.valid.shape).astype(bool); same = lambda f: (d.ev(f, voc) == tt).all(); a = full.solve(p['t'], r); b = s.solve(p['t'], r); e = spell(a[1], w, body); assert same(e) and w not in words_in(e); n['author'] += 1
            for win in (4, 9, 99): f = peephole(s, e, win, r); assert same(f) and size(f) <= size(e); n['shortened'] += 1; b_ = pack(tt); k_ = s.find(L.hash(s.h, b_.ctypes.data)); assert win < 99 or k_ < 0 or size(f) == s.cost[k_], (name, 'a stored meaning must be shortened fully')
            vs = tuple(k for k in range(3) if not (d.inst(d.project(tt, [u for u in range(3) if u != k]), [u for u in range(3) if u != k]) == tt).all())
            for q in (None, r): f = g.solve(tt, vs, q); assert f is None or same(f); n['greedy'] += f is not None
            if not b: continue
            o = size(tidy(b[1])); f = pad(b[1], o + 5, r); assert same(f) and size(f) >= o + 5; wk = known_keys(d, voc); new = lambda f: {m[0] for h in subs(f) if (m := meaning(d, h, voc))} - wk; assert new(f) == new(b[1]); n['padded'] += 1       # no new meanings
            for sl in (0, 2, 4):
                for f in z.sample(p['t'], o, sl, r, 4): assert same(f) and size(f) <= o + sl; n['sampled'] += 1
# best-of-task score: a longer solution earns only what is left after its extra length
d = D.relations(); voc = d.vocab(('symmetric',)); wk = known_keys(d, voc); sy = ('ax', ('ay', ('imp', ('R', 0, 1), ('R', 1, 0)))); k = d.key(d.words['symmetric']); T = ('transitive',); m = Multi(d, voc, [[('and', sy, T)], [('and', T, T), ('and', sy, T)], []], wk, {}); assert m.per[0][k] == size(sy) - 1 and m.per[1][k] == size(sy) - 1 - (size(sy) + 2 - 3) and m.per[2] == {}
m = Multi(d, voc, [[('and', sy, h)] for h in (T, ('serial',), ('reflexive',))], wk, {}); assert m.semmdl(r)[0] == k and m.stitch(r)[0] == k and k in m.semfreq(r)[:2]
m = Multi(d, voc, [[('and', ('or', h, h), h), ('and', sy, h)] for h in (T, ('serial',), ('reflexive',))], wk, {}); assert m.stitch(r)[:1] == [k] and len(m.sols[0]) == 2       # Stitch with several solutions per task
print(dict(n), 'all formulas mean what they should; scores correct on planted cases')
