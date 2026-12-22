// Battle movement, damage effects, turn banners and transitions.
// Hooks live in battle/070-animation, battle/160-field, battle/350-rules and battle/380-ui.
const JB = {
  hp: new WeakMap(),
  flash: new WeakMap(),
  intro: null,
  outro: null,
  lastSide: '',
  lastActor: null,
  bg: { key: '', canvas: null },
  glow: new WeakMap(),
  white: new WeakMap(),
  paintCost: 0
};
// Device pixel ratio for the battle canvas (was a fixed 2x).
function juiceDpr21() {
  return Math.min(2, Math.max(1, window.devicePixelRatio || 1));
}
// Eased progress along a hex path: smooth start and stop, same average speed.
function juiceWalk21(walk, n) {
  if (n <= 2) return Ease.inOutSine(walk);
  return Ease.trapezoid(walk, 0.5 / (n - 1), 0.6 / (n - 1));
}
// Centre of a hex in #app coordinates (for the overlay canvas).
function juicePoint21(pos) {
  let arena = $('arena'),
    r = Juice.rel(arena),
    w = Math.max(280, arena.clientWidth),
    h = Math.max(260, arena.clientHeight),
    g = hexGeom(pos);
  return { x: r.x + g.x * w, y: r.y + g.y * h, w: g.w * w, h: g.h * h };
}
const juicePalettes21 = {
  steel: ['#fff7d6', '#ffd463', '#ffffff', '#ffe9a8'],
  blood: ['#d9584f', '#a3263a', '#ff7a5c'],
  bone: ['#e8e2cf', '#b9b3a0', '#8e8a7d'],
  wood: ['#c9a06b', '#7d5a36', '#e6c38c'],
  fire: ['#ffb347', '#ff6a2b', '#ffe08a', '#ff3d2b'],
  arcane: ['#bfe9ff', '#7ac8ff', '#ffffff', '#a6e2ff'],
  shadow: ['#c59bff', '#7b4bd1', '#ff8bdf', '#e6d1ff'],
  holy: ['#ffeda1', '#fff7d6', '#ffd463'],
  heal: ['#8ed996', '#c8ffd0', '#4fc06a'],
  poison: ['#abf133', '#5fbf3a', '#e2ff9a'],
  frost: ['#d6edeb', '#a6e2d4', '#ffffff'],
  smoke: ['#6b6b72', '#9a9aa3', '#4c4c55'],
  block: ['#d3eeff', '#8fb4cc', '#ffffff'],
  mint: ['#72cebd', '#a6e2d4', '#ffd463', '#ffffff'],
  soul: ['#99f1ff', '#d6fbff', '#6fd3ff']
};
function juiceKindFx21(kind) {
  if (['fire'].includes(kind)) return { pal: 'fire', p: 'sq', lift: -60, g: -40, sfx: 'hit-fire' };
  if (['arcane', 'volleyMagic', 'volley'].includes(kind) && kind !== 'volley')
    return { pal: 'arcane', p: 'spark', g: 120, sfx: 'hit-magic' };
  if (['shadow', 'curse', 'drain'].includes(kind))
    return { pal: 'shadow', p: 'sq', lift: -30, g: -30, sfx: 'hit-shadow' };
  if (['holy', 'purge', 'heal', 'rebirth'].includes(kind))
    return { pal: 'holy', p: 'star', g: -60, sfx: 'hit-holy' };
  if (['poison', 'venom'].includes(kind)) return { pal: 'poison', p: 'sq', g: -50, sfx: 'hit-poison' };
  if (['bow', 'crossbow', 'throw', 'volley'].includes(kind))
    return { pal: 'wood', p: 'sq', g: 360, sfx: 'hit-arrow' };
  if (kind === 'cannon') return { pal: 'steel', p: 'spark', g: 200, sfx: 'hit-cannon', heavy: true };
  if (kind === 'cover') return { pal: 'frost', p: 'star', g: -20, sfx: 'shield-up' };
  return { pal: 'steel', p: 'spark', g: 260, sfx: 'hit' };
}
// Impacts use the original scene clock, without pausing or moving the viewport.
function juicePlan21(scene, a, b) {
  const hits = scene.events.filter(([, delta]) => delta < 0);
  const kill = hits.some(([u]) => u.hp <= 0);
  scene.juice = {
    kill,
    last: kill && result(b) !== 0,
    crit: hits.some(([u, d]) => -d >= 0.25 * Math.max(1, u.max || u.hp - d)),
    boss: isBoss22(a) || hits.some(([u]) => isBoss22(u))
  };
  return scene.ms;
}
// Fired once when the scene clock crosses the impact frame.
function juiceImpact21(scene, a, b) {
  let plan = scene.juice || {},
    fx = juiceKindFx21(scene.kind),
    from = juicePoint21(scene.path[scene.path.length - 1]);
  if (plan.last) Juice.flash('#ffffff', 0.45, 240);
  else if (plan.crit && !a.foe) Juice.flash('#fff6d8', 0.18, 140);
  else if (a.foe && scene.events.some(([u, d]) => d < 0 && !u.foe)) Juice.flash('#ff3030', 0.1, 160);
  let sfxDone = false;
  scene.events.forEach(([u, diff], i) => {
    let p = juicePoint21(u.pos),
      cx = p.x,
      cy = p.y - p.h * 0.18,
      dir = Math.atan2(cy - from.y, cx - from.x),
      ratio = diff < 0 ? -diff / Math.max(1, u.max || 1) : 0,
      dead = u.hp <= 0,
      fan = (i - (scene.events.length - 1) / 2) * 22;
    if (Math.abs(cx - from.x) < 2 && Math.abs(cy - from.y) < 2) dir = -Math.PI / 2;
    // particles by damage type
    if (diff < 0) {
      let n = Math.round(8 + 14 * Math.min(1, ratio * 2));
      Juice.burst(cx, cy, n, {
        colors: juicePalettes21[fx.pal],
        kind: fx.p,
        dir,
        spread: fx.p === 'spark' ? 1.5 : 2.4,
        speed: 150 + 140 * ratio,
        g: fx.g,
        lift: fx.lift,
        size: fx.p === 'spark' ? 2 : 2.5,
        life: 460
      });
      if (fx.pal === 'steel' || fx.pal === 'wood') {
        let gore = undead(D(u)) ? 'bone' : 'blood';
        if (!shade21(u))
          Juice.burst(cx, cy, Math.round(4 + 8 * ratio), {
            colors: juicePalettes21[gore],
            dir,
            spread: 1.2,
            speed: 110,
            g: 420,
            size: 2,
            life: 520
          });
      }
      if (fx.heavy)
        Juice.burst(cx, cy, 10, {
          colors: juicePalettes21.smoke,
          speed: 50,
          g: -30,
          drag: 1.5,
          size: 4,
          grow: 6,
          life: 900
        });
      Juice.ring(cx, cy, 6, {
        color: plan.crit ? '#ffd463' : '#fff7d6',
        grow: 22 + 20 * ratio,
        life: 260,
        width: 3
      });
    } else if (diff === 0 && scene.kind !== 'cover' && !['heal', 'purge', 'rebirth'].includes(scene.kind)) {
      Juice.burst(cx, cy, 8, {
        colors: juicePalettes21.block,
        kind: 'spark',
        dir: dir + Math.PI,
        spread: 1.8,
        speed: 160,
        g: 200,
        life: 320
      });
      Juice.ring(cx, cy, 8, { color: '#d3eeff', grow: 18, life: 240 });
    } else if (diff > 0 || scene.kind === 'cover') {
      Juice.burst(cx, cy + 8, 10, {
        colors: scene.kind === 'cover' ? juicePalettes21.frost : juicePalettes21.heal,
        kind: 'star',
        dir: -Math.PI / 2,
        spread: 1.2,
        speed: 70,
        g: -80,
        size: 3,
        life: 800
      });
    }
    if (dead) {
      let soul = shade21(u) || undead(D(u));
      Juice.burst(cx, cy, 16, {
        colors: soul ? juicePalettes21.soul : juicePalettes21.blood.concat(juicePalettes21.bone),
        speed: 170,
        g: soul ? -120 : 380,
        size: 3,
        life: 620
      });
      // dust when the body finishes falling
      let speed = scene.ms ? scene.total / scene.ms : 1,
        late = ((scene.total - scene.impact) * 0.55) / speed;
      Juice.burst(cx, p.y + p.h * 0.18, 12, {
        colors: ['#c8b48a', '#8f7d5a', '#e6d9b8'],
        dir: -Math.PI / 2,
        spread: 2.6,
        speed: 70,
        g: 120,
        size: 3,
        grow: 3,
        life: 700,
        delay: late
      });
      if (soul)
        Juice.burst(cx, cy, 8, {
          colors: juicePalettes21.soul,
          kind: 'star',
          dir: -Math.PI / 2,
          spread: 0.6,
          speed: 60,
          g: -90,
          size: 3,
          life: 1200,
          delay: late * 0.5
        });
    }
    // floating number
    let txt = diff === 0 ? (scene.kind === 'cover' ? '' : '×') : diff > 0 ? '+' + diff : String(diff),
      big = diff < 0 && (ratio >= 0.25 || dead);
    if (txt) {
      if (big && !dead) txt += '!';
      Juice.text(cx + fan, p.y - p.h * 0.42, txt, {
        size: diff === 0 ? 24 : diff > 0 ? 26 : dead ? 34 : big ? 32 : u.foe ? 27 : 26,
        color:
          diff === 0
            ? '#d3eeff'
            : diff > 0
              ? '#8ed996'
              : dead
                ? '#ff4b3a'
                : big
                  ? '#ffd463'
                  : u.foe
                    ? '#ff7a5c'
                    : '#ff9a8a',
        vx: (i % 2 ? -1 : 1) * (22 + 14 * ((u.pos * 7) % 3)),
        vy: -190,
        g: 330,
        life: big ? 1150 : 950,
        real: false,
        pop: big ? 1.5 : 1.3
      });
    }
    if (!sfxDone) {
      sfxDone = true;
      let name =
        diff > 0
          ? 'heal'
          : diff === 0
            ? scene.kind === 'cover'
              ? 'shield-up'
              : 'block'
            : plan.last
              ? 'hit-final'
              : dead
                ? 'kill'
                : big
                  ? 'hit-crit'
                  : fx.sfx;
      Juice.sfx(name, { kind: scene.kind, boss: !!plan.boss, foe: !!a.foe, ratio });
      if (dead && name !== 'kill') Juice.sfx('kill', { boss: isBoss22(u) });
      if (plan.boss && diff < 0) Juice.sfx('hit-boss', { ratio });
    }
  });
  if (scene.events.some(([u, d]) => d < 0 && !u.foe)) Juice.haptic(30);
  else if (plan.kill) Juice.haptic(25);
  else if (scene.events.some(([, d]) => d < 0)) Juice.haptic(15);
}
// Wind-up: pull back from the target before the strike (phase 0..0.32), then snap forward.
function juiceWindup21(phase, sx, sy, tx, ty) {
  let d = Math.hypot(tx - sx, ty - sy) || 1,
    back = phase < 0.3 ? Ease.outCubic(phase / 0.3) : phase < 0.4 ? 1 - Ease.inCubic((phase - 0.3) / 0.1) : 0;
  return [(-(tx - sx) / d) * 4 * back, (-(ty - sy) / d) * 4 * back - 1.5 * back];
}
// Post-process a unit's state: wind-up, intro drop, outro hop, idle bob.
function juiceState21(st, u, a, anim) {
  let now = performance.now();
  if (
    anim &&
    a === u &&
    anim.kind &&
    anim.kind !== 'poison' &&
    !anim.hit &&
    anim.walk >= 1 &&
    anim.phase < 0.42
  ) {
    let t = anim.events[0]?.[0];
    if (t && t !== u) {
      let g = hexGeom(t.pos),
        h = hexGeom(u.pos),
        [dx, dy] = juiceWindup21(anim.phase, h.x, h.y * 1.4, g.x, g.y * 1.4);
      st.x += dx;
      st.y += dy;
    }
  }
  if (JB.intro) {
    let k = juiceIntroDelay21(u),
      t = (now - JB.intro.t0 - k) / 380;
    if (t < 0) st.alpha = 0;
    else if (t < 1) {
      st.y -= (1 - Ease.outBack(t, 2.2)) * (u.foe ? 30 : -24) * (isBoss22(u) ? 2.4 : 1);
      st.alpha *= Math.min(1, t * 2.2);
    }
  }
  if (JB.outro && JB.outro.win && !u.foe && onField(u)) {
    let t = ((now - JB.outro.t0 - 180 - u.k * 60) % 640) / 640;
    if (now - JB.outro.t0 > 180 + u.k * 60) st.y -= Math.round(Math.sin(Math.PI * Math.max(0, t)) * 8);
  }
  if (st.pose === 'idle' && !shade21(u) && !Juice.reduced()) {
    let ph = now * 0.0024 + u.k * 1.7 + (u.foe ? 2.1 : 0);
    st.y += Math.round(Math.sin(ph) * 2) / 2 - 0.5;
  }
  return st;
}
function juiceIntroDelay21(u) {
  let row = row19(u.pos),
    order = u.foe ? row : 5 - row;
  return (JB.intro ? JB.intro.drop : 0) + Math.max(0, order) * 85 + (u.foe ? 40 : 0) + column19(u.pos) * 12;
}
// HP shown on a badge: the number ticks, a white ghost segment drains after the real bar.
function juiceHp21(u, hp) {
  let now = Juice.time,
    s = JB.hp.get(u);
  if (!s) {
    s = { from: hp, to: hp, t0: 0, gFrom: hp, gt0: 0 };
    JB.hp.set(u, s);
  }
  let cur = s.from + (s.to - s.from) * Ease.outCubic(Math.min(1, (now - s.t0) / 380)),
    gCur = s.gFrom + (s.to - s.gFrom) * Ease.inOutSine(Math.min(1, Math.max(0, (now - s.gt0) / 480)));
  if (hp !== s.to) {
    if (hp < s.to) {
      s.gFrom = Math.max(gCur, cur);
      s.gt0 = now + 260;
      JB.flash.set(u, performance.now() + 130);
    } else {
      s.gFrom = hp;
    }
    s.from = cur;
    s.to = hp;
    s.t0 = now;
    cur = s.from;
    gCur = s.gFrom;
  }
  return { num: Math.round(cur), ghost: Math.max(hp, gCur) };
}
// Pixel-crisp sprite size: an integer number of device pixels per sprite pixel when close enough.
function juiceSnap21(size, R) {
  let k = (size * R) / 64,
    kk = Math.round(k);
  if (kk >= 1 && kk * 64 <= size * R * 1.12 && kk * 64 >= size * R * 0.86) return (kk * 64) / R;
  return size;
}
// Draw a unit: crisp placement, cached glow instead of per-frame shadowBlur, white hit flash.
function juiceUnit21(ctx, u, x, y, size, pose, q, face, alpha, glow, R) {
  let pic = canvasUnit21(u.id, pose, q),
    sz = Math.round(size * R) / R,
    px = Math.round((x - sz / 2) * R) / R,
    py = Math.round((y - sz / 2) * R) / R;
  ctx.save();
  ctx.imageSmoothingEnabled = false;
  ctx.globalAlpha *= alpha;
  if (glow && pose === 'idle') {
    let key = glow + ':' + Math.round(sz * R) + ':' + (face ? 1 : 0),
      m = JB.glow.get(pic);
    if (!m) JB.glow.set(pic, (m = new Map()));
    let c = m.get(key);
    if (!c) {
      let [color, blur] = glow.split('|'),
        pad = Math.ceil(+blur * 2);
      c = document.createElement('canvas');
      c.width = c.height = Math.ceil((sz + pad * 2) * R);
      let g = c.getContext('2d');
      g.imageSmoothingEnabled = false;
      g.setTransform(R, 0, 0, R, 0, 0);
      g.shadowColor = color;
      g.shadowBlur = +blur * R;
      g.translate(pad + sz / 2, pad + sz / 2);
      if (face) g.scale(-1, 1);
      g.drawImage(pic, -sz / 2, -sz / 2, sz, sz);
      c.pad = pad;
      if (m.size > 12) m.delete(m.keys().next().value);
      m.set(key, c);
    }
    ctx.drawImage(c, px - c.pad, py - c.pad, c.width / R, c.height / R);
  } else {
    ctx.translate(px + sz / 2, py + sz / 2);
    if (face) ctx.scale(-1, 1);
    ctx.drawImage(pic, -sz / 2, -sz / 2, sz, sz);
  }
  ctx.restore();
  let until = JB.flash.get(u);
  if (until && Juice.flashOn()) {
    let left = until - performance.now();
    if (left > 0) {
      let w = JB.white.get(pic);
      if (!w) {
        w = document.createElement('canvas');
        w.width = w.height = 64;
        let g = w.getContext('2d');
        g.drawImage(pic, 0, 0);
        g.globalCompositeOperation = 'source-in';
        g.fillStyle = '#ffffff';
        g.fillRect(0, 0, 64, 64);
        JB.white.set(pic, w);
      }
      ctx.save();
      ctx.imageSmoothingEnabled = false;
      ctx.globalAlpha *= alpha * Math.min(1, left / 70);
      ctx.translate(px + sz / 2, py + sz / 2);
      if (face) ctx.scale(-1, 1);
      ctx.drawImage(w, -sz / 2, -sz / 2, sz, sz);
      ctx.restore();
    } else JB.flash.delete(u);
  }
}
// Static battle layer cache (field picture, zones, tile marks, danger strips).
function juiceBg21(key, w, h) {
  let bg = JB.bg;
  if (!bg.canvas) bg.canvas = document.createElement('canvas');
  if (bg.canvas.width !== w || bg.canvas.height !== h) {
    bg.canvas.width = w;
    bg.canvas.height = h;
    bg.key = '';
  }
  if (bg.key === key) return null;
  bg.key = key;
  let g = bg.canvas.getContext('2d');
  g.setTransform(1, 0, 0, 1, 0, 0);
  g.clearRect(0, 0, w, h);
  return g;
}
function juiceBgKey21(b, a, can, opts, anim, W, H, R) {
  let ids = all(b);
  return [
    W,
    H,
    R,
    b.i,
    fieldScene && fieldScene.complete ? fieldScene.naturalWidth : 0,
    anim ? 1 : 0,
    can ? 1 : 0,
    skill ? 1 : 0,
    ids.map(u => (onField(u) ? u.pos : 'x')).join('.'),
    ids.indexOf(a),
    stepsLeft(a),
    a.reload ? 1 : 0,
    opts.map(u => ids.indexOf(u)).join('.'),
    b.warning22 ? b.warning22.id + ':' + b.warning22.tiles.join('.') : ''
  ].join('|');
}
// Called from watch21 every frame: repaint during intro/outro and keep idle at display rate.
function juiceWatch21(now) {
  if (!B || !B.started || document.hidden || $('battle').hidden) return false;
  if ((JB.intro || JB.outro) && now >= sceneUntil21 && actor()) {
    let a = actor();
    fieldTime21 = now * 0.001;
    paintBattle(B, a, false, []);
    if (JB.intro && now - JB.intro.t0 > JB.intro.ms) juiceIntroEnd21();
    return true;
  }
  return false;
}
function juiceIdleGap21() {
  return JB.paintCost > 9 ? 33 : 0;
}
// Turn banner when the side to act changes.
function juiceTurn21(a) {
  if (!B || !a) return;
  let side = a.foe ? 'foe' : 'team';
  if (a !== JB.lastActor && !JB.intro) {
    let p = juicePoint21(a.pos);
    Juice.ring(p.x, p.y + p.h * 0.2, 10, {
      color: a.foe ? '#ff7a5c' : '#a6ffe5',
      grow: 26,
      life: 420,
      width: 2
    });
  }
  JB.lastActor = a;
  if (side === JB.lastSide || auto || JB.intro || JB.outro) {
    JB.lastSide = side;
    return;
  }
  JB.lastSide = side;
  Juice.banner(
    '<b>' + (a.foe ? 'Ход врага' : 'Ваш ход') + '</b>',
    'jTurn ' + (a.foe ? 'foe' : 'team'),
    900,
    $('battle')
  );
  Juice.sfx(a.foe ? 'turn-enemy' : 'turn-player');
}
// Intro: VS card, then units drop in row by row. Gameplay is locked until it ends.
function juiceIntro21() {
  let b = B;
  if (!b || Juice.st().skipIntro || Juice.reduced()) return;
  let hero = b.team.find(u => u.k === 0) || b.team[0],
    rival = b.foes
      .slice()
      .sort(
        (x, y) =>
          (isBoss22(y) ? 99 : 0) +
          (D(y).tier || 0) * 10 +
          y.max -
          ((isBoss22(x) ? 99 : 0) + (D(x).tier || 0) * 10 + x.max)
      )[0];
  if (!hero || !rival) return;
  let boss = b.foes.some(isBoss22),
    card = Juice.banner(
      '<div class="jVsSide team">' +
        avatar(hero, 88) +
        '<b>' +
        rankName(hero) +
        '</b><small>' +
        b.team.filter(onField).length +
        ' ×</small></div>' +
        '<div class="jVsMid"><i>VS</i><small>' +
        (sites[b.i] ? home(b.i) : '') +
        '</small></div>' +
        '<div class="jVsSide foe">' +
        avatar(rival, 88) +
        '<b>' +
        rankName(rival) +
        '</b><small>× ' +
        b.foes.filter(onField).length +
        '</small></div>',
      'jVs' + (boss ? ' boss' : ''),
      1250,
      $('battle')
    );
  JB.intro = { t0: performance.now(), drop: 820, ms: 820 + 6 * 85 + 420, b, mine: !locked, landed: false };
  if (!locked) locked = true;
  JB.lastSide = '';
  if (card) card.onclick = () => juiceIntroEnd21(true);
  Juice.sfx(boss ? 'battle-intro-boss' : 'battle-intro');
  Juice.later(820, () => JB.intro && Juice.sfx('units-drop'));
  if (boss)
    Juice.later(820 + 300, () => {
      if (!JB.intro) return;
      Juice.sfx('boss-land');
      let t = b.foes.find(isBoss22);
      if (t) {
        let p = juicePoint21(t.pos);
        Juice.burst(p.x, p.y + p.h * 0.3, 20, {
          colors: ['#c8b48a', '#8f7d5a', '#6b6b72'],
          dir: -Math.PI / 2,
          spread: 3,
          speed: 150,
          g: 260,
          size: 3,
          grow: 3,
          life: 700
        });
      }
    });
}
function juiceIntroEnd21(skipped = false) {
  let it = JB.intro;
  if (!it) return;
  JB.intro = null;
  if (skipped) document.querySelectorAll('.jVs').forEach(e => e.remove());
  if (B !== it.b) return;
  if (it.mine) locked = false;
  renderBattle();
  schedule();
}
// Outro: banner on the battlefield, then the original finish() and the reward cascade.
function juiceOutro21(win) {
  let b = B;
  if (!b) return;
  clearTimeout(timer);
  locked = true;
  let army = S.army.slice(),
    gold = S.gold;
  JB.outro = { win, t0: performance.now(), b };
  let done = false,
    go = () => {
      if (done) return;
      done = true;
      JB.outro = null;
      $('arena').classList.remove('jGray');
      document.querySelectorAll('.jResult').forEach(e => e.remove());
      if (B !== b) return;
      juiceHoldGold(true, gold);
      juiceLootSnapshot();
      finish(win);
      juiceCurtain();
      juiceRewards21(win, army);
    };
  if (Juice.reduced() && Juice.st().skipIntro) return go();
  let el = Juice.banner(
    '<b>' +
      (win ? 'ВИКТОРИЯ' : 'ПОРАЖЕНИЕ') +
      '</b>' +
      (sites[b.i] && b.mode !== 'arena' ? '<small>' + home(b.i) + '</small>' : ''),
    'jResult ' + (win ? 'win' : 'lose'),
    2600,
    $('battle')
  );
  if (el) el.onclick = go;
  if (win) {
    Juice.sfx('victory-stinger', { lord: !!b.isLord });
    Juice.haptic([20, 40, 60]);
    let r = Juice.rel($('arena'));
    for (let k = 0; k < 3; k++)
      Juice.later(160 + k * 220, () => {
        Juice.burst(r.x + r.w * (0.2 + 0.3 * k), r.y + r.h * 0.42, 26, {
          colors: juicePalettes21.mint,
          dir: -Math.PI / 2,
          spread: 1.6,
          speed: 330,
          g: 360,
          drag: 1.4,
          size: 3,
          life: 1300,
          real: true
        });
      });
  } else {
    Juice.sfx('defeat-stinger');
    $('arena').classList.add('jGray');
  }
  setTimeout(go, win ? 1550 : 1400);
}
// Short dark curtain that lifts from the battle into the map and result sheet.
function juiceCurtain(color = '#101829', ms = 380) {
  if (Juice.reduced()) return;
  let el = document.createElement('div');
  el.className = 'jCurtain';
  el.style.background = color;
  el.style.setProperty('--ms', ms + 'ms');
  Juice.app()?.appendChild(el);
  setTimeout(() => el.remove(), ms + 40);
}
