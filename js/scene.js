/* WebGL2 renderer. Everything it is given comes from engine.js; it only chooses where to put light.
   Coordinates: a gap g in base b sits at (2g-b)/b in [-1,1]. One axis per gap.
   Worlds with one or two gaps use the free vertical axis for infall time. */
(function () {
  'use strict';
  const RAMP = `
  vec3 ramp(float x){ // infall time: 0 = already caught (dark) .. 1 = longest memory (pale)
    x=clamp(x,0.,1.);
    vec3 a=vec3(.10,.012,.05),b=vec3(.62,.05,.16),c=vec3(.96,.36,.26),d=vec3(.93,.72,.66),e=vec3(.80,.93,.98);
    return x<.25?mix(a,b,x*4.):x<.5?mix(b,c,x*4.-1.):x<.75?mix(c,d,x*4.-2.):mix(d,e,x*4.-3.);
  }
  vec3 fateCol(float f){ if(f<.5) return vec3(.32,.33,.36); float h=fract(f*.61803+.33);
    return .18+.82*clamp(abs(fract(h+vec3(0.,.667,.333))*6.-3.)-1.,0.,1.); }`;
  const ROT = `
  uniform mat4 uVP; uniform float uW; uniform float uM; uniform float uRise;
  vec3 place(vec4 p,float tau){
    if(uM<1.5) return vec3(p.x,tau*uRise-.6*uRise,0.);
    if(uM<2.5) return vec3(p.x,tau*uRise-.6*uRise,p.y);
    if(uM<3.5) return p.xzy*.82;
    float c=cos(uW),s=sin(uW),c2=cos(uW*.618),s2=sin(uW*.618);
    p=vec4(c*p.x-s*p.w,c2*p.y-s2*p.z,s2*p.y+c2*p.z,s*p.x+c*p.w);
    return p.xyz*(1.9/(2.9-p.w))*.95;
  }`;
  const VS_PART = `#version 300 es
  precision highp float;
  layout(location=0) in vec4 a; layout(location=1) in vec4 b; layout(location=2) in vec4 c; // c: bits, tau0, tau1, fate
  uniform float uT,uPx,uMode,uGain,uMaxBits; out vec3 vC; ${ROT} ${RAMP}
  void main(){
    float e=uT*uT*(3.-2.*uT); vec4 p=mix(a,b,e); float tau=mix(c.y,c.z,e);
    gl_Position=uVP*vec4(place(p,tau),1.);
    float f=c.x*4.*uT*(1.-uT);                      // bits erased in this step, released mid-flight
    vec3 col;
    if(uMode<.5) col=vec3(.30,.34,.42)*.16+vec3(1.,.80,.62)*pow(f,1.35)*.55;
    else if(uMode<1.5) col=ramp(tau)*.42; else col=fateCol(c.w)*.45;
    vC=col*uGain; float s=uPx*(1.+.35*min(f,3.)*step(uMode,.5));
    gl_PointSize=clamp(s/gl_Position.w,1.,26.);
    if(s/gl_Position.w<1.) vC*=s*s/gl_Position.w/gl_Position.w;
  }`;
  const FS_PART = `#version 300 es
  precision highp float; in vec3 vC; out vec4 o;
  void main(){ vec2 q=gl_PointCoord*2.-1.; float r=dot(q,q); if(r>1.) discard; o=vec4(vC*(1.-r)*(1.-r)*1.8,1.); }`;
  const VS_FIELD = `#version 300 es
  precision highp float;
  layout(location=0) in vec4 a; layout(location=1) in vec2 t; // t: tau 0..1, fate
  uniform float uPx,uMode,uFront,uShell,uGain,uTile; out vec3 vC; ${ROT} ${RAMP}
  void main(){
    vec3 w=place(a,t.x); if(uTile>0.) w.xz+=(vec2(gl_VertexID&1,gl_VertexID>>1)-.5)*uTile;
    gl_Position=uVP*vec4(w,1.);
    float s=exp(-pow((t.x-uFront)/uShell,2.));
    vec3 base=uMode>1.5?fateCol(t.y)*.5:ramp(t.x)*(uTile>0.?.05+1.5*t.x*t.x:.1+.9*t.x);
    vC=(base*.55+s*(uMode>1.5?fateCol(t.y):vec3(1.,.9,.78))*(uTile>0.?.22:.5))*uGain;
    if(t.x<=0.) vC=uMode>1.5?fateCol(t.y)*1.4*uGain:vec3(0.);
    float z=uPx/gl_Position.w; gl_PointSize=clamp(z,1.,64.); if(z<1.&&uTile<=0.) vC*=z*z;
  }`;
  const FS_FIELD = `#version 300 es
  precision highp float; in vec3 vC; out vec4 o; void main(){ o=vec4(vC,1.); }`;
  const VS_QUAD = `#version 300 es
  out vec2 v; void main(){ vec2 p=vec2((gl_VertexID<<1)&2,gl_VertexID&2); v=p; gl_Position=vec4(p*2.-1.,0.,1.); }`;
  const FS_VOL = `#version 300 es
  precision highp float; precision highp sampler3D; in vec2 v; out vec4 o;
  uniform mat4 uInv; uniform sampler3D uV; uniform float uFront,uShell,uMode,uCut,uSteps,uGain,uRes; uniform vec3 uEye; ${RAMP}
  vec2 box(vec3 r,vec3 d){ vec3 a=(-.82-r)/d,b=(.82-r)/d; vec3 lo=min(a,b),hi=max(a,b); return vec2(max(max(lo.x,lo.y),lo.z),min(min(hi.x,hi.y),hi.z)); }
  void main(){
    vec4 q=uInv*vec4(v*2.-1.,1.,1.); vec3 d=normalize(q.xyz/q.w-uEye); vec2 h=box(uEye,d); h.x=max(h.x,0.);
    vec3 acc=vec3(0.); float T=1.;
    if(h.y>h.x){
      float dt=2.85/uSteps, t=h.x+dt*fract(sin(dot(gl_FragCoord.xy,vec2(12.9898,78.233)))*43758.5453);
      for(int i=0;i<220;i++){ if(t>h.y||T<.02) break;
        vec3 p=uEye+d*t; vec3 uvw=(p/.82).xzy*.5+.5;
        if(p.y<uCut){
          vec2 s=texture(uV,uvw).rg; float x=s.r;
          vec3 g=vec3(texture(uV,uvw+vec3(uRes,0,0)).r-texture(uV,uvw-vec3(uRes,0,0)).r,texture(uV,uvw+vec3(0,uRes,0)).r-texture(uV,uvw-vec3(0,uRes,0)).r,texture(uV,uvw+vec3(0,0,uRes)).r-texture(uV,uvw-vec3(0,0,uRes)).r).xzy;
          float rim=pow(1.-abs(dot(normalize(g+1e-5),d)),2.);
          float sh=exp(-pow((x-uFront)/uShell,2.));
          float inner=smoothstep(.42,.05,x);               // the inner third of the well, always faintly drawn
          float cap=smoothstep(uCut-.02,uCut,p.y)*step(uCut,.81); // cut face shows the full field
          vec3 col=uMode>1.5?fateCol(floor(texelFetch(uV,ivec3(uvw/uRes),0).g*255.+.5)):ramp(x);
          acc+=T*dt*uGain*(vec3(1.,.86,.72)*sh*(.35+2.2*rim)*1.5+col*inner*(.25+1.6*rim)*1.3+col*x*.12+cap*col*(.2+x)*26.);
          T*=exp(-dt*(sh*.9+inner*.5+cap*40.));
        }
        t+=dt; } }
    o=vec4(acc,1.); }`;
  const FS_DOWN = `#version 300 es
  precision highp float; in vec2 v; out vec4 o; uniform sampler2D uS; uniform vec2 uD;
  void main(){ vec3 c=texture(uS,v).rgb*.25; for(int i=0;i<4;i++){ vec2 k=vec2(i<2?-1.:1.,(i&1)==0?-1.:1.); c+=texture(uS,v+k*uD).rgb*.1875; } o=vec4(c,1.); }`;
  const FS_UP = `#version 300 es
  precision highp float; in vec2 v; out vec4 o; uniform sampler2D uS; uniform vec2 uD;
  void main(){ vec3 c=vec3(0.); for(int y=-1;y<=1;y++)for(int x=-1;x<=1;x++) c+=texture(uS,v+vec2(x,y)*uD).rgb*float((2-abs(x))*(2-abs(y))); o=vec4(c/16.,1.); }`;
  const FS_COMP = `#version 300 es
  precision highp float; in vec2 v; out vec4 o; uniform sampler2D uS,uB0;
  void main(){ vec3 c=texture(uS,v).rgb+texture(uB0,v).rgb*.085;
    c+=vec3(.016,.015,.018); c=1.-exp(-c*1.35); c=pow(c,vec3(.86)); o=vec4(c,1.); }`;

  function Scene(canvas) {
    const gl = canvas.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance' });
    if (!gl) throw new Error('WebGL2 unavailable');
    const hdr = gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float');
    gl.getExtension('OES_texture_float_linear');
    const prog = (vs, fs) => {
      const p = gl.createProgram();
      for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) {
        const h = gl.createShader(t); gl.shaderSource(h, s); gl.compileShader(h);
        if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw new Error(gl.getShaderInfoLog(h));
        gl.attachShader(p, h);
      }
      gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw new Error(gl.getProgramInfoLog(p));
      const u = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS);
      for (let i = 0; i < n; i++) { const a = gl.getActiveUniform(p, i); u[a.name] = gl.getUniformLocation(p, a.name); }
      return { p, u };
    };
    const P = { part: prog(VS_PART, FS_PART), field: prog(VS_FIELD, FS_FIELD), vol: prog(VS_QUAD, FS_VOL), down: prog(VS_QUAD, FS_DOWN), up: prog(VS_QUAD, FS_UP), comp: prog(VS_QUAD, FS_COMP) };
    const S = this, empty = gl.createVertexArray();
    S.cam = { yaw: .7, pitch: .5, dist: 4.2, shift: 0, lift: 0 }; S.rise = 1.1; S.w = 0;

    /* ---- buffers ---- */
    const vaoP = gl.createVertexArray(), bA = gl.createBuffer(), bB = gl.createBuffer(), bC = gl.createBuffer(); let nP = 0;
    const attr = (buf, loc, n) => { gl.bindBuffer(gl.ARRAY_BUFFER, buf); gl.enableVertexAttribArray(loc); gl.vertexAttribPointer(loc, n, gl.FLOAT, false, 0, 0); };
    gl.bindVertexArray(vaoP); attr(bA, 0, 4); attr(bB, 1, 4); attr(bC, 2, 4);
    const vaoF = gl.createVertexArray(), fA = gl.createBuffer(), fB = gl.createBuffer(); let nF = 0, cell = .01;
    gl.bindVertexArray(vaoF); attr(fA, 0, 4); attr(fB, 1, 2); gl.bindVertexArray(null);
    let tex3 = null, res3 = 1;

    S.particles = (A, B, C) => { nP = A.length / 4; for (const [b, d] of [[bA, A], [bB, B], [bC, C]]) { gl.bindBuffer(gl.ARRAY_BUFFER, b); gl.bufferData(gl.ARRAY_BUFFER, d, gl.DYNAMIC_DRAW); } };
    S.field = (pos, tf, cellSize) => { nF = pos.length / 4; cell = cellSize; gl.bindBuffer(gl.ARRAY_BUFFER, fA); gl.bufferData(gl.ARRAY_BUFFER, pos, gl.STATIC_DRAW); gl.bindBuffer(gl.ARRAY_BUFFER, fB); gl.bufferData(gl.ARRAY_BUFFER, tf, gl.STATIC_DRAW); };
    S.volume = (data, n) => {
      if (tex3) gl.deleteTexture(tex3); tex3 = null; if (!data) return;
      tex3 = gl.createTexture(); res3 = 1 / n; gl.bindTexture(gl.TEXTURE_3D, tex3); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 1);
      gl.texImage3D(gl.TEXTURE_3D, 0, gl.RG8, n, n, n, 0, gl.RG, gl.UNSIGNED_BYTE, data);
      for (const [k, v] of [['MIN_FILTER', gl.LINEAR], ['MAG_FILTER', gl.LINEAR], ['WRAP_S', gl.CLAMP_TO_EDGE], ['WRAP_T', gl.CLAMP_TO_EDGE], ['WRAP_R', gl.CLAMP_TO_EDGE]]) gl.texParameteri(gl.TEXTURE_3D, gl['TEXTURE_' + k], v);
    };

    /* ---- targets ---- */
    let T = [], W = 0, H = 0, volT = null;
    const target = (w, h) => {
      const t = gl.createTexture(), f = gl.createFramebuffer(); gl.bindTexture(gl.TEXTURE_2D, t);
      if (hdr) gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA16F, w, h, 0, gl.RGBA, gl.HALF_FLOAT, null); else gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA8, w, h, 0, gl.RGBA, gl.UNSIGNED_BYTE, null);
      for (const k of ['MIN_FILTER', 'MAG_FILTER']) gl.texParameteri(gl.TEXTURE_2D, gl['TEXTURE_' + k], gl.LINEAR);
      for (const k of ['WRAP_S', 'WRAP_T']) gl.texParameteri(gl.TEXTURE_2D, gl['TEXTURE_' + k], gl.CLAMP_TO_EDGE);
      gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0);
      return { t, f, w, h };
    };
    S.resize = (w, h, dpr) => {
      S.cssW = w; S.cssH = h; const nw = Math.max(2, Math.round(w * dpr)), nh = Math.max(2, Math.round(h * dpr)); if (nw === W && nh === H) return;
      W = canvas.width = nw; H = canvas.height = nh;
      for (const x of [...T, volT]) if (x) { gl.deleteTexture(x.t); gl.deleteFramebuffer(x.f); }
      T = [target(W, H)]; for (let i = 1; i <= 6; i++) T.push(target(Math.max(1, W >> i), Math.max(1, H >> i)));
      volT = target(Math.max(1, Math.round(W * .6)), Math.max(1, Math.round(H * .6)));
    };

    /* ---- camera ---- */
    const mul = (a, b) => { const o = new Float32Array(16); for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) { let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s; } return o; };
    const inv = m => { // general 4x4 inverse
      const a = Array.from(m), o = [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];
      for (let i = 0; i < 4; i++) { let p = i; for (let r = i; r < 4; r++) if (Math.abs(a[i * 4 + r]) > Math.abs(a[i * 4 + p])) p = r;
        for (const x of [a, o]) for (let c = 0; c < 4; c++) { const q = x[c * 4 + i]; x[c * 4 + i] = x[c * 4 + p]; x[c * 4 + p] = q; }
        const d = a[i * 4 + i]; for (const x of [a, o]) for (let c = 0; c < 4; c++) x[c * 4 + i] /= d;
        for (let r = 0; r < 4; r++) if (r !== i) { const f = a[i * 4 + r]; for (const x of [a, o]) for (let c = 0; c < 4; c++) x[c * 4 + r] -= f * x[c * 4 + i]; } }
      return new Float32Array(o); };
    let VP = null, INV = null, eye = [0, 0, 0];
    const FOV = 1 / Math.tan(.36);
    S.updateCamera = () => {
      const { yaw, pitch, dist, shift, lift } = S.cam, cp = Math.cos(pitch), sp = Math.sin(pitch), cy = Math.cos(yaw), sy = Math.sin(yaw);
      eye = [dist * cp * sy, dist * sp, dist * cp * cy];
      const V = new Float32Array([cy, -sp * sy, cp * sy, 0, 0, cp, sp, 0, -sy, -sp * cy, cp * cy, 0, 0, 0, -dist, 1]);
      const asp = W / H, n = .05, f = 40, k = FOV * Math.min(1, asp * 1.05);
      const Pm = new Float32Array([k / asp, 0, 0, 0, 0, k, 0, 0, -shift, -lift, -(f + n) / (f - n), -1, 0, 0, -2 * f * n / (f - n), 0]);
      VP = mul(Pm, V); INV = inv(VP);
    };
    /* CPU twin of place(), for labels and picking */
    S.place = (p, tau, m) => {
      const r = S.rise; if (m === 1) return [p[0], tau * r - .6 * r, 0]; if (m === 2) return [p[0], tau * r - .6 * r, p[1]]; if (m === 3) return [p[0] * .82, p[2] * .82, p[1] * .82];
      const c = Math.cos(S.w), s = Math.sin(S.w), c2 = Math.cos(S.w * .618), s2 = Math.sin(S.w * .618), x = c * p[0] - s * p[3], y = c2 * p[1] - s2 * p[2], z = s2 * p[1] + c2 * p[2], w = s * p[0] + c * p[3], k = 1.9 / (2.9 - w) * .95;
      return [x * k, y * k, z * k];
    };
    S.project = q => { const v = i => VP[i] * q[0] + VP[4 + i] * q[1] + VP[8 + i] * q[2] + VP[12 + i], w = v(3); return [(v(0) / w * .5 + .5) * S.cssW, (.5 - v(1) / w * .5) * S.cssH, w]; };

    const pass = (pr, dst, w, h) => { gl.bindFramebuffer(gl.FRAMEBUFFER, dst); gl.viewport(0, 0, w, h); gl.useProgram(pr.p); gl.bindVertexArray(empty); };
    const bind = (i, t, loc) => { gl.activeTexture(gl.TEXTURE0 + i); gl.bindTexture(gl.TEXTURE_2D, t); gl.uniform1i(loc, i); };
    const geo = (u, o) => { gl.uniformMatrix4fv(u.uVP, false, VP); gl.uniform1f(u.uW, S.w); gl.uniform1f(u.uM, o.m); gl.uniform1f(u.uRise, S.rise); };
    /* o: {m, T, front, shell, mode, fieldGain, partGain, partSize, cut, quality} */
    S.draw = o => {
      S.updateCamera(); gl.disable(gl.DEPTH_TEST); gl.disable(gl.BLEND); const k = FOV * Math.min(1, W / H * 1.05) * H * .5;
      if (tex3 && o.fieldGain > 0) {
        const { u } = P.vol; pass(P.vol, volT.f, volT.w, volT.h);
        gl.uniformMatrix4fv(u.uInv, false, INV); gl.uniform3fv(u.uEye, eye); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_3D, tex3); gl.uniform1i(u.uV, 0);
        gl.uniform1f(u.uFront, o.front); gl.uniform1f(u.uShell, o.shell); gl.uniform1f(u.uMode, o.mode); gl.uniform1f(u.uCut, o.cut); gl.uniform1f(u.uSteps, o.quality); gl.uniform1f(u.uGain, o.fieldGain); gl.uniform1f(u.uRes, res3);
        gl.drawArrays(gl.TRIANGLES, 0, 3);
      }
      gl.bindFramebuffer(gl.FRAMEBUFFER, T[0].f); gl.viewport(0, 0, W, H); gl.clearColor(0, 0, 0, 1); gl.clear(gl.COLOR_BUFFER_BIT);
      gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE);
      if (tex3 && o.fieldGain > 0) { gl.useProgram(P.down.p); gl.bindVertexArray(empty); bind(0, volT.t, P.down.u.uS); gl.uniform2f(P.down.u.uD, .7 / volT.w, .7 / volT.h); gl.drawArrays(gl.TRIANGLES, 0, 3); }
      if (!tex3 && nF && o.fieldGain > 0) {
        const { p, u } = P.field; gl.useProgram(p); gl.bindVertexArray(vaoF); geo(u, o);
        gl.uniform1f(u.uPx, k * cell * (o.m === 4 ? .5 : 1)); gl.uniform1f(u.uMode, o.mode); gl.uniform1f(u.uFront, o.front); gl.uniform1f(u.uShell, o.shell); gl.uniform1f(u.uGain, o.fieldGain);
        const tiles = o.m === 2; gl.uniform1f(u.uTile, tiles ? cell * (cell < .02 ? 1 : .9) : 0);
        for (const l of [0, 1]) gl.vertexAttribDivisor(l, tiles ? 1 : 0);
        if (tiles) gl.drawArraysInstanced(gl.TRIANGLE_STRIP, 0, 4, nF); else gl.drawArrays(gl.POINTS, 0, nF);
      }
      if (nP && o.partGain > 0) {
        const { p, u } = P.part; gl.useProgram(p); gl.bindVertexArray(vaoP); geo(u, o);
        gl.uniform1f(u.uT, o.T); gl.uniform1f(u.uPx, k * o.partSize); gl.uniform1f(u.uMode, o.mode); gl.uniform1f(u.uGain, o.partGain);
        gl.drawArrays(gl.POINTS, 0, nP);
      }
      gl.disable(gl.BLEND);
      for (let i = 1; i < T.length; i++) { pass(P.down, T[i].f, T[i].w, T[i].h); bind(0, T[i - 1].t, P.down.u.uS); gl.uniform2f(P.down.u.uD, 1.2 / T[i - 1].w, 1.2 / T[i - 1].h); gl.drawArrays(gl.TRIANGLES, 0, 3); }
      gl.enable(gl.BLEND); for (let i = T.length - 1; i > 1; i--) { pass(P.up, T[i - 1].f, T[i - 1].w, T[i - 1].h); bind(0, T[i].t, P.up.u.uS); gl.uniform2f(P.up.u.uD, 1 / T[i].w, 1 / T[i].h); gl.drawArrays(gl.TRIANGLES, 0, 3); } gl.disable(gl.BLEND);
      pass(P.comp, null, W, H); const c = P.comp.u; bind(0, T[0].t, c.uS); bind(1, T[1].t, c.uB0); gl.drawArrays(gl.TRIANGLES, 0, 3);
    };
  }
  window.Scene = Scene;
})();
