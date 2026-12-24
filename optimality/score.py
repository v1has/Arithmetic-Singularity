"""python score.py <results/eval>   scores the claims of PROTOCOL_6.md mechanically. Committed before any evaluation run."""
import sys, numpy as np
from report import *
R = load(sys.argv[1]); M = mat(R); out = {}
def line(n, ok, txt): out[n] = ok; print(f"{n:3} {'HOLDS' if ok else 'FAILS'}  {txt}")
def d(f, a, b, *m): return lambda Q: f(Q, a, *m) - f(Q, b, *m)
def gd(a, b, m='semmdl'): return lambda Q: gain(Q, f'{a}:{m}') - gain(Q, f'{b}:{m}')
def lo(f): return boot(M, f)[0]
def hi(f): return boot(M, f)[1]
print(f"{len({(x['domain'], x['vocab'], x['seed']) for x in R})} blocks, {len(M)} corpora where the hidden word mattered, {sum(x['harder'] for x in M)} statements made harder")
a, b = d(top1, 'near1', 'short1', 'semmdl'), d(top1, 'far1', 'short1', 'semmdl'); line('1a', max(lo(a), lo(b)) > 0, f"first place, one longer solution minus one shortest: up to +2 {ci(M, a)}, up to +4 {ci(M, b)}")
a, b = gd('near1', 'short1'), gd('far1', 'short1'); line('1b', max(lo(a), lo(b)) > 0, f"benefit, same: {ci(M, a)}, {ci(M, b)}")
f = d(trace, 'far5', 'ties5'); line('2', f(M) >= .05, f"trace, five longer minus five shortest {ci(M, f)}")
f = d(trace, 'ties5', 'short1'); line('3a', f(M) >= .10 and lo(f) > 0, f"trace, five shortest minus one {ci(M, f)}")
f = d(top1, 'ties5', 'short1', 'semmdl'); line('3b', lo(f) > 0, f"first place, same {ci(M, f)}")
f = gd('ties5', 'short1'); line('3c', lo(f) > 0, f"benefit, same {ci(M, f)}")
f, g = d(top1, 'ties5', 'more', 'semmdl'), gd('ties5', 'more'); line('4', lo(f) > 0 or lo(g) > 0, f"five solutions minus five times the statements: first place {ci(M, f)}, benefit {ci(M, g)}")
f, g = d(trace, 'author', 'author99'), lambda Q: trace(Q, 'author99'); line('5a', f(M) <= .20 and g(M) >= .65, f"written-out definitions: trace {trace(M, 'author'):.2f}, after full shortening {ci(M, g)}, lost {ci(M, f)}")
f, g = d(top1, 'pick', 'short1', 'semmdl'), gd('pick', 'short1'); ln = [np.mean([x['cond'][c]['length'] for x in M]) for c in ('pick', 'short1')]; line('5b', lo(f) >= .10 and lo(g) > 0, f"same solved statements, never longer, better choice of formula: first place {ci(M, f)}, benefit {ci(M, g)}; sizes {ln[0]:.2f} and {ln[1]:.2f}; trace {trace(M, 'pick'):.2f} against {trace(M, 'short1'):.2f}")
f, g = d(trace, 'big1', 'short1'), d(trace, 'big5', 'ties5'); line('6', max(f(M), g(M)) >= .05 and max(lo(f), lo(g)) > 0, f"trace, five times the search: one solution {ci(M, f)}, five {ci(M, g)}")
f = gd('greedy5', 'ties5'); line('7', lo(f) > 0, f"benefit, five greedy minus five shortest {ci(M, f)}")
f = lambda Q: gain(Q, 'every') - max(gain(Q, c + ':' + m) for c in ('ties5', 'near5', 'far5', 'big5', 'greedy5') for m in ('semmdl', 'stitch')); line('8', hi(f) < 0, f"benefit, trying every short meaning minus the best of the several-solution methods {ci(M, f)}")
v = {q: [x for x in M if x['vocab'] == q] for q in ('textbook', 'random')}; f = d(trace, 'ties5', 'short1'); g = d(trace, 'pick', 'short1'); line('9', all(f(q) >= .05 and g(q) >= .15 for q in v.values()), ', '.join(f"{k}: several {ci(q, f)}, better choice {ci(q, g)}" for k, q in v.items()))
f = d(trace, 'pad1', 'short1'); g = d(top1, 'pad1', 'short1', 'stitch'); print(f"control: padding changes trace by {ci(M, f)}, first place of Stitch by {ci(M, g)}")
print('\nnulls: "no meaningful gain" only if the whole interval is below the bar')
for n, bar, f in (('1a near', .1, d(top1, 'near1', 'short1', 'semmdl')), ('1a far', .1, d(top1, 'far1', 'short1', 'semmdl')), ('1b near', .1, gd('near1', 'short1')), ('1b far', .1, gd('far1', 'short1')), ('2', .05, d(trace, 'far5', 'ties5')), ('3c', .1, gd('ties5', 'short1')), ('4 first place', .1, d(top1, 'ties5', 'more', 'semmdl')), ('4 benefit', .1, gd('ties5', 'more'))): print(f"  {n:14} {ci(M, f)}  {'no meaningful gain' if hi(f) < bar else 'gain shown' if lo(f) > 0 else 'not detected'}")
u = sum(x['harder'] for x in M); un = 1 - sum(x['cond']['short1']['hard_solved'] for x in M) / u; print(f"\nwhere the trace goes, of {u} statements made harder: kept by one shortest formula {trace(M, 'short1'):.0%}; regained by keeping 25 equally short ones {trace(M, 'ties25') - trace(M, 'short1'):+.0%}; five at five times the search {trace(M, 'big5'):.0%}; best choice among short formulas for solved statements {trace(M, 'pick'):.0%}; definition written out and shortened {trace(M, 'author99'):.0%}; as written {trace(M, 'author'):.0%}; not solved at all by the solver {un:.0%}")
print('\nsuppression by optimisation itself (1a or 1b, and 2):', 'SUPPORTED' if (out['1a'] or out['1b']) and out['2'] else 'NOT SUPPORTED'); print('keeping several solutions is useful downstream (3c and 4):', 'SUPPORTED' if out['3c'] and out['4'] else 'NOT SUPPORTED')
