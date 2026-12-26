// The hollow: choose a hole. Every number that ever falls into it is cut away; the walls are the numbers that never do. You stand in the cut-away part, so you are always on your way in.
class Hollow {
  constructor(st, law) {
    this.st = st; this.law = law; this.own = null; this.H = [.6, .3, .2]; this.rad = .2; this.N = 8; this.fold = 0; this.key = {}; this.vel = [0, 0, 0]; this.steps = 0;
    this.P3 = st.program(`${Law.glsl}
uniform vec2 R,Jt;uniform vec3 P,H,G,Ink[6];uniform mat3 F;uniform float St[16],Fr,rad,N,ft,cb,fine;out vec4 o;
float gen,dh,go;
// depth inside the cut-away part (positive = open). go = how far it is safe to move: a ball reached across a borrow seam counts only up to the seam. No later ball can be deeper than its own radius, so we stop as soon as that is beaten.
float cut(vec3 p,float px){vec3 g=tri3(p);float A=1.;if(ft>0.){g=tri3(mix(p,law3(g),ft));A=mix(1.,St[1],ft);}
 float m=-9.,seam=9.;gen=0.;go=0.;dh=distance(g,H);
 for(float i=0.;i<N;i++){float L=A*St[int(i)],b=rad/L;if(m>b&&go>=min(m,b))break;if(b<px&&i>1.)break;float d=(rad-(i<1.?dh:distance(g,H)))/L;if(d>m){m=d;gen=i;}go=max(go,min(d,seam));
  if(E>1e-4){float s=abs(g.z-E);if(g.z<E)s=min(s,abs(g.y-E));seam=min(seam,s/L);}g=law3(g);}
 if(cb>0.){float c=cb-distance(p,P);m=max(m,c);go=max(go,c);}return m;}
float rnd(vec2 p){return fract(sin(dot(p,vec2(12.9898,78.233))+Fr*1.618)*43758.5453);}
void main(){vec2 u=((gl_FragCoord.xy+Jt)*2.-R)/min(R.y,R.x*1.25);vec3 d=normalize(F*vec3(u,1.05));float pix=1.6/min(R.y,R.x*1.25);
 float t=0.,m=0.,gl=0.,k=0.,j=rnd(gl_FragCoord.xy);
 float most=fine>.5?240.:80.,hit=fine>.5?.35:.6;for(;k<most;k++){vec3 p=P+d*t;m=cut(p,pix*t);gl+=min(m,.05)*exp(-dh*dh*5200.)*smoothstep(.0,.12,t);if(m<pix*t*hit+2e-5||t>7.)break;t+=max(go,min(m,pix*t*.4+3e-4))*(k<1.?.35+.65*j:1.);}
 vec3 p=P+d*t;float w=pix*t+3e-5;vec2 e=vec2(1,-1)*w*1.2;vec3 q=p-d*w*1.5;
 float a=cut(q+e.xyy,w),a1=dh,b=cut(q+e.yyx,w),b1=dh,c=cut(q+e.yxy,w),c1=dh,f=cut(q+e.xxx,w),f1=dh;
 vec3 n=normalize(e.xyy*a+e.yyx*b+e.yxy*c+e.xxx*f+1e-12),l=-normalize(e.xyy*a1+e.yyx*b1+e.yxy*c1+e.xxx*f1+1e-12);cut(q,w);float far=dh,g0=gen;
 float ao=0.,s=.35+.65*j;float zs=fine>.5?1.:2.;for(float z=zs;z<5.;z+=zs){float r=.035*z*z*.5*s+.004;ao+=clamp(cut(p+n*r,w)/r*1.5,0.,1.);}ao*=.25*zs;
 float lit=pow(max(0.,dot(n,l)*.8+.2),1.3)/(1.+far*far*34.);
 vec3 ink=Ink[int(mod(g0,6.))];float fres=pow(1.-max(0.,dot(n,-d)),4.);
 vec3 nw=n*F;vec3 amb=mix(vec3(.62,.66,.80),vec3(1.08,1.06,1.0),smoothstep(-.9,.9,dot(nw,vec3(.35,.8,-.45))));
 vec3 col=ink*(amb*mix(vec3(.50,.47,.58),vec3(1.),ao)*.86+vec3(1.10,1.0,.80)*lit*.26)+fres*.04*ao;
 col=mix(G,col,exp(-max(0.,t-.3)*.30));col+=vec3(1.,.86,.62)*(1.-exp(-gl*34.));
 col=min(col,1.6);col=mix(col,1.-exp(-col*1.7),smoothstep(.6,1.4,max(col.r,max(col.g,col.b))));o=vec4(col,1);}`);
    this.home(true); this.relaw()
  }
  relaw(quick) { const { e, mu } = this.law; this.St = Law.stretch(3, e, mu, 15, quick ? 70 : 260); if (!this.own) { const h = Law.rest(this.H, e, mu) || Law.rest([.6, .33, .2], e, mu); if (h) this.move(h) } this.clearing(); this.st.touch() }
  move(h) { const d = h.map((x, i) => x - this.H[i]); this.H = h; this.P = this.P.map((x, i) => x + d[i]) }
  home(first) { this.P = [this.H[0] + .05, this.H[1] - .02, this.H[2] - .1]; this.F = [[.8, 0, -.6], [-.12, .98, -.16], [.588, .2, .784]]; this.square(); this.clearing(); this.st.touch() }
  square() { const [a, b, c] = this.F, dot = (x, y) => x[0] * y[0] + x[1] * y[1] + x[2] * y[2], nr = v => { const l = Math.hypot(...v) || 1; return v.map(x => x / l) }; const less = (v, ...w) => { for (const q of w) { const k = dot(v, q); v = v.map((x, i) => x - k * q[i]) } return v }, pick = (v, ...w) => { for (const q of [v, [0, 1, 0], [1, 0, 0], [0, 0, 1]]) { const y = less(q, ...w); if (Math.hypot(...y) > 1e-3) return nr(y) } }; const f = pick(c), u = pick(b, f), r = pick(a, f, u); this.F = [r, u, f] }
  cut(p) { if (!this.St) return .1; let g = Law.fold(p), m = -9; for (let i = 0; i < this.N; i++) { m = Math.max(m, (this.rad - Math.hypot(...g.map((x, k) => x - this.H[k]))) / this.St[i]); g = Law.step(g, this.law.e, this.law.mu) } return m }
  // if a change of the law has closed the wall around you, you are set down in the hole
  clearing() { if (this.St && this.cut(this.P) < .001) { this.P = this.H.map((x, i) => x + [.03, -.02, -.05][i]) } }
  // steps until you are in the hole
  due(p = this.P) { let g = Law.fold(p); for (let i = 0; i < 16; i++) { if (Math.hypot(...g.map((x, k) => x - this.H[k])) < this.rad) return i; g = Law.step(g, this.law.e, this.law.mu) } return Infinity }
  turn(x, y, z = 0) { this.to = null; const F = this.F, rot = (a, b, t) => { const c = Math.cos(t), s = Math.sin(t); for (let i = 0; i < 3; i++) { const u = F[a][i], v = F[b][i]; F[a][i] = u * c - v * s; F[b][i] = u * s + v * c } }; rot(0, 2, x); rot(1, 2, y); rot(0, 1, z); this.square(); this.st.touch() }
  go(v, dt) { const c = Math.max(this.cut(this.P), 2e-4), s = Math.min(c, .12) * dt * 2.1; let q = this.P.map((x, i) => x + s * (this.F[0][i] * v[0] + this.F[1][i] * v[1] + this.F[2][i] * v[2])); if (this.cut(q) < Math.min(.004, c * .5)) { const e = c * .05 + 1e-5, g = [0, 1, 2].map(i => { const a = [...q], b = [...q]; a[i] += e; b[i] -= e; return this.cut(a) - this.cut(b) }), l = Math.hypot(...g) || 1; q = q.map((x, i) => x + g[i] / l * s * 1.1); if (this.cut(q) < 1e-4) return } this.P = q; this.st.touch() }
  // apply the law to yourself: space creases along its mirrors until you stand where your number goes
  obey(done) { if (this.busy) return; const d = this.due(); if (d == 0) { if (this.own) return done?.('held'); this.dive = true } this.busy = { t: 0, d, done } }
  land() { const J = Law.mat(3), M = Law.mat(3), g = Law.fold(this.P, M), y = Law.step(g, this.law.e, this.law.mu, J), A = Law.mul(J, M); this.P = y; this.F = this.F.map(c => A.map(r => r[0] * c[0] + r[1] * c[1] + r[2] * c[2])); const l = Math.hypot(...this.F[2]) || 1, bent = this.F.map(c => c.map(x => x / l)); this.square(); this.to = this.F; if (Law.norm(this.F.map((c, k) => c.map((x, i) => x - bent[k][i]))) < 1.2) this.F = bent; this.fold = 0; this.steps++ } // the view stays bent exactly as the step bent it, then relaxes
  // set down somewhere worth looking at: a few tiny pictures from random places, and the one with the most varied colours is kept
  scatter(lo = 1, hi = 5, tries = 9) {
    let best = -1, keep; const w = 40, h = 26; for (let i = 0, got = 0; i < 900 && got < tries; i++) { const p = [Math.random(), Math.random(), Math.random()], k = this.due(p), c = this.cut(p); if (k < lo || k > hi || c < .018) continue; got++; this.P = p; this.turn(Math.random() * 6.3, Math.random() * 1.6 - .8);
      const o = this.st.probe(this.P3, this.u(), w, h), n = new Map; let near = 0, flat = 0; for (let j = 0; j < w * h; j++) { const r = o[4 * j], g = o[4 * j + 1], b = o[4 * j + 2], q = (r >> 6) * 16 + (g >> 6) * 4 + (b >> 6); n.set(q, (n.get(q) || 0) + 1); if (j % w && Math.abs(r - o[4 * j - 4]) + Math.abs(g - o[4 * j - 3]) + Math.abs(b - o[4 * j - 2]) > 60) near++ }
      let s = 0; for (const v of n.values()) s -= v / (w * h) * Math.log(v / (w * h)); s -= Math.abs(near / (w * h) - .16) * 5; if (s > best) { best = s; keep = [this.P, this.F.map(r => [...r])] } }
    if (keep) [this.P, this.F] = keep; this.st.touch(); return best
  }
  frame(now) {
    const dt = Math.min(.05, (now - (this.last || now)) / 1000); this.last = now; const k = this.key, v = [(k.r || 0) - (k.l || 0), (k.u || 0) - (k.d || 0), (k.f || 0) - (k.b || 0)];
    if (this.to) { let d = 0; const a = 1 - Math.exp(-dt * 7); this.F = this.F.map((c, k) => c.map((x, i) => { const y = this.to[k][i] - x; d = Math.max(d, Math.abs(y)); return x + y * a })); if (d < .004 || this.busy) { this.F = this.to; this.to = null } this.st.touch() }
    if (this.busy) { const b = this.busy; if (this.dive && !this.fold) { const h = Law.fold(this.P).map((x, i) => x - this.H[i]), l = Math.hypot(...h); if (l > 1e-4) { const M = Law.mat(3); Law.fold(this.P, M); const back = [0, 1, 2].map(i => M.reduce((s, r, j) => s + r[i] * h[j], 0)); this.P = this.P.map((x, i) => x - back[i] * Math.min(1, dt * 5)); this.st.touch(); if (l > 2e-3) return this.draw(now) ; this.P = this.P.map((x, i) => x - back[i]) } }
      b.t += dt / (this.calm ? .5 : 1.5); const t = Math.min(1, b.t); this.fold = t * t * (3 - 2 * t) || 1e-6; this.st.touch(); if (t >= 1) { this.land(); this.busy = null; this.dive = false; b.done?.() } }
    else if (v.some(x => x)) this.go(v, dt); else if (this.drift) this.go([0, 0, .35], dt);
    return this.draw(now)
  }
  u() { return { E: this.law.e, Mu: this.law.mu, P: this.P, H: this.H, G: this.haze, Ink: this.inks, F: this.F.flat(), St: this.St, rad: this.rad, N: this.N, ft: this.fold, cb: this.fold ? .05 * Math.sin(Math.PI * Math.min(1, this.fold * 1.0)) + 1e-4 : 0 } }
  draw(now) { return this.st.frame(now, this.P3, () => this.u(), () => { }, true) }
}
