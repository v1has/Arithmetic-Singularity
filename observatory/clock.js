/* Clock universes. Counters arrive at a gate; the c that arrive together are numbered 1..c; number j comes back after d[j-1] ticks.
   Optional law-breaking: for chosen batch sizes c the delays are an unrelated list. No dependencies; shared by the page and the tests. */
(function (root) {
  'use strict';
  const rng = s => () => { s = (s + 0x6D2B79F5) | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
  const gcd = (a, b) => { while (b) [a, b] = [b, a % b]; return a; };
  const v2 = j => { let k = 0; while (j % 2 === 0) { j /= 2; k++; } return k; };
  const LEVELS = 48, MAXD = 32;
  const LAWS = [
    { id: 'cone', name: 'Bulgarian solitaire', d: j => j, about: 'Counter j waits j ticks. The classic card game, known since the 1980s.' },
    { id: 'ruler', name: 'Halving', d: j => v2(j) + 1, about: 'Each heap gives up half of itself, rounded up. The waits follow the marks on a ruler.' },
    { id: 'steps', name: 'Three at a time', d: j => Math.ceil(j / 3), about: 'Each heap gives up to three counters. Levels come in matching threes, so three can move together.' },
    { id: 'even', name: 'Even clocks', d: j => [8, 4, 2, 6][j % 4], about: 'Every wait is even, so no two neighbours can freeze each other. Arrivals swing widely.' },
    { id: 'coprime', name: 'Clashing clocks', d: j => [5, 7, 8, 9][j % 4], about: 'Neighbouring waits share no factor. At most one level can ever stay in motion.' },
    { id: 'vase', name: 'Vase', d: j => Math.min(MAXD, Math.abs(j - 9) + 3), about: 'Long waits at the bottom and top, short in the middle.' },
    { id: 'drum', name: 'Drum', d: j => 9, about: 'Every wait is the same. The only kind of law here that can be run backwards.' }];
  const lawArray = f => Array.from({ length: LEVELS }, (_, i) => Math.max(1, Math.min(MAXD, f(i + 1))));
  /* delays for a batch of c. The law is extended periodically past the drawn levels */
  function makeLaw(d, broken, seed) { const cache = [[]], r0 = broken || 0; return { d, broken: r0, delays(c) { if (!cache[c]) { const r = rng((seed || 1) * 7919 + c * 104729), bad = r() < r0; const top = Math.max(...d.slice(0, 24)); cache[c] = Array.from({ length: c }, (_, i) => bad ? 1 + Math.floor(r() * top) : d[i % d.length]); cache[c].bad = bad; } return cache[c]; } }; }
  /* visible universe: counters keep their identity */
  function universe(law, counters) { return { law, t: 0, falls: 0, counters: counters.map(c => ({ level: c.level, due: c.due, d: c.d, from: c.level, fromD: c.d, fell: 0 })), history: [] }; }
  function step(u) { u.t++; const a = []; for (const c of u.counters) { c.fell = 0; c.from = c.level; c.fromD = c.d; if (--c.due === 0) a.push(c); } a.sort((x, y) => x.level - y.level); const D = u.law.delays(a.length); let falls = 0; const marks = []; a.forEach((c, i) => { c.fell = c.level - (i + 1); if (c.fell) falls++; marks.push(c.fell); c.level = i + 1; c.d = c.due = D[i]; }); u.falls += falls; u.history.push(marks); if (u.history.length > 400) u.history.shift(); return { arrivals: a.length, falls }; }
  function scatter(law, n, seed, spread) { const r = rng(seed), used = new Set(), o = []; let top = 1, room = law.d[0]; while (room < n && top < LEVELS) room += law.d[top++]; top = Math.min(LEVELS, Math.ceil(top * (spread || 2)) + 1); let guard = 0; while (o.length < n && guard++ < 1e5) { const j = 1 + Math.floor(r() * top), d = law.d[j - 1], h = 1 + Math.floor(r() * d), k = j * 1000 + h; if (used.has(k)) continue; used.add(k); o.push({ level: j, due: h, d }); } for (let j = 1; o.length < n && j < 1000; j++) for (let h = 1; h <= law.d[(j - 1) % LEVELS] && o.length < n; h++) if (!used.has(j * 1000 + h)) { used.add(j * 1000 + h); o.push({ level: j, due: h, d: law.d[(j - 1) % LEVELS] }); } return o; }
  /* fast lane: only how many counters are due when */
  const pack = cs => { const a = new Array(MAXD + 1).fill(0); for (const c of cs) a[c.due - 1]++; return a; };
  const next = (a, law) => { const c = a[0], b = a.slice(1); b.push(0); const D = law.delays(c); for (let i = 0; i < c; i++) b[D[i] - 1]++; return b; };
  function fate(cs, law, cap) { cap = cap || 20000; let pw = 1, lam = 1; const s = pack(cs); let T = s, tk = T.join(), h = next(s, law), tot = 0; while (tk !== h.join()) { if (pw === lam) { tk = h.join(); pw *= 2; lam = 0; } h = next(h, law); lam++; if (++tot > cap) return null; } let x = s, y = s; for (let i = 0; i < lam; i++) y = next(y, law); let mu = 0; while (x.join() !== y.join()) { x = next(x, law); y = next(y, law); mu++; } const births = []; let key = null; for (let i = 0; i < lam; i++) { births.push(x[0]); const k = x.join(); if (key === null || k < key) key = k; x = next(x, law); } return { settle: mu, period: lam, births, min: Math.min(...births), max: Math.max(...births), key }; }
  /* the exact number of recurring states: nested families of clock sets (null when the clocks' common turn is too long to enumerate) */
  function recurring(d, n) { let base = 0, from = 0; let total = 0, work = 0; /* full levels at the bottom, then a run of partly filled ones */
    for (from = 0; base <= n && from < d.length; base += d[from], from++) { if (base === n) { total++; continue; } let ok = true;
      (function rec(j, prev, P, left, first) { if (!ok || ++work > 4e5) { ok = false; return; } if (left === 0) { if (!first) total++; return; } if (j >= d.length) return; const D = d[j], T = P * D / gcd(P, D); if (T > 5000) { ok = false; return; } if (D > 20) { if (D > 32) { ok = false; return; } } const res = []; for (let r = 0; r < D; r++) { let g = true; for (let t = r; t < T && g; t += D) if (!prev[t % P]) g = false; if (g) res.push(r); }
        const max = Math.min(left, first ? D - 1 : res.length); if (first) { /* proper non-empty subsets at the first partly filled level */ if (D === 1) return; }
        (function choose(i, picked) { if (!ok) return; if (picked.length && (picked.length < D)) { const X = new Uint8Array(D); picked.forEach(r => X[r] = 1); rec(j + 1, X, D, left - picked.length, false); } if (picked.length === max) return; for (let k = i; k < res.length; k++) { picked.push(res[k]); choose(k + 1, picked); picked.pop(); if (!ok) return; } })(0, []); })(from, new Uint8Array([1]), 1, n - base, true);
      if (!ok) return null; }
    return total; }
  const CLAIMS = [
    { id: 'settle', text: 'It always settles into a rhythm where nobody falls', test: (f, u) => f && f.fallsInCycle === 0 },
    { id: 'rest', text: 'It always comes to complete rest: the same number arrive every tick', test: f => f && f.min === f.max },
    { id: 'one', text: 'Once settled, arrivals never differ by more than one', test: f => f && f.max - f.min <= 1 },
    { id: 'same', text: 'Every start ends in the same rhythm', test: (f, u, first) => f && first && f.key === first.key },
    { id: 'slow', text: 'The rhythm is never longer than the longest wait in use', test: (f, u, first, law) => f && f.period <= Math.max(...law.delays(f.max)) }];
  function trial(law, n, seed) { const cs = scatter(law, n, seed, 2.5), f = fate(cs, law, 6000); if (f) { const u = universe(law, cs); for (let i = 0; i < f.settle + 40 * f.period && i < 4000; i++) step(u); const b = u.falls; for (let i = 0; i < f.period; i++) step(u); f.fallsInCycle = u.falls - b; } return { cs, f }; }
  function test(claim, law, n, runs, from) { let first = null; for (let k = 0; k < runs; k++) { const { cs, f } = trial(law, n, (from || 1) + k); if (!first) first = f; if (!claim.test(f, null, first, law)) return { ok: false, at: k + 1, cs, f }; } return { ok: true, runs }; }
  const GOALS = [
    { id: 'rhythm', text: 'has a rhythm of exactly', unit: 'ticks', value: 30, max: 400, hit: (fs, v) => fs.some(f => f && f.period === v) },
    { id: 'swing', text: 'has arrivals that swing by at least', unit: 'counters', value: 5, max: 40, hit: (fs, v) => fs.some(f => f && f.max - f.min >= v) },
    { id: 'slow', text: 'takes at least this long to settle:', unit: 'ticks', value: 120, max: 2000, hit: (fs, v) => fs.some(f => f && f.settle >= v) },
    { id: 'calm', text: 'comes to rest from every start, with waits of at least', unit: 'ticks', value: 3, max: 9, hit: (fs, v, d, n) => { let s = 0, i = 0; while (s < n) s += d[i++]; return s === n && Math.min(...d.slice(0, i)) >= v && fs.every(f => f && f.min === f.max); } }];
  function search(goal, v, n, seed, tries) { const r = rng(seed); for (let k = 1; k <= tries; k++) { const top = 2 + Math.floor(r() * 15), pal = Array.from({ length: 1 + Math.floor(r() * 5) }, () => 1 + Math.floor(r() * top)), P = 1 + Math.floor(r() * 9), pat = Array.from({ length: P }, () => pal[Math.floor(r() * pal.length)]), d = Array.from({ length: LEVELS }, (_, i) => pat[i % P]); const law = makeLaw(d), fs = []; for (let q = 0; q < 6; q++) fs.push(fate(scatter(law, n, 100 * k + q, 2.5), law, 4000)); if (goal.hit(fs, v, d, n)) { const q = fs.findIndex(f => goal.hit([f], v, d, n)); return { d, tries: k, seed: 100 * k + Math.max(0, q), f: fs[Math.max(0, q)] }; } } return null; }
  const api = { LAWS, CLAIMS, GOALS, LEVELS, MAXD, rng, gcd, lawArray, makeLaw, universe, step, scatter, fate, recurring, trial, test, search, pack, next }; if (typeof module !== 'undefined') module.exports = api; else root.Clock = api;
})(this);
