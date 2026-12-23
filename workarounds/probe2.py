import sys, time; from core import *
B = int(sys.argv[2]); d = {f.__name__: f for f in D.DEV}[sys.argv[1]](); rnd = np.random.default_rng(5); V = Solver(d, d.vocab(), B); P = statements(d, V, rnd, 150)
print(d.name, len(P), 'statements; pool sizes', [int(((V._dep == 0 if d.W > 20 else np.isin(V._dep, (1, 3))) & (V.cost == c)).sum()) for c in (3, 4, 5)])
for w in d.words:
    t0 = time.time(); voc = d.vocab((w,)); s = Solver(d, voc, B); k = d.key(d.words[w]); aff = sol = vis = vis2 = 0; c0 = c1 = 0
    for p in P:
        r = s.solve(p['t'], np.random.default_rng(1))
        a = r is None or r[0] > p['cost']; aff += a
        if a and r: sol += 1; ks = [m[0] for f in subs(r[1]) if (m := meaning(d, f, voc))]; vis += k in ks; c0 += p['cost']; c1 += r[0]
    print(f'  hide {w:13} harder {aff:3} of {len(P)}; of these solved {sol:3}; hidden meaning visible in {vis:3}; cost {c0/max(sol,1):.1f} -> {c1/max(sol,1):.1f}   {time.time()-t0:.0f}s', flush=True)
