// Easing, tweens, pooled particles and overlay text.
const Ease = {
  linear: t => t,
  inQuad: t => t * t,
  outQuad: t => 1 - (1 - t) * (1 - t),
  inCubic: t => t * t * t,
  outCubic: t => 1 - (1 - t) ** 3,
  inOutCubic: t => (t < 0.5 ? 4 * t * t * t : 1 - (-2 * t + 2) ** 3 / 2),
  inOutSine: t => -(Math.cos(Math.PI * t) - 1) / 2,
  outBack: (t, s = 1.70158) => 1 + (s + 1) * (t - 1) ** 3 + s * (t - 1) ** 2,
  inBack: (t, s = 1.70158) => (s + 1) * t * t * t - s * t * t,
  outElastic: t =>
    t === 0 || t === 1 ? t : 2 ** (-10 * t) * Math.sin(((t * 10 - 0.75) * 2 * Math.PI) / 3) + 1,
  outBounce: t => {
    const n = 7.5625,
      d = 2.75;
    return t < 1 / d
      ? n * t * t
      : t < 2 / d
        ? n * (t -= 1.5 / d) * t + 0.75
        : t < 2.5 / d
          ? n * (t -= 2.25 / d) * t + 0.9375
          : n * (t -= 2.625 / d) * t + 0.984375;
  },
  // Constant speed with an eased start (a) and stop (d), both as fractions of the duration.
  // The area under the speed curve stays 1, so the average speed equals the linear one.
  trapezoid: (t, a = 0.2, d = 0.3) => {
    t = Math.min(1, Math.max(0, t));
    const v = 1 / (1 - a / 2 - d / 2);
    if (t < a) return (v * t * t) / (2 * a);
    if (t <= 1 - d) return v * (a / 2 + (t - a));
    const r = 1 - t;
    return 1 - (v * r * r) / (2 * d);
  }
};
const Juice = (() => {
  const J = {
    time: 0, // game clock, ms
    real: 0, // performance.now() of the last sync
    tweens: new Set(),
    seed: 77
  };
  let last = 0,
    canvas = null,
    ctx = null,
    dpr = 1,
    cw = 0,
    ch = 0,
    dirty = false;
  // ---- settings, read defensively (SETTINGS comes from the ui-shell branch)
  const media = window.matchMedia ? matchMedia('(prefers-reduced-motion: reduce)') : null;
  J.st = () => SETTINGS;
  J.reduced = () => {
    const s = J.st();
    return s.reducedMotion != null ? !!s.reducedMotion : !!(media && media.matches);
  };
  J.flashOn = () => SETTINGS.flashes && !J.reduced();
  J.battleSpeed = () => {
    const v = Number(J.st().battleSpeed);
    return v >= 1 && v <= 4 ? v : 1;
  };
  J.sfx = (name, opts) => {
    try {
      window.sfx && window.sfx(name, opts);
    } catch (e) {}
  };
  J.haptic = p => {
    try {
      if (J.st().vibration === false || J.st().haptics === false) return;
      if (window.haptic) return window.haptic(Array.isArray(p) ? 'success' : p >= 25 ? 'heavy' : 'tap');
      navigator.vibrate && navigator.vibrate(p);
    } catch (e) {}
  };
  // Deterministic visual PRNG (Math.random is reserved for the game).
  J.rnd = () => {
    let x = (J.seed = (J.seed + 0x6d2b79f5) | 0);
    x = Math.imul(x ^ (x >>> 15), x | 1);
    x ^= x + Math.imul(x ^ (x >>> 7), x | 61);
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };
  J.range = (a, b) => a + (b - a) * J.rnd();
  // ---- clock
  J.sync = (now = performance.now()) => {
    if (now <= J.real) return J.time;
    let dt = Math.min(64, now - J.real);
    J.real = now;
    J.time += dt;
    return J.time;
  };
  J.tween = (o, to, ms, ease = Ease.outCubic, done = null, opt = {}) => {
    const from = {};
    for (const k in to) from[k] = o[k];
    const tw = {
      o,
      from,
      to,
      ms: Math.max(1, ms),
      ease,
      done,
      real: !!opt.real,
      t0: null,
      delay: opt.delay || 0
    };
    J.tweens.add(tw);
    return tw;
  };
  J.later = (ms, fn, real = true) => J.tween({}, {}, ms, Ease.linear, fn, { real });
  function stepTweens(now) {
    for (const tw of J.tweens) {
      const clock = tw.real ? now : J.time;
      if (tw.t0 === null) tw.t0 = clock + tw.delay;
      const t = Math.min(1, Math.max(0, (clock - tw.t0) / tw.ms));
      if (clock < tw.t0) continue;
      const e = tw.ease(t);
      for (const k in tw.to) tw.o[k] = tw.from[k] + (tw.to[k] - tw.from[k]) * e;
      if (t >= 1) {
        J.tweens.delete(tw);
        if (tw.done)
          try {
            tw.done();
          } catch (err) {
            console.error(err);
          }
      }
    }
  }
  // ---- overlay canvas
  J.app = () => document.getElementById('app');
  function ensure() {
    const app = J.app();
    if (!app) return false;
    if (!canvas) {
      canvas = document.createElement('canvas');
      canvas.id = 'juice';
      canvas.setAttribute('aria-hidden', 'true');
      app.appendChild(canvas);
      ctx = canvas.getContext('2d');
    }
    const w = app.clientWidth,
      h = app.clientHeight,
      r = Math.min(2, Math.max(1, Math.round(window.devicePixelRatio || 1)));
    if (w !== cw || h !== ch || r !== dpr) {
      cw = w;
      ch = h;
      dpr = r;
      canvas.width = w * r;
      canvas.height = h * r;
      canvas.style.width = w + 'px';
      canvas.style.height = h + 'px';
    }
    return true;
  }
  // Rectangle of an element relative to #app (the overlay's coordinate system).
  J.rel = el => {
    const app = J.app();
    if (!el || !app) return { x: 0, y: 0, w: 0, h: 0 };
    const a = app.getBoundingClientRect(),
      r = el.getBoundingClientRect();
    return {
      x: r.left - a.left,
      y: r.top - a.top,
      w: r.width,
      h: r.height,
      cx: r.left - a.left + r.width / 2,
      cy: r.top - a.top + r.height / 2
    };
  };
  // ---- particles
  const POOL = 420,
    parts = [];
  for (let i = 0; i < POOL; i++) parts.push({ on: false });
  J.parts = parts;
  J.emit = p => {
    let q = null;
    for (let i = 0; i < POOL; i++)
      if (!parts[i].on) {
        q = parts[i];
        break;
      }
    if (!q) return null;
    Object.assign(
      q,
      {
        on: true,
        x: 0,
        y: 0,
        vx: 0,
        vy: 0,
        g: 0,
        drag: 0,
        size: 2,
        grow: 0,
        life: 0,
        max: 600,
        color: '#fff',
        kind: 'sq',
        fade: true,
        delay: 0,
        real: false,
        spin: 0,
        rot: 0,
        done: null,
        path: null,
        text: '',
        alpha: 1
      },
      p
    );
    dirty = true;
    return q;
  };
  // Radial burst. dir (radians) and spread narrow it into a cone.
  J.burst = (x, y, n, o = {}) => {
    const colors = o.colors || ['#fff'],
      sp = o.speed || 140,
      spread = o.spread ?? Math.PI * 2,
      dir = o.dir ?? -Math.PI / 2;
    if (J.reduced()) n = Math.ceil(n / 2);
    for (let i = 0; i < n; i++) {
      const a = dir + (J.rnd() - 0.5) * spread,
        v = sp * (0.35 + 0.65 * J.rnd());
      J.emit({
        x: x + (J.rnd() - 0.5) * (o.jitter || 4),
        y: y + (J.rnd() - 0.5) * (o.jitter || 4),
        vx: Math.cos(a) * v,
        vy: Math.sin(a) * v + (o.lift || 0),
        g: o.g ?? 320,
        drag: o.drag ?? 2.2,
        size: (o.size || 2) * (0.6 + 0.8 * J.rnd()),
        grow: o.grow || 0,
        max: (o.life || 520) * (0.6 + 0.6 * J.rnd()),
        color: colors[i % colors.length],
        kind: o.kind || 'sq',
        delay: o.delay || 0,
        real: !!o.real,
        rot: a
      });
    }
  };
  J.ring = (x, y, r, o = {}) =>
    J.emit({
      x,
      y,
      kind: 'ring',
      size: r,
      grow: o.grow ?? r * 3,
      max: o.life || 360,
      color: o.color || '#fff',
      width: o.width || 3,
      real: !!o.real,
      delay: o.delay || 0
    });
  // Text that pops with outBack, arcs sideways and fades.
  J.text = (x, y, str, o = {}) =>
    J.emit({
      x,
      y,
      kind: 'text',
      text: String(str),
      size: o.size || 26,
      color: o.color || '#ff7a5c',
      stroke: o.stroke || '#140c16',
      vx: o.vx ?? 0,
      vy: o.vy ?? -70,
      g: o.g ?? 90,
      drag: o.drag ?? 0.6,
      max: o.life || 1000,
      delay: o.delay || 0,
      real: o.real ?? true,
      pop: o.pop ?? 1.35,
      fade: true
    });
  // A sprite (coin, star) flying along a quadratic bezier to a target, then done().
  J.fly = (x0, y0, x1, y1, o = {}) => {
    const mx = (x0 + x1) / 2 + (o.bend ?? J.range(-60, 60)),
      my = Math.min(y0, y1) - (o.arc ?? J.range(40, 110));
    return J.emit({
      kind: o.kind || 'coin',
      path: [x0, y0, mx, my, x1, y1],
      x: x0,
      y: y0,
      max: o.ms || 620,
      delay: o.delay || 0,
      size: o.size || 7,
      real: true,
      done: o.done,
      fade: false,
      color: o.color || '#ffd463'
    });
  };
  function drawCoin(g, x, y, s, t) {
    const w = Math.max(1, Math.round(s * Math.abs(Math.cos(t * 9)))),
      h = Math.round(s);
    g.fillStyle = '#7a4a12';
    g.fillRect(x - w - 1, y - h - 1, 2 * w + 2, 2 * h + 2);
    g.fillStyle = '#ffd463';
    g.fillRect(x - w, y - h, 2 * w, 2 * h);
    g.fillStyle = '#fff3b8';
    g.fillRect(x - w, y - h, Math.max(1, w - 1), Math.max(1, h - 2));
  }
  function drawStar(g, x, y, s, color) {
    g.fillStyle = color;
    g.fillRect(x - s, y - 1, 2 * s, 2);
    g.fillRect(x - 1, y - s, 2, 2 * s);
    g.fillRect(x - s / 2, y - s / 2, s, s);
  }
  function stepParts(dtGame, dtReal, g) {
    let alive = 0;
    for (let i = 0; i < POOL; i++) {
      const p = parts[i];
      if (!p.on) continue;
      const dt = p.real ? dtReal : dtGame;
      if (p.delay > 0) {
        p.delay -= dt;
        alive++;
        continue;
      }
      p.life += dt;
      if (p.life >= p.max) {
        p.on = false;
        if (p.done)
          try {
            p.done(p);
          } catch (err) {
            console.error(err);
          }
        continue;
      }
      alive++;
      const s = dt / 1000,
        t = p.life / p.max;
      if (p.path) {
        const e = Ease.inOutSine(t),
          [x0, y0, mx, my, x1, y1] = p.path,
          u = 1 - e;
        p.x = u * u * x0 + 2 * u * e * mx + e * e * x1;
        p.y = u * u * y0 + 2 * u * e * my + e * e * y1;
      } else {
        p.vy += p.g * s;
        const k = Math.max(0, 1 - p.drag * s);
        p.vx *= k;
        p.vy *= k;
        p.x += p.vx * s;
        p.y += p.vy * s;
      }
      const a = (p.fade ? 1 - Ease.inQuad(t) : 1) * p.alpha;
      if (a <= 0.01) continue;
      g.globalAlpha = a;
      const x = Math.round(p.x),
        y = Math.round(p.y);
      if (p.kind === 'sq') {
        const z = Math.max(1, Math.round(p.size + p.grow * t));
        g.fillStyle = p.color;
        g.fillRect(x - (z >> 1), y - (z >> 1), z, z);
      } else if (p.kind === 'spark') {
        const len = Math.max(2, Math.hypot(p.vx, p.vy) * 0.03);
        g.strokeStyle = p.color;
        g.lineWidth = Math.max(1, p.size * (1 - t));
        g.beginPath();
        g.moveTo(p.x, p.y);
        g.lineTo(
          p.x - (p.vx / (Math.hypot(p.vx, p.vy) || 1)) * len,
          p.y - (p.vy / (Math.hypot(p.vx, p.vy) || 1)) * len
        );
        g.stroke();
      } else if (p.kind === 'ring') {
        g.strokeStyle = p.color;
        g.lineWidth = Math.max(1, p.width * (1 - t));
        g.beginPath();
        g.arc(p.x, p.y, p.size + p.grow * Ease.outCubic(t), 0, Math.PI * 2);
        g.stroke();
      } else if (p.kind === 'star') {
        drawStar(g, x, y, Math.max(1, Math.round(p.size * (1 - t * 0.5))), p.color);
      } else if (p.kind === 'coin') {
        g.globalAlpha = 1;
        drawCoin(g, x, y, p.size, t + i);
      } else if (p.kind === 'text') {
        const pop = t < 0.14 ? Ease.outBack(t / 0.14, 2.6) : 1,
          sc = p.pop + (1 - p.pop) * Math.min(1, t / 0.3);
        const size = Math.round(p.size * Math.max(0.2, pop) * (t < 0.14 ? 1 : sc));
        g.globalAlpha = t > 0.72 ? a * (1 - (t - 0.72) / 0.28) : 1;
        g.font = '900 ' + size + 'px "Trebuchet MS","Arial Black",sans-serif';
        g.textAlign = 'center';
        g.textBaseline = 'middle';
        g.lineJoin = 'round';
        g.lineWidth = Math.max(3, size * 0.16);
        g.strokeStyle = p.stroke;
        g.strokeText(p.text, x, y);
        g.fillStyle = p.color;
        g.fillText(p.text, x, y);
      }
    }
    g.globalAlpha = 1;
    return alive;
  }
  // ---- flash
  const flash = { a: 0, color: '#fff', ms: 1, t: 0 };
  J.flash = (color = '#fff', a = 0.35, ms = 160) => {
    if (!J.flashOn()) return;
    if (J.reduced()) a *= 0.5;
    Object.assign(flash, { color, a, ms, t: 0 });
    dirty = true;
  };
  // ---- DOM banners (crisp text, CSS keyframes do the motion)
  J.banner = (html, cls = '', ms = 1100, parent = null) => {
    const host = parent || J.app();
    if (!host) return null;
    const el = document.createElement('div');
    el.className = 'jBanner ' + cls;
    el.innerHTML = typeof localize === 'function' ? localize(html) : html;
    el.style.setProperty('--ms', ms + 'ms');
    host.appendChild(el);
    J.later(ms, () => el.remove());
    return el;
  };
  // ---- per-frame hooks registered by other juice files
  J.hooks = new Set();
  J.busy = () => dirty || J.tweens.size > 0 || flash.a > 0;
  function frame(now) {
    requestAnimationFrame(frame);
    const prevReal = J.real || now,
      prevTime = J.time;
    J.sync(now);
    const dtReal = Math.min(64, now - (last || now));
    last = now;
    const dtGame = J.time - prevTime;
    stepTweens(now);
    for (const h of J.hooks)
      try {
        h(now, dtReal, dtGame);
      } catch (err) {
        console.error(err);
        J.hooks.delete(h);
      }
    if (!dirty && flash.a <= 0) return;
    if (!ensure()) return;
    ctx.setTransform(1, 0, 0, 1, 0, 0);
    ctx.clearRect(0, 0, canvas.width, canvas.height);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    ctx.imageSmoothingEnabled = false;
    if (flash.a > 0) {
      flash.t += dtReal;
      const k = 1 - flash.t / flash.ms;
      if (k <= 0) flash.a = 0;
      else {
        ctx.globalAlpha = flash.a * k * k;
        ctx.fillStyle = flash.color;
        ctx.fillRect(0, 0, cw, ch);
        ctx.globalAlpha = 1;
      }
    }
    const n = stepParts(dtGame, dtReal, ctx);
    if (!n && flash.a <= 0) {
      dirty = false;
      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.clearRect(0, 0, canvas.width, canvas.height);
    }
    void prevReal;
  }
  J.start = () => {
    if (J.started) return;
    J.started = true;
    J.real = performance.now();
    requestAnimationFrame(frame);
  };
  J.drawCoin = drawCoin;
  J.drawStar = drawStar;
  return J;
})();
