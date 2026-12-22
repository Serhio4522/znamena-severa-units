// Reward juice: gold counting up on the result sheet, coins flying into the HUD counter, XP bars
// filling with a level-up burst, loot reveal with escalating anticipation by rarity, and small
// celebrations for hiring and promotion. Reads S only, never writes it.
const juiceRarityNames = ['Обычный', 'Редкий', 'Эпический', 'Легендарный'];
const juiceRarityColors = ['#d7ebe5', '#7cdaff', '#c59bff', '#ffd463'];
// Anticipation before the reveal, ms (matches the loot riser lengths in the sound design doc).
const juiceRevealMs = [300, 600, 1000, 2200];
function juiceRarity(id) {
  if (id === 5) return 3; // Перстень гор, the baron's ring
  let r = relics[id];
  if (!r) return 0;
  let sum = r[1] + r[2] + r[3] + r[4];
  return sum >= 5 ? 3 : sum >= 4 ? 2 : sum >= 3 ? 1 : 0;
}
function juiceCenter(el) {
  let r = Juice.rel(el);
  return { x: r.cx, y: r.cy };
}
function juiceBump(el, cls = 'jBump') {
  if (!el) return;
  el.classList.remove(cls);
  void el.offsetWidth;
  el.classList.add(cls);
}
// Count a number inside an element from 0 with accelerating ticks; done() at the end.
function juiceCount(el, to, ms, prefix = '+', done = null, sfx = 'coin-tick') {
  let o = { v: 0 },
    last = -1,
    steps = 0;
  el.textContent = prefix + '0';
  let hook = () => {
    let v = Math.round(o.v);
    if (v !== last) {
      last = v;
      el.textContent = prefix + v;
      if (steps++ % 2 === 0 && sfx) Juice.sfx(sfx, { step: Math.min(12, steps >> 1) });
    }
  };
  Juice.hooks.add(hook);
  Juice.tween(
    o,
    { v: to },
    ms,
    Ease.outCubic,
    () => {
      Juice.hooks.delete(hook);
      el.textContent = prefix + to;
      juiceBump(el);
      done && done();
    },
    { real: true }
  );
}
// After finish(): the result sheet gets its cascade. army is S.army before finish (for XP rows).
function juiceRewards21(win, army) {
  let sheet = $('sheet');
  if (!win || overlay.hidden || !sheet) return juiceHoldGold(false);
  let gold = [...sheet.querySelectorAll('.panel b.gold')].find(b => /^\+\d+$/.test(b.textContent.trim())),
    amount = gold ? +gold.textContent.trim().slice(1) : 0,
    tap = false;
  sheet.classList.add('jReward');
  // XP rows wait hidden until the gold has been counted
  let rows = [...sheet.querySelectorAll('.earnedRow')];
  rows.forEach(r => r.classList.add('jWait'));
  let loot = juiceLootFromSheet(sheet);
  let afterGold = () => {
    juiceXpRows21(rows, army);
    if (loot.length) setTimeout(() => juiceLootReveal(sheet, loot), rows.length * 140 + 200);
  };
  if (!gold || !amount) {
    juiceHoldGold(false);
    return afterGold();
  }
  let ms = Math.min(1800, Math.max(800, 600 + amount * 4)),
    big = amount >= 200;
  Juice.sfx('reward-open', { amount });
  setTimeout(() => {
    juiceCount(gold, amount, ms, '+', () => {
      Juice.sfx(big ? 'coin-final-big' : 'coin-final', { amount });
      let p = juiceCenter(gold);
      Juice.burst(p.x, p.y, big ? 26 : 14, {
        colors: ['#ffd463', '#fff3b8', '#ffb347'],
        kind: 'star',
        speed: 180,
        g: 260,
        size: 3,
        life: 700,
        real: true
      });
      juiceCoins(gold, amount);
      afterGold();
    });
  }, 260);
  sheet.addEventListener('pointerdown', () => (tap = true), { once: true });
  void tap;
}
// Coins fly from an element to the HUD gold counter; the counter ticks as each one lands.
function juiceCoins(fromEl, amount) {
  let target = juiceGoldNode()?.b.querySelector('img') || juiceGoldNode()?.b;
  if (!target) return juiceHoldGold(false);
  let a = juiceCenter(fromEl),
    b = juiceCenter(target),
    n = Math.max(4, Math.min(16, Math.round(4 + amount / 15))),
    landed = 0,
    per = amount / n;
  for (let k = 0; k < n; k++)
    Juice.fly(a.x + (k % 3) * 6 - 6, a.y, b.x, b.y, {
      delay: k * 55,
      ms: 520 + (k % 4) * 40,
      size: 5,
      bend: ((k * 37) % 120) - 60,
      arc: 60 + ((k * 53) % 70),
      done: () => {
        landed++;
        juiceGoldAdd(per);
        Juice.sfx('coin-land', { step: Math.min(12, landed) });
        Juice.ring(b.x, b.y, 4, { color: '#ffd463', grow: 12, life: 200, real: true });
        if (landed === n) {
          Juice.sfx('coin-purse', { amount });
          juiceHoldGold(false);
        }
      }
    });
}
// XP rows slide in one by one, gains count up, bars fill, ready-to-promote rows burst.
function juiceXpRows21(rows, army) {
  let receipt = S.lastXP && S.lastXP.rows && S.lastXP.rows.length === rows.length ? S.lastXP.rows : null;
  rows.forEach((row, i) => {
    setTimeout(() => {
      row.classList.remove('jWait');
      row.classList.add('jIn');
      let val = row.querySelector('.earnedValue b'),
        gain = val ? +(val.textContent.match(/\d+/) || [0])[0] : 0;
      if (val && gain) juiceCount(val, gain, 420, '+', null, null);
      Juice.sfx('xp-tick', { step: Math.min(12, i) });
      let f = receipt && receipt[i],
        u = f && army[f.k];
      if (!u || !alive(u) || !D(u).next || !D(u).next.length) return;
      let need = Math.min(...D(u).next.map(e => e.xp)),
        before = Math.max(0, Math.min(1, (u.xp - (f.gain || 0)) / need)),
        after = Math.max(0, Math.min(1, u.xp / need));
      let bar = document.createElement('div');
      bar.className = 'jXp';
      bar.innerHTML = '<i style="width:' + (before * 100).toFixed(1) + '%"></i>';
      row.querySelector('.earnedName')?.appendChild(bar);
      requestAnimationFrame(() =>
        requestAnimationFrame(() => (bar.firstChild.style.width = (after * 100).toFixed(1) + '%'))
      );
      if (after >= 1 && before < 1)
        setTimeout(() => {
          row.classList.add('jReady');
          let p = juiceCenter(row.querySelector('img') || row);
          Juice.burst(p.x, p.y, 18, {
            colors: ['#ffd463', '#fff7d6', '#72cebd'],
            kind: 'star',
            speed: 160,
            g: -40,
            drag: 2,
            size: 3,
            life: 900,
            real: true
          });
          Juice.ring(p.x, p.y, 10, { color: '#ffd463', grow: 30, life: 480, real: true });
          Juice.sfx('level-ready');
        }, 520);
    }, i * 140);
  });
}
// Items found in this battle (compared with a snapshot taken before finish()).
let juiceLootBefore = null;
function juiceLootSnapshot() {
  juiceLootBefore = {
    satchel: (S.satchel || []).length,
    unclaimed: (S.unclaimed || []).length,
    finds: (S.finds || []).filter(Boolean).length
  };
}
function juiceLootFromSheet(sheet) {
  let out = [],
    was = juiceLootBefore;
  juiceLootBefore = null;
  if (!was) return out;
  for (let id of (S.satchel || []).slice(was.satchel)) out.push({ id, rarity: juiceRarity(id) });
  for (let id of (S.unclaimed || []).slice(was.unclaimed)) out.push({ id, rarity: juiceRarity(id) });
  if ((S.finds || []).filter(Boolean).length > was.finds) {
    let boon = sheet.querySelector('.panel b.plus');
    if (boon) out.push({ boon: boon.textContent, rarity: 2 });
  }
  return out;
}
// Loot reveal card: a sealed bundle shakes with growing glow, then flashes open.
function juiceLootReveal(sheet, list) {
  if (!list.length || overlay.hidden) return;
  let item = list.shift(),
    r = item.rarity,
    color = juiceRarityColors[r],
    card = document.createElement('div');
  card.className = 'jLoot r' + r;
  card.style.setProperty('--c', color);
  card.style.setProperty('--ant', juiceRevealMs[r] + 'ms');
  let art = item.id != null ? '<img alt="" src="' + relicArt(item.id).toDataURL() + '">' : icon('flag', 48);
  card.innerHTML = localize(
    '<div class="jRays"></div><div class="jSeal"></div><div class="jItem">' +
      art +
      '</div><b>' +
      (item.id != null ? relics[item.id][0] : item.boon) +
      '</b><small>' +
      juiceRarityNames[r] +
      '</small>'
  );
  let host = sheet.querySelector('.panel') || sheet;
  host.parentNode.insertBefore(card, host.nextSibling);
  card.scrollIntoView?.({ block: 'nearest', behavior: Juice.reduced() ? 'auto' : 'smooth' });
  let silence = r === 3 ? 120 : 0;
  setTimeout(() => Juice.sfx('loot-riser', { rarity: r, ms: juiceRevealMs[r] }), silence);
  setTimeout(() => {
    card.classList.add('open');
    let p = juiceCenter(card.querySelector('.jItem'));
    Juice.sfx('loot-reveal-' + ['common', 'rare', 'epic', 'legendary'][r]);
    Juice.flash(color, [0, 0.12, 0.22, 0.4][r], 200 + r * 80);
    Juice.burst(p.x, p.y, [10, 18, 30, 48][r], {
      colors: [color, '#ffffff', '#fff3b8'],
      kind: r >= 2 ? 'star' : 'sq',
      speed: 140 + r * 60,
      g: 140,
      drag: 1.6,
      size: 3,
      life: 700 + r * 200,
      real: true
    });
    Juice.ring(p.x, p.y, 10, { color, grow: 40 + r * 20, life: 420 + r * 100, width: 3, real: true });
    if (r === 3) Juice.haptic([30, 50, 80]);
    if (list.length) setTimeout(() => juiceLootReveal(sheet, list), 650);
  }, silence + juiceRevealMs[r]);
}
// Hire: coins leave the HUD towards the sheet, the recruit lands with dust and a ring.
function juiceHire(id) {
  let sheet = $('sheet');
  if (!sheet || overlay.hidden) return;
  let r = Juice.rel(sheet),
    p = { x: r.x + r.w / 2, y: r.y + Math.min(r.h * 0.3, 220) },
    src = juiceGoldNode()?.b;
  if (src) {
    let a = juiceCenter(src);
    for (let k = 0; k < 5; k++) Juice.fly(a.x, a.y, p.x, p.y, { delay: k * 50, ms: 420, size: 4, arc: 50 });
  }
  setTimeout(() => {
    Juice.burst(p.x, p.y, 22, {
      colors: juicePalettes21.mint,
      kind: 'star',
      speed: 200,
      g: 200,
      size: 3,
      life: 800,
      real: true
    });
    Juice.ring(p.x, p.y, 10, { color: '#a6ffe5', grow: 46, life: 480, real: true });
    Juice.text(p.x, p.y - 30, '+1', { size: 30, color: '#a6ffe5', vy: -60, g: 40, life: 900 });
  }, 420);
  Juice.sfx('hire', { id });
  Juice.haptic(18);
}
// Promotion: golden flash, rays, stars and a banner.
function juicePromote(u) {
  Juice.flash('#ffd463', 0.28, 380);
  Juice.sfx('level-up');
  Juice.haptic([20, 30, 40]);
  let sheet = $('sheet'),
    r = Juice.rel(sheet && !overlay.hidden ? sheet : Juice.app()),
    p = { x: r.x + r.w / 2, y: r.y + Math.min(r.h * 0.35, 260) };
  for (let k = 0; k < 3; k++)
    Juice.later(k * 160, () =>
      Juice.burst(p.x, p.y, 20, {
        colors: ['#ffd463', '#fff7d6', '#ffb347', '#ffffff'],
        kind: 'star',
        speed: 240,
        g: 160,
        drag: 1.5,
        size: 3,
        life: 1000,
        real: true
      })
    );
  Juice.ring(p.x, p.y, 12, { color: '#ffd463', grow: 70, life: 600, width: 4, real: true });
  Juice.banner('<b>Повышение!</b><small>' + (u ? rankName(u) : '') + '</small>', 'jPromo', 1500);
}
// Equip: small sparkle at the pointer.
function juiceEquip(x, y) {
  if (x == null) return;
  let a = Juice.rel(Juice.app());
  Juice.burst(x - (a.x || 0), y, 10, {
    colors: ['#fff7d6', '#7cdaff', '#ffffff'],
    kind: 'star',
    speed: 110,
    g: 60,
    size: 2,
    life: 500,
    real: true
  });
  Juice.sfx('item-equip');
}
