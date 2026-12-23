"""Prediction 7 of Protocol 3: does Popper recover more laws when lent five transferred words?
python popper_test.py <work dir> <poprun.sh> <i> <of>   -> results/popper_<i>.json     (needs Popper and SWI-Prolog, see TOOLS.md)"""
import sys; av = sys.argv; sys.argv = [av[0], 'none']
from transfer import *
import subprocess, re, itertools
W, RUN, I, OF = av[1], av[2], int(av[3]), int(av[4]); M = 9
base = {t.tobytes() for t in (lambda a, b: [np.where(a == 0, b == 0, b % np.maximum(a, 1) == 0), a == b, a <= b, a >= b])(*np.meshgrid(np.arange(S), np.arange(S), indexing='ij'))}
isbase = np.array([False] * nU + [t.tobytes() in base or t.T.tobytes() in base or (~t).tobytes() in base for t in B]); mass = evidence(); GR = lambda f: J['families'][f]['group']
def word(c): return U[c] if c < nU else B[c - nU]
def facts(N, ws):
    o = [f'div({d},{n}).' for d in range(1, N) for n in range(N) if n % d == 0] + [f'leq({x},{y}).' for x in range(N) for y in range(x, N)] + ['one(1).'] + [f'succ_({x},{x+1}).' for x in range(N - 1)]
    for i, c in enumerate(ws):
        t = word(c)
        for x in itertools.product(range(N), repeat=t.ndim): o.append(f"{'w' if t[x] else 'nw'}{i}({','.join(map(str, x))}).")
    return '\n'.join(sorted(o))
def holds(rules, N, ws, R, y):
    """evaluate the learned program on the whole range with SWI-Prolog; the head means y"""
    d = f'{W}/ev{I}'; os.makedirs(d, exist_ok=True); open(d + '/p.pl', 'w').write(':- style_check(-singleton).\n:- style_check(-discontiguous).\n' + facts(N, ws) + '\n' + '\n'.join(rules) + '\n:- forall(member(K-N,[' + ','.join(f'{k}-{n}' for k, n in R[:, :2]) + ']),((h(K,N)->write(1);write(0)))),halt.\n')
    r = subprocess.run([os.path.dirname(RUN) + '/mm/root/envs/pl/bin/swipl', '-q', d + '/p.pl'], capture_output=True, text=True, timeout=60).stdout; v = re.sub('[^01]', '', r); return len(v) == len(y) and all((c == '1') == bool(t) for c, t in zip(v, y))
def learn(tag, ws, R, sm, y):
    d = f'{W}/{tag}'; os.makedirs(d, exist_ok=True); open(d + '/exs.pl', 'w').write('\n'.join(f"{'pos' if t else 'neg'}(h({k},{n}))." for (k, n), t in zip(R[sm][:, :2], y[sm]))); open(d + '/bk.pl', 'w').write(facts(M, ws))
    b = 'head_pred(h,2).\nbody_pred(div,2).\nbody_pred(leq,2).\nbody_pred(one,1).\nbody_pred(succ_,2).\n' + ''.join(f'body_pred({s}w{i},{word(c).ndim}).\n' for i, c in enumerate(ws) for s in ('', 'n')); open(d + '/bias.pl', 'w').write(b)
    o = subprocess.run(['sh', RUN, d, '8'], capture_output=True, text=True).stdout; open(d + '/log', 'w').write(o); r = [re.sub(r'^[\d.]+s\s*', '', l) for l in o.split('SOLUTION')[-1].splitlines() if ':-' in l]; q = re.search(r'Precision:\s*([\d.]+)\s*Recall:\s*([\d.]+)', o)
    if not r or not q or float(q[1]) < 1 or float(q[2]) < 1: return None
    return sum(1 + len(re.findall(r'\w+\(', x.split(':-')[1])) for x in r), r
out = []; js = [(f, b, F, y, sm) for f, b, F, y, sm in problems(6) if any(w.any() for *_, w in solve(F, y, sm))]
for j, (f, beh, F, y, sm) in enumerate(js):
    if j % OF != I: continue
    m, G = learned(mass, lambda h: GR(h) != GR(f)); c = bits(m, G) - BIND; ok = np.flatnonzero(~isbase); cond = dict(none=[], simple=list(ok[np.argsort(COST[ok], kind='stable')[:5]]), transfer=list(ok[np.argsort(c[ok], kind='stable')[:5]])); r = dict(family=f, beh=beh)
    for name_, ws in cond.items():
        s = [(q[0], i, q[1]) for i, yy in enumerate((y, ~y)) if (q := learn(f'{j}_{name_}_{i}', ws, F['R'], sm, yy))]
        if not s: r[name_] = 'none found'; continue
        size, i, rules = min(s, key=lambda q: q[0]); r[name_] = 'law' if holds(rules, S, ws, F['R'], (y, ~y)[i]) else 'coincidence'; r[name_ + '_rules'] = rules
    out.append(r); json.dump(out, open(D + f'popper_{I}.json', 'w'), indent=0)
