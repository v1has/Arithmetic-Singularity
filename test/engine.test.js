// node test/engine.test.js — checks the browser engine against brute force and against the claims made on screen
const E = require('../js/engine.js'), assert = require('assert');
// 1. brute force: every number, small worlds
for (const [d, b] of [[2, 10], [3, 10], [4, 10], [5, 10], [6, 7], [7, 5], [8, 4], [4, 13]]) {
  const U = E.build(d, b), W = new Float64Array(U.N);
  for (let n = 0; n < b ** d; n++) {
    const D = []; let q = n; for (let i = 0; i < d; i++) { D.push(q % b); q = Math.floor(q / b); }
    const hi = [...D].sort((x, y) => y - x), val = a => a.reduce((s, x) => s * b + x, 0), k = val(hi) - val([...hi].reverse());
    const g = E.chargeOfDigits(D), s = E.siteOf(U, g); W[s]++;
    assert.equal(val(E.kDigits(g, d, b)), k);
    assert.equal(U.next[s], E.siteOf(U, E.chargeOfDigits(E.kDigits(g, d, b))));
  }
  for (let s = 0; s < U.N; s++) assert(Math.abs(W[s] - U.W[s]) < 1e-6);
}
// 2. 6174: every non-repdigit falls in, at most 6 charge-steps + 1
let U = E.build(4, 10); assert.equal(U.cycles.length, 2); assert.equal(U.maxDepth, 6);
assert.deepEqual([...U.G.slice(U.cycles[1][0] * 2, U.cycles[1][0] * 2 + 2)], [6, 2]);
// 3. conservation law for regular 4-digit orbits
for (let b = 5; b < 150; b++) {
  U = E.build(4, b); let q = b; while (q % 2 === 0) q /= 2; let reg = 0;
  for (const c of U.cycles) if (c.every(s => { const x = U.G[2 * s], y = U.G[2 * s + 1]; return y > 0 && Math.abs(2 * x - b) !== Math.abs(2 * y - b); })) reg += c.length;
  const k = (q - 1) / 2; assert.equal(reg, k * (k - 1) / 2, 'base ' + b);
}
// 4. seven digits: one well
U = E.build(7, 96); for (const c of U.cycles) for (const s of c) { const g = [...U.G.slice(3 * s, 3 * s + 3)]; if (g[0]) { const a = g.map(x => Math.abs(2 * x - 96) / 2).sort((x, y) => y - x); assert(Math.max(Math.abs(a[0] - 24), Math.abs(a[1] - 24), a[2]) <= 4); } }
// 5. entropy matches the Python ledger
U = E.build(4, 10); [13.29, 5.39, 4.06, 3.25, 2.65, 1.93, 1.09, 0.01].forEach((h, i) => assert(Math.abs(U.H[i] - h) < .006));
for (const [d, b] of [[5, 400], [7, 128], [9, 32]]) { const t = Date.now(); U = E.build(d, b); console.log(d, b, U.N, 'charges', Date.now() - t, 'ms, depth', U.maxDepth); }
console.log('all checks pass');
// 6. odd bases: falling stops within three charge-steps (4 digits)
for (let b = 5; b < 400; b += 14) assert(E.build(4, b).maxDepth <= 3);
console.log('odd-base check passes');
