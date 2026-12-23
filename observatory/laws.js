/* Law finder. Input: a sequence of [n, value]. A law is accepted only if it was fixed by the EARLIEST usable points
   of the sequence and then predicts every later point exactly. "tests" is the number of points it predicted. */
(function (root) {
  'use strict';
  const gcd = (a, b) => { while (b) [a, b] = [b, a % b]; return Math.abs(a); };
  const v2 = n => { let k = 0; while (n % 2 === 0) { n /= 2; k++; } return k; }, odd = n => { while (n % 2 === 0) n /= 2; return n; };
  function ord2(m, pm) { m = odd(m); if (m === 1) return 1; let x = 2 % m, k = 1; while (x !== 1 && !(pm && x === m - 1)) { x = x * 2 % m; k++; } return k; }
  const phi = n => { let r = n; for (let p = 2, m = n; m > 1; p++) { if (p * p > m) p = m; if (m % p === 0) { r -= r / p; while (m % p === 0) m /= p; } } return r; };
  const tau = n => { let c = 0; for (let i = 1; i * i <= n; i++) if (n % i === 0) c += i * i === n ? 1 : 2; return c; };
  const ARITH = { 'v2(n)': v2, 'odd(n)': odd, 'ord2(n)': n => ord2(n, false), 'ord±2(n)': n => ord2(n, true), 'phi(n)': phi, 'tau(n)': tau, 'floor(log2 n)': n => Math.floor(Math.log2(n) + 1e-12), 'floor(sqrt n)': n => Math.floor(Math.sqrt(n) + 1e-12), 'floor((sqrt(8n+1)-1)/2)': n => Math.floor((Math.sqrt(8 * n + 1) - 1) / 2 + 1e-12) };
  /* Newton interpolation on an arithmetic progression, evaluated by finite differences (exact while values stay below 2^53) */
  function predict(pts, x) { const n = pts.length, D = [pts.map(p => p[1])]; for (let k = 1; k < n; k++) D.push(D[k - 1].slice(1).map((v, i) => v - D[k - 1][i])); const t = (x - pts[0][0]) / (pts[1] ? pts[1][0] - pts[0][0] : 1); let c = 1, s = 0; for (let k = 0; k < n; k++) { s += c * D[k][0]; c = c * (t - k) / (k + 1); } return s; }
  function lagrange(F, x) { let s = 0; for (let i = 0; i < F.length; i++) { let t = F[i][1]; for (let j = 0; j < F.length; j++) if (j !== i) t *= (x - F[j][0]) / (F[i][0] - F[j][0]); s += t; } return s; }
  function coeffs(pts) { /* rational coefficients, lowest degree first, as [num,den] strings */
    const n = pts.length, M = pts.map(([x, y]) => { const r = []; for (let j = 0; j < n; j++) r.push([BigInt(x) ** BigInt(j), 1n]); r.push([BigInt(y), 1n]); return r; });
    const g = (a, b) => { a = a < 0n ? -a : a; b = b < 0n ? -b : b; while (b) [a, b] = [b, a % b]; return a; }, nz = ([p, q]) => { const d = g(p, q) || 1n; if (q < 0n) { p = -p; q = -q; } return [p / d, q / d]; };
    const mul = (a, b) => nz([a[0] * b[0], a[1] * b[1]]), sub = (a, b) => nz([a[0] * b[1] - b[0] * a[1], a[1] * b[1]]), inv = a => [a[1], a[0]];
    for (let c = 0; c < n; c++) { let p = c; while (M[p][c][0] === 0n) p++; [M[c], M[p]] = [M[p], M[c]]; const iv = inv(M[c][c]); M[c] = M[c].map(v => mul(v, iv)); for (let r = 0; r < n; r++) if (r !== c && M[r][c][0] !== 0n) { const f = M[r][c]; M[r] = M[r].map((v, j) => sub(v, mul(f, M[c][j]))); } }
    return M.map(r => r[n]); }
  function show(co, v) { v = v || 'n'; const t = []; for (let j = co.length - 1; j >= 0; j--) { const [p, q] = co[j]; if (p === 0n) continue; const a = p < 0n ? -p : p, x = j === 0 ? '' : j === 1 ? v : v + '^' + j; t.push([p < 0n ? '-' : '+', (a === 1n && q === 1n && j ? '' : a + (q === 1n ? '' : '/' + q)) + x]); } return t.length ? t.map(([s, b], i) => (i ? ' ' + s + ' ' : s === '-' ? '-' : '') + b).join('') : '0'; }
  function find(seq, opt) {
    opt = opt || {}; const minTests = opt.minTests || 2, MAXD = opt.maxDegree === undefined ? 4 : opt.maxDegree; let best = null;
    if (seq.length < 6) return null;
    for (const skip of [0, Math.floor(seq.length * .15), Math.floor(seq.length * .33)]) {
      const S = seq.slice(skip); 
      for (const m of [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 12]) for (let deg = 0; deg <= MAXD; deg++) {
        const cost = m * (deg + 1); if (best && best.cost <= cost) continue;
        const cls = new Map(); for (const p of S) { const r = p[0] % m; if (!cls.has(r)) cls.set(r, []); cls.get(r).push(p); }
        let ok = true, tests = 0, least = 1e9; for (const L of cls.values()) { if (L.length < deg + 1 + minTests) { ok = false; break; } const F = L.slice(0, deg + 1); for (let i = deg + 1; i < L.length && ok; i++) { if (Math.abs(predict(F, L[i][0]) - L[i][1]) > 1e-6 * Math.max(1, Math.abs(L[i][1]) * 1e-6)) ok = false; } tests += L.length - deg - 1; least = Math.min(least, L.length - deg - 1); if (!ok) break; }
        /* a fit must predict at least as many points as it has free parameters */
        if (ok && tests >= cost) best = { kind: 'quasi-polynomial', period: m, degree: deg, cost, tests, least, from: S[0][0], to: S[S.length - 1][0], forms: [...cls.entries()].sort((a, b) => a[0] - b[0]).map(([r, L]) => [r, show(coeffs(L.slice(0, deg + 1)))]) };
      }
      if (best) break;
    }
    /* polynomials in q, the odd part of n, with odd and even n allowed separate forms */
    if (!best || best.cost > 4) for (const skip of [0, Math.floor(seq.length * .15)]) { let done = false;
      for (const m of [1, 3, 4]) { for (let deg = 1; deg <= 4 && !done; deg++) for (const split of [0, 1]) {
        const cost = m * (deg + 1) * (split + 1) + 1; if (best && best.cost <= cost) continue;
        const cls = new Map(); for (const [n, v] of seq.slice(skip)) { const q = odd(n), r = (split ? (n % 2 ? 'n odd' : 'n even') : 'all n') + (m > 1 ? `, q≡${q % m} mod ${m}` : ''); if (!cls.has(r)) cls.set(r, []); cls.get(r).push([q, v]); }
        let ok = true, tests = 0, least = 1e9; const forms = []; for (const [r, L] of cls) { const F = []; for (const p of L) if (F.length <= deg && !F.some(z => z[0] === p[0])) F.push(p); if (F.length <= deg || L.length < deg + 1 + minTests) { ok = false; break; } for (const [x, y] of L) if (Math.abs(lagrange(F, x) - y) > 1e-6 * Math.max(1, Math.abs(y) * 1e-4)) { ok = false; break; } if (!ok) break; tests += L.length - deg - 1; least = Math.min(least, L.length - deg - 1); forms.push([r, show(coeffs(F), 'q')]); }
        if (ok && tests >= cost) { best = { kind: 'odd-part', period: cls.size, degree: deg, cost, tests, least, from: seq[skip][0], to: seq[seq.length - 1][0], forms }; done = true; } } if (done) break; } if (done) break; }
    for (const [name, g] of Object.entries(ARITH)) for (const skip of [0, Math.floor(seq.length * .15)]) {
      const S = seq.slice(skip); if (best && best.cost <= 3) break; const G = S.map(p => g(p[0])); const j = G.findIndex(v => v !== G[0]); if (j < 0 || new Set(G).size < 4) continue;
      const a = (S[j][1] - S[0][1]) / (G[j] - G[0]), c = S[0][1] - a * G[0]; if (a === 0 || !S.every((p, i) => Math.abs(a * G[i] + c - p[1]) < 1e-9)) continue;
      best = { kind: 'arithmetic', period: 1, degree: 1, cost: 3, tests: S.length - 2, least: S.length - 2, from: S[0][0], to: S[S.length - 1][0], forms: [[0, `${a === 1 ? '' : a === -1 ? '-' : a + '·'}${name}${c ? (c > 0 ? ' + ' : ' - ') + Math.abs(c) : ''}`]] }; break;
    }
    return best;
  }
  const api = { find, ARITH, gcd, ord2, v2, odd, show, coeffs, predict }; if (typeof module !== 'undefined') module.exports = api; else root.ObsLaws = api;
})(this);
