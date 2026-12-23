"""python report.py <s0> : summary of results/transfer_<s0>.json"""
import json, sys, os, numpy as np
D = os.path.dirname(os.path.abspath(__file__)) + '/results/'; d = json.load(open(D + f'transfer_{sys.argv[1]}{os.environ.get("POOL", "")}.json')); R = d['rows']; L = [r for r in R if r['law']]; m = lambda Q, k: np.mean([r[k] for r in Q])
def auc(k):
    a = [-r[k] for r in R if r['law']]; b = [-r[k] for r in R if not r['law']]; return np.mean([(x > y) + .5 * (x == y) for x in a for y in b])
print(f"n <= {d['s0']}: {len(R)} problems with a fitting formula, {len(L)} with a true law\n   chance the chosen formula is a law   " + '  '.join(f'{k}={m(L, k):.2f}' for k in 'ROTKA') + f"  shuffled={np.mean([np.mean(r['N']) for r in L]):.2f}")
nul = [np.mean([r['N'][i] for r in L]) for i in range(20)]; print(f"   T beats {sum(m(L,'T') > x for x in nul)} of 20 shuffles (best shuffle {max(nul):.2f}); T better/worse than O on {sum(r['T'] > r['O'] + 1e-9 for r in L)}/{sum(r['T'] < r['O'] - 1e-9 for r in L)} problems")
for g in sorted({r['group'] for r in L}): Q = [r for r in L if r['group'] == g]; print(f"      {g:8} {len(Q):3}   " + '  '.join(f'{k}={m(Q, k):.2f}' for k in 'ROTKA'))
gs = sorted({r['group'] for r in L}); print('   equal weight per group: ' + '  '.join(f"{k}={np.mean([m([r for r in L if r['group'] == g], k) for g in gs]):.2f}" for k in 'ROTKA')); print(f"   telling problems with a law from those without: AUC by code length  O={auc('O_bits'):.2f}  T={auc('T_bits'):.2f}")
if len(sys.argv) > 2:
    print('   concepts by evidence over all fields:'); [print(f'      {w:.2f}  cost {c:.0f}  {t}') for t, w, c in d['top']]
    for r in L: print(f"   {r['family']} / {r['beh']}: O={r['O']:.2f} {r['O_pick']}  ||  T={r['T']:.2f} {r['T_pick']}")
