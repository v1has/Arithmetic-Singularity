"""Interval for T - O when whole laws (or groups) are resampled, not single problems.  python boot.py"""
import json, os, glob, numpy as np
D = os.path.dirname(os.path.abspath(__file__)) + '/results/'; rnd = np.random.default_rng(0)
for p in sorted(glob.glob(D + 'transfer_*.json') + glob.glob(D + 'mechanical_*.json')):
    d = json.load(open(p)); R = [r for r in (d['rows'] if isinstance(d, dict) else d) if r['law']]; out = []
    for key in ('group', 'family', 'f'):
        if key not in R[0]: continue
        c = {}
        for r in R: c.setdefault(r[key], []).append(r['T'] - r['O'])
        v = list(c.values()); s = [np.mean(np.concatenate([v[i] for i in rnd.integers(0, len(v), len(v))])) for _ in range(4000)]; out.append(f"by {dict(f='law').get(key, key)} ({len(v)}): {np.percentile(s, 2.5):+.2f} to {np.percentile(s, 97.5):+.2f}")
    print(f"{os.path.basename(p):24} {len(R):3} laws, T-O = {np.mean([r['T'] - r['O'] for r in R]):+.2f}   95% {'; '.join(out)}")
