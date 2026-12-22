const relicCache = [];
// Portrait motion is sampled from elapsed seconds, independent of game RNG.
// The feet stay planted. Helmet, hands and neck rise together on inhalation.
function portrait22(c, id, time, x, y, size, flip = false) {
  if (!(size > 0)) return;
  sprite(null, 0, id);
  let pic = portraits[id],
    type = jobs[id].pic,
    spirit = type === 'shade' || type === 'spirit',
    myth = ['griffin', 'phoenix', 'hydra', 'titan', 'dragon', 'lunaris', 'emberwyrm', 'frostwyrm'].includes(
      id
    );
  let q = time * 2.36 + id.length,
    up = Math.round((1 + Math.sin(q)) * 0.84),
    lift = spirit ? Math.round(Math.sin(time * 2.8 + id.length) * 1.6) : 0;
  let above = type === 'horse' ? 31 : 43;
  if (myth) {
    // The wings, tail and many heads have independent joints in this pose.
    let k = Math.floor(((time * 0.61) % 1) * 16),
      key = id + ':breathe:' + k;
    if (!portrait22.anim) portrait22.anim = new Map();
    let cache = portrait22.anim;
    if (!cache.has(key)) {
      let frame = document.createElement('canvas'),
        prior = C;
      frame.width = frame.height = 64;
      try {
        C = frame.getContext('2d');
        character(0, 0, id, 'idle', k / 16);
      } finally {
        C = prior;
      }
      if (cache.size >= 80) cache.delete(cache.keys().next().value);
      cache.set(key, frame);
    }
    pic = cache.get(key);
    up = 0;
    lift = 0;
  }
  c.save();
  c.imageSmoothingEnabled = false;
  c.translate(x, y + (lift * size) / 64);
  c.scale(flip ? -size / 64 : size / 64, size / 64);
  if (up > 0 && !spirit) {
    // Only the chest expands. Both boots and the eye line retain their crisp contours.
    let shoulder = above - 11;
    c.drawImage(pic, 0, 0, 64, shoulder, -32, -32 - up, 64, shoulder);
    c.drawImage(pic, 0, shoulder, 64, 11, -32, shoulder - 32 - up, 64, 11 + up);
    c.drawImage(pic, 0, above, 64, 64 - above, -32, above - 32, 64, 64 - above);
  } else c.drawImage(pic, -32, -32, 64, 64);
  c.restore();
  breathe22(c, id, time, x, y + ((lift - (spirit ? 0 : up)) * size) / 64, size, flip);
}
function breathe22(c, id, time, x, y, size, flip = false) {
  if (!(size > 0)) return;
  const { PI, sin, cos, min, max, round } = Math,
    d = jobs[id],
    type = d.pic;
  const [tone, mark] = (insignia[id] || 'blue plain').split(' '),
    [deep, mid, bright] = heraldry[tone] || heraldry.blue;
  const frost = '#daffff',
    warm = '#ffdc96',
    white = '#ffffed',
    light = '#9cfff0',
    red = '#ff7948';
  const is = (...a) => a.includes(type),
    one = (...a) => a.includes(id);
  const mage = is('prelate', 'mage', 'warlock'),
    ghost = is('shade', 'spirit'),
    ranger = is('woods', 'hunter', 'bow'),
    mounted = is('horse'),
    corpse = is('dead');
  const myth = one('griffin', 'phoenix', 'hydra', 'titan', 'dragon', 'lunaris', 'emberwyrm', 'frostwyrm');
  const tau = PI * 2,
    q = time + id.length * 0.293 + id.charCodeAt(0) * 0.211,
    beat = sin(q * 2.37),
    wind = sin(q * 3.1 + beat),
    alpha = c.globalAlpha;
  c.save();
  c.translate(x, y);
  c.scale(flip ? -size / 64 : size / 64, size / 64);
  c.translate(-32, -32);
  c.beginPath();
  c.rect(0, 0, 64, 64);
  c.clip();
  c.shadowBlur = 0;
  function box(x, y, w, h, col, a = 1) {
    if (a <= 0) return;
    c.globalAlpha = alpha * min(a, 1);
    c.fillStyle = col;
    c.fillRect(round(x), round(y), round(w), round(h));
  }
  function bloom(x, y, r, col, a) {
    if (a <= 0 || r <= 0) return;
    let g = c.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, col);
    g.addColorStop(1, col + '00');
    c.globalAlpha = alpha * min(1, a);
    c.fillStyle = g;
    c.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  function spark(x, y, p, col = frost, r = 3) {
    if (p < 0.08) return;
    let s = round(p * r);
    bloom(x, y, s * 2.3, col, p * 0.48);
    box(x - s, y, 1 + s * 2, 1, col, p);
    box(x, y - s, 1, 1 + s * 2, col, p);
    box(x, y, 1, 1, white, p * 1.6);
  }
  function glint(x, y, u, v, col, delay = 0, speed = 1) {
    let p = (((q + delay) * speed) % 3.87) / 0.72;
    if (p >= 1) return;
    let w = sin(p * PI);
    spark(x + p * (u - x), y + p * (v - y), w, col, w > 0.92 ? 4 : 2);
  }
  function motes(x, y, n, col, height, width) {
    for (let i = 0; i < n; i++) {
      let f = (time * (0.57 + i * 0.041) + i * 0.381 + id.length * 0.12) % 1,
        p = sin(f * PI);
      let a = x + sin(tau * f + i * 2.3) * 2.1 + sin(i * 4.3) * width,
        b = y - f * height;
      box(a, b, 1, p > 0.75 ? 2 : 1, col, p * 0.9);
      if (i % 3 === 0) spark(a, b, p * 0.84, col, 2);
    }
  }
  if (myth) {
    if (id === 'phoenix' || id === 'dragon' || id === 'emberwyrm') {
      motes(15, 54, 6, warm, 32, 12);
      motes(47, 37, 3, red, 23, 11);
      bloom(29, 34, 19, '#ff6a1a', 0.15 + 0.09 * beat);
    } else if (id === 'griffin') {
      glint(35, 37, 41, 38, light, 1.3);
      glint(8, 10, 20, 24, warm);
    } else if (id === 'hydra') motes(36, 52, 5, '#b3ffae', 34, 21);
    else glint(12, 21, 34, 19, frost);
  } else if (ghost) {
    let col = tone === 'iron' || tone === 'blue' ? light : bright;
    for (let a of [26, 38]) {
      bloom(a, 26, 6, col, 0.24 + 0.19 * beat);
      box(a, 26, 2, 1, white, 0.61 + 0.39 * beat);
    }
    motes(9, 58, 4, col, 39, 7);
    motes(50, 53, 4, col, 34, 6);
    for (let i = 0; i < 4; i++) {
      let p = q * 2.7 + i * 1.41;
      spark([5, 50, 53, 15][i], [29, 44, 19, 10][i] + 2 * sin(p), 0.52 + 0.47 * cos(p), col, 2);
    }
    bloom(30, 40, 9, bright, 0.24 + 0.16 * wind);
    glint(29, 39, 31, 40, frost, 0.3, 1.2);
  } else {
    if (mounted) {
      c.save();
      c.translate(3, -1);
      c.scale(0.75, 0.8);
    }
    if (mage) {
      let col = is('prelate') ? warm : bright;
      bloom(48.5, 20, 10 + beat * 2, col, 0.35 + 0.18 * beat);
      spark(48, 20, 0.62 + 0.35 * wind, col, 3);
      motes(49, 20, 4, col, 17, 7);
      bloom(12, 45, 6, bright, 0.16 + 0.15 * beat);
      glint(13, 42, 12, 48, bright, 0.85, 1.23);
    } else if (one('gunner')) {
      glint(31, 40, 49, 31, frost, 0, 1.1);
      motes(52, 30, 3, '#ccc0af', 10, 3);
    } else if (mark === 'spear' || one('rider', 'marshal', 'lancer', 'peasant') || mark === 'shovel') {
      glint(49, 11, 45, 20, frost, 0.23);
      glint(48, 20, 49, 10, warm, 1.06, 1.17);
    } else if (id === 'slinger') glint(50, 14, 51, 18, frost);
    else if (mark === 'crossbow') glint(49, 35, 53, 32, frost, -0.1);
    else if (ranger) glint(46, 40, 58, 40, frost, 1.1);
    else {
      glint(48, 31, 50, 12, frost, 0.21);
      glint(44, 37, 50, 37, warm, 1.72, 0.92);
    }
    if (mounted) c.restore();
    if (corpse) {
      for (let a of [24, 36]) bloom(a, 23, 5, bright, 0.25 + 0.22 * sin(q * 3.7));
      if (mark === 'fumes') motes(26, 17, 5, bright, 16, 15);
      glint(15, 37, 10, 40, warm, 0.6);
    } else if (mage || ranger || is('peasant', 'bandit')) {
      // The eyelids briefly cover the pupils. Never overwrite the hood or scarf.
      let blink = q % 4.36;
      if (blink < 0.14) {
        let h = blink < 0.04 || blink > 0.1 ? 2 : 3;
        for (let i of [27, 36]) {
          box(i, 23, 3, h, mark === 'mask' ? deep : '#ffcd8b');
          box(i, 23 + h, 3, 1, '#362134');
        }
      }
      if (is('woods') || mark === 'feather') {
        for (let i = 0; i < 5; i++) {
          let d = sin(q * 4 + i * 0.45) * 1.25;
          box(
            4 + i,
            6 + i + d,
            2,
            1,
            one('woods', 'rWoods', 'gunner') ? '#ffcd81' : bright,
            0.48 + 0.24 * wind
          );
        }
      }
      if (mark === 'scarf') box(6, 29 + wind, 6, 1, bright, 0.6);
      // A narrow embroidered ripple at the hem, in the unit's own palette.
      if (!mage) {
        for (let i = 0; i < 7; i++)
          box(9 + i, 56 - i * 0.25 + sin(q * 3 + i * 0.55) * 0.8, 1, 1, bright, 0.42);
      }
    } else {
      if (mounted) {
        c.save();
        c.translate(3, -1);
        c.scale(0.75, 0.8);
      }
      if (one('hero', 'lord', 'knight') || mark === 'plume' || mark === 'feather') {
        for (let i = 0; i < 11; i++)
          box(5 + i, 10 - i * 0.49 + sin(q * 4 + i * 0.34) * 1.2, 2, 1, bright, 0.73);
      }
      let eye = id === 'lord' ? red : bright;
      box(26, 24, 4, 1, eye, 0.62 + 0.38 * beat);
      box(36, 24, 4, 1, eye, 0.62 + 0.38 * beat);
      glint(18, 19, 33, 19, frost, 1.61);
      if (mark === 'crown' || id === 'lord') glint(28, 11, 30, 13, warm, 0.2, 0.9);
      if (mounted) c.restore();
      if (id === 'lord') {
        motes(9, 53, 4, red, 28, 5);
        motes(54, 48, 3, warm, 28, 5);
      } else if (mounted) glint(13, 33, 20, 30, warm, 0.47, 1.18);
      else glint(6, 38, 13, 35, warm, 0.47, 1.18);
    }
    if (mark === 'halo' || mark === 'moon') motes(26, 16, 3, warm, 11, 14);
  }
  c.restore();
}

