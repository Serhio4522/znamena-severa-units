function orbit22(C, now, left, top, width, height) {
  const { sin, cos, min, max, round, abs, PI, floor } = Math,
    t = now * 0.001;
  const seen = (x, y) => x > left - 46 && y > top - 36 && x < left + width + 46 && y < top + height + 40;
  const clamp = x => min(1, max(0, x)),
    smooth = x => clamp(x) ** 2 * (3 - 2 * clamp(x));
  const ink = '#24202b',
    cream = '#fff0c3',
    white = '#fffeef';
  const px = (color, x, y, w = 1, h = 1) => {
    C.fillStyle = color;
    C.fillRect(round(x), round(y), round(w), round(h));
  };
  function line(c, x, y, u, v, s = 1) {
    let n = max(1, round(max(abs(x - u), abs(y - v))));
    for (let i = 0; i <= n; i++) px(c, x + ((u - x) * i) / n, y + ((v - y) * i) / n, s, s);
  }
  function shade(x, y, r) {
    px('#0f201e47', x - r, y - 1, r * 2, 2);
    px('#121d2159', x - r * 0.61, y - 2, r * 1.22, 4);
  }
  function deer(x, y, index) {
    // Two short, bounding trots amid longer grazing and watchful periods.
    let p = (t + index * 6.37) % 19,
      q = p % 9.5,
      dir = p < 9.5 ? 1 : -1;
    let run = smooth((q - 5.8) / 0.21) * smooth((7.35 - q) / 0.21),
      route = smooth((q - 5.8) / 1.55);
    let u = x + round((route - 0.5) * dir * 29),
      v = y + round(1.7 * sin(index + q * 0.4));
    let graze = smooth((q - 0.3) / 1.5) * smooth((4.9 - q) / 0.77),
      stride = sin(PI * 4 * q);
    let bob = round(run * (2 + 2 * cos(PI * 4 * q))),
      step = round(4 * stride * run);
    let cold = y < 360,
      stag = index % 3 !== 1,
      fur = cold ? '#ced2dc' : '#c77d45',
      honey = cold ? '#edf9fc' : '#e9ad67',
      dark = cold ? '#746c83' : '#854a34';
    shade(u + 2, v + 1, 12 - bob * 0.7);
    C.save();
    C.translate(u, v - bob);
    C.scale(dir, 1);
    for (let k = 0; k < 4; k++) {
      let rear = k < 2,
        near = k % 2,
        hip = rear ? -6 : 4,
        foot = hip + (near ? 1 : -1) + step * (near ? 1 : -1),
        knee = rear ? hip - 2 : hip + 1;
      let lift = round(run * max(0, (near ? 1 : -1) * cos(PI * 4 * q)) * 3);
      line(ink, hip, -9, knee, -5, 2);
      line(ink, knee, -5, foot, -1 - lift, 2);
      if (near) {
        line(fur, hip, -8, knee, -5);
        line(honey, knee, -5, foot, -2 - lift);
      }
      px(ink, foot, -1 - lift, 3);
    }
    let h = round(-18 + 14 * graze + 1.1 * sin(q * 5.2) * graze + 3 * run);
    let a = round(9 + graze * 4 + run * 2);
    // Warm dappled coat, cream belly, dark hooves and white tail.
    line(ink, 3, -10, a - 2, h, 5);
    line(dark, 4, -10, a - 1, h + 1, 3);
    line(honey, 4, -10, a - 2, h + 1, 2);
    px(ink, -8, -12, 14, 7);
    px(ink, -9, -11, 16, 5);
    px(dark, -8, -11, 14, 5);
    px(fur, -7, -11, 13, 4);
    px(honey, -6, -11, 8);
    px(cream, -3, -7, 7);
    px(cream, -6, -10, 2);
    px(cream, -4, -9);
    px(cream, -2, -10);
    let tip = -13 + round(sin(t * 4.4 + index));
    line(ink, -8, -10, -11, tip, 2);
    line(cream, -8, -9, -11, tip);
    // The head, ears and branched antlers pivot with the neck.
    px(ink, a - 3, h, 7, 5);
    px(fur, a - 2, h + 1, 5, 3);
    let nose = h + round(2 + graze * 2);
    px(ink, a + 1, nose, 5, 3);
    px(honey, a + 1, nose, 4);
    px(cream, a + 2, nose + 1, 2);
    px(ink, a + 1, h + 1);
    px(white, a, h + 1);
    line(ink, a - 2, h, a - 5, h - 2, 2);
    px(honey, a - 4, h - 1, 2);
    line(ink, a + 1, h, a + 2, h - 2);
    if (stag) {
      let last = a - 3 + round(graze * 3);
      line(ink, a - 1, h, last, h - 6);
      line(ink, last, h - 6, last - 2, h - 7);
      line(ink, last, h - 4, last - 4, h - 6);
      line(ink, last, h - 4, last + 1, h - 7);
      px(cream, last - 1, h - 6);
      px(cream, last - 3, h - 6);
      px(cream, last, h - 3);
    }
    C.restore();
  }
  function nest(x, y, k) {
    // Handwoven nest and two tiny chicks. Parent flits out, lands and hops.
    px('#382b2b', x - 6, y, 13, 3);
    px('#382b2b', x - 4, y + 3, 9);
    for (let i = 0; i < 5; i++) {
      px(i % 2 ? '#c29861' : '#996843', x - 5 + i * 2, y + 1 + (i % 2), 3);
      px('#e3be80', x - 4 + i * 2, y, 2);
    }
    for (let i of [-2, 2]) {
      let h = y - 2 - (sin(t * 3 + i * 8 + k) > 0.36 ? 2 : 0);
      px(ink, x + i - 1, h, 3, y - h);
      px('#d9a362', x + i, h + 1, 2);
      px('#ffd579', x + i, h - 1, 2);
    }
    let p = (t + k * 2.15) % 11,
      dir = k % 2 ? 1 : -1;
    let f = smooth((p - 2) / 1.34) - smooth((p - 8) / 1.35),
      fly = 4 * f * (1 - f);
    let hop = p > 4 && p < 6.9 ? max(0, sin(p * 6.6)) : 0;
    let u = x + dir * round(6 + f * 16 + hop * 3),
      v = y - 2 + round(f * 16 - 15 * fly - 4 * hop);
    let wing = round(fly * 4 * sin(t * 16));
    if (f > 0.9) shade(u, v + 3 + hop * 4, 5);
    C.save();
    C.translate(u, v);
    C.scale(p < 2 || p > 6 ? -dir : dir, 1);
    px(ink, -4, -4, 8, 6);
    px(ink, -2, -6, 6, 4);
    px(ink, 0, -7, 3, 1);
    line(ink, -3, -1, -7, -3 + wing, 2);
    line('#497587', -3, -1, -6, -3 + wing);
    px('#587a86', -3, -4, 5, 5);
    px('#b83822', 0, -3, 3, 4);
    px('#ff9c4a', 1, -3, 2, 3);
    px('#ffdf97', 4, -4, 2);
    px(white, 2, -5);
    if (fly > 0.25) {
      line(ink, -1, -3, -5, -3 + wing, 3);
      line('#8db6bc', -2, -3, -5, -3 + wing);
    } else {
      px('#284153', -3, -3, 3, 2);
      px('#acc9be', -3, -3, 2);
    }
    C.restore();
  }
  function flutter(x, y, k) {
    for (let j = 0; j < 3; j++) {
      let p = t * (0.87 + 0.09 * j) + k * 5.78 + j * 1.46;
      let u = x + 15 * sin(p) + 4 * sin(4 * p),
        v = y + 8 * cos(1.7 * p) + 3 * sin(6 * p);
      let w = round(1.5 + 1.45 * sin(13 * p)),
        cool = (k + j) % 3 !== 1;
      let wing = cool ? '#62e3ee' : '#ffb047',
        tip = cool ? '#c2fff5' : '#fff3b4';
      px('#172c423d', u + 2, v + 6, 3);
      px(ink, u, v - 1, 1, 3);
      if (!w) {
        px(tip, u, v - 2);
        continue;
      }
      for (let dir of [-1, 1]) {
        let a = u + (dir > 0 ? 1 : -w);
        px(ink, a, v - 2, w, 4);
        px(wing, a, v - 1, w, 2);
        px(tip, u + dir * w, v - 2);
        px(tip, u + dir, v + 1);
      }
    }
  }
  C.save();
  let herd = [
    [1009, 1923],
    [1327, 1688],
    [521, 1261],
    [442, 857],
    [770, 1557],
    [1040, 1302],
    [669, 126],
    [1055, 746]
  ];
  let nests = [
    [1067, 1900],
    [954, 1680],
    [774, 1889],
    [702, 1542],
    [1073, 735],
    [244, 232],
    [1429, 1687]
  ];
  let blooms = [
    [400, 1881],
    [597, 1512],
    [1339, 2211],
    [1017, 439],
    [1115, 1801],
    [167, 470],
    [49, 2055],
    [341, 2248],
    [1598, 1873],
    [1627, 1698]
  ];
  for (let [list, paint] of [
    [herd, deer],
    [nests, nest],
    [blooms, flutter]
  ])
    for (let k = 0; k < list.length; k++) {
      let [x, y] = list[k];
      if (seen(x, y)) paint(x, y, k);
    }
  C.restore();
}

