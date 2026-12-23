"""Protocol 4: evidence frozen from the 37 chosen families, tested on random expressions.   python mechanical.py counts|run <s0>"""
import sys; av = sys.argv; sys.argv = [av[0], 'none']
from transfer import *
s0 = int(av[2]); GR = {f: v['group'] for f, v in J['families'].items()}
def tab(F, y): return min(np.packbits(y).tobytes(), np.packbits(~y).tobytes())
known = set()
for f in GR:                                        # truth tables already met in training, on the shared range n <= 13
    F = family(f)
    for b in range(len(J['behaviours'])):
        o = {(k, n): v >> b & 1 for k, n, v in F['R']}; q = [(k, n) for n in range(3, 14) for k in range(1, n)]
        if all(x in o for x in q): y = np.array([o[x] for x in q], bool); known.add(tab(F, y))
M = json.load(open(D + 'mechanical.json')); FF = M['families']; J['families'] = {**J['families'], **FF}
first = next(iter(FF)); F = family(first); R = F['R']; n = R[:, 1]; sm = n <= s0; probs = {}
for f, v in FF.items():
    Q = np.array(v['rows']); assert (Q[:, :2] == R[:, :2]).all()
    for b, beh in enumerate(J['behaviours']):
        y = (Q[:, 2] >> b & 1).astype(bool)
        if min(y.sum(), (~y).sum()) < 5 or min(y[sm].sum(), (~y[sm]).sum()) < 2: continue
        t = tab(F, y)
        if t in probs: probs[t]['count'] += 1
        else: probs[t] = dict(f=f, beh=beh, y=y, count=1, seen=tab(F, y[n <= 13]) in known)
P = list(probs.values()); rows = []
if av[1] == 'run':
    for f in FF: J['families'].pop(f)
    mass = evidence(); m, G = learned(mass, lambda h: GR[h] != 'modular'); ma, Ga = learned(mass, lambda h: True); a, b = np.meshgrid(np.arange(S), np.arange(S), indexing='ij'); g = np.gcd(a, b) == 1; no = m.copy(); no[[nU + i for i in range(nB) if (B[i] == g).all() or (B[i] != g).all()]] = 0
    codes = dict(O=bits(np.zeros(nU + nB), 0), T=bits(m, G), T_no_coprime=bits(no, G), A=bits(ma, Ga)); rnd = np.random.default_rng(3); strata = [np.flatnonzero((COST == c) & ((np.arange(nU + nB) < nU) == u)) for c in np.unique(COST) for u in (True, False)]
    for i in range(10):
        q = m.copy()
        for s in strata: q[s] = q[rnd.permutation(s)]
        codes[f'N{i}'] = bits(q, G)
law = cand = 0
for p in P:
    if av[1] == 'counts':
        fit = [fits(F['E'][:, sm], yy[sm])[1].any() for yy in (p['y'], ~p['y'])]; cand += any(fit); continue
    sols = solve(F, p['y'], sm)
    if not any(C.any() for _, C, _ in sols): continue
    r = dict(law=bool(any(W.any() for *_, W in sols)), seen=bool(p['seen']), count=p['count'], f=p['f'], beh=p['beh'])
    for c, v in codes.items(): r[c], r[c + '_bits'], pk = top(F, sols, v); r[c + '_pick'] = show(F, v, pk) if c in 'OT' and r['law'] else ''
    rows.append(r)
if av[1] == 'counts': print(f"{M['tried']} expressions drawn, {len(FF)} distinct laws, {len(P)} distinct truth tables at n <= {s0}, {cand} with a fitting formula, {sum(p['seen'] for p in P)} met in training"); sys.exit()
json.dump(rows, open(D + f'mechanical_{s0}{TAG}.json', 'w'), indent=0, default=float); L = [r for r in rows if r['law']]; m_ = lambda Q, k: np.mean([r[k] for r in Q]) if Q else float('nan')
for name_, Q in (('all', L), ('tables met in training', [r for r in L if r['seen']]), ('new tables', [r for r in L if not r['seen']])):
    print(f'n <= {s0}  {name_:22} {len(Q):3} with a law   ' + '  '.join(f'{k}={m_(Q, k):.2f}' for k in ('O', 'T', 'T_no_coprime', 'A')) + f"  shuffled={np.mean([m_(Q, f'N{i}') for i in range(10)]):.2f} (best {max(m_(Q, f'N{i}') for i in range(10)):.2f})   T better/worse {sum(r['T'] > r['O'] + 1e-9 for r in Q)}/{sum(r['T'] < r['O'] - 1e-9 for r in Q)}")
au = lambda k: np.mean([(x['law'] and not z['law']) and ((x[k] < z[k]) + .5 * (x[k] == z[k])) for x in L for z in rows if not z['law']]); print(f"   {len(rows)} problems with a fitting formula; AUC law/no law  O={au('O_bits'):.2f}  T={au('T_bits'):.2f}")
