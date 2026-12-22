let press21 = null;
// Exalted beasts. A single reusable scratch canvas holds the current frame.
let alliesPress22;
function allies22(x, y, id, pose = 'idle', phase = 0) {
  const { sin, cos, round, floor, ceil, abs, min, max, PI } = Math,
    t = max(0, min(1, phase)),
    q = t * PI * 2,
    beat = sin(q),
    wave = sin(PI * t);
  const run = pose === 'run',
    stride = run ? beat : 0,
    attack = pose === 'attack' ? wave : 0,
    cast = pose === 'cast' ? wave : 0,
    hurt = pose === 'hurt' ? wave : 0,
    fall = pose === 'fall' ? t : 0;
  const phoenix = id === 'phoenix' || id === 'lunaris',
    swoop = attack * attack,
    clock = pose === 'idle' ? 0.14 * beat : run ? beat : -0.62 * swoop + 0.53 * cast - 0.29 * hurt;
  if (!alliesPress22) {
    let c = document.createElement('canvas');
    c.width = c.height = 64;
    alliesPress22 = c;
  }
  const buf = alliesPress22.getContext('2d'),
    img = buf.createImageData(64, 64),
    out = new Uint32Array(img.data.buffer),
    a0 = new Uint32Array(4096);
  function rgb(v) {
    let h = parseInt(v.replace('#', ''), 16);
    return (0xff000000 | ((h & 255) << 16) | (h & 65280) | (h >> 16)) >>> 0;
  }
  const [K, I, T, S, L, W, N, O, G, J, Y, R, C1, C2, C3, C4, C5, M, U, F] = [
    '111325',
    '25213e',
    '414868',
    '7284aa',
    'bbd7e9',
    'fffdf3',
    '57243b',
    '925030',
    'c67a38',
    'f2aa43',
    'ffda6d',
    'fff3b0',
    '801837',
    'bf2732',
    'ee4220',
    'ff7422',
    'ffad22',
    '216491',
    '34e2ea',
    'f1ffff'
  ].map(v =>
    rgb(
      id === 'lunaris'
        ? {
            '57243b': '3a214d',
            925030: '563979',
            c67a38: '6357a8',
            f2aa43: '9184e1',
            ffda6d: 'c5bdff',
            fff3b0: 'efeaff',
            801837: '372565',
            bf2732: '45339e',
            ee4220: '4159ca',
            ff7422: '1ca7ce',
            ffad22: '53e3d4',
            216491: '742ca7',
            '34e2ea': 'f765ed'
          }[v] || v
        : v
    )
  );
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
  function Pn(col, ...vertices) {
    let [a, b, c, h, e, f] = mat,
      lo = 64,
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
    for (let v = max(0, lo); v < min(64, hi); v++) {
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
        if (hits[z + 1] > 0 && hits[z] < 64)
          a0.fill(col, v * 64 + max(0, hits[z]), v * 64 + min(64, hits[z + 1]));
    }
  }
  function r(col, u, v, w = 1, h = 1) {
    Pn(col, u, v, u + w, v, u + w, v + h, u, v + h);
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
          if (X >= 64 || X + width <= 0) continue;
          for (let q = max(0, Y); q < min(64, Y + width); q++)
            a0.fill(col, q * 64 + max(X, 0), q * 64 + min(X + width, 64));
        }
      }
      old = [xx, yy];
    }
  }
  function gem(u, v, col = F, s = 3) {
    Pn(K, u, v - s - 1, u + s + 1, v, u, v + s + 1, u - s - 1, v);
    Pn(col, u, v - s, u + s, v, u, v + s, u - s, v);
    r(W, u - 1, v - 1, 2);
  }
  function star(u, v, col = U) {
    r(col, u - 2, v, 5);
    r(col, u, v - 2, 1, 5);
    r(W, u, v);
  }
  function finish() {
    for (let i = 0; i < 4096; i++) {
      if (a0[i]) {
        out[i] = a0[i];
        continue;
      }
      let j = i % 64;
      if (
        (j && a0[i - 1]) ||
        (j < 63 && a0[i + 1]) ||
        a0[i - 64] ||
        a0[i + 64] ||
        (j && a0[i + 63]) ||
        (j < 63 && a0[i + 65])
      )
        out[i] = K;
    }
    buf.putImageData(img, 0, 0);
    C.drawImage(alliesPress22, x, y);
  }
  // Each primary feather follows a separate arc as the wing folds.
  function wing(far) {
    let [shade, down, mid, top, tip] = phoenix
      ? far
        ? [C1, C2, C3, C4, Y]
        : [C1, C3, C4, Y, W]
      : far
        ? [K, T, S, G, Y]
        : [N, O, G, J, R];
    const reach = far ? 0.69 : 0.96,
      up = (far ? 0.82 : 1) * (phoenix ? 0.89 : 0.99);
    let flap = (far ? 0.32 : 0) + clock * 0.51 - 0.86 * fall,
      fan = 1 + 0.13 * clock - 0.22 * fall;
    at(
      far ? 32 : 30,
      phoenix ? 31 : 34,
      flap,
      () => {
        Pn(K, -1, 4, -9, 5, -21, -3, -23, -10, -14, -13, -10, -12, -2, -5);
        for (let j = 4; j >= 0; j--) {
          let ex = (-25 - 0.7 * j + j * j * 0.35) * fan,
            ey = (-27 + 6.6 * j) * fan;
          let u = -11 + j * 0.7,
            v = -12 + 3.4 * j;
          Pn(
            K,
            u + 4,
            v - 1,
            u - 2,
            v - 5,
            ex + 3,
            ey + 1,
            ex - 1,
            ey - 2,
            ex + 1,
            ey + 5,
            (u + ex) * 0.5 - 2,
            v + 2,
            u + 1,
            v + 4
          );
          Pn(shade, u + 3, v, u - 2, v - 4, ex, ey, ex + 2, ey + 5, (u + ex) * 0.5 - 1, v + 1, u, v + 3);
          Pn(mid, u + 3, v, u - 2, v - 4, ex, ey, ex + 3, ey + 5, (u + ex) * 0.5, v, u, v + 2);
          Pn(top, u, v - 2, (u + ex) * 0.5, ey + (v - ey) * 0.45 - 1, ex, ey, ex + 4, ey + 4, u - 1, v);
          if (j < 4) l(tip, 1, ex + 1, ey + 1, ex + 4, ey + 4, u - 3, v - 2);
          if (phoenix && j % 2 === 0) Pn(C3, ex + 1, ey + 2, ex - 3, ey - 4, ex + 5, ey + 3, ex + 9, ey + 6);
        }
        Pn(
          shade,
          3,
          5,
          -5,
          6,
          -14,
          4,
          -19,
          0,
          -12,
          -1,
          -20,
          -6,
          -12,
          -5,
          -18,
          -12,
          -11,
          -10,
          -14,
          -16,
          -7,
          -13,
          1,
          -7
        );
        Pn(down, 2, 4, -6, 5, -15, 2, -10, 0, -16, -4, -10, -3, -15, -9, -8, -7, -12, -14, -5, -10, 0, -6);
        Pn(mid, 2, 2, -6, 4, -11, 2, -6, 1, -13, -3, -7, -1, -12, -8, -6, -5, -9, -12, -2, -7);
        l(tip, 2, -11, -14, -4, -10, 0, -6, 1, -3);
        l(top, 1, -10, -8, -6, -4, -3, -4);
        l(top, 1, -10, -2, -6, 0, -2, -1);
        l(shade, 1, -9, -5, -5, -2, -3, -2);
        if (!phoenix) {
          Pn(T, -2, -7, 4, -3, 3, 4, -2, 7, -6, 2, -5, -3);
          l(Y, 2, -5, -3, -2, -6, 3, -3);
          gem(-1, 0, U, 3);
        }
      },
      reach * (1 - 0.09 * abs(clock)),
      up * (1 - 0.39 * max(-clock, 0) - 0.26 * max(clock, 0) - 0.045 * cast)
    );
  }
  function tail() {
    // Golden lion's tail with a russet tuft, articulated at hip and tip.
    let s = beat * 2.7;
    l(K, 5, 21, 41, 12, 43, 6, 40, 4, 34 + s, 7, 30 + s);
    l(G, 3, 21, 41, 12, 43, 6, 40, 4, 34 + s, 7, 30 + s);
    l(Y, 1, 20, 40, 12, 42, 7, 39, 5, 34 + s, 8, 31 + s);
    at(7, 31 + s, 0.35 * beat, () => {
      Pn(K, -3, 1, -4, -3, -1, -8, 0, -5, 5, -7, 4, -2, 1, 1);
      Pn(O, -2, 0, -3, -3, 0, -6, -1, -3, 4, -5, 2, -1, 0, 0);
      l(J, 1, -2, -3, -1, -5);
      l(G, 1, 0, -2, 3, -4);
    });
  }
  function leg(fore, far) {
    let direction = fore ? 1 : -1,
      k = (far ? -1 : 1) * direction;
    let p = fore ? (far ? 34 : 39) : far ? 22 : 17;
    let u = p + direction * (far ? -2 : 1) + stride * k * 7 + (fore ? (far ? 3 : 12) * swoop : -4 * swoop);
    let h =
      58 -
      3 * Number(far) -
      max(0, k * cos(q)) * (run ? 7 : 0) -
      (fore ? (far ? 3 : 13) * swoop : 0) -
      5 * fall;
    let j = p + (fore ? -1 : 4) * direction + stride * k * 3,
      ky = 47 - (fore ? 4 * swoop : 0);
    let c = far ? N : O,
      e = far ? O : G,
      d = far ? G : J;
    l(K, 8, p, 41, j, ky, u, h - 2);
    l(c, 6, p, 41, j, ky, u, h - 2);
    l(e, 4, p, 40, j, ky, u, h - 2);
    l(d, 2, p + 1, 40, j + 1, ky, u + 1, h - 2);
    if (fore) {
      l(N, 5, j, ky, u, h);
      l(d, 3, j, ky, u, h);
      l(K, 2, j - 3, ky, j + 3, ky);
      l(far ? G : Y, 1, j - 3, ky - 1, j + 3, ky - 1);
      for (let i = 0; i < 3; i++) {
        let a = u - 3 + i * 3;
        l(K, 3, a, h - 1, a + 2, h - 1, a + 3, h + 1);
        l(far ? G : Y, 2, a, h - 1, a + 2, h - 1);
        r(far ? J : W, a + 2, h);
      }
    } else {
      Pn(K, u - 3, h - 4, u + 3, h - 5, u + 7, h, u + 7, h + 2, u - 4, h + 2);
      Pn(e, u - 2, h - 4, u + 2, h - 4, u + 6, h, u + 5, h + 1, u - 3, h + 1);
      r(d, u - 1, h - 2, 5, 2);
      r(c, u + 1, h, 1, 2);
    }
  }
  function head() {
    let [back, low, mid, top, hi] = phoenix ? [C1, C3, C4, Y, W] : [T, S, L, W, W];
    // Crown, swept ear tufts and jagged cheek feathers.
    Pn(
      K,
      -6,
      13,
      -12,
      16,
      -10,
      10,
      -16,
      11,
      -11,
      4,
      -15,
      5,
      -11,
      -2,
      -15,
      -3,
      -8,
      -7,
      -4,
      -10,
      5,
      -11,
      11,
      -7,
      13,
      1,
      9,
      8,
      5,
      12,
      1,
      17
    );
    Pn(
      back,
      -5,
      12,
      -10,
      14,
      -8,
      9,
      -14,
      10,
      -9,
      3,
      -13,
      4,
      -10,
      -2,
      -13,
      -3,
      -6,
      -7,
      -3,
      -9,
      5,
      -10,
      10,
      -6,
      11,
      0,
      8,
      7,
      4,
      11,
      1,
      15
    );
    Pn(
      mid,
      -4,
      10,
      -9,
      12,
      -6,
      6,
      -11,
      8,
      -7,
      1,
      -12,
      2,
      -7,
      -5,
      -2,
      -9,
      5,
      -9,
      10,
      -6,
      11,
      0,
      8,
      6,
      3,
      9,
      1,
      13
    );
    Pn(top, -5, 2, -10, 1, -5, -4, -9, -4, -3, -8, 4, -9, 10, -5, 10, -1, 4, 0, 1, 4, -3, 6);
    if (phoenix) {
      for (let j = 0; j < 3; j++) {
        let a = -3 + j * 4,
          b = -5 - j * 2,
          h = sin(q + 1.6 * j) * 2;
        Pn(
          C2,
          a + 4,
          b + 4,
          a - 4,
          b + 1,
          a - 12,
          b - 3 + h,
          a - 15,
          b - 9 + h,
          a - 8,
          b - 6 + h,
          a - 1,
          b - 5
        );
        Pn(C4, a + 4, b + 4, a - 4, b, a - 11, b - 4 + h, a - 14, b - 8 + h, a - 8, b - 5 + h, a - 1, b - 4);
        l(Y, 2, a - 10, b - 5 + h, a - 4, b - 3, a + 2, b + 2);
        l(W, 1, a - 5, b - 3, a, b + 1);
      }
      l(W, 1, -4, -6, 1, -7, 7, -6);
    } else {
      Pn(K, -8, -3, -13, -6, -15, -13, -5, -10, -1, -6);
      Pn(L, -8, -4, -12, -7, -14, -12, -6, -9, -3, -6);
      Pn(T, -10, -6, -12, -10, -7, -8, -5, -6);
      l(W, 2, -13, -11, -7, -9, -4, -6);
      l(W, 1, -9, -1, -5, -4);
      l(top, 2, -8, 6, -3, 3, -5, 7);
      l(top, 2, -3, 7, 1, 5, 0, 9);
    }
    // Hooked bill, independently opening lower jaw, cerulean iris.
    let gape = round(4 * cast + 2 * attack);
    Pn(K, 4, 2, 11, 3, 14, 6 + gape, 8, 9 + gape, 3, 8 + gape);
    Pn(O, 4, 5, 11, 6, 12, 6 + gape, 7, 8 + gape, 4, 7 + gape);
    l(Y, 1, 5, 7 + gape, 9, 7 + gape, 12, 6 + gape);
    if (gape) l(C2, 1, 6, 5 + gape, 9, 5 + gape);
    Pn(K, 3, 3, 9, -2, 14, 0, 17, 4, 16, 8, 13, 10, 12, 6, 5, 6);
    Pn(phoenix ? C1 : G, 5, 3, 9, 0, 14, 1, 16, 4, 15, 7, 14, 8, 13, 5, 6, 5);
    Pn(phoenix ? N : Y, 6, 3, 10, 0, 14, 2, 15, 4, 13, 3, 10, 4);
    l(phoenix ? Y : R, 1, 9, 0, 13, 1, 15, 4);
    r(N, 10, 2, 2);
    Pn(K, -5, -5, 6, -3, 10, -5, 8, 1, 4, 4, 0, 3, -1, 0);
    if (hurt < 0.32 && fall < 0.45) {
      r(M, 1, -2, 6, 4);
      r(U, 2, -1, 4, 3);
      r(K, 4, -2, 2, 3);
      r(W, 2, -2, 2, 2);
      r(F, 3, 2);
      l(K, 1, -3, -4, 4, -2, 8, -4);
    } else l(top, 1, 0, 0, 4, 1, 7, 0);
    l(hi, 2, -5, -6, 2, -5, 5, -4, 9, -6);
    if (phoenix) {
      l(W, 1, 0, 6, -4, 10, 1, 8);
      l(R, 1, 4, 9, 2, 13);
    }
  }
  function fireTail() {
    // Curving flame streamers split into bright individual outer barbs.
    for (let j = 2; j >= 0; j--) {
      let wob = 2.2 * sin(q + 1.4 * j),
        s = cos(q + 0.7 * j),
        f = 1.6 * sin(q + j);
      let path =
        j === 0
          ? [32, 36, 23, 38, 16, 43 + wob, 10, 42 + f, 4, 36 + f]
          : j === 1
            ? [34, 38, 28, 44, 21, 48 + wob, 14, 52 + s, 8, 51, 4, 47 + s]
            : [36, 38, 34, 44, 29, 51 + wob, 22, 55 + f, 18, 57 + s, 10, 59 + s];
      let n = path.length,
        u = path[n - 2],
        v = path[n - 1],
        xx = path[n - 4],
        yy = path[n - 3];
      let thick = path.slice(0, -2);
      l(C1, 7, ...thick);
      l(C3, 5, ...thick);
      l(C4, 3, ...path);
      for (let i = 0; i < path.length; i += 2) {
        path[i + 1]--;
      }
      l(Y, 2, ...path);
      l(W, 1, ...path.slice(0, -4));
      if (j === 2) {
        Pn(C2, xx + 1, yy - 3, xx + 3, yy + 1, u - 4, v + 1, u, v - 1);
        l(Y, 1, u - 1, v, xx, yy - 1);
      } else {
        Pn(C2, xx + 1, yy + 2, u + 1, v + 2, u - 1, v - 4, u + 3, v - 1);
        l(Y, 1, u, v - 1, xx, yy - 1);
      }
    }
  }
  function firebird() {
    at(0, -2 * stride - 2 * cast + 1.5 * beat * (pose === 'idle' ? 1 : 0), 0, () => {
      fireTail();
      wing(true);
      for (let i = 0; i < 2; i++) {
        let x = 34 + i * 6,
          y = 46 + i * 3 + 2 * stride;
        l(N, 4, x, 36, x - 1, y - 4, x + 2, y - 1, x + 6, y);
        l(J, 2, x, 36, x - 1, y - 4, x + 2, y - 1, x + 6, y);
        l(R, 1, x + 4, y - 2, x + 7, y - 1);
        r(O, x + 7, y);
      }
      Pn(C1, 17, 44, 24, 34, 36, 23, 46, 22, 47, 37, 43, 43, 35, 46, 22, 46);
      Pn(C3, 20, 44, 28, 33, 40, 23, 46, 24, 45, 36, 40, 42, 33, 45);
      Pn(C4, 23, 42, 30, 31, 42, 24, 45, 25, 44, 35, 39, 40, 33, 43);
      Pn(Y, 29, 44, 34, 30, 45, 27, 42, 36, 37, 39, 36, 37);
      l(R, 2, 28, 43, 34, 38, 38, 31, 43, 29);
      wing(false);
      at(43 + 1.5 * swoop, 24 + 3 * swoop, 0.19 * swoop - 0.24 * cast, head, 0.95);
      l(R, 2, 33, 32, 31, 35, 28, 36);
      gem(37, 34, U, 3);
    });
    for (let i = 0; i < 6; i++) {
      let f = (t + i * 0.35) % 1,
        xx = 8 + i * 8 + 3 * cos(q + i),
        yy = 57 - 29 * f - 4 * cast;
      if (f > 0.05 && f < 0.85) {
        r(C4, xx, yy, 2, 2);
        r(Y, xx, yy - 1, 1, 2);
      }
    }
  }
  function gryphon() {
    tail();
    leg(false, true);
    leg(true, true);
    at(0, -abs(stride) * 2, 0, () => {
      wing(true);
      Pn(K, 11, 45, 12, 37, 17, 33, 30, 32, 37, 22, 47, 28, 45, 43, 37, 50, 21, 50, 14, 49);
      Pn(O, 12, 44, 14, 37, 17, 34, 32, 33, 37, 25, 46, 29, 44, 43, 35, 49, 20, 49, 14, 48);
      Pn(J, 13, 44, 14, 38, 18, 35, 34, 33, 39, 29, 42, 39, 35, 45, 18, 46);
      Pn(G, 13, 44, 20, 39, 26, 41, 31, 39, 36, 43, 32, 47, 21, 47, 15, 46);
      Pn(Y, 14, 41, 16, 37, 21, 36, 24, 37, 19, 38, 16, 42);
    });
    leg(false, false);
    leg(true, false);
    Pn(G, 12, 44, 15, 39, 20, 40, 24, 44, 21, 49, 16, 49);
    l(J, 2, 14, 44, 16, 41, 20, 41);
    l(O, 1, 24, 43, 24, 46, 22, 48);
    at(0, -abs(stride) * 2, 0, () => {
      Pn(T, 26, 37, 32, 26, 45, 24, 48, 35, 44, 44, 41, 40, 38, 47, 33, 41, 29, 44);
      Pn(L, 27, 36, 32, 28, 44, 27, 47, 35, 44, 41, 42, 36, 38, 44, 35, 37, 31, 40);
      Pn(W, 30, 35, 35, 29, 43, 29, 45, 35, 40, 33, 38, 39, 35, 34);
      wing(false);
      at(42 + 1.4 * swoop, 22 + 3 * swoop, 0.23 * swoop - 0.22 * cast, head);
      l(N, 4, 31, 35, 38, 39, 45, 37);
      l(Y, 2, 31, 35, 38, 39, 45, 37);
      gem(39, 39, U, 3);
    });
  }
  at(
    32 - 2 * hurt,
    32 + 15 * fall + 2 * hurt,
    0.14 * hurt + 0.65 * fall,
    () => at(-32, -32, 0, phoenix ? firebird : gryphon),
    1 - 0.26 * fall - 0.09 * abs(clock) - 0.1 * hurt,
    (phoenix ? 0.9 : 1) * (1 - 0.65 * fall - 0.1 * abs(clock) - 0.12 * hurt)
  );
  if (cast > 0.1)
    for (let i = 0; i < 4; i++) {
      let a = q + i * PI * 0.5;
      star(42 + cos(a) * 17, 27 + sin(a) * 17, phoenix ? Y : U);
    }
  finish();
}

