const hexIcons = {};
let hexSeq = 0;
function column19(p) {
  return p < 28 ? p % 4 : p < 34 ? -1 : 4;
}
function row19(p) {
  return p < 28 ? p >> 2 : (p - 28) % 6;
}
function isGate(p) {
  return p === 25 || p === 26;
}
function index19(x, y) {
  if (y < 0 || y > 5 || x < -1 || x > 4) return -1;
  return x === -1 ? 28 + y : x === 4 ? 34 + y : y * 4 + x;
}
function ahead19(p, dir, n = 1) {
  return index19(column19(p), row19(p) + Math.sign(dir) * n);
}
function hexGeom(p) {
  let col = column19(p),
    row = row19(p),
    w = 0.984 / 4.75,
    h = 0.88 / 6.5;
  if (isGate(p)) return { x: p === 25 ? 0.422 : 0.578, y: 0.947, w: 0.15, h: 0.082 };
  return { x: 0.008 + w * (0.5 + 0.75 * (col + 1)), y: 0.015 + h * (row + 0.5 + (col & 1) * 0.5), w, h };
}
let fieldScene = null,
  fieldPlace = -1;
function paintTurn(b, a, can) {
  const view = currentView(b, a, can);
  paintBattle(b, a, can, view.opts, null, view);
}
function drawField() {
  if (!B) return;
  let w = Math.max(280, $('arena').clientWidth),
    h = Math.max(260, $('arena').clientHeight);
  let R = juiceDpr21();
  field.width = Math.round(w * R);
  field.height = Math.round(h * R);
  field.R = R;
  if (fieldPlace !== B.i) {
    let pic = document.createElement('img');
    fieldPlace = B.i;
    fieldScene = pic;
    pic.onload = () => {
      if (B && fieldScene === pic && B.i === fieldPlace && !locked) {
        let u = actor();
        if (u) paintTurn(B, u, ready());
      }
    };
    pic.src = 'fields/' + B.i + '.webp';
  }
}
function crest22(g, x, y, foe, size, boss = false) {
  g.save();
  g.translate(x, y);
  g.scale(size / 18, size / 18);
  g.lineJoin = 'round';
  g.lineCap = 'round';
  function shape(c, e, n, ...points) {
    g.beginPath();
    for (let j = 0; j < points.length; j += 2) g.lineTo(points[j], points[j + 1]);
    if (c) {
      g.closePath();
      g.fillStyle = c;
      g.fill();
    }
    if (e) {
      g.lineWidth = n;
      g.strokeStyle = e;
      g.stroke();
    }
  }
  if (boss) {
    shape('#940b2a', '#290d23', 2.4, -9, -6, -4, -2, 0, -9, 4, -2, 9, -6, 7, 6, -7, 6);
    shape('#ffe8b6', null, 0, -8, -5, -3, 0, 0, -7, 3, 0, 8, -5, 6, 4, -6, 4);
    shape('#98092d', null, 0, 0, -3, 2, 1, 0, 3, -2, 1);
  } else if (foe) {
    shape('#b21030', '#44051d', 1.8, -8, -5, 0, -9, 8, -5, 8, 4, 0, 9, -8, 4);
    for (let k of [-1, 1]) {
      shape('#fff2ed', null, 0, 5 * k, -6, 5 * k, -2, -4 * k, 6, -6 * k, 4, 3 * k, -5);
      shape(null, '#fff2ed', 1.5, -1 * k, 5, -5 * k, 1);
    }
  } else {
    shape('#237dee', '#07194e', 2.8, -8, -6, 0, -8, 8, -6, 7, 2, 4, 6, 0, 9, -4, 6, -7, 2);
    shape('#eefbff', '#eefbff', 1, -7, -5, 0, -7, 7, -5, 6, 2, 0, 8, -6, 2);
    shape('#197ddd', null, 0, -5, -4, 0, -5, 5, -4, 4, 2, 0, 6, -4, 2);
    shape('#a6edff', null, 0, 0, -5, 5, -4, 4, 2, 0, 6);
  }
  g.restore();
}
function stand22(c, x, y, sz, u, act, tar, opacity) {
  c.save();
  c.translate(x, y);
  c.globalAlpha = opacity;
  c.lineJoin = 'round';
  let r = sz * 0.5,
    foe = u.foe;
  let fill = foe ? '#b31335' : '#075ac1',
    line = foe ? '#ff5362' : '#4ccfff';
  c.beginPath();
  if (foe) {
    for (let [a, m] of [
      [-1, -0.04],
      [-0.65, -0.24],
      [0.65, -0.24],
      [1, -0.04],
      [0.7, 0.16],
      [0, 0.28],
      [-0.7, 0.16]
    ])
      c.lineTo(r * a, r * m);
    c.closePath();
  } else c.ellipse(0, 0, r, r * 0.244, 0, 0, Math.PI * 2);
  c.strokeStyle = '#09162b';
  c.lineWidth = 5;
  c.stroke();
  c.fillStyle = fill;
  c.fill();
  c.strokeStyle = line;
  c.lineWidth = 2.8;
  c.stroke();
  if (act) {
    c.strokeStyle = '#fffcde';
    c.lineWidth = 1.5;
    c.stroke();
  }
  let glow = c.createLinearGradient(0, -sz * 0.84, 0, 0);
  glow.addColorStop(0, foe ? '#fb223100' : '#1999ff00');
  glow.addColorStop(1, foe ? '#f913386e' : '#167fff82');
  c.fillStyle = glow;
  c.beginPath();
  c.ellipse(0, -sz * 0.34, sz * 0.46, sz * 0.46, 0, 0, Math.PI * 2);
  c.fill();
  if (act || tar) {
    for (let k of [-1, 1]) {
      c.beginPath();
      c.moveTo(k * (r + 2), -sz * 0.49);
      c.lineTo(k * (r - 5), -sz * 0.36);
      c.lineTo(k * (r + 2), -sz * 0.23);
      c.closePath();
      c.strokeStyle = tar ? (u.foe ? '#6d0b1c' : '#09624e') : '#15253e';
      c.lineWidth = 2.8;
      c.stroke();
      c.fillStyle = tar ? (u.foe ? '#ff5344' : '#89ffd9') : '#fff';
      c.fill();
    }
  }
  c.restore();
}
function badge22(c, x, y, w, h, foe, act, tar, boss, hp, maxhp, ghost = hp) {
  c.save();
  c.translate(Math.round(x), Math.round(y));
  c.lineJoin = 'round';
  let r = w / 2,
    d = foe ? 5 : 3,
    k = h - 4;
  c.beginPath();
  if (foe) {
    for (let [a, b] of [
      [-r - 1, 0],
      [r - 4, 0],
      [r + 1, h / 2],
      [r - 4, h],
      [-r - 1, h],
      [-r - 4, h / 2]
    ])
      c.lineTo(a, b);
    c.closePath();
  } else {
    c.moveTo(-r, 0);
    c.lineTo(r - 4, 0);
    c.quadraticCurveTo(r, 0, r, 4);
    c.lineTo(r, h - 4);
    c.quadraticCurveTo(r, h, r - 4, h);
    c.lineTo(-r, h);
    c.closePath();
  }
  c.strokeStyle = '#09121d';
  c.lineWidth = 3.6;
  c.stroke();
  c.fillStyle = foe ? '#94142c' : '#034eb0';
  c.fill();
  c.strokeStyle = act ? '#ffffff' : tar ? '#ffbfa2' : foe ? '#ff5057' : '#6adeff';
  c.lineWidth = act ? 2 : 1.55;
  c.stroke();
  c.fillStyle = '#061d32';
  c.fillRect(-r + 5, k, w - 10, 3);
  if (ghost > hp) {
    c.fillStyle = '#fff6e0';
    c.fillRect(-r + 5, k, (w - 10) * Math.min(1, ghost / maxhp), 3);
  }
  c.fillStyle = foe ? '#ff7274' : '#5eeaff';
  c.fillRect(-r + 5, k, (w - 10) * Math.min(1, hp / maxhp), 3);
  crest22(c, -r + 1, h / 2, foe, Math.min(18, h + 3), boss);
  c.restore();
}
function legend22() {
  return '<span class="teams22"><i class="blue22"></i>Союзники <i class="red22"></i>Враги</span>';
}
function danger22(c, point, b, clock) {
  let z = b.warning22;
  if (!z || !b.foes.some(t => t.id === z.id && onField(t))) return;
  c.save();
  for (let p of z.tiles) {
    let [x, y, w, h] = point(p);
    c.beginPath();
    for (let [a, d] of [
      [-1, 0],
      [-0.5, -1],
      [0.5, -1],
      [1, 0],
      [0.5, 1],
      [-0.5, 1]
    ])
      c.lineTo(x + a * w * 0.485, y + d * h * 0.485);
    c.closePath();
    c.fillStyle = '#ff681333';
    c.fill();
    c.save();
    c.clip();
    c.lineWidth = 3;
    c.strokeStyle = '#ffb84042';
    c.beginPath();
    for (let k = -100; k < 110; k += 10) {
      c.moveTo(x + k, y - h / 2);
      c.lineTo(x + k - h, y + h / 2);
    }
    c.stroke();
    c.restore();
    c.lineWidth = 2.3;
    c.strokeStyle = '#77311a';
    c.stroke();
    c.lineWidth = 1.5;
    c.strokeStyle = '#ffc56c';
    c.stroke();
    const used = all(b).some(t => onField(t) && t.pos === p);
    let u = used ? x - w * 0.35 : x,
      v = used ? y + h * 0.084 : y,
      r = used ? 7 : 10;
    c.beginPath();
    c.moveTo(u, v - r);
    c.lineTo(u + r, v + r * 0.78);
    c.lineTo(u - r, v + r * 0.78);
    c.closePath();
    c.fillStyle = '#ffc76a';
    c.fill();
    c.strokeStyle = '#3d1a1e';
    c.lineWidth = 1.45;
    c.stroke();
    c.fillStyle = '#32141a';
    c.fillRect(u - 1, v - r * 0.34, 2, r * 0.57);
    c.fillRect(u - 1, v + r * 0.39, 2, 1.8);
  }
  c.restore();
}

