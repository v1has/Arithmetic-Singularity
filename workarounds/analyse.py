"""python analyse.py <dir> [thresholds.json to write | to read]   summary of the controlled experiment"""
import json, glob, sys, os, numpy as np, collections
def load(p): return [json.loads(l) for f in sorted(glob.glob(p + '/*.jsonl')) for l in open(f)]
REC = ['random', 'simplest', 'freq', 'mdl', 'stitch', 'canon_stitch', 'semfreq', 'diversity', 'semmdl', 'excess', 'excess_mdl', 'search', 'search_syn', 'search_sem']
DET = ['fail', 'meancost', 'freq', 'mdl', 'stitch', 'canon_stitch', 'semfreq', 'diversity', 'semmdl', 'excess', 'excess_mdl', 'search']
def auc(p, n): p, n = np.array(p), np.array(n); return float(np.mean((p[:, None] > n) + .5 * (p[:, None] == n))) if len(p) and len(n) else float('nan')
def boot(rows, f, r, k=400):
    """interval when whole blocks (domain, seed) are resampled"""
    g = collections.defaultdict(list); [g[x['domain'], x['seed']].append(x) for x in rows]; g = list(g.values()); v = [f([x for i in r.integers(0, len(g), len(g)) for x in g[i]]) for _ in range(k)]; return np.nanpercentile(v, [2.5, 97.5])
def material(x): return x['kind'] == 'hidden' and x['harder'] >= 3
def group(x): return 'cheap' if x.get('workaround') and x['workaround'] <= 2 else 'middle' if x.get('workaround') else 'out of reach'
def gain(x, m):
    """share of the oracle's saving on unseen statements"""
    n, o = x['valid']['none'][0], x['valid']['oracle'][0]; return (n - x['valid'][m][0]) / (n - o)
