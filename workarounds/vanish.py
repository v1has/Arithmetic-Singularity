"""Examples of statements that use a word, and their shortest form once the word is hidden: is the word's meaning still in there?"""
from core import *
def parts(f):
    yield f
    for a in f[1:]:
        if isinstance(a, tuple): yield from parts(a)
for mk, w in ((D.maps, 'twostep'), (D.maps, 'constant'), (D.permutations, 'inversion'), (D.relations, 'symmetric')):
    d = mk(); full = Solver(d, d.vocab(), 60000, 0); s = Solver(d, d.vocab((w,)), 60000, 0); k = d.key(d.words[w]); n = 0; r = np.random.default_rng(5); c = [0, 0, 0]; print(d.name, 'without', w, '=', d.defs[w][1])
    for p in statements(d, full, r, 250):
        a = full.solve(p['t'], None); b = s.solve(p['t'], None)
        if not a or w not in words_in(a[1]) : continue
        if not b: c[2] += 1; continue
        if b[0] == a[0]: continue
        seen = any((m := meaning(d, g, s.voc)) and m[0] == k for g in parts(b[1])); c[0 if seen else 1] += 1
        if not seen and n < 3: n += 1; print('    ', a[1], '  ->  ', b[1])
    print('   still visible', c[0], ' vanished', c[1], ' unsolved', c[2])
