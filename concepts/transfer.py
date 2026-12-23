"""Does use in OTHER domains tell laws from coincidences?   python transfer.py counts <s0>
Hypotheses: a literal (pool concept applied to one or two of six terms, either sign) or a conjunction of two; also the negation of either.
Literals with the same extension on a family's whole range are merged. A candidate fits every instance with n <= s0; a LAW also fits all larger ones."""
import sys, json, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__)) + '/results/'; TAG = os.environ.get('POOL', ''); Z = np.load(D + f'pool{TAG}.npz'); J = json.load(open(D + 'families.json')); S = 41
U = Z['unary']; B = np.unpackbits(Z['binary'], axis=1)[:, :S * S].reshape(-1, S, S).astype(bool); nU, nB = len(U), len(B); COST = np.concatenate([Z['cost1'], Z['cost2']]).astype(float); TEXT = np.concatenate([Z['text1'], Z['text2']])
TERMS = ['k', 'n', 'k-1', 'k+1', 'n-1', 'n+1']; PI = np.array([(i, j) for i in range(6) for j in range(6) if i != j]); LC = np.concatenate([np.repeat(np.arange(nU), 6), nU + np.repeat(np.arange(nB), 30)])
FAM = {}
def family(f):
    """distinct extensions of literals, and for each the list of concepts that give it"""
    if f in FAM: return FAM[f]
    R = np.array(J['families'][f]['rows']); k, n = R[:, 0], R[:, 1]; T = np.stack([k, n, k - 1, k + 1, n - 1, n + 1])
    L = np.concatenate([U[:, T].reshape(nU * 6, -1), B[:, T[PI[:, 0]], T[PI[:, 1]]].reshape(nB * 30, -1)]); L = np.concatenate([L, ~L]); lc = np.concatenate([LC, LC]); keep = L.any(1) & ~L.all(1); L, lc, src = L[keep], lc[keep], np.flatnonzero(keep)
    _, first, inv = np.unique(np.packbits(L, axis=1), axis=0, return_index=True, return_inverse=True); FAM[f] = dict(R=R, E=L[first], inv=inv.ravel(), lc=lc, src=src, n=n, group=J['families'][f]['group']); return FAM[f]
def name(i): i = int(i); neg = i >= len(LC); i %= len(LC); c = LC[i]; t = TERMS[i % 6] if i < nU * 6 else ', '.join(TERMS[x] for x in PI[(i - nU * 6) % 30]); return ('not ' if neg else '') + f'{TEXT[c]} [{t}]'
def fits(E, y):
    """pairs (e1 <= e2) of extensions whose conjunction equals y; singles are the diagonal. returns necessary indices and a boolean matrix"""
    nec = np.flatnonzero(E[:, y].all(1)); M = E[nec][:, ~y].astype(np.float32); return nec, (M @ M.T) < .5
def problems(s0):
    for f in J['families']:
        F = family(f)
        for b, beh in enumerate(J['behaviours']):
            y = (F['R'][:, 2] >> b & 1).astype(bool); sm = F['n'] <= s0
            if min(y.sum(), (~y).sum()) < 5 or min(y[sm].sum(), (~y[sm]).sum()) < 2: continue
            yield f, beh, F, y, sm
def solve(F, y, sm):
    """for y and for not-y: candidate matrix on the small sample and law matrix on everything"""
    out = []
    for yy in (y, ~y):
        nec, C = fits(F['E'][:, sm], yy[sm]); fn = F['E'][nec][:, yy].all(1); M = F['E'][nec][:, ~yy].astype(np.float32); W = (M @ M.T < .5) & fn[:, None] & fn[None]; iu = np.triu(np.ones(C.shape, bool)); out.append((nec, C & iu, W & iu))
    return out
if __name__ == '__main__' and sys.argv[1] == 'counts':
    s0 = int(sys.argv[2]); T = {}
    for f, beh, F, y, sm in problems(s0):
        r = solve(F, y, sm); c = sum(int(x[1].sum()) for x in r); w = sum(int(x[2].sum()) for x in r); T.setdefault(F['group'], []).append((f, c, w))
    tot = [x for v in T.values() for x in v]; print(f's0={s0}: {len(tot)} problems, {sum(x[2] > 0 for x in tot)} have a true law, {sum(0 < x[2] < x[1] for x in tot)} usable, {sum(x[1] > 0 and not x[2] for x in tot)} with coincidences only, {sum(not x[1] for x in tot)} with no candidate')
    for g, v in sorted(T.items()): V = [x for x in v if 0 < x[2] < x[1]]; print(f'   {g:8} usable {len(V):3} of {len(v):3} in {len({x[0] for x in V})} families; median candidates {np.median([x[1] for x in V]) if V else 0:.0f}; coincidences only {sum(x[1] > 0 and not x[2] for x in v)}')
