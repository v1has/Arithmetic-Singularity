"""Post hoc baseline: HR-style applicability in place of transferred evidence, same mixing.  python hrbase.py <s0>"""
import sys; sys.argv = [sys.argv[0], 'none', sys.argv[1]]
from transfer import *
s0 = int(sys.argv[2]); ap = np.concatenate([U[:, 1:].mean(1), B[:, 1:, 1:].mean((1, 2))]); bal = np.minimum(ap, 1 - ap); w = {'applicable': np.maximum(ap, 1 - ap), 'balanced': bal, 'O': np.zeros(nU + nB)}; G = 7; rows = {k: [] for k in w}
for f, beh, F, y, sm in problems(s0):
    sols = solve(F, y, sm)
    if any(W.any() for *_, W in sols):
        for k, v in w.items(): rows[k].append(top(F, sols, bits(G * v / max(v.sum(), 1e-9), G))[0])
print(f'n <= {s0}: ' + '  '.join(f'{k}={np.mean(v):.2f}' for k, v in rows.items()))
