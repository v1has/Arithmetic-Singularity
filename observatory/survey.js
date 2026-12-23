/* node survey.js <shard> <shards> <outdir>  : measure every system at every size. Deterministic. */
const fs = require('fs'), G = require('./graph'), L = require('./laws'), S = require('./systems').all;
const [sh, of, out] = [+process.argv[2], +process.argv[3], process.argv[4]];
const FEAT = ['image', 'eden', 'recurrent', 'cycles', 'fixed', 'maxPeriod', 'maxDepth', 'basinMax', 'basinMin', 'basinMin2'];
const slope = (xs, ys) => { const n = xs.length, mx = xs.reduce((a, b) => a + b) / n, my = ys.reduce((a, b) => a + b) / n; let a = 0, b = 0; xs.forEach((x, i) => { a += (x - mx) * (ys[i] - my); b += (x - mx) ** 2; }); return a / b; };
const res = [];
S.forEach((s, i) => { if (i % of !== sh) return;
  const seq = Object.fromEntries(FEAT.map(f => [f, []])), hash = [], ihash = [], P = [];
  for (const n of s.sizes) { const b = s.build(n), p = G.portrait(b.next); P.push(p); hash.push(p.hash); ihash.push(G.portrait(G.restrict(b.next)).hash); for (const f of FEAT) seq[f].push([n, p[f]]); }
  const laws = {}; for (const f of FEAT) laws[f] = L.find(seq[f]);
  const h = P.slice(P.length >> 1), lx = h.map(p => Math.log(p.N));
  res.push({ id: s.id, N: P.map(p => p.N), seq: Object.fromEntries(FEAT.map(f => [f, seq[f].map(p => p[1])])), laws, hash, ihash,
    expRecurrent: slope(lx, h.map(p => Math.log(p.recurrent))), expDepth: slope(lx, h.map(p => Math.log(p.maxDepth + 1))), meanDepth: P.map(p => +p.meanDepth.toFixed(3)), fateBits: +P[P.length - 1].fateBits.toFixed(3) });
});
fs.writeFileSync(`${out}/shard${sh}.json`, JSON.stringify(res));