LAM = np.log(2); P0 = np.exp2(-COST); P0 /= P0.sum(); BIND = np.where(np.arange(nU + nB) < nU, np.log2(12), np.log2(60)); GROUPS = sorted({v['group'] for v in J['families'].values()})
def evidence():
    """per family: probability mass over concepts, from its true laws (whole range). Each solved problem spreads weight 1 over its shortest laws' shortest concepts."""
    mass = {}
    for f, beh, F, y, sm in problems(6):
        occ = extcost(F, -np.log2(P0) + BIND)
        best, where = np.inf, []
        for nec, _, W in solve(F, y, sm):
            i, j = np.nonzero(W)
            if not len(i): continue
            v = np.where(i == j, occ[nec[i]], occ[nec[i]] + occ[nec[j]] + 1); m = v.min()
            if m < best - 1e-9: best, where = m, []
            if m <= best + 1e-9: where += [(nec[a], nec[b]) for a, b in zip(i[v <= m + 1e-9], j[v <= m + 1e-9])]
        if not where: continue
        w = np.zeros(nU + nB)
        for a, b in where:
            for e in {a, b}:
                cs = np.unique(F['lc'][F['inv'] == e]); s = (-np.log2(P0) + BIND)[cs]; cs = cs[s <= s.min() + 1e-9]; w[cs] += 1 / (len(where) * len({a, b}) * len(cs))
        mass.setdefault(f, []).append(w)
    return {f: np.sum(v, 0) for f, v in mass.items()}
def extcost(F, bits):
    """cheapest literal behind each extension"""
    o = np.full(len(F['E']), np.inf); np.minimum.at(o, F['inv'], bits[F['lc']]); return o
def learned(mass, use):
    """DreamCoder-like unigram code: other fields' evidence (each group has total mass 1) mixed with the simplicity prior, alpha = 1"""
    m = np.zeros(nU + nB); G = 0
    for g in GROUPS:
        q = sum((mass[f] for f in mass if J['families'][f]['group'] == g and use(f)), np.zeros(nU + nB))
        if q.sum() > 0: m += q / q.sum(); G += 1
    return m, G
def bits(m, G): return -np.log2((m + P0) / (G + 1)) + BIND
def top(F, sols, code):
    """chance that a best-coded candidate is a law, and the best code length"""
    c = extcost(F, code); best = min((np.where(np.eye(len(n), dtype=bool), c[n][None], c[n][:, None] + c[n][None] + 1)[C].min() for n, C, W in sols if C.any())); a = b = 0; pick = None
    for n, C, W in sols:
        v = np.where(np.eye(len(n), dtype=bool), c[n][None], c[n][:, None] + c[n][None] + 1); t = C & (v <= best + 1e-9); a += t.sum(); b += (t & W).sum()
        if pick is None and t.any(): i, j = np.argwhere(t)[0]; pick = (n[i], n[j])
    return b / a, best, pick
def show(F, code, pick): return ' AND '.join(name(F['src'][(F['inv'] == e)][np.argmin(code[F['lc'][F['inv'] == e]])]) for e in dict.fromkeys(pick))
if __name__ == '__main__' and sys.argv[1] == 'run':
    s0 = int(sys.argv[2]); mass = evidence(); rnd = np.random.default_rng(1); GR = lambda f: J['families'][f]['group']; rows = []; O = bits(np.zeros(nU + nB), 0)
    strata = [np.flatnonzero((COST == c) & ((np.arange(nU + nB) < nU) == u)) for c in np.unique(COST) for u in (True, False)]
    for f, beh, F, y, sm in problems(s0):
        sols = solve(F, y, sm)
        if not any(C.any() for _, C, _ in sols): continue
        m, G = learned(mass, lambda h: GR(h) != GR(f)); mk, Gk = learned(mass, lambda h: GR(h) == GR(f) and h != f); ma, Ga = learned(mass, lambda h: h != f)
        r = dict(family=f, group=GR(f), beh=beh, law=bool(any(W.any() for _, _, W in sols)), R=float(sum(W.sum() for *_, W in sols) / sum(C.sum() for _, C, _ in sols)))
        r['O'], r['O_bits'], po = top(F, sols, O); T = bits(m, G); r['T'], r['T_bits'], pt = top(F, sols, T); r['K'] = top(F, sols, bits(mk, Gk))[0]; r['A'] = top(F, sols, bits(ma, Ga))[0]; N = []
        for _ in range(20):
            q = m.copy()
            for s in strata: q[s] = q[rnd.permutation(s)]
            N.append(top(F, sols, bits(q, G))[0])
        r['N'] = N; r['O_pick'] = show(F, O, po); r['T_pick'] = show(F, T, pt); rows.append(r)
    tot, G = learned(mass, lambda h: True); o = np.argsort(-tot)[:12]
    json.dump(dict(s0=s0, rows=rows, top=[(TEXT[i], float(tot[i]), float(COST[i])) for i in o]), open(D + f'transfer_{s0}{TAG}.json', 'w'), indent=0, default=float)