// Enamel, hammered bronze and glass. One native pixel is one chisel mark.
function drawLoot22(c, id) {
  const { round, abs, ceil, max, min, cos, sin, PI } = Math,
    img = c.createImageData(48, 48),
    a0 = new Uint32Array(2304),
    out = new Uint32Array(img.data.buffer);
  function rgb(v) {
    let h = parseInt(v.replace('#', ''), 16);
    return (0xff000000 | ((h & 255) << 16) | (h & 65280) | (h >> 16)) >>> 0;
  }

  const [K, I, A, B, M, F, H, G, Y, R, W, L, Z, T, Q, N, O, J, E, U, V, X, D, S] = [
    '0c1521',
    '202033',
    '244348',
    '387266',
    '48b292',
    '7cf4ce',
    'defcf0',
    'bb7038',
    'f6b44f',
    'ffe895',
    'fffdf0',
    'a1c6ce',
    '5d7b91',
    '37485e',
    '65d8ff',
    '462131',
    '814032',
    'df5334',
    'ffab67',
    '2b3a78',
    '345ea5',
    '74b6ef',
    '47643c',
    'a6d571'
  ].map(rgb);
  let mat = [1, 0, 0, 1, 0, 0];
  function at(tx, ty, ang, cb, sx = 1, sy = sx) {
    let prev = mat,
      [a, b, c, h, e, f] = mat,
      u = cos(ang),
      v = sin(ang);
    mat = [
      (a * u + c * v) * sx,
      (b * u + h * v) * sx,
      (c * u - a * v) * sy,
      (h * u - b * v) * sy,
      e + a * tx + c * ty,
      f + b * tx + h * ty
    ];
    cb();
    mat = prev;
  }
  function p(col, ...vertices) {
    let [a, b, c, h, e, f] = mat,
      lo = 48,
      hi = 0,
      n = vertices.length;
    for (let i = 0; i < n; i += 2) {
      let u = vertices[i],
        v = vertices[i + 1],
        xx = round(a * u + c * v + e),
        yy = round(b * u + h * v + f);
      vertices[i] = xx;
      vertices[i + 1] = yy;
      lo = min(lo, yy);
      hi = max(hi, yy);
    }
    for (let v = max(0, lo); v < min(48, hi); v++) {
      let hits = [];
      for (let i = 0, j = n - 2; i < n; j = i, i += 2) {
        let u = vertices[i + 1],
          w = vertices[j + 1];
        if (u > v === w > v) continue;
        hits.push(round(vertices[i] + ((v + 0.5 - u) * (vertices[j] - vertices[i])) / (w - u)));
      }
      if (hits.length > 2) hits.sort((a, b) => a - b);
      else if (hits[0] > hits[1]) {
        let tmp = hits[0];
        hits[0] = hits[1];
        hits[1] = tmp;
      }
      for (let z = 0; z + 1 < hits.length; z += 2)
        if (hits[z + 1] > 0 && hits[z] < 48)
          a0.fill(col, v * 48 + max(0, hits[z]), v * 48 + min(48, hits[z + 1]));
    }
  }
  function r(col, u, v, w = 1, h = 1) {
    p(col, u, v, u + w, v, u + w, v + h, u, v + h);
  }
  function l(col, width, ...xy) {
    let [a, b, c, h, e, f] = mat,
      old;
    for (let i = 0; i < xy.length; i += 2) {
      let u = xy[i],
        v = xy[i + 1],
        xx = a * u + c * v + e,
        yy = b * u + h * v + f;
      if (old) {
        let dx = xx - old[0],
          dy = yy - old[1],
          steps = max(1, ceil(max(abs(dx), abs(dy))));
        for (let k = 0; k <= steps; k++) {
          let X = round(old[0] + (dx * k) / steps - (width - 1) / 2),
            Y = round(old[1] + (dy * k) / steps - (width - 1) / 2);
          if (X >= 48 || X + width <= 0) continue;
          for (let q = max(0, Y); q < min(48, Y + width); q++)
            a0.fill(col, q * 48 + max(X, 0), q * 48 + min(X + width, 48));
        }
      }
      old = [xx, yy];
    }
  }
  function o(col, x, y, w, h = w) {
    const vertices = [];
    for (let i = 0; i < 36; i++) {
      const a = (i * PI) / 18;
      vertices.push(x + w * cos(a), y + h * sin(a));
    }
    p(col, ...vertices);
  }
  function shine(x, y, n = 2, col = R) {
    r(col, x - n, y, n * 2 + 1);
    r(col, x, y - n, 1, n * 2 + 1);
    r(W, x - 1, y, 3);
    r(W, x, y - 1, 1, 3);
  }
  function gem(x, y, n, base = V, lit = Q, shade = U) {
    at(x, y, 0, () => {
      p(K, 0, -n - 2, n + 2, 0, 0, n + 2, -n - 2, 0);
      p(base, 0, -n, n, 0, 0, n, -n, 0);
      p(shade, -n, 0, 0, 1, n, 0, 0, n);
      p(lit, -n, 0, 0, -n, 0, -1);
      p(lit, 0, n - 1, n - 1, 0, 2, 2);
      l(W, 1, -n + 2, 0, 0, -n + 2);
      r(W, -2, -2, 2, 2);
    });
  }
  function rim(x, y, w, h = w, metal = false) {
    let [a, b, d, e] = metal ? [T, Z, L, H] : [O, G, Y, R];
    o(K, x, y, w + 1, h + 1);
    o(a, x, y, w, h);
    o(b, x, y - 1, w - 0.7, h - 1);
    p(
      d,
      x - w,
      y,
      x - w + 2,
      y - h * 0.55,
      x - w * 0.6,
      y - h * 0.8,
      x - w * 0.19,
      y - h,
      x + w * 0.4,
      y - h + 1,
      x,
      y,
      x - w * 0.6,
      y + h * 0.6
    );
    p(
      e,
      x - w + 3,
      y - h * 0.59,
      x - w * 0.52,
      y - h * 0.86,
      x - w * 0.12,
      y - h + 1,
      x - w * 0.5,
      y - h * 0.6
    );
    p(
      d,
      x + w * 0.9,
      y + h * 0.34,
      x + w * 0.75,
      y + h * 0.6,
      x + w * 0.39,
      y + h * 0.86,
      x + w * 0.3,
      y + h * 0.6
    );
    o(a, x, y, w - 4, h - 4);
    o(K, x, y, w - 5, h - 5);
  }
  function loop() {
    rim(24, 8, 6, 6);
    o(0, 24, 8, 3);
  }
  function mirror(fn) {
    for (let i of [1, -1]) at(24, 0, 0, fn, i, 1);
  }
  function spin(ang, fn) {
    at(24, 24, ang, () => at(-24, -24, 0, fn));
  }
  function leaf(x, y, ang, s = 1) {
    at(
      x,
      y,
      ang,
      () => {
        p(A, 0, 1, -5, -4, -5, -11, 2, -16, 5, -10, 5, -4);
        p(D, 0, -1, -4, -5, -4, -10, 2, -15, 4, -10, 3, -4);
        p(S, -4, -5, -4, -10, 2, -15, 0, -6);
        l(R, 1, 0, 0, -1, -5, 1, -12);
      },
      s
    );
  }
  function bronze(x, y, w, h) {
    r(N, x - 1, y - 1, w + 2, h + 2);
    r(O, x, y, w, h);
    r(G, x, y, w - 2, h - 1);
    r(Y, x, y, w - 5, 2);
    r(R, x + 2, y, 5, h - 2);
    r(Y, x + w - 5, y + 1, 2, h - 2);
    r(W, x + 3, y, 4);
  }
  switch (id) {
    case 0:
      // Fang set into a leaf-clasp necklace.
      spin(0.28, () => {
        rim(24, 15, 12, 11);
        o(0, 24, 15, 8, 7);
        p(N, 13, 16, 36, 16, 35, 27, 32, 34, 25, 40, 16, 44, 12, 45, 19, 36, 20, 29);
        p(G, 15, 18, 34, 17, 34, 27, 29, 35, 24, 39, 14, 44, 20, 33);
        p(L, 16, 17, 32, 18, 31, 28, 26, 36, 17, 42, 21, 31);
        p(R, 16, 18, 31, 18, 29, 29, 24, 36, 17, 42, 21, 31);
        p(W, 18, 20, 25, 20, 26, 28, 22, 36, 23, 29);
        p(N, 10, 12, 38, 12, 36, 23, 25, 28, 12, 23);
        p(G, 11, 13, 37, 13, 35, 22, 24, 26, 13, 22);
        l(R, 2, 12, 14, 36, 14);
        l(Y, 2, 13, 20, 24, 24, 35, 20);
        r(O, 15, 16, 3, 4);
        r(O, 30, 16, 3, 4);
        gem(24, 19, 6, J, E, N);
        shine(14, 14, 3);
      });
      break;
    case 1:
      // Teal cloak with silver fur and a bronze leaf clasp.
      p(U, 7, 18, 16, 6, 29, 5, 39, 16, 40, 29, 45, 40, 31, 43, 20, 39, 4, 43, 9, 29);
      p(V, 8, 18, 19, 8, 37, 16, 38, 32, 42, 39, 32, 40, 21, 36, 7, 40, 11, 29);
      p(B, 8, 18, 21, 14, 37, 18, 37, 28, 32, 22, 33, 38, 23, 35, 24, 24, 18, 36, 10, 38);
      p(M, 11, 19, 21, 20, 11, 36, 14, 27);
      p(M, 27, 21, 31, 23, 31, 35);
      p(A, 19, 35, 26, 19, 24, 32, 25, 37);
      p(A, 35, 25, 40, 38, 36, 39);
      l(Y, 2, 7, 40, 20, 37, 32, 41, 43, 39);
      l(R, 1, 7, 39, 20, 36, 27, 38);
      p(T, 7, 18, 14, 7, 29, 5, 39, 15, 30, 20, 24, 25);
      p(L, 7, 16, 14, 7, 29, 5, 38, 14, 26, 22);
      p(H, 8, 16, 14, 8, 28, 6, 32, 9, 19, 11, 19, 15, 24, 20);
      p(A, 14, 15, 20, 10, 29, 10, 34, 13, 25, 20);
      p(K, 18, 15, 25, 11, 32, 14, 25, 20);
      l(Y, 2, 9, 16, 24, 22, 36, 16);
      gem(25, 21, 5, M, F, A);
      shine(14, 10, 3, H);
      break;
    case 2:
      p(
        A,
        7,
        39,
        9,
        23,
        14,
        16,
        15,
        21,
        19,
        11,
        30,
        6,
        42,
        4,
        41,
        14,
        36,
        21,
        40,
        20,
        31,
        30,
        20,
        32,
        23,
        34
      );
      p(
        B,
        8,
        38,
        10,
        23,
        14,
        18,
        14,
        23,
        20,
        12,
        30,
        7,
        41,
        5,
        39,
        14,
        31,
        23,
        37,
        22,
        30,
        28,
        18,
        32,
        20,
        34
      );
      p(M, 9, 36, 15, 25, 20, 13, 31, 7, 41, 5, 32, 16, 34, 15, 24, 24, 34, 23, 21, 27, 17, 31, 19, 33);
      p(F, 14, 29, 20, 13, 25, 10, 24, 15, 29, 8, 41, 5, 29, 13, 21, 23);
      l(H, 1, 19, 21, 20, 14, 29, 8, 40, 5);
      l(F, 1, 23, 23, 31, 22);
      l(F, 1, 16, 28, 23, 28);
      l(O, 3, 5, 43, 15, 30, 22, 21, 37, 8);
      l(R, 2, 5, 43, 15, 30, 22, 21, 37, 8);
      l(W, 1, 9, 37, 20, 23, 38, 8);
      l(G, 5, 8, 31, 16, 37);
      l(Y, 3, 8, 30, 16, 36);
      r(W, 9, 31, 3);
      shine(35, 9, 4, H);
      shine(9, 19, 2, F);
      break;
    case 3: {
      const iris = rgb('7751b5'),
        violet = rgb('d69dff'),
        night = rgb('302155');
      rim(24, 24, 18, 20, true);
      o(night, 24, 24, 14, 16);
      p(iris, 12, 25, 15, 14, 23, 9, 32, 13, 21, 13, 14, 22, 17, 32);
      p(iris, 15, 35, 28, 32, 37, 21, 36, 31, 30, 38, 22, 39);
      p(violet, 24, 11, 18, 16, 16, 24, 20, 30, 27, 33, 35, 30, 30, 35, 23, 37, 16, 33, 12, 26, 13, 18);
      p(
        W,
        24,
        11,
        19,
        15,
        17,
        21,
        19,
        26,
        24,
        30,
        30,
        31,
        35,
        29,
        31,
        33,
        23,
        34,
        17,
        31,
        14,
        26,
        14,
        19,
        18,
        14
      );
      shine(28, 20, 5, violet);
      shine(32, 26, 2, H);
      shine(13, 10, 3, W);
      gem(24, 40, 4, iris, violet, night);
      break;
    }
    case 4:
      p(I, 5, 22, 10, 8, 29, 4, 42, 12, 41, 34, 30, 43, 11, 40);
      p(T, 6, 22, 11, 9, 29, 5, 41, 13, 38, 32, 28, 40, 12, 37);
      p(Z, 6, 22, 11, 9, 29, 5, 39, 13, 30, 11, 14, 15, 9, 31);
      p(L, 11, 9, 29, 5, 23, 9, 13, 12, 8, 21);
      p(I, 11, 26, 15, 14, 28, 10, 37, 16, 34, 29, 26, 37, 15, 34);
      l(O, 7, 20, 35, 27, 14, 15, 24, 32, 27, 30, 16);
      l(J, 5, 20, 35, 27, 14, 15, 24, 32, 27, 30, 16);
      l(Y, 2, 20, 35, 27, 14, 15, 24, 32, 27, 30, 16);
      l(W, 1, 20, 33, 26, 16, 16, 24);
      shine(27, 14, 4);
      shine(37, 34, 2, Y);
      r(Y, 35, 5, 2, 2);
      break;
    case 5:
      spin(0.54, () => {
        rim(24, 27, 15, 16);
        o(0, 24, 28, 9, 10);
        l(R, 1, 12, 29, 15, 36, 18, 38);
        l(G, 2, 14, 24, 18, 21, 31, 21, 35, 26);
        p(N, 9, 11, 16, 6, 32, 6, 39, 11, 36, 21, 24, 24, 11, 20);
        p(G, 10, 12, 16, 7, 32, 7, 37, 12, 34, 20, 24, 23, 12, 19);
        p(Y, 10, 12, 16, 7, 32, 7, 36, 12, 24, 20, 12, 17);
        p(R, 11, 12, 16, 7, 24, 7, 14, 16);
        gem(24, 13, 10, V, Q, U);
        shine(18, 9, 4, H);
        r(R, 12, 17, 3);
        r(R, 32, 15, 3);
        shine(30, 40, 2);
      });
      break;
    case 6:
      p(I, 5, 6, 20, 11, 24, 9, 28, 11, 43, 6, 40, 21, 42, 34, 32, 33, 24, 44, 16, 33, 6, 34, 8, 21);
      mirror(() => {
        p(V, 0, 11, 17, 8, 14, 22, 16, 32, 8, 31, 0, 43);
        p(B, 2, 27, 15, 21, 9, 31, 2, 37);
        l(F, 1, 4, 30, 10, 25);
        l(M, 2, 10, 29, 14, 26);
        p(G, 0, 16, 17, 8, 15, 19, 8, 27, 0, 23);
        p(Y, 0, 16, 17, 8, 9, 22, 0, 21);
        o(R, 7, 19, 6);
        o(I, 7, 19, 5);
        o(F, 6, 19, 3);
        r(K, 6, 18, 2, 4);
        r(W, 5, 17, 2, 2);
        l(G, 4, 0, 17, 13, 10);
        l(R, 2, 0, 16, 14, 9);
      });
      p(Y, 20, 22, 28, 22, 24, 29);
      r(W, 21, 22, 4);
      gem(24, 34, 5, B, F, A);
      shine(13, 11, 3);
      break;
    case 7:
      loop();
      rim(24, 26, 18);
      o(V, 24, 26, 13);
      o(U, 24, 27, 11);
      p(
        B,
        11,
        30,
        17,
        26,
        20,
        20,
        24,
        17,
        30,
        17,
        35,
        22,
        29,
        20,
        26,
        23,
        26,
        27,
        31,
        29,
        37,
        25,
        34,
        32,
        28,
        37,
        16,
        34
      );
      p(
        M,
        11,
        30,
        16,
        27,
        22,
        18,
        29,
        17,
        34,
        20,
        28,
        20,
        25,
        23,
        24,
        27,
        28,
        31,
        35,
        29,
        30,
        34,
        23,
        32,
        19,
        29
      );
      l(H, 2, 12, 30, 17, 26, 21, 20, 25, 18, 30, 18, 33, 20);
      l(F, 2, 28, 20, 24, 23, 24, 27, 27, 30, 31, 30, 35, 28);
      l(F, 1, 16, 32, 21, 32, 27, 36);
      gem(24, 41, 3, M, F, A);
      shine(14, 15, 3, H);
      break;
    case 8:
      spin(-0.19, () => {
        p(K, 11, 5, 36, 5, 39, 9, 39, 41, 11, 41, 7, 37, 7, 9);
        r(O, 10, 7, 28, 33);
        r(L, 12, 34, 25, 5);
        r(R, 12, 35, 24, 3);
        r(G, 10, 37, 25);
        r(W, 13, 35, 17);
        r(N, 8, 6, 29, 30);
        r(O, 9, 6, 26, 28);
        r(J, 10, 7, 24, 24);
        r(O, 16, 9, 17, 21);
        r(N, 18, 11, 13, 17);
        r(Y, 10, 6, 3, 28);
        r(R, 10, 7, 1, 25);
        r(O, 11, 14, 2);
        r(O, 11, 28, 2);
        l(Y, 1, 16, 32, 16, 8, 34, 8, 34, 32, 16, 32);
        p(R, 25, 11, 27, 18, 33, 20, 27, 22, 25, 29, 23, 22, 17, 20, 23, 18);
        gem(25, 20, 4, J, Y, O);
        for (let j of [7, 29]) {
          r(Y, 31, j, 5, 4);
          r(R, 32, j, 3);
          r(O, 33, j + 2);
        }
        p(A, 26, 35, 33, 35, 33, 45, 29, 42, 26, 44);
        r(M, 27, 35, 3, 7);
        shine(15, 9, 2, W);
      });
      break;
    case 9:
      p(N, 11, 6, 36, 10, 29, 27, 38, 31, 43, 35, 43, 42, 10, 42, 10, 33, 15, 25);
      p(O, 13, 8, 35, 11, 27, 28, 39, 33, 41, 39, 12, 39, 12, 34, 18, 25);
      p(G, 15, 10, 28, 12, 23, 23, 28, 29, 38, 34, 39, 36, 17, 32, 21, 22);
      p(E, 17, 11, 23, 12, 20, 23);
      r(Y, 33, 33, 5, 2);
      l(G, 5, 12, 8, 35, 12);
      l(R, 2, 13, 7, 35, 11);
      l(N, 5, 13, 39, 41, 39);
      l(Y, 2, 13, 38, 41, 38);
      p(T, 20, 29, 9, 25, 6, 19, 11, 20, 5, 15, 3, 4, 14, 9, 19, 18);
      p(L, 19, 27, 10, 24, 8, 21, 15, 23, 7, 15, 4, 5, 13, 10);
      p(W, 18, 25, 11, 15, 5, 6, 14, 11);
      l(H, 2, 8, 18, 15, 22);
      l(Y, 3, 18, 28, 29, 25);
      gem(22, 27, 4, B, F, A);
      shine(31, 11, 3);
      break;
    case 10:
      loop();
      rim(24, 26, 19);
      o(A, 24, 26, 14);
      o(I, 24, 26, 12);
      for (let n = 0; n < 8; n++)
        at(24, 26, (n * PI) / 4, () => {
          r(n % 2 ? L : R, -1, -14, 2, n % 2 ? 3 : 5);
          if (!(n % 2)) r(W, 0, -12, 1, 2);
        });
      p(K, 11, 39, 19, 20, 37, 13, 29, 31);
      p(L, 12, 38, 19, 23, 28, 30);
      p(W, 12, 38, 19, 23, 23, 27);
      p(J, 19, 23, 36, 14, 28, 30);
      p(E, 19, 23, 36, 14, 24, 26);
      l(W, 1, 19, 23, 33, 16);
      gem(24, 26, 3, G, R, O);
      shine(11, 14, 3);
      r(Y, 37, 37, 2, 2);
      break;
    case 11:
      p(T, 4, 11, 15, 21, 24, 4, 33, 21, 44, 11, 39, 35, 24, 41, 9, 35);
      mirror(() => {
        p(V, 0, 6, 9, 22, 19, 13, 14, 34, 0, 39);
        p(X, 0, 7, 7, 22, 18, 15, 13, 29, 0, 34);
        p(H, 0, 6, 3, 19, 7, 24, 18, 14, 11, 28, 0, 26);
        p(U, 7, 29, 15, 22, 11, 30);
        l(W, 2, 0, 9, 7, 23, 18, 14);
        l(T, 4, 0, 37, 14, 32);
        l(L, 3, 0, 36, 14, 31);
        l(H, 1, 0, 35, 14, 30);
        gem(12, 29, 3, V, Q, U);
        gem(17, 12, 3, V, H, U);
      });
      gem(24, 24, 10, V, Q, U);
      shine(24, 6, 4, Q);
      shine(20, 21, 3, H);
      break;
    case 12:
      spin(0.12, () => {
        p(N, 9, 8, 39, 8, 39, 43, 25, 37, 9, 44);
        p(rgb('ad2142'), 10, 9, 38, 9, 38, 41, 25, 35, 10, 42);
        p(J, 11, 10, 37, 10, 28, 15, 20, 33, 15, 36, 20, 14, 13, 17);
        l(Y, 2, 12, 10, 12, 38, 25, 32, 36, 38, 36, 10);
        bronze(5, 7, 38, 5);
        gem(24, 7, 4, J, R, O);
        p(G, 15, 16, 33, 16, 32, 25, 24, 32, 16, 25);
        p(R, 16, 16, 32, 16, 30, 24, 24, 30, 18, 24);
        p(Y, 23, 18, 31, 17, 29, 24, 24, 30);
        gem(24, 22, 5, J, E, N);
        shine(8, 9, 3);
      });
      break;
    case 13:
      spin(0.16, () => {
        p(L, 12, 8, 36, 8, 33, 18, 26, 24, 34, 32, 36, 40, 12, 40, 14, 32, 22, 24, 14, 17);
        p(U, 14, 9, 34, 9, 30, 18, 24, 24, 32, 33, 34, 39, 14, 39, 16, 32, 23, 24, 15, 16);
        p(V, 15, 11, 33, 11, 28, 18, 22, 18);
        p(X, 16, 32, 23, 26, 17, 37);
        p(Y, 16, 15, 32, 15, 24, 23);
        r(R, 16, 15, 16, 2);
        l(W, 1, 18, 16, 24, 21);
        r(R, 23, 21, 2, 10);
        p(G, 12, 39, 24, 29, 36, 39);
        p(Y, 14, 38, 24, 29, 31, 38);
        l(R, 2, 17, 36, 24, 30);
        for (let z of [8, 37]) {
          r(O, z, 9, 4, 30);
          r(Y, z, 10, 2, 30);
          r(R, z, 12, 1, 13);
          for (let y of [11, 33]) bronze(z - 1, y, 6, 3);
        }
        bronze(6, 5, 36, 5);
        bronze(6, 38, 36, 5);
        shine(16, 12, 3, W);
      });
      break;
    case 14:
      mirror(() => {
        p(N, 0, 13, 7, 13, 20, 4, 17, 21, 21, 29, 0, 44);
        p(J, 0, 14, 7, 14, 19, 6, 15, 21, 19, 29, 0, 42);
        p(E, 0, 14, 8, 15, 18, 8, 10, 18, 17, 26, 4, 27, 0, 34);
        p(N, 11, 15, 17, 10, 15, 20);
        p(H, 16, 12, 14, 21, 13, 16);
        p(R, 1, 34, 7, 26, 19, 24, 15, 27, 20, 31, 12, 30, 2, 40);
        p(W, 4, 32, 9, 26, 17, 25, 11, 28, 14, 30, 10, 30, 4, 36);
        p(K, 3, 27, 7, 22, 17, 20, 11, 26);
        l(I, 2, 5, 26, 10, 23, 16, 21);
        r(F, 8, 23, 3, 2);
        r(K, 9, 23, 1, 2);
        l(J, 1, 6, 30, 12, 27);
      });
      gem(24, 18, 5, M, F, A);
      p(K, 19, 35, 29, 35, 24, 41);
      r(L, 21, 36, 4);
      shine(21, 15, 2);
      break;
    case 15:
      rim(24, 9, 7, 6);
      o(0, 24, 9, 3, 2);
      p(A, 8, 17, 23, 8, 40, 17, 35, 34, 39, 39, 25, 45, 9, 40, 13, 35);
      p(V, 12, 18, 36, 18, 32, 36, 16, 36);
      p(M, 14, 20, 34, 20, 30, 34, 18, 34);
      p(F, 18, 30, 21, 25, 24, 21, 27, 27, 29, 28, 27, 33, 22, 34);
      p(W, 21, 31, 24, 24, 27, 31, 25, 34, 22, 34);
      p(G, 6, 18, 21, 9, 27, 9, 41, 18, 39, 21, 8, 21);
      p(Y, 8, 17, 21, 10, 26, 10, 35, 17);
      p(R, 13, 16, 22, 10, 17, 16);
      bronze(9, 17, 30, 4);
      bronze(11, 35, 26, 5);
      for (let z of [10, 37]) {
        l(G, 3, z, 19, z === 10 ? 16 : 31, 37);
        l(R, 1, z, 20, z === 10 ? 16 : 31, 36);
      }
      gem(24, 40, 4, V, Q, A);
      shine(24, 29, 4, F);
      shine(12, 16, 3);
      break;
    case 16:
    case 17:
    case 18:
    case 19: {
      let [low, med, high, lit] = [
        ['71143c', 'c32550', 'fc4860', 'ffadac'],
        ['81243a', 'cb3b22', 'ff882c', 'ffe795'],
        ['263471', '3761c4', '339ffa', '9df7ff'],
        ['104744', '0c796c', '2bc69e', 'bdffb2']
      ][id - 16].map(rgb);
      r(O, 18, 4, 12, 10);
      r(G, 19, 4, 9, 8);
      r(Y, 19, 4, 4, 6);
      r(O, 26, 6, 2, 5);
      o(G, 24, 5, 7, 3);
      o(E, 24, 4, 6, 2);
      r(R, 19, 3, 7);
      r(G, 24, 4, 2);
      if (id === 16) leaf(17, 15, -0.76, 0.94);
      if (id === 19) leaf(30, 14, 1.12, 0.87);
      function bulb(s, col) {
        at(
          24,
          28,
          0,
          () => {
            if (id === 16) o(col, 0, 0, 17, 16);
            if (id === 17) p(col, -7, -13, 7, -13, 18, 9, 15, 16, -14, 16, -18, 10);
            if (id === 18) p(col, -8, -13, 8, -13, 16, -8, 16, 11, 11, 16, -11, 16, -16, 11, -16, -8);
            if (id === 19) p(col, -5, -14, 5, -14, 15, 1, 13, 9, 7, 15, -7, 15, -14, 9, -15, 1);
          },
          s
        );
      }
      bulb(1.05, T);
      bulb(1, L);
      bulb(0.88, A);
      r(Z, 17, 12, 14, 9);
      r(A, 19, 12, 10, 9);
      r(L, 20, 13, 3, 5);
      bulb(0.8, low);
      if (id === 16) {
        o(med, 24, 27, 13, 11);
        o(high, 22, 25, 11, 8);
      } else if (id === 17) {
        p(med, 18, 19, 29, 19, 37, 35, 34, 39, 13, 39, 11, 35);
        p(high, 18, 20, 28, 20, 34, 32, 14, 32);
      } else if (id === 18) {
        r(med, 12, 21, 24, 15);
        r(high, 13, 22, 20, 10);
      } else {
        p(med, 21, 17, 26, 17, 35, 28, 29, 37, 18, 37, 13, 28);
        p(high, 20, 20, 28, 20, 34, 29, 21, 32, 14, 28);
      }
      o(lit, 24, 21, id === 17 ? 5 : 8, 2);
      r(lit, 18, 34, 2, 2);
      r(lit, 27, 36, 3, 1);
      r(W, 29, 25, 2, 2);
      if (id === 16) {
        r(N, 21, 24, 6, 13);
        r(N, 17, 28, 14, 5);
        r(W, 22, 24, 4, 12);
        r(W, 18, 28, 12, 4);
      }
      if (id === 17) {
        p(low, 26, 21, 21, 25, 19, 30, 18, 27, 16, 33, 21, 38, 28, 38, 32, 33, 31, 26, 27, 29);
        p(Y, 25, 23, 22, 29, 19, 31, 21, 36, 27, 37, 30, 33, 30, 30, 26, 32);
        p(W, 25, 27, 22, 34, 24, 37, 27, 34);
      }
      if (id === 18) {
        p(U, 17, 24, 31, 24, 30, 32, 24, 38, 18, 33);
        p(H, 18, 24, 30, 24, 29, 32, 24, 36, 19, 32);
        p(X, 24, 25, 29, 25, 28, 32, 24, 35);
        r(V, 21, 27, 6, 2);
        r(V, 23, 26, 2, 7);
      }
      if (id === 19) {
        p(A, 16, 27, 30, 23, 30, 28, 25, 33, 17, 36);
        p(W, 16, 27, 30, 23, 26, 28, 21, 29, 29, 29, 24, 32, 17, 34);
        r(F, 18, 30, 3);
      }
      let sx = [10, 16, 10, 14][id - 16];
      l(H, 2, sx + 3, 20, sx, 25, sx, 30);
      l(W, 2, sx + 3, 21, sx + 1, 24);
      l(H, 1, 48 - sx, 27, 47 - sx, 32);
      l(L, 1, 18, 42, 29, 42);
      r(Z, 15, 10, 18, 5);
      r(H, 16, 10, 15, 2);
      bronze(15, 13, 18, 4);
      r(R, 24, 13, 3, 3);
      shine(sx + 2, 23, 3, W);
      r(W, 18, 10, 3);
      break;
    }
  }
  for (let i = 0; i < 2304; i++) {
    if (a0[i]) {
      out[i] = a0[i];
      continue;
    }
    let j = i % 48;
    if (
      (j && a0[i - 1]) ||
      (j < 47 && a0[i + 1]) ||
      a0[i - 48] ||
      a0[i + 48] ||
      (j && a0[i + 47]) ||
      (j < 47 && a0[i + 49])
    )
      out[i] = K;
  }
  c.putImageData(img, 0, 0);
}

