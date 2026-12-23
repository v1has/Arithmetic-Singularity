/* The juggler. n counters; at each tick the c counters that arrive are numbered 1..c and counter j returns after d[j] ticks.
   CLAIM. On every cycle, the times at which at least j counters arrive form a set X_j with X_j + d_j = X_j (level j is a clock with d_j hours).
   Hence recurrent states <-> nested families X_1 >= X_2 >= ... with X_j d_j-periodic and sum |X_j in one turn| = n.
   This script knows nothing about the proof: it enumerates every state by brute force and compares the two counts and the clock property. */
const G = require('../graph');
const gcd = (a, b) => { while (b) [a, b] = [b, a % b]; return a; };
/* states: (a_1..a_D) = counters due in 1..D ticks, sum n; only those reachable in the long run matter, so all compositions are used */
function space(n, D) { const L = [], id = new Map(); (function rec(i, r, a) { if (i === D - 1) { a.push(r); id.set(a.join(), L.length); L.push(a.slice()); a.pop(); return; } for (let k = 0; k <= r; k++) { a.push(k); rec(i + 1, r - k, a); a.pop(); } })(0, n, []); return { L, id }; }
function build(n, d) { const D = Math.max(...d.slice(0, n)), { L, id } = space(n, D), next = new Int32Array(L.length); L.forEach((a, s) => { const b = a.slice(1); b.push(0); for (let j = 0; j < a[0]; j++) b[d[j] - 1]++; next[s] = id.get(b.join()); }); return { L, next }; }
/* predicted number of recurrent states: count nested families directly */
function predicted(n, d) { let T = 1; for (let j = 0; j < n; j++) T = T / gcd(T, d[j]) * d[j]; if (T > 60) return null;
  const full = Array.from({ length: T }, () => 1); let count = 0;
  (function rec(j, prev, left) { if (left === 0) { count++; return; } if (j >= n) return; const D = d[j], ok = []; /* residues mod D wholly inside prev */
    for (let r = 0; r < D; r++) { let o = true; for (let t = r; t < T; t += D) if (!prev[t]) { o = false; break; } if (o) ok.push(r); }
    for (let m = 1; m < (1 << ok.length); m++) { const X = new Array(T).fill(0); let c = 0; ok.forEach((r, i) => { if (m >> i & 1) { c++; for (let t = r; t < T; t += D) X[t] = 1; } }); if (c <= left) rec(j + 1, X, left - c); } })(0, full, n);
  return count; }
if (require.main === module) {
  let seed = 12345; const rnd = k => { seed = (Math.imul(seed, 1103515245) + 12345) & 0x7fffffff; return (seed >> 8) % k; };
  let laws = 0, states = 0, bad = 0, irre = 0, t0 = Date.now(); const shown = [];
  while (laws < 4000) {
    const n = 2 + rnd(7), D = 2 + rnd(5), d = Array.from({ length: n }, () => 1 + rnd(D)); const pr = predicted(n, d); if (pr === null) continue;
    const { L, next } = build(n, d); if (L.length > 60000) continue; const p = G.portrait(next, { keep: 1 }); laws++; states += L.length; if (p.recurrent < p.N) irre++;
    let ok = p.recurrent === pr;
    p.heads.forEach((h, i) => { const c = []; let u = h; for (let t = 0; t < p.periods[i]; t++) { c.push(L[u][0]); u = next[u]; } const P = c.length; for (let j = 0; j < n; j++) for (let t = 0; t < P; t++) if ((c[t] > j) !== (c[(t + d[j]) % P] > j)) ok = false; });
    if (!ok) { bad++; if (shown.length < 5) shown.push([n, d.join(), p.recurrent, pr]); }
  }
  console.log(`${laws} random laws, ${states} states enumerated, ${irre} irreversible, ${bad} violations`, shown);
}
module.exports = { build, predicted, space };
