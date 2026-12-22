function ambient21(ctx, timeMs, left, top, width, height) {
  const { sin, cos, min, max, round, floor, abs, PI } = Math,
    t = timeMs * 0.001,
    tau = PI * 2;
  const right = left + width,
    bottom = top + height;
  const on = (x, y, r = 12) => x > left - r && x < right + r && y > top - r && y < bottom + r;
  const clamp = x => max(0, min(1, x)),
    frac = x => x - floor(x);
  const baseAlpha = ctx.globalAlpha;
  const day = 1 - (S.steps - (travel ? travel.elapsed || 0 : 0)) / ticks();
  const dusk = clamp(max((day - 0.67) * 3.3, (0.14 - day) * 4));
  // Reconstruct the course of the river from the terrain spline once.
  if (!ambient21.banks) {
    let river = drawSpline([
      [0, 1192],
      [109, 1180],
      pts[19],
      [367, 1214],
      [481, 1161],
      [624, 1167],
      [712, 1219],
      pts[3],
      [1008, 1205],
      [1116, 1249],
      [1246, 1247],
      [1363, 1186],
      pts[20],
      [1634, 1195],
      [1727, 1183]
    ]);
    let lakes = [
      [317, 1945, 85, 109],
      [1395, 1986, 112, 101],
      [334, 721, 117, 91],
      [1340, 704, 94, 105],
      [1090, 2294, 146, 69],
      [151, 350, 68, 54],
      [1142, 1577, 100, 63],
      [60, 1294, 147, 58],
      [1273, 1218, 112, 74],
      [1080, 1138, 46, 33]
    ];
    let seed = 8391,
      rng = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296;
    let rows = [];
    for (let i = 0; i < 6; i++)
      rows.push(
        Array.from({ length: 48 }, () => [rng() * W, rng() * 142, 9 + rng() * 16, 1 + rng() * 5, rng() * tau])
      );
    let fireflies = [];
    for (let j = 0; j < 20; j++) {
      let x, y;
      if (j < 6) [x, y] = pts[j + 31];
      else {
        x = 60 + rng() * (W - 120);
        y = 550 + rng() * (H - 670);
      }
      let flies = [];
      for (let i = 0; i < 9; i++) {
        let angle = i * 2.39,
          m = 26 + rng() * 63;
        flies.push([cos(angle) * m, sin(angle) * m * 0.64, rng() * tau, 0.68 + rng() * 0.69]);
      }
      fireflies.push([x, y, flies]);
    }
    ambient21.banks = { river, lakes, rows, fireflies };
  }
  const { river, lakes, rows, fireflies } = ambient21.banks;
  function box(x, y, w, h, color, alpha = 1) {
    if (alpha < 0.012) return;
    ctx.globalAlpha = clamp(alpha) * baseAlpha;
    ctx.fillStyle = color;
    ctx.fillRect(round(x), round(y), max(1, round(w)), max(1, round(h)));
  }
  function glow(x, y, r, color, strength) {
    if (strength < 0.02) return;
    let g = ctx.createRadialGradient(x, y, 0, x, y, r);
    g.addColorStop(0, color);
    g.addColorStop(1, color + '00');
    box(x - r, y - r, 2 * r, 2 * r, g, strength);
  }
  function shimmer(x, y, k, intensity = 1) {
    let w = round(2 + k * 6);
    box(x - w / 2, y + 1, w + 1, 1, '#0e455b', 0.36 * k * intensity);
    box(x - w / 2, y, w, 1, '#b3f6ff', 0.63 * k * intensity);
    box(x + 0.4 * w, y - 2, 2, 1, '#89dfeb', 0.48 * k * intensity);
    if (k > 0.88) box(x, y - 1, 1, 3, '#e1ffff', 0.68 * intensity);
  }
  ctx.save();
  // Breaks of light drift with the current. Bridge spans cast a shadow across the flow.
  if (top < 1290 && bottom > 1112) {
    for (let i = 0; i < 178; i++) {
      let p = frac(t * 0.32 + i * 0.619),
        [x, y] = river[floor(i * 37.6 + t * ((i % 3) + 12)) % river.length];
      if (!on(x, y, 30)) continue;
      if (abs(x - pts[19][0]) < 35 || abs(x - pts[3][0]) < 42 || abs(x - pts[20][0]) < 38) continue;
      let off = sin(i * 13.73) * 17;
      shimmer(x, y + off + 1.6 * sin(i + t * 2), sin(p * PI), 0.85);
    }
    for (let i of [3, 19, 20]) {
      let [x, y] = pts[i];
      if (!on(x, y, 48)) continue;
      for (let side of [-1, 1])
        for (let j of [-1, 1]) {
          let p = frac(t * 0.65 + side * 0.37 + i + j * 0.23);
          let u = x + side * (i === 3 ? 31 : 25) + p * 7,
            v = y + j * (10 + 5 * p);
          box(u - 4, v, 8, 1, '#dbfbff', 0.63 * sin(p * PI));
          box(u + 3, v + j, 4, 1, '#8dcfdc', 0.48 * sin(p * PI));
        }
      if (S.broken === i)
        for (let k = 0; k < 6; k++) {
          let p = frac(k * 0.47 + t * 0.56);
          shimmer(x - 16 + p * 27, y + sin(k * 4) * 6, sin(p * PI));
        }
    }
  }
  for (let j = 0; j < lakes.length; j++) {
    const [x, y, w, h] = lakes[j];
    if (!on(x, y, max(w, h))) continue;
    for (let i = 0; i < w * 0.37; i++) {
      let a = i * 2.399 + j,
        r = Math.sqrt(frac(i * 0.61 + 0.2)),
        p = frac(i * 0.733 + t * 0.24);
      let u = x + cos(a) * w * r * 0.74 + p * 8,
        v = y + sin(a) * h * r * 0.68 + 1.3 * sin(t * 1.6 + i);
      shimmer(u, v, sin(PI * p), 0.71);
    }
    // Fish come to the surface briefly, then two broken rings expand and fade.
    let f = t * 0.156 + j * 0.734,
      p = frac(f) * 2.8;
    if (p > 1.3) continue;
    let u = x + sin(floor(f) * 1.78) * w * 0.36,
      v = y + cos(floor(f) * 4.73) * h * 0.31;
    for (let wave of [p, p - 0.32]) {
      if (wave < 0 || wave >= 1) continue;
      let r = wave * 15 + 1;
      for (let s of [-1, 1]) {
        box(u - r * 0.57, v + s * r * 0.32, r * 1.14, 1, '#b5f7ff', 0.76 * (1 - wave));
        box(u - r, v + s * r * 0.18, r * 0.42, 1, '#8acccf', 0.63 * (1 - wave));
        box(u + r * 0.59, v + s * r * 0.18, r * 0.42, 1, '#bde8ed', 0.51 * (1 - wave));
      }
    }
  }
  // The warm spots line up with the windows and actual chimney of the map workshop.
  function lamp(x, y, seed) {
    let w = 0.74 + 0.13 * sin(t * 3 + seed) + 0.09 * sin(t * 5.2 + seed * 3);
    glow(x, y, 5 + 5 * dusk, '#ff9944', w * (0.44 + 0.56 * dusk));
    box(x - 1, y - 1, 2, 3, '#ffdf98', w);
    box(x - 1, y - 1, 1, 2, '#fff6ca', dusk);
  }
  function chimney(x, y, i) {
    for (let k = 0; k < 8; k++) {
      let p = frac(k * 0.125 + t * 0.22 + i * 0.183),
        s = 1 + p * 6,
        fade = (1 - p) * (1 - p);
      let u = x + p * (5 + 9 * p + 7 * sin(t * 1.22 - p * 5 + i)) + sin(t * 3 - p * 8 + i),
        v = y - p * 45;
      box(u - s, v - s, s * 2, s * 1.5, '#dae0db', fade * 0.42);
      box(u - s * 1.4, v - s * 0.54, s * 2.65, s * 0.74, '#c7cfcd', fade * 0.28);
      box(u - s * 0.85, v - s * 1.1, s * 0.92, s * 0.72, '#fef4db', fade * 0.37);
    }
  }
  for (let i = 0; i < pts.length; i++) {
    let [x, y] = pts[i];
    if (!on(x, y, 105)) continue;
    if (i >= 31) {
      if (S.finds?.[i - 31] || !S.chart[i]) continue;
      let p = t * 1.8 + i,
        teal = i > 36 ? '#b8e4ff' : '#74ffe5';
      glow(x - 4, y - 17, 14 + 4 * sin(p), teal, 0.29 + 0.2 * cos(p));
      for (let j = 0; j < 7; j++) {
        let k = frac(t * 0.38 + j * 0.351 + i * 0.13),
          u = x - 4 + sin(p + j * 14 + k * 2.3) * (5 + 14 * k),
          v = y - 7 - 39 * k;
        let a = sin(k * PI);
        box(u, v, 2, 2, teal, a);
        box(u, v + 2, 1, 3, teal, a * 0.43);
        if (k > 0.37 && k < 0.63) {
          glow(u, v, 5, teal, 0.48);
          box(u - 1, v, 4, 1, '#f2ffff', 0.84);
          box(u, v - 1, 1, 4, '#e1ffff', 0.89);
        }
      }
      continue;
    }
    switch (kind(i)) {
      case 'town':
        lamp(x + 12, y - 20, i + 2);
        lamp(x - 26, y - 21, i);
        lamp(x + 6, y - 4, i + 3);
        lamp(x + 18, y - 4, i + 1);
        chimney(x + 22, y - 42, i);
        break;
      case 'keep':
        if (i === 14) {
          lamp(x - 10, y - 44, i);
          lamp(x - 4, y - 14, i + 1);
          break;
        }
        lamp(x - 44, y - 24, i);
        lamp(x + 38, y - 24, i + 1);
        lamp(x - 21, y - 11, i);
        lamp(x + 15, y - 11, i + 1);
        if (i === 18) for (let j = 0; j < 3; j++) lamp(x - 18 + j * 9, y - 38, i + j);
        else lamp(x + (i === 24 ? -4 : -15), y - (i === 24 ? 59 : 56), i + 2);
        break;
      case 'tower':
        lamp(x - 5, y - 32, i);
        lamp(x + 10, y - 15, i + 1);
        break;
      case 'mill':
        lamp(x + 13, y - 19, i);
        break;
      case 'mine':
        lamp(x + 21, y - 21, i);
        glow(x, y - 12, 9, '#ff7c42', 0.24 + 0.15 * sin(t * 5 + i));
        break;
      case 'field':
        // Fleeting silver light on wind-combed wheat.
        for (let j = 0; j < 10; j++) {
          let k = frac(0.36 * t + i - 0.032 * j),
            u = x - 35 + 3 * j + k * 32,
            v = y - 34 + j * 3 - k * 8;
          box(u, v, 1, 2, '#ffe9a7', sin(k * PI) * 0.74);
          box(u + 2, v - 1, 2, 1, '#ffecbc', sin(k * PI) * 0.6);
        }
        break;
    }
  }
  for (let [x, y, flies] of fireflies) {
    if (!on(x, y, 113)) continue;
    for (let [dx, dy, p, s] of flies) {
      let u = x + dx + 13 * sin(t * s + p) + 3 * cos(t * 2.2 + p),
        v = y + dy + 9 * cos(t * 0.85 * s + p * 2) + 2 * sin(t * 3 + p);
      let k = max(0, sin(t * 1.94 * s + p)) ** 2 * (0.55 + dusk * 0.45);
      if (k < 0.1 || !on(u, v)) continue;
      glow(u, v, 5 + 3 * k, '#cdff94', k * 0.8);
      box(u, v, 2, 2, '#ecffb2', k);
      box(u, v, 1, 1, '#fcfff0', min(1, k * 1.7));
    }
  }
  // Narrow V formations sweep past the tree tops, with a short glide between wing beats.
  for (let lane = 0; lane < 7; lane++) {
    let y = 172 + lane * 339,
      p = t * (32 + (lane % 3) * 5) + lane * 752 + 528;
    if (y < top - 146 || y > bottom + 146) continue;
    let dir = lane % 3 === 1 ? -1 : 1,
      span = W + 510,
      lead = frac(p / span) * span - 220;
    if (dir < 0) lead = W - lead;
    for (let j = 0; j < 3 + (lane % 3); j++) {
      let n = (j + 1) >> 1,
        a = lane * 7 + j * 0.57,
        sign = j % 2 ? 1 : -1;
      let u = lead - dir * (17 * n + 3 * sin(0.7 * t + a)),
        v = y + 62 * sin((u + lane * 163) * 0.0053) + n * sign * 12 + sin(2 * t + a) * 1.7;
      if (!on(u, v, 52)) continue;
      let beat = sin(t * 1.2 + a * 0.53) > 0.34 ? 0.22 : sin(t * 11 + a);
      let m = round(2.6 * beat),
        k = 0.93 - 0.38 * dusk,
        ink = '#172c38';
      box(u + 8, v + 39, 8, 1, '#081822', 0.22);
      box(u + 10, v + 38, 4, 3, '#0b181e', 0.17);
      box(u - 2, v, 6, 2, ink, k);
      box(u + dir * 3, v - 1, 2, 2, ink, k);
      box(u - 3 * dir, v, 2, 1, '#e1e9e9', k * 0.52);
      box(u + dir * 4, v, 1, 1, '#fce5b8', k);
      box(u - 2, v - m * 0.54, 4, 2, ink, k);
      box(u - 3, v - m, 4, 1, ink, k);
      box(u - 3 - dir, v - m, 2, 1, '#dbe9df', k * 0.9);
      if (abs(m) >= 2) box(u - 4, v - m - (m > 0 ? 1 : -1), 3, 1, ink, k * 0.89);
    }
  }
  // Falling snow is anchored to the northern snow line. Independent depth layers
  // and a slight gust prevent the flakes from moving as one sheet on a pan.
  if (top < 534) {
    for (let band = 0; band < rows.length; band++) {
      let base = band * 90;
      if (base > bottom + 90 || base + 175 < top) continue;
      for (let [x, y, v, w, k] of rows[band]) {
        let p = frac((y + t * v) / 142),
          u = x + sin(t * 0.72 + k) * w + 12 * p + 7 * sin(t * 0.4),
          q = base + p * 142 - 65;
        if (!on(u, q, 2)) continue;
        let m = clamp((512 - q + 49 * sin(u * 0.008)) / 164) * sin(PI * p) * (0.55 + 0.16 * sin(k + 3 * t));
        box(u, q, v > 18 ? 2 : 1, 1, '#f8ffff', m);
        if (v > 20) box(u, q - 1, 1, 1, '#e9fbff', m * 0.77);
      }
    }
  }
  ctx.restore();
}

