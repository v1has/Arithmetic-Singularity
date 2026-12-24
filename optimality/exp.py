"""One block: python exp.py <domain> <textbook|random> <seed> <out.jsonl>
For each hidden word: the same 60 statements, solved in many ways; each set of solutions then proposes one new word; the word is judged on 80 unseen statements."""
import sys, json, time, zlib, collections
from domains2 import *
CONDS = dict(short1=(0, 0), ties5=(0, 5), ties25=(0, 25), near1=(2, 1), near5=(2, 5), near25=(2, 25), far1=(4, 1), far5=(4, 5)); FAIL = 16; BUD = 60000; EB = 20000
class Multi:
    """solutions per statement: list of lists of formulas; opt: shortest size known to this solver, or None"""
    def __init__(s, d, voc, sols, wk, cache):
        s.d, s.voc, s.sols, s.wk = d, voc, sols, wk; s.tab, s.form = {}, {}; s.per = []
        for fs in sols:
            if not fs: s.per.append({}); continue
            o = min(size(f) for f in fs); g = {}
            for f in fs:
                e = size(f) - o; seen = {}
                for p in subs(f):
                    if p not in cache: m = meaning(d, p, voc); cache[p] = None if m is None or m[0] in wk else m
                    m = cache[p]
                    if m is None: continue
                    k, t = m; z = size(p); s.tab[k] = t; seen[k] = min(z, seen.get(k, 99)); s.form[k] = p if k not in s.form or z < size(s.form[k]) else s.form[k]
                for k, z in seen.items(): g[k] = max(z - 1 - e, g.get(k, 0))
            s.per.append(g)
        s.total = max(1, sum(min(size(f) for f in fs) for fs in sols if fs))
    def rank(s, sc, r): return [k for _, _, k in sorted(((-v, r.random(), k) for k, v in sc.items()))]
    def semfreq(s, r): c = collections.Counter(k for g in s.per for k in g); return s.rank(c, r)
    def semmdl(s, r):
        c = collections.Counter()
        for g in s.per:
            for k, v in g.items(): c[k] += v
        return s.rank({k: v - size(s.form[k]) for k, v in c.items()}, r)
    def stitch(s, r):
        pr, ta = [], []
        for i, fs in enumerate(s.sols):
            for f in fs: pr.append('(lam (lam (lam ' + lam(f, {0: 0, 1: 1, 2: 2}, 3) + ')))'); ta.append(str(i))
        best = {}; c = type('C', (), dict(d=s.d, voc=s.voc, wordkeys=s.wk))()
        if not pr: return []
        for ar in range(3):
            q = stitch_core.compress(pr, iterations=2, max_arity=ar, silent=True, **(dict(tasks=ta) if len(set(ta)) < len(ta) else {}), **STITCH); body = {a.name: a.body for a in q.abstractions}
            for a, j in zip(q.abstractions, q.json['abstractions']):
                try: e = parse(M.inline(a.body, body)); t = table_of(s.d, s.voc, e); t = peel(c, e) if t is None else t
                except (IndexError, KeyError, RecursionError): t = None
                if t is None: continue
                k = s.d.key(t)
                if k not in s.wk: s.tab.setdefault(k, t); best[k] = max(best.get(k, 0), j['utility'])
        return s.rank(best, r)
