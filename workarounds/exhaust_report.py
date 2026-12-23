"""python exhaust_report.py <dir>   recurrence against trying every short meaning, on the same corpora (exploratory)"""
import sys, json, glob, collections, numpy as np
from analyse import auc
J = [json.load(open(f)) for f in sorted(glob.glob(sys.argv[1] + '/*.json'))]; H = [j for j in J if j['word'] != 'none' and j['harder'] >= 3]; C = [j for j in J if j['word'] == 'none']; r = np.random.default_rng(0)
def ci(v, g):
    """interval resampling hidden words (domain, word), the unit that repeats across seeds"""
    q = collections.defaultdict(list); [q[k].append(x) for k, x in zip(g, v)]; q = list(q.values()); b = [np.mean([x for i in r.integers(0, len(q), len(q)) for x in q[i]]) for _ in range(2000)]; return f"{np.mean(v):+.2f} ({np.percentile(b, 2.5):+.2f} to {np.percentile(b, 97.5):+.2f})"
g = [(j['domain'], j['word']) for j in H]; print(len(H), 'materially deficient corpora,', len(set(g)), 'words;', len(C), 'complete;', sum(j['reachable'] for j in H), 'have the hidden word among the candidates; candidates per corpus', np.median([j['candidates'] for j in J]), 'seconds', np.median([j['secs'] for j in J]))
top = dict(every=[1. * (j['ranks'][-1] == 0) for j in H], **{m: [1. * (j['rank_rec'][m] == 0) for j in H] for m in ('stitch', 'mdl', 'semfreq', 'semmdl')})
print('recovered in first place:'); [print(f"  {m:8} {ci(v, g)}") for m, v in top.items()]; print('  every - semmdl', ci(np.array(top['every']) - top['semmdl'], g), '  every - stitch', ci(np.array(top['every']) - top['stitch'], g))
for t, f in (('no trace in any workaround', lambda j: j['visible'] == 0), ('some trace', lambda j: j['visible'] > 0)): i = [k for k, j in enumerate(H) if f(j)]; print(f"  {t} (n={len(i)}): " + '  '.join(f"{m} {np.mean([v[k] for k in i]):.2f}" for m, v in top.items()))
O = [k for k, j in enumerate(H) if j['none'] - j['oracle'] > .1]; G = lambda f: [(H[k]['none'] - f(H[k])) / (H[k]['none'] - H[k]['oracle']) for k in O]; go = [g[k] for k in O]
print('share of the oracle saving on unseen statements: every', ci(G(lambda j: j['found']), go), '  semmdl', ci(G(lambda j: j['rec']['semmdl'] or j['none']), go), '  stitch', ci(G(lambda j: j['rec']['stitch'] or j['none']), go))
print('detection AUC, saving on training statements, hidden against complete:', round(auc([j['stat'] for j in H], [j['stat'] for j in C]), 2), ' complete stat', round(np.mean([j['stat'] for j in C]), 2), 'hidden', round(np.mean([j['stat'] for j in H]), 2), ' unseen saving on complete', round(np.mean([j['none'] - j['found'] for j in C]), 2))
q = collections.defaultdict(list); [q[k].append(j) for k, j in zip(g, H)]; print('by word (first places of n): every / stitch / semmdl')
for k, v in sorted(q.items()): print(f"  {k[0]:13}{k[1]:14} n={len(v)} every {sum(j['ranks'][-1] == 0 for j in v)} stitch {sum(j['rank_rec']['stitch'] == 0 for j in v)} semmdl {sum(j['rank_rec']['semmdl'] == 0 for j in v)}   traces {np.mean([j['visible'] for j in v]):.1f}  reachable {v[0]['reachable']}")
