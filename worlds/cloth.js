// The cloth: every place wears the colour of the place it will be in after n steps. Your brush marks a future, so it marks every place that shares it.
class Cloth {
  constructor(st, law) {
    this.st = st; this.law = law; const gl = st.gl; this.C = [.5, .5]; this.Z = .74; this.n = 5; this.ink = 0; this.fall = null; this.undo = [];
    this.paint = Object.assign(document.createElement('canvas'), { width: 1024, height: 1024 }); this.x = this.paint.getContext('2d', { willReadFrequently: true });
    this.tex = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, this.tex); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texStorage2D(gl.TEXTURE_2D, 11, gl.RGBA8, 1024, 1024); for (const [a, b] of [['MIN_FILTER', 'LINEAR_MIPMAP_LINEAR'], ['MAG_FILTER', 'LINEAR'], ['WRAP_S', 'CLAMP_TO_EDGE'], ['WRAP_T', 'CLAMP_TO_EDGE']]) gl.texParameteri(gl.TEXTURE_2D, gl['TEXTURE_' + a], gl[b]);
    const body = `${Law.glsl}
uniform sampler2D T;uniform vec2 R,C,Jt;uniform float Z,n;uniform vec3 G;`;
    this.P = st.program(`${body}
uniform float Fr;out vec4 o;
void main(){vec2 w=C+((gl_FragCoord.xy+Jt)*2.-R)/R.y*Z,p=tri2(w),q=p;float px=2.*Z/R.y,D=clamp(px*.3,2e-5,1e-4);vec2 qx=tri2(w+vec2(D,0)),qy=tri2(w+vec2(0,D));float k=floor(n),f=n-k,h=1.;vec2 c=fract(w*.5);float side=((c.x<.5)==(c.y<.5)?1.:-1.),sh=0.;
 for(float i=0.;i<k;i++){float s=sign((q.x-.5)*(q.y-.5));side*=s;sh+=side*h;h*=.55;q=law2(q);qx=law2(qx);qy=law2(qy);}
 if(f>.001){float u=f*f*(3.-2.*f);q=mix(q,law2(q),u);qx=mix(qx,law2(qx),u);qy=mix(qy,law2(qy),u);}
 float lod=max(0.,log2(max(length(qx-q),length(qy-q))/D*px*1024.+1e-6)-(Fr>0.?3.2:.6));vec4 a=textureLod(T,q,lod);
 vec3 col=G*(1.-a.a)+a.rgb;col*=1.+sh*.022;o=vec4(col,1);}`);
    this.F = st.program(`in vec4 v;out vec4 o;void main(){vec2 p=gl_PointCoord*2.-1.;if(dot(p,p)>1.)discard;o=v;}`, `${body}
uniform vec2 C1,GZ;uniform float Z1,tau,px;out vec4 v;
void main(){int W=int(GZ.x),H=int(GZ.y);vec2 id=vec2(gl_VertexID%W,gl_VertexID/W);id+=fract(sin(vec2(dot(id,vec2(12.98,78.2)),dot(id,vec2(39.3,11.1))))*43758.5)-.5;
 vec2 p=C+((id+.5)/GZ*2.-1.)*vec2(R.x/R.y,1.)*Z,a=p,b=p,q=tri2(p),e=q;for(float i=0.;i<n;i++)e=law2(e);
 float t=min(tau,n+1.),k=floor(t);if(t>0.){a=p;b=q;for(float i=0.;i<k;i++){a=b;b=law2(b);}if(k>n){b=a;}}
 float u=t-k;u=u*u*u*(u*(u*6.-15.)+10.);vec2 s=mix(a,b,u);s+=vec2(-(b-a).y,(b-a).x)*sin(u*3.14159)*.10;
 vec4 c=textureLod(T,e,0.);v=vec4(c.rgb/max(c.a,.01),1);float m=clamp(tau/(n+1.),0.,1.);m=m*m*(3.-2.*m);vec2 cc=mix(C,C1,m);float zz=exp(mix(log(Z),log(Z1),m));
 gl_Position=c.a<.5?vec4(9):vec4((s-cc)/zz*vec2(R.y/R.x,1),0,1);gl_PointSize=px*mix(1.,1.25,m);}`);
    // the page of all futures, with the drawing faint on it: what lands covers it, what stays faint has no past
    this.Q = st.program(`uniform sampler2D T;uniform vec2 R,C;uniform float Z,a;uniform vec3 G;out vec4 o;void main(){vec2 p=C+(gl_FragCoord.xy*2.-R)/R.y*Z;float w=2.*Z/R.y,m=smoothstep(-w,w,min(min(1.-p.x,p.y),(p.x-p.y)*.707));vec4 c=textureLod(T,p,0.);vec3 g=G*mix(1.,.93,m*a);o=vec4(mix(g,c.rgb/max(c.a,.01),c.a*m*a*.20),1);}`);
    this.first(); this.relaw()
  }
  relaw() { this.st.touch() }
  upload() { const gl = this.st.gl; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.tex); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, true); gl.texSubImage2D(gl.TEXTURE_2D, 0, 0, 0, gl.RGBA, gl.UNSIGNED_BYTE, this.paint); gl.generateMipmap(gl.TEXTURE_2D); this.st.touch(); this.changed = true }
  keep() { this.undo.push(this.x.getImageData(0, 0, 1024, 1024)); if (this.undo.length > 6) this.undo.shift() }
  back() { const d = this.undo.pop(); if (d) { this.x.putImageData(d, 0, 0); this.upload() } }
  wipe() { this.keep(); this.x.clearRect(0, 0, 1024, 1024); this.upload() }
  // one brush dab: a round spot where the brush is, seen from n steps later (an ellipse), with its mirror images at the edges of the cell. Where the law squeezes areas to lines the ellipse has no width, so it is given a thread's width, about five thousandths on each side
  dab(g, J, r, ink) {
    const x = this.x; x.fillStyle = x.strokeStyle = ink; x.lineWidth = 11; x.lineJoin = 'round'; for (const sw of [0, 1]) for (const mx of [0, 1, 2]) for (const my of [0, 1, 2]) {
      const m = (k, v) => k == 0 ? [1, 0, v] : k == 1 ? [-1, 0, -v] : [-1, 2, 2 - v], a = m(mx, g[0]), b = m(my, g[1]); let A = [a[0] * J[0][0], a[0] * J[0][1], a[2]], B = [b[0] * J[1][0], b[0] * J[1][1], b[2]]; if (sw) [A, B] = [B, A]; const big = .007 + r * (Math.abs(A[0]) + Math.abs(A[1]) + Math.abs(B[0]) + Math.abs(B[1])); if (A[2] < -big || A[2] > 1 + big || B[2] < -big || B[2] > 1 + big) continue;
      x.beginPath(); for (let k = 0; k < 20; k++) { const c = r * Math.cos(k * Math.PI / 10), d = r * Math.sin(k * Math.PI / 10); x.lineTo(1024 * (A[0] * c + A[1] * d + A[2]), 1024 * (B[0] * c + B[1] * d + B[2])) } x.closePath(); x.fill(); x.stroke() }
  }
  // where a place will be in n steps, and how a small disc around it is bent on the way
  future(p, n = Math.round(this.n)) { let J = Law.mat(2), g = Law.fold(p, J); const K = Law.mat(2); for (let i = 0; i < n; i++) { g = Law.step(g, this.law.e, this.law.mu, K); J = Law.mul(K, J) } return { g, J } }
  // the nib never covers more than 0.035 of the future, or a short stroke would mark every fate there is
  stroke(p, q, w, ink) { const d = Math.hypot(q[0] - p[0], q[1] - p[1]), n = Math.min(240, Math.ceil(d / (Math.min(w, .05 / Math.max(Law.norm(this.future(q).J), .01)) * .5)) || 1); for (let i = p == q ? 0 : 1; i <= n; i++) { const u = [p[0] + (q[0] - p[0]) * i / n, p[1] + (q[1] - p[1]) * i / n], { g, J } = this.future(u), l = Law.norm(J), r = Math.min(w, .035 / Math.max(l, .01)); this.dab(g, J, r, ink) } }
  first() { const I = [[1, 0], [0, 1]], L = (ink, w, ...p) => { for (let i = 0; i + 1 < p.length; i++) { const a = p[i], b = p[i + 1], n = 40; for (let k = 0; k <= n; k++) this.dab([a[0] + (b[0] - a[0]) * k / n, a[1] + (b[1] - a[1]) * k / n], I, w, ink) } }; this.demo?.(L); this.upload() }
  at(X, Y) { const r = this.st.cv.getBoundingClientRect(); return [this.C[0] + ((X - r.left) * 2 - r.width) / r.height * this.Z, this.C[1] - ((Y - r.top) * 2 - r.height) / r.height * this.Z] }
  screen(p) { const r = this.st.cv; return [((p[0] - this.C[0]) / this.Z * r.clientHeight + r.clientWidth) / 2, (r.clientHeight - (p[1] - this.C[1]) / this.Z * r.clientHeight) / 2] }
  zoom(f, X, Y) { const a = this.at(X, Y); this.Z = Math.max(2e-4, Math.min(3, this.Z * f)); const b = this.at(X, Y); this.C = [this.C[0] + a[0] - b[0], this.C[1] + a[1] - b[1]]; this.st.touch() }
  bind() { const gl = this.st.gl; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, this.tex) }
  u() { return { E: this.law.e, Mu: this.law.mu, T: 0, C: this.C, Z: this.Z, n: this.n, G: this.ground } }
  frame(now) {
    if (!this.fall) return this.st.frame(now, this.P, () => this.u(), () => this.bind());
    const f = this.fall, N = Math.round(this.n) + 1, d = Math.min(50, now - (f.last || now)); f.last = now; f.tau = Math.max(0, Math.min(N, f.tau + f.dir * d / (1500 / (1 + .35 * f.tau)))); if (f.dir < 0 && f.tau == 0) { this.fall = null; this.st.touch(); f.done?.(); return true } const rest = f.tau == N && f.drawn; if (rest) return false; f.drawn = f.tau == N;
    const st = this.st, gl = st.gl, W = st.cv.width, H = st.cv.height, q = Math.max(1.6, Math.sqrt(W * H / f.count)), g = [Math.ceil(W / q), Math.ceil(H / q)]; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, W, H); gl.clearColor(...this.ground, 1); gl.clear(gl.COLOR_BUFFER_BIT); this.bind();
    const asp = W / H, Z1 = Math.max(.72, .6 / asp), C1 = [.5, .5 - (asp < 1 ? .2 * Z1 : .06)], m = Math.max(0, Math.min(1, f.tau / N)), mm = m * m * (3 - 2 * m); st.set(this.Q, { T: 0, G: this.ground, R: [W, H], C: this.C.map((c, i) => c + (C1[i] - c) * mm), Z: Math.exp(Math.log(this.Z) * (1 - mm) + Math.log(Z1) * mm), a: Math.max(0, m * 2.2 - 1.2) }); gl.drawArrays(gl.TRIANGLES, 0, 3); st.set(this.F, { ...this.u(), n: N - 1, R: [W, H], C1, Z1, GZ: g, tau: f.tau, px: q * 1.45 }); gl.drawArrays(gl.POINTS, 0, g[0] * g[1]); if (f.tau == N && !f.told) { f.told = 1; f.landed?.() } return true
  }
}
