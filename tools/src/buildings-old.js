function atelier19(c, seed) {
  const { sin, cos, PI, round, floor, max, min } = Math;
  const random = () => (seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0) / 4294967296,
    r = n => floor(random() * n),
    choice = a => a[r(a.length)];
  function tint(col, k) {
    let rgb = parseInt(col.slice(1), 16);
    return (
      '#' +
      [16, 8, 0]
        .map(t =>
          max(0, min(255, round(((rgb >> t) & 255) * k)))
            .toString(16)
            .padStart(2, '0')
        )
        .join('')
    );
  }
  function box(x, y, w, h, col) {
    c.fillStyle = col;
    c.fillRect(x, y, w, h);
  }
  function oval(x, y, w, h, col) {
    c.fillStyle = col;
    c.beginPath();
    c.ellipse(x, y, w, h, 0, 0, PI * 2);
    c.fill();
  }
  function stroke(x, y, u, v, col, w = 1) {
    c.strokeStyle = col;
    c.lineWidth = w;
    c.beginPath();
    c.moveTo(x, y);
    c.lineTo(u, v);
    c.stroke();
  }
  function poly(p, col, edge) {
    c.beginPath();
    for (let [x, y] of p) c.lineTo(x, y);
    c.closePath();
    c.fillStyle = col;
    c.fill();
    if (edge) {
      c.lineWidth = 0.85;
      c.strokeStyle = edge;
      c.stroke();
    }
  }
  function grad(x, y, u, v, ...p) {
    let g = c.createLinearGradient(x, y, u, v);
    p.forEach((s, i) => g.addColorStop(i / (p.length - 1), s));
    return g;
  }
  function shadow(x, y, w, h) {
    for (let i = 0; i < 5; i++)
      oval(x + w * 0.16, y, w * (1.12 - 0.08 * i), h * (1.18 - 0.1 * i), '#12191531');
  }
  const dark = '#342b28',
    wood = '#754633',
    gold = '#ffd891',
    white = '#e9dcba',
    slate = '#48657c',
    red = '#b35333',
    rock = '#b9b29f';
  function face(a, b, d, e, col, rows, cols, grain = 0.15) {
    const at = (i, j) => {
      let v = j / rows,
        u = i / cols;
      return [0, 1].map(k => (1 - v) * (a[k] * (1 - u) + b[k] * u) + v * (e[k] * (1 - u) + d[k] * u));
    };
    poly([a, b, d, e], tint(col, 0.63), dark);
    for (let j = 0; j < rows; j++)
      for (let i = j % 2 ? -0.5 : 0; i < cols; i++) {
        let l = max(0, i),
          h = min(cols, i + 1),
          t = j + 0.08;
        let p = at(l, t),
          q = at(h, t);
        poly(
          [p, q, at(h, j + 1), at(l, j + 1)],
          tint(col, (1 + grain * (random() * 2 - 1)) * (0.96 + (j / rows) * 0.09))
        );
        stroke(...p, ...q, '#fff6c64e', 0.64);
      }
  }
  function arch(x, y, w, h, lit = false) {
    let a = y - h + w * 0.47;
    for (let [d, col] of [
      [1.6, '#f9e1b580'],
      [1, '#514136'],
      [0, '#241f23']
    ]) {
      box(x - w / 2 - d, a, w + 2 * d, y - a, col);
      oval(x, a, w / 2 + d, w * 0.5 + d, col);
    }
    if (lit) {
      box(x - w * 0.4, y - h * 0.74, w * 0.75, h * 0.62, '#ce6942');
      box(x - w * 0.35, y - h * 0.74, w * 0.4, h * 0.58, '#ffdb85');
    }
    if (w > 6)
      for (let k = -2; k <= 2; k++)
        stroke(x + k * w * 0.155, y - h * 0.76, x + k * w * 0.155, y - h * 0.27, wood, 0.9);
  }
  function turret(x, y, R, h, col, peak = 0, base = rock) {
    shadow(x, y, R, 4);
    let top = y - h;
    let bands = [
      [-1, -0.7, 0.86],
      [-0.7, -0.23, 1.19],
      [-0.23, 0.29, 1.04],
      [0.29, 0.75, 0.73],
      [0.75, 1, 0.53]
    ];
    for (let [a, b, l] of bands) {
      let u = x + a * R,
        v = x + b * R,
        t = top + 3 * (1 - Math.abs(a)),
        s = top + 3 * (1 - Math.abs(b));
      face(
        [u, t],
        [v, s],
        [v, s + h],
        [u, t + h],
        tint(base, l),
        Math.ceil(h / 3.6),
        max(1, round((v - u) / 5))
      );
    }
    for (let j of [top + 2, y - 3]) {
      oval(x, j, R + 1, 3.8, tint(base, 0.58));
      oval(x, j - 1.6, R + 1, 3.4, grad(x - R, 0, x + R, 0, tint(base, 1.19), base, tint(base, 0.63)));
      box(x - R, j - 3, R * 2, 2, grad(x - R, 0, x + R, 0, tint(base, 1.23), base, tint(base, 0.6)));
    }
    if (h > 12) {
      arch(x - R * 0.38, top + min(14, h - 3), 2.3, 6, true);
      arch(x + R * 0.53, top + min(14, h - 3), 2, 5);
    }
    if (peak) {
      oval(x, top, R + 2, 3.2, dark);
      for (let [a, b, l] of bands) {
        let u = x + a * (R + 2),
          v = x + b * (R + 2),
          t = top + 2 * (1 - Math.abs(a)),
          s = top + 2 * (1 - Math.abs(b));
        face(
          [x - 0.25, top - peak],
          [x + 0.25, top - peak],
          [v, s],
          [u, t],
          tint(col, l),
          Math.ceil(peak / 3),
          2,
          0.17
        );
      }
      stroke(x, top - peak - 4, x, top - peak + 2, dark, 1.3);
      oval(x, top - peak - 2, 1.3, 1.3, gold);
    } else {
      oval(x, top, R, 3.3, '#63594f');
      for (let i = 0; i < 9; i++) {
        let a = PI + ((i * PI) / 8) * 1.95,
          u = x + R * cos(a),
          v = top + 3.1 * sin(a);
        box(u - 1.9, v - 4, 4, 5, tint(base, 0.9 - 0.24 * cos(a)));
        box(u - 2, v - 4, 4, 1.5, white);
      }
    }
  }
  function hall(x, y, w, h, rise, col, wall = white, door = true, frame = true) {
    // front gable with an oblique, tiled roof and recessed side
    let L = x - w * 0.53,
      R = x + w * 0.11,
      U = x + w * 0.53,
      Y = y - h,
      D = w * 0.18,
      M = (L + R) / 2;
    shadow(x, y - 2, w * 0.56, 5);
    poly(
      [
        [L, y],
        [R, y],
        [R, Y],
        [M, Y - rise],
        [L, Y]
      ],
      grad(L, Y, L, y, tint(wall, 0.79), wall, tint(wall, 0.85)),
      dark
    );
    face([R, Y], [U, Y - D], [U, y - D], [R, y], tint(wall, 0.74), frame ? 2 : 5, 3);
    if (frame) {
      for (let i of [L, M, R]) stroke(i, Y, i, y, dark, 1.5);
      for (let t of [Y, y - h * 0.55, y]) stroke(L, t, R, t, wood, 1.6);
      stroke(L, Y, M, Y + h * 0.44, wood);
      stroke(M, Y + h * 0.44, R, Y, wood);
      stroke(M, Y - rise + 1, M, Y, wood, 1.6);
      stroke(L, Y, R, Y, dark);
      for (let i = 0; i <= 3; i++)
        stroke(R + ((U - R) * i) / 3, Y - (D * i) / 3, R + ((U - R) * i) / 3, y - (D * i) / 3, dark);
    }
    let ridge = [M, Y - rise],
      apex = [M + (U - R), Y - rise - D];
    face(ridge, apex, [U + 3, Y - D + 1], [R + 2, Y + 2], col, Math.ceil(rise / 2.5), Math.ceil(w / 8));
    stroke(M, Y - rise, ...apex, tint(col, 1.64), 2.3);
    for (let [i, j] of [
      [L - 2, Y + 2],
      [R + 2, Y + 2]
    ]) {
      stroke(i, j, M, Y - rise - 1, dark, 3.1);
      stroke(i, j - 1, M, Y - rise - 2, tint(col, 1.31), 1.85);
    }
    arch(M, Y - 1, 2.1, 4.2, true);
    if (door) arch(M, y, w * 0.18, min(h * 0.61, 10));
    if (w > 23) {
      for (let a of [-1, 1]) arch(M + a * w * 0.2, y - h * 0.17, 2.5, 4.6, true);
      arch((R + U) / 2, y - D * 0.75, 2.6, 5, true);
    }
  }
  function hedge(x, y, s) {
    shadow(x, y, s * 1.3, s * 0.53);
    for (let j = 0; j < 18; j++) {
      let a = random() * 6.28,
        m = random() * s,
        u = x + 1.24 * cos(a) * m,
        v = y + sin(a) * m * 0.5;
      oval(u, v - 1, 2.6, 2.1, choice(['#34462b', '#547030', '#668134']));
      oval(u - 0.6, v - 2.1, 1.5, 1.25, choice(['#8d9f41', '#a1b452', '#738d38']));
    }
  }
  function fence(x, y, n, dy) {
    for (let i = 0; i < n; i++) {
      let u = x + i * 6,
        v = y + i * dy;
      box(u - 1, v - 7, 2.6, 7, dark);
      box(u - 1, v - 7, 1.6, 5, '#c29d6b');
      if (i + 1 < n)
        for (let t of [2, 5]) {
          stroke(u, v - t, u + 6, v + dy - t, dark, 1.8);
          stroke(u, v - t - 0.7, u + 6, v + dy - t - 0.7, '#c69965', 0.9);
        }
    }
  }
  function keep(col, variant) {
    shadow(3, -9, 58, 22);
    oval(0, -12, 52, 21, '#706855');
    oval(-3, -14, 50, 20, '#a39474');
    if (variant === 2) {
      // Fox fort: timber stockade and fortified guild hall.
      turret(-32, -23, 10, 26, col, 13, '#b49773');
      turret(29, -24, 8, 21, col, 14, '#b49773');
      hall(0, -17, 50, 24, 25, col, '#e1ba83');
      hall(22, -12, 28, 14, 13, '#8e4a32');
      for (let a of [-1, 1]) {
        for (let i = 0; i < 11; i++) {
          let u = a * (i * 3.4 + 8),
            v = 4 - i * 1.1;
          box(u - 2, v - 14, 4, 15, dark);
          box(u - 1, v - 15, 2.4, 15, a < 0 ? '#b57e4a' : '#955f37');
          poly(
            [
              [u - 2, v - 14],
              [u, v - 18],
              [u + 2, v - 14]
            ],
            '#e4b46c'
          );
        }
        for (let v of [-10, -2]) stroke(a * 10, v, a * 43, v - 11, '#60391f', 1.7);
        turret(a * 39, -8, 8, 19, col, 11, '#ab8b6a');
        hedge(a * 29, 1, 6);
      }
      hall(1, 6, 25, 17, 14, col, '#d4ad7e');
      arch(-3, 6, 10, 13);
      return;
    } else if (variant === 3) {
      // Watch fortress: square barracks and low stone bastions.
      turret(-30, -25, 12, 31, col, 0);
      turret(31, -26, 11, 34, col, 0);
      hall(2, -14, 48, 36, 19, col, '#a9a89a', false, false);
      for (let j = 0; j < 3; j++) arch(-18 + j * 9, -34, 3, 9, true);
      turret(19, -17, 9, 24, col, 11);
    } else if (variant === 4) {
      for (let i of [-1, 1]) {
        turret(i * 32, -25, 8, 32, col, 23);
        turret(i * 19, -24, 7, 43, col, 22);
      }
      turret(0, -18, 11, 52, col, 33, '#c7c1bc');
      hall(6, -11, 32, 19, 21, col, white, false, false);
    } else {
      turret(-34, -26, 8, 30, col, 17);
      turret(29, -31, 10, 35, col, variant === 1 ? 29 : 18);
      hall(4, -22, 46, 22, 19, col, rock, false, false);
      turret(-10, -19, 12, 48, col, variant === 1 ? 0 : 24, variant === 1 ? '#989696' : '#c3c4b8');
      turret(17, -16, 9, 38, col, variant === 1 ? 25 : 16);
      hall(-19, -11, 28, 14, 13, col, white, true, true);
    }
    for (let a of [-1, 1]) {
      let x = a * 41;
      face([0, -15], [x, -28], [x, -9], [0, 6], a > 0 ? '#817d72' : '#bdb8a9', 6, 7);
      for (let j = 0; j < 7; j++) {
        let u = (x * j) / 7,
          v = -15 - (j * 13) / 7;
        box(u - 2, v - 4, 4, 5, a > 0 ? '#98958c' : '#d6cebd');
        box(u - 2, v - 4, 4, 1.2, '#efe5c3');
      }
      turret(x, -10, 9, 25, col, variant === 1 ? 17 : variant === 4 ? 25 : 0);
      turret(a * 18, 1, 7, 23, col, variant === 3 ? 0 : 13);
      hedge(a * 32, 0, 6);
    }
    hall(2, 7, 24, 17, 11, col, '#b3a998', false, false);
    arch(-2, 7, 10, 15);
    for (let a of [-1, 1]) {
      box(-3 + a * 8, -9, 3, 9, col);
      box(-3 + a * 8, -9, 3, 1, gold);
    }
  }
  function village(col, i) {
    fence(-28, -19, 11, -0.6);
    hall(i % 2 ? -6 : 6, -20, 31, 16, 14, i % 3 === 0 ? slate : red);
    if (i % 3 === 1) turret(8, -24, 6, 26, slate, 14);
    hall(-21, -4, 25, 14, 13, i % 2 ? col : '#9e6740');
    hall(18, 1, 30, 18, 14, i % 2 ? slate : col);
    hedge(-9, 0, 6);
    fence(-32, 3, 4, 1);
    hedge(33, -5, 4);
    box(20, -40, 4, 12, '#8e6d5a');
    box(19, -41, 6, 2, white);
  }
  function grain(x, y, n) {
    for (let i = 0; i < n; i++) {
      let v = y + 3 * i,
        u = x + 3 * i;
      stroke(u, v, u + 34, v - 8, '#68472e', 4);
      for (let t = 0; t < 34; t++) {
        let a = u + t,
          b = v - t * 0.232;
        stroke(a, b, a - 0.6, b - 4 - r(4), choice(['#edc668', '#be8133', '#cc9842', '#ffdc78']), 1.2);
      }
    }
  }
  function field(col) {
    grain(-35, -29, 11);
    grain(-9, -25, 7);
    hall(19, -14, 23, 11, 11, col);
    fence(-22, 7, 8, -1.34);
    hedge(-26, 5, 4);
    hay(27, -1);
    hay(17, 1);
  }
  function hay(x, y) {
    shadow(x, y, 7, 2);
    oval(x, y - 4, 5, 7, '#a66931');
    for (let i = -5; i < 5; i++)
      stroke(
        x + i,
        y - 1,
        x + i * 0.38,
        y - 10 + random() * 3,
        choice(['#ffe296', '#c48331', '#deb356']),
        1.3
      );
    box(x - 4, y - 6, 8, 1, wood);
  }
  function mill(col) {
    grain(-35, -17, 6);
    hall(19, -3, 27, 13, 13, red);
    turret(-6, -1, 12, 40, col, 15, '#eee0c2');
    for (let a of [-1, 1]) stroke(-6 + a * 8, -37, -6 + a * 10, -3, wood, 1.4);
    arch(-7, 1, 5, 10);
    fence(4, 4, 5, -1);
    hay(28, -2);
    hedge(-24, 1, 5);
  }
  function sails(x, y, a) {
    c.save();
    c.translate(x, y);
    c.rotate(a);
    for (let j = 0; j < 4; j++) {
      c.rotate(PI / 2);
      box(-1, -33, 2, 34, dark);
      box(0, -33, 1, 32, '#c7a87b');
      poly(
        [
          [1, -32],
          [8, -32],
          [5, -9],
          [1, -9]
        ],
        '#f6e5bb',
        wood
      );
      for (let t = 0; t < 6; t++) stroke(1, -31 + 4 * t, 7 - 0.45 * t, -31 + 4 * t, '#957247', 0.84);
    }
    oval(0, 0, 4, 4, dark);
    oval(-0.6, -0.6, 2.8, 2.8, '#c5996a');
    oval(-1, -1, 1, 1, white);
    c.restore();
  }
  function shrine() {
    shadow(1, -4, 34, 11);
    for (let i = 0; i < 4; i++) {
      oval(0, -i * 3, 31 - i * 2, 10, '#606a6e');
      oval(0, -i * 3 - 1.7, 31 - i * 2, 10, '#d7d1b3');
    }
    oval(0, -10, 19, 6, '#226577');
    oval(0, -11, 16, 5, '#42d3c7');
    for (let x of [-19, 19, -9, 9]) {
      let b = Math.abs(x) === 9 ? -16 : -9;
      box(x - 3, b - 32, 6, 32, grad(x - 3, 0, x + 3, 0, '#b2b1a3', '#fff4d8', '#7d8587'));
      for (let v of [b - 3, b - 30]) {
        box(x - 4, v, 8, 4, '#938c78');
        box(x - 4, v, 8, 2, white);
      }
    }
    for (let s of [-1, 1]) {
      stroke(0, -54, 21 * s, -38, '#465b5b', 5);
      stroke(0, -55, 21 * s, -39, '#c2af7b', 3);
      stroke(0, -56, 21 * s, -40, white, 1.3);
      turret(21 * s, -11, 4, 32, '#38837c', 11);
      hedge(26 * s, -5, 5);
    }
    oval(0, -54, 4, 4, gold);
    oval(0, -54, 2.8, 2.8, '#228e87');
  }
  function ruin() {
    shadow(0, -8, 32, 12);
    for (let i = 0; i < 24; i++) {
      let x = r(58) - 29,
        y = r(21) - 20;
      oval(x, y, 4, 3, '#57565a');
      oval(x - 1, y - 2, 4, 2, '#969d90');
    }
    hall(3, -7, 34, 18, 14, '#555568', '#83868a', false, false);
    arch(-4, -7, 12, 16);
    for (let i = 0; i < 4; i++) {
      box(-10 - i, -8 + i * 3, 13 + i * 2, 3, '#464957');
      box(-10 - i, -8 + i * 3, 13 + i * 2, 1.5, '#a2a3a6');
    }
    for (let x of [-27, -17, 13, 22]) {
      let y = -5 - r(7),
        h = 10 + r(16);
      box(x - 3, y - h, 7, h, '#4e5862');
      box(x - 3, y - h, 4, h, '#999d98');
      box(x - 4, y - h, 8, 3, '#cccabe');
      if (x % 2) box(x - 6, y - h + 5, 12, 3, '#818987');
      hedge(x, y, 3);
    }
    oval(-4, -17, 2, 3, '#73ffde');
  }
  function mine() {
    shadow(3, -6, 32, 9);
    for (let i = 0; i < 55; i++) {
      let x = r(49) - 24,
        y = -r(33 - Math.abs(x) * 0.8) - 6,
        s = 5 + r(7);
      poly(
        [
          [x - s, y],
          [x, y - s * 1.4],
          [x + s, y],
          [x + 3, y + 3]
        ],
        choice(['#575451', '#6b6260', '#45454a'])
      );
      poly(
        [
          [x - s, y],
          [x, y - s * 1.4],
          [x + 1, y - 3]
        ],
        choice(['#988f7d', '#b0a698', '#7c7976'])
      );
    }
    arch(0, -5, 17, 19);
    for (let a of [-1, 1]) {
      box(a * 11 - 2, -25, 5, 21, dark);
      box(a * 11 - 2, -25, 3, 21, '#b08151');
      stroke(a * 5, -7, a * 9, 8, '#393537', 2);
      stroke(a * 5 - 1, -7, a * 9 - 1, 8, '#bbb69b', 1);
    }
    box(-15, -27, 30, 5, dark);
    box(-15, -27, 30, 3, '#c09962');
    for (let i = 0; i < 4; i++) stroke(-5 - i, -5 + i * 4, 5 + i, -5 + i * 4, wood, 1.4);
    hall(24, -6, 15, 12, 8, red);
    hedge(-23, -2, 5);
    box(9, -9, 12, 7, wood);
    box(8, -10, 14, 2, '#dda859');
    for (let x of [11, 18]) oval(x, -2, 2, 2, dark);
  }
  function watch(col) {
    fence(-29, -10, 11, 0);
    turret(0, -5, 12, 38, col, 21);
    hall(14, 1, 21, 13, 12, col);
    arch(-2, -3, 5, 10);
    hedge(-18, -1, 6);
    fence(-30, 0, 4, 1);
  }
  return {
    arch,
    keep,
    town: village,
    shrine,
    ruin,
    mine,
    tower: watch,
    mill,
    field,
    sails,
    face,
    shadow,
    poly,
    oval,
    stroke,
    box,
    tint,
    grad,
    turret
  };
}

