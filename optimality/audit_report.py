import json, sys, numpy as np
J = [json.loads(l) for l in open(sys.argv[1])]; r = np.random.default_rng(0)
def share(k, Q): return sum(sum(j[x] for x in k) for j in Q) / sum(j['harder'] for j in Q)
for n, Q in (('all six domains', J), ('the four used for evaluation last time', [j for j in J if j['domain'] not in ('relations', 'arithmetic')])):
    print(n, '-', sum(j['harder'] for j in Q), 'statements made harder; formula errors', sum(j['bad'] for j in Q))
    for t, k in (('AS REPORTED LAST TIME: trace', ['trace']), ('  no trace', ['gone']), ('  not solved', ['unsolved']), ('not solved, though writing the definition out solves it', ['unsolved_author']), ('solved, but the definition written out and tidied is shorter', ['author_shorter']), ('no trace found, but an equally short formula has one', ['tie']), ('CORRECTED: some shortest known formula has a trace', ['best_trace', 'tie']), ('  no shortest known formula seen has one', ['only_gone'])):
        b = [share(k, [Q[i] for i in r.integers(0, len(Q), len(Q))]) for _ in range(1000)]; print(f"  {t:62} {share(k, Q):.0%}  ({np.percentile(b, 2.5):.0%} to {np.percentile(b, 97.5):.0%})")
for d in sorted({j['domain'] for j in J}): Q = [j for j in J if j['domain'] == d]; print(f"  {d:13} reported trace {share(['trace'], Q):.0%}  corrected {share(['best_trace', 'tie'], Q):.0%}")
