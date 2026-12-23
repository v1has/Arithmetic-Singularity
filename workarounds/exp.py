"""One block of the controlled experiment: python exp.py <domain> <seed> <ties: random|canonical> <generator: uniform|stress|natural> <budget> <out.jsonl>"""
import sys, json, time, zlib
from methods import *; import nature
NAME, SEED, TIES, GEN, BUD, OUT = sys.argv[1], int(sys.argv[2]), sys.argv[3], sys.argv[4], int(sys.argv[5]), sys.argv[6]
TRAIN, TEST, NULL, FAIL = 60, 100, 400, 16
CAP = 1500 if GEN == 'natural' else 6000; d = nature.domain(NAME); rnd = np.random.default_rng([SEED, zlib.crc32(NAME.encode())]); tie = (lambda: rnd) if TIES == 'random' else (lambda: None)
def skew(names):
    """distorted generator: every word gets a random popularity between 0.05 and 1; a statement is kept with the product of its words' popularities"""
    q = {w: float(np.exp(rnd.uniform(np.log(.05), 0))) for w in names}; return lambda ws: float(np.prod([q.get(w, 1) for w in set(ws)]) ** .5)
def evaluate(solver, test, masks):
    c = []; ok = hit = 0
    for p, m in zip(test, masks):
        r = solver.solve(p['t'], None, CAP); c.append(r[0] if r else FAIL); ok += r is not None; f, n, g = solver.fit(p['t'], m); hit += g / n if f > 0 else 0
    return float(np.mean(c)), ok / len(test), hit / len(test)
