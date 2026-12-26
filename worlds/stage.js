// One WebGL2 canvas. While something moves: a coarse picture whose sharpness follows the machine. When still: a full picture, built in strips and refined over many samples, then nothing is drawn at all.
class Stage {
  constructor(cv) {
    this.cv = cv; const gl = this.gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: true }); if (!gl) throw Error('no WebGL2');
    this.hdr = !!(gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float')); this.moved = 0; this.pass = 0; this.row = 0; this.full = false; this.max = this.hdr ? 24 : 1;
    this.show = this.program(`uniform sampler2D T;uniform vec2 R;out vec4 o;void main(){vec4 c=texture(T,gl_FragCoord.xy/R);c.rgb/=max(c.a,1.);float n=fract(52.98*fract(dot(gl_FragCoord.xy,vec2(.06711,.00584))));o=vec4(c.rgb+(n-.5)/255.,1);}`)
  }
  program(fs, vs = 'void main(){gl_Position=vec4(vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.,0,1);}') {
    const gl = this.gl, p = gl.createProgram(); for (const [t, s] of [[gl.VERTEX_SHADER, vs], [gl.FRAGMENT_SHADER, fs]]) { const h = gl.createShader(t); gl.shaderSource(h, '#version 300 es\nprecision highp float;precision highp int;\n' + s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw Error(gl.getShaderInfoLog(h)); gl.attachShader(p, h) }
    gl.linkProgram(p); if (!gl.getProgramParameter(p, gl.LINK_STATUS)) throw Error(gl.getProgramInfoLog(p)); const loc = {}, n = gl.getProgramParameter(p, gl.ACTIVE_UNIFORMS); for (let i = 0; i < n; i++) { const u = gl.getActiveUniform(p, i), k = u.name.replace('[0]', ''); loc[k] = [gl.getUniformLocation(p, u.name), u.type, u.size] } return { p, loc }
  }
  set(P, o) {
    const gl = this.gl; gl.useProgram(P.p); for (const k in o) { const l = P.loc[k]; if (!l) continue; const v = o[k], [a, t, n] = l;
      if (t == gl.FLOAT) n > 1 ? gl.uniform1fv(a, v) : gl.uniform1f(a, v); else if (t == gl.INT || t == gl.SAMPLER_2D) gl.uniform1i(a, v); else if (t == gl.FLOAT_VEC2) gl.uniform2fv(a, v); else if (t == gl.FLOAT_VEC3) gl.uniform3fv(a, v); else if (t == gl.FLOAT_MAT3) gl.uniformMatrix3fv(a, false, v) }
  }
  target(old, w, h) {
    const gl = this.gl; if (old && old.w == w && old.h == h) return old; if (old) { gl.deleteTexture(old.t); gl.deleteFramebuffer(old.f) }
    const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, this.hdr ? gl.RGBA16F : gl.RGBA8, w, h); for (const [a, b] of [['MIN_FILTER', 'LINEAR'], ['MAG_FILTER', 'LINEAR'], ['WRAP_S', 'CLAMP_TO_EDGE'], ['WRAP_T', 'CLAMP_TO_EDGE']]) gl.texParameteri(gl.TEXTURE_2D, gl['TEXTURE_' + a], gl[b]);
    const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); return { t, f, w, h }
  }
  size() { const d = Math.min(devicePixelRatio || 1, 2), w = Math.max(2, Math.round(this.cv.clientWidth * d)), h = Math.max(2, Math.round(this.cv.clientHeight * d)); if (this.cv.width != w || this.cv.height != h) { this.cv.width = w; this.cv.height = h; this.touch() } }
  touch() { this.dirty = true }
  draw(P, u, tg, y, h, i) {
    const gl = this.gl, r = (a, b) => { let x = 0, f = 1; while (a) { f /= b; x += f * (a % b); a = a / b | 0 } return x };
    gl.bindFramebuffer(gl.FRAMEBUFFER, tg.f); gl.viewport(0, 0, tg.w, tg.h); gl.enable(gl.SCISSOR_TEST); gl.scissor(0, y, tg.w, h); if (this.hdr) { gl.enable(gl.BLEND); gl.blendFunc(gl.ONE, gl.ONE) }
    this.set(P, u); this.set(P, { R: [tg.w, tg.h], Jt: i ? [r(i, 2) - .5, r(i, 3) - .5] : [0, 0], Fr: i }); gl.drawArrays(gl.TRIANGLES, 0, 3); gl.disable(gl.BLEND); gl.disable(gl.SCISSOR_TEST)
  }
  clear(tg) { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, tg.f); gl.clearColor(0, 0, 0, 0); gl.clear(gl.COLOR_BUFFER_BIT) }
  present(tg) { const gl = this.gl; gl.bindFramebuffer(gl.FRAMEBUFFER, null); gl.viewport(0, 0, this.cv.width, this.cv.height); gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D, tg.t); this.set(this.show, { T: 0, R: [this.cv.width, this.cv.height] }); gl.drawArrays(gl.TRIANGLES, 0, 3) }
  // a tiny picture read back, used to judge a view before showing it
  probe(P, u, w, h) { const gl = this.gl, h_ = this.hdr; if (!this.tiny || this.tiny.w != w || this.tiny.h != h) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); this.tiny = { t, f, w, h } } this.hdr = false; this.clear(this.tiny); this.draw(P, u, this.tiny, 0, h, 0); this.hdr = h_; const o = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, o); return o }
  // Has the graphics card finished what we last gave it? Until it has, nothing new is sent, so frames never queue up behind the visitor's finger.
  waiting(now) { const gl = this.gl; if (!this.fence) return false; const done = gl.getSyncParameter(this.fence, gl.SYNC_STATUS) == gl.SIGNALED; if (!done && now - this.sent < 4000) return true; this.took = now - this.sent; gl.deleteSync(this.fence); this.fence = null; return false }
  send(now, kind, px) { const gl = this.gl; this.fence = gl.fenceSync(gl.SYNC_GPU_COMMANDS_COMPLETE, 0); gl.flush(); this.sent = now; this.kind = kind; this.px = px }
  // heavy: the hollow. It keeps its own sharpness, starts coarse, and never draws at more than 1.25 dots per point on a touch screen
  frame(now, P, uniforms, bind, heavy) {
    if (this.waiting(now)) return true; const W = this.cv.width, H = this.cv.height, dpr = W / Math.max(1, this.cv.clientWidth), touch = this.touchy ??= matchMedia('(pointer:coarse)').matches, q = heavy ? 'heavy' : 'light', S = this.sharp ||= { heavy: touch ? .5 / dpr : .8 / dpr, light: .55 };
    if (this.took) { // aim at 28 ms a picture; far off, jump straight to the size that should fit
      const f = 28 / Math.max(this.took, 8); if (this.kind == 'move' + q) S[q] = Math.max(100 / Math.min(W, H), Math.min(1, S[q] * (f < .8 ? Math.max(.3, Math.sqrt(f)) : f > 1.3 ? 1.06 : 1))); this.rate = this.px / Math.max(this.took, 4); this.took = 0 }
    if (this.dirty) { this.dirty = false; this.moved = now; this.pass = 0; this.row = 0; this.full = false; const s = S[q]; this.A = this.target(this.A, Math.max(2, W * s | 0), Math.max(2, H * s | 0)); this.clear(this.A); bind(); this.draw(P, { ...uniforms(), fine: 0 }, this.A, 0, this.A.h, 0); this.present(this.A); this.send(now, 'move' + q, this.A.w * this.A.h); return true }
    if (now - this.moved < 160 || this.pass >= this.max) return false;
    const k = heavy ? Math.min(1, (touch ? 1.25 : 1.5) / dpr) : 1, w = Math.round(W * k), h = Math.round(H * k); if (!this.pass && !this.row) { this.B = this.target(this.B, w, h); this.clear(this.B) }
    // strips sized to take about 22 ms at the speed just measured (a careful picture costs up to three times a moving one)
    const px = Math.max(w * 4, (this.rate || 4000) * 22 / (this.kind == 'still' ? 1 : 3)), n = Math.min(h - this.row, Math.max(4, Math.ceil(px / w))); bind(); this.draw(P, { ...uniforms(), fine: 1 }, this.B, this.row, n, this.pass + 1); this.row += n; if (this.row >= h) { this.row = 0; this.pass++; this.full = true; this.present(this.B) } this.send(now, 'still', n * w); return true
  }
}
