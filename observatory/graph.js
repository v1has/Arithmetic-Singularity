/* The portrait of one finite map x -> next[x]. Everything is exact and O(N). Shared by Node and the browser. */
(function (root) {
  'use strict';
  const mix = (a, b) => { a = Math.imul(a ^ (a >>> 16) ^ b, 0x45d9f3b); a = Math.imul(a ^ (a >>> 15), 0x2c1b3c6d); return (a ^ (a >>> 13)) | 0; };
  function portrait(next, opt) {
    const N = next.length, deg = new Int32Array(N), order = new Int32Array(N);
    for (let i = 0; i < N; i++) { const t = next[i]; if (!(t >= 0 && t < N)) throw new Error('map leaves its state space at ' + i); deg[t]++; }
    let image = 0, qh = 0, qt = 0; const indeg = opt && opt.keep ? deg.slice() : null;
    for (let i = 0; i < N; i++) if (deg[i]) image++; else order[qt++] = i;
    /* peel the trees: every state leaves the queue after all its ancestors, so tree hashes can be summed on the way */
    const A = new Int32Array(N).fill(17), B = new Int32Array(N).fill(91);
    while (qh < qt) { const u = order[qh++], v = next[u]; A[v] = (A[v] + mix(A[u], 0x1234567)) | 0; B[v] = (B[v] + mix(B[u], 0x7654321)) | 0; if (--deg[v] === 0) order[qt++] = v; }
    const cyc = new Int32Array(N).fill(-1), depth = new Int32Array(N), periods = [], heads = [];
    let ha = 0, hb = 0;
    for (let s = 0; s < N; s++) {
      if (!deg[s] || cyc[s] >= 0) continue;
      const c = periods.length, loop = []; let u = s;
      while (cyc[u] < 0) { cyc[u] = c; loop.push(u); u = next[u]; }
      periods.push(loop.length); heads.push(s);
      /* least rotation (Booth) makes the cycle hash independent of the starting point */
      const L = loop.length, at = i => A[loop[i % L]], bt = i => B[loop[i % L]]; let i = 0, j = 1, k = 0;
      while (i < L && j < L && k < L) { const x = at(i + k), y = at(j + k), p = bt(i + k), q = bt(j + k); if (x === y && p === q) { k++; continue; } if (x > y || (x === y && p > q)) i += k + 1; else j += k + 1; if (i === j) j++; k = 0; }
      const r = Math.min(i, j); let ca = L, cb = ~L; for (k = 0; k < L; k++) { ca = mix(ca, at(r + k)); cb = mix(cb, bt(r + k)); }
      ha = (ha + mix(ca, 5)) | 0; hb = (hb + mix(cb, 9)) | 0;
    }
    const basin = new Float64Array(periods.length); let sum = 0, maxDepth = 0;
    for (let i = qt - 1; i >= 0; i--) { const u = order[i], v = next[u]; depth[u] = depth[v] + 1; cyc[u] = cyc[v]; if (depth[u] > maxDepth) maxDepth = depth[u]; sum += depth[u]; }
    for (let i = 0; i < N; i++) basin[cyc[i]]++;
    const sorted = Array.from(basin).sort((a, b) => a - b), C = periods.length; let f = 0, P = 0; for (const p of periods) { if (p === 1) f++; if (p > P) P = p; }
    let H = 0; for (const x of basin) H -= x / N * Math.log2(x / N);
    const out = { N, image, eden: N - image, recurrent: N - qt, cycles: C, fixed: f, maxPeriod: P, maxDepth, meanDepth: sum / N, basinMax: sorted[C - 1], basinMin: sorted[0], basinMin2: C > 1 ? sorted[1] : sorted[0], fateBits: H, hash: (ha >>> 0).toString(16) + '.' + (hb >>> 0).toString(16) };
    if (opt && opt.keep) Object.assign(out, { depth, cyc, periods, heads, basin, indeg });
    return out;
  }
  /* the same map restricted to its image, relabelled */
  function restrict(next) { const N = next.length, id = new Int32Array(N).fill(-1); let k = 0; const L = []; for (let i = 0; i < N; i++) if (id[next[i]] < 0) { id[next[i]] = k++; L.push(next[i]); } const o = new Int32Array(k); for (let i = 0; i < k; i++) o[i] = id[next[L[i]]]; return o; }
  const api = { portrait, restrict }; if (typeof module !== 'undefined') module.exports = api; else root.ObsGraph = api;
})(this);
