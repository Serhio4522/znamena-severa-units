const magical21 = k =>
  !!skill22(k) ||
  [
    'fire',
    'holy',
    'arcane',
    'curse',
    'purge',
    'cover',
    'shadow',
    'volleyMagic',
    'drain',
    'heal',
    'poison',
    'venom'
  ].includes(k);
const norm21 = n => Math.min(1, Math.max(0, n));
function sequence21(a, old, events, path, capture, partner, s = '', fast = false) {
  let kind = events.length || s ? style21(a, s) : '',
    moving = path.length > 1,
    spell = magical21(kind),
    fallen = events.some(([v]) => v.hp <= 0);
  let moveMs = moving ? (partner ? 336 : (isMount21(a) ? 145 : 197) * (path.length - 1) + 55) : 0;
  let fxMs = kind
    ? kind === 'poison'
      ? 555
      : spell || kind === 'cannon'
        ? 800
        : kind === 'sword'
          ? 495
          : 639
    : 0;
  let impact = moveMs + 0.56 * fxMs,
    total = Math.max(150, moveMs + fxMs, kind ? impact + (fallen ? 620 : 320) : 0);
  let speed = fast ? SETTINGS.autoSpeed : SETTINGS.battleSpeed,
    ms = Math.round(total / speed);
  return {
    old,
    path,
    capture,
    partner,
    events,
    kind,
    spell,
    moveMs,
    impact,
    total,
    ms,
    fxMs,
    fallen,
    speed,
    seed: old * 7 + (a.k || 0) * 13 + (a.foe ? 195 : 16)
  };
}
function tick21(scene, t) {
  let now = scene.total * t;
  return {
    ...scene,
    t,
    now,
    walk: scene.moveMs ? norm21(now / scene.moveMs) : 1,
    phase: scene.fxMs ? norm21((now - scene.moveMs) / scene.fxMs) : 0,
    hit: now >= scene.impact,
    after: norm21((now - scene.impact) / Math.max(1, scene.total - scene.impact))
  };
}
function state21(P, u, a, anim, f) {
  let [x, y, w, h] = P(u.pos),
    pose = 'idle',
    q = 0,
    alpha = 1,
    face = u.foe,
    act = a === u;
  if (anim) {
    let { walk, path, events, capture, phase, after, hit, kind, partner, spell } = anim;
    let moving = (act || partner === u) && path.length > 1 && walk < 1;
    if (moving) {
      if (!act) path = path.slice().reverse();
      let z = juiceWalk21(walk, path.length) * (path.length - 1),
        k = Math.min(path.length - 2, Math.floor(z)),
        p = z - k;
      let [px, py] = P(path[k]),
        [tx, ty] = P(path[k + 1]);
      q = (z * (isMount21(u) ? 1 : 1.13)) % 1;
      pose = 'run';
      x = px + (tx - px) * p;
      y = py + (ty - py) * p - 2 * Math.abs(Math.sin(q * 2 * Math.PI));
      face = px === tx ? u.foe : px > tx;
      if (partner) {
        let [ox, oy] = P(path[0]),
          [ex, ey] = P(path[path.length - 1]);
        let offset =
          (Math.sin(Math.PI * walk) * Math.min(h * 0.29, w * 0.204)) /
          Math.max(1, Math.hypot(ex - ox, ey - oy));
        x += (ey - oy) * offset;
        y -= (ex - ox) * offset;
      }
    } else if (act && kind && kind !== 'poison') {
      let [sx, sy] = P(path[path.length - 1]),
        [tx, ty] = P(events[0]?.[0].pos ?? events.misses?.[0] ?? a.pos);
      face = Math.abs(sx - tx) < 1 ? a.foe : sx > tx;
      pose = spell && kind !== 'venom' ? 'cast' : 'attack';
      q = phase;
      if (reachOf(D(a)) === 1 && events[0]?.[1] <= 0 && (!skill22(kind) || capture)) {
        let lean = 0.31 * Math.sin(Math.PI * norm21((phase - 0.15) / 0.82));
        if (capture && hit) lean = 0.31 + 0.69 * norm21((after - 0.13) / 0.72);
        x = sx + (tx - sx) * lean;
        y = sy + (ty - sy) * lean;
        if (capture && after > 0.27) {
          pose = 'run';
          q = norm21((after - 0.27) / 0.6);
        }
      } else if (!spell || kind === 'venom') q = norm21(phase * 1.52);
    }
    if (f && f[1] <= 0 && hit) {
      let dead = u.hp <= 0,
        [ax, ay] = P(path[path.length - 1]),
        r = Math.sin(Math.PI * norm21(after * (dead ? 1.7 : 1.3)));
      let dist = Math.max(8, Math.hypot(ax - x, ay - y));
      x += ((x - ax) * r * 7) / dist;
      y += ((y - ay) * r * 7) / dist;
      pose = dead ? 'fall' : 'hurt';
      q = norm21(after * (dead ? 1.4 : 1.25));
      if (dead) alpha = 1 - norm21((after - 0.29) / 0.57);
    }
  }
  return juiceState21({ x, y, w, h, pose, q, alpha, face }, u, a, anim);
}
function actionEffects21(ctx, P, a, scene, W, H) {
  let { kind, events, phase, after, hit, seed, path, spell } = scene;
  if (!kind) return;
  let [sx, sy, w, h] = P(path[path.length - 1]),
    size = Math.max(22, Math.min(w * 0.71, h - 15, 71));
  sy -= 6;
  let strike = kind === 'drain' ? events.filter(([, diff]) => diff <= 0) : events;
  // Draw unoccupied hexes first, without creating combatants, damage or block labels.
  if (skill22(kind) && phase > 0 && phase < 1) {
    const misses = events.misses || [];
    if (!misses.length && !events.length && kind === 'rebirth') {
      magic22(ctx, kind, sx, sy, sx, sy, size, phase, seed);
    }
    for (const p of new Set(misses)) {
      if (!board19.includes(p) || events.some(([u]) => u.pos === p)) continue;
      const [mx, my] = P(p);
      ctx.save();
      ctx.globalAlpha *= events.length ? 0.71 : 0.88;
      magic22(ctx, kind, sx, sy, mx, my - 6, size, phase, seed + (p + 1) * 137);
      ctx.restore();
    }
  }
  for (let [i, [unit, diff]] of strike.entries()) {
    let [tx, ty] = P(unit.pos);
    ty -= 6;
    ctx.save();
    if (phase < 1) {
      if (skill22(kind)) magic22(ctx, kind, sx, sy, tx, ty, size, phase, seed + i * 31);
      else if (spell) magic21(ctx, kind, sx, sy, tx, ty, size, phase, seed + i * 31);
      else physical21(ctx, kind, sx, sy, tx, ty, size, phase, seed + i * 31);
      if (kind === 'arcane' || kind === 'volleyMagic')
        sheet21(ctx, 'lightning-strike', tx, ty - size * 0.39, size * 1.63, (phase - 0.4) / 0.55, 0.91);
      if (kind === 'fire')
        sheet21(
          ctx,
          'fireball',
          sx + (tx - sx) * norm21((phase - 0.13) / 0.43),
          sy + (ty - sy) * norm21((phase - 0.13) / 0.43),
          size * 0.74,
          (phase - 0.13) / 0.43
        );
      if (kind === 'heal' || kind === 'purge')
        sheet21(ctx, 'healing-aura', tx, ty, size * 1.28, (phase - 0.25) / 0.75, 0.65);
      if (kind === 'cover') sheet21(ctx, 'shield-bubble', tx, ty, size * 1.27, phase, 0.7);
      if (kind === 'poison' || kind === 'venom')
        sheet21(ctx, 'poison-cloud', tx, ty, size * 1.35, (phase - 0.37) / 0.63, 0.69);
      if (kind === 'shadow') sheet21(ctx, 'portal', sx, sy, size * 1.3, phase, 0.52);
    }
    if (hit && diff <= 0 && kind !== 'cover') {
      if (!spell || diff === 0)
        physical21(ctx, diff === 0 ? 'block' : 'hit', sx, sy, tx, ty, size, after, seed + i);
      if (unit.hp <= 0) {
        if (shade21(unit)) sheet21(ctx, 'teleport', tx, ty, size * 1.7, after, 0.65);
        physical21(ctx, shade21(unit) ? 'soul' : 'death', sx, sy, tx, ty, size, after, seed + i);
      }
    }
    ctx.restore();
  }
  if (!hit || kind === 'cover' || Juice) return; // numbers are drawn by juiceImpact21
  for (let [unit, diff] of events) {
    let [x, y] = P(unit.pos);
    y = Math.max(13, y - size * (unit.hp ? 0.47 : 0.79) - after * size * 0.61);
    if (!unit.hp && y <= 16) x += x > W / 2 ? -24 : 24;
    let n = diff === 0 ? '×' : sign(diff);
    ctx.save();
    ctx.globalAlpha = 1 - norm21((after - 0.71) / 0.29);
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.font =
      '900 ' +
      Math.round(Math.min(20, h * 0.25) * (1 + 0.25 * Math.sin(norm21(after * 2) * Math.PI))) +
      'px sans-serif';
    ctx.lineWidth = 4;
    ctx.lineJoin = 'round';
    ctx.strokeStyle = '#131325';
    ctx.strokeText(n, x, y);
    ctx.fillStyle = diff > 0 ? '#99ffd5' : diff === 0 ? '#d3eeff' : '#fff0c8';
    ctx.fillText(n, x, y);
    ctx.restore();
  }
}
function animateStep(a, old, path) {
  animateCombat(a, old, [], true, path, false);
}
function animateCombat(
  a,
  old,
  events,
  stepOnly = false,
  path = [old],
  capture = false,
  partner = null,
  s = ''
) {
  let b = B,
    seq = ++hexSeq,
    scene = sequence21(a, old, events, path, capture, partner, s, auto),
    real = juicePlan21(scene, a, b),
    start = Juice.sync(),
    struck = false;
  scene.base21 = performance.now() * 0.001;
  sceneUntil21 = performance.now() + real;
  soundScene21(scene, a);
  let loop = () => {
    if (B !== b || seq !== hexSeq) return;
    let now = Juice.sync();
    if (!struck && scene.kind && (now - start) * (scene.total / scene.ms) >= scene.impact) {
      struck = true;
      juiceImpact21(scene, a, b);
      now = Juice.sync();
    }
    let t = norm21((now - start) / scene.ms);
    if (t === 1) {
      if (stepOnly) paintTurn(b, a, true);
      else paintBattle(b, a, false, [], tick21(scene, 1));
      return;
    }
    paintBattle(b, a, false, [], tick21(scene, t));
    requestAnimationFrame(loop);
  };
  requestAnimationFrame(loop);
  return real;
}
let fieldTime21 = 0,
  sceneUntil21 = 0,
  restFrame21 = 0;
