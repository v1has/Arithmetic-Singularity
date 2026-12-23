"""python score.py <results dir>   scores the 12 claims of PROTOCOL_5.md mechanically. Written before any evaluation result was looked at."""
import sys, json, glob, numpy as np
from analyse import *
import verify
O = sys.argv[1]; TH = json.load(open(O + '/thresholds.json')); rng = np.random.default_rng(0)
E = load(O + '/eval'); EV = ('modular', 'maps', 'permutations', 'dynamics')
pick = lambda R, t, g, D=EV: [x for x in R if x['ties'] == t and x['gen'] == g and x['domain'] in D]
A = lambda Q, m: auc([x['stat'][m] for x in Q if material(x)], [x['stat'][m] for x in Q if x['kind'] != 'hidden'])
top = lambda Q, m: float(np.mean([x['rank'].get(m) == 0 for x in Q if material(x)])); big = lambda x: material(x) and x['valid']['none'][0] - x['valid']['oracle'][0] > .1
G = lambda Q, m, b: float(np.mean([gain(x, m) - gain(x, b) for x in Q if big(x)])); rec = lambda Q, m: float(np.mean([x['stat'][m] > TH[m] for x in Q if material(x)])); fa = lambda Q, m, k='complete': float(np.mean([x['stat'][m] > TH[m] for x in Q if x['kind'] == k]))
ci = lambda Q, f: '%+.2f (%+.2f to %+.2f)' % (f(Q), *boot(Q, f, rng)); out = []
def say(n, ok, txt): out.append(ok); print(f"{n:2} {'HOLDS' if ok else 'FAILS'}  {txt}")
U = pick(E, 'random', 'uniform'); n = sum(map(material, U)); print(f"uniform, random ties: {len({(x['domain'], x['seed']) for x in U})} blocks, {n} materially deficient")
say(1, A(U, 'semmdl') >= .75 and rec(U, 'semmdl') >= .5 and fa(U, 'semmdl') <= .2, f"AUC {ci(U, lambda Q: A(Q, 'semmdl'))}, recall {rec(U, 'semmdl'):.2f}, false alarms {fa(U, 'semmdl'):.2f}")
d = {b: top(U, 'semmdl') - top(U, b) for b in ('mdl', 'stitch')}; say(2, min(d.values()) >= .05, 'top-1 ' + ', '.join(f"minus {b} {ci(U, lambda Q: top(Q, 'semmdl') - top(Q, b))}" for b in d))
L = {b: boot(U, lambda Q: G(Q, 'semmdl', b), rng)[0] for b in ('mdl', 'stitch', 'canon_stitch')}; say(3, min(L.values()) > 0, 'gain ' + ', '.join(f"minus {b} {ci(U, lambda Q: G(Q, 'semmdl', b))}" for b in L))
say(4, top(U, 'excess_mdl') - top(U, 'semmdl') >= .05, 'top-1 ' + ci(U, lambda Q: top(Q, 'excess_mdl') - top(Q, 'semmdl')))
W = [x for x in U if material(x) and group(x) == 'out of reach']; v = {m: float(np.mean([x['rank'].get(m) == 0 for x in W])) for m in REC} if W else {}; say(5, bool(W) and max(v.values()) <= .02, f"{len(W)} corpora, most recovered by any method {max(v.values(), default=0):.2f}")
L = {b: boot(U, lambda Q: G(Q, 'search', b), rng)[0] for b in ('semmdl', 'stitch')}; say(6, min(L.values()) > 0, 'gain ' + ', '.join(f"minus {b} {ci(U, lambda Q: G(Q, 'search', b))}" for b in L))
say(7, top(U, 'search_sem') - top(U, 'search_syn') >= .05, 'top-1 ' + ci(U, lambda Q: top(Q, 'search_sem') - top(Q, 'search_syn')))
N = pick(E, 'random', 'natural', ('maps', 'permutations')); say(8, A(N, 'semmdl') >= .7 and fa(N, 'semmdl') <= .2, f"AUC {ci(N, lambda Q: A(Q, 'semmdl'))}, recall {rec(N, 'semmdl'):.2f}, false alarms {fa(N, 'semmdl'):.2f}; {sum(map(material, N))} materially deficient of {sum(x['kind'] == 'hidden' for x in N)}; search AUC {A(N, 'search'):.2f}, false alarms {fa(N, 'search'):.2f}")
T = pick(E, 'random', 'stress'); say(9, A(T, 'semmdl') >= .7, f"AUC {ci(T, lambda Q: A(Q, 'semmdl'))}, false alarms {fa(T, 'semmdl'):.2f}; search AUC {A(T, 'search'):.2f}")
F = {}; ok = []
for x in E:
    for m in ('semmdl', 'search'):
        f = x['formula'].get(m)
        if x['kind'] == 'hidden' and x['rank'].get(m) == 0 and f: d = F.setdefault(x['domain'], verify.fresh(x['domain'])); g = verify.tup(f); t = d.project(d.ev(g, d.vocab()), sorted(verify.free(g))); ok.append(d.key(t) == d.key(d.words[x['word']]))
say(10, np.mean(ok) >= .95, f"{sum(ok)} of {len(ok)}")
J = [json.load(open(f)) for f in sorted(glob.glob(O + '/transfer/*.json'))]; w = {t: (np.mean([j['random'][0] - j['transferred'][0] for j in J if j['target'] == t]), np.mean([j['none'][0] - j['transferred'][0] for j in J if j['target'] == t])) for t in ('maps', 'dynamics', 'permutations')}
say(11, sum(a > 0 for a, _ in w.values()) >= 2, 'mean cost saved against random words / against no words: ' + ', '.join(f"{t} {a:+.2f} / {b:+.2f}" for t, (a, b) in w.items()))
q = {k: load(f'{O}/{k}') for k in ('qc2', 'b20')}; say(12, all(top(Q, 'search') > top(Q, 'semmdl') for Q in q.values()), ', '.join(f"{k}: search {top(Q, 'search'):.2f}, semmdl {top(Q, 'semmdl'):.2f}, stitch {top(Q, 'stitch'):.2f}" for k, Q in q.items()))
print('\nhypothesis as stated ("reliably indicate"):', 'survives' if out[0] and out[7] else 'FAILS'); print('adds anything to library learning:', 'survives' if out[2] or out[6] else 'FAILS')
