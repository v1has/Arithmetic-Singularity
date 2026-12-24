"""Audit of the previous phase: was its 'shortest formula' the shortest, and does the 30 / 53 / 16 split survive?  python audit.py <domain> <seed>
For each statement made harder by a hidden word, compare the solver's formula with the hidden word's definition written out."""
import sys, json, zlib
from gen import *
name, seed = sys.argv[1], int(sys.argv[2]); d = {f.__name__: f for f in D.DEV + D.EVAL}[name](); r = np.random.default_rng([seed, 9, zlib.crc32(name.encode())]); full = Solver(d, d.vocab(), 60000, seed); C = dict(harder=0, trace=0, gone=0, unsolved=0, author_shorter=0, author_equal=0, author_longer=0, gone_author_shorter=0, trace_author_shorter=0, unsolved_author=0, best_trace=0, best_gone=0, tie=0, only_gone=0, bad=0)
for w in d.words:
    voc = d.vocab((w,)); s = Solver(d, voc, 60000, seed); hk = d.key(d.words[w]); wk = known_keys(d, voc); i = s.find(L.hash(s.h, pack(d.inst(d.words[w], range(d.words[w].ndim - 1))).ctypes.data)); body = s.expr(i, r) if i >= 0 else d.defs[w][1]
    vis = lambda f: any((m := meaning(d, g, d.vocab())) and m[0] == hk for g in subs(f))
    for p in statements(d, full, r, 60):
        a = full.solve(p['t'], r); b = s.solve(p['t'], r)
        if b and b[0] <= a[0]: continue
        C['harder'] += 1; e = spell(a[1], w, body) if w in words_in(a[1]) else None; e = e and tidy(peephole(s, e, 99, r)); ze = size(e) if e else 99; C['bad'] += e is not None and not (pack(d.ev(e, voc)) == p['t']).all()
        if not b: C['unsolved'] += 1; C['unsolved_author'] += e is not None; C['best_trace' if e and vis(e) else 'best_gone'] += 1; C['only_gone'] += not (e and vis(e)); continue
        v = vis(b[1]); C['trace' if v else 'gone'] += 1; z = size(b[1]); C['author_shorter' if ze < z else 'author_equal' if ze == z else 'author_longer'] += 1; C[('trace' if v else 'gone') + '_author_shorter'] += ze < z
        C['best_trace' if (vis(e) if ze < z else v) else 'best_gone'] += 1; C['tie'] += ze == z and vis(e) and not v; C['only_gone'] += (not vis(e) if ze < z else not v and not (ze == z and vis(e)))
print(json.dumps(dict(domain=name, seed=seed, **C)))