function watch21(now) {
  if (juiceWatch21(now)) return;
  if (
    !B ||
    !B.started ||
    locked ||
    auto ||
    document.hidden ||
    !overlay.hidden ||
    $('battle').hidden ||
    now < sceneUntil21 ||
    now - restFrame21 < juiceIdleGap21() ||
    !actor() ||
    gesture
  )
    return;
  restFrame21 = now;
  fieldTime21 = now * 0.001;
  let a = actor(),
    can = !a.foe,
    t0 = performance.now();
  paintTurn(B, a, can);
  JB.paintCost = JB.paintCost * 0.9 + (performance.now() - t0) * 0.1;
}
function weather21(ctx, b, w, h, time) {
  let season = b.land.type,
    frost = season === 'snow' || b.i === 37 || b.i === 38,
    water = season === 'bridge',
    marsh = season === 'marsh' || season === 'ruin',
    leaf = season === 'forest' || season === 'field';
  ctx.save();
  for (let j = 0; j < (frost ? 51 : 17); j++) {
    let t = time * ((j % 3) + 2) * 0.24 + j * 11.87,
      x = ((j * 0.618033) % 1) * w + Math.sin(j + t) * 9,
      y = ((((j * 0.754878 + (marsh ? -0.034 : water ? 0.005 : frost ? 0.126 : 0.043) * t) % 1) + 1) % 1) * h;
    let u = Math.floor(x),
      v = Math.floor(y);
    if (water && (u < w * 0.175 || u > w * 0.82 || v < h * 0.3 || v > h * 0.64)) continue;
    if (water && u > w * 0.334 && u < w * 0.664) continue;
    ctx.globalAlpha = (0.52 + 0.42 * Math.cos(t * 2)) * (frost ? 0.65 : water ? 0.48 : 0.76);
    ctx.fillStyle = frost ? '#f5fcff' : water ? '#bce3f7' : marsh ? '#7afcd9' : leaf ? '#efc477' : '#fff4cd';
    ctx.fillRect(u, v, water ? 5 + (j % 4) : 1 + (j % 2), water ? 1 : 1 + (j % 2));
    if (marsh || leaf) {
      ctx.globalAlpha *= 0.24;
      ctx.fillRect(u - 1, v - 1, 4, 4);
    }
  }
  ctx.restore();
}
function glint21(g, u, x, y, size, face, time) {
  if (!arcane(D(u)) && !u.poison && !u.curse && !u.guard) return;
  let offset = (u.foe ? 1 : 5) + u.k * 2.7;
  g.save();
  g.fillStyle = u.poison
    ? '#abf133'
    : u.curse
      ? '#ff8bdf'
      : u.guard
        ? '#9aeaff'
        : shade21(u)
          ? '#99f1ff'
          : D(u).pic === 'prelate'
            ? '#ffeda1'
            : '#fff7fd';
  for (let i = 0; i < 4; i++) {
    let phi = (time * 0.83 + offset + 0.25 * i) % 1;
    let dx = Math.round(
        x + (face ? -1 : 1) * size * (0.32 + 0.105 * Math.sin(time * 1.7 + i * 2.4 + offset))
      ),
      dy = Math.round(y - size * (0.37 * phi + 0.03));
    g.globalAlpha = Math.sin(Math.PI * phi) * 0.88;
    g.fillRect(dx, dy, 1.5, 1.5);
    if (phi > 0.41 && phi < 0.59) {
      g.globalAlpha *= 0.53;
      g.fillRect(dx - 1.5, dy, 4.5, 1.5);
      g.fillRect(dx, dy - 1.5, 1.5, 4.5);
    }
  }
  g.restore();
}

// SpritePilot, CC0 1.0, https://spritepilot.com/free-game-assets/sound-effects
// SpritePilot, CC0 1.0, https://spritepilot.com/free-game-assets/magic
