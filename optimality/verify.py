"""python verify.py <domain> <textbook|random>   Do the traces mean the hidden word in general, or only on the small worlds tested?
Regenerates seed 0, collects the parts counted as traces, and asks Z3 whether each equals the hidden word (up to argument order and complement) in every structure of the kind."""
import sys, os, zlib, collections, importlib.util, z3
from exp import *
_s = importlib.util.spec_from_file_location('verify5', os.path.join(H, '../workarounds/verify.py')); V = importlib.util.module_from_spec(_s); _s.loader.exec_module(V); X, Y, W = V.VS; U = V.U; all_, ex = z3.ForAll, z3.Exists
def order(l): return [all_([X], z3.Not(l(X, X))), all_([X, Y, W], z3.Implies(z3.And(l(X, Y), l(Y, W)), l(X, W)))]
AX = dict(graphs=lambda B: [all_([X], z3.Not(B['E'](X, X))), all_([X, Y], B['E'](X, Y) == B['E'](Y, X))],
    posets=lambda B: [all_([X], B['le'](X, X)), all_([X, Y], z3.Implies(z3.And(B['le'](X, Y), B['le'](Y, X)), X == Y)), all_([X, Y, W], z3.Implies(z3.And(B['le'](X, Y), B['le'](Y, W)), B['le'](X, W)))],
    groupoids=lambda B: [all_([X, Y], ex([W], B['mul'](X, Y, W))), (lambda q: all_([X, Y, W, q], z3.Implies(z3.And(B['mul'](X, Y, W), B['mul'](X, Y, q)), W == q)))(z3.FreshConst(U))],
    strings=lambda B: order(B['lt']) + [all_([X, Y], z3.Or(B['lt'](X, Y), X == Y, B['lt'](Y, X)))])
V.axioms = lambda name, B: AX[name](B)
def fresh(d, name):
    """larger or many more structures of the same kind, with the same words"""
    e = dict(graphs=lambda: graphs(7, 300), posets=lambda: posets(6, 300), groupoids=lambda: groupoids(1500), strings=lambda: strings(8, (2, 7, 8)))[name](); return Dom(name, list(e.sizes), e.base, d.defs)
def main(name, vocab):
    d = domain(name, vocab, 0); full = Solver(d, d.vocab(), BUD, 0); seen = {}
    for w in d.words:
        r = np.random.default_rng([0, zlib.crc32(f'{name}{vocab}{w}'.encode())]); B = statements(d, full, r, 140)[80:]; voc = d.vocab((w,)); s = Solver(d, voc, BUD, 0); hk = d.key(d.words[w]); smp = Sampler(s)
        for p in B:
            b = s.solve(p['t'], r)
            if not b: continue
            f = tidy(b[1])
            for g in [f] + smp.sample(p['t'], size(f), 0, r, 5):
                for q in subs(g):
                    m = meaning(d, q, voc)
                    if m and m[0] == hk: seen.setdefault((w, q), 0); seen[w, q] += 1
    T = collections.Counter(); bad = []; e = fresh(d, name); ev = e.vocab()
    for (w, q), n in sorted(seen.items(), key=lambda x: -x[1])[:80]:
        z_ = V.prove(name, d.defs, {b: v.ndim - 1 for b, v in d.base.items() if b != 'eq'}, q, d.defs[w][1], d.defs[w][0]); t = e.ev(q, ev); ok = e.key(e.project(t, V.matter(e, t, sorted(V.free(q))))) == e.key(e.words[w]); u = 'proved in general' if z_ == 'proved' else 'holds on larger finite structures, Z3: ' + z_ if ok else 'FAILS on larger structures'; T[u] += 1
        if z_ != 'proved': bad.append((w, q, u))
    F_ = collections.Counter(b[0] for b in bad if 'FAILS' in b[2]); print(name, vocab, len(seen), 'distinct traces;', dict(T), 'coincidences by word:', dict(F_), flush=True); [print('    ', *b) for b in bad[:8]]
if __name__ == '__main__': main(*sys.argv[1:3])
