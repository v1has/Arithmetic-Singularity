/* The instrument: worlds, time, probe, expeditions. */
{
  const E = window.Engine, $ = id => document.getElementById(id);
  const MAXB = { 2: 1024, 3: 1024, 4: 512, 5: 512, 6: 112, 7: 128, 8: 32, 9: 32 }, MAXP = 90000;
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const TOUR = [
    { id: '6174', d: 4, b: 10, mode: 0, field: 1, parts: 1, probe: '3524', cam: [.62, .5, 4.3], t: '6174',
      x: 'All 10,000 four-digit numbers, released together. One step keeps only the outer and inner gaps between a number’s sorted digits, so they crowd into 55 places. The rest fold onto one. Each flash is memory being erased. 6174 stays dark because it has nothing left to forget.',
      k: 'Exact: every number is here.' },
    { id: 'the-well', d: 5, b: 400, mode: 0, field: 1, parts: 1, cam: [.78, .82, 4.3], t: 'A well nobody drew',
      x: 'Add one digit. Height is the time a number has left before it is caught. Four smooth funnels appear, and changing the base hardly moves them. They sit where the gaps are ⅔ and ⅓ of the base. This is the gravity we went looking for around 6174.',
      k: 'Well position derived; shape measured.' },
    { id: 'twelve', d: 7, b: 96, mode: 0, field: 1, parts: 1, cam: [.5, .42, 4.3], t: 'Twelve dark places',
      x: 'Seven digits leave three gaps, so the space is solid. The bright shell marks where the numbers being caught right now began. It spreads outward from twelve points, the corners of a cuboctahedron. Drag “Slice open” to cut through it.',
      k: 'Well positions derived; field measured.' },
    { id: 'steady-fall', d: 3, b: 200, mode: 1, field: 1, parts: 1, cam: [0, .06, 3.9], t: 'Falling at constant speed',
      x: 'Three digits, one gap, one valley. After its first step every number moves exactly one digit unit per step towards the middle, then stops. Nothing accelerates. In base 10 the floor of this valley is 495.',
      k: 'Proven. The black hole analogy breaks here.' },
    { id: 'no-gravity', d: 4, b: 61, mode: 2, field: 1, parts: 1, cam: [.4, 1.0, 4.1], t: 'Gravity switched off',
      x: 'Back to four digits, in an odd base. Within three steps the falling stops, and 435 states circle for ever. In four digits, lasting attraction comes from factors of 2 in the base, and 61 has none. Colour marks which orbit each place joins.',
      k: 'Orbit count proven; checked to base 400.' },
    { id: 'strings', d: 4, b: 140, mode: 1, field: 1, parts: 0, cam: [.0, 1.5, 3.7], t: 'Strings',
      x: 'Four-digit space obeys an exact doubling law, except on a few straight lines where a borrow shifts the answer by one unit. Every line that later lands on such a flaw is flawed too. The bright threads are those lines, copied by the doubling.',
      k: 'Exact field for base 140.' },
    { id: 'dust', d: 4, b: 160, mode: 1, field: 1, parts: 0, cam: [.0, 1.5, 3.7], t: 'Memory of the number two',
      x: 'Base 160 is 2⁵ × 5, and like base 10 it has a single destination. The factors of 2 nest one layer of falling inside another. Now try base 159 or 161 with the buttons below: the whole landscape is replaced. There is no smooth geometry here, only divisibility.',
      k: 'Exact field for base 160.' },
    { id: 'turbulence', d: 6, b: 64, mode: 1, field: 1, parts: 1, cam: [.6, .4, 4.3], t: 'Turbulence',
      x: 'Six digits stretch and fold on three axes. The four-digit law no longer holds, because the inner pairs of digits are off-centre by one unit. Neighbours meet unrelated fates, and we found no rule for the cycles.',
      k: 'Measured. An open problem for us.' },
    { id: 'ninety-six', d: 9, b: 30, mode: 0, field: 0, parts: 1, cam: [.5, .35, 4.1], t: 'Ninety-six wells in 4D',
      x: 'Nine digits leave four gaps. You are seeing a slowly turning shadow of a four-dimensional cube. In this small base the numbers collapse towards 96 mirror images of one well, at gaps of ⅘, ⅗, ⅖ and ⅕ of the base. In larger bases a growing share stops on a line of other resting points nearby.',
      k: 'Well positions and the line derived; shares measured.' }
  ];

  let scene; try { scene = new Scene($('sky')); } catch (e) { $('fail').hidden = false; $('fail').textContent = 'This instrument needs WebGL2, which this browser did not provide. The field notes still work.'; console.error(e); }
  const ink = $('ink').getContext('2d');
  let U, M, C, t = 0, T = 0, playing = !calm, mode = 0, layers = { parts: true, field: true }, cut = .82, pace = 0, tour = 0, spin = !calm;
  let P = null, A, B, Cc, site, sign, rank, jit, probe = null, labels = [];

  /* ---------- number text ---------- */
  const fmt = D => U.b <= 36 ? D.map(x => x.toString(36)).join('') : D.join('.');
  function parse(s, d, b) {
    s = s.trim().toLowerCase(); let D;
    if (/[.\s,]/.test(s) || b > 36) D = s.split(/[.\s,]+/).filter(Boolean).map(x => /^\d+$/.test(x) ? +x : NaN); else D = [...s].map(c => /[0-9a-z]/.test(c) ? parseInt(c, 36) : NaN);
    if (!D.length || D.some(x => !(x >= 0 && x < b))) return { err: b > 36 ? `Use ${d} values from 0 to ${b - 1}, separated by dots.` : `Digits in base ${b} run from 0 to ${(b - 1).toString(36)}.` };
    if (D.length > d) return { err: `This universe holds ${d} digits.` };
    while (D.length < d) D.unshift(0); return { D };
  }

  /* ---------- world ---------- */
  function setWorld(d, b, keepProbe) {
    b = Math.max(3, Math.min(MAXB[d], b)); U = E.build(d, b); const { m, N, G } = U, md = Math.max(1, U.maxDepth);
    C = new Float32Array(N * m); const c = [];
    for (let s = 0; s < N; s++) { for (let i = 0; i < m; i++) c[i] = Math.abs(2 * G[s * m + i] - b) / b; c.length = m; c.sort((x, y) => y - x); for (let i = 0; i < m; i++) C[s * m + i] = c[i]; }
    if (scene) { buildField(md); }
    buildParticles(); buildLabels();
    $('base').max = MAXB[d]; $('base').value = b; $('base-out').textContent = b;
    const f = E.factor(b); $('fac').textContent = f.length > 1 ? '= ' + [...new Set(f)].map(p => { const k = f.filter(x => x === p).length; return p + (k > 1 ? [...String(k)].map(c => '⁰¹²³⁴⁵⁶⁷⁸⁹'[c]).join('') : ''); }).join('·') : 'is prime';
    document.querySelectorAll('#digits button').forEach(x => x.setAttribute('aria-pressed', +x.textContent === d));
    $('cutcell').hidden = m !== 3; $('t-max').textContent = U.maxDepth;
    const cyc = U.cycles.length - 1, on = U.cycles.reduce((a, c) => a + c.length, 0) - 1;
    let line = `${N.toLocaleString()} possible gap patterns. ${cyc.toLocaleString()} ${cyc === 1 ? 'cycle' : 'cycles'} besides zero, holding ${on.toLocaleString()} ${on === 1 ? 'state' : 'states'}.`;
    if (d === 4) { let q = b; while (q % 2 === 0) q /= 2; const k = (q - 1) / 2; line += ` Odd part of the base: ${q}, so exactly ${(k * (k - 1) / 2).toLocaleString()} on regular orbits.`; }
    if (d % 2) line += ` Predicted well at gaps ${U.G.slice(0, m).reduce((a, _, i) => a.concat((((m - i) / (m + 1)) * b).toFixed(1)), []).join(', ')}.`;
    $('stats').textContent = line;
    if (!(keepProbe && probe && probe.D.length === d && probe.D.every(x => x < b) && setProbe(probe.D))) randomProbe();
    release();
  }
  function randomProbe() { const D = Array.from({ length: U.d }, () => Math.floor(Math.random() * U.b)); if (D.every(x => x === D[0])) D[0] = (D[0] + 1) % U.b; setProbe(D); }

  function buildField(md) {
    const { m, b, G, pos, depth, fate } = U, look = Math.pow(b, m);
    if (m === 3) {
      const V = new Uint8Array(look * 2);
      for (let s = 0; s < U.N; s++) {
        const x = G[s * 3], y = G[s * 3 + 1], z = G[s * 3 + 2], a = Math.round(depth[s] / md * 255), f = Math.min(255, fate[s]);
        for (const [i, j, k] of [[x, y, z], [x, z, y], [y, x, z], [y, z, x], [z, x, y], [z, y, x]]) { const o = 2 * (i + b * (j + b * k)); V[o] = a; V[o + 1] = f; }
      }
      scene.volume(V, b); scene.field(new Float32Array(0), new Float32Array(0), 0); return;
    }
    scene.volume(null);
    const n = m === 4 ? 120000 : look, X = new Float32Array(n * 4), F = new Float32Array(n * 2), g = [];
    for (let i = 0; i < n; i++) {
      let q = i; g.length = m; for (let j = 0; j < m; j++) { g[j] = m === 4 ? Math.floor(Math.random() * b) : q % b; q = Math.floor(q / b); X[i * 4 + j] = (2 * g[j] - b) / b; }
      g.sort((x, y) => y - x); let k = 0; for (const x of g) k = k * b + x; const s = pos[k]; F[i * 2] = depth[s] / md; F[i * 2 + 1] = fate[s];
    }
    scene.field(X, F, m === 1 ? .03 : 2 / b);
  }

  function buildParticles() {
    const { d, b, m, total } = U, all = total <= MAXP + 10001, n = all ? total : MAXP; P = { n };
    site = new Int32Array(n); P.start = new Int32Array(n); sign = new Float32Array(n * m); rank = new Uint8Array(n * m); jit = new Float32Array(n * m); A = new Float32Array(n * 4); B = new Float32Array(n * 4); Cc = new Float32Array(n * 4);
    const D = new Array(d), j = m === 1 ? 0 : .92 / b;
    for (let i = 0; i < n; i++) {
      let q = i; for (let k = 0; k < d; k++) { D[k] = all ? q % b : Math.floor(Math.random() * b); q = Math.floor(q / b); }
      P.start[i] = E.siteOf(U, E.chargeOfDigits(D));
      const s = P.start[i], g = []; for (let k = 0; k < m; k++) g.push(k);
      for (let k = m - 1; k > 0; k--) { const r = Math.floor(Math.random() * (k + 1)); [g[k], g[r]] = [g[r], g[k]]; } // which mirror copy of space
      const ord = [...Array(m).keys()].sort((x, y) => Math.abs(2 * U.G[s * m + y] - b) - Math.abs(2 * U.G[s * m + x] - b)); // rank -> gap index
      for (let r = 0; r < m; r++) { const ax = g[ord[r]]; rank[i * m + ax] = r; sign[i * m + ax] = Math.sign(2 * U.G[s * m + ord[r]] - b) || (Math.random() < .5 ? -1 : 1); }
      for (let k = 0; k < m; k++) jit[i * m + k] = (Math.random() * 2 - 1) * j;
    }
  }
  function where(s, i, out) { const m = U.m; for (let k = 0; k < m; k++) out[i * 4 + k] = sign[i * m + k] * C[s * m + rank[i * m + k]] + jit[i * m + k]; }
  function load() { // prepare the glide from step t to t+1
    const M1 = E.push(M, U.next), md = Math.max(1, U.maxDepth);
    for (let i = 0; i < P.n; i++) {
      const s = site[i], n = U.next[s]; where(s, i, A); where(n, i, B);
      Cc[i * 4] = Math.max(0, Math.log2(M1[n] / M[s])); Cc[i * 4 + 1] = U.depth[s] / md; Cc[i * 4 + 2] = U.depth[n] / md; Cc[i * 4 + 3] = U.fate[s];
    }
    P.M1 = M1; if (scene) scene.particles(A, B, Cc);
  }
  function release() { t = 0; T = 0; M = U.W; site.set(P.start); load(); ui(); }
  function advance() { for (let i = 0; i < P.n; i++) site[i] = U.next[site[i]]; M = P.M1; t++; T = 0; load(); ui(); }

  /* ---------- probe ---------- */
  function setProbe(D) {
    const seen = new Map(), rows = []; let x = D, home = -1;
    for (let i = 0; i < 3000; i++) { const g = E.chargeOfDigits(x), key = x.join(); if (seen.has(key)) { home = seen.get(key); break; } seen.set(key, i); rows.push({ D: x, s: E.siteOf(U, g) }); x = E.kDigits(g, U.d, U.b); }
    probe = { D, rows, home, start: 0 }; const m = U.m, g0 = E.chargeOfDigits(D), ord = [...Array(m).keys()].sort((p, q) => Math.abs(2 * g0[q] - U.b) - Math.abs(2 * g0[p] - U.b));
    probe.rank = []; probe.sign = []; ord.forEach((ax, r) => { probe.rank[ax] = r; probe.sign[ax] = Math.sign(2 * g0[ax] - U.b) || 1; });
    $('num').value = fmt(D); $('num-msg').textContent = '';
    $('path').replaceChildren(...rows.slice(0, 400).map((r, i) => { const li = document.createElement('li'); li.textContent = fmt(r.D); if (i >= home) li.className = 'home'; return li; }));
    return true;
  }
  const probeAt = i => { const n = probe.rows.length, h = probe.home; return i < n ? i : h + (i - h) % (n - h); };
  const probePos = s => { const o = [0, 0, 0, 0]; for (let k = 0; k < U.m; k++) o[k] = probe.sign[k] * C[s * U.m + probe.rank[k]]; return o; };
  function buildLabels() {
    labels = []; const m = U.m, seen = [];
    U.cycles.forEach((c, i) => {
      if (i === 0) return; if (labels.length > 5 || c.length > 6) return;
      const s = c[0], p = [0, 0, 0, 0]; for (let k = 0; k < m; k++) p[k] = C[s * m + k]; if (seen.some(q => q.every((v, k) => Math.abs(v - p[k]) < .16))) return; seen.push(p);
      const pre = c[c.length - 1], text = U.b <= 36 ? fmt(E.kDigits([...U.G.slice(pre * m, pre * m + m)], U.d, U.b)) : null;
      if (text) labels.push({ p, text });
    });
  }

  /* ---------- drawing: overlay, dial, ledger ---------- */
  const ease = x => x * x * (3 - 2 * x), mix = (a, b, k) => a.map((v, i) => v + (b[i] - v) * k);
  function overlay() {
    const w = scene.cssW, h = scene.cssH, md = Math.max(1, U.maxDepth); ink.clearRect(0, 0, w, h); ink.lineCap = 'round';
    const pt = s => scene.project(scene.place(probePos(s), U.depth[s] / md, U.m));
    const i = t, a = probeAt(i), b = probeAt(i + 1), first = Math.max(0, i - 14);
    ink.lineWidth = 1.25; for (let k = first; k < i; k++) { const p = pt(probe.rows[probeAt(k)].s), q = pt(probe.rows[probeAt(k + 1)].s); ink.strokeStyle = `rgba(205,238,250,${.1 + .55 * (k - first + 1) / (i - first)})`; ink.beginPath(); ink.moveTo(p[0], p[1]); ink.lineTo(q[0], q[1]); ink.stroke(); }
    const e = ease(T), A = probe.rows[a].s, B = probe.rows[b].s, now = scene.project(scene.place(mix(probePos(A), probePos(B), e), (U.depth[A] + (U.depth[B] - U.depth[A]) * e) / md, U.m)), p0 = pt(A);
    ink.strokeStyle = 'rgba(205,238,250,.75)'; ink.beginPath(); ink.moveTo(p0[0], p0[1]); ink.lineTo(now[0], now[1]); ink.stroke();
    ink.strokeStyle = '#cdeefa'; ink.lineWidth = 1.5; ink.beginPath(); ink.arc(now[0], now[1], 7, 0, 7); ink.stroke();
    ink.font = "13px 'Martian Mono', monospace"; ink.shadowColor = '#000'; ink.shadowBlur = 6; ink.fillStyle = '#cdeefa'; if (U.b <= 36) ink.fillText(fmt(probe.rows[T < .5 ? a : b].D), now[0] + 13, now[1] - 8);
    ink.fillStyle = '#ff8a6e'; for (const l of labels) { const q = scene.project(scene.place(l.p, 0, U.m)); if (Math.hypot(q[0] - now[0], q[1] - now[1]) > 34) ink.fillText(l.text, q[0] + 10, q[1] + 18); }
    ink.shadowBlur = 0;
  }
  function dial() {
    const c = $('dial'), x = c.getContext('2d'), W = c.width, H = c.height, a = probe.rows[probeAt(t)], b = probe.rows[probeAt(t + 1)], e = ease(T); x.clearRect(0, 0, W, H); x.lineWidth = 3;
    if (U.d % 2 === 0) {
      const R = 150, cx = W / 2, cy = H / 2, g = i => [...U.G.slice(i * U.m, i * U.m + U.m)].map(v => Math.PI * (1 - v / U.b)), ga = g(a.s), turn = ga.map(v => v * (1 + e)), th = [];
      turn.forEach(v => th.push(v, -v)); x.strokeStyle = '#ffffff30'; x.beginPath(); x.arc(cx, cy, R, 0, 7); x.stroke();
      const P2 = [...th.map(v => ((v % (2 * Math.PI)) + 2 * Math.PI) % (2 * Math.PI)), 0].sort((p, q) => p - q);
      x.strokeStyle = '#ff6a4a'; x.beginPath(); P2.forEach((v, i) => x[i ? 'lineTo' : 'moveTo'](cx + R * Math.cos(v), cy - R * Math.sin(v))); x.closePath(); x.stroke();
      x.fillStyle = '#cdeefa'; for (const v of th) { x.beginPath(); x.arc(cx + R * Math.cos(v), cy - R * Math.sin(v), 11, 0, 7); x.fill(); }
      x.strokeStyle = '#efe9e6'; x.beginPath(); x.arc(cx + R, cy, 9, 0, 7); x.stroke();
    } else {
      const s = r => [...r.D].sort((p, q) => q - p), p = s(a), q = s(b), n = U.d, w = W / n;
      p.forEach((v, i) => { const y = (v + (q[i] - v) * e) / (U.b - 1) * (H - 30); x.fillStyle = '#cdeefa'; x.fillRect(i * w + 4, H - 6 - y, w - 8, y + 4); });
      x.strokeStyle = '#ff6a4a'; const m = U.m; for (let i = 0; i < n; i++) { const v = (1 - Math.ceil(i / 2) / (m + 1)) * (H - 30); x.beginPath(); x.moveTo(i * w + 2, H - 6 - v); x.lineTo(i * w + w - 2, H - 6 - v); x.stroke(); }
    }
  }
  function ledger() {
    const c = $('ledger'), x = c.getContext('2d'), W = c.width, H = c.height, n = U.H.length, top = U.H[0], X = i => 6 + i / Math.max(1, n - 1) * (W - 12), Y = v => H - 6 - v / top * (H - 14); x.clearRect(0, 0, W, H);
    x.fillStyle = '#ffffff16'; x.beginPath(); x.moveTo(X(0), Y(0)); U.H.forEach((v, i) => x.lineTo(X(i), Y(v))); x.lineTo(X(n - 1), Y(0)); x.fill();
    const k = Math.min(n - 1, t + 1 + ease(T)); x.strokeStyle = '#ffcfb0'; x.lineWidth = 3; x.beginPath(); U.H.forEach((v, i) => { if (i <= k) x[i ? 'lineTo' : 'moveTo'](X(i), Y(v)); }); const f = Math.floor(k), v = U.H[f] + ((U.H[f + 1] ?? U.H[f]) - U.H[f]) * (k - f); x.lineTo(X(k), Y(v)); x.stroke();
    x.fillStyle = '#ff6a4a'; x.beginPath(); x.arc(X(k), Y(v), 8, 0, 7); x.fill();
  }
  function ui() {
    $('t-out').textContent = t; const h = U.H[Math.min(U.H.length - 1, t + 1)]; $('mem').textContent = `Memory left: ${h.toFixed(1)} of ${U.H[0].toFixed(1)} bits`;
    const k = probeAt(t), L = $('path').children; for (let i = 0; i < L.length; i++) L[i].classList.toggle('now', i === k); if (L[k]) $('path').scrollTop = L[k].offsetTop - $('path').offsetTop - 60;
    $('dial-text').textContent = U.d % 2 ? 'Its digits, sorted. The well is where they settle on the red staircase.' : U.d === 4 ? 'Its gaps as angles. Each step doubles them, except on rare borrow lines. 6174 is the regular pentagon.' : U.d === 2 ? 'Its gap as an angle. Each step doubles it, to within one digit unit.' : 'Its gaps as angles. Each step nearly doubles them, to within one digit unit.';
  }

  /* ---------- loop ---------- */
  const rate = () => Math.min(9, Math.max(.75, U.maxDepth / 24)) * Math.pow(2, pace);
  let last = 0; const Q = { q: 90, slow: 0, dpr: Math.min(devicePixelRatio || 1, 2) };
  function size() { const r = $('stage').getBoundingClientRect(), w = Math.round(r.width), h = Math.round(r.height); scene.resize(w, h, Q.dpr); const k = devicePixelRatio || 1; if ($('ink').width !== Math.round(w * k)) $('ink').width = Math.round(w * k); if ($('ink').height !== Math.round(h * k)) $('ink').height = Math.round(h * k); ink.setTransform(k, 0, 0, k, 0, 0); const wide = innerWidth > 1080; scene.cam.lift = innerWidth > 800 && innerHeight > 620 ? .12 : 0; scene.cam.shift = wide ? .06 : 0; }
  function frame(now) {
    const dt = Math.min(.1, (now - last) / 1000 || 0); last = now;
    if (dt > .045) Q.slow++; else Q.slow = Math.max(0, Q.slow - 1); if (Q.slow > 40 && Q.dpr > .75) { Q.dpr *= .8; Q.q = Math.max(50, Q.q * .85); Q.slow = 0; } // stay fluid on weak GPUs
    if (playing) { T += dt * rate(); if (T >= 1) { if (t >= U.maxDepth + Math.ceil(rate() * 4)) release(); else advance(); } }
    if (spin && !drag) { scene.cam.yaw += dt * .035; scene.w += dt * .16; }
    draw(); requestAnimationFrame(frame);
  }
  function draw() {
    size(); const md = Math.max(1, U.maxDepth), m = U.m;
    scene.draw({ m, T, mode, cut, quality: Q.q, front: (t + ease(T)) / md, shell: Math.max(.022, .45 / md),
      fieldGain: layers.field ? (m === 3 ? (layers.parts ? .8 : 1.5) : m === 4 ? .12 : m === 1 ? .6 : layers.parts ? (U.b < 100 ? .8 : .42) : 1.5) : 0,
      partGain: layers.parts ? (m === 1 ? .035 : m === 2 ? (U.b < 30 ? .1 : .34) : m === 3 ? .1 : .075) : 0, partSize: m === 1 ? .035 : m === 2 ? (U.b < 30 ? .03 : .012) : .014 });
    overlay(); dial(); ledger();
  }

  /* ---------- input ---------- */
  let drag = null; const sky = $('sky'), touch = new Map();
  sky.addEventListener('pointerdown', e => { sky.setPointerCapture(e.pointerId); touch.set(e.pointerId, [e.clientX, e.clientY]); drag = { x: e.clientX, y: e.clientY, moved: 0 }; });
  sky.addEventListener('pointermove', e => {
    if (!touch.has(e.pointerId)) return; const o = touch.get(e.pointerId);
    if (touch.size === 2) { const k = [...touch.entries()].find(([i]) => i !== e.pointerId)[1], was = Math.hypot(o[0] - k[0], o[1] - k[1]), is = Math.hypot(e.clientX - k[0], e.clientY - k[1]); zoom(was / Math.max(20, is)); }
    else { const dx = e.clientX - o[0], dy = e.clientY - o[1]; drag.moved += Math.abs(dx) + Math.abs(dy); scene.cam.yaw -= dx * .006; tilt(dy * .006); }
    touch.set(e.pointerId, [e.clientX, e.clientY]);
  });
  const up = e => { touch.delete(e.pointerId); if (drag && drag.moved < 5 && e.type === 'pointerup') pick(e); if (drag && drag.moved >= 5) spin = false; if (!touch.size) drag = null; };
  sky.addEventListener('pointerup', up); sky.addEventListener('pointercancel', up);
  const zoom = k => { scene.cam.dist = Math.min(9, Math.max(.7, scene.cam.dist * k)); }, tilt = v => { scene.cam.pitch = Math.min(1.55, Math.max(-1.55, scene.cam.pitch + v)); };
  sky.addEventListener('wheel', e => { e.preventDefault(); zoom(Math.exp(e.deltaY * .0012)); }, { passive: false });
  sky.addEventListener('keydown', e => { const k = { ArrowLeft: () => scene.cam.yaw -= .08, ArrowRight: () => scene.cam.yaw += .08, ArrowUp: () => tilt(.06), ArrowDown: () => tilt(-.06), '+': () => zoom(.92), '=': () => zoom(.92), '-': () => zoom(1.08), ' ': () => play(!playing) }[e.key]; if (k) { e.preventDefault(); spin = false; k(); } });
  function pick(e) { // nearest drifting number to the click; adopt its original digits' gaps
    const r = sky.getBoundingClientRect(), x = e.clientX - r.left, y = e.clientY - r.top, md = Math.max(1, U.maxDepth), o = [0, 0, 0, 0]; let best = 30 * 30, hit = -1;
    for (let i = 0; i < P.n; i++) { for (let k = 0; k < U.m; k++) o[k] = A[i * 4 + k] + (B[i * 4 + k] - A[i * 4 + k]) * ease(T); const q = scene.project(scene.place(o, Cc[i * 4 + 1] + (Cc[i * 4 + 2] - Cc[i * 4 + 1]) * ease(T), U.m)); if (q[2] < 0) continue; const h = (q[0] - x) ** 2 + (q[1] - y) ** 2; if (h < best) { best = h; hit = P.start[i]; } }
    if (hit < 0) return; const g = [...U.G.slice(hit * U.m, hit * U.m + U.m)], hi = [], lo = []; let a = U.b - 1, z = a - g[0]; hi.push(a); lo.push(z);
    for (let i = 1; i < U.m; i++) { const k = g[i - 1] - g[i], q = Math.floor(k / 2); a -= q; z += k - q; hi.push(a); lo.push(z); }
    const D = [...hi, ...(U.d % 2 ? [z + Math.floor((a - z) / 2)] : []), ...lo]; for (let i = D.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [D[i], D[j]] = [D[j], D[i]]; }
    setProbe(D); release();
  }
  const play = v => { playing = v; $('play').textContent = v ? 'Pause' : 'Play'; $('play').setAttribute('aria-pressed', v); };
  const press = (box, f) => box.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', !!f(b.dataset.v)));
  const setMode = v => { mode = v; press($('mode'), x => +x === v); }, setLayers = () => press($('layers'), x => layers[x]);
  $('digits').innerHTML = [2, 3, 4, 5, 6, 7, 8, 9].map(d => `<button>${d}</button>`).join('');
  $('digits').onclick = e => { const d = +e.target.textContent; if (e.target.tagName === 'BUTTON') setWorld(d, U.b, true); };
  let pend = 0; $('base').oninput = e => { const v = +e.target.value; $('base-out').textContent = v; clearTimeout(pend); pend = setTimeout(() => setWorld(U.d, v, true), 60); };
  $('b-dn').onclick = () => setWorld(U.d, U.b - 1, true); $('b-up').onclick = () => setWorld(U.d, U.b + 1, true);
  $('play').onclick = () => play(!playing); $('step').onclick = () => { play(false); advance(); }; $('again').onclick = () => { release(); play(true); };
  $('pace').oninput = e => pace = +e.target.value; $('cut').oninput = e => cut = +e.target.value;
  $('mode').onclick = e => { if (e.target.dataset.v) setMode(+e.target.dataset.v); };
  $('layers').onclick = e => { const v = e.target.dataset.v; if (v) { layers[v] = !layers[v]; if (!layers.parts && !layers.field) layers[v === 'parts' ? 'field' : 'parts'] = true; setLayers(); } };
  $('probe-form').onsubmit = e => { e.preventDefault(); const r = parse($('num').value, U.d, U.b); if (r.err) { $('num-msg').textContent = r.err; return; } setProbe(r.D); release(); };
  $('rand').onclick = () => { randomProbe(); release(); };
  $('open-notes').onclick = () => $('notes').showModal(); $('close-notes').onclick = () => $('notes').close(); $('notes').onclick = e => { if (e.target === $('notes')) $('notes').close(); };

  function visit(i, fromHash) {
    tour = (i + TOUR.length) % TOUR.length; const x = TOUR[tour];
    $('x-title').textContent = x.t; $('x-text').textContent = x.x; $('x-kind').textContent = x.k; $('x-count').textContent = `${tour + 1}/${TOUR.length}`;
    layers = { parts: !!x.parts, field: !!x.field }; setLayers(); setMode(x.mode); cut = .82; $('cut').value = cut; spin = !calm; play(!calm);
    if (scene) { [scene.cam.yaw, scene.cam.pitch, scene.cam.dist] = x.cam; scene.w = .5; }
    setWorld(x.d, x.b); if (x.probe) { setProbe(parse(x.probe, x.d, x.b).D); release(); }
    if (!fromHash) { try { history.replaceState(null, '', '#' + x.id); } catch { location.hash = x.id; } }
  }
  $('next').onclick = () => visit(tour + 1); $('prev').onclick = () => visit(tour - 1);
  const fromHash = () => Math.max(0, TOUR.findIndex(x => '#' + x.id === location.hash));
  addEventListener('hashchange', () => visit(fromHash(), true));

  visit(fromHash(), true);
  window.__instrument = { get U() { return U; }, get t() { return t; }, seek(n) { play(false); release(); while (t < n) advance(); }, setT(v) { T = v; }, cam: scene && scene.cam, setWorld, stopSpin() { spin = false; }, set cut(v) { cut = v; } };
  if (scene) requestAnimationFrame(frame);
}
