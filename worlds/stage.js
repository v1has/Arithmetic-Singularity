// One WebGL2 canvas. While something moves: a coarse picture whose sharpness follows the machine. When still: a full picture, built in strips and refined over many samples, then nothing is drawn at all.
class Stage {
  constructor(cv) {
    this.cv = cv; const gl = this.gl = cv.getContext('webgl2', { antialias: false, alpha: false, powerPreference: 'high-performance', preserveDrawingBuffer: true }); if (!gl) throw Error('no WebGL2');
    this.hdr = !!(gl.getExtension('EXT_color_buffer_float') || gl.getExtension('EXT_color_buffer_half_float')); this.soft = .55; this.moved = 0; this.pass = 0; this.row = 0; this.rows = 0; this.full = false; this.max = this.hdr ? 24 : 1; this.last = 0;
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
  probe(P, u, w, h) { const gl = this.gl, h_ = this.hdr; if (!this.tiny || this.tiny.w != w) { const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA8, w, h); const f = gl.createFramebuffer(); gl.bindFramebuffer(gl.FRAMEBUFFER, f); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); this.tiny = { t, f, w, h } } this.hdr = false; this.clear(this.tiny); this.draw(P, u, this.tiny, 0, h, 0); this.hdr = h_; const o = new Uint8Array(w * h * 4); gl.readPixels(0, 0, w, h, gl.RGBA, gl.UNSIGNED_BYTE, o); return o }
  // cost: 1 for a light picture, more for a heavy one (first strips are smaller)
  frame(now, P, uniforms, bind, cost = 1) {
    const W = this.cv.width, H = this.cv.height, dt = now - this.last; this.last = now;
    if (this.dirty) {
      if (this.wasMoving && dt < 500) { if (dt > 30) this.soft = Math.max(.16, this.soft * (dt > 60 ? .82 : .93)); else if (dt < 19) this.soft = Math.min(1, this.soft * 1.03) }
      this.dirty = false; this.wasMoving = true; this.moved = now; this.pass = 0; this.row = 0; this.full = false; const s = this.soft; this.A = this.target(this.A, Math.max(2, W * s | 0), Math.max(2, H * s | 0)); this.clear(this.A); bind(); this.draw(P, uniforms(), this.A, 0, this.A.h, 0); this.present(this.A); return true
    }
    this.wasMoving = false; if (now - this.moved < 140 || this.pass >= this.max) return false;
    if (!this.pass && !this.row) { this.B = this.target(this.B, W, H); this.clear(this.B); this.rows ||= Math.ceil(H / (cost > 1 ? 14 : 3)) }
    else if (dt > 34) this.rows = Math.max(8, this.rows * .75 | 0); else if (dt < 19) this.rows = Math.min(H, Math.ceil(this.rows * 1.2));
    bind(); const h = Math.min(this.rows, H - this.row); this.draw(P, uniforms(), this.B, this.row, h, this.pass + 1); this.row += h; if (this.row >= H) { this.row = 0; this.pass++; this.full = true } if (this.full) this.present(this.B); return true
  }
}
