"""Compare our exact tables with FERMAT's own evaluation on small arguments. python check_pool.py <fermat clone>"""
import sys, itertools, io, contextlib, random, collections
sys.argv = [sys.argv[0], sys.argv[1], '/dev/null']; exec(open(__file__.replace('check_pool', 'pool')).read().split("if __name__ == '__main__':")[0])
random.seed(0); known = {key(c.pred, c.t): c for c in base}; l1, _ = grow(base, known, 3, True); agree = collections.Counter(); bad = []
for c in base[:3] + l1:
    for x in itertools.product(range(1, 7), repeat=c.ar):
        try:
            with contextlib.redirect_stdout(io.StringIO()): v = c.obj.compute(*x)
        except Exception as e: agree['error'] += 1; continue
        if v is None: agree['undecided'] += 1; continue
        ok = (bool(v) if c.pred else int(v)) == (bool(c.t[x]) if c.pred else int(c.t[x])); agree['same' if ok else 'different'] += 1
        if not ok: bad.append((c.text, x, v, c.t[x].item()))
print(dict(agree)); by = collections.Counter(b[0] for b in bad); print(len(by), 'concepts differ;', list(by.items())[:12]); kind = lambda b: 'universal that FERMAT calls true and fails further out' if 'forall' in b[0] and b[2] else 'count cut short by FERMAT' if b[0].startswith('size') and b[2] < b[3] else 'witness beyond FERMAT search' if 'exists' in b[0] and not b[2] else 'UNEXPLAINED'
print(dict(collections.Counter(kind(b) for b in bad)), [b for b in bad if kind(b) == 'UNEXPLAINED'][:5])
