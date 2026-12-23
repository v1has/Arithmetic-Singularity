"""Attacks on the transfer result, chosen AFTER seeing it.   python ablate.py <s0>
T with coprime's evidence removed; T with only coprime's evidence; evidence counted as present/absent; learning from only g other groups; a group-level sign test."""
import sys; sys.argv = [sys.argv[0], 'none', sys.argv[1]]
from transfer import *
s0 = int(sys.argv[2]); mass = evidence(); GR = lambda f: J['families'][f]['group']; a, b = np.meshgrid(np.arange(S), np.arange(S), indexing='ij'); g = np.gcd(a, b) == 1
cop = [nU + i for i in range(nB) if any((B[i] == h).all() for h in (g, ~g))]; O = bits(np.zeros(nU + nB), 0); rows = []; rnd = np.random.default_rng(2); print('coprime is concept', cop)
for f, beh, F, y, sm in problems(s0):
    sols = solve(F, y, sm)
    if not any(W.any() for _, _, W in sols): continue
    m, G = learned(mass, lambda h: GR(h) != GR(f)); no = m.copy(); no[cop] = 0; only = np.zeros(nU + nB); only[cop] = m[cop]
    r = dict(group=GR(f), O=top(F, sols, O)[0], T=top(F, sols, bits(m, G))[0], no_coprime=top(F, sols, bits(no, G))[0], only_coprime=top(F, sols, bits(only, G))[0], flat=top(F, sols, bits((m > 0) * m.sum() / (m > 0).sum(), G))[0])
    # is coprime needed by every true law found? drop it from the vocabulary
    others = [h for h in GROUPS if h != GR(f) and h != 'null']
    for n in (1, 2, 4):
        v = []
        for _ in range(4):
            sub = set(rnd.choice(others, n, replace=False)); q, Q = learned(mass, lambda h: GR(h) in sub); v.append(top(F, sols, bits(q, Q))[0])
        r[f'{n}_groups'] = float(np.mean(v))
    rows.append(r)
K = [k for k in rows[0] if k != 'group']; gs = sorted({r['group'] for r in rows}); print(f'n <= {s0}, {len(rows)} problems with a law')
for k in K: print(f"  {k:13} {np.mean([r[k] for r in rows]):.2f}   per group " + ' '.join(f"{g}={np.mean([r[k] for r in rows if r['group'] == g]):.2f}" for g in gs))