// Draw in 32 art units per soldier. Impact is timed to the contact pose.
// All geometry is in the caller's world space. No render-time RNG or timers.
function physical21(ctx, kind, sx, sy, tx, ty, size, t, seed = 1) {
  if (!(size > 0 && t >= 0 && t < 1)) return;
  const c = ctx,
    unit = size / 32,
    X = (sx - tx) / unit,
    Y = (sy - ty) / unit;
  const { abs, sqrt, cos, sin, PI, round, min, max, hypot, floor } = Math;
  const dist = hypot(X, Y),
    dx = dist ? -X / dist : 1,
    dy = dist ? -Y / dist : 0,
    turn = seed & 1 ? 1 : -1;
  const clamp = x => max(0, min(1, x)),
    ease = x => 1 - (1 - x) * (1 - x),
    arc = 2 * PI;
  const alpha = c.globalAlpha,
    ice = '#aeeaff',
    white = '#fffff4',
    flame = '#ff913a',
    red = '#f73d22',
    dark = '#21172c';
  const frost = ['#2568b3', '#3ac8f7', ice, white],
    heat = ['#a4312c', red, flame, '#ffe8a6'],
    specter = ['#303873', '#357cf2', '#65efff', '#dbfffd'];
  // Stable random slots let each spark keep its identity on skipped frames.
  function hash(i) {
    let h = Math.imul(seed + 637, i + 9379) ^ Math.imul(i + 73, 0x964e1ca1);
    h = Math.imul(h ^ (h >>> 16), 0x7feb352d);
    h = Math.imul(h ^ (h >>> 15), 0x846ca68b);
    return ((h ^ (h >>> 16)) >>> 0) / 4294967296;
  }
  c.save();
  c.translate(tx, ty);
  c.scale(unit, unit);
  c.shadowBlur = 0;
  function opacity(a) {
    c.globalAlpha = alpha * clamp(a);
  }
  function rect(x, y, w, h, col) {
    c.fillStyle = col;
    c.fillRect(round(x), round(y), max(1, round(w)), max(1, round(h)));
  }
  function dot(x, y, w, col) {
    rect(x - w * 0.5, y - w * 0.5, w, w, col);
  }
  function glow(x, y, r, col, a) {
    if (r <= 0 || a <= 0) return;
    let old = c.globalAlpha;
    c.globalAlpha = old * clamp(a);
    let fill = c.createRadialGradient(x, y, 0, x, y, r);
    fill.addColorStop(0, col);
    fill.addColorStop(0.38, col + '91');
    fill.addColorStop(1, col + '00');
    c.fillStyle = fill;
    c.fillRect(x - r, y - r, r * 2, r * 2);
    c.globalAlpha = old;
  }
  // Stair-step ellipses and streaks stay legible on a small Android canvas.
  function puff(x, y, r, col, h = r) {
    if (r <= 0 || h <= 0) return;
    r = round(r);
    h = round(h);
    x = round(x);
    y = round(y);
    c.fillStyle = col;
    if (h < 1 || r < 1) {
      c.fillRect(x - r, y - h, 2 * r + 1, 2 * h + 1);
      return;
    }
    let l = 0,
      w = -1;
    for (let j = -h; j <= h; j++) {
      let k = round(r * sqrt(1 - (j * j) / ((h + 0.35) * (h + 0.35))));
      if (k !== w) {
        if (w >= 0) c.fillRect(x - w, y + l, w + w + 1, j - l);
        w = k;
        l = j;
      }
    }
    c.fillRect(x - w, y + l, w + w + 1, h - l + 1);
  }
  function line(x, y, u, v, col, w = 1) {
    let a = u - x,
      b = v - y,
      n = max(1, Math.ceil(max(abs(a), abs(b))));
    c.fillStyle = col;
    for (let i = 0; i <= n; i++) c.fillRect(round(x + (a * i) / n), round(y + (b * i) / n), w, w);
  }
  function star(x, y, r, col = ice) {
    let k = round(r);
    if (k <= 0) return;
    glow(x, y, k * 1.9, col, 0.67);
    rect(x - k, y, 2 * k + 1, 1, col);
    rect(x, y - k, 1, 2 * k + 1, col);
    if (k >= 3) {
      rect(x - 1, y - 1, 3, 3, col);
      rect(x, y - 0.68 * k, 1, k * 1.36, white);
      rect(x - 0.68 * k, y, k * 1.36, 1, white);
    }
    dot(x, y, 1, white);
  }
  function sparks(x, y, z, n, r, pal, angle = 0, spread = arc, fall = 11) {
    for (let i = 0; i < n; i++) {
      let a = angle + spread * ((i + 0.92 * hash(i + 1)) / n - 0.5),
        p = z * (0.86 + 0.68 * hash(75 + i));
      if (p >= 1) continue;
      let d = r * (0.43 + 0.64 * hash(31 + i)),
        v = ease(p) * d + 2,
        l = (1 - p) * (1 + hash(94 + i) * 6);
      let h = x + cos(a) * v,
        k = y + sin(a) * v + p * p * fall;
      opacity(min(1, (1 - p) * 3));
      line(h - cos(a) * l, k - sin(a) * l, h, k, pal[p < 0.48 ? 1 : 0]);
      dot(h, k, p < 0.46 && i % 3 === 0 ? 2 : 1, pal[p < 0.59 ? 3 : 2]);
      if (i % 5 === 0 && p > 0.1 && p < 0.52) star(h, k, 1.8, pal[2]);
    }
  }
  function ring(x, y, r, h, z, col) {
    if (z >= 1 || z <= 0) return;
    opacity(0.92 * (1 - z));
    c.fillStyle = col;
    for (let j = 0; j < 90; j++) {
      if (j % 17 === 0 || (j > 45 && j % 6 < 3)) continue;
      let a = (arc * j) / 90;
      c.fillRect(round(x + r * cos(a)), round(y + h * sin(a)), 2, 1);
    }
  }
  function smoke(x, y, r, shade, mid, tip) {
    puff(x, y, r, shade, 0.85 * r);
    puff(x - 0.12 * r, y - 0.26 * r, 0.83 * r, mid, 0.72 * r);
    puff(x - 0.26 * r, y - 0.61 * r, 0.54 * r, tip, 0.36 * r);
  }
  function explode(x, y, z, r) {
    if (z < 0 || z >= 1) return;
    // A low shockwave, billowing ash behind the fire, and ballistic embers.
    let f = ease(z),
      heatLife = clamp(1.3 - z * 1.85);
    opacity(1 - z);
    puff(x, y + 9, r * (0.9 + f), '#27182677', 4 * (1 - z));
    ring(x, y + 8, r * (0.64 + 1.6 * f), r * (0.17 + 0.54 * f), z * 1.48, '#ffd9a8');
    for (let i = 0; i < 8; i++) {
      let a = (i * arc) / 8 + 0.15,
        b = r * (0.45 + hash(1 + i) * 0.6) * f;
      let v = y + sin(a) * b * 0.67 - r * z * 0.97;
      opacity(clamp(3 * z) * clamp((1 - z) * 2));
      smoke(
        x + cos(a) * b,
        v,
        r * (0.32 + 0.41 * hash(9 + i)) * (0.4 + sin(z * PI)),
        '#342331',
        '#62404a',
        '#936052'
      );
    }
    opacity(heatLife);
    glow(x, y - 2, r * 2.7, '#ff5630', 1);
    if (heatLife > 0) {
      for (let i = 0; i < 8; i++) {
        let a = (arc * i) / 8 + z * 0.5,
          q = r * (0.3 + 0.76 * f) * (0.6 + hash(i + 23) * 0.46);
        let u = x + cos(a) * q,
          v = y + sin(a) * q * 0.82 - z * r * 0.58;
        let s = r * (0.4 + hash(i + 45) * 0.26) * heatLife;
        puff(u, v, s, '#ba2824');
        puff(u, v - 0.12 * s, 0.81 * s, '#fb5627');
        puff(u - 0.1 * s, v - 0.24 * s, s * 0.55, '#ffb647');
      }
      puff(x, y - z * r, heatLife * r * 0.88, '#ff842f');
      puff(x, y - z * r, heatLife * r * 0.64, '#ffde72');
      puff(x, y - z * r, heatLife * r * 0.42, white);
      star(x, y - z * r, r * (1.3 - z * 2.7), '#fff4c9');
    }
    sparks(x, y, z, 20, r * 2.7, heat, -PI / 2, 1.87 * PI, r * 1.28);
  }
  function slash(z, pal, side, r, bias) {
    if (z <= 0 || z >= 1) return;
    // A moving crescent with a hot leading edge, a darker tail and steel flecks.
    let head = min(1, z * 1.52),
      tail = max(0, (z - 0.29) / 0.71),
      phase = sin(z * PI);
    let theta = Math.atan2(dy, dx) + bias;
    let ox = -dx * r * 0.83,
      oy = -dy * r * 0.83;
    for (let j = 0; j < 3; j++) {
      let n = max(1, Math.ceil((head - tail) * r * 3.2));
      c.fillStyle = pal[j === 2 ? 3 : j];
      for (let i = 0; i <= n; i++) {
        let u = i / n,
          k = tail + (head - tail) * u,
          a = theta + side * (k - 0.5) * 2.65;
        let w = (1.8 + 3.1 * phase) * sqrt(sin(u * PI)) * (j === 0 ? 1.38 : j === 1 ? 1 : 0.45);
        let rr = r * (0.88 + 0.23 * k) + (j === 0 ? -0.7 : j === 1 ? 0 : 0.46);
        for (let b = 0; b <= w; b++)
          c.fillRect(round(ox + (rr - b) * cos(a)), round(oy + (rr - b) * sin(a)), 1.6, 1.6);
      }
    }
    let a = theta + side * (head - 0.5) * 2.65;
    opacity(phase);
    star(ox + r * cos(a), oy + r * sin(a), 3.7 * phase, pal[2]);
    for (let j = 0; j < 7; j++) {
      let u = z * 1.3 - hash(j + 17) * 0.72;
      if (u <= 0 || u > 0.65) continue;
      let a = theta + side * (hash(j + 44) - 0.52) * 2.6,
        k = r * (0.95 + u * 0.88);
      dot(ox + cos(a) * k, oy + sin(a) * k, 1.3, pal[(j % 2) + 2]);
    }
    opacity(1);
  }
  function missile(z, bend, offset) {
    let bolt = kind === 'crossbow',
      stone = kind === 'throw',
      gun = kind === 'cannon';
    let x0 = X + dx * min(dist * 0.3, 8),
      y0 = Y + dy * min(dist * 0.3, 8) - 2;
    let path = u => [
      x0 * (1 - u) + dy * bend * 4 * u * (1 - u) + offset * dy * u,
      y0 * (1 - u) - 4 * u * (1 - u) * (lift + bend * dx) - offset * dx * u
    ];
    let lift = min(20, dist * (stone ? 0.23 : bolt ? 0.022 : gun ? 0.07 : 0.112));
    let p = clamp(z),
      [x, y] = path(p),
      [mx, my] = path(p - 0.04);
    let m = hypot(x - mx, y - my) || 1,
      ux = (x - mx) / m,
      uy = (y - my) / m;
    if (z < 0) return;
    let pal = kind === 'volley' ? frost : heat;
    if (z < 1) {
      let shadow = y0 * (1 - p) + 13;
      opacity(0.26 * sin(p * PI));
      puff(x, shadow, gun ? 4 : 2, dark, 1);
      opacity(1);
      // Each short segment follows the same ballistic curve as the arrowhead.
      for (let j = 4; j > 0; j--) {
        let [a, b] = path(max(0, p - j * 0.051)),
          [u, v] = path(max(0, p - (j - 1) * 0.051));
        opacity((5 - j) * 0.16);
        line(a, b, u, v, gun ? '#ff8b38' : pal[3], gun ? 3 : 1);
      }
      opacity(1);
    }
    if (gun || stone) {
      if (z >= 1) return;
      if (gun) {
        glow(x, y, 9, '#ff7141', 0.84);
        for (let i = 1; i <= 5; i++) {
          let [u, v] = path(max(0, p - i * 0.022));
          dot(u + hash(i) * 3 - 1, v + hash(i + 9) * 3 - 1, 3 - i * 0.36, heat[max(0, 3 - i)]);
        }
      }
      puff(x, y, gun ? 3.5 : 2, dark);
      puff(x - 0.3, y - 0.3, gun ? 2.55 : 1.55, gun ? '#453446' : '#a58569');
      rect(x - 1, y - 2, 2, 1, ice);
      return;
    }
    let len = bolt ? 10 : 14;
    if (z >= 1) {
      opacity(clamp((1.41 - z) * 2.44));
      len *= 0.68;
    }
    let ex = x - ux * len,
      ey = y - uy * len;
    line(ex - 1, ey - 1, x - 1, y - 1, dark, 3);
    line(ex, ey, x, y, bolt ? '#c6f4ff' : '#eec18f');
    for (let side of [-1, 1]) {
      line(x - ux * 3 - uy * 2 * side, y - uy * 3 + ux * 2 * side, x, y, '#122534', 2);
      line(x - ux * 3 - uy * side, y - uy * 3 + ux * side, x, y, white);
      line(
        ex - uy * 2 * side,
        ey + ux * 2 * side,
        ex + ux * 3,
        ey + uy * 3,
        bolt ? '#ff5d53' : kind === 'volley' ? ice : '#ff9760',
        1
      );
    }
    if (z < 1) star(x, y, 1.3 + 0.95 * sin(z * PI), kind === 'volley' ? ice : '#ffebc1');
  }
  function footsteps() {
    let horse = kind === 'gallop',
      r = horse ? 1.4 : 1,
      span = min(dist, 34);
    let beats = horse ? 5 : 3;
    for (let j = 0; j < beats; j++) {
      let age = (t - j / beats) * 2.2;
      if (age <= 0 || age >= 1) continue;
      let v = span * (1 - j / beats / t),
        u = -dx * v - dy * (j & 1 ? 3 : -3),
        w = 12 - dy * v + dx * (j & 1 ? 3 : -3);
      let fade = clamp((1 - t) * 6) * (1 - age);
      opacity(fade * 0.45);
      puff(u, w + 1, (2 + age * 3) * r, '#271d27', 1);
      for (let i = 0; i < 3; i++) {
        let a = hash(i + j * 4 + 10) - 0.5,
          x = u + 9 * a * age - dx * (age * 4 + 3),
          y = w - (3 + 5 * hash(i + j + 66)) * age;
        opacity(fade * (0.95 - i * 0.15));
        smoke(x, y, (1 + sin(age * PI) * 1.6) * r, '#81634e', '#b18f71', '#dfc8a4');
        dot(x + a * 12, y - 2, 1, '#ffdfb4');
      }
    }
  }
  function death(soul) {
    let pal = soul ? specter : ['#543461', '#b078ce', '#e6bfff', '#fff5ef'];
    let z = clamp((t - 0.06) / 0.94),
      fade = clamp((1 - t) * 4.3),
      f = ease(z),
      s = sin(z * PI);
    let cy = -13 * f + 4,
      cx = sin(arc * z) * 1.9;
    opacity(fade);
    glow(0, 0, 20 * (1 - t), pal[1], 0.82);
    ring(0, 12, 4 + 12 * f, 1 + 4 * f, z, pal[2]);
    for (let i = 0; i < 13; i++) {
      let p = t * (1.18 + hash(i) * 0.45) - hash(i + 15) * 0.29;
      if (p < 0 || p >= 1) continue;
      let x = (hash(i + 29) - 0.5) * (17 + 10 * p) + sin(p * 7 + i) * 2.4,
        y = 12 - p * (22 + hash(i + 45) * 14);
      opacity(sin(PI * p) * fade);
      if (i % 3 === 0) star(x, y, 2.1, pal[2]);
      else {
        rect(x, y, 1, 2, pal[2]);
        rect(x, y + 2, 1, 3, pal[1]);
      }
    }
    if (z <= 0) return;
    opacity(fade * clamp(z * 7));
    glow(cx, cy, 17, pal[0], 0.95);
    glow(cx, cy, 11, pal[2], 0.72);
    for (let i = 9; i > 0; i--) {
      let x = cx + sin(i * 0.5 - z * 8) * i * 0.25,
        y = cy + i * 1.42;
      puff(x, y, max(0.45, 4 - i * 0.38), i > 5 ? pal[1] : pal[2], 1.2);
    }
    if (soul) {
      for (let i = 0; i < 7; i++) {
        let x = cx + i * 2 - 6,
          h = 5 + 3 * cos(i * 2.2 + z * 12);
        rect(x, cy, 2, h, pal[2]);
      }
      puff(cx, cy - 2, 6, pal[1], 6);
      puff(cx, cy - 2, 5, pal[2], 6);
      puff(cx, cy - 2, 4, white, 5);
      rect(cx - 3, cy - 4, 2, 3, pal[0]);
      rect(cx + 1, cy - 4, 2, 3, pal[0]);
      line(cx - 4, cy, cx - 9, cy - 3 + 2 * sin(z * 14), pal[2], 2);
      line(cx + 4, cy, cx + 9, cy - 3 + 2 * sin(z * 14), pal[2], 2);
      star(cx + 5, cy - 6, s * 3, white);
    } else {
      // A tiny ivory skull with separately drawn jaw, temple light and eye glints.
      let x = round(cx),
        y = round(cy),
        jaw = round(1.7 * sin(z * PI));
      puff(x, y - 2, 7, dark, 6);
      rect(x - 5, y, 11, 5, dark);
      rect(x - 4, y + 3, 9, 4 + jaw, dark);
      puff(x, y - 2, 6, '#b1b9d1', 5);
      rect(x - 4, y, 9, 4, '#c7cce3');
      puff(x - 1, y - 3, 5, '#fff6df', 4);
      rect(x - 4, y, 8, 2, '#fff6df');
      rect(x - 4, y - 5, 4, 1, white);
      for (let side of [-1, 1]) {
        let eye = x + 3 * side;
        puff(eye, y - 1, 1.68, dark, 1.65);
        dot(eye, y, 1, pal[1]);
      }
      rect(x, y + 1, 1, 2, dark);
      rect(x - 3, y + 3, 7, 1, white);
      rect(x - 3, y + 4 + jaw, 7, 2, '#dcd6d5');
      for (let i of [-2, 1]) rect(x + i, y + 4 + jaw, 1, 1, dark);
      star(x - 5, y - 6, 2.54 * s, white);
    }
  }
  try {
    let z = (t - 0.56) / 0.44;
    switch (kind) {
      case 'gallop':
      case 'dust':
        footsteps();
        break;
      case 'soul':
      case 'death':
        death(kind === 'soul');
        break;
      case 'hit':
        opacity(1 - t);
        glow(0, 0, 14 * (1 - t), '#ff672d', 0.87);
        star(0, 0, 10 * clamp(1 - t * 3.1), '#fff3bb');
        sparks(0, 0, t, 11, 18, heat, Math.atan2(dy, dx), 4.3, 9);
        break;
      case 'block': {
        let f = clamp(t * 7),
          r = 8 + f * 2,
          y = -2 - 3 * t;
        opacity((1 - t) * 0.89);
        glow(0, y, 16, ice, 0.87);
        puff(0, y, r * 0.84, '#206093', r * 0.92);
        for (let dir of [-1, 1]) {
          line(0, y - r, dir * r, y - r * 0.6, ice, 2);
          line(dir * r, y - r * 0.6, dir * r * 0.76, y + r * 0.5, ice, 2);
          line(dir * r * 0.76, y + r * 0.5, 0, y + r, ice, 2);
          line(0, y + 3, dir * 5, y - 2, white, 2);
        }
        star(-5, y - 6, 4 * (1 - t), white);
        sparks(0, y, t, 8, 20, frost, 0, arc, 6);
        break;
      }
      case 'bow':
      case 'crossbow':
      case 'volley':
      case 'throw':
      case 'cannon': {
        let gun = kind === 'cannon',
          start = kind === 'crossbow' ? 0.27 : 0.16,
          q = (t - start) / (0.56 - start);
        if (gun && q > -0.07 && q < 0.69) {
          let a = clamp((q + 0.07) / 0.76),
            x = X + dx * 10,
            y = Y + dy * 10 - 2;
          opacity(1 - a);
          glow(x, y, 10, '#ff7626', 0.82);
          for (let i = 0; i < 4; i++)
            smoke(
              x + dx * a * 10 + (hash(i) - 0.5) * 9,
              y + dy * a * 10 - 6 * a + (hash(i + 11) - 0.5) * 8,
              2 + a * 3,
              '#493540',
              '#846f67',
              '#ddc5ad'
            );
          star(x, y, 8 * (1 - a), '#fff6cb');
          opacity(1);
        }
        if (kind === 'volley') {
          missile(q * 0.99, 7, 4);
          missile(q * 0.97, -7, -4);
          opacity(1);
        }
        missile(q, 0, 0);
        if (gun) explode(0, 0, z, 12);
        else if (z >= 0 && z < 0.64) sparks(0, 0, z / 0.64, 6, 11, kind === 'volley' ? frost : heat);
        break;
      }
      case 'rush': {
        let q = clamp((t - 0.21) / 0.35),
          f = sin(PI * q);
        for (let i = -2; i <= 2; i++) {
          let a = q * min(dist, 28),
            offset = i * 4;
          let x = dx * (a - min(dist, 28)) - dy * offset,
            y = dy * (a - min(dist, 28)) + dx * offset;
          opacity(f * 0.84);
          line(x - dx * 13, y - dy * 13, x, y, ice);
          star(x, y, (3 - abs(i)) * f, white);
        }
        opacity(1);
        slash((t - 0.33) / 0.44, frost, turn, 16, 0);
        if (z >= 0) sparks(0, 0, z, 15, 29, frost, Math.atan2(dy, dx), 2.6, 6);
        break;
      }
      case 'sword':
      case 'strike': {
        let power = kind === 'strike',
          q = (t - 0.31) / 0.5;
        if (power) slash(q + 0.08, heat, -turn, 16, 0.21);
        slash(q, power ? heat : frost, turn, power ? 19 : 15, -0.15);
        if (z >= 0 && power) {
          ring(0, 2, 22 * ease(z), 12 * ease(z), z * 1.4, '#ffab5e');
          sparks(0, 0, z, 16, 24, heat);
        }
        break;
      }
    }
  } finally {
    c.restore();
  }
}