def block(name, vocab, seed, out, only=None, conds=None):
    d = domain(name, vocab, seed); full = Solver(d, d.vocab(), BUD, seed); fo = open(out, 'a')
    for w in (only or d.words):
        r = np.random.default_rng([seed, zlib.crc32(f'{name}{vocab}{w}'.encode())]); B = statements(d, full, r, 380); test, train, more = B[:80], B[80:140], B[140:]
        voc = d.vocab((w,)); s = Solver(d, voc, BUD, seed); hk = d.key(d.words[w]); wk = known_keys(d, voc); smp, gr = Sampler(s), Greedy(s); T = {}; X = {}; t0 = time.time()
        i = s.find(L.hash(s.h, pack(d.inst(d.words[w], range(d.words[w].ndim - 1))).ctypes.data)); body = s.expr(i, r) if i >= 0 else d.defs[w][1]; reach = int(s.cost[i]) if i >= 0 else None
        bits = lambda p: np.unpackbits(p.view(np.uint8), bitorder='little')[:d.valid.size].reshape(d.valid.shape).astype(bool)
        a = [full.solve(p['t'], r) for p in train]; t = time.time(); b = [s.solve(p['t'], r) for p in train]; T['short1'] = time.time() - t; X['short1'] = [[tidy(q[1])] if q else [] for q in b]; opt = [size(x[0]) if x else None for x in X['short1']]; hard = [o is None or o > q[0] for o, q in zip(opt, a)]
        for c, (sl, k) in CONDS.items():
            if c == 'short1': continue
            t = time.time(); X[c] = [smp.sample(p['t'], o, sl, r, k) or [x[0]] if o else [] for p, o, x in zip(train, opt, X['short1'])]; T[c] = time.time() - t
            if k == 25: X[c] = [q if not x or any(size(f) == size(x[0]) for f in q) else q + x for q, x in zip(X[c], X['short1'])]
        for c in ('far1',): X['pad' + c[3:]] = [[pad(x[0], size(f), r) for f in fs] if x else [] for x, fs in zip(X['short1'], X[c])]
        fr = lambda p: tuple(v for v in range(3) if not (d.inst(d.project(p, [u for u in range(3) if u != v]), [u for u in range(3) if u != v]) == p).all()); t = time.time(); tb = [bits(p['t']) for p in train]; vs = [fr(x) for x in tb]
        X['greedy1'] = [[f] if (f := gr.solve(x, v)) else [] for x, v in zip(tb, vs)]; T['greedy1'] = time.time() - t; t = time.time(); X['greedy5'] = [list(dict.fromkeys(f for _ in range(5) if (f := gr.solve(x, v, r)))) for x, v in zip(tb, vs)]; T['greedy5'] = time.time() - t
        t = time.time(); q = [s.solve(p['t'], r) for p in more]; T['more'] = time.time() - t; X['more'] = X['short1'] + [[tidy(x[1])] if x else [] for x in q]
        # the same solver with five times the search budget
        t = time.time(); sb = Solver(d, voc, 5 * BUD, seed); q = [sb.solve(p['t'], r) for p in train]; X['big1'] = [[tidy(x[1])] if x else [] for x in q]; T['big1'] = time.time() - t; t = time.time(); zb = Sampler(sb); X['big5'] = [zb.sample(p['t'], size(x[0]), 0, r, 5) or x if x else [] for p, x in zip(train, X['big1'])]; T['big5'] = T['big1'] + time.time() - t; del zb, sb
        # an author who thinks with the hidden word and writes its definition out, then shortens with a window of so many symbols. Uses the hidden word: a reference, not a method
        au = [spell(q[1], w, body) for q in a]; X['author'] = [[tidy(f)] for f in au]
        for win in (5, 99): X[f'author{win}'] = [[tidy(peephole(s, f, win, r))] for f in au]
        # same statements as short1, never longer, but where the author's shortened formula is as short, take that one: only the choice differs
        X['pick'] = [[] if not x else y if size(y[0]) <= size(x[0]) else x for x, y in zip(X['short1'], X['author99'])]
        cache = {}; row = dict(domain=name, vocab=vocab, seed=seed, word=w, arity=d.words[w].ndim - 1, reach=reach, harder=sum(hard), unsolved=sum(o is None for o in opt), opt_beaten=sum(o is not None and size(f[0]) < o for o, f in zip(opt, X['author99'])), cond={}); P = {}
        for c, x in X.items():
            m = Multi(d, voc, x, wk, cache); n = len(train); pr = lambda i: hk in m.per[i]; H = [i for i in range(n) if hard[i]]; E_ = [i for i in range(n) if not hard[i] and x[i]]; l = [size(f) for i in range(n) for f in x[i]]
            q = dict(solved=sum(bool(y) for y in x[:n]), forms=sum(len(y) for y in x), length=float(np.mean(l)) if l else 0, excess=float(np.mean([size(f) - opt[i] for i in range(n) if opt[i] for f in x[i]] or [0])), meanings=float(np.mean([len(m.per[i]) for i in H if x[i]] or [0])), trace=sum(map(pr, H)), hard_solved=sum(bool(x[i]) for i in H), trace_easy=sum(map(pr, E_)), easy=len(E_), secs=round(T.get(c, 0), 2), rank={}, share=float(np.mean([hk in m.per[i] and 1 / len(m.per[i]) for i in H if m.per[i]] or [0])))
            for me in ('semfreq', 'semmdl', 'stitch'):
                if me == 'stitch' and c.endswith('25'): continue
                t = time.time(); L_ = getattr(m, me)(r); q['secs_' + me] = round(time.time() - t, 2); q['rank'][me] = L_.index(hk) if hk in L_ else None; P[c, me] = (L_[0], m.tab[L_[0]]) if L_ else None
            row['cond'][c] = q
        # strong baseline without any solutions: try every meaning of cost 2 to 4 as a word
        t = time.time(); se = Solver(d, voc, 20000, seed); dep = se.deps(); cand, kn = {}, set(wk)
        for i in np.flatnonzero((se.cost >= 2) & (se.cost <= 4)):
            v = [v for v in range(3) if dep[i] >> v & 1]
            if len(v) < 3:
                y = d.project(se.table(i), v); k = d.key(y)
                if k not in kn: kn.add(k); cand[k] = y
        def tot(v, bud, ps, cap): z_ = Solver(d, v, bud, seed); return [q[0] if (q := z_.solve(p['t'], None, cap)) else FAIL for p in ps]
        left = list(cand); r.shuffle(left)
        for bud, keep in ((2000, 25), (EB, 5)): left = sorted(left, key=lambda k: sum(tot({**voc, 'new': cand[k]}, bud, train, 1000)))[:keep]
        row['every'] = dict(rank=left.index(hk) if hk in left else None, among=hk in cand, candidates=len(cand), secs=round(time.time() - t, 1))
        P['every', ''] = (left[0], cand[left[0]]) if left else None; P['oracle', ''] = (hk, d.words[w]); z = list(cand); k = z[int(r.integers(len(z)))]; P['random', ''] = (k, cand[k]); val = {None: float(np.mean(tot(voc, EB, test, 3000)))}
        for p in P.values():
            if p and p[0] not in val: val[p[0]] = float(np.mean(tot({**voc, 'new': p[1]}, EB, test, 3000)))
        row['none'] = val[None]; row['value'] = {c + (':' + m if m else ''): val[p[0]] if p else val[None] for (c, m), p in P.items()}; row['secs'] = round(time.time() - t0, 1); fo.write(json.dumps(row) + '\n'); fo.flush()
if __name__ == '__main__': block(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4], sys.argv[5].split(',') if len(sys.argv) > 5 else None)
