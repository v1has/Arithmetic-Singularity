/* Independent check of the note "The limit-shape conjecture for generalized Bulgarian solitaire" (itsdavis.com, 17 Nov 2026).
   Written from its statements only; its own verifier and Lean files were not used. Reproduces its published counts, then tests every inequality,
   including two intermediate steps of the limit proof that its verifier does not list. node prior_note_check.js <nmin> <nmax> */
const G = require('../graph'), [lo, hi] = [+process.argv[2] || 1, +process.argv[3] || 14], bad = {}, no = (k, c) => { if (!c) bad[k] = (bad[k] || 0) + 1; }; let rules = 0, pairs = 0, cycles = 0, rec = 0;
for (let n = lo; n <= hi; n++) {
  const L = [], id = new Map(); (function go(r, m, a) { if (!r) { id.set(a.join(), L.length); L.push(a.slice()); return; } for (let k = Math.min(r, m); k; k--) { a.push(k); go(r - k, k, a); a.pop(); } })(n, n, []);
  for (let b = 0; b < 1 << (n - 1); b++) { rules++; pairs += L.length; const f = [0], tau = [0]; let s = 0; for (let j = 1; j <= n + 1; j++) { const pick = j === 1 || (b >> (j - 2) & 1); if (pick) s++; f.push(j - s); tau.push(pick ? 1 : 1 + tau[j - s]); }
    const next = new Int32Array(L.length), born = new Int32Array(L.length); L.forEach((h, i) => { let c = 0; const o = []; for (const p of h) { c += p - f[p]; if (f[p]) o.push(f[p]); } born[i] = c; o.push(c); o.sort((x, y) => y - x); next[i] = id.get(o.join()); });
    const S = j => { const o = []; for (; j; j = f[j]) o.push(j); return o; }, sum = a => a.reduce((x, y) => x + y, 0); let j = 0; while (sum(S(j + 1)) <= n) j++; const z = S(j), size = sum(z); no('mass gap', n - size <= Math.sqrt(2 * n));
    const p = G.portrait(next, { keep: 1 }); cycles += p.cycles; rec += p.recurrent;
    for (const h of p.heads) { const st = []; let u = h; do { st.push(u); u = next[u]; } while (u !== h); const c = st.map(x => born[x]), P = c.length, m = Math.min(...c), M = Math.max(...c); for (let r = 1; r <= n; r++) for (let t = 0; t < P; t++) no('Lemma 1', (c[t] >= r) === (c[(t + tau[r]) % P] >= r)); no('Lemma 2', f[M] <= m);
      for (const x of st) { const q = L[x]; for (let i = 0; i <= n; i++) { const a = q[i] || 0, w = z[i] || 0; no('interlacing', (z[i + 1] || 0) <= a && (q[i + 1] || 0) <= w); if (i >= 1) no('2s/(i(i-1))', Math.abs(a - w) <= 2 * size / (i * (i + 1)) + 1e-9); } } } } }
console.log(JSON.stringify({ n: [lo, hi], rules, pairs, cycles, rec, bad }));