// Northland spellbook. Pixel masks are run-length encoded once, outside the paint loop.
const spellBrush21 = (() => {
  const ink = {
    arcane: ['#181351', '#5542ed', '#22adff', '#75ebff', '#f4ffff'],
    holy: ['#642845', '#e96935', '#ffb940', '#ffec93', '#fffef2'],
    shadow: ['#120d26', '#402262', '#8243de', '#c692ff', '#eddcff'],
    curse: ['#290f2e', '#5c1969', '#e4289b', '#fa7ac0', '#fff0e3'],
    drain: ['#280f20', '#740f35', '#ed1548', '#ff7971', '#ffead6'],
    heal: ['#08443f', '#009977', '#16e5a0', '#99ffd2', '#f9fff0'],
    purge: ['#13356c', '#247ac4', '#5ccaff', '#ffdf7b', '#faffff'],
    cover: ['#0e2454', '#224baf', '#2089ea', '#65dcff', '#f6f7ff'],
    venom: ['#243217', '#55740d', '#99df29', '#e1ff72', '#ffffde'],
    poison: ['#201438', '#492066', '#6ac533', '#bdff64', '#f2ffc1'],
    volleyMagic: ['#201547', '#772ec1', '#db5dff', '#66f2ff', '#ffffff'],
    fire: ['#54122b', '#bb2020', '#fb5626', '#ffb538', '#fff8a0']
  };
  const masks = {
    skull: [
      '....00000....',
      '..004444300..',
      '.04444333320.',
      '.04433333320.',
      '0433333333220',
      '0330003000220',
      '0300103010020',
      '0230032300220',
      '.02332023320.',
      '..002323200..',
      '...0303030...',
      '...0202020...',
      '....0.0.0....'
    ],
    wraith: [
      '.....22....',
      '...2320....',
      '..3200001..',
      '.320000001.',
      '23044004401',
      '22003003001',
      '.210000001.',
      '.21000001..',
      '..210001.1.',
      '...21001...',
      '....10....1',
      '...10......'
    ],
    shield: [
      '......4......',
      '...4443444...',
      '4443333333444',
      '4321111111234',
      '4212344322123',
      '4212344322123',
      '3214444444123',
      '3212344322123',
      '.32134432213.',
      '.32134432213.',
      '..321333213..',
      '...3212213...',
      '....32113....',
      '.....323.....',
      '......3......'
    ],
    wing: [
      '444..........',
      '.44444.......',
      '.34444444....',
      '..333344444..',
      '...444333444.',
      '....34443344.',
      '......3443344',
      '.......334334',
      '........33334',
      '..........333'
    ],
    heart: [
      '..333...333..',
      '.34443.33333.',
      '3443333333332',
      '3433333333322',
      '3333333333322',
      '.33333333322.',
      '..333333322..',
      '...3333322...',
      '....23322....',
      '.....222.....',
      '......2......'
    ]
  };
  for (let name in masks) {
    let rows = masks[name],
      runs = [];
    for (let y = 0; y < rows.length; y++) {
      let row = rows[y];
      for (let i = 0, j; i < row.length; i = j) {
        j = i + 1;
        while (row[j] === row[i]) j++;
        if (row[i] !== '.') runs.push([+row[i], i - (row.length >> 1), y - (rows.length >> 1), j - i]);
      }
    }
    masks[name] = runs.sort((a, b) => a[0] - b[0]);
  }
  return { ink, masks };
})();
function magic21(ctx, kind, sx, sy, tx, ty, size, t, seed = 0) {
  if (!(size > 0 && t > 0 && t < 1)) return;
  let { ink, masks } = spellBrush21,
    pal = ink[kind] || ink.arcane;
  const { PI, sin, cos, min, max, round, abs, floor } = Math,
    turn = PI * 2;
  let unit = max(0.5, round(size / 16) / 2),
    dx = (sx - tx) / unit,
    dy = (sy - ty) / unit;
  const clamp = x => max(0, min(1, x)),
    ease = x => 1 - (1 - x) * (1 - x);
  const rand = n => {
    let v = Math.imul(n + 13, 0x45d9f3b) ^ ((seed * 10007) | 0);
    v = Math.imul(v ^ (v >>> 15), 0x27d4eb2d);
    return ((v ^ (v >>> 16)) >>> 0) / 4294967296;
  };
  let quiet = kind === 'heal' || kind === 'cover' || kind === 'purge',
    storm = kind === 'volleyMagic',
    venom = kind === 'venom' || kind === 'poison',
    soul = kind === 'drain',
    flame = kind === 'fire',
    haunt = kind === 'shadow' || kind === 'curse',
    holy = kind === 'holy' || kind === 'purge';
  const k = clamp((t - 0.56) / 0.44),
    fade = clamp((1 - t) * 6),
    launch = clamp((t - 0.16) / 0.4),
    source = sin(PI * clamp(t / 0.54)),
    self = abs(dx) + abs(dy) < 5;
  const scale = ctx.globalAlpha;
  ctx.save();
  ctx.translate(round(tx * 2) / 2, round(ty * 2) / 2);
  ctx.scale(unit, unit);
  ctx.shadowBlur = 0;
  ctx.shadowOffsetX = ctx.shadowOffsetY = 0;
  ctx.imageSmoothingEnabled = false;
  const alpha = v => (ctx.globalAlpha = clamp(v) * scale);
  function color(c) {
    ctx.fillStyle = pal[c];
  }
  function dot(x, y, n = 1) {
    let w = max(1, round(n));
    ctx.fillRect(round(x - w * 0.5), round(y - w * 0.5), w, w);
  }
  function rect(x, y, w, h) {
    ctx.fillRect(round(x), round(y), max(1, round(w)), max(1, round(h)));
  }
  function line(x, y, u, v, n = 1) {
    let d = max(1, round(max(abs(x - u), abs(y - v))));
    for (let j = 0; j <= d; j++) dot(x + ((u - x) * j) / d, y + ((v - y) * j) / d, n);
  }
  function glow(x, y, r, c, a) {
    if (r < 1 || a < 0.01) return;
    alpha(a);
    let z = ctx.createRadialGradient(x, y, 0, x, y, r);
    z.addColorStop(0, pal[c]);
    z.addColorStop(0.4, pal[c] + '9e');
    z.addColorStop(1, pal[c] + '00');
    ctx.fillStyle = z;
    ctx.fillRect(x - r, y - r, 2 * r, 2 * r);
  }
  function glyph(key, x, y, flip = false) {
    let last = -1;
    for (let [c, l, b, w] of masks[key]) {
      if (c !== last) {
        color(c);
        last = c;
      }
      rect(x + (flip ? 1 - l - w : l), y + b, w, 1);
    }
  }
  function ball(x, y, r) {
    let n = round(r);
    if (n < 2) {
      dot(x, y, n * 2);
      return;
    }
    let h = round(n * 0.58);
    rect(x - n, y - h, n * 2, h * 2);
    rect(x - h, y - n, h * 2, n * 2);
    if (n > 4) {
      let a = round(n * 0.8);
      rect(x - a, y - a, a * 2, a * 2);
    }
  }
  function star(x, y, r, c = 4) {
    let s = max(1, round(r));
    color(c);
    rect(x - s, y, s * 2 + 1, 1);
    rect(x, y - s * 1.35, 1, s * 2.7 + 1);
    if (s >= 3) rect(x - 1, y - 1, 3, 3);
  }
  function plus(x, y, n, c = 4) {
    color(c);
    n = max(1, round(n));
    rect(x - 1, y - n, 2, n * 2);
    rect(x - n, y - 1, n * 2, 2);
  }
  function ring(x, y, r, s, c, theta = 0, len = turn, n = 1) {
    let count = max(1, round(abs(len * r) / max(0.91, n * 0.86)));
    color(c);
    for (let i = 0; i < count; i++) {
      let b = theta + (len * i) / count;
      dot(x + r * cos(b), y + s * sin(b), n);
    }
  }
  function ray(x, y, x2, y2, n, phase) {
    let a = x,
      b = y;
    for (let j = 1; j <= n; j++) {
      let w = j === n ? 0 : rand(phase + j * 7) * 5 - 2.5;
      let u = x + ((x2 - x) * j) / n + w,
        v = y + ((y2 - y) * j) / n - w * 0.75;
      line(a, b, u, v);
      a = u;
      b = v;
    }
  }
  // Charge. The orbit closes on the casting hand as the projectile launches.
  if (source > 0 && !self) {
    let x = dx,
      y = dy - 4,
      bright = source * (quiet || storm ? 0.52 : 1);
    glow(x, y, 14, 2, bright * 0.82);
    alpha(bright);
    let r = 13 - 5 * source;
    for (let j = 0; j < 3; j++) {
      let a = t * 10 + (turn * j) / 3;
      ring(x, y, r, r * 0.79, j === 0 ? 4 : 3, a, 1.34);
      dot(x + r * cos(a), y + r * 0.79 * sin(a), 2);
    }
    star(x, y, source * 4);
  }
  function point(m, side = 0) {
    let v = sin(m * PI),
      h = soul ? 4 : quiet ? 9 : flame ? 15 : storm ? 21 : 8;
    return [dx * (1 - m) + side * v, dy * (1 - m) - v * h - 4 * (1 - m)];
  }
  if (!self && launch > 0 && t < 0.7) {
    let trail = clamp((0.7 - t) / 0.14);
    let start = (t - 0.16) / 0.4,
      p = point(launch),
      x = p[0],
      y = p[1];
    glow(x, y, flame ? 16 : 11, 2, trail * 0.88);
    for (let j = 11; j >= 0; j--) {
      let m = start - j * 0.027;
      if (m < 0 || m > 1) continue;
      let [u, v] = point(m),
        q = 1 - j / 12,
        osc = sin(m * 10 + t * 8) * 3;
      alpha(q * trail);
      color(2);
      dot(u + osc, v, 2 + q * 2);
      color(3);
      dot(u - osc, v + osc * 0.55, 1 + q);
      color(4);
      dot(u, v, q * 2);
      if (storm) {
        color(3);
        dot(u - 9, v - 4, 1 + q * 2);
        color(2);
        dot(u + 9, v + 3, 1 + q * 2);
      }
    }
    if (launch < 1) {
      alpha(1);
      if (haunt) glyph(kind === 'curse' ? 'skull' : 'wraith', x, y);
      else if (flame) {
        for (let j = 0; j < 3; j++) {
          color(j + 1);
          ball(x, y - j, 6 - j);
        }
        color(4);
        ball(x, y - 2, 2);
      } else if (quiet && kind === 'heal') plus(x, y, 4);
      else if (venom) {
        color(0);
        ball(x, y, 4);
        color(2);
        ball(x, y, 3);
        color(4);
        dot(x - 1, y - 1, 2);
      } else {
        color(3);
        ball(x, y, 3);
        star(x, y, 4);
      }
    }
  }
  // The landing marker never obscures the defender's face.
  if (t > 0.2 && t < 0.68) {
    let q = sin((PI * (t - 0.2)) / 0.48);
    alpha(q * 0.8);
    for (let j = 0; j < 2; j++) ring(0, 10, 19 - 6 * q, 4, j + 2, t * 11 + j * PI, 2.4);
  }
  if (self && kind === 'poison' && t < 0.65) {
    for (let i = 0; i < 7; i++) {
      let f = (t * 2 + rand(i)) % 1,
        x = sin(i * 4.2 + t * 6) * 12;
      alpha(sin(f * PI) * clamp(t * 10));
      color(2);
      ball(x, 10 - 24 * f, 2);
      color(4);
      dot(x - 1, 9 - 24 * f);
    }
  }
  if ((holy || quiet || self) && t > 0.15 && t < 0.64) {
    let w = clamp((t - 0.15) / 0.41),
      intensity = sin(PI * clamp((t - 0.15) / 0.49));
    for (let i = 0; i < 10; i++) {
      let a = (i * turn) / 10 + t * 3,
        r = 20 - 14 * w,
        x = cos(a) * r,
        y = sin(a) * r * 0.69 - (1 - w) * 7;
      alpha(intensity);
      color((i % 2) + 3);
      dot(x, y, 1 + (i % 3 === 0 ? 1 : 0));
    }
    if (holy) {
      glow(0, -21, 14, 3, intensity * 0.67);
      alpha(intensity);
      star(0, -21, 6 * intensity);
      color(3);
      rect(-1, -18, 2, 19 * w);
    }
  }
  if (t >= 0.56) {
    let burst = ease(k),
      flash = 1 - clamp(k / 0.51),
      rise = sin(k * PI),
      shrink = 1 - k;
    let amount = fade * (storm || quiet ? 0.75 : 1);
    glow(0, -2, 23 + burst * 11, haunt ? 0 : 2, amount * (0.63 + 0.37 * flash));
    glow(0, 0, 20, 4, flash * 0.9);
    alpha(amount * shrink);
    if (!quiet && !haunt && !venom) {
      let r = 5 + burst * 21;
      for (let j = 0; j < 4; j++) ring(0, 0, r, r * 0.74, (j % 2) + 2, j * PI * 0.5 + t * 5, 1.22, 1 + flash);
    }
    if (flame) {
      // A billowing, red-edged fireball breaks apart into independent tongues.
      let cells = [];
      for (let j = 0; j < 7; j++) {
        let u = sin(2.4 * j) * 13 * rise,
          y = -4 - rand(j + 39) * 19 * burst;
        alpha(0.53 * rise * fade);
        color(0);
        ball(u, y, 2 + 4 * rise);
        color(1);
        ball(u, y + 2, 1 + 3 * rise);
        alpha(fade);
        color(3);
        line(u - 1, y - 5, u + 1, y - 9 + 2 * rand(j));
      }
      for (let i = 0; i < 9; i++) {
        let a = (i * turn) / 9,
          r = 4 + rand(i) * 5;
        cells.push([
          cos(a) * r * burst * 1.8,
          sin(a) * r * burst - 15 * k * rand(i + 55) - 2,
          1 + (1 - k) * r
        ]);
      }
      for (let j = 1; j <= 4; j++) {
        alpha(fade * (j === 4 ? flash : 0.8));
        color(j);
        for (let [x, y, r] of cells) if (r > j) ball(x, y - (j - 1) * 0.84, r - j + 0.8);
      }
      alpha(flash);
      star(0, -2, 10, 4);
    } else if (kind === 'arcane' || storm) {
      // Forked rays, with disconnected secondary branches.
      let w = storm ? 4 : 6;
      for (let i = 0; i < w; i++) {
        let a = (i * turn) / w + rand(i) * 0.45,
          x = cos(a) * (8 + 12 * burst),
          y = sin(a) * (9 + 13 * burst);
        alpha(fade);
        color(i % 2 ? 3 : 2);
        ray(x * 0.19, y * 0.19, x, y, 5, 131 * i + floor(6 * k));
        if (i % 2 === 1) {
          color(4);
          ray(x * 0.43, y * 0.43, x * 0.72 + y * 0.22, y * 0.63 - x * 0.2, 3, i);
          dot(x, y, 2);
        }
      }
      alpha(fade);
      star(-1, -1, 7 * shrink);
      if (storm)
        for (let i = -1; i <= 1; i++) {
          color(3);
          let u = i * 11;
          line(u + 4, -13 + 5 * burst, u + 11, -27 + 5 * burst, 2);
        }
    } else if (haunt || kind === 'poison') {
      let v = -3 - 12 * burst;
      for (let i = 0; i < 8; i++) {
        let a = (turn * i) / 8 + burst * 1.7,
          r = 7 + 6 * burst;
        alpha(fade * 0.73);
        color(i % 2 ? 1 : 2);
        ball(cos(a) * r, v + sin(a) * r, 2 + 2 * shrink);
      }
      alpha(fade);
      ctx.save();
      ctx.translate(0, round(v));
      ctx.scale(1.33, 1.33);
      glyph(kind === 'shadow' ? 'wraith' : 'skull', 0, 0);
      ctx.restore();
      if (kind === 'curse') {
        for (let side of [-1, 1]) {
          color(3);
          line(side * 6, v - 6, side * 10, v - 13, 2);
          dot(side * 10, v - 14);
          color(4);
          dot(side * 4, v);
        }
      }
      if (kind === 'shadow') for (let j = 0; j < 3; j++) ring(0, v, 14, 12, 3, (turn * j) / 3 - k * 4, 1.1);
    } else if (holy) {
      let x = 0,
        y = -5 - 7 * burst;
      alpha(fade * 0.25);
      color(3);
      rect(-7, -38, 14, 45);
      alpha(flash * 0.87);
      color(4);
      rect(-3, -38, 6, 46);
      alpha(fade);
      glyph('wing', x - 11 - 3 * burst, y - 3);
      glyph('wing', x + 11 + 3 * burst, y - 3, true);
      if (kind === 'purge') {
        for (let i = 0; i < 3; i++) {
          color(i + 1);
          let w = 6 - 2 * i,
            h = 9 - 3 * i;
          for (let k = -h; k <= h; k++) {
            let q = round(w * (1 - abs(k) / h));
            rect(x - q, y + k, q * 2 + 1, 1);
          }
        }
        star(x, y, 2);
      } else {
        color(2);
        rect(x - 2, y - 8, 5, 18);
        rect(x - 6, y - 4, 13, 5);
        color(4);
        rect(x - 1, y - 7, 3, 16);
        rect(x - 5, y - 3, 11, 3);
      }
      ring(x, y - 11, 6, 2, 3);
    } else if (kind === 'heal') {
      alpha(fade);
      ring(0, 10 - 8 * burst, 16, 5, 3, k * 8, 5.3);
      let y = -7 - 10 * burst;
      glow(0, y, 14, 2, fade * 0.9);
      alpha(fade);
      color(0);
      ball(0, y, 7);
      glyph('heart', 0, y);
      plus(0, y, 3, 0);
      plus(0, y, 2);
    } else if (kind === 'cover') {
      alpha(fade);
      ring(0, 10, 16, 5, 3);
      for (let j = 0; j < 3; j++) ring(0, 7, 17 - j, 25 - j, 3, PI + k * 0.7, PI - k * 1.4);
      glyph('shield', 0, -2 - burst * 5);
    } else if (soul) {
      alpha(fade);
      color(2);
      for (let w of [-1, 0, 1]) {
        let x = w * 6;
        line(x - 4, -12, x + 3, 6, 3);
        color(4);
        line(x - 3, -12, x + 4, 6);
        color(2);
      }
      for (let i = 0; i < 3; i++) {
        let f = clamp(k * 1.38 - i * 0.13),
          offset = 12 * sin(2 * PI * f + i * 2.09);
        if (f <= 0 || f >= 1) continue;
        let [x, y] = point(1 - f, offset);
        glow(x, y, 10, 2, fade * 0.85);
        alpha(fade);
        for (let j = 0; j < 5; j++) {
          let [u, v] = point(1 - max(0, f - j * 0.024), offset);
          color(j < 1 ? 4 : j < 3 ? 3 : 2);
          dot(u, v, 4 - j * 0.77);
        }
      }
      if (k > 0.66) {
        glow(dx, dy - 4, 17, 2, fade * 0.8);
        alpha(fade);
        plus(dx, dy - 5, 4);
      }
    }
    // Trajectories are evaluated from normalized time, independent of frame rate.
    let count = storm ? 9 : quiet ? 10 : 17;
    for (let i = 0; i < count; i++) {
      let z = clamp(k * (0.88 + 0.52 * rand(i + 50))),
        a = (turn * (i + rand(i + 270))) / count;
      if (z === 1) continue;
      let x0 = cos(a),
        y0 = sin(a),
        v = 9 + rand(i + 31) * 22;
      let x = x0 * v * ease(z),
        y = y0 * v * 0.8 * ease(z);
      if (quiet || venom) {
        x *= 0.66;
        y = 10 - rand(i + 70) * 18 - z * 21;
      } else if (flame) y += 14 * z * z - 11 * z;
      if (abs(x) < 9 && (quiet || haunt || venom)) x += x < 0 ? -9 : 9;
      alpha(amount * min(1, (1 - z) * 3));
      color((i % 3) + 2);
      if (venom && i % 3 === 0) {
        color(2);
        ball(x, y, 3);
        color(0);
        ball(x, y, 2);
        color(4);
        dot(x - 1, y - 1);
      } else if (quiet && i % 3 === 0 && kind === 'heal') plus(x, y, 2);
      else if (!flame && i % 4 === 0) star(x, y, 2 * shrink);
      else if (!quiet && !venom && i % 2 === 0)
        line(x, y, x - x0 * 6 * shrink, y - y0 * 6 * shrink, 1 + flash);
      else dot(x, y, 1 + 2 * shrink * rand(i + 5));
    }
  }
  ctx.restore();
}

// Northland combat sound bank. Original, procedurally rendered stereo cues.
// All synthesis is done once per cue. The Web Audio mixer only plays back PCM.
