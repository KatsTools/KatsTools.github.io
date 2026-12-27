// The LED wall: the same effects Glowdeck uses, drawn in the browser. Pick a theme to try it.
(() => {
  const hx = v => [v >> 16 & 255, v >> 8 & 255, v & 255], fr = v => v - Math.floor(v), cl = v => v < 0 ? 0 : v > 1 ? 1 : v;
  const mix = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t], dim = (c, k) => [c[0] * k, c[1] * k, c[2] * k];
  const h1 = n => { let x = Math.imul(n, 374761393) >>> 0; x = Math.imul(x ^ x >>> 13, 1274126177) >>> 0; return ((x ^ x >>> 16) >>> 0 & 0xffffff) / 16777216; };
  const h2 = (a, b) => h1(a * 7919 + b * 104729 + 13), sm = t => t * t * (3 - 2 * t);
  const noise = (x, y) => { const i = Math.floor(x), j = Math.floor(y), u = sm(x - i), v = sm(y - j), a = h2(i, j), b = h2(i + 1, j), c = h2(i, j + 1), d = h2(i + 1, j + 1); return a + (b - a) * u + (c - a) * v + (a - b - c + d) * u * v; };
  const ramp = (p, t) => { t = cl(t) * (p.length - 1); const i = Math.min(Math.floor(t), p.length - 2); return mix(p[i], p[i + 1], t - i); };
  const cyc = (p, t) => { t = fr(t) * p.length; const i = Math.floor(t) % p.length; return mix(p[i], p[(i + 1) % p.length], t - Math.floor(t)); };
  const fx = {
    wave: (p, x, y, t, s) => cyc(p, (x * .93 + y * .37) / s - t * .25),
    aurora: (p, x, y, t, s) => dim(cyc(p, noise(x * 2.2 / s + t * .21, y * 1.8 / s - t * .13) * 1.1 + t * .03), .25 + .75 * sm(cl(noise(x * 3.7 / s - t * .17 + 20, y * 2.2 / s + t * .11) * 1.35))),
    fire: (p, x, y, t) => { const h = (noise(x * 8, y * 3.5 + t * 1.7) * .65 + noise(x * 13 + 9, y * 6.5 + t * 3.1) * .35) * 1.25 - (1 - y) * .55 + .18; return dim(ramp(p, h), .15 + cl(h * 1.6) * .85); },
    rain: (p, x, y, t) => { const c = Math.floor(x * 24), d = fr(t * (.35 + .5 * h1(c + 31)) + h1(c) * 7 - y * .7); return mix(p[0], d < .05 ? p[2] : p[1], Math.exp(-d * 6)); },
    stripes: (p, x, y, t) => p[Math.floor(fr((x * .7 + y * .45) * .95 - t * .16) * p.length) % p.length],
    swirl: (p, x, y, t) => cyc(p, Math.atan2(y - .5, (x - .5) * 1.4) / 6.2832 + Math.hypot(x - .5, y - .5) * .9 - t * .15)
  };
  const themes = [
    ["Neon district", "wave", [0xFF0A78, 0x7A00FF, 0x00D5FF], 1, 1.2],
    ["Northern lights", "aurora", [0x00FF9C, 0x00B3A4, 0x6A2BFF, 0x00FFD0], .8, 1.1],
    ["Campfire", "fire", [0x240000, 0xE02A00, 0xFF8A00, 0xFFD24A], 1, 1],
    ["Code rain", "rain", [0x000800, 0x00FF55, 0xCCFFD8], 1.1, 1],
    ["Night drive", "stripes", [0x16003B, 0xFF2D95, 0x2A00A8, 0x00E1FF], .7, 1],
    ["Portal", "swirl", [0xFF7A00, 0x401000, 0x008CFF, 0x001440], 1.4, 1]
  ].map(t => ({ name: t[0], f: fx[t[1]], p: t[2].map(hx), v: t[3], s: t[4] }));

  document.querySelectorAll("[data-wall]").forEach(root => {
    const cv = root.querySelector("canvas"), g = cv.getContext("2d"), box = root.querySelector(".picks");
    let cur = themes[0], phase = 3, last = 0, seen = true, raf = 0, run = !matchMedia("(prefers-reduced-motion: reduce)").matches;
    const add = (text, fn) => { const b = document.createElement("button"); b.type = "button"; b.textContent = text; b.onclick = fn; box.append(b); return b; };
    const btns = themes.map(t => add(t.name, () => { cur = t; mark(); draw(); }));
    const pause = add("", () => { run = !run; mark(); kick(); }); pause.className = "pause";
    const mark = () => { btns.forEach((b, i) => b.setAttribute("aria-pressed", themes[i] === cur)); pause.textContent = run ? "Pause" : "Play"; };
    function draw() {
      const d = Math.min(devicePixelRatio || 1, 2), w = Math.round(cv.clientWidth * d), h = Math.round(cv.clientHeight * d); if (!w) return;
      if (cv.width !== w || cv.height !== h) { cv.width = w; cv.height = h; }
      const nx = Math.max(22, Math.min(52, Math.round(cv.clientWidth / 19))), st = w / nx, ny = Math.floor(h / st), oy = (h - ny * st) / 2; g.clearRect(0, 0, w, h);
      for (let j = 0; j < ny; j++) for (let i = 0; i < nx; i++) {
        const c = cur.f(cur.p, (i + .5) / nx, (j + .5) / ny, phase, cur.s), k = Math.max(c[0], c[1], c[2]) / 255, q = mix([24, 25, 40], c, .1 + .9 * k);
        g.fillStyle = `rgb(${q[0] | 0},${q[1] | 0},${q[2] | 0})`; g.beginPath(); g.arc((i + .5) * st, oy + (j + .5) * st, st * (.27 + .09 * k), 0, 6.2832); g.fill();
      }
    }
    function tick(t) {
      if (!run || !seen) return;
      if (!last) last = t;
      if (t - last > 32) { phase += Math.min(.1, (t - last) / 1000) * cur.v; last = t; draw(); }
      raf = requestAnimationFrame(tick);
    }
    const kick = () => { cancelAnimationFrame(raf); last = 0; raf = requestAnimationFrame(tick); };
    new IntersectionObserver(e => { seen = e[0].isIntersecting; kick(); }).observe(cv);
    new ResizeObserver(draw).observe(cv);
    mark(); draw(); kick();
  });
})();
