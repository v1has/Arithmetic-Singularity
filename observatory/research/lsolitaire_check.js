/* Brute-force tests of the statements proved in CLOCKWORK.md, for EVERY pick set L with 1 in L. */
const G = require('../graph');
const gcd = (a, b) => { while (b) [a, b] = [b, a % b]; return a; };
function parts(n) { const L = [], id = new Map(); (function rec(r, m, a) { if (!r) { id.set(a.join(), L.length); L.push(a.slice()); return; } for (let k = Math.min(r, m); k; k--) { a.push(k); rec(r - k, k, a); a.pop(); } })(n, n, []); return { L, id }; }
const laws = m => { const o = []; for (let b = 0; b < 1 << (m - 1); b++) { const g = [0]; let s = 0; for (let p = 1; p <= m; p++) { if (p === 1 || b >> (p - 2) & 1) s++; g.push(p - s); } o.push(g); } return o; };
const delays = (g, m) => { const d = [0]; for (let j = 1; j <= m; j++) d.push(g[j] === g[j - 1] ? 1 : 1 + d[g[j]]); return d; };
{ /* A. L-solitaire on real heaps: level clocks, recurrent = nested families, sandwich between stable configurations */
  const { predicted } = require('./clocks_check'); let tot = 0, bad = 0, wide = 0, ex = null;
  for (let n = 2; n <= 12; n++) { const { L, id } = parts(n); for (const g of laws(n)) { const d = delays(g, n), next = new Int32Array(L.length);
    L.forEach((h, s) => { let c = 0; const o = []; for (const p of h) { c += p - g[p]; if (g[p]) o.push(g[p]); } o.push(c); o.sort((a, b) => b - a); next[s] = id.get(o.join()); });
    const p = G.portrait(next, { keep: 1 }); tot++; const pr = predicted(n, d.slice(1)); if (pr !== null && pr !== p.recurrent) { bad++; console.log('COUNT', n, g.join(), p.recurrent, pr); }
    p.heads.forEach((s, i) => { const c = []; let u = s; for (let t = 0; t < p.periods[i]; t++) { let b = 0; for (const q of L[u]) b += q - g[q]; c.push(b); u = next[u]; } const P = c.length, m = Math.min(...c), M = Math.max(...c);
      for (let j = 1; j <= n; j++) for (let t = 0; t < P; t++) if ((c[t] >= j) !== (c[(t + d[j]) % P] >= j)) { bad++; }
      if (M - m > 1) { wide++; if (!ex) ex = [n, 'delays ' + d.slice(1).join(), 'births ' + c.join()]; }
      u = s; for (let t = 0; t < P; t++) { let a = m, b = M; for (let k = 0; k < n; k++) { const q = L[u][k] || 0; if (q < a || q > b) bad++; a = g[a]; b = g[b]; } u = next[u]; } }); } }
  console.log(`A  ${tot} (law, n) pairs on real heaps, violations ${bad}; cycles whose births vary by more than one: ${wide}, first`, ex);
}
