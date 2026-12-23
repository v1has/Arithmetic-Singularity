/* Exact Kaprekar arithmetic in "charge space". No rendering here, no floating-point dynamics:
   every successor is computed with integer digits and explicit borrows, then sorted. */
(function (root) {
  'use strict';
  const FACT = [1, 1, 2, 6, 24, 120, 720, 5040, 40320, 362880];

  function chargeOfDigits(digits) {
    const s = [...digits].sort((p, q) => q - p), d = s.length, g = [];
    for (let i = 0; i < d >> 1; i++) g.push(s[i] - s[d - 1 - i]);
    return g;
  }
  /* digits of K(n), most significant first, from the gaps alone */
  function kDigits(g, d, b) {
    const m = d >> 1, raw = new Array(d).fill(0);
    for (let i = 0; i < m; i++) { raw[i] = g[i]; raw[d - 1 - i] = -g[i]; }
    let c = 0;
    for (let i = d - 1; i >= 0; i--) { let v = raw[i] + c; c = 0; if (v < 0) { v += b; c = -1; } raw[i] = v; }
    return raw;
  }
  /* exact count of d-digit strings (leading zeros allowed) with gap vector g */
  function weight(g, d, b) {
    const m = g.length, F = FACT; let tot = 0;
    (function rec(i, top, bot, den, cnt) {
      if (i === m) {
        const r = g[m - 1];
        if (r === 0) tot += cnt * F[d] / (den * F[top + bot + (d & 1)]);
        else if (d & 1) tot += cnt * F[d] / den * (1 / (F[top + 1] * F[bot]) + 1 / (F[top] * F[bot + 1]) + (r - 1) / (F[top] * F[bot]));
        else tot += cnt * F[d] / (den * F[top] * F[bot]);
        return;
      }
      const k = g[i - 1] - g[i];
      if (k === 0) return rec(i + 1, top + 1, bot + 1, den, cnt);
      rec(i + 1, top + 1, 1, den * F[bot], cnt);
      rec(i + 1, 1, bot + 1, den * F[top], cnt);
      if (k > 1) rec(i + 1, 1, 1, den * F[top] * F[bot], cnt * (k - 1));
    })(1, 1, 1, 1, b - g[0]);
    return tot;
  }

  /* Build the whole universe for d digits in base b. */
  function build(d, b) {
    const m = d >> 1, size = Math.pow(b, m), pos = new Int32Array(size).fill(-1), list = [];
    const g = new Array(m).fill(0);
    (function rec(i, max, key) {
      if (i === m) { pos[key] = list.length / m; for (let j = 0; j < m; j++) list.push(g[j]); return; }
      for (let x = 0; x <= max; x++) { g[i] = x; rec(i + 1, x, key * b + x); }
    })(0, b - 1, 0);
    const G = Uint16Array.from(list), N = G.length / m, next = new Int32Array(N), W = new Float64Array(N);
    const raw = new Int32Array(d), gg = new Array(m);
    for (let s = 0; s < N; s++) {
      raw.fill(0);
      for (let i = 0; i < m; i++) { const x = gg[i] = G[s * m + i]; raw[i] = x; raw[d - 1 - i] = -x; }
      let c = 0;
      for (let i = d - 1; i >= 0; i--) { let v = raw[i] + c; c = 0; if (v < 0) { v += b; c = -1; } raw[i] = v; }
      for (let i = 1; i < d; i++) { const v = raw[i]; let j = i - 1; while (j >= 0 && raw[j] < v) { raw[j + 1] = raw[j]; j--; } raw[j + 1] = v; }
      let key = 0; for (let i = 0; i < m; i++) key = key * b + raw[i] - raw[d - 1 - i];
      next[s] = pos[key]; W[s] = weight(gg, d, b);
    }
    /* depth = steps until a cycle is reached; fate = which cycle */
    const depth = new Int32Array(N).fill(-1), fate = new Int32Array(N).fill(-1), cycles = [], mark = new Int32Array(N);
    let maxDepth = 0;
    for (let s = 0; s < N; s++) {
      if (depth[s] >= 0) continue;
      const path = []; let u = s;
      while (depth[u] < 0 && !mark[u]) { mark[u] = path.length + 1; path.push(u); u = next[u]; }
      if (depth[u] < 0) { const loop = path.splice(mark[u] - 1); for (const v of loop) { depth[v] = 0; fate[v] = cycles.length; } cycles.push(loop); }
      for (let i = path.length - 1; i >= 0; i--) { const v = path[i], n = next[v]; depth[v] = depth[n] + 1; fate[v] = fate[n]; if (depth[v] > maxDepth) maxDepth = depth[v]; }
    }
    const total = Math.pow(b, d), caught = new Float64Array(cycles.length);
    for (let s = 0; s < N; s++) caught[fate[s]] += W[s];
    /* entropy of the ensemble of all b^d numbers after each step; H[0] is the raw number */
    const H = [d * Math.log2(b), entropy(W, total)], occ = [N]; let M = W;
    for (let t = 0; t < maxDepth; t++) { M = push(M, next); H.push(entropy(M, total)); let k = 0; for (let s = 0; s < N; s++) if (M[s] > 0) k++; occ.push(k); }
    return { d, b, m, N, G, pos, next, W, depth, fate, cycles, caught, maxDepth, H, occ, total };
  }
  function entropy(M, tot) { let h = 0; for (let i = 0; i < M.length; i++) if (M[i] > 0) { const p = M[i] / tot; h -= p * Math.log2(p); } return h; }
  function push(M, next) { const R = new Float64Array(M.length); for (let i = 0; i < M.length; i++) R[next[i]] += M[i]; return R; }
  function siteOf(U, g) { let k = 0; for (const x of g) k = k * U.b + x; return U.pos[k]; }
  function factor(n) { const f = []; for (let p = 2; p * p <= n; p++) while (n % p === 0) { f.push(p); n /= p; } if (n > 1) f.push(n); return f; }

  const api = { chargeOfDigits, kDigits, weight, build, push, entropy, siteOf, factor };
  if (typeof module !== 'undefined') module.exports = api; else root.Engine = api;
})(typeof self !== 'undefined' ? self : this);
