/* Laws nobody chose: random expressions in x, k, n and 1, wrapped into 0..n-1. node mechanical.js <seed> <count> > results/mechanical.json */
const G = require('../observatory/graph'), { rng } = require('../observatory/interest/heaps'), { BEH } = require('./families');
const r = rng(+process.argv[2]), pick = a => a[Math.floor(r() * a.length)], OPS = { '+': (a, b) => a + b, '-': (a, b) => a - b, '*': (a, b) => a * b, '//': (a, b) => b ? Math.floor(a / b) : 0, '%': (a, b) => b ? ((a % b) + b) % b : 0, 'xor': (a, b) => a ^ b, 'and': (a, b) => a & b, 'max': Math.max, 'min': Math.min };
const tree = d => d === 0 || r() < .25 ? pick(['x', 'x', 'k', 'n', '1']) : [pick(Object.keys(OPS)), tree(d - 1), tree(d - 1)], str = t => typeof t === 'string' ? t : `(${str(t[1])} ${t[0]} ${str(t[2])})`, ev = (t, e) => typeof t === 'string' ? (t === '1' ? 1 : e[t]) : OPS[t[0]](ev(t[1], e), ev(t[2], e));
const wrap = { mod: (v, n) => ((v % n) + n) % n, clip: (v, n) => Math.min(n - 1, Math.max(0, v)) }, seen = new Set(), out = {}; let tried = 0;
while (tried < +process.argv[3]) {
  const t = tree(3), w = pick(['mod', 'clip']); tried++; const s = str(t); if (!s.includes('x') || !s.includes('k')) continue;
  const rows = [], bits = []; for (let n = 3; n <= 30; n++) for (let k = 1; k < n; k++) { const a = new Int32Array(n); for (let x = 0; x < n; x++) a[x] = wrap[w](ev(t, { x, k, n }), n); const p = G.portrait(a, { keep: 1 }); let b = 0; Object.values(BEH).forEach((h, i) => { if (h(p)) b |= 1 << i; }); rows.push([k, n, b]); bits.push(b); }
  const key = bits.join(); if (seen.has(key)) continue; seen.add(key); out[`${s} ${w}`] = { group: 'mechanical', rows };
}
console.log(JSON.stringify({ tried, behaviours: Object.keys(BEH), families: out }));
