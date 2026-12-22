// Map and economy juice: eased travel with a tracking camera and footstep dust, a day transition
// (dusk, night, sunrise, summary card), site capture celebration and a ticking HUD gold counter.
// Hooks live in map/150-loop, campaign/230-travel, campaign/260-day and ui/280-core hud().
const JM = { dust: [], step: -1, gap: 0, cost: 0, captures: [], day: null };
// World (map) coordinates to #app coordinates.
function juiceWorld(x, y) {
  let r = Juice.rel(world);
  return { x: r.x + x * viewScale, y: r.y + y * viewScale };
}
// Eased travel progress: accelerate over ~180 ms, decelerate over ~280 ms, same total time.
function juiceTravel(now, ride) {
  let t = Math.min(1, Math.max(0, (now - ride.start) / ride.ms));
  if (t >= 1) return 1;
  return Ease.trapezoid(t, Math.min(0.4, 180 / ride.ms), Math.min(0.45, 280 / ride.ms));
}
// Ease the initial pan from the player's current view, then track the route directly.
function juiceFollow(x, y, pct) {
  const c = (travel.camera ??= {
    x: (scrollBox.scrollLeft + scrollBox.clientWidth / 2) / viewScale,
    y: (scrollBox.scrollTop + scrollBox.clientHeight / 2) / viewScale
  });
  const progress = Ease.inOutSine(Math.min(1, pct * 3));
  centerXY(c.x + (x - c.x) * progress, c.y + (y - c.y) * progress);
}
// Footstep dust and the map effect list, drawn into the map fx canvas in world coordinates.
function juiceMapFx(g, now, x, y) {
  if (travel) {
    let k = Math.floor((travel.elapsed || 0) * 1.5);
    if (k !== JM.step) {
      JM.step = k;
      for (let i = 0; i < 3; i++)
        JM.dust.push({
          x: x + (Juice.rnd() - 0.5) * 10,
          y: y + 1 + Juice.rnd() * 2,
          vx: (Juice.rnd() - 0.5) * 14,
          vy: -6 - Juice.rnd() * 10,
          t: now,
          life: 420 + Juice.rnd() * 260,
          s: (2 + Juice.rnd() * 2) | 0
        });
      if (k % 2 === 0) Juice.sfx('step-map', { k });
    }
  } else JM.step = -1;
  if (!JM.dust.length) return;
  g.save();
  JM.dust = JM.dust.filter(d => {
    let t = (now - d.t) / d.life;
    if (t >= 1) return false;
    let s = (now - d.t) / 1000;
    g.globalAlpha = 0.55 * (1 - t);
    g.fillStyle = t < 0.4 ? '#e6d9b8' : '#b8a57e';
    let z = d.s + Math.round(t * 2);
    g.fillRect(Math.round(d.x + d.vx * s - z / 2), Math.round(d.y + d.vy * s - z / 2), z, z);
    return true;
  });
  g.restore();
}
// Adaptive idle frame gap of the map loop (was a fixed 67 ms).
function juiceMapGap() {
  return travel ? 0 : JM.cost > 10 ? 33 : 16;
}
// ---- gold counter in the HUD: ticks towards S.gold with a bump instead of jumping
const JG = { shown: null, from: 0, to: 0, t0: 0, ms: 600, hold: false, active: false };
function juiceGoldNode() {
  let b = document.querySelector('#bar button[onclick="budget()"]');
  if (!b) return null;
  for (let n of b.childNodes) if (n.nodeType === 3 && /\d/.test(n.textContent)) return { b, n };
  return null;
}
function juiceHud() {
  if (!S) return;
  let g = juiceGoldNode();
  if (JG.shown === null) {
    JG.shown = JG.to = S.gold;
    return;
  }
  if (!JG.hold && S.gold !== JG.to) juiceGoldTo(S.gold);
  if (g && (JG.active || JG.hold)) g.n.textContent = Math.round(JG.shown);
}
function juiceGoldTo(v, ms = null) {
  JG.from = JG.shown;
  JG.to = v;
  JG.t0 = performance.now();
  JG.ms = ms ?? Math.min(900, 350 + Math.abs(v - JG.from) * 6);
  JG.active = true;
  let g = juiceGoldNode();
  if (g) {
    g.b.classList.remove('jUp', 'jDown');
    void g.b.offsetWidth;
    g.b.classList.add(v >= JG.from ? 'jUp' : 'jDown');
  }
  if (v < JG.from) Juice.sfx('coin-spend', { amount: JG.from - v });
}
function juiceHoldGold(on, value = null) {
  JG.hold = on;
  if (on && value !== null) {
    JG.shown = value;
    JG.to = value;
  }
  if (!on) juiceGoldTo(S.gold, 260);
}
function juiceGoldAdd(d) {
  JG.shown += d;
  let g = juiceGoldNode();
  if (g) {
    g.n.textContent = Math.round(JG.shown);
    g.b.classList.remove('jBump');
    void g.b.offsetWidth;
    g.b.classList.add('jBump');
  }
}
Juice.hooks.add(now => {
  if (!JG.active || JG.hold) return;
  let t = Math.min(1, (now - JG.t0) / JG.ms);
  JG.shown = JG.from + (JG.to - JG.from) * Ease.outCubic(t);
  let g = juiceGoldNode();
  if (g) g.n.textContent = Math.round(JG.shown);
  if (t >= 1) {
    JG.active = false;
    JG.shown = JG.to;
    if (g) {
      g.b.classList.remove('jBump');
      void g.b.offsetWidth;
      g.b.classList.add('jBump');
    }
  }
});
// ---- site capture: flag rises over the pin, confetti and a ring, once the screen is clear
function juiceCapture(i, fresh) {
  if (!fresh) return;
  JM.captures.push(i);
}
Juice.hooks.add(() => {
  if (!JM.captures.length || B || travel || !overlay.hidden || JM.day) return;
  let i = JM.captures.shift();
  if (!pts[i]) return;
  let [X, Y] = pts[i],
    p = juiceWorld(X, Y);
  Juice.burst(p.x, p.y - 10, 28, {
    colors: ['#72cebd', '#a6e2d4', '#ffd463', '#79c9ff', '#ffffff'],
    dir: -Math.PI / 2,
    spread: 1.9,
    speed: 260,
    g: 380,
    drag: 1.6,
    size: 3,
    life: 1100,
    real: true
  });
  Juice.ring(p.x, p.y, 8, { color: '#a6ffe5', grow: 46, life: 520, width: 3, real: true });
  Juice.ring(p.x, p.y, 4, { color: '#ffd463', grow: 30, life: 420, width: 2, real: true, delay: 120 });
  let el = document.createElement('div');
  el.className = 'jFlag';
  el.innerHTML = icon('flag', 34) + '<b>' + localize(home(i)) + '</b>';
  el.style.left = Math.round(p.x) + 'px';
  el.style.top = Math.round(p.y) + 'px';
  Juice.app().appendChild(el);
  setTimeout(() => el.remove(), 1900);
  Juice.sfx('capture', { site: i });
  Juice.haptic(20);
});
// ---- day transition: dusk, night, sunrise and a short summary card (tap skips)
function juiceDayBegin() {
  JM.dayFrom = { gold: S.gold, day: S.day };
}
function juiceDayEnd() {
  let from = JM.dayFrom;
  JM.dayFrom = null;
  if (!from || S.day === from.day || Juice.st().skipDay) return;
  if (JM.day) JM.day.remove();
  let change = S.gold - from.gold,
    el = document.createElement('div');
  el.className = 'jDay' + (Juice.reduced() ? ' quick' : '');
  let stars = '';
  for (let k = 0; k < 26; k++) {
    let x = (k * 61.8) % 100,
      y = (k * 37.7) % 55;
    stars +=
      '<i style="left:' +
      x.toFixed(1) +
      '%;top:' +
      y.toFixed(1) +
      '%;animation-delay:' +
      ((k * 97) % 600) +
      'ms"></i>';
  }
  el.innerHTML = localize(
    '<div class="jSky"></div><div class="jStars">' +
      stars +
      '</div><div class="jMoon"></div><div class="jSun"></div>' +
      '<div class="jDayCard"><small>Рассвет</small><h2>День ' +
      S.day +
      '</h2>' +
      '<p>' +
      icon('coin', 22) +
      '<b class="jDayGold">' +
      from.gold +
      '</b><span class="' +
      (change < 0 ? 'neg' : 'pos') +
      '">' +
      sign(change) +
      '</span></p>' +
      dayLine22() +
      (S.news.length ? '<p class="jNews">' + S.news.length + ' · Вести</p>' : '') +
      '</div>'
  );
  JM.day = el;
  Juice.app().appendChild(el);
  let total = Juice.reduced() ? 900 : 2500,
    t0 = performance.now(),
    ticked = false,
    end = () => {
      if (JM.day !== el) return;
      JM.day = null;
      el.classList.add('out');
      setTimeout(() => el.remove(), 260);
    };
  el.onclick = end;
  Juice.sfx('day-dusk');
  Juice.later(Juice.reduced() ? 200 : 1000, () => JM.day === el && Juice.sfx('day-dawn'));
  // count the treasury on the card once it is visible
  Juice.later(Juice.reduced() ? 300 : 1350, () => {
    if (JM.day !== el || ticked) return;
    ticked = true;
    let b = el.querySelector('.jDayGold'),
      o = { v: from.gold },
      steps = 0;
    Juice.tween(
      o,
      { v: S.gold },
      520,
      Ease.outCubic,
      () => {
        b.textContent = S.gold;
        el.querySelector('.jDayCard p')?.classList.add('jBump');
        if (change) Juice.sfx(change > 0 ? 'coin-final' : 'coin-spend');
      },
      { real: true }
    );
    let hook = () => {
      let v = Math.round(o.v);
      if (b.textContent != v) {
        b.textContent = v;
        if (steps++ % 2 === 0 && change > 0) Juice.sfx('coin-tick', { step: Math.min(12, steps >> 1) });
      }
      if (JM.day !== el) Juice.hooks.delete(hook);
    };
    Juice.hooks.add(hook);
    setTimeout(() => Juice.hooks.delete(hook), 700);
  });
  setTimeout(end, total);
  void t0;
}