function soundScene21(z, a) {
  const { kind, events, moveMs, impact, speed, fallen } = z;
  const d = 1000 * speed;
  const cue = (name, ms, volume = 1) => sfx(name, { delay: ms / d, volume, enemy: a.foe });
  if (moveMs && !shade21(a)) for (let j = 0; j < moveMs - 35; j += 163) cue('step_grass', j, 0.65);
  if (!kind) return;
  const cast = {
    fire: 'fireball_cast',
    shadow: 'ghost_undead',
    holy: 'buff',
    arcane: 'summon',
    cover: 'shield_up',
    purge: 'buff',
    curse: 'ghost_undead',
    volleyMagic: 'ice_blizzard',
    venom: 'poison',
    poison: 'poison',
    drain: 'ghost_undead',
    bow: 'bow_release',
    crossbow: 'bow_release',
    volley: 'bow_release',
    strike: 'melee_swing',
    sword: 'melee_swing',
    cannon: 'cannon_fire',
    rush: 'melee_swing',
    throw: 'miss_whoosh',
    inferno: 'roar_dragon',
    blizzard: 'ice_blizzard',
    quake: 'explosion_big',
    miasma: 'roar_hydra',
    talon: 'roar_gryphon',
    rebirth: 'summon'
  };
  if (cast[kind]) cue(cast[kind], moveMs);
  // Schedule physical impacts in advance. The mixer suppresses duplicate Juice aliases.
  if (events.some(([, n]) => n < 0)) {
    const hit = {
      fire: 'fireball_impact',
      cannon: 'cannonball_impact',
      sword: 'sword_clash',
      strike: 'armor_hit',
      rush: 'blunt_hit',
      bow: 'arrow_impact',
      throw: 'arrow_impact',
      crossbow: 'arrow_impact',
      volley: 'arrow_impact',
      arcane: 'lightning_strike'
    };
    if (hit[kind] || typeof Juice === 'undefined') cue(hit[kind] || 'flesh_hit', impact);
  } else if (typeof Juice === 'undefined') cue(kind === 'heal' ? 'heal' : 'shield_block', impact);
  if (fallen) cue('death_fall', impact + 85);
}
function march21(ctx, x, y, u, now) {
  let foot = 'idle',
    q = 0,
    flip = false,
    air = shade21(u);
  if (travel) {
    let [vx, vy] = travelPoint(travel, Math.min(travel.cost, travel.elapsed + 0.62)),
      [px, py] = travelPoint(travel, Math.max(0, travel.elapsed - 0.62));
    if (Math.abs(vx - px) > 1.3) travel.left21 = vx < px;
    flip = !!travel.left21;
    foot = 'run';
    q = ((now - travel.start) / 383) % 1;
    let idx = Math.floor((now - travel.start) / 191.5);
    if (!air && travel.foot21 !== idx) {
      travel.foot21 = idx;
      if (typeof Juice === 'undefined') sfx('footstep_road', { volume: 0.65 });
    }
    if (!air) physical21(ctx, isMount21(u) ? 'gallop' : 'dust', px, py - 20, x, y - 20, 44, q, 3);
    else sheet21(ctx, 'energy-orb', x, y - 8, 20, q, 0.44);
  }
  drawUnit21(
    ctx,
    u.id,
    x,
    y - 20 + Math.sin(now * (air ? 0.005 : 0.003)) * (air ? 2 : 0.72),
    46,
    foot,
    q,
    flip
  );
}
