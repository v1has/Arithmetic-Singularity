"""python report.py <dir>   tables over corpora where the hidden word mattered (at least 3 of 60 statements got harder)"""
import sys, json, glob, collections, numpy as np
ORDER = ['short1', 'ties5', 'ties25', 'near1', 'near5', 'near25', 'far1', 'far5', 'pad1', 'greedy1', 'greedy5', 'more', 'big1', 'big5', 'pick', 'author', 'author5', 'author99']; ME = ('semfreq', 'semmdl', 'stitch')
def load(p, **kw): return [x for f in sorted(glob.glob(p + '/*.jsonl')) for x in map(json.loads, open(f)) if all(x[k] == v for k, v in kw.items())]
def mat(R): return [x for x in R if x['harder'] >= 3]
def boot(R, f, k=1000, seed=0):
    """95% interval resampling blocks (domain, vocabulary, seed)"""
    g = collections.defaultdict(list); [g[x['domain'], x['vocab'], x['seed']].append(x) for x in R]; g = list(g.values()); r = np.random.default_rng(seed); v = [f([x for i in r.integers(0, len(g), len(g)) for x in g[i]]) for _ in range(k)]; return np.nanpercentile(v, [2.5, 97.5])
def trace(R, c): return sum(x['cond'][c]['trace'] for x in R) / sum(x['harder'] for x in R)
def false(R, c): return sum(x['cond'][c]['trace_easy'] for x in R) / max(1, sum(x['cond'][c]['easy'] for x in R))
def top1(R, c, m): return float(np.mean([x['cond'][c]['rank'].get(m) == 0 for x in R]))
def gain(R, k):
    """symbols saved on unseen statements by the proposed words, as a share of what the hidden words themselves would save (pooled)"""
    if k.endswith('25:stitch'): return float('nan')
    return sum(x['none'] - x['value'][k] for x in R) / sum(x['none'] - x['value']['oracle'] for x in R)
def ci(R, f): lo, hi = boot(R, f); return f'{f(R):+.2f} ({lo:+.2f} to {hi:+.2f})'
CON = [('several, equally short', 'ties5', 'short1'), ('many, equally short', 'ties25', 'ties5'), ('one, longer by up to 2', 'near1', 'short1'), ('one, longer by up to 4', 'far1', 'short1'), ('one, padded to the same length', 'pad1', 'short1'), ('five, longer by up to 2 against five shortest', 'near5', 'ties5'), ('five, longer by up to 4 against five shortest', 'far5', 'ties5'), ('one greedy', 'greedy1', 'short1'), ('five greedy against five shortest', 'greedy5', 'ties5'), ('five times the statements', 'more', 'short1'), ('five solutions against five times the statements', 'ties5', 'more'), ('one, five times the search', 'big1', 'short1'), ('five shortest, five times the search', 'big5', 'ties5'), ('author, shortened fully against as written', 'author99', 'author'), ('author shortened against solver', 'author99', 'short1'), ('concept-aware choice among short formulas', 'pick', 'short1'), ('concept-aware choice against five shortest', 'pick', 'ties5')]
def table(R, title):
    M = mat(R); print(f'\n=== {title}: {len(M)} corpora where the hidden word mattered, of {len(R)}; {sum(x["harder"] for x in M)} harder statements, {sum(x["unsolved"] for x in M)} not solved')
    print('            size  over  forms/st  parts | trace  where not needed | first place: freq  semmdl stitch | share of oracle benefit: freq semmdl stitch | secs')
    for c in ORDER:
        q = [x['cond'][c] for x in M]; mean = lambda k: np.mean([y[k] for y in q]); st = lambda f: '  -  ' if c.endswith('25') else f
        print(f"  {c:9} {mean('length'):5.1f} {mean('excess'):5.1f} {mean('forms') / 60 if c != 'more' else 1:6.1f} {mean('meanings'):8.1f} | {trace(M, c):.2f}  {false(M, c):.2f}            |              " + '  '.join(f"{top1(M, c, m):.2f} " if not (m == 'stitch' and c.endswith('25')) else '  -  ' for m in ME) + '|                      ' + '  '.join(f"{gain(M, c + ':' + m):+.2f}" if not (m == 'stitch' and c.endswith('25')) else '  -  ' for m in ME) + f" | {mean('secs'):.2f}")
    print(f"  every short meaning tried: first place {np.mean([x['every']['rank'] == 0 for x in M]):.2f}, benefit {gain(M, 'every'):+.2f}, {np.mean([x['every']['secs'] for x in M]):.1f} s;   a random short meaning: benefit {gain(M, 'random'):+.2f}")
    print('  contrasts (95%, resampling blocks)                       trace                      first place, semmdl        benefit, semmdl            first place, Stitch       benefit, Stitch')
    for n, a, b in CON: print(f"  {n:48}" + '  '.join(f'{s:25}' for s in (ci(M, lambda Q: trace(Q, a) - trace(Q, b)), ci(M, lambda Q: top1(Q, a, 'semmdl') - top1(Q, b, 'semmdl')), ci(M, lambda Q: gain(Q, a + ':semmdl') - gain(Q, b + ':semmdl')), ci(M, lambda Q: top1(Q, a, 'stitch') - top1(Q, b, 'stitch')), ci(M, lambda Q: gain(Q, a + ':stitch') - gain(Q, b + ':stitch')))))
    print('  every short meaning against ties5 semmdl: first place', ci(M, lambda Q: np.mean([x['every']['rank'] == 0 for x in Q]) - top1(Q, 'ties5', 'semmdl')), ' benefit', ci(M, lambda Q: gain(Q, 'every') - gain(Q, 'ties5:semmdl')))
if __name__ == '__main__':
    R = load(sys.argv[1]); table(R, 'all')
    for v in ('textbook', 'random'): table([x for x in R if x['vocab'] == v], v + ' words')
    print('\ntrace and first place (semmdl) by domain: short1, ties5, far5, author99')
    for d in sorted({x['domain'] for x in R}): M = mat([x for x in R if x['domain'] == d]); print(f"  {d:13}" + '  '.join(f"{trace(M, c):.2f}/{top1(M, c, 'semmdl'):.2f}" for c in ('short1', 'ties5', 'far5', 'author99')))
