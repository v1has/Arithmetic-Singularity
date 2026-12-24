"""python same.py <dir a> <dir b>   are the stored and the new blocks identical, timings aside?"""
import sys, json, glob, os
def clean(x): return {k: clean(v) for k, v in x.items() if not k.startswith('secs')} if isinstance(x, dict) else x
a, b = sys.argv[1:]; n = bad = 0
for f in sorted(glob.glob(b + '/*.jsonl')):
    g = os.path.join(a, os.path.basename(f)); p, q = [[clean(json.loads(l)) for l in open(h)] for h in (g, f)]; n += len(q); bad += sum(x != y for x, y in zip(p, q)) + abs(len(p) - len(q))
print(f'{n} rows compared, {bad} differ')
