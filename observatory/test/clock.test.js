const C = require('../clock'), A = require('assert'), { predicted, build } = require('../research/clocks_check'), G = require('../graph');
/* counters never rise and universes settle, for every preset */
for (const L of C.LAWS) { const law = C.makeLaw(C.lawArray(L.d)); for (const n of [7, 20, 45, 90]) for (let s = 1; s < 12; s++) { const u = C.universe(law, C.scatter(law, n, s, 2.5)); A.equal(u.counters.length, n); for (let t = 0; t < 300; t++) { C.step(u); for (const c of u.counters) A(c.fell >= 0, 'a counter rose'); A.equal(u.counters.length, n); } const f = C.fate(C.scatter(law, n, s, 2.5), law); A(f, 'no cycle'); } A(C.test(C.CLAIMS[0], law, 30, 20).ok, L.id + ' does not settle'); }
/* fast lane agrees with the visible one */
{ const law = C.makeLaw(C.lawArray(C.LAWS[1].d), .5, 3), cs = C.scatter(law, 40, 5), u = C.universe(law, cs); let a = C.pack(cs); for (let t = 0; t < 500; t++) { C.step(u); a = C.next(a, law); A.deepEqual(C.pack(u.counters), a); } }
/* recurring() against brute force and against the independent enumeration */
{ const r = C.rng(5); let k = 0; while (k < 250) { const n = 2 + Math.floor(r() * 6), d = Array.from({ length: n }, () => 1 + Math.floor(r() * 5)), p = predicted(n, d); if (p === null) continue; const { L, next } = build(n, d); A.equal(C.recurring(d.concat(new Array(5).fill(1)), n), p, d.join() + ' n=' + n); A.equal(G.portrait(next).recurrent, p); k++; } }
/* published counter-example of Eriksson, Jonsson and Sjostrand: L = {1,4}, n = 11 has a fixed point and a 4-cycle with births 6,5,6,4 */
{ const g = [0]; let s = 0; const d = [0]; for (let p = 1; p <= 11; p++) { if (p === 1 || p === 4) s++; g.push(p - s); d.push(g[p] === g[p - 1] ? 1 : 1 + d[g[p]]); } const law = C.makeLaw(d.slice(1)), seen = new Set(); for (let q = 1; q < 200; q++) { const f = C.fate(C.scatter(law, 11, q, 2), law); seen.add(f.period + ':' + f.min + '-' + f.max); } A(seen.has('4:4-6')); A(seen.has('1:5-5')); }
/* searches return laws that really do what was asked */
{ const g = C.GOALS[0], h = C.search(g, 30, 40, 1, 4000); A(h && C.fate(C.scatter(C.makeLaw(h.d), 40, h.seed, 2.5), C.makeLaw(h.d)).period === 30); }
console.log('clock tests ok');
