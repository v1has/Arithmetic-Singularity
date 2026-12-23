/* The combinatorial core of the limit-shape proof, tested for every pick set L (1 in L) on m levels, one counter per inequality.
   A "moving window" (lo, M] is a run of consecutive levels whose delays share a factor >= 2 (the only runs that can move on a cycle).
   g^i is followed only while the level still survives, i.e. for levels with delay > i. (The first version of this test forgot that and
   reported 1,268,508 false violations: levels with delay <= i have already been picked and have no image.) */
const gcd = (a, b) => { while (b) [a, b] = [b, a % b]; return a; };
const m = +process.argv[2] || 19, bad = { longer_than_sigma: 0, images_overlap: 0, window_sum: 0, r_bound: 0 }; let win = 0, worst = 0, worstSum = 0;
for (let b = 0; b < 1 << (m - 1); b++) {
  const g = [0], d = [0], S = [0]; let s = 0; for (let p = 1; p <= m; p++) { if (p === 1 || b >> (p - 2) & 1) s++; g.push(p - s); d.push(g[p] === g[p - 1] ? 1 : 1 + d[g[p]]); S.push(S[p - 1] + d[p]); }
  for (let lo = 0; lo < m; lo++) { let q = 0; for (let M = lo + 1; M <= m; M++) { q = gcd(q, d[M]); if (q < 2) break; win++;
    if (M - lo > M - g[M]) bad.longer_than_sigma++;
    let seen = 0, o = false; for (let j = lo + 1; j <= M; j++) { let u = j; for (let i = 0; i < d[j]; i++) { if (seen >> u & 1) o = true; seen |= 1 << u; u = g[u]; } } if (o) bad.images_overlap++;
    const D = S[M] - S[lo]; worstSum = Math.max(worstSum, D / S[lo]); if (D > 2 * S[lo]) bad.window_sum++;
    for (let k = 1; k <= m; k++) { let r = 0; for (let j = lo + 1; j <= M; j++) if (d[j] > k) r++; if (!r) break; worst = Math.max(worst, r * k * k / S[lo]); if (r * k * k > 2 * S[lo]) bad.r_bound++; } } } }
console.log(`${1 << (m - 1)} laws on ${m} levels, ${win} moving windows; violations`, JSON.stringify(bad), `| worst window sum / S(m) = ${worstSum.toFixed(3)} (bound 2) | worst r K^2 / S(m) = ${worst.toFixed(3)} (bound 2)`);
if (win === 0) process.exit(1); if (Object.values(bad).some(Boolean)) process.exit(1);