// Northland bestiary — rasterize the articulated parts before adding a pixel outline.
let press22 = null;
function beasts22(x, y, id, pose = 'idle', phase = 0) {
  const { sin, cos, round, floor, ceil, abs, min, max, PI } = Math,
    t = min(1, max(0, phase)),
    tau = 2 * PI;
  const clamp = n => min(1, max(0, n)),
    smooth = n => {
      let v = clamp(n);
      return v * v * (3 - 2 * v);
    };
  const cycle = t * tau,
    run = pose === 'run',
    idle = pose === 'idle' ? sin(cycle) : 0,
    step = run ? sin(cycle) : 0,
    up = run ? cos(cycle) : 0;
  const hurt = pose === 'hurt' ? sin(t * PI) : 0,
    cast = pose === 'cast' ? sin(t * PI) : 0,
    fall = pose === 'fall' ? smooth(t) : 0;
  const atk = pose === 'attack',
    pull = atk ? sin(PI * clamp(t / 0.46)) : 0;
  function bite(delay = 0) {
    return atk ? min(smooth((t - 0.22 - delay) / 0.26), smooth((1 - t + delay * 0.35) / 0.48)) : 0;
  }
  let mat = [1, 0, 0, 1, 0, 0];
  const [K, I, A, B, F, W, Y, H, G, E, R, P, V, L, D] = [
    '111325',
    '25213e',
    '334260',
    '586789',
    'b2c7dc',
    'fffff0',
    'fff996',
    'e6ad52',
    'a65e41',
    '972449',
    'fc4b64',
    '6f36cc',
    'bf65ff',
    'ffb1ff',
    '562d92'
  ].map(rgb);
  if (!press22) {
    let c = document.createElement('canvas');
    c.width = c.height = 64;
    press22 = c;
  }
  const buf = press22.getContext('2d'),
    img = buf.createImageData(64, 64),
    out = new Uint32Array(img.data.buffer),
    a0 = new Uint32Array(4096);
  function rgb(v) {
    let h = parseInt(v.replace('#', ''), 16);
    return (0xff000000 | ((h & 255) << 16) | (h & 65280) | (h >> 16)) >>> 0;
  }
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
  function Pn(col, ...vertices) {
    let [a, b, c, h, e, f] = mat,
      lo = 64,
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
    for (let v = max(0, lo); v < min(64, hi); v++) {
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
        if (hits[z + 1] > 0 && hits[z] < 64)
          a0.fill(col, v * 64 + max(0, hits[z]), v * 64 + min(64, hits[z + 1]));
    }
  }
  function r(col, u, v, w = 1, h = 1) {
    Pn(col, u, v, u + w, v, u + w, v + h, u, v + h);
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
          if (X >= 64 || X + width <= 0) continue;
          for (let q = max(0, Y); q < min(64, Y + width); q++)
            a0.fill(col, q * 64 + max(X, 0), q * 64 + min(X + width, 64));
        }
      }
      old = [xx, yy];
    }
  }
  function star(u, v, col = U) {
    r(col, u - 2, v, 5);
    r(col, u, v - 2, 1, 5);
    r(W, u, v);
  }
  function finish() {
    for (let i = 0; i < 4096; i++) {
      if (a0[i]) {
        out[i] = a0[i];
        continue;
      }
      let j = i % 64;
      if (
        (j && a0[i - 1]) ||
        (j < 63 && a0[i + 1]) ||
        a0[i - 64] ||
        a0[i + 64] ||
        (j && a0[i + 63]) ||
        (j < 63 && a0[i + 65])
      )
        out[i] = K;
    }
    buf.putImageData(img, 0, 0);
    C.drawImage(press22, x, y);
  }
  function hydra() {
    const [ink, shade, hide, scale, jade, mint, belly, cream, venom] = [
      '133041',
      '15504d',
      '1a8161',
      '31b76b',
      '62ec89',
      'b0ffd1',
      '9eaf4b',
      'f3e899',
      'c3ff40'
    ].map(rgb);
    // A segmented tapered belly follows the actual neck spline, even as the head dives.
    function coils(a, b, c, d, thick, tail = false) {
      let points = [];
      for (let j = 0; j <= 10; j++) {
        let q = j / 10,
          s = 1 - q;
        const at = i => s ** 3 * a[i] + 3 * s * s * q * b[i] + 3 * q * q * s * c[i] + q ** 3 * d[i];
        points.push([at(0), at(1), thick - (tail ? thick - 1 : 3) * q]);
      }
      for (let k = 0; k < 4; k++)
        for (let j = 0; j < 10; j++) {
          let [u, v, w] = points[j],
            [a, b] = points[j + 1],
            off = [0, 0, -1, -2][k];
          l([K, shade, hide, scale][k], max(1, round(w + [2, 0, -3, -6][k])), u + off, v, a + off, b);
        }
      for (let j = 1; j < 10; j++) {
        let [u, v, w] = points[j];
        if (!tail) {
          let [a, b] = points[j - 1],
            [c, d] = points[j + 1];
          let angle = Math.atan2(d - b, c - a) + PI / 2;
          at(u, v, angle, () => {
            r(belly, 1, -1.8, w * 0.33, 3);
            r(cream, 2, -1.3, 1.8, 2);
            if (j % 2) {
              r(jade, -w * 0.28, -1, 2, 2);
              r(mint, -w * 0.29, -1);
            } else r(ink, -w * 0.29, -1, 2, 1.5);
          });
        } else if (j % 2) r(jade, u - 2, v - 1, 2);
      }
    }
    let curl = 3 * step + idle,
      bob = abs(step) * 2 + idle;
    coils([35, 48], [58, 59], [59 + curl, 42], [54 + curl, 36 + 3 * step], 12, true);
    Pn(scale, 53 + curl, 39, 50 + curl, 31 + step * 3, 57 + curl, 36 + step * 3, 57 + curl, 41);
    r(jade, 53 + curl, 35 + step * 3, 2, 3);
    Pn(K, 4, 50, 12, 43, 38, 42, 51, 48, 53, 56, 46, 61, 12, 61, 4, 57);
    Pn(shade, 5, 50, 13, 44, 38, 43, 49, 48, 51, 55, 46, 59, 12, 59, 5, 56);
    Pn(hide, 6, 51, 14, 44, 36, 43, 50, 50, 49, 55, 38, 56, 8, 56);
    Pn(scale, 7, 50, 13, 45, 33, 45, 43, 50, 24, 49, 13, 53, 8, 53);
    for (let j = 0; j < 7; j++) {
      let x = 8 + j * 6,
        y = 55 + sin(j + cycle) * 1.5;
      l(shade, 1, x, y, x + 2, y + 2, x + 4, y);
      l(scale, 1, x + 1, y - 1, x + 2, y, x + 4, y - 1);
      r(jade, x + 1, y - 1, 1, 1);
    }
    function jaw(i) {
      let main = !i,
        boost = bite(i * 0.043),
        w = main ? 1 : 0.87;
      let u =
        [29, 11.8, 48][i] +
        (main ? 9 : i === 1 ? 4 : 2) * boost +
        (i ? -1 : 1) * pull +
        step * (main ? 3 : 2) -
        2 * hurt;
      let v =
        [12, 25, 24][i] + bob + (i === 0 ? 2 : sin(cycle + i) * 2) * boost - (i ? 5 : 1) * cast + 2 * hurt;
      u += (i === 2 ? 3 : i === 1 ? 1 : -2) * fall;
      v += (i ? 18 : 23) * fall;
      let root = [29, 19, 37][i],
        bend = [-8, -10, 8][i];
      coils(
        [root, 49],
        [root + bend, 38 + 14 * fall],
        [u - 4 - (main ? 3 : 0), v + 10],
        [u, v + 3],
        main ? 13 : 11
      );
      let tilt = -0.08 + step * 0.09 + idle * 0.03 + 0.31 * boost - 0.15 * cast - 0.21 * hurt + 0.21 * fall;
      let gape = 2 + 5 * cast + 1.6 * pull + 3 * (1 - boost) * boost + 1 * idle - 1.6 * fall;
      at(
        u,
        v,
        tilt,
        () => {
          // Cheek fins, sweeping ivory horns and three overlapping layers of emerald scales.
          Pn(
            K,
            -2,
            6,
            -10,
            9,
            -7,
            4,
            -11,
            1,
            -8,
            -1,
            -11,
            -7,
            -3,
            -4,
            -1,
            -5,
            6,
            -4,
            9,
            -1,
            14,
            0,
            14,
            5,
            7,
            6,
            4,
            9
          );
          Pn(hide, -2, 4, -8, 7, -5, 2, -9, 2, -6, 0, -8, -4, 0, -2);
          l(jade, 1, -7, -2, -4, -1, -7, 1);
          l(scale, 1, -7, 6, -3, 3);
          Pn(G, -6, -2, -11, -8, -4, -6, 0, -4, 3, -2);
          l(cream, 2, -10, -7, -5, -4, 0, -3);
          l(W, 1, -10, -7, -5, -5);
          Pn(shade, -6, 1, -3, -5, 4, -5, 8, 0, 12, 1, 12, 5, 4, 6, -1, 6);
          Pn(scale, -5, 0, -2, -4, 4, -4, 7, 0, 12, 1, 12, 3, 7, 3, 1, 0);
          l(jade, 1, -4, -1, -2, -3, 4, -3, 6, 0, 12, 1);
          r(mint, 3, -3, 2, 1);
          // Lower jaw swings at the hinge instead of translating with the snout.
          at(0, 3, 0.12 + gape * 0.055, () => {
            Pn(K, -1, 0, 11, -1, 14, 1, 12, 6, 2, 6, -2, 4);
            Pn(belly, -1, 2, 12, 2, 11, 5, 2, 5);
            Pn(cream, 0, 2, 12, 2, 10, 4, 3, 4);
            Pn(E, 2, 0, 12, 0, 11, 2, 3, 2);
            r(R, 6, 1, 4, 1);
            if (cast > 0.35 || boost > 0.65) l(venom, 1, 8, 1, 12, 0, 15, 2);
          });
          Pn(K, -1, 4, 3, 2, 7, 2, 13, 2, 14, 4, 9, 5, 3, 4);
          Pn(hide, 5, 1, 12, 0, 13, 3, 9, 3);
          r(jade, 8, 1, 4, 1);
          r(K, 11, 1, 1, 2);
          Pn(W, 4, 4, 7, 4, 5, 8);
          Pn(W, 10, 4, 13, 4, 11, 8);
          if (fall < 0.35 && hurt < 0.65) {
            Pn(K, -4, -2, 4, -1, 5, 2, -1, 3, -4, 1);
            Pn(Y, -3, -1, 3, 0, 2, 2, -1, 2);
            r(R, 1, 0, 1, 2);
            r(W, -2, 0);
          } else l(K, 2, -3, 0, 2, 2);
          if (main) {
            Pn(G, -6, -3, -9, -9, -3, -6, 0, -11, 3, -6, 7, -9, 6, -3);
            Pn(H, -6, -4, -8, -8, -3, -5, 0, -9, 3, -5, 6, -8, 5, -4);
            r(Y, -5, -5, 10, 1);
            r(E, -1, -7, 3, 4);
            r(R, -1, -6, 2, 2);
            r(W, -1, -6);
          }
          if (fall < 0.4) {
            r(venom, 11, 6, 1, 3);
            r(venom, 10, 9, 2, 1);
            r(W, 11, 9);
          }
          if (cast > 0.14) {
            star(10, 6, venom);
            r(mint, 6, 5, 2);
            r(venom, 8, 6, 1, 3);
          }
        },
        w
      );
    }
    jaw(0);
    jaw(2);
    jaw(1);
    // Overlapping loop hides the bases of all three necks.
    at(0, 0.5 * step, 0, () => {
      Pn(K, 4, 50, 12, 52, 22, 53, 35, 52, 46, 49, 53, 44, 55, 49, 49, 57, 38, 61, 23, 61, 10, 60, 5, 57);
      Pn(shade, 6, 52, 17, 54, 30, 54, 42, 52, 53, 46, 52, 52, 45, 57, 30, 60, 14, 59, 7, 56);
      Pn(hide, 8, 53, 22, 54, 35, 53, 43, 51, 52, 47, 49, 53, 39, 56, 30, 58, 14, 58);
      l(scale, 2, 12, 54, 23, 55, 36, 54, 44, 52, 50, 49);
      for (let j = 0; j < 6; j++) {
        let u = 13 + 6 * j,
          v = 56 - (j >= 4 ? (j - 3) * 2 : 0);
        l(shade, 1, u, v, u + 2, v + 2, u + 4, v - 1);
        r(jade, u + 1, v - 1, 2);
      }
    });
    if (cast > 0.1)
      for (let k = 0; k < 7; k++) {
        let u = 8 + k * 7 + sin(k + t * tau) * 3,
          v = 36 - ((k * 11 + t * 25) % 25);
        if (k % 3) r(venom, u, v, 2, 2);
        else star(u, v, venom);
      }
  }
  function titan() {
    const [charcoal, basalt, edge, slate, pale, peak, ultra] = [
      '2e254a',
      '453b67',
      '6f6790',
      '8b87ab',
      'bbb9ce',
      'eee4e1',
      '932bf0'
    ].map(rgb);
    const core = fall > 0.68 ? I : cast > 0.26 ? W : L,
      violet = fall > 0.68 ? charcoal : cast > 0.3 ? L : V;
    let heave = -abs(step) * 2 + idle + hurt * 2 + fall * 18 - cast * 2;
    let twist = 3 * bite() - 2 * pull - 3 * hurt + step * 1.5;
    function crystal(u, v, len, ang) {
      at(u, v, ang, () => {
        Pn(K, -4, 0, -4, -len * 0.6, 0, -len, 4, -len * 0.63, 4, 0);
        Pn(D, -3, 0, -3, -len * 0.59, 0, -len + 1, 3, -len * 0.6, 3, 0);
        Pn(violet, -3, -len * 0.61, 0, -len + 2, 1, -1, -1, -3);
        l(core, 1, -2, -len * 0.57, 0, -len + 2);
      });
    }
    function boot(s) {
      let u = 31 + s * 10 + step * 7 * s + fall * s * 4,
        v = 61 - max(0, s * up) * 7;
      l(K, 12, 30 + s * 7, 39 + heave, u - 1, v - 9);
      l(basalt, 8, 30 + s * 7, 39 + heave, u - 1, v - 9);
      at(u, v, -0.13 * s * up, () => {
        Pn(K, -8, -1, -8, -12, -4, -17, 5, -17, 8, -11, 6, -7, 11, -4, 11, 0, -6, 0);
        Pn(basalt, -7, -2, -7, -11, -3, -16, 4, -16, 7, -11, 5, -6, 9, -4, 9, -2);
        Pn(edge, -6, -10, -4, -15, 4, -15, 5, -11, 1, -8, -6, -9);
        l(pale, 1, -6, -11, -3, -15, 4, -15);
        Pn(slate, -6, -4, -3, -7, 4, -7, 7, -4);
        r(charcoal, -3, -4, 2, 3);
        r(charcoal, 4, -4, 2, 3);
        l(violet, 1, -3, -12, 1, -10, 3, -13);
      });
    }
    function fist(u, v, angle, near) {
      at(
        u,
        v,
        angle,
        () => {
          Pn(K, -10, -4, -6, -11, 4, -11, 10, -7, 11, 6, 6, 11, -6, 11, -10, 6);
          Pn(basalt, -8, -4, -5, -9, 4, -9, 9, -6, 9, 5, 5, 9, -5, 9, -8, 5);
          Pn(slate, -8, -4, -5, -9, 3, -9, 7, -5, 3, -3, -7, -2);
          l(peak, 1, -7, -5, -5, -9, 3, -9);
          for (let n = 0; n < 3; n++) {
            let a = -7 + n * 5,
              b = n === 1 ? -4 : -3;
            r(I, a, b, 5, 11);
            r(edge, a, b, 4, 8);
            r(pale, a, b, 4, 2);
            r(slate, a, b + 2, 3, 2);
            r(basalt, a, b + 6, 3, 2);
            r(I, a, b + 3, 1, 1);
          }
          Pn(K, 4, -8, 10, -5, 10, 2, 6, 4, 3, 1);
          Pn(edge, 5, -6, 9, -4, 9, 1, 6, 1, 5, 0);
          l(pale, 1, 5, -6, 8, -4);
          l(D, 3, -6, -4, -2, -7, 1, -5, 0, -2);
          l(violet, 1, -6, -4, -2, -7, 1, -5, 0, -2);
          r(core, -3, -7, 2, 1);
          if (cast > 0.35) {
            l(violet, 1, -6, 4, -3, 1, 1, 3, 3, 0);
            star(-3, 1, core);
          }
        },
        near ? 1 : 0.86
      );
    }
    function arm(s) {
      let front = s < 0,
        m = front ? bite() : bite(-0.04);
      let x1 = 31 + s * 17 + twist,
        y1 = 24 + heave;
      let u = front ? 13 + 22 * m - 2 * pull : 51 + 2 * m - 5 * pull;
      u += step * 4 * s + (front ? -2 : 1) * fall;
      let v =
        (front ? 38 : 33) +
        idle -
        step * s * 5 +
        5 * m -
        (front ? 16 : 6) * pull -
        cast * (front ? 14 : 19) +
        hurt * 2 +
        fall * (front ? 12 : 18);
      l(K, 15, x1, y1, u - 2, v - 5);
      l(basalt, 12, x1, y1, u - 2, v - 5);
      at(x1, y1, s * 0.14 + step * 0.12, () => {
        crystal(0, -4, 14, 0.32 * s);
        crystal(5 * s, -1, 12, 0.64 * s);
        Pn(K, -12, 3, -10, -6, -5, -11, 5, -10, 10, -4, 9, 6, 1, 10, -8, 8);
        Pn(basalt, -10, 2, -9, -5, -4, -9, 5, -8, 9, -3, 8, 5, 1, 8, -7, 6);
        Pn(edge, -10, 1, -8, -5, -4, -9, 4, -8, 7, -4, 3, 2, -4, 4);
        Pn(slate, -9, -4, -5, -9, 4, -8, 3, -5, -4, -3);
        l(pale, 1, -9, -4, -5, -9, 4, -8);
        l(charcoal, 1, -4, -8, -3, -5, -6, -2, -4, 3);
        l(violet, 1, 1, -5, 4, -2, 2, 1);
        r(core, 2, -4);
      });
      if (front && m > 0.42) {
        l(K, 14, x1, y1 + 4, u - 3, v - 6);
        l(basalt, 11, x1, y1 + 4, u - 3, v - 6);
        l(edge, 5, x1 - 1, y1 + 3, u - 3, v - 8);
        l(slate, 1, x1 - 1, y1 + 1, u - 3, v - 10);
      }
      fist(u, v, step * s * 0.31 + s * cast * 0.34 + (front ? -0.34 : 0.15) * pull + 0.28 * m, front);
    }
    boot(1);
    boot(-1);
    arm(1);
    at(31 + twist, 28 + heave, 0.06 * step + 0.15 * hurt - 0.16 * pull, () => {
      Pn(K, -18, -9, -10, -16, 9, -16, 18, -8, 17, 5, 10, 16, -7, 17, -16, 7);
      Pn(charcoal, -16, -7, -10, -14, 8, -14, 16, -7, 15, 4, 9, 14, -6, 15, -14, 5);
      for (let s of [-1, 1])
        at(
          1,
          0,
          0,
          () => {
            Pn(edge, 1, -4, 9, -11, 15, -7, 14, 1, 9, 6, 7, 12, 0, 14);
            Pn(slate, 1, -4, 9, -11, 14, -8, 13, -5, 5, -1);
            l(pale, 2, 3, -4, 10, -10, 14, -8);
            l(charcoal, 2, 6, -2, 12, -5, 10, 0, 14, 3);
            l(violet, 1, 4, 5, 9, 1, 10, 4, 14, 0);
            l(charcoal, 2, 2, 11, 8, 9, 9, 6);
            l(pale, 1, 3, 12, 8, 10);
          },
          s,
          1
        );
      Pn(K, 1, -8, 10, 1, 2, 13, -6, 3);
      Pn(D, 1, -6, 8, 1, 2, 11, -4, 3);
      Pn(violet, 1, -5, 7, 1, 2, 9, -3, 3);
      Pn(core, 1, -4, 4, 1, 2, 6, -1, 3);
      r(W, 1, -2, 2, 3);
      // Cut stone brow, narrow molten eyes, broken crown and exposed seams.
      at(3, -14 + 5 * fall + 0.6 * idle + hurt * 2, -0.18 * hurt + 0.08 * march(), () => {
        Pn(K, -12, -1, -9, -10, -4, -12, 6, -12, 12, -7, 12, 4, 8, 11, -5, 11, -11, 5);
        Pn(basalt, -10, -1, -8, -9, -4, -11, 5, -11, 10, -6, 10, 3, 7, 9, -4, 9, -10, 4);
        Pn(edge, -9, -1, -8, -9, -4, -11, 4, -11, 10, -6, 10, -3, 1, 0);
        Pn(slate, -8, -6, -5, -10, 4, -11, 7, -8, -3, -6);
        l(peak, 1, -8, -7, -5, -10, 4, -11);
        Pn(K, -7, -4, 1, -1, 10, -4, 10, 2, 3, 5, -6, 2);
        if (hurt < 0.7 && fall < 0.7) {
          l(violet, 2, -5, -1, 0, 1);
          l(violet, 2, 5, 1, 9, -1);
          r(core, -4, -1, 3, 1);
          r(core, 6, 0, 2, 1);
        }
        l(pale, 1, -7, -5, 1, -2, 9, -5);
        Pn(edge, -5, 3, 2, 5, 8, 3, 6, 8, -3, 8);
        l(I, 1, -3, 5, 2, 6, 7, 4);
        l(I, 1, -1, 6, -1, 9);
        l(I, 1, 4, 5, 4, 8);
        l(violet, 1, 1, -10, -1, -7, 2, -5, 3, -8, 1, -10);
        r(core, 1, -8);
      });
    });
    arm(-1);
    if (cast > 0.24)
      for (let k = 0; k < 6; k++) {
        let x = 9 + k * 9 + 3 * sin(cycle + k),
          y = 11 + 4 * cos(cycle + k) - 7 * cast;
        if (k % 2) star(x, y, violet);
        else r(core, x, y, 2, 2);
      }
    function march() {
      return step + bite();
    }
  }
  if (id === 'hydra') hydra();
  else titan();
  finish();
}

