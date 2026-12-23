"""python posthoc.py <results dir>   questions asked AFTER seeing the scorecard. Exploratory; none of this was pre-registered."""
import sys, json, glob, collections, numpy as np
from analyse import *
O = sys.argv[1]; E = load(O + '/eval'); TH = json.load(open(O + '/thresholds.json')); r = np.random.default_rng(0)
def within(R, m):
    """AUC comparing only corpora of the same block, so corpus size and difficulty cannot matter"""
    g = collections.defaultdict(list); [g[x['domain'], x['seed']].append(x) for x in R]; v = [auc([x['stat'][m] for x in q if material(x)], [x['stat'][m] for x in q if x['kind'] != 'hidden']) for q in g.values()]; return np.nanmean(v)
print('1. detection inside blocks (AUC), and precision / recall at the frozen threshold against complete + unused')
for ge in ('uniform', 'stress', 'natural'):
    R = [x for x in E if x['ties'] == 'random' and x['gen'] == ge]; print(' ', ge, 'corpus sizes unknown to threshold' if ge == 'natural' else '')
    for m in ('fail', 'mdl', 'stitch', 'semmdl', 'excess_mdl', 'search'): a = [x['stat'][m] > TH[m] for x in R if material(x)]; b = [x['stat'][m] > TH[m] for x in R if x['kind'] != 'hidden']; f = lambda Q: within(Q, m); lo, hi = boot(R, f, r); print(f"    {m:11} within-block AUC {within(R, m):.2f} ({lo:.2f} to {hi:.2f})   precision {sum(a) / max(1, sum(a) + sum(b)):.2f}  recall {np.mean(a):.2f}  (share deficient {len(a) / (len(a) + len(b)):.2f})")
print('2. natural statements, COMPLETE textbook vocabulary: unseen cost before, and after adding one word')
for d in ('arithmetic', 'relations', 'maps', 'permutations'):
    C = [x for x in E if x['gen'] == 'natural' and x['domain'] == d and x['kind'] == 'complete']; H = [x for x in E if x['gen'] == 'natural' and x['domain'] == d and material(x)]
    v = lambda Q, m: np.mean([x['valid'][m][0] for x in Q]); print(f"  {d:13} none {v(C, 'none'):.2f}  random {v(C, 'random'):.2f}  stitch {v(C, 'stitch'):.2f}  semmdl {v(C, 'semmdl'):.2f} | one textbook word hidden (n={len(H)}): none {v(H, 'none') if H else 0:.2f}  semmdl {v(H, 'semmdl') if H else 0:.2f}  hidden word given back {v(H, 'oracle') if H else 0:.2f}")
    T = collections.Counter(json.dumps(x['formula'].get('semmdl')) for x in C); print('      proposed:', T.most_common(3))
print('3. each hidden word, uniform statements, random ties: workaround cost, first-place recoveries of 6')
g = collections.defaultdict(list); [g[x['domain'], x['word']].append(x) for x in E if x['kind'] == 'hidden' and x['ties'] == 'random' and x['gen'] == 'uniform']
for (d, w), q in sorted(g.items()): print(f"  {d:13}{w:14} cost {str(q[0]['workaround'] or 'none'):5} harder {np.mean([x['harder'] for x in q]):5.1f} visible {np.mean([x['visible'] for x in q]):4.1f}  " + ' '.join(f"{m} {sum(x['rank'].get(m) == 0 for x in q)}" for m in ('mdl', 'stitch', 'semmdl', 'search')))
print('4. transfer, cost on unseen statements, target blocks'); J = [json.load(open(f)) for f in sorted(glob.glob(O + '/transfer/*.json'))]
for t in ('maps', 'dynamics', 'permutations'):
    q = [j for j in J if j['target'] == t]; df = np.array([j['random'][0] - j['transferred'][0] for j in q]); print(f"  {t:13} words {np.mean([j['words'] for j in q]):.1f}  none {np.mean([j['none'][0] for j in q]):.2f}  random {np.mean([j['random'][0] for j in q]):.2f}  transferred {np.mean([j['transferred'][0] for j in q]):.2f}  own words, same number {np.mean([j['native'][0] for j in q]):.2f}  all own words {np.mean([j['all_native'][0] for j in q]):.2f}; beats random in {sum(df > 0)} of {len(df)}, saved {np.round(df, 2).tolist()}")
