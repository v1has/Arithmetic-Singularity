"""python price_report.py <results/price>   POST HOC"""
import sys, json, glob, collections, numpy as np
R = [json.loads(l) for f in sorted(glob.glob(sys.argv[1] + '/*.jsonl')) for l in open(f)]; B = collections.defaultdict(list); [B[x['domain'], x['vocab'], x['seed']].append(x) for x in R]; B = list(B.values()); r = np.random.default_rng(0)
def ci(f, sel=lambda x: True):
    def v(bs): q = [f(x) for b in bs for x in b if sel(x)]; return np.mean(q) if q else np.nan
    b = np.nanpercentile([v([B[i] for i in r.integers(0, len(B), len(B))]) for _ in range(1000)], [2.5, 97.5]); return f"{v(B):5.0%} ({b[0]:.0%} to {b[1]:.0%})"
print(len(R), 'statements made harder,', len(B), 'blocks'); pr = lambda x: 99 if x['price'] is None else x['price']
print('solved by the solver                                ', ci(lambda x: x['solved'])); print('solved with five times the budget                   ', ci(lambda x: x['solved_big']))
print('solver formula longer than the shortest known, if solved', ci(lambda x: x['solver'] > x['known'], lambda x: x['solved'])); print('trace in the one formula the solver returns         ', ci(lambda x: x['one']))
for n, s in (('all', lambda x: True), ('solved by the solver', lambda x: x['solved']), ('shortest known size also reached without knowing the word', lambda x: x['blind'] > 0)):
    print(f'\nextra symbols needed to keep the concept visible, statements: {n} ({sum(map(s, R))})')
    for k in range(5): print(f"   at most {k}: {ci(lambda x: pr(x) <= k, s)}")
s = lambda x: x['blind'] > 0 and pr(x) == 0
print('\nwhere a shortest known formula keeps the concept at no cost and blind search reached that size:', sum(map(s, R))); print('   some blindly found formula of that size shows it   ', ci(lambda x: x['blind_trace'] > 0, s)); print('   share of blindly found formulas of that size with it', ci(lambda x: x['blind_trace'] / x['blind'], s)); print('   shortest formulas known per statement, median       ', np.median([x['best'] for x in R if s(x)]))
print('\nprice 0 by domain and vocabulary, all statements / reached blind')
for d in sorted({x['domain'] for x in R}):
    for v in ('textbook', 'random'): q = [x for x in R if x['domain'] == d and x['vocab'] == v]; u = [x for x in q if x['blind'] > 0]; print(f"   {d:10} {v:9} {len(q):4}  {np.mean([pr(x) == 0 for x in q]):.0%} / {np.mean([pr(x) == 0 for x in u]):.0%}")