// Crowned wyrms, animated with a flexing shoulder, elbow and wing fingers.
let dragonPress22 = null;
function dragon22(x, y, id, pose = 'idle', phase = 0) {
  const ice = id === 'frostwyrm',
    { sin, cos, round, floor, ceil, abs, min, max, PI } = Math,
    time = max(0, min(1, phase)),
    wave = sin(PI * time),
    run = pose === 'run',
    stride = run ? sin(time * 2 * PI) : 0,
    lift = run ? cos(time * 2 * PI) : 0,
    attack = pose === 'attack' ? wave : 0,
    cast = pose === 'cast' ? wave : 0,
    hurt = pose === 'hurt' ? wave : 0,
    fall = pose === 'fall' ? time : 0;
  if (!dragonPress22) {
    let c = document.createElement('canvas');
    c.width = c.height = 64;
    dragonPress22 = c;
  }
  const buf = dragonPress22.getContext('2d'),
    img = buf.createImageData(64, 64),
    out = new Uint32Array(img.data.buffer),
    a0 = new Uint32Array(4096);
  function rgb(v) {
    let h = parseInt(v.replace('#', ''), 16);
    return (0xff000000 | ((h & 255) << 16) | (h & 65280) | (h >> 16)) >>> 0;
  }

  const [K, I, A, B, M, F, H, G, Y, R, W, L, Z, T, Q] = (
    ice
      ? [
          '0b132d',
          '172751',
          '25376e',
          '325ab4',
          '4188e0',
          '74d9ff',
          'c4fcff',
          '648ad5',
          'a2e3ff',
          'defbff',
          'ffffff',
          'afe9ff',
          '5843a5',
          '2953ad',
          '29ffff'
        ]
      : [
          '1b1022',
          '39142e',
          '641735',
          'a3203c',
          'dc2935',
          'ff5528',
          'ff974f',
          'cb622b',
          'ffac35',
          'ffe48b',
          'fffbe0',
          'efb876',
          '911a45',
          'ff571c',
          'ffff64'
        ]
  ).map(rgb);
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
  function Pn(col, ...vertices) {
    let [a, b, c, h, e, f] = mat,
      lo = 64,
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
    for (let v = max(0, lo); v < min(64, hi); v++) {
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
        if (hits[z + 1] > 0 && hits[z] < 64)
          a0.fill(col, v * 64 + max(0, hits[z]), v * 64 + min(64, hits[z + 1]));
    }
  }
  function r(col, u, v, w = 1, h = 1) {
    Pn(col, u, v, u + w, v, u + w, v + h, u, v + h);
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
          if (X >= 64 || X + width <= 0) continue;
          for (let q = max(0, Y); q < min(64, Y + width); q++)
            a0.fill(col, q * 64 + max(X, 0), q * 64 + min(X + width, 64));
        }
      }
      old = [xx, yy];
    }
  }
  function finish() {
    for (let i = 0; i < 4096; i++) {
      if (a0[i]) {
        out[i] = a0[i];
        continue;
      }
      let j = i % 64;
      if (
        (j && a0[i - 1]) ||
        (j < 63 && a0[i + 1]) ||
        a0[i - 64] ||
        a0[i + 64] ||
        (j && a0[i + 63]) ||
        (j < 63 && a0[i + 65])
      )
        out[i] = K;
    }
    buf.putImageData(img, 0, 0);
    C.drawImage(dragonPress22, x, y);
  }
  const cycle = time * PI * 2,
    beat = (1 - cos(cycle)) * 0.5,
    bob = run ? -abs(stride) * 2 : pose === 'idle' ? -beat : 0;
  function prism(u, v, X, Y, w = 3, main = R) {
    let a = X - u,
      b = Y - v,
      h = Math.hypot(a, b) || 1,
      dx = (b * w) / h,
      dy = (-a * w) / h;
    Pn(I, u - dx, v - dy, X, Y, u + dx, v + dy, u - a * 0.12, v - b * 0.12);
    Pn(G, u - dx * 0.74, v - dy * 0.74, X, Y, u + dx * 0.74, v + dy * 0.74, u, v);
    Pn(main, u - dx * 0.68, v - dy * 0.68, X, Y, u, v);
  }
  function flare(u, v, w, col = Q) {
    l(col, 1, u - w, v, u + w, v);
    l(col, 1, u, v - w, u, v + w);
    r(W, u - 1, v - 1, 2, 2);
  }
  function wing(far) {
    let f =
      fall * 0.8 +
      (1 - fall) *
        (run
          ? 0.76 * beat
          : pose === 'idle'
            ? 0.39 * beat
            : cast
              ? 0.28 * (1 - cast)
              : attack
                ? 0.59 * attack
                : 0.4 * hurt);
    let u = far ? 34 : 27,
      v = 35 + bob;
    let jointX = far ? u + 7 : u - 4 - 4 * f,
      jointY = v - 24 + 19 * f + (ice ? 2 : -1);
    let tipX = far ? 47 + 4 * f : 3 + 2 * f,
      tipY = far ? 3 + 18 * f : 4 + 31 * f;
    if (far) {
      Pn(I, u, v, 33, jointY, tipX, tipY, 45, tipY + 9, 50, 24 + f * 10, 44, 32, 39, 35);
      Pn(A, u + 2, v - 1, 35, jointY + 1, tipX - 1, tipY + 2, 43, tipY + 9, 48, 25 + f * 10);
      l(B, 2, 35, 27, 35, jointY + 1, tipX - 1, tipY + 1);
      l(F, 1, 34, 25, 34, jointY, tipX, tipY);
      return;
    }
    let ax = jointX,
      ay = jointY,
      bx = tipX,
      by = tipY;
    let fingers = [
      [bx, by],
      [2, 13 + 25 * f],
      [3, 24 + 21 * f],
      [10, 32 + 16 * f],
      [u - 2, v]
    ];
    Pn(
      K,
      u + 4,
      v + 3,
      ax + 1,
      ay - 1,
      ax - 3,
      ay - 4,
      bx,
      by,
      bx + 2,
      by + 9,
      4,
      26 + 20 * f,
      10,
      31 + 16 * f,
      18,
      31 + 9 * f,
      u - 1,
      v + 4
    );
    for (let n = 3; n >= 0; n--) {
      let [ux, uy] = fingers[n],
        [vx, vy] = fingers[n + 1],
        mx = (ux + vx + ax * 0.47) / 2.47,
        my = (uy + vy + ay * 0.47) / 2.47;
      Pn(I, ax, ay, ux, uy, mx, my, vx, vy);
      Pn(ice ? B : G, ax, ay, ux + 2, uy, mx + 1, my, vx + 1, vy - 1);
      Pn(ice ? F : Y, ax, ay, ux + 3, uy, (mx + ax * 1.1) / 2.1, (my + ay * 1.1) / 2.1, vx + 1, vy - 1);
      if (ice) {
        let ox = (ax * 2 + ux) / 3,
          oy = (ay * 2 + uy) / 3;
        prism(ox, oy, ux, uy, 3, n === 1 ? W : H);
        l(W, 1, ax, ay, ox, oy);
        prism(ox + 2, oy + 3, ux + 3, uy + 3, 2, F);
      } else {
        l(A, 3, ax, ay, ux, uy);
        l(G, 2, ax, ay, ux, uy);
        l(R, 1, ax, ay - 1, ux + 1, uy);
        let b = (ax + ux) / 2,
          c = (ay + uy) / 2;
        Pn(B, ax, ay, b + 1, c, b + 3, c + 3, ax, ay + 3);
      }
    }
    let highX = bx + 9,
      highY = by + 1;
    l(I, 6, u, v, ax, ay, highX, highY);
    l(B, 5, u, v - 1, ax, ay, highX, highY);
    l(M, 4, u - 1, v - 1, ax - 1, ay, highX, highY);
    l(F, 2, u - 2, v - 4, ax - 1, ay, highX, highY - 1);
    l(H, 1, ax + 1, ay + 8, ax - 1, ay - 1, highX, highY - 2);
    prism(highX, highY, bx - 1, by - 2, 4, ice ? W : R);
    prism(ax + 1, ay - 1, ax + 2, ay - 7, 3);
    if (ice) {
      prism(ax - 5, ay - 3, ax - 12, ay - 10, 4);
      prism(ax - 3, ay, ax - 16, ay - 4, 3, W);
      prism(ax, ay - 1, ax - 4, ay - 11, 4, W);
      prism(ax + 2, ay + 3, ax + 6, ay - 6, 3);
    } else {
      l(G, 2, ax - 2, ay, ax, ay - 1, ax + 2, ay + 2);
      l(R, 1, ax - 2, ay, ax, ay - 1);
    }
  }
  function tail() {
    let sway = sin(cycle) * 3,
      ty = 36 + sway + fall * 14,
      hx = 5 + stride * 2;
    l(K, 8, 23, 44, 14, 49, 9, 47);
    l(K, 5, 11, 48, 6, 45, hx, ty + 1);
    l(A, 6, 24, 44, 14, 49, 9, 47);
    l(B, 4, 20, 45, 15, 48, 9, 46, 6, 44, hx, ty);
    l(F, 2, 19, 45, 13, 47, 8, 45, hx, ty);
    if (ice) {
      prism(hx, ty + 2, hx + 4, ty - 9, 3, W);
      prism(hx, ty + 1, hx - 3, ty - 6, 3, H);
      prism(10, 45, 12, 39, 2);
    } else {
      Pn(M, hx, ty + 4, hx - 4, ty - 1, hx - 2, ty - 9, hx + 1, ty - 4, hx + 4, ty - 7, hx + 5, ty - 2);
      Pn(Y, hx, ty + 3, hx - 2, ty, hx - 1, ty - 6, hx + 1, ty - 2, hx + 3, ty - 4, hx + 3, ty);
      r(R, hx, ty - 2, 2, 3);
    }
  }
  function leg(u, v, back = false, front = false) {
    let sign = back ? -1 : 1,
      step = front ? -sign : sign,
      dx = step * stride * 7,
      dy = -max(0, step * lift) * 7 + fall * -3;
    let kneeX = front ? u - 3 + dx * 0.55 : u + 4 + dx * 0.5,
      kneeY = v + 7 + dy * 0.4;
    let ankleX = u + dx + (front ? 1 : -1),
      ankleY = v + 13 + dy;
    l(K, 9, u, v, kneeX, kneeY, ankleX, ankleY - 1);
    l(back ? I : A, 7, u, v, kneeX, kneeY, ankleX, ankleY - 1);
    l(back ? A : M, 4, u + 1, v, kneeX + 1, kneeY - 1, ankleX + 1, ankleY - 2);
    l(back ? B : F, 2, u + 1, v - 1, kneeX + 2, kneeY - 1);
    Pn(K, ankleX - 4, ankleY - 3, ankleX + 5, ankleY - 3, ankleX + 9, ankleY + 2, ankleX - 4, ankleY + 2);
    r(back ? A : B, ankleX - 3, ankleY - 3, 7, 4);
    r(back ? B : F, ankleX - 2, ankleY - 3, 6, 2);
    for (let i = 0; i < 3; i++) {
      let p = ankleX + i * 3;
      Pn(back ? L : R, p, ankleY - 2, p + 2, ankleY - 2, p + 4, ankleY + 1, p, ankleY + 1);
    }
  }
  function neck() {
    Pn(K, 11, 42, 18, 34, 32, 32, 35, 23, 45, 22, 47, 34, 45, 45, 40, 50, 24, 52, 15, 49);
    Pn(A, 13, 43, 18, 35, 33, 33, 35, 24, 44, 24, 46, 35, 41, 46, 34, 50, 21, 49);
    Pn(M, 14, 42, 18, 35, 33, 33, 36, 23, 42, 24, 40, 39, 34, 46, 21, 47);
    Pn(B, 14, 43, 20, 40, 23, 43, 28, 40, 33, 44, 39, 39, 34, 47, 22, 49);
    Pn(F, 13, 42, 17, 37, 22, 36, 32, 33, 36, 29, 33, 37, 24, 39, 18, 38);
    Pn(G, 24, 49, 36, 43, 41, 34, 40, 26, 45, 26, 47, 34, 45, 43, 41, 48, 35, 50);
    Pn(R, 35, 47, 41, 39, 43, 29, 46, 33, 44, 43, 40, 47);
    for (let [u, v] of [
      [43, 31],
      [42, 35],
      [41, 39],
      [39, 43],
      [34, 47]
    ]) {
      l(ice ? B : O, 1, u - 2, v, u + 2, v + 2);
      l(ice ? H : Y, 1, u - 2, v - 1, u + 2, v + 1);
    }
    for (let [u, v] of [
      [24, 42],
      [30, 40],
      [34, 37],
      [29, 45],
      [19, 41]
    ]) {
      l(A, 2, u - 2, v, u, v + 2, u + 2, v);
      r(F, u - 1, v, 2);
    }
    if (ice)
      for (let [u, v] of [
        [16, 36],
        [23, 39],
        [28, 37],
        [31, 33],
        [33, 29]
      ])
        prism(u, v, u - 5, v - 7, 3);
  }
  const O = rgb('9e3f26');
  function head() {
    let open = cast * 0.57 + attack * 0.43 + hurt * 0.27 + 0.06 * beat;
    if (ice) {
      for (let [u, v, h, j] of [
        [-5, -3, -16, -15],
        [-1, -5, -7, -18],
        [4, -6, 5, -17],
        [-7, -1, -17, -5],
        [-6, 1, -17, 1],
        [-5, 4, -15, 8]
      ])
        prism(u, v, h, j, 4, W);
      prism(-4, 7, -10, 14, 3);
      prism(-1, 5, -7, 15, 3, H);
    } else {
      Pn(K, -6, -2, -12, -6, -15, -15, -10, -11, -4, -10, 0, -6, 2, -1);
      Pn(G, -6, -4, -12, -7, -14, -14, -10, -10, -4, -9, 0, -3);
      Pn(Y, -8, -6, -12, -8, -14, -14, -10, -10, -5, -9, -2, -5);
      l(R, 1, -13, -13, -11, -10, -6, -9, -3, -6);
      prism(1, -6, -4, -14, 3);
      prism(5, -5, 4, -12, 3);
      Pn(K, -4, 1, -11, 0, -17, -5, -13, 3, -15, 5, -9, 6, -13, 12, -2, 7);
      Pn(T, -5, 1, -10, 1, -15, -3, -11, 4, -14, 5, -6, 5, -11, 10, -3, 7);
      l(Y, 2, -5, 3, -10, 2, -14, -2);
      l(G, 2, -3, 4, -10, 9);
    }
    at(0, 4, open, () => {
      Pn(K, -5, -2, 15, -1, 18, 3, 14, 7, 2, 7, -4, 4);
      Pn(A, -3, -1, 14, 0, 16, 3, 12, 5, 0, 5);
      Pn(T, -2, -1, 13, 0, 15, 3, 3, 3);
      Pn(L, -3, 3, 6, 5, 15, 4, 13, 6, 2, 6);
      r(R, 6, 4, 8);
      r(W, 12, 4, 3);
      r(I, 3, 1, 13, 3);
      for (let i of [4, 11]) Pn(W, i, 4, i + 1, 1, i + 2, 4);
      if (ice) {
        prism(3, 5, 0, 12, 3, W);
        prism(8, 5, 7, 10, 2);
      }
    });
    Pn(
      K,
      -10,
      2,
      -8,
      -6,
      -4,
      -9,
      5,
      -10,
      10,
      -6,
      11,
      -2,
      18,
      -1,
      20,
      1,
      19,
      6,
      8,
      7,
      2,
      5,
      -4,
      9,
      -10,
      9,
      -7,
      5
    );
    Pn(B, -8, 2, -7, -6, -3, -8, 5, -9, 9, -5, 10, 0, 17, 0, 19, 2, 18, 5, 7, 5, 2, 4, -4, 8, -9, 8, -5, 4);
    Pn(M, -8, -1, -5, -7, 5, -9, 8, -5, 10, 1, 17, 0, 18, 2, 17, 4, 8, 4, 5, 2, 1, 3, -5, 6);
    Pn(F, -7, -2, -4, -7, 4, -8, 8, -5, 8, -3, 5, -4, -2, -2, -4, 3);
    Pn(H, -6, -3, -4, -7, 3, -8, 6, -6, 1, -7, -4, -4);
    Pn(A, -6, 1, 0, 2, 3, 5, -7, 9, -3, 5);
    Pn(F, -7, 1, 0, 2, 1, 4, -5, 5, -2, 3);
    Pn(K, -5, -6, 6, -3, 10, -5, 8, 1, 3, 3, -1, 2);
    if (hurt + fall > 0.5) l(I, 2, -1, -1, 5, 1, 8, -2);
    else {
      Pn(ice ? Q : Y, -2, -3, 7, -1, 7, 1, 2, 2);
      r(W, 1, -2, 3, 2);
      r(K, 4, -1, 1, 3);
      r(Q, 6, 0);
    }
    l(H, 2, -4, -5, 3, -3, 7, -4);
    l(W, 1, -3, -6, 2, -4);
    Pn(F, 7, 1, 11, 0, 17, -1, 19, 1, 18, 3, 12, 2, 8, 3);
    r(ice ? W : H, 12, 0, 5);
    r(K, 15, 1, 2, 2);
    r(B, 10, 2, 3, 1);
    l(ice ? H : Y, 1, 3, 4, 10, 5, 18, 4);
    Pn(W, 6, 5, 10, 5, 8, 10);
    Pn(W, 14, 5, 17, 5, 16, 9);
    if (ice) {
      l(W, 2, -10, -6, -4, -6, 1, -3);
      prism(-5, 5, -12, 16, 4, W);
      prism(-1, 5, -4, 17, 4, H);
      l(H, 2, -6, -1, -11, 5);
      prism(10, -1, 13, -7, 2, W);
    } else {
      r(Y, -5, 2, 2);
      r(H, -7, 2);
      r(Y, 5, -6, 2);
      prism(7, -4, 10, -10, 2);
    }
  }
  const dip = fall * fall;
  at(
    31,
    35 + 13 * dip,
    -0.25 * fall,
    () =>
      at(-31, -35, 0, () => {
        wing(true);
        tail();
        leg(25, 41, true);
        leg(44, 40, true, true);
        at(0, bob, 0, neck);
        leg(18, 46);
        leg(37, 46, false, true);
        wing(false);
        let u = 41 + attack * 2 - 3 * hurt - 2 * cast - 3 * fall,
          v = 22 + bob + attack * 3 - 3 * cast + hurt * 2 + 10 * fall;
        at(u, v, 0.13 * attack - 0.22 * cast - 0.22 * hurt + 0.38 * fall + 0.03 * beat, head);
        if (ice && pose === 'idle') {
          flare(13, 20 + round(beat * 4), 1 + round(beat));
          flare(36, 12, 2 - round(beat));
        }
      }),
    1 - 0.08 * fall,
    1 - 0.48 * fall
  );
  finish();
}