T = collections.defaultdict(float); [T.__setitem__(k, T[k] + v) for x in E for k, v in x['time'].items()]; print('5. seconds per corpus:', {k: round(v / len(E), 3) for k, v in T.items()}, '| solving the corpus and all tests', round(np.mean([x['secs'] for x in E]), 1))
U = [x for x in E if x['ties'] == 'random' and x['gen'] == 'uniform' and material(x)]; print('6. claim 7 exactly:', np.mean([(x['rank'].get('search_sem') == 0) - 1. * (x['rank'].get('search_syn') == 0) for x in U]), 'over', len(U))

print('7. where the trace of a hidden word goes: training statements that got harder, uniform and stress, random ties')
for ge in ('uniform', 'stress'):
    Q = [x for x in E if x['ties'] == 'random' and x['gen'] == ge and x['kind'] == 'hidden']; h, so, v = (sum(x[k] for x in Q) for k in ('harder', 'harder_solved', 'visible')); print(f"  {ge}: {h} harder; workaround contains the hidden meaning {v / h:.0%}; solved without any part meaning it {(so - v) / h:.0%}; not solved {(h - so) / h:.0%}")
print('8. mean cost of unseen statements, materially deficient, random ties')
for ge in ('uniform', 'stress', 'natural'): Q = [x for x in E if x['ties'] == 'random' and x['gen'] == ge and material(x)]; print(f"  {ge}: " + '  '.join(f"{m} {np.mean([x['valid'][m][0] for x in Q]):.2f}" for m in ('none', 'random', 'mdl', 'stitch', 'semmdl', 'search', 'oracle')))
print('9. natural, complete vocabulary: saving on unseen statements from one proposed word, minus the saving from a random word')
Q = [x for x in E if x['gen'] == 'natural' and x['kind'] == 'complete']
for m in ('mdl', 'stitch', 'canon_stitch', 'semmdl', 'search'): f = lambda R: np.mean([x['valid']['random'][0] - x['valid'][m][0] for x in R]); lo, hi = boot(Q, f, r); print(f"  {m:13} {f(Q):+.2f} ({lo:+.2f} to {hi:+.2f})   by domain " + ' '.join(f"{d} {f([x for x in Q if x['domain'] == d]):+.2f}" for d in ('arithmetic', 'relations', 'maps', 'permutations')))
print('10. robustness runs, top-1 and AUC')
for k in ('qc2', 'b20'): Q = load(f'{O}/{k}'); H = [x for x in Q if material(x)]; print(f"  {k}: {len(H)} deficient; " + '  '.join(f"{m} {np.mean([x['rank'].get(m) == 0 for x in H]):.2f} / {within(Q, m):.2f}" for m in ('mdl', 'stitch', 'canon_stitch', 'semmdl', 'search')))
print('11. how the recovered word is written: does it use another vocabulary word (a disguise) or only base symbols (its definition)?')
base = dict(modular={'mul', 'eq'}, maps={'f', 'eq'}, permutations={'p', 'lt', 'eq'}, dynamics={'f', 'S', 'eq'}, arithmetic={'add', 'dvd', 'one', 'eq'}, relations={'R', 'eq'}); T = collections.Counter()
def syms(f): return {f[0]} | set().union(*[syms(a) for a in f[1:] if isinstance(a, list)]) if f else set()
for x in E:
    f = x['formula'].get('semmdl')
    if x['kind'] == 'hidden' and x['rank'].get('semmdl') == 0 and f and x['gen'] != 'natural': w = {q for q in syms(f) if q not in base[x['domain']] and q not in ('and', 'or', 'imp', 'not') and not (len(q) == 2 and q[0] in 'ea')}; T['disguise' if w else 'definition'] += 1
print('  ', dict(T))
