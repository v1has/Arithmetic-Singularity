"""EXPLORATORY, designed after the scorecard.  python exhaust.py <domain> <word> <seed> <out.jsonl>
Ignore recurrence: try every meaning of cost 2 to 4 with at most two arguments as a new word, keep those that shorten the training statements most.
Three rounds with growing solver budgets (1,000, 5,000, 20,000 meanings). 'none' as word = nothing hidden."""
import sys, json, time, zlib
from methods import *
name, w, seed, out = sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4]; t0 = time.time()
d = {f.__name__: f for f in D.DEV + D.EVAL}[name](); r = np.random.default_rng([seed, 4242, zlib.crc32((name + w).encode())]); full = Solver(d, d.vocab(), 60000, seed); B = statements(d, full, r, 160); train, test = B[:60], B[60:]
hid = () if w == 'none' else (w,); voc = d.vocab(hid); s = Solver(d, voc, 20000, seed); known = set(known_keys(d, voc)); cand = {}; dep = s.deps()
for i in np.flatnonzero((s.cost >= 2) & (s.cost <= 4)):
    vs = [v for v in range(3) if dep[i] >> v & 1]
    if len(vs) > 2: continue
    q = d.project(s.table(i), vs); k = d.key(q)
    if k not in known: known.add(k); cand[k] = q
def total(v, bud, ps, cap=2000): z = Solver(d, v, bud, seed); return float(np.mean([(q := z.solve(p['t'], None, cap)) and q[0] or 16 for p in ps]))
hk = d.key(d.words[w]) if hid else None; left = list(cand); ranks = []; r.shuffle(left)
for bud, keep in ((1000, 150), (5000, 30), (20000, 5)):
    z0 = total(voc, bud, train); g = {k: z0 - total({**voc, 'new': cand[k]}, bud, train) for k in left}; left = sorted(left, key=lambda k: -g[k]); ranks.append(left.index(hk) if hk in left else None); best = g[left[0]]; left = left[:keep]
# recurrence methods on the same corpus, with the larger budget and random ties of the main experiment
s6 = Solver(d, voc, 60000, seed); sol = [s6.solve(p['t'], r) for p in train]; c = Corpus(d, voc, [q and q[1] for q in sol]); R = {m: getattr(c, m)(r) for m in ('stitch', 'semmdl', 'semfreq', 'mdl')}; rr = {m: next((i for i, q in enumerate(v) if q[1] == hk), None) for m, v in R.items()}
new = lambda q: {**voc, 'new': q}
i6 = [full.solve(p['t'], None) for p in train]; harder = sum(b is not None and (a is None or a[0] > b[0]) for a, b in zip(sol, i6)); visible = sum(hk in se for _, se in c.per)
ev = lambda v: total(v, 60000, test, 6000)
json.dump(dict(domain=name, word=w, seed=seed, candidates=len(cand), reachable=hk in cand, harder=harder, visible=visible, ranks=ranks, rank_rec=rr, stat=best, none=ev(voc), rec={m: ev(new(v[0][2])) if v else None for m, v in R.items() if m in ('stitch', 'semmdl')}, found=ev({**voc, 'new': cand[left[0]]}), oracle=ev(d.vocab()), secs=round(time.time() - t0)), open(out, 'w'))
