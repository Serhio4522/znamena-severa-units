const posed21 = new Map();
function canvasUnit21(id, pose = 'idle', phase = 0) {
  if (pose === 'idle' && !beast22(id)) {
    sprite(null, 0, id);
    return portraits[id];
  }
  let n = pose === 'run' ? 12 : 16,
    k = Math.min(n, Math.max(0, Math.round(phase * n))),
    code = id + ':' + pose + ':' + k;
  let pic = posed21.get(code);
  if (!pic) {
    let before = C;
    pic = document.createElement('canvas');
    pic.width = pic.height = 64;
    try {
      C = pic.getContext('2d');
      character(0, 0, id, pose, k / n);
    } finally {
      C = before;
    }
    if (posed21.size >= 220) posed21.delete(posed21.keys().next().value);
    posed21.set(code, pic);
  }
  return pic;
}
function drawUnit21(g, id, x, y, size, pose, phase, flip, alpha = 1) {
  g.save();
  g.imageSmoothingEnabled = false;
  g.globalAlpha *= alpha;
  g.translate(Math.round(2 * x) / 2, Math.round(2 * y) / 2);
  if (flip) g.scale(-1, 1);
  let pic = canvasUnit21(id, pose, phase);
  g.drawImage(pic, -size / 2, -size / 2, size, size);
  g.restore();
}
const shade21 = u => ['shade', 'spirit'].includes(D(u).pic);
function isMount21(u) {
  return D(u).pic === 'horse';
}
const fxSheets21 = {};
function sheet21(ctx, key, x, y, size, t, alpha = 0.7) {
  let im = fxSheets21[key];
  if (!im || !im.complete || !im.naturalWidth || t < 0 || t >= 1) return;
  let offset = 32 * Math.floor(t * (im.naturalWidth / 32));
  ctx.save();
  ctx.imageSmoothingEnabled = false;
  ctx.globalAlpha *= alpha;
  ctx.drawImage(im, offset, 0, 32, 32, Math.round(x - size / 2), Math.round(y - size / 2), size, size);
  ctx.restore();
}
function style21(a, s) {
  if (s === 'volley') return arcane(D(a)) ? 'volleyMagic' : 'volley';
  if (s) return s;
  let d = D(a);
  if (['emberwyrm', 'phoenix'].includes(a.id)) return 'fire';
  if (a.id === 'hydra') return 'shadow';
  if (a.id === 'gunner') return 'cannon';
  if (a.id === 'slinger') return 'throw';
  if (d.pic === 'prelate' || ['healer', 'abbot', 'herbal'].includes(a.id)) return 'holy';
  if (shade21(a) || ['hex', 'warlock', 'oracle'].includes(a.id)) return 'shadow';
  if (arcane(d)) return ['mage', 'acolyte'].includes(a.id) ? 'fire' : 'arcane';
  if (d.ranged) return insignia[a.id].endsWith('crossbow') ? 'crossbow' : 'bow';
  return 'sword';
}
// Bestiary effects. World coordinates are converted to a 32-pixel fighter grid.
// Every point of the animation can be rendered independently of earlier frames.
const beastPalettes22 = {
  inferno: ['#470e26', '#9b1024', '#ee2123', '#ff671c', '#ffc740', '#fffee0'],
  blizzard: ['#16285e', '#2a49af', '#177ed8', '#23ccff', '#a2fcff', '#ffffff'],
  miasma: ['#221535', '#462054', '#539124', '#91db18', '#d8fc48', '#fffcc0'],
  quake: ['#170f32', '#392352', '#5d4b69', '#9665d0', '#ef89ff', '#fff3ff'],
  rebirth: ['#6d0f44', '#bd1e28', '#ff4927', '#ffa526', '#ffe663', '#fffbd3'],
  talon: ['#1b205b', '#305198', '#4589e9', '#7ce6ff', '#ffd463', '#fffef4']
};
function magic22(ctx, kind, sx, sy, tx, ty, size, t, seed = 0) {
  const pal = beastPalettes22[kind];
  if (!pal || !(t > 0 && t < 1 && size > 0)) return;
  const { max, min, abs, round, cos, sin, PI, floor, hypot } = Math,
    c = ctx,
    turn = PI * 2,
    original = c.globalAlpha;
  const u = max(0.5, round(size / 16) * 0.5),
    X = (sx - tx) / u,
    Y = (sy - ty) / u,
    d = hypot(X, Y),
    nx = d ? -X / d : 1,
    ny = d ? -Y / d : 0;
  const stop = f => max(0, min(1, f)),
    ease = f => 1 - (1 - f) * (1 - f),
    time = (a, b) => stop((t - a) / (b - a));
  const s = time(0.15, 0.56),
    k = time(0.56, 1),
    burst = ease(k),
    flash = 1 - time(0.56, 0.71),
    fade = 1 - time(0.81, 1);
  const fire = kind === 'inferno',
    ice = kind === 'blizzard',
    bird = kind === 'rebirth',
    goo = kind === 'miasma',
    rock = kind === 'quake',
    claw = kind === 'talon';
  function rand(i) {
    let h = Math.imul(i + 431, 0x68e31da4) ^ Math.imul(seed + 31, 0xb5297a4d);
    h = Math.imul(h ^ (h >>> 16), 0x45d9f3b);
    return ((h ^ (h >>> 15)) >>> 0) / 4294967296;
  }
  c.save();
  c.shadowBlur = 0;
  c.shadowOffsetX = c.shadowOffsetY = 0;
  c.translate(round(tx * 2) * 0.5, round(ty * 2) * 0.5);
  c.scale(u, u);
  function a(z) {
    c.globalAlpha = original * stop(z);
  }
  function col(z) {
    c.fillStyle = pal[z];
  }
  function box(x, y, w, h) {
    c.fillRect(round(x), round(y), max(1, round(w)), max(1, round(h)));
  }
  function bit(x, y, w = 1) {
    box(x - w / 2, y - w / 2, w, w);
  }
  function trail(x, y, l, b, n = 1) {
    let steps = max(1, round(max(abs(l - x), abs(b - y)) / max(1, n * 0.72)));
    for (let i = 0; i <= steps; i++) bit(x + ((l - x) * i) / steps, y + ((b - y) * i) / steps, n);
  }
  function glow(x, y, r, z, strength) {
    if (strength < 0.01 || r < 1) return;
    a(strength);
    let fill = c.createRadialGradient(x, y, 0, x, y, r);
    fill.addColorStop(0, pal[z]);
    fill.addColorStop(0.42, pal[z] + '9b');
    fill.addColorStop(1, pal[z] + '00');
    c.fillStyle = fill;
    c.fillRect(x - r, y - r, r * 2, r * 2);
  }
  function puff(x, y, r, h = r) {
    if (r < 1.6) {
      bit(x, y, 2 * r);
      return;
    }
    box(x - r, y - h * 0.55, r * 2, h * 1.1);
    box(x - r * 0.55, y - h, r * 1.1, h * 2);
    if (r >= 4) box(x - r * 0.81, y - h * 0.81, r * 1.62, h * 1.62);
  }
  function star(x, y, r, z = 5) {
    col(z);
    box(x - r, y, r * 2 + 1, 1);
    box(x, y - r * 1.4, 1, r * 2.8 + 1);
    if (r > 2) box(x - 1, y - 1, 3, 3);
  }
  function oval(x, y, w, h, start = 0, len = turn, n = 1) {
    let steps = max(1, round((len * max(w, h)) / n));
    for (let i = 0; i <= steps; i++) {
      let b = start + (i * len) / steps;
      bit(x + cos(b) * w, y + sin(b) * h, n);
    }
  }
  // Fill a triangular facet with horizontal pixel runs.
  function tri(x0, y0, x1, y1, x2, y2, z) {
    col(z);
    if (y0 > y1) {
      let l = x0,
        m = y0;
      x0 = x1;
      y0 = y1;
      x1 = l;
      y1 = m;
    }
    if (y1 > y2) {
      let l = x2,
        m = y2;
      x2 = x1;
      y2 = y1;
      x1 = l;
      y1 = m;
    }
    if (y0 > y1) {
      let l = x0,
        m = y0;
      x0 = x1;
      y0 = y1;
      x1 = l;
      y1 = m;
    }
    if (y2 - y0 < 0.8) {
      box(min(x0, x1, x2), y0, max(x0, x1, x2) - min(x0, x1, x2), 1);
      return;
    }
    for (let y = Math.ceil(y0); y < y2; y++) {
      let l = x0 + ((x2 - x0) * (y - y0)) / (y2 - y0),
        r = y < y1 ? x0 + ((x1 - x0) * (y - y0)) / (y1 - y0) : x1 + ((x2 - x1) * (y - y1)) / (y2 - y1);
      c.fillRect(round(min(l, r)), y, round(abs(r - l)) + 1, 1);
    }
  }
  function zig(x, y, v, w, noise, salt) {
    let px = x,
      py = y;
    for (let j = 1; j <= 6; j++) {
      let f = j / 6,
        q = j === 6 ? 0 : noise * (rand(salt + j + floor(t * 19)) - 0.5);
      let ax = x + (v - x) * f + q,
        ay = y + (w - y) * f + q * 0.5;
      trail(px, py, ax, ay);
      px = ax;
      py = ay;
    }
  }
  function flame(x, y, w, h, l) {
    // A black-red edge, a bent tongue and a pale core.
    let b = l * w;
    tri(x - w, y, x + b, y - h, x + w, y, 1);
    tri(x - w * 0.8, y, x + b * 0.8, y - h * 0.83, x + w * 0.75, y, 2);
    tri(x - w * 0.58, y, x + b * 0.43, y - h * 0.62, x + w * 0.5, y, 3);
    tri(x - w * 0.3, y, x - b * 0.21, y - h * 0.39, x + w * 0.3, y, 4);
  }
  let muzzle = min(11, d * 0.32),
    hx = X + nx * muzzle,
    hy = Y + ny * muzzle - min(4, d * 0.15);
  const power = sin(time(0, 0.43) * PI);
  if (!bird && power > 0 && d > 8) {
    glow(hx, hy, 14, 3, power * 0.76);
    a(power * 0.94);
    for (let i = 0; i < 8; i++) {
      let angle = (i * PI) / 4 + 5 * t,
        r = 3 + 12 * (1 - time(0, 0.28));
      col(3 + (i % 3));
      bit(hx + cos(angle) * r, hy + sin(angle) * r, 2);
    }
    star(hx, hy, 3.8 * power);
  }
  if ((fire || ice) && s > 0 && t < 0.81) {
    // Conical jet. Its trailing edge follows the mouth across the scene.
    let tail = time(0.48, 0.81),
      n = max(7, min(60, round(d / 3))),
      band = [];
    for (let i = 0; i <= n; i++) {
      let v = s - ((s - tail) * i) / n,
        phase = v * 16 - 27 * t;
      let width =
        (1.65 + v * 5.25) *
        (0.84 + 0.17 * sin(phase * 1.7) + 0.09 * sin(phase * 3)) *
        stop((s - v + 0.055) * 8);
      let sway = sin(phase) * v * 2 + sin(v * PI) * 2;
      let x = hx * (1 - v) + ny * sway,
        y = hy * (1 - v) - nx * sway;
      band.push([x, y, width, v]);
    }
    let [headX, headY] = band[0],
      jet = stop(s * 7) * stop((0.81 - t) * 7);
    glow(headX, headY, 18, 3, 0.78 * jet);
    for (let j = 0; j < 4; j++) {
      col(2 + j);
      a(j === 0 ? 0.81 * jet : jet);
      for (let [x, y, width, v] of band) {
        let wobble = sin(v * 12 - 18 * t) * width * 0.28;
        let r = width * (1 - j * 0.25);
        puff(x + ny * wobble * j * 0.5, y - nx * wobble * j * 0.5, r);
      }
    }
    for (let i = 0; i < 15; i++) {
      let v = (rand(i) + t * 1.85) % 1;
      if (v > s || v < tail) continue;
      let gap = (i & 1 ? 1 : -1) * (2.5 + rand(i + 61) * 7 * v),
        x = hx * (1 - v) + ny * gap,
        y = hy * (1 - v) - nx * gap;
      col(2 + (i % 4));
      trail(x, y, x - nx * (3 + v * 4), y - ny * (3 + v * 4), 1 + (i % 2));
      if (ice && i % 3 === 0) star(x, y, 1.3);
    }
  }
  if (goo && s > 0 && t < 0.7) {
    // Three staggered arcs leave distinct trails of floating venom.
    for (let j = -1; j <= 1; j++) {
      let f = (t - 0.15 - abs(j) * 0.04) / 0.41;
      if (f < 0 || f > 1.3) continue;
      for (let i = 6; i >= 0; i--) {
        let v = f - i * 0.048;
        if (v < 0 || v > 1) continue;
        let z = sin(v * PI),
          x = hx * (1 - v) + z * j * 12 + v * j * 6,
          y = hy * (1 - v) - z * (12 + 6 * j);
        let r = (j ? 3.6 : 4.7) * (1 - 0.13 * i);
        if (!i) glow(x, y, 11, 3, 0.8);
        a(1 - i * 0.11);
        col(1);
        puff(x, y, r);
        col(3);
        puff(x, y - 0.5, r * 0.76);
        col(5);
        bit(x - r * 0.27, y - r * 0.35, r * 0.44);
      }
    }
  }
  if (rock && t > 0.08) {
    let wave = time(0.08, 0.56),
      f = time(0.23, 0.56);
    if (wave < 1) {
      let x = X * (1 - wave),
        y = Y * (1 - wave) + 11;
      glow(x, y, 11, 3, 0.64);
      a(wave);
      for (let i = 0; i < 5; i++) {
        let w = sin(i * 1.45 + t * 9);
        col((i % 2) + 1);
        puff(x + ny * w * 10, y + nx * w * 10 - abs(w * 5), 2.6);
        col(4);
        bit(x + ny * w * 10, y + nx * w * 10 - abs(w * 5), 1.5);
      }
    }
    glow(0, 10, 23, 3, 0.53 * f * fade);
    a(f * fade);
    col(4);
    oval(0, 10, 14 + 4 * burst, 5 + 2 * burst);
    for (let i = 0; i < 8; i++) {
      let angle = PI * 0.25 * i + 3 * t,
        x = cos(angle) * 18,
        y = 10 + sin(angle) * 7;
      col(4);
      trail(x - 2, y - 2, x, y + 1);
      trail(x, y + 1, x + 2, y - 2);
      col(5);
      bit(x, y - 1);
    }
  }
  if (claw && t > 0.16 && k < 0.42) {
    // A descending fan of copper feathers and a blue-white lightning wake.
    let f = time(0.16, 0.56),
      x = X * (1 - f),
      y = Y * (1 - f) - sin(PI * f) * 20,
      side = X > 0 ? 1 : -1;
    let strength = sin(f * PI) * 0.96;
    if (strength > 0.01) {
      glow(x, y, 15, 3, strength * 0.76);
      a(strength);
      for (let i = 0; i < 5; i++) {
        let l = x + side * (4 + i * 3),
          b = y - 15 + 2 * i;
        tri(x, y, l, b, x + side * 2, y + 2, 1);
        col(4);
        trail(x, y, l, b);
      }
      col(5);
      zig(x, y, x + side * 7, y - 14, 4, 50);
      star(x, y, 3);
    }
  }
  if (bird) {
    let open = ease(time(0.03, 0.61)),
      rise = time(0.21, 1),
      v = 9 - open * 15 - rise * 11;
    let intensity = time(0.03, 0.35) * fade;
    glow(0, v, 25, 3, 0.61 * intensity);
    a(intensity);
    col(3);
    oval(0, 10, 11 + open * 7, 4, t * 12, 5.75, 2);
    for (let i = -1; i <= 1; i++) {
      let x = i * 7 * open;
      flame(x, 12 + v * 0.31, 4 + 2 * open, (12 - v * 0.72) * open, sin(i + t * 13) * 0.75);
    }
    // Individually articulated feather tips, pointed beak and long forked tail.
    for (let side of [-1, 1]) {
      let sweep = -8 - open * 6 - 7 * cos(t * 11);
      for (let j = 5; j >= 0; j--) {
        let x = side * open * (23 - j * 2.12 + sin(11 * t + j) * 1.6),
          y = v + open * (sweep + 4 * j);
        tri(side * 2, v + 5, x, y, side * open * (11 - j), v + open * (sweep + 4 * j + 7), 1);
        tri(side * 2, v + 4, x, y, side * open * (11 - j), v + open * (sweep + 4 * j + 5), j % 2 ? 2 : 3);
        col(4);
        trail(side * 3, v + 2, x, y);
      }
    }
    col(3);
    puff(0, v, 4, 6);
    puff(1, v - 5, 3);
    col(5);
    trail(-2, v + 3, 1, v - 6, 2);
    col(0);
    bit(2, v - 5, 1.5);
    tri(2, v - 4, 5, v - 3, 2, v - 2, 4);
    col(4);
    trail(-1, v - 6, -6, v - 10, 1.6);
    trail(-1, v - 5, -7, v - 7);
    if (k > 0) star(0, v + 2, 5 * (1 - k));
  }
  if (t >= 0.56) {
    glow(0, -2, 26, 3, fade * (0.47 + flash * 0.4));
    glow(0, 0, 18, 5, flash * 0.93);
    a(fade);
    if (fire) {
      // A molten, advancing ring and a curtain of flames.
      col(3);
      oval(0, 10, 6 + 17 * burst, 2 + 6 * burst, 0, turn, 1 + 2 * flash);
      for (let i = 0; i < 9; i++) {
        let w = (i - 4) * 4,
          x = w * (0.6 + 0.4 * burst),
          y = 9 + 2 * sin(i * 3.01);
        let hot = (1 - abs(w) * 0.022) * (0.61 + rand(20 + i) * 0.4);
        flame(
          x,
          y,
          4.7 - k * 1.85,
          hot * (11 + 24 * sin(k * PI)) * (0.86 + 0.15 * sin(t * 34 + i * 2)),
          sin(i * 1.6 + t * 13)
        );
      }
      a(flash);
      col(4);
      puff(0, 2, 9 * flash);
      star(0, 0, 9 * flash);
    } else if (ice) {
      // Faceted shards rise on a staggered base and crack as the frost lifts.
      for (let i = 0; i < 7; i++) {
        let j = i - 3,
          x = j * 4,
          y = 12 + sin(i * 5) * 2;
        let l = x + j * (2 + burst),
          v = y - (14 + 16 * (1 - abs(j) / 3) + rand(i) * 7) * ease(time(0.53, 0.71)) * (1 - 0.18 * k);
        tri(x - 5, y, l, v, x + 5, y, 1);
        tri(x - 4, y, l, v, x + 1, y - 5, 3);
        tri(x + 1, y - 5, l, v, x + 4, y, 2);
        col(5);
        trail(x - 4, y - 2, l, v);
        col(4);
        trail(l, v, l + (x + 3 - l) * 0.57, v + (y - v) * 0.57);
      }
      col(4);
      zig(-11, 7, 10, -7, 4, 61);
      if (k > 0.2) {
        let y = -7 - 12 * burst;
        for (let i = 0; i < 6; i++) {
          let b = (i * turn) / 6 + k * 0.42,
            x = cos(b),
            v = sin(b);
          col(5);
          trail(0, y, x * 7, y + v * 7);
          for (let q of [-1, 1]) trail(x * 4, y + v * 4, x * 6 + q * v * 2, y + v * 6 - q * x * 2);
        }
      }
    } else if (goo) {
      for (let i = 0; i < 11; i++) {
        let x = sin(i * 2.4) * (7 + 11 * burst),
          y = 5 - 12 * k + 8 * cos(i * 2.4);
        a(0.72 * fade);
        col(i % 2 ? 2 : 1);
        puff(x, y, 5 + rand(i) * 3);
        col(3);
        puff(x - 1, y - 2, 3 + rand(i) * 2);
      }
      for (let i = 0; i < 8; i++) {
        let x = (rand(24 + i) - 0.5) * 29,
          y = 7 - 27 * ((k + rand(i)) % 1),
          r = 1.5 + rand(i + 1) * 2.5;
        a(fade);
        col(1);
        puff(x, y, r + 0.7);
        col(4);
        puff(x, y, r);
        col(2);
        puff(x, y, r * 0.67);
        col(5);
        bit(x - 1, y - 1, 1.6);
      }
    } else if (rock) {
      for (let i of [-2, 2, -1, 1, 0]) {
        let f = ease(stop(k * 3.7 - 0.16 * abs(i))),
          x = i * 7,
          y = 11 - abs(i),
          w = 5 + rand(i) * 2;
        let h = f * (30 - abs(i) * 6 + rand(i) * 4) * (1 - time(0.84, 1) * 0.52),
          v = y - h,
          l = x + i * f * 1.7;
        if (h < 1) continue;
        tri(x - w, y, l - 4, v, l + w, v + 2, 1);
        tri(x - w, y, l + w, v + 2, x + w, y, 1);
        tri(x - w, y, l - 4, v, l + 1, v + 4, 2);
        tri(x - w, y, l + 1, v + 4, x + 2, y, 2);
        tri(l - 4, v, l + w, v + 2, l + 1, v + 5, 3);
        col(4);
        trail(l - 4, v, l + w, v + 2);
        if (h > 12) {
          let p = v + 10;
          col(4);
          trail(l, p - 4, l, p + 5);
          trail(l - 3, p - 2, l, p + 1);
          trail(l, p + 1, l + 3, p - 2);
          if (!i) {
            col(5);
            bit(l, p, 2);
          }
        }
      }
      col(4);
      zig(-16, 9, 16, 10, 5, 781);
      zig(-14, 12, -22, 13, 6, 79);
    } else if (claw) {
      a(fade);
      for (let j = 0; j < 3; j++) {
        let r = stop(0.19 + k * 3.7 - j * 0.12),
          off = X > 0 ? 1 : -1,
          x = off * (6 + (j - 1) * 7),
          y = -20 + j * 3;
        let bx = x - off * 18 * r,
          by = y + 31 * r;
        if (r <= 0) continue;
        col(1);
        trail(x, y, bx, by, 5);
        col(4);
        trail(x, y, bx, by, 3);
        col(5);
        trail(x, y, bx, by, 1.8);
        star(bx, by, 3);
        col(3);
        zig(bx, by, x + off * 4, y - 5, 8, 90 * j);
      }
      col(5);
      zig(0, -36, -4, 2, 12, 126);
      col(3);
      zig(0, -11, 11, -22, 7, 32);
    }
    // Secondary particles live in their own time to avoid synchronized disappearance.
    for (let i = 0; i < 18; i++) {
      let f = k * (1 + rand(30 + i) * 0.75);
      if (f >= 1) continue;
      let m = (turn * (i + rand(i))) / 18,
        r = (10 + 22 * rand(i + 2)) * ease(f);
      let x = cos(m) * r,
        y = sin(m) * r * 0.69;
      if (rock) y += f * f * 19 - f * 24;
      else if (fire || bird || goo) y -= 15 * f;
      a(fade * stop((1 - f) * 3));
      col((i % 3) + 3);
      if (rock && i % 3 !== 0) {
        col(1);
        puff(x, y, 1 + rand(i) * 2);
        col(3);
        bit(x - 1, y - 1, 2);
      } else if (i % 4 === 0) star(x, y, round((1 - f) * 2.6));
      else if (ice || claw) {
        trail(x, y, x - cos(m) * 5 * (1 - f), y - sin(m) * 5 * (1 - f), 1.5);
      } else bit(x, y, 1 + 2 * rand(i + 3));
    }
  }
  c.restore();
}