def small_masks(k):
    """what a learner sees: 12 of the worlds, or in arithmetic the arguments up to 6"""
    if d.W < 20: 
        ix = np.indices(d.valid.shape); s = ((ix[1] <= 6) & (ix[2] <= 6) & (ix[3] <= 6)) if d.W == 1 else np.isin(ix[0], range((d.W + 1) // 2)); return [pack(s & d.valid)] * k
    out = []
    for _ in range(k): m = np.zeros(d.W, bool); m[rnd.choice(d.W, 12, replace=False)] = True; out.append(pack(m[:, None, None, None] & d.valid))
    return out
full = Solver(d, d.vocab(), BUD, SEED); names = list(d.words); w0 = skew(list(d.vocab())) if GEN == 'stress' else None
def noise(train):
    """stress only: some training statements are replaced by random ones that no short formula describes"""
    if GEN != 'stress': return train
    out = list(train)
    for i in range(int(rnd.integers(0, 13))): t = (rnd.random(d.valid.shape[:2 if d.W <= 20 else 1]) < .5); t = d.inst(t, range(t.ndim - 1)); out[i] = dict(key=None, t=pack(t), cost=FAIL, arity=t.ndim - 1)
    return out
POOL = None
if GEN == 'natural':       # keep what the full vocabulary can express (this favours detection); half to train, half to test
    POOL = nature.pool(d); q = rnd.permutation(len(POOL))[:400]; POOL = [POOL[i] for i in sorted(q) if full.solve(POOL[i]['t'], None, CAP)]; TRAIN = min(60, len(POOL) // 2); TEST = min(100, len(POOL) - TRAIN)
def draw(s):
    if POOL: q = rnd.permutation(len(POOL)); return [POOL[i] for i in q[:TRAIN]], [POOL[i] for i in q[TRAIN:TRAIN + TEST]]
    B = statements(d, s, rnd, TRAIN + TEST, weight=w0); return noise(B[:TRAIN]), B[TRAIN:]
base_train, base_test = draw(full); M = small_masks(TEST); fo = open(OUT, 'a')
conds = [('complete', None)] * 4 + [('hidden', w) for w in names] + [('unused', w) for w in rnd.choice(names, 3, replace=False) if GEN != 'natural']
for kind, w in conds:
    t0 = time.time(); voc = d.vocab((w,) if w else ()); s = full if w is None else Solver(d, voc, BUD, SEED); hk = d.key(d.words[w]) if w else None
    if kind != 'hidden':       # controls get fresh statements. 'unused': the word is hidden, but the statements come from people who never had it
        train, test = draw(s)
    else: train, test = base_train, base_test
    r = [s.solve(p['t'], tie(), CAP) for p in train]; r0 = [full.solve(p['t'], None, CAP) for p in train] if kind == 'hidden' else r; sols = [q and q[1] for q in r]; c = Corpus(d, voc, sols); N = statements(d, s, rnd, NULL); null = Corpus(d, voc, [s.solve(p['t'], tie())[1] for p in N])
    canon = {}
    def canonical(f):
        """rewrite every subformula to the first formula found for its meaning"""
        if not any(isinstance(a, tuple) for a in f[1:]): return f
        i = s.find(L.hash(s.h, pack(d.ev(f, voc)).ctypes.data)); return s.expr(i) if i >= 0 else (f[0],) + tuple(canonical(a) for a in f[1:])
    T = {}; Q = {}
    for m, g in dict(random=c.random, freq=c.freq, mdl=c.mdl, stitch=c.stitch, canon_stitch=lambda r: c.stitch(r, canonical), semfreq=c.semfreq, semmdl=c.semmdl, diversity=c.diversity, excess=lambda r: c.excess(null, r), excess_mdl=lambda r: c.excess_mdl(null, r)).items(): t = time.time(); Q[m] = g(rnd); T[m] = time.time() - t
    # cheapest new meaning, wherever it occurs or not
    dep = s.__dict__.setdefault('_dep', s.deps()); L2 = [i for i in np.flatnonzero(s.cost == 2)]; rnd.shuffle(L2); Q['simplest'] = []
    for i in L2:
        t = s.table(i); vs = [v for v in range(3) if dep[i] >> v & 1]; q = d.project(t, vs); k = d.key(q)
        if k not in c.wordkeys: Q['simplest'] = [(0, k, q)]; break
    row = dict(domain=NAME, seed=SEED, ties=TIES, gen=GEN, budget=BUD, qc=QC, kind=kind, word=w, classes=s.N, tried=s.tried)
    if kind != 'complete' and w: i = s.find(L.hash(s.h, pack(d.inst(d.words[w], range(d.words[w].ndim - 1))).ctypes.data)); row['workaround'] = int(s.cost[i]) if i >= 0 else None
    if kind == 'hidden': row['harder'] = sum(b is not None and (q is None or q[0] > b[0]) for b, q in zip(r0, r)); row['harder_solved'] = sum(b is not None and q is not None and q[0] > b[0] for b, q in zip(r0, r)); row['visible'] = sum(hk in se for _, se in c.per)
    row['stat'] = dict(fail=sum(q is None for q in r) / TRAIN, meancost=float(np.mean([q[0] if q else FAIL for q in r])), **{m: (float(Q[m][0][0]) if Q[m] else 0.) for m in Q if m not in ('random', 'simplest')})
    row['rank'] = {m: next((i for i, q in enumerate(v) if q[1] == hk), None) for m, v in Q.items()} if w else {}
    # search baseline: try each shortlisted word and keep the one that shortens the training statements most
    small = max(BUD // 3, 20000); t = time.time(); cand = {q[1]: q[2] for m in ('freq', 'mdl', 'stitch', 'canon_stitch', 'semfreq', 'semmdl', 'excess', 'excess_mdl', 'simplest') for q in Q[m][:5]}
    def total(v): z = Solver(d, v, small, SEED); return float(np.mean([(q := z.solve(p['t'], None, 2000)) and q[0] or FAIL for p in train]))
    z0 = total(voc); best = sorted(((z0 - total({**voc, 'new': q}), rnd.random(), k) for k, q in cand.items()), reverse=True); Q['search'] = [(g, k, cand[k]) for g, _, k in best]; T['search'] = time.time() - t; row['stat']['search'] = best[0][0] if best else 0.; row['rank']['search'] = next((i for i, q in enumerate(Q['search']) if q[1] == hk), None) if w else None
    row['formula'] = {m: c.formula.get(Q[m][0][1]) for m in ('mdl', 'semmdl', 'excess_mdl', 'search') if Q[m]}; row['templates'] = c.templates
    # the same search with the shortlist drawn from syntax only, or from meaning only
    for m, src in (('search_syn', ('freq', 'mdl', 'stitch')), ('search_sem', ('semfreq', 'semmdl', 'excess_mdl'))): ok = {q[1] for v in src + ('simplest',) for q in Q[v][:5]}; Q[m] = [q for q in Q['search'] if q[1] in ok]; row['rank'][m] = next((i for i, q in enumerate(Q[m]) if q[1] == hk), None) if w else None; row['stat'][m] = float(Q[m][0][0]) if Q[m] else 0.
    if w: Q['oracle'] = [(0, hk, d.words[w])]
    cache = {}; row['valid'] = dict(none=evaluate(s, test, M)); 
    for m, v in Q.items():
        if not v: row['valid'][m] = row['valid']['none']; continue
        k = v[0][1]
        if k not in cache: cache[k] = evaluate(Solver(d, {**voc, 'new': v[0][2]}, BUD, SEED), test, M)
        row['valid'][m] = cache[k]
    row['time'] = {k: round(v, 3) for k, v in T.items()}; row['secs'] = round(time.time() - t0, 1); fo.write(json.dumps(row) + '\n'); fo.flush()
