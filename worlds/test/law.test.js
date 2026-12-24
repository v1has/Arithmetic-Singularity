// node worlds/test/law.test.js   The law against real Kaprekar arithmetic; the graphics-card version against this one.
const Law = require('../law.js'), A = require('assert'); let n = 0;
for (const len of [4, 5, 6, 7]) for (let i = 0, N = 10 ** len; i < N; i += len < 6 ? 1 : len < 7 ? 7 : 97) {
  const s = String(i).padStart(len, '0'), g = Law.step(Law.gaps(s), .1, len % 2), h = Law.gaps(Law.kaprekar(s)); n++;
  A(g.every((x, k) => Math.abs(x - h[k]) < 1e-9), `${s}: ${g} should be ${h}`) }
console.log(n, 'numbers with 4 to 7 digits: the law equals sort-and-subtract');
const near = (a, b) => a.every((x, i) => Math.abs(x - b[i]) < 1e-6);
A(near(Law.rest([.61, .21], .1, 0), [.6, .2])); A(near(Law.rest([.61, .32, .19], .1, 0), [.6, .3, .2])); A(near(Law.rest([.6, .3, .2], 0, 0), [3 / 5, 1 / 3, 1 / 5])); console.log('resting places: 6174, 631764 and their endless-base positions');
// matrix of a step agrees with differences; stretch bounds distances inside one piece
let r = 5; const rnd = () => (r = r * 16807 % 2147483647) / 2147483647; let c = 0;
for (let i = 0; i < 4000; i++) { const e = rnd() * .2, mu = rnd(), g = Law.fold([rnd(), rnd(), rnd()]), J = Law.mat(3), y = Law.step(g, e, mu, J), d = [1e-7, -2e-7, 3e-7], z = Law.step(g.map((x, k) => x + d[k]), e, mu); if (Math.hypot(...z.map((x, k) => x - y[k])) > 1e-5) continue; c++; z.forEach((x, k) => A(Math.abs(x - y[k] - J[k].reduce((s, v, j) => s + v * d[j], 0)) < 3e-7)) }
console.log(c, 'step matrices agree with differences'); A(c > 3900);
if (process.argv[2] == 'gl') (async () => { // compare the shader's law, bit by bit of position
  const { chromium } = require('playwright'), b = await chromium.launch(), p = await b.newPage(); await p.addScriptTag({ path: __dirname + '/../law.js' });
  const worst = await p.evaluate(() => { const N = 128, k = document.createElement('canvas'); k.width = k.height = N; const gl = k.getContext('webgl2'); gl.getExtension('EXT_color_buffer_float'); let worst = 0, bad = 0;
    const run = (dim, e, mu) => { const P = gl.createProgram(), sh = (t, s) => { const h = gl.createShader(t); gl.shaderSource(h, '#version 300 es\nprecision highp float;' + s); gl.compileShader(h); if (!gl.getShaderParameter(h, gl.COMPILE_STATUS)) throw gl.getShaderInfoLog(h); gl.attachShader(P, h) };
      sh(gl.VERTEX_SHADER, 'void main(){gl_Position=vec4(vec2(gl_VertexID&1,gl_VertexID>>1)*4.-1.,0,1);}'); sh(gl.FRAGMENT_SHADER, Law.glsl + `out vec4 o;void main(){vec2 u=gl_FragCoord.xy/${N}.;vec3 q=vec3(u*2.3-.6,fract(u.x*7.3+u.y*5.1));` + (dim == 2 ? 'o=vec4(law2(law2(tri2(q.xy))),0,1);' : 'o=vec4(law3(law3(tri3(q))),1);') + '}'); gl.linkProgram(P); gl.useProgram(P); gl.uniform1f(gl.getUniformLocation(P, 'E'), e); gl.uniform1f(gl.getUniformLocation(P, 'Mu'), mu);
      const t = gl.createTexture(); gl.bindTexture(gl.TEXTURE_2D, t); gl.texStorage2D(gl.TEXTURE_2D, 1, gl.RGBA32F, N, N); gl.bindFramebuffer(gl.FRAMEBUFFER, gl.createFramebuffer()); gl.framebufferTexture2D(gl.FRAMEBUFFER, gl.COLOR_ATTACHMENT0, gl.TEXTURE_2D, t, 0); gl.viewport(0, 0, N, N); gl.drawArrays(gl.TRIANGLES, 0, 3); const o = new Float32Array(N * N * 4); gl.readPixels(0, 0, N, N, gl.RGBA, gl.FLOAT, o);
      for (let j = 0; j < N; j++) for (let i = 0; i < N; i++) { const u = (i + .5) / N, v = (j + .5) / N, z = u * 7.3 + v * 5.1, q = [u * 2.3 - .6, v * 2.3 - .6, z - Math.floor(z)].slice(0, dim), y = Law.step(Law.step(Law.fold(q), e, mu), e, mu), d = Math.max(...y.map((x, k) => Math.abs(x - o[4 * (j * N + i) + k]))); if (d > 1e-4) bad++; else worst = Math.max(worst, d) } };
    for (const dim of [2, 3]) for (const [e, mu] of [[.1, 0], [.1, 1], [0, 0], [.03, .4], [.17, .8]]) run(dim, e, mu); return { worst, bad, of: 163840 } });
  console.log('graphics card against this file:', JSON.stringify(worst)); A(worst.bad < 40); await b.close() })()