def main(rows, thr=None, out=None):
    global REC, DET
    if not all('search_syn' in x['rank'] or x['kind'] == 'complete' for x in rows): REC, DET = [m for m in REC if m not in ('search_syn', 'search_sem')], [m for m in DET if m not in ('search_syn', 'search_sem')]
    if thr: thr = {**thr, 'search_syn': thr['search'], 'search_sem': thr['search']}
    r = np.random.default_rng(0)
    for key in sorted({(x['ties'], x['gen']) for x in rows}):
        R = [x for x in rows if (x['ties'], x['gen']) == key]; H = [x for x in R if material(x)]; C = [x for x in R if x['kind'] == 'complete']; U = [x for x in R if x['kind'] == 'unused']; print(f"\n=== ties {key[0]}, generator {key[1]}: {len({(x['domain'], x['seed']) for x in R})} blocks; {len(H)} materially deficient (of {sum(x['kind'] == 'hidden' for x in R)} hidden), {len(C)} complete, {len(U)} unused")
        print('detection       AUC (95%)            ' + 'by domain'.ljust(44) + ('recall / false alarms at the development threshold' if thr else ''))
        for m in DET:
            f = lambda Q: auc([x['stat'][m] for x in Q if material(x)], [x['stat'][m] for x in Q if x['kind'] != 'hidden']); lo, hi = boot(R, f, r); by = ' '.join(f"{f([x for x in R if x['domain'] == d]):.2f}" for d in sorted({x['domain'] for x in R})); t = ''
            if thr: q = thr[m]; t = f"{np.mean([x['stat'][m] > q for x in H]):.2f} / {np.mean([x['stat'][m] > q for x in C]):.2f} complete, {np.mean([x['stat'][m] > q for x in U]):.2f} unused"
            print(f"  {m:13} {f(R):.2f} ({lo:.2f} to {hi:.2f})   {by:44}{t}")
        print('reconstruction by meaning, materially deficient corpora                  top1 by workaround cost' ); print(f"  {'':13} top1 (95%)            top5   " + '  '.join(f"{g} (n={sum(group(x) == g for x in H)})" for g in ('cheap', 'middle', 'out of reach')) + '   share of oracle gain on unseen (95%)   law picked from small sample')
        for m in REC:
            f = lambda Q: np.mean([x['rank'].get(m) == 0 for x in Q if material(x)]); lo, hi = boot(R, f, r); O = [x for x in H if x['valid']['none'][0] - x['valid']['oracle'][0] > .1]; g = lambda Q: np.mean([gain(x, m) for x in Q if material(x) and x['valid']['none'][0] - x['valid']['oracle'][0] > .1]); a, b = boot(R, g, r)
            print(f"  {m:13} {f(R):.2f} ({lo:.2f} to {hi:.2f})   {np.mean([(x['rank'].get(m) if x['rank'].get(m) is not None else 99) < 5 for x in H]):.2f}   " + '   '.join(f"{np.mean([x['rank'].get(m) == 0 for x in H if group(x) == q]) if any(group(x) == q for x in H) else float('nan'):.2f}" for q in ('cheap', 'middle', 'out of reach')) + f"        {g(R):+.2f} ({a:+.2f} to {b:+.2f})     {np.mean([x['valid'][m][2] for x in H]):.3f}")
        print(f"  no new word                                                                                    law {np.mean([x['valid']['none'][2] for x in H]):.3f};  oracle {np.mean([x['valid']['oracle'][2] for x in H]):.3f};  solved {np.mean([x['valid']['none'][1] for x in H]):.2f} -> {np.mean([x['valid']['oracle'][1] for x in H]):.2f}")
        print('  adding a word when nothing is missing, mean cost change: ' + ' '.join(f"{m} {np.mean([x['valid'][m][0] - x['valid']['none'][0] for x in C]):+.2f}" for m in REC))
        print('  paired contrasts, 95% by resampling blocks:')
        for m, b in (('semmdl', 'mdl'), ('semmdl', 'stitch'), ('semmdl', 'canon_stitch'), ('excess_mdl', 'semmdl'), ('search', 'semmdl')) + ((('search', 'stitch'), ('search_sem', 'search_syn')) if 'search_syn' in REC else ()):
            f1 = lambda Q: np.mean([(x['rank'].get(m) == 0) - 1. * (x['rank'].get(b) == 0) for x in Q if material(x)]); f2 = lambda Q: np.mean([gain(x, m) - gain(x, b) for x in Q if material(x) and x['valid']['none'][0] - x['valid']['oracle'][0] > .1]); f3 = lambda Q: auc([x['stat'][m] for x in Q if material(x)], [x['stat'][m] for x in Q if x['kind'] != 'hidden']) - auc([x['stat'][b] for x in Q if material(x)], [x['stat'][b] for x in Q if x['kind'] != 'hidden'])
            print(f"    {m} - {b}: ".ljust(30) + '   '.join(f"{n} {f(R):+.2f} ({boot(R, f, r)[0]:+.2f} to {boot(R, f, r)[1]:+.2f})" for n, f in (('top1', f1), ('gain', f2), ('AUC', f3))))
        for g in ('cheap', 'middle', 'out of reach'): Q = [x for x in H if group(x) == g]; print(f"  {g:13} harder {sum(x['harder'] for x in Q):4}  solved {sum(x['harder_solved'] for x in Q):4}  hidden meaning visible in {sum(x['visible'] for x in Q):4}") if Q else 0
    if out: json.dump({m: float(np.quantile([x['stat'][m] for x in rows if x['kind'] != 'hidden' and x['ties'] == 'random' and x['gen'] == 'uniform'], .9)) for m in DET}, open(out, 'w'), indent=0)
if __name__ == '__main__': a = sys.argv; main(load(a[1]), json.load(open(a[2])) if len(a) > 2 and os.path.exists(a[2]) else None, a[2] if len(a) > 2 and not os.path.exists(a[2]) else None)