function character(x, y, id, pose = 'idle', phase = 0) {
  if (id === 'griffin' || id === 'phoenix' || id === 'lunaris') return allies22(x, y, id, pose, phase);
  if (id === 'titan' || id === 'hydra') return beasts22(x, y, id, pose, phase);
  if (id === 'emberwyrm' || id === 'frostwyrm') return dragon22(x, y, id, pose, phase);
  const d = jobs[id],
    t = d.pic,
    [shade, m] = insignia[id].split(' '),
    rank = d.tier;
  const model = (...q) => q.includes(t),
    one = (...q) => q.includes(id),
    mark = (...q) => q.includes(m);
  const axes = one('militia', 'axeman', 'raiderFoot', 'bloodaxe', 'wolfguard'),
    mounted = model('horse'),
    skull = model('dead'),
    ether = model('spirit', 'shade'),
    saint = model('prelate') || m === 'mitre',
    caster = saint || model('mage', 'warlock'),
    hunter = model('bow', 'hunter', 'woods'),
    poor = model('peasant', 'bandit'),
    lord = model('lord'),
    steel = !(caster || skull || ether || hunter || poor),
    big = mark('tower') || one('wall', 'bastion', 'giant', 'boneking');
  const { sin, cos, round, floor, ceil, abs, min, max, PI } = Math,
    time = max(0, min(1, phase)),
    wave = sin(PI * time),
    run = pose === 'run',
    stride = run ? sin(time * 2 * PI) : 0,
    lift = run ? cos(time * 2 * PI) : 0,
    attack = pose === 'attack' ? wave : 0,
    cast = pose === 'cast' || (caster && pose === 'attack') ? wave : 0,
    hurt = pose === 'hurt' ? wave : 0,
    fall = pose === 'fall' ? time : 0;
  const wind = run ? 1 : 0,
    cld = run ? abs(stride) : 0;
  if (!press21) {
    let c = document.createElement('canvas');
    c.width = c.height = 64;
    press21 = c;
  }
  const buf = press21.getContext('2d'),
    img = buf.createImageData(64, 64),
    out = new Uint32Array(img.data.buffer),
    a0 = new Uint32Array(4096);
  function rgb(v) {
    let h = parseInt(v.replace('#', ''), 16);
    return (0xff000000 | ((h & 255) << 16) | (h & 65280) | (h >> 16)) >>> 0;
  }
  const [A, B, F] = heraldry[shade].map(rgb),
    [K, I, T, S, L, W, E, G, Y, R, N, O, H, J, V, P, U, Q, D] = [
      '111325',
      '25213e',
      '42486b',
      '7086ab',
      'bdd8eb',
      'fffdf0',
      '703938',
      'c6793a',
      'ffd16a',
      'fff4b1',
      '382035',
      '774132',
      'ba6341',
      'ffac70',
      'ffdd9b',
      'fff2cb',
      'c8faff',
      '65fff2',
      '25638a'
    ].map(rgb);
  let face = skull ? P : J,
    glow = ether && (shade === 'iron' || shade === 'blue') ? Q : F;
  let mat = [1, 0, 0, 1, 0, 0],
    slash = !caster && !hunter && time >= 0.33 ? attack : 0;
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
  function Pn(col, ...vertices) {
    let [a, b, c, h, e, f] = mat,
      lo = 64,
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
    for (let v = max(0, lo); v < min(64, hi); v++) {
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
        if (hits[z + 1] > 0 && hits[z] < 64)
          a0.fill(col, v * 64 + max(0, hits[z]), v * 64 + min(64, hits[z + 1]));
    }
  }
  function r(col, u, v, w = 1, h = 1) {
    Pn(col, u, v, u + w, v, u + w, v + h, u, v + h);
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
          if (X >= 64 || X + width <= 0) continue;
          for (let q = max(0, Y); q < min(64, Y + width); q++)
            a0.fill(col, q * 64 + max(X, 0), q * 64 + min(X + width, 64));
        }
      }
      old = [xx, yy];
    }
  }
  function gem(u, v, col = F, s = 3) {
    Pn(K, u, v - s - 1, u + s + 1, v, u, v + s + 1, u - s - 1, v);
    Pn(col, u, v - s, u + s, v, u, v + s, u - s, v);
    r(W, u - 1, v - 1, 2);
  }
  function star(u, v, col = U) {
    r(col, u - 2, v, 5);
    r(col, u, v - 2, 1, 5);
    r(W, u, v);
  }
  function finish() {
    for (let i = 0; i < 4096; i++) {
      if (a0[i]) {
        out[i] = a0[i];
        continue;
      }
      let j = i % 64;
      if (
        (j && a0[i - 1]) ||
        (j < 63 && a0[i + 1]) ||
        a0[i - 64] ||
        a0[i + 64] ||
        (j && a0[i + 63]) ||
        (j < 63 && a0[i + 65])
      )
        out[i] = K;
    }
    buf.putImageData(img, 0, 0);
    C.drawImage(press21, x, y);
  }
  function horns(u, v) {
    for (let k of [-1, 1])
      at(
        u,
        v,
        0,
        () => {
          Pn(O, 8, -2, 16, -4, 20, -7, 22, -14, 22, -4, 18, 1, 10, 5);
          Pn(Y, 10, -2, 17, -4, 21, -11, 20, -4, 16, 0, 12, 2);
          l(R, 2, 12, -2, 18, -5, 21, -11);
          l(G, 2, 16, -4, 18, -1);
          l(K, 2, 10, -2, 13, 4);
        },
        k,
        1
      );
  }
  function wings(u, v, wide = false) {
    for (let k of [-1, 1])
      at(
        u,
        v,
        0,
        () => {
          Pn(T, 7, -4, 14, -10, 23, -14, 20, -6, 16, -3, 20, -4, 17, 1, 11, 5, 7, 4);
          Pn(L, 8, -5, 14, -10, 23, -14, 19, -7, 13, -2, 19, -4, 16, 0, 10, 2);
          l(W, 2, 9, -4, 15, -9, 22, -13);
          l(W, 1, 12, -2, 17, -6);
          l(W, 1, 12, 1, 17, -2);
          r(G, 8, 0, 4, 4);
          r(Y, 8, 0, 4, 2);
        },
        k * (wide ? 1.12 : 1),
        1
      );
  }
  function crown(u, v) {
    at(u, v, 0, () => {
      Pn(N, -13, -10, -6, -5, 0, -13, 6, -5, 13, -10, 11, 2, 0, 4, -12, 2);
      Pn(G, -13, -10, -6, -4, 0, -13, 6, -4, 13, -10, 10, 0, 0, 2, -11, 0);
      Pn(Y, -12, -9, -6, -3, 0, -12, 6, -3, 12, -9, 9, -3, 5, -1, 0, -3, -9, -1);
      l(R, 1, -11, -8, -7, -4, -1, -11);
      l(R, 2, -10, -1, 0, 0, 9, -1);
      gem(0, -4, lord ? rgb('f44442') : B, 3);
      r(W, -12, -11, 2, 2);
      r(W, 11, -11, 2, 2);
    });
  }
  function halo(u, v) {
    function loop(col, w) {
      l(
        col,
        w,
        u - 19,
        v,
        u - 15,
        v - 7,
        u - 8,
        v - 10,
        u + 6,
        v - 10,
        u + 15,
        v - 7,
        u + 19,
        v,
        u + 18,
        v + 9,
        u + 14,
        v + 13,
        u - 15,
        v + 13,
        u - 19,
        v + 9,
        u - 19,
        v
      );
    }
    loop(ether ? B : G, 4);
    loop(ether ? glow : R, 2);
    star(u - 15, v - 7);
    star(u + 18, v + 1);
  }
  function plume(u, v, red = false) {
    at(u, v, run ? -0.18 * stride : 0, () => {
      Pn(A, 0, 2, -7, -2, -18, -2, -22, 2, -24, 8, -25, 0, -23, -5, -17, -9, -5, -9, 1, -6, 4, 0);
      Pn(B, -3, -1, -9, -4, -18, -4, -24, 2, -22, -5, -17, -8, -5, -9, 0, -5, 2, -1);
      Pn(F, -22, -3, -16, -8, -6, -9, -1, -6, -13, -6);
      r(W, -14, -8, 6);
      r(F, -22, -1, 3, 2);
      r(A, -16, -6, 1, 2);
      r(K, -5, 0, 9, 3);
      r(G, -4, 0, 7, 2);
      r(R, -3, 0, 3);
    });
  }
  function feather(u, v) {
    at(u, v, (run ? -0.17 : 0) + stride * 0.14, () => {
      let red = one('woods', 'rWoods', 'gunner');
      Pn(red ? E : A, 0, 1, -6, 0, -15, -9, -18, -17, -9, -14, -5, -10, -6, -7, -3, -8);
      Pn(red ? rgb('ff6247') : B, -2, -1, -9, -6, -14, -10, -17, -17, -10, -14, -6, -10, -8, -9);
      l(red ? J : F, 2, -16, -16, -11, -12, -4, -3);
      l(R, 1, -11, -11, -1, 0);
    });
  }
  function cloth() {
    let hem = wind * 3 + round(2 * stride),
      u = wind ? 2 : 6;
    Pn(K, 18, 29, 39, 32, 49, 54, 30, 55, 18, 60, u, 59, 9, 54, 3, 55, 13, 43);
    Pn(A, 20, 29, 38, 33, 46, 53, 31, 51, 17, 58, u + 1, 58, 11, 51, 5, 53, 17, 37);
    Pn(B, 20, 32, 14, 47, 7, 52, 14, 49, 19, 43, 16, 53, 11, 56, 19, 54, 26, 45, 33, 51, 40, 52, 38, 39);
    l(F, 2, 19, 36, 14, 45, 9, 50);
    l(rank > 1 ? Y : F, 1, 10, 56, 17, 55, 25, 49);
  }
  function shoe(u, v, dir) {
    at(u, v, dir, () => {
      Pn(K, -6, -6, 4, -6, 5, -3, 9, -1, 9, 3, -6, 3);
      Pn(O, -4, -6, 3, -6, 4, -2, 7, -1, 7, 1, -4, 1);
      r(H, -4, -2, 6, 2);
      r(J, -4, -2, 3);
      r(H, 4, 0, 3);
      if (steel) {
        r(S, -5, -5, 9, 3);
        r(L, -5, -5, 6);
        r(W, -5, -5, 2);
      }
    });
  }
  function legs() {
    for (let k of [1, -1]) {
      let u = 28 + k * 7 + (run ? k * 10 * stride : 0),
        v = 57 - (run ? max(0, k * lift) * 7 : 0) - fall * 5;
      let knee = 28 + k * 6 + (run ? stride * k * 4 + max(0, k * lift) * 7 : 0);
      l(K, 11, 28 + k * 5, 44, knee, 50, u, v - 2);
      l(skull ? S : T, 7, 28 + k * 5, 44, knee, 50, u, v - 2);
      l(skull ? W : steel ? L : B, 3, knee - 2, 47, knee - 2, 50, u - 2, v - 3);
      shoe(u, v, k * stride * 0.46);
    }
  }
  function chest() {
    Pn(K, 17, 31, 40, 30, 44, 40, 39, 44, 42, 51, 30, 51, 28, 47, 25, 51, 14, 51, 19, 42, 14, 39);
    Pn(steel ? T : A, 19, 31, 39, 31, 41, 38, 36, 46, 40, 49, 31, 49, 29, 46, 24, 49, 17, 49, 21, 40);
    Pn(steel ? S : B, 20, 32, 34, 32, 37, 39, 30, 44, 19, 39);
    r(steel ? L : F, 20, 37, 13, 2);
    if (skull) {
      r(I, 21, 34, 15, 10);
      for (let z of [35, 38, 41]) r(P, 22, z, 13, 1);
      r(L, 28, 33, 2, 10);
    }
    if (hunter || poor) {
      l(N, 5, 35, 32, 22, 44);
      l(H, 3, 35, 32, 22, 44);
      l(J, 1, 35, 31, 21, 43);
    }
    r(K, 17, 43, 23, 5);
    r(O, 18, 44, 21, 3);
    r(H, 20, 44, 17);
    r(G, 27, 43, 7, 5);
    r(Y, 27, 43, 7, 2);
    r(N, 29, 45, 3, 2);
    r(R, 28, 43, 3);
    if (caster) {
      Pn(K, 18, 33, 39, 33, 45, 57, 38, 60, 13, 60, 10, 57);
      Pn(A, 18, 34, 38, 34, 43, 56, 36, 58, 13, 58, 12, 56);
      Pn(B, 20, 34, 33, 36, 30, 55, 15, 56);
      Pn(F, 20, 39, 22, 44, 17, 54, 15, 54);
      Pn(L, 26, 36, 34, 36, 39, 57, 23, 57);
      Pn(W, 26, 36, 32, 37, 32, 56, 24, 56);
      l(Y, 2, 14, 56, 26, 57, 40, 56);
      l(G, 2, 25, 37, 23, 52);
      l(G, 2, 35, 37, 38, 52);
      if (saint) {
        l(G, 2, 30, 42, 30, 53);
        r(Y, 26, 46, 9, 2);
      }
    }
    for (let k of [-1, 1]) {
      at(
        k === 1 ? 39 : 16,
        35,
        0,
        () => {
          Pn(K, -5, -2, 0, -5, 6, -3, 8, 3, 1, 6, -5, 4);
          Pn(steel ? S : A, -4, -2, 1, -4, 5, -2, 6, 2, 0, 4, -4, 3);
          Pn(steel ? L : B, -3, -2, 1, -4, 5, -2, 6, 1, -3, 0);
          r(steel ? W : F, -1, -3, 5, 2);
          l(rank > 1 ? Y : steel ? L : F, 1, -3, 3, 0, 4, 6, 2);
        },
        k,
        1
      );
    }
    if (rank || caster) gem(30, 36, saint ? Q : F, 3);
  }
  function helmet() {
    let dark = lord || one('blade', 'rKnight', 'wolf', 'raider'),
      v = dark ? T : S,
      h = dark ? S : L,
      w = dark ? L : W;
    let col = one('guard', 'merc', 'spear') ? L : Y;
    if (one('hero', 'lord', 'knight') || mark('plume', 'feather')) plume(28, 12);
    Pn(K, 14, 28, 14, 18, 18, 13, 23, 11, 34, 11, 40, 15, 43, 20, 43, 29, 39, 33, 30, 36, 19, 33);
    Pn(T, 16, 28, 16, 18, 23, 12, 34, 12, 40, 17, 41, 28, 34, 33, 23, 33);
    Pn(v, 16, 20, 18, 16, 24, 12, 34, 12, 38, 16, 39, 29, 36, 32, 28, 34, 17, 30);
    Pn(h, 17, 22, 18, 17, 23, 13, 32, 12, 36, 16, 38, 22, 33, 22, 32, 33, 25, 32, 18, 29);
    Pn(w, 18, 20, 20, 16, 25, 13, 28, 13, 24, 17, 23, 20);
    r(w, 17, 22, 3, 7);
    r(h, 37, 17, 2, 4);
    r(w, 27, 26, 2, 6);
    r(w, 23, 27, 2, 2);
    l(K, 5, 21, 24, 30, 25, 41, 23);
    r(I, 25, 24, 5, 2);
    r(lord ? rgb('ff4b3b') : F, 26, 24, 4);
    r(lord ? rgb('ff4b3b') : F, 36, 24, 4);
    l(G, 4, 30, 13, 32, 20, 32, 31);
    l(col, 2, 29, 13, 31, 20, 31, 32);
    r(R, 29, 13, 1, 6);
    l(G, 3, 15, 21, 31, 21, 42, 20);
    l(col, 2, 15, 20, 31, 20, 41, 19);
    r(R, 18, 19, 7);
    for (let u of [22, 26, 36, 39]) {
      r(I, u, 27, u < 30 ? 2 : 1, 4);
      r(h, u + 1, 27, 1, 3);
    }
    if (mark('mask')) {
      l(B, 3, 16, 29, 28, 32, 42, 28);
      l(F, 1, 20, 29, 28, 31, 37, 29);
    }
    if (lord || m === 'crown') crown(29, 17);
    if (m === 'horn' || lord) horns(28, 17);
    if (m === 'wing') wings(28, 18);
    if (m === 'tower') {
      r(A, 16, 17, 26, 3);
      r(B, 16, 17, 21, 2);
      gem(30, 18, F, 3);
    }
    if (mark('scarf')) {
      l(B, 5, 16, 29, 28, 32, 40, 30);
      l(F, 1, 18, 28, 29, 31, 40, 29);
    }
    if (one('guard', 'spear', 'merc', 'rider')) {
      l(K, 2, 13, 20, 44, 20);
      l(L, 2, 13, 19, 44, 19);
      r(W, 16, 18, 9);
    }
    if (one('capt')) {
      r(A, 16, 19, 25, 3);
      r(F, 16, 19, 23);
      gem(31, 20, Y, 3);
    }
    if (one('oath', 'king', 'lord')) gem(31, 20, B, 3);
    if (id === 'oak') {
      wings(28, 18);
      gem(30, 18, Y, 3);
    }
  }
  function hood() {
    Pn(K, 12, 31, 15, 18, 19, 13, 27, 10, 37, 11, 43, 19, 44, 31, 39, 36, 22, 36);
    Pn(A, 14, 30, 17, 18, 23, 13, 30, 11, 36, 12, 41, 19, 42, 30, 36, 34, 24, 34);
    Pn(B, 15, 29, 17, 19, 23, 13, 31, 11, 36, 12, 40, 18, 32, 16, 24, 20, 19, 28, 18, 31);
    Pn(F, 17, 24, 18, 18, 25, 12, 33, 11, 36, 14, 30, 13, 22, 18);
    r(W, 24, 13, 4);
    r(F, 17, 25, 2, 3);
    Pn(K, 21, 24, 27, 19, 35, 17, 41, 20, 41, 30, 36, 34, 26, 33, 21, 30);
  }
  function skullHead() {
    if (mark('cap', 'rags', 'fumes')) hood();
    Pn(K, 15, 23, 15, 16, 23, 11, 34, 11, 41, 16, 42, 26, 37, 30, 36, 35, 23, 35, 22, 30, 17, 29);
    Pn(S, 17, 23, 17, 17, 24, 12, 34, 12, 40, 17, 40, 25, 35, 29, 34, 33, 25, 33, 24, 28, 19, 27);
    Pn(P, 17, 22, 19, 16, 24, 12, 34, 12, 39, 18, 38, 26, 33, 29, 23, 28, 19, 25);
    Pn(W, 19, 17, 25, 13, 34, 13, 35, 15, 27, 15, 21, 19);
    l(T, 1, 26, 12, 26, 15, 29, 17, 27, 20);
    for (let u of [21, 33]) {
      r(I, u, 20, 7, 6);
      r(K, u + 1, 21, 5, 5);
      r(B, u + 2, 22, 4, 3);
      r(F, u + 3, 22, 2, 2);
      r(W, u + 3, 22);
    }
    r(K, 30, 25, 2, 4);
    r(K, 29, 27, 4, 2);
    r(I, 24, 29, 12, 4);
    for (let z = 25; z <= 35; z += 3) r(W, z, 29, 2, 3);
    if (mark('fangs')) for (let z of [25, 33]) r(W, z, 30, 2, 5);
    if (m === 'crown') crown(28, 15);
    if (m === 'cap') {
      r(K, 14, 16, 30, 3);
      r(B, 14, 16, 29, 2);
      r(F, 16, 15, 11);
      Pn(A, 17, 15, 22, 9, 34, 9, 40, 16);
      r(B, 21, 11, 13, 3);
    }
    if (m === 'fumes')
      for (let [u, v] of [
        [14, 9],
        [18, 4],
        [33, 7],
        [42, 10]
      ]) {
        r(A, u, v, 5, 5);
        r(F, u + 1, v, 3, 3);
      }
  }
  function faceHead() {
    if (mark('halo', 'moon')) halo(28, 13);
    hood();
    let hair = one('ranger', 'falconer', 'militia', 'peasant', 'fang', 'hunterking') ? H : caster ? L : O;
    Pn(H, 23, 23, 32, 17, 39, 20, 41, 28, 36, 32, 28, 32, 23, 28);
    Pn(J, 24, 22, 31, 18, 37, 19, 39, 23, 39, 28, 36, 31, 29, 31, 24, 27);
    r(V, 26, 21, 11, 6);
    r(P, 30, 24, 3, 3);
    r(J, 30, 27, 4);
    Pn(hair, 21, 24, 26, 19, 35, 17, 39, 19, 33, 19, 27, 22, 25, 28, 22, 29);
    r(H, 22, 25, 2, 5);
    r(J, 22, 25, 2, 3);
    if (m === 'mask') {
      r(I, 23, 22, 18, 5);
      r(A, 19, 22, 6, 3);
    }
    for (let u of [27, 36]) {
      let pupil = m === 'mask' ? F : K;
      l(caster ? S : N, 2, u - 1, u === 27 ? 21 : 22, u + 3, u === 27 ? 22 : 21);
      r(pupil, u, 23, 3, hurt + fall > 0.5 ? 1 : 4);
      if (hurt + fall < 0.5) r(W, u, 23);
    }
    r(H, 31, 29, 5);
    r(N, 33, 29, 2);
    if (caster || one('peasant', 'gunner', 'militia', 'hunterking', 'ranger', 'rWoods', 'falconer')) {
      let beard = caster ? W : hair;
      Pn(caster ? S : N, 23, 26, 30, 29, 33, 27, 40, 29, 39, 34, 33, 40, 27, 37, 23, 33);
      Pn(beard, 24, 26, 29, 29, 33, 27, 39, 29, 37, 33, 33, 38, 30, 34, 29, 36, 25, 32);
      l(caster ? L : J, 1, 26, 30, 29, 32, 32, 33);
      r(O, 31, 30, 4);
      r(beard, 28, 28, 4, 2);
    }
    if (mark('mask', 'scarf', 'fangs') || model('bandit')) {
      Pn(A, 21, 27, 32, 28, 41, 27, 39, 33, 31, 36, 22, 33);
      l(B, 3, 22, 28, 32, 30, 41, 28);
      l(F, 1, 24, 28, 33, 29, 40, 28);
      if (m === 'fangs') for (let u of [27, 37]) r(W, u, 29, 2, 4);
    }
    if (model('woods') || m === 'feather') feather(20, 21);
    if (one('woods', 'rWoods', 'hunterking')) {
      r(A, 16, 17, 22, 3);
      r(B, 17, 17, 18, 2);
      gem(20, 18, Y, 2);
    }
    if (m === 'wing') wings(27, 18);
    if (m === 'horn') horns(27, 19);
    if (m === 'leaves') {
      for (let z = 0; z < 3; z++)
        at(19 + z * 2, 15 + z * 2, z * 0.55, () => {
          Pn(B, -2, 0, -9, -8, -9, -12, -4, -10, 0, -5, 1, 1);
          l(F, 2, -8, -10, -1, -2);
        });
    }
    if (saint || m === 'cross') {
      Pn(K, 15, 19, 17, 9, 28, 1, 41, 9, 43, 19);
      Pn(L, 17, 17, 18, 10, 28, 3, 40, 10, 41, 17);
      Pn(W, 18, 16, 19, 10, 28, 3, 35, 10, 37, 16);
      l(G, 4, 29, 6, 29, 17);
      l(Y, 2, 28, 5, 28, 17);
      r(G, 23, 10, 13, 3);
      r(Y, 23, 10, 12, 2);
      l(G, 3, 15, 18, 42, 18);
      l(Y, 2, 16, 17, 42, 17);
      r(R, 17, 16, 9);
      gem(29, 17, B, 3);
    } else if (one('mage', 'warlock', 'student', 'hex', 'oracle')) {
      Pn(K, 8, 21, 18, 14, 25, 3, 40, 3, 32, 9, 41, 15, 47, 19, 34, 18, 21, 21);
      Pn(A, 10, 20, 19, 14, 25, 4, 38, 4, 31, 9, 40, 16, 32, 16, 22, 19);
      Pn(B, 12, 19, 19, 14, 26, 4, 35, 4, 29, 8, 30, 13, 24, 15);
      l(F, 2, 18, 16, 26, 5, 32, 5);
      l(Y, 2, 18, 15, 35, 13);
      gem(28, 14, F, 3);
      l(B, 2, 10, 20, 27, 17, 45, 17);
      l(F, 1, 13, 19, 26, 16);
    } else if (m === 'cap' || one('peasant', 'gunner')) {
      let col = id === 'peasant' ? Y : B;
      Pn(K, 9, 17, 19, 13, 22, 6, 36, 6, 40, 13, 47, 17, 46, 19, 12, 20);
      Pn(col, 11, 17, 21, 13, 23, 7, 35, 7, 39, 14, 45, 17, 23, 19);
      r(id === 'peasant' ? R : F, 23, 8, 10, 2);
      r(N, 20, 13, 20, 3);
      r(H, 20, 13, 19);
      r(id === 'peasant' ? R : F, 12, 17, 27);
    }
  }
  function axe() {
    r(K, -3, -23, 6, 33);
    r(O, -2, -22, 4, 31);
    r(J, -2, -21, 1, 29);
    for (let i = 1; i <= 3; i++) r(Y, -2, 7 - i * 4, 4, 1);
    Pn(K, -5, -22, 4, -21, 10, -26, 13, -21, 13, -12, 9, -7, 4, -13, -5, -14);
    Pn(L, -4, -21, 4, -20, 10, -24, 12, -20, 12, -13, 9, -9, 4, -14, -4, -15);
    Pn(T, -4, -19, 5, -18, 9, -22, 10, -16, 8, -12, 4, -14, -4, -15);
    l(W, 2, 10, -23, 12, -18, 11, -13, 9, -10);
    r(G, -2, -22, 5, 9);
    gem(0, -18, rank > 2 ? F : Y, 3);
    r(K, -5, -4, 10, 9);
    r(H, -4, -3, 8, 7);
    r(J, -4, -3, 7, 3);
  }
  function twinAxes() {
    const fur = id === 'wolfguard' ? L : O;
    for (const side of [-1, 1]) {
      const x = 30 + side * (17 + stride),
        y = 43 + side * 2 * stride - 4 * attack;
      l(K, 11, 30 + side * 10, 34, x, y);
      l(J, 8, 30 + side * 10, 34, x, y);
      l(H, 3, 30 + side * 10, 36, x, y + 2);
      at(
        30 + side * 10,
        32,
        0,
        () => {
          Pn(fur, -6, -3, 4, -5, 12, 4, 8, 3, 9, 8, 3, 5, 1, 9, -5, 3);
          l(id === 'wolfguard' ? W : Y, 2, -4, -2, 3, -4, 9, 1);
        },
        side,
        1
      );
      const swing = side > 0 ? (time < 0.33 ? -0.65 * attack : 0.45 * slash) : 0.93 * slash;
      at(x, y, -side * 0.1 + stride * 0.14 + swing, axe, side, 1);
    }
    const hair = rgb(id === 'wolfguard' ? 'b3c9df' : 'b63616');
    Pn(hair, 18, 16, 12, 8, 23, 10, 19, 3, 30, 7, 35, 2, 39, 12, 32, 11, 26, 16);
    l(id === 'wolfguard' ? W : J, 2, 22, 6, 30, 9, 35, 5);
    Pn(hair, 21, 24, 28, 27, 38, 25, 36, 32, 32, 30, 30, 36, 23, 32);
    r(Y, 28, 31, 5, 2);
  }
  function shield() {
    if (big && !skull) {
      r(K, -10, -14, 21, 29);
      r(G, -9, -13, 19, 27);
      r(B, -8, -11, 17, 23);
      r(A, 1, -11, 8, 23);
      r(Y, -1, -12, 3, 25);
      r(Y, -9, -2, 19, 4);
      gem(0, 0, L, 6);
      gem(0, 0, F, 4);
      for (const x of [-7, 6]) for (const y of [-10, 9]) r(W, x, y, 2, 2);
      return;
    }
    if (one('shield', 'capt', 'veteran', 'oath')) {
      for (const [color, width] of [
        [K, 22],
        [Y, 19],
        [A, 16],
        [B, 13],
        [G, 8],
        [W, 4]
      ])
        l(color, width, 0, -1, 0, 1);
      for (let j = 0; j < 8; j++)
        r(L, round(8 * cos((j * PI) / 4)) - 1, round(8 * sin((j * PI) / 4)) - 1, 2, 2);
      return;
    }
    let c = big ? 10 : 7;
    Pn(K, -11, -c + 1, -1, -c - 3, 10, -c, 10, 3, 7, 9, 0, 14, -7, 10, -11, 4);
    Pn(G, -10, -c + 2, -1, -c - 2, 9, -c + 1, 9, 3, 6, 8, 0, 12, -6, 9, -10, 4);
    Pn(Y, -10, -c + 2, -1, -c - 2, 7, -c + 1, 1, 1, -7, 8, -10, 3);
    Pn(A, -8, -c + 3, -1, -c, 7, -c + 2, 7, 3, 4, 8, 0, 10, -6, 5, -8, 2);
    Pn(B, -7, -c + 3, -1, -c, 5, -c + 2, 2, 6, 0, 8, -6, 5, -7, 2);
    Pn(F, -7, -c + 3, -1, -c, 2, -c + 1, -6, 2);
    r(W, -6, -c + 3, 3, 2);
    if (skull) {
      r(P, -5, -4, 10, 8);
      r(P, -3, 3, 6, 3);
      r(I, -4, -1, 3, 2);
      r(I, 1, -1, 3, 2);
    } else if (one('hero', 'guard', 'rKnight') || big) {
      r(L, -1, -c + 3, 3, c + 4);
      r(W, -1, -c + 3, 2, c + 3);
      r(W, -5, -1, 10, 3);
    } else {
      l(W, 2, -5, -3, -1, 2, 4, -3);
      gem(0, 3, F, 3);
    }
    r(R, -9, -c + 2, 2);
    r(R, -6, 8, 2);
  }
  function weapon() {
    if (one('bastion', 'giant', 'iron', 'wall', 'oak', 'northguard')) {
      r(K, -3, -25, 6, 34);
      r(O, -2, -24, 4, 32);
      r(Y, -2, -22, 1, 28);
      r(K, -10, -26, 21, 13);
      r(T, -9, -25, 19, 11);
      r(L, -9, -25, 19, 4);
      for (const x of [-9, 7]) r(W, x, -25, 2, 11);
      r(G, -3, -27, 6, 15);
      gem(0, -20, F, 4);
    } else if (one('grenadier', 'firebrand')) {
      l(K, 4, -1, -8, 3, -17, 9, -18);
      gem(9, -19, Y, 4);
      gem(9, -19, W, 2);
      r(G, -4, -13, 8, 5);
      l(K, 21, 0, -2, 0, -1);
      l(T, 18, 0, -2, 0, -1);
      l(I, 13, 1, 0, 1, 1);
      r(L, -5, -8, 5, 3);
      r(Y, -9, -2, 18, 3);
    } else if (m === 'spear' || m === 'shovel' || one('peasant', 'lancer', 'rider', 'marshal') || caster) {
      r(K, -3, -19, 6, 35);
      r(O, -2, -18, 4, 33);
      r(Y, -1, -18, 1, 32);
      r(G, 0, -18, 1, 32);
      if (caster) {
        l(G, 4, -6, -24, -5, -18, 0, -14, 5, -18, 6, -24);
        l(Y, 2, -6, -23, -5, -19, 0, -15, 5, -19, 6, -23);
        gem(0, -22, cast ? Q : F, 5);
        if (saint || m === 'cross') {
          r(W, -1, -30, 2, 15);
          r(W, -5, -24, 10, 2);
          r(Y, 0, -29, 1, 13);
        }
        if (m === 'moon') l(Y, 2, 3, -30, -3, -28, -5, -23, -1, -16, 5, -16);
        r(Y, -2, -10, 4, 2);
        r(Y, -2, 11, 4, 2);
      } else if (one('peasant')) {
        for (let i of [-6, 0, 6]) {
          r(K, i - 2, -30, 4, 12);
          r(L, i - 1, -30, 2, 12);
          r(W, i - 1, -30, 1, 10);
        }
        r(O, -7, -20, 15, 4);
        r(J, -7, -20, 14, 2);
      } else if (m === 'shovel') {
        Pn(T, -6, -22, -5, -31, 0, -34, 6, -30, 6, -22, 2, -17, -3, -17);
        Pn(L, -5, -22, -4, -30, 0, -33, 3, -30, 1, -21, -3, -18);
        r(W, -4, -29, 2, 7);
      } else {
        Pn(T, 0, -35, 6, -21, 0, -17, -6, -21);
        Pn(L, 0, -35, 0, -18, -6, -21);
        l(W, 2, -5, -22, 0, -34);
        Pn(B, 0, -18, -12, -17, -16, -11, 1, -13);
        r(F, -10, -17, 9, 2);
      }
    } else if (d.cls === 'sling') {
      l(H, 3, 0, 3, 1, -10, -5, -16);
      l(J, 2, 0, -9, 6, -15);
      l(Y, 1, -5, -15, 2, -26, 6, -15);
      gem(2, -26, L, 4);
    } else if (d.cls === 'artillery') {
      Pn(K, -27, 1, 5, -14, 10, -3, -17, 14);
      Pn(T, -26, 2, 4, -13, 9, -3, -18, 12);
      l(L, 3, -25, 3, 4, -12);
      l(S, 3, -24, 6, 5, -9);
      l(G, 3, 1, -12, 7, -2);
      l(W, 2, -2, -8, 1, -4);
      gem(-16, 7, G, 8);
      gem(-16, 7, Y, 4);
      if (id === 'mortar') {
        l(K, 18, -15, 0, -4, -19);
        l(S, 15, -15, 0, -4, -19);
        l(G, 5, -11, -24, 4, -16);
        l(I, 3, -9, -24, 3, -18);
      }
      if (attack > 0.65) gem(id === 'mortar' ? 0 : 11, id === 'mortar' ? -25 : -13, Y, 6);
    } else if (one('cross', 'sniper') || (mark('crossbow') && id !== 'yew')) {
      l(K, 8, -21, 8, 5, -8);
      l(H, 5, -21, 8, 5, -8);
      l(J, 2, -21, 7, 5, -9);
      l(K, 6, -14, -13, -5, -10, 3, -2, 4, 8);
      l(S, 3, -14, -13, -5, -10, 3, -2, 4, 8);
      l(W, 1, -14, -14, -6, -11, 2, -3, 4, 8);
      l(P, 1, -14, -13, -16, 3, 4, 8);
      gem(5, -9, W, 3);
    } else if (d.merch22) {
      merchantArt22('hand', { r, l, Pn, gem, attack, mark: m, c: { K, O, H, G, Y, W } });
    } else if (hunter) {
      let draw = pose === 'attack' && time > 0.5 ? 0 : attack,
        dx = -5 - round(draw * 12);
      l(K, 6, -4, -19, 3, -13, 7, -5, 7, 5, 4, 13, -4, 19);
      l(H, 4, -4, -19, 3, -13, 7, -5, 7, 5, 4, 13, -4, 19);
      l(Y, 2, -4, -19, 4, -13, 8, -5, 8, 5, 5, 13, -4, 19);
      l(L, 3, -3, -18, 0, -15);
      l(L, 3, 0, 16, -3, 18);
      l(P, 1, -4, -18, dx, -2, -4, 18);
      if (pose !== 'attack' || time < 0.55) {
        l(K, 3, dx - 3, -2, 10, -2);
        l(W, 1, dx - 3, -2, 11, -2);
        Pn(L, 6, -6, 13, -2, 6, 1);
      }
    } else {
      r(K, -3, -12, 6, 20);
      r(O, -2, -8, 4, 16);
      Pn(K, -4, -3, -4, -23, 1, -32, 5, -25, 5, -3);
      Pn(S, -3, -4, -3, -23, 1, -31, 4, -25, 4, -4);
      Pn(L, -3, -4, -3, -23, 1, -31, 1, -4);
      r(W, -3, -23, 2, 18);
      r(W, 0, -28, 1, 4);
      if (rank > 1) r(F, 1, -22, 1, 13);
      r(K, -8, -6, 16, 5);
      r(G, -7, -6, 14, 4);
      r(Y, -7, -6, 14, 2);
      r(R, -6, -6, 6);
      gem(0, -5, F, 2);
      gem(0, 7, Y, 2);
    }
    r(K, -5, -2, 9, 8);
    r(steel ? S : skull ? P : H, -4, -1, 7, 6);
    r(steel ? L : J, -4, -1, 7, 3);
    r(steel ? W : V, -3, -1, 4);
  }
  function hands() {
    if (axes) return twinAxes();
    let hx = 47 - 5 * slash - 2 * hurt + stride * 2,
      hy = 42 - 8 * cast - 4 * attack + stride * 2;
    l(K, 10, 39, 37, hx, hy);
    l(A, 7, 39, 37, hx, hy);
    l(steel ? S : B, 4, 38, 36, hx, hy - 1);
    let arm = 31 - (hunter && time < 0.54 ? attack * 6 : 0);
    if (hunter || caster || poor) {
      let dx = caster ? 13 - 3 * cast : hunter ? arm : 20,
        dy = caster ? 44 - 9 * cast : 41 + 2 * stride;
      l(K, 10, 15, 36, 17, 43, dx, dy);
      l(B, 7, 15, 36, 17, 43, dx, dy);
      l(F, 2, 14, 36, 16, 42, dx, dy - 1);
      r(K, dx - 4, dy - 4, 8, 9);
      r(H, dx - 3, dy - 3, 6, 6);
      r(J, dx - 3, dy - 3, 5, 4);
      r(V, dx - 3, dy - 3, 4);
      if (caster || d.cls === 'sling') {
        at(dx, dy, -0.17 - 0.3 * cast, () => {
          r(K, -8, -7, 15, 17);
          r(O, -7, -6, 13, 15);
          r(V, -6, -6, 12, 2);
          r(B, -5, -3, 9, 10);
          r(Y, -6, -3, 1, 10);
          gem(0, 2, F, 3);
        });
      }
    } else if (!mounted)
      at(14 - 3 * stride + 3 * hurt, 43 - 2 * attack - 3 * hurt, stride * 0.25, shield, big ? 1.18 : 1);
    let angle =
      d.cls === 'artillery'
        ? -0.07 * attack
        : hunter
          ? -0.08 * stride - 0.08 * attack
          : caster
            ? 0.07 - 0.16 * cast + 0.1 * stride
            : 0.09 + 0.14 * stride + (time < 0.33 ? -0.38 * attack : attack * 0.92);
    at(hx, hy, angle, weapon, 1, hunter ? 1 : 1 - 0.12 * cast - 0.21 * slash);
  }
  function bird() {
    Pn(O, 3, 30, 3, 14, 8, 21, 13, 16, 19, 14, 16, 23, 11, 32);
    Pn(P, 4, 23, 9, 18, 14, 19, 16, 23, 13, 28, 8, 27);
    r(K, 11, 21, 4, 3);
    Pn(Y, 14, 23, 20, 25, 14, 27);
    r(W, 11, 21);
  }
  function ghost() {
    let sway = round(stride * 5),
      col = model('shade') ? U : W;
    let dx = run ? -5 : 0;
    if (m === 'halo') halo(29, 15);
    for (let k of [-1, 1])
      at(
        29 + k * 13,
        33,
        -k * (0.2 + 0.65 * cast + 0.4 * attack),
        () => {
          Pn(A, 0, -6, 9, 3, 11, 15, 7, 10, 5, 14, -3, 8, -5, -3);
          Pn(B, 0, -6, 8, 3, 11, 15, 4, 8, -4, 4);
          l(glow, 2, 0, -5, 7, 2, 10, 11);
          gem(4, 5, glow, 3);
        },
        k,
        1
      );
    Pn(
      A,
      13,
      35,
      16,
      19,
      24,
      10,
      36,
      10,
      45,
      20,
      47,
      37,
      43,
      44,
      47 + sway,
      55,
      34,
      48,
      29 + sway,
      58,
      25,
      54,
      10 + sway,
      60,
      17,
      50,
      5,
      51,
      13,
      45
    );
    Pn(
      B,
      13,
      35,
      16,
      19,
      25,
      11,
      34,
      11,
      44,
      20,
      44,
      34,
      38,
      47,
      42 + sway,
      51,
      30,
      45,
      29 + sway,
      56,
      22,
      47,
      11 + sway,
      59,
      19,
      43,
      7,
      50
    );
    l(glow, 3, 12, 39, 16, 22, 25, 12, 35, 12, 44, 22, 47, 35);
    Pn(K, 18, 29, 25, 20, 34, 16, 42, 23, 42, 31, 34, 37, 24, 34);
    l(glow, 2, 17, 29, 24, 20, 34, 16, 43, 24);
    l(col, 1, 18, 29, 25, 20, 34, 16);
    l(glow, 3, 24, 25, 30, 27);
    l(glow, 3, 36, 27, 40, 25);
    r(W, 27, 26, 3);
    r(W, 36, 26, 3);
    l(glow, 2, 17, 33, 27, 38, 33, 39, 44, 33);
    l(glow, 2, 22, 40, 18, 52, 12 + sway, 58);
    l(glow, 1, 36, 44, 44 + sway, 53);
    gem(30, 40, col, 4);
    if (m === 'wing') wings(29, 21);
    if (m === 'horn') horns(29, 17);
    if (m === 'scarf') l(F, 4, 15, 31, 36, 34, 44, 30);
    if (m === 'mask') r(glow, 18, 30, 25);
    if (m === 'fangs') for (let u of [26, 35]) r(W, u, 31, 2, 5);
    if (m === 'moon') l(Y, 3, 45, 4, 39, 6, 37, 11, 40, 16, 46, 16);
    if (m === 'crown' || one('shade', 'eclipse')) crown(29, 15);
    if (id === 'wisp') gem(29, 11, P, 7);
    for (let [u, v] of [
      [6, 30],
      [48, 44],
      [51, 19],
      [15, 11]
    ])
      star(u, v + sway, F);
  }
  function human() {
    if (!mounted) legs();
    at(28 + attack * 1.5 - hurt * 3, 45 - 2 * cld + hurt * 2, run ? 0.08 : attack * 0.06 - hurt * 0.13, () =>
      at(-28, -45, 0, () => {
        if (!mounted) cloth();
        if (d.merch22) merchantArt22('pack', { r, l, Pn, gem, attack, mark: m, c: { K, O, H, G, Y, W } });
        if (hunter) {
          l(O, 6, 18, 40, 9, 17);
          for (let z = 0; z < 3; z++) {
            l(J, 1, 5 + z * 4, 11, 14 + z * 3, 30);
            l(z === 1 ? F : B, 3, 5 + z * 4, 11, 7 + z * 4, 16);
          }
        }
        if (m === 'scarf') Pn(B, 23, 30, 11, 30, 2, 24, 5, 32, 1, 35, 13, 34, 22, 36);
        chest();
        if (steel) helmet();
        else if (skull) skullHead();
        else faceHead();
        if (m === 'bird') bird();
        if (id === 'legate') at(14, 44, 0, shield, 0.95);
        if (m === 'banner') {
          r(O, 10, 4, 3, 38);
          Pn(B, 12, 5, 2, 6, 7, 11, 1, 16, 12, 15);
          r(Y, 5, 7, 6);
        }
        hands();
      })
    );
  }
  function horse() {
    let pale = one('champ', 'knight', 'falcon'),
      h = pale ? S : O,
      k = pale ? L : H,
      w = pale ? W : J;
    for (let i = 0; i < 4; i++) {
      let sign = i % 2 ? 1 : -1,
        z = [16, 22, 37, 43][i],
        end = z + sign * (stride * 10 + 2),
        fy = 59 - max(0, sign * lift) * 8;
      l(K, 7, z, 43, z + sign * 3, 50, end, fy);
      l(i % 2 ? k : h, 5, z, 43, z + sign * 3, 50, end, fy);
      r(K, end - 3, fy - 1, 8, 3);
    }
    at(0, -2 * cld, 0, () => {
      Pn(N, 19, 37, 7, 39, 1, 50, 8, 46, 6, 52, 17, 44);
      l(H, 2, 3, 48, 9, 41, 17, 40);
      Pn(h, 11, 39, 21, 35, 40, 36, 50, 30, 47, 46, 39, 51, 17, 50, 11, 46);
      Pn(k, 12, 40, 19, 36, 40, 36, 45, 43, 37, 48, 14, 46);
      r(w, 14, 39, 7, 2);
      Pn(A, 17, 36, 34, 35, 39, 47, 27, 52, 17, 47);
      Pn(B, 18, 36, 31, 36, 35, 46, 25, 49, 19, 45);
      l(Y, 2, 18, 45, 26, 50, 37, 46);
      at(3, -1, 0, human, 0.75, 0.8);
      at(19, 36, 0, shield, 0.65);
      at(39, 42, attack * 0.14 + stride * 0.07, () => {
        Pn(N, -7, 4, -3, -9, 4, -16, 11, -11, 6, 1);
        Pn(h, -4, 6, 5, -12, 4, -18, 11, -13, 15, -18, 15, -11, 23, 0, 20, 6, 10, 4, 7, 1, 3, 8);
        Pn(k, -2, 4, 6, -11, 7, -16, 12, -10, 21, 0, 16, 4, 7, -3, 1, 6);
        l(w, 2, 15, -9, 21, 2);
        r(K, 11, -7, 4, 3);
        r(W, 12, -7);
        l(Y, 2, 6, -10, 14, -11);
        l(N, 2, 19, -3, 14, 3, -4, -1);
        gem(14, 3, Y, 2);
        r(N, 19, 1, 2, 2);
      });
    });
  }
  at(
    30 + 2 * fall - 5 * slash - (hunter ? attack * 2 : 0),
    34 + 9 * fall + (run ? 1 : 0),
    -1.47 * fall,
    () =>
      at(-30, -34, 0, () => {
        if (ether) at(0, -2 * cld - 3 * cast + 2 * hurt, -0.06 * attack, ghost);
        else if (mounted) horse();
        else human();
      }),
    1 - 0.28 * fall - 0.045 * wind - 0.045 * slash,
    1 - 0.23 * fall - 0.035 * wind
  );
  finish();
}

// Atmosphere is painted in world coordinates, below flags, the marching party and fog.
// Every phase depends on the clock and a fixed seed, never on game RNG or camera position.