function paintBattle(b, a, can, opts, anim = null, view = null) {
  if (!fieldScene || !('naturalWidth' in fieldScene)) return;
  let arena = $('arena');
  if (
    arena.clientWidth &&
    arena.clientHeight &&
    (Math.round(Math.max(280, arena.clientWidth) * juiceDpr21()) !== field.width ||
      Math.round(Math.max(260, arena.clientHeight) * juiceDpr21()) !== field.height)
  )
    drawField();
  let R = field.R || 2,
    main = field.getContext('2d'),
    ctx = main,
    W = field.width / R,
    H = field.height / R;
  let clock21 = anim ? (anim.base21 ?? fieldTime21) + (anim.now ?? 0) * 0.001 : fieldTime21;
  let P = p => {
    let { x, y, w, h } = hexGeom(p);
    return [x * W, y * H, w * W, h * H];
  };
  let border = '#132927',
    mint = '#a6ffe5',
    ice = '#f5fbef';
  function panel(x, y, w, h, r, c, line = null, n = 1) {
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
    ctx.fillStyle = c;
    ctx.fill();
    if (line) {
      ctx.lineWidth = n;
      ctx.strokeStyle = line;
      ctx.stroke();
    }
  }
  function txt(x, y, str, size, col = ice, l = 90) {
    ctx.font = 'bold ' + size + 'px sans-serif';
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillStyle = col;
    ctx.fillText(String(str), x, y + 0.6, l);
  }
  function disc(x, y, r, c, edge) {
    ctx.beginPath();
    ctx.arc(x, y, r, 0, Math.PI * 2);
    ctx.fillStyle = c;
    ctx.fill();
    if (edge) {
      ctx.strokeStyle = edge;
      ctx.lineWidth = 1.35;
      ctx.stroke();
    }
  }
  // Cancel shared sides, then round the outside of each connected movement area.
  function drawZone(tiles, shoot = false) {
    let edges = new Map(),
      vertices = new Map(),
      internal = [];
    const id = (x, y) => y * 32 + x;
    for (let p of tiles) {
      let i = column19(p),
        j = row19(p),
        X = 5 + 3 * i,
        Y = 1 + 2 * j + (i & 1),
        [x, y, w, h] = P(p);
      let points = [
        [-2, 0],
        [-1, -1],
        [1, -1],
        [2, 0],
        [1, 1],
        [-1, 1]
      ].map(([u, v]) => {
        let k = id(X + u, Y + v);
        vertices.set(k, [x + (u * w) / 4, y + (v * h) / 2]);
        return k;
      });
      for (let i = 0; i < 6; i++) {
        let a = points[i],
          b = points[(i + 1) % 6],
          back = b * 1000 + a;
        if (edges.has(back)) {
          edges.delete(back);
          internal.push([a, b]);
        } else edges.set(a * 1000 + b, [a, b]);
      }
    }
    let next = new Map(edges.values()),
      mix = (a, b, t) => [a[0] * (1 - t) + b[0] * t, a[1] * (1 - t) + b[1] * t];
    ctx.save();
    ctx.globalAlpha = 0.6;
    ctx.beginPath();
    while (next.size) {
      let k = next.keys().next().value,
        ring = [];
      while (next.has(k)) {
        ring.push(vertices.get(k));
        let j = next.get(k);
        next.delete(k);
        k = j;
      }
      if (ring.length < 3) continue;
      // Edge midpoints on a run of staggered hexes lie on a straight line.
      let mid = ring.map((pt, j) => mix(pt, ring[(j + 1) % ring.length], 0.5));
      let corners = mid.filter(([x, y], j) => {
        let [u, v] = mid[(j + mid.length - 1) % mid.length],
          [s, t] = mid[(j + 1) % mid.length];
        return Math.abs((x - u) * (t - y) - (y - v) * (s - x)) > 0.001;
      });
      if (corners.length < 3) continue;
      let inset = (v, q) =>
        mix(v, q, Math.min(0.46, Math.min(W * 0.046, H * 0.038) / Math.hypot(q[0] - v[0], q[1] - v[1])));
      for (let j = 0; j < corners.length; j++) {
        let pt = corners[j],
          prev = corners[(j + corners.length - 1) % corners.length],
          after = corners[(j + 1) % corners.length];
        let start = inset(pt, prev),
          end = inset(pt, after);
        if (j === 0) ctx.moveTo(...start);
        else ctx.lineTo(...start);
        ctx.quadraticCurveTo(...pt, ...end);
      }
      ctx.closePath();
    }
    if (shoot) {
      ctx.globalAlpha = 0.94;
      ctx.fillStyle = '#ffcc8a11';
      ctx.fill('evenodd');
      ctx.lineJoin = 'round';
      ctx.lineCap = 'round';
      ctx.strokeStyle = '#25191982';
      ctx.lineWidth = 3.1;
      ctx.stroke();
      ctx.setLineDash([6, 4]);
      ctx.lineWidth = 1.65;
      ctx.strokeStyle = '#ffddbc';
      ctx.stroke();
      ctx.restore();
      return;
    }
    ctx.fillStyle = 'rgba(47,145,250,.20)';
    ctx.fill('evenodd');
    ctx.lineJoin = 'round';
    ctx.lineCap = 'round';
    ctx.lineWidth = 2.7;
    ctx.strokeStyle = '#1b78eb78';
    ctx.shadowColor = '#239cffaa';
    ctx.shadowBlur = 9;
    ctx.stroke();
    ctx.shadowBlur = 0;
    ctx.setLineDash([4, 4]);
    ctx.lineWidth = 1.35;
    ctx.strokeStyle = '#b9e8ffed';
    ctx.stroke();
    ctx.beginPath();
    for (let [a, b] of internal) {
      let x = vertices.get(a),
        y = vertices.get(b);
      ctx.moveTo(...mix(x, y, 0.23));
      ctx.lineTo(...mix(x, y, 0.77));
    }
    ctx.setLineDash([1, 5]);
    ctx.lineWidth = 0.85;
    ctx.strokeStyle = 'rgba(215,241,255,.32)';
    ctx.stroke();
    ctx.restore();
  }
  function aura(x, y, w, h, enemy) {
    let rr = Math.min(h * 0.6, w * 0.45);
    ctx.save();
    let halo = ctx.createRadialGradient(x, y, 0, x, y, rr);
    halo.addColorStop(0, enemy ? '#ff3e37a3' : '#31b5ff84');
    halo.addColorStop(0.58, enemy ? '#ff302d62' : '#36baff4f');
    halo.addColorStop(1, '#ffffff00');
    ctx.fillStyle = halo;
    ctx.fillRect(x - rr, y - rr, 2 * rr, 2 * rr);
    let u = y + h * 0.21;
    ctx.beginPath();
    ctx.ellipse(x, u, w * 0.295, h * 0.135, 0, 0, Math.PI * 2);
    ctx.lineWidth = 3.5;
    ctx.strokeStyle = enemy ? '#a50f1fbd' : '#216de1d6';
    ctx.stroke();
    ctx.lineWidth = 1.7;
    ctx.strokeStyle = enemy ? '#ff8072' : '#bcf0ff';
    ctx.stroke();
    ctx.restore();
  }
  function signet(k, x, y, n) {
    glyph(k);
    if (hexIcons[k]) ctx.drawImage(hexIcons[k], Math.round(x - n / 2), Math.round(y - n / 2), n, n);
  }
  if (anim && !anim.kind && anim.kind !== '')
    anim = tick21(sequence21(a, anim.old, anim.events, anim.path, anim.capture, anim.partner), anim.t);
  let present = all(b).filter(u => onField(u) || (anim && anim.events.some(([v]) => v === u)));
  let moves = view?.moves ?? (can && !skill ? legalMoves(b, a) : []);
  let swaps = view?.swaps ?? (can && !skill ? exchangeOptions(b, a) : []);
  // Static layer (picture, zones, tile marks, danger strips) is cached until the turn state changes.
  let cache = juiceBg21(juiceBgKey21(b, a, can, opts, anim, W, H, R), field.width, field.height);
  if (cache) {
    ctx = cache;
    ctx.setTransform(R, 0, 0, R, 0, 0);
    ctx.imageSmoothingEnabled = true;
    if (fieldPlace === b.i && fieldScene.complete && fieldScene.naturalWidth)
      ctx.drawImage(fieldScene, 0, 0, W, H);
    else {
      ctx.fillStyle = '#214337';
      ctx.fillRect(0, 0, W, H);
    }
    let paths = can && skill ? routeCells(b, a, stepsLeft(a) - 1) : moves;
    let zone = actionArea(a, moves, swaps, can ? opts : [], paths);
    if (can && zone.length > 1) drawZone(zone);
    if (can && !(skill && allySkill(a.skill)) && D(a).ranged && !a.reload && stepsLeft(a)) {
      drawZone(
        board19.filter(p => !b.land.solid.includes(p) && canReach(b, a, { pos: p })),
        true
      );
    }
    for (let p of tiles19) {
      let [x, y, w, h] = P(p),
        m = moves.find(o => o.p === p);
      if (isGate(p)) {
        // Two downward chevrons. Keep the entire cell tappable.
        ctx.save();
        let r = Math.min(w * 0.186, h * 0.39, 15);
        let glow = ctx.createRadialGradient(x, y, 0, x, y, 2 * r);
        glow.addColorStop(0, m ? '#0c597ee8' : '#10262d98');
        glow.addColorStop(0.58, m ? '#175f87a4' : '#0f26334a');
        glow.addColorStop(1, '#0e293900');
        ctx.fillStyle = glow;
        ctx.fillRect(x - 2 * r, y - 2 * r, 4 * r, 4 * r);
        ctx.lineCap = ctx.lineJoin = 'round';
        ctx.shadowBlur = m ? 6 : 3;
        ctx.shadowColor = m ? '#76e1ff' : '#06121c';
        for (let j = 0; j < 2; j++) {
          let yy = y + r * (j * 0.62 - 0.61);
          ctx.beginPath();
          ctx.moveTo(x - r, yy);
          ctx.lineTo(x - r * 0.16, yy + 0.5 * r);
          ctx.quadraticCurveTo(x, yy + 0.59 * r, x + r * 0.16, yy + 0.5 * r);
          ctx.lineTo(x + r, yy);
          ctx.strokeStyle = m ? (j ? '#e1faff' : '#8cddff') : j ? '#e2eef18c' : '#deecf055';
          ctx.lineWidth = Math.max(1.7, r * (m ? 0.245 : 0.18));
          ctx.stroke();
        }
        ctx.restore();
        continue;
      }
      let u = present.find(o => o.pos === p);
      if (!anim && u && u !== a && can && opts.includes(u)) aura(x, y, w, h, true);
      if (m) disc(x, y, m.n === 1 ? 2.35 : 1.7, '#daf3ff8b', '#407fbe7f');
      if (b.land.safe.includes(p)) signet('plate', x - w * 0.305, y, Math.min(18, h * 0.31));
      if (b.land.high.includes(p)) {
        disc(x - w * 0.305, y, 9, '#153e38', mint);
        txt(x - w * 0.305, y, '▲', 10, mint);
      }
    }
    danger22(ctx, P, b, clock21);
    ctx = main;
  }
  ctx.setTransform(1, 0, 0, 1, 0, 0);
  ctx.globalAlpha = 1;
  ctx.drawImage(JB.bg.canvas, 0, 0);
  ctx.setTransform(R, 0, 0, R, 0, 0);
  weather21(ctx, b, W, H, clock21);
  ctx.imageSmoothingEnabled = false;
  if (anim) present.sort((l, r) => Number(l === a) - Number(r === a));
  if (!anim && onField(a)) activeHex22(ctx, ...P(a.pos), a.foe, clock21);
  for (let u of present) {
    let f = anim?.events.find(z => z[0] === u),
      tar = can && opts.includes(u),
      act = u === a;
    let { x, y, w, h, pose, q, alpha, face } = state21(P, u, a, anim, f);
    if (alpha <= 0) continue;
    let shownHp = f && !anim.hit ? u.hp - f[1] : u.hp;
    let exchangeGlow = !anim && swaps.some(m => m.p === u.pos);
    let skin = u.foe ? (tar ? '#ff9286' : '#dbada6') : exchangeGlow ? '#a1f2de' : '#99deea',
      pw = Math.min(w * 0.58, 56),
      ph = h < 52 ? 14 : 16;
    let est = tar ? (view?.damage.get(u) ?? impactText(b, a, u, skill ? a.skill : '')) : '';
    let size = juiceSnap21(
        Math.floor(
          Math.min(
            w * (beast22(u.id) ? 0.88 : 0.68),
            h - ph - (tar ? 12 : 0) + (isBoss22(u) ? 6 : 0),
            beast22(u.id) ? 84 : 71
          )
        ),
        R
      ),
      sy = y - h / 2 + (tar ? 12 : 0) + (h - ph - (tar ? 12 : 0) - size) / 2 + 1;
    let py = y + h / 2 - ph - 2;
    stand22(ctx, x, py - 3, size, u, act, tar, alpha);
    if (act && !anim) activeGlow22(ctx, x, sy + size * 0.55, size, u.foe, clock21);
    if (exchangeGlow) {
      let r = Math.max(16, size * 0.78),
        cy = sy + size * 0.58;
      let glow = ctx.createRadialGradient(x, cy, 0, x, cy, r);
      glow.addColorStop(0, '#9bffe073');
      glow.addColorStop(0.59, '#80ffe854');
      glow.addColorStop(1, '#73ffe000');
      ctx.fillStyle = glow;
      ctx.fillRect(x - r, cy - r, r * 2, r * 2);
    }
    let glow = tar
      ? u.foe
        ? '#ff1a21|14'
        : '#70ffbf|14'
      : act
        ? '#7bdaff|10'
        : exchangeGlow
          ? '#88ffe1cb|8'
          : '';
    if (pose === 'run' && anim && !shade21(u)) {
      let [px, py] = P(anim.path[act ? 0 : anim.path.length - 1]);
      physical21(
        ctx,
        isMount21(u) ? 'gallop' : 'dust',
        px,
        py - 6,
        x,
        sy + size / 2,
        size,
        anim.walk,
        anim.seed
      );
    }
    if (shade21(u) && pose === 'idle') sy += Math.sin(clock21 * 3 + u.k * 1.3) * 1.65;
    if (pose === 'idle' && beast22(u.id)) q = (clock21 * 0.8 + u.k * 0.27) % 1;
    juiceUnit21(ctx, u, x, sy + size / 2, size, pose, q, face, alpha, glow, R);
    if (pose === 'idle' && (!f || anim.hit)) glint21(ctx, u, x, sy + size / 2, size, face, clock21);
    ctx.shadowBlur = 0;
    if (act && !anim) activePointer22(ctx, x, sy - 3, u.foe, clock21);
    if (f && anim.hit && !u.hp) continue;
    let hpFx = juiceHp21(u, shownHp);
    badge22(ctx, x, py, pw, ph, u.foe, act, tar, isBoss22(u), shownHp, u.max, hpFx.ghost);
    txt(x + 3, py + (ph - 4) / 2, hpFx.num, ph === 14 ? 12 : 13, ice, pw - 11);
    if (tar) {
      panel(
        x - w * 0.32,
        y - h / 2,
        w * 0.64,
        16,
        4,
        u.foe ? '#8c202a' : '#09624e',
        u.foe ? '#ffaea2' : '#89ffd9'
      );
      txt(x, y - h / 2 + 8, est, 12.5, '#ffefe7', w * 0.6);
    }

    if (anim && (f || act) && !anim.hit) continue;
    let sizeIcon = Math.min(h * 0.29, 17);
    let status = u.reload ? 'reload' : u.skill;
    if (status) {
      let ax = x + w * 0.31,
        ay = y - h * 0.06;
      signet(status, ax, ay, sizeIcon);
      if (u.cd && !u.reload) {
        disc(ax, ay, 7, '#071623cd');
        txt(ax, ay, u.cd, 10);
      }
    }
    if (statusMarks(ctx, u, { x, y, w, h, size, sy, py, R, clock: clock21, b })) continue; // fx/078
    let cnt = 0;
    for (let mark of [
      u.poison ? 'venom' : '',
      u.curse ? 'curse' : '',
      u.guard ? 'cover' : '',
      u.empowered ? 'empower' : '',
      u.bonusPower ? 'haste' : ''
    ])
      if (mark) signet(mark, x + w * 0.24 - cnt++ * 14, y + h * 0.19, 13);
  }
  if (anim) actionEffects21(ctx, P, a, anim, W, H);
}
