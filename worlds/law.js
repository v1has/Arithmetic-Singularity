// The law: sort the digits, subtract the reverse. Written for the gaps between opposite sorted digits, divided by the base, so it also runs between whole numbers.
//   e  = 1/base (0.1 is base ten, 0 is an endless base)
//   mu = the middle digit: 0 means none (four or six digits), 1 means the highest digit (five or seven digits); between them is our own continuation
// At whole numbers of base 1/e and mu = 0 or 1 this is exactly Kaprekar's routine, borrows included (test/law.test.js).
const Law = {
  // g: gaps, largest first. Returns the next gaps; with J, also the matrix of the step (rows = new gaps).
  step(g, e, mu, J) {
    const n = g.length, v = g.map((x, i) => ({ v: x, i, s: 1 })), w = g.map((x, i) => ({ v: 1 - x - (i ? e : 0), i, s: -1 })).reverse();
    v[n - 1].v -= e; for (let i = n - 1; i > 0; i--) if (v[i].v < -1e-9) { v[i].v += 1; v[i - 1].v -= e } // a borrow travels left
    if (v[0].v < -1e-9) { if (J) for (const r of J) r.fill(0); return g.map(() => 0) }                  // all digits equal: everything becomes 0
    const a = v.concat(w); if (mu > .001) a.push({ v: (1 - e) * (.5 + mu / 2), i: 0, s: 0 }); a.sort((p, q) => q.v - p.v); const L = a.length - 1;
    return g.map((_, i) => { const p = a[i], q = a[L - i]; if (J) { J[i].fill(0); J[i][p.i] += p.s; J[i][q.i] -= q.s } return p.v - q.v })
  },
  // any point of space -> the sorted corner cell, by mirrors at whole numbers and between the axes. M receives the signed permutation.
  fold(p, M) {
    const a = p.map((x, i) => { const t = ((x + 1) % 2 + 2) % 2 - 1; return { v: Math.abs(t), i, s: t < 0 ? -1 : 1 } }).sort((x, y) => y.v - x.v);
    if (M) a.forEach((x, r) => { M[r].fill(0); M[r][x.i] = x.s }); return a.map(x => x.v)
  },
  mat: n => [...Array(n)].map(() => Array(n).fill(0)),
  mul: (A, B) => A.map(r => B[0].map((_, j) => r.reduce((s, x, k) => s + x * B[k][j], 0))),
  norm(A) { let v = A.map((_, i) => 1 + .37 * i), l = 0; for (let k = 0; k < 14; k++) { const u = A.map(r => r.reduce((s, x, j) => s + x * v[j], 0)), t = A[0].map((_, j) => A.reduce((s, r, i) => s + r[j] * u[i], 0)); l = Math.hypot(...t); if (!l) return 0; v = t.map(x => x / l) } return Math.sqrt(l) },
  // how much k steps can stretch a distance, k = 0..K (largest over samples): the safe step for walking through the carved space
  stretch(dim, e, mu, K, tries = 260) {
    const out = Array(K + 1).fill(1), J = this.mat(dim); let s = 7; const rnd = () => (s = s * 16807 % 2147483647) / 2147483647;
    for (let i = 0; i < tries; i++) { let g = this.fold(Array.from({ length: dim }, rnd)), A = this.mat(dim); A.forEach((r, j) => r[j] = 1); for (let k = 1; k <= K; k++) { g = this.step(g, e, mu, J); A = this.mul(J, A); out[k] = Math.max(out[k], this.norm(A)) } }
    return out.map((x, i) => i ? x * 1.03 : 1)
  },
  // the place that the law leaves alone, nearest to where it was: 6174 and 631764 in base ten
  rest(g, e, mu) {
    const n = g.length; for (let t = 0; t < 12; t++) { const J = this.mat(n), y = this.step(g, e, mu, J), A = J.map((r, i) => [...r.map((x, j) => (i == j) - x), y[i] - r.reduce((s, x, j) => s + x * g[j], 0)]);
      for (let i = 0; i < n; i++) { let p = i; for (let r = i; r < n; r++) if (Math.abs(A[r][i]) > Math.abs(A[p][i])) p = r; [A[i], A[p]] = [A[p], A[i]]; if (Math.abs(A[i][i]) < 1e-6) return null; for (let r = 0; r < n; r++) if (r != i) { const f = A[r][i] / A[i][i]; for (let c = i; c <= n; c++) A[r][c] -= f * A[i][c] } }
      const x = A.map((r, i) => r[n] / r[i]); if (x.some(v => v < 0 || v > 1)) return null; if (Math.hypot(...x.map((v, i) => v - g[i])) < 1e-9) return x; g = x }
    return null
  },
  kaprekar(s) { const n = s.length, d = [...s].sort(); return String(+d.slice().reverse().join('') - +d.join('')).padStart(n, '0') },
  gaps(s) { const d = [...s].map(Number).sort((a, b) => b - a), m = d.length >> 1; return Array.from({ length: m }, (_, i) => (d[i] - d[d.length - 1 - i]) / 10) },
  // the same law for the graphics card
  glsl: `
uniform float E,Mu;
#define S(a,b){float t_=max(a,b);b=min(a,b);a=t_;}
float mid(){return (1.-E)*(.5+Mu*.5);}
vec2 tri2(vec2 p){p=abs(mod(p+1.,2.)-1.);S(p.x,p.y)return p;}
vec3 tri3(vec3 p){p=abs(mod(p+1.,2.)-1.);S(p.x,p.y)S(p.y,p.z)S(p.x,p.y)return p;}
vec2 law2(vec2 g){float a=g.x,b=g.y-E,c=1.-E-g.y,d=1.-g.x;if(b<-1e-6){b+=1.;a-=E;}if(a<-1e-6)return vec2(0);
 S(a,b)S(c,d)S(a,c)S(b,d)S(b,c)
 if(Mu>.001){float m=mid();S(m,d)S(c,m)S(b,c)S(a,b)return vec2(a-d,b-m);}
 return vec2(a-d,b-c);}
vec3 law3(vec3 g){float a=g.x,b=g.y,c=g.z-E,d=1.-E-g.z,f=1.-E-g.y,h=1.-g.x;if(c<-1e-6){c+=1.;b-=E;if(b<-1e-6){b+=1.;a-=E;}}if(a<-1e-6)return vec3(0);
 S(b,c)S(d,f)S(a,h)S(a,b)S(c,d)S(f,h)S(b,c)S(d,f)S(a,b)S(c,d)S(f,h)S(b,c)S(d,f)S(a,b)S(c,d)S(f,h)
 if(Mu>.001){float m=mid();S(m,h)S(f,m)S(d,f)S(c,d)S(b,c)S(a,b)return vec3(a-h,b-m,c-f);}
 return vec3(a-h,b-f,c-d);}
`
};
if (typeof module != 'undefined') module.exports = Law;
