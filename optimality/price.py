"""POST HOC, designed after the scorecard.  python price.py <domain> <textbook|random> <seed> <out>
For each statement made harder by a hidden word: size of the shortest formula known from any source, and of the shortest known formula that still contains a part meaning the hidden word.
The difference is the price of keeping the concept visible (an upper bound: a shorter one with a trace may exist, and so may a shorter one without)."""
import sys, json, zlib
from domains2 import *
def main(name, vocab, seed, out):
    d = domain(name, vocab, seed); full = Solver(d, d.vocab(), 60000, seed); fs = Sampler(full); fo = open(out, 'w')
    for w in d.words:
        r = np.random.default_rng([seed, 77, zlib.crc32(f'{name}{vocab}{w}'.encode())]); voc = d.vocab((w,)); s = Solver(d, voc, 60000, seed); big = Solver(d, voc, 300000, seed); sm, bm = Sampler(s), Sampler(big); hk = d.key(d.words[w]); cache = {}
        i = lookup(big, pack(d.inst(d.words[w], range(d.words[w].ndim - 1)))); body = big.expr(i, r) if i >= 0 else d.defs[w][1]
        def has(f):
            for g in subs(f):
                if g not in cache: m = meaning(d, g, voc); cache[g] = m and m[0]
                if cache[g] == hk: return True
            return False
        for p in statements(d, full, r, 60):
            t = p['t']; a = full.solve(t, r); b = s.solve(t, r)
            if b and b[0] <= a[0]: continue
            c = big.solve(t, r); F = []; T5 = []
            if b: f = tidy(b[1]); F.append(f); T5 = sm.sample(t, size(f), 0, r, 25); F += T5
            if c: f = tidy(c[1]); F.append(f); F += bm.sample(t, size(f), 0, r, 25)
            au = []
            for e in [a[1]] + fs.sample(t, size(tidy(a[1])), 2, r, 25):
                if w in words_in(e): e = tidy(spell(e, w, body)); au.append(e); e2 = tidy(peephole(big, e, 99, r)); au.append(e2)
            K = list(dict.fromkeys(F + au)); assert all((pack(d.ev(f, voc)) == t).all() for f in (au[:2] + F[:1] + F[-1:])); o = min(map(size, K)); H_ = [f for f in K if has(f)]; best = [f for f in K if size(f) == o]; blind = [f for f in F if size(f) == o]
            fo.write(json.dumps(dict(domain=name, vocab=vocab, seed=seed, word=w, solved=bool(b), solved_big=bool(c), known=o, solver=size(F[0]) if b else None, bigsize=size(tidy(c[1])) if c else None, one=bool(b) and has(F[0]), price=min(map(size, H_)) - o if H_ else None, best=len(best), best_trace=sum(map(has, best)), blind=len(blind), blind_trace=sum(map(has, blind)))) + '\n')
if __name__ == '__main__': main(sys.argv[1], sys.argv[2], int(sys.argv[3]), sys.argv[4])