function relicArt(id) {
  if (relicCache[id]) return relicCache[id];
  let native = document.createElement('canvas'),
    tile = document.createElement('canvas');
  native.width = native.height = 48;
  tile.width = tile.height = 144;
  drawLoot22(native.getContext('2d'), id);
  let g = tile.getContext('2d');
  g.imageSmoothingEnabled = false;
  g.drawImage(native, 0, 0, 144, 144);
  return (relicCache[id] = tile);
}
// Only repaint the portrait window, never the DOM, gear, labels or card grid.
// Closing or replacing the roster retires the old callback on its next frame.
function animatePortrait22(out, id, frame) {
  if (!frame || !out.isConnected || typeof requestAnimationFrame !== 'function') return;
  let { back, x, y, w, h, cx, center, size, masks } = frame;
  let c = out.getContext('2d'),
    last = -Infinity;
  function draw(now) {
    if (!out.isConnected || overlay.hidden || overlay.dataset.muster !== '1' || rosterPrompt) return;
    if (!document.hidden && !cardDrag && now - last >= 82) {
      last = now;
      c.save();
      try {
        c.setTransform(1, 0, 0, 1, 0, 0);
        c.beginPath();
        c.rect(x, y, w, h);
        c.clip();
        for (let [a, b, d, e] of masks) {
          c.beginPath();
          c.rect(x, y, w, h);
          c.rect(a * 3, b * 3, d * 3, e * 3);
          c.clip('evenodd');
        }
        c.drawImage(back, x, y);
        c.scale(3, 3);
        portrait22(c, id, now * 0.001, cx, center, size, false);
      } finally {
        c.restore();
      }
    }
    requestAnimationFrame(draw);
  }
  requestAnimationFrame(draw);
}
