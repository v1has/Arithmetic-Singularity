import json, sys
for f in sys.argv[1:]:
    for l in open(f):
        r = json.loads(l); print(r['domain'], r['seed'], r['kind'], r['word'], 'wc', r.get('workaround'), 'harder', r.get('harder'), r.get('harder_solved'), 'vis', r.get('visible'), '| rank', {k: v for k, v in r['rank'].items() if v is not None}, '| stat', {k: round(v, 3) for k, v in r['stat'].items()}, '| cost', {k: round(v[0], 2) for k, v in r['valid'].items()}, r['secs'])
