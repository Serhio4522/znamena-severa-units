let pickedPlace = -1,
  benchPage = 0,
  cardDrag = null,
  blockedDrop = 0;
function mapHero() {
  let [x, y] = standing();
  return (
    '<button class="mapHero" aria-label="К отряду" onclick="army()" style="left:' +
    (100 * x) / W +
    '%;top:' +
    (100 * (y - 18)) / H +
    '%;width:46px;height:53px"></button>'
  );
}
function markers() {
  let html = '',
    list = S.road ? [S.road.a, S.road.b] : near[S.pos],
    placed = [];
  let [hx, hy] = standing();
  for (let dest of list) {
    if (dest >= 31 && !S.finds?.[dest - 31] && S.pos < 31 && !S.road) continue;
    let way = route(dest);
    if (!way || way.length !== 2) continue;
    let part = itinerary(way)[0],
      k = 0,
      x = 0,
      y = 0;
    let options = Array.from({ length: part.cost - 1 }, (_, i) => i + 1).sort(
      (a, b) => Math.abs(a * 12 * viewScale - 111) - Math.abs(b * 12 * viewScale - 111)
    );
    for (let t of options) {
      let [u, v] = edgeAtStep(part.a, part.b, part.start + t);
      if (Math.hypot(u - hx, v - hy) * viewScale < 66) continue;
      if (placed.some(([a, b]) => Math.abs(a - u) * viewScale < 46 && Math.abs(b - v) * viewScale < 46))
        continue;
      if (pts.some(([a, b]) => Math.abs(a - u) * viewScale < 78 && Math.abs(b - v) * viewScale < 83))
        continue;
      if (
        obstacles.some(e => {
          let [a, b] = middle(...e);
          return Math.hypot(a - u, b - v) * viewScale < 46;
        })
      )
        continue;
      x = u;
      y = v;
      k = t;
      break;
    }
    if (!k) continue;
    placed.push([x, y]);
    let [j, h] = edgeAtStep(part.a, part.b, part.start + k + 1);
    let angle = Math.atan2(h - y, j - x);
    html +=
      '<button class="wayMark" aria-label="' +
      home(dest) +
      '" onclick="visit(' +
      dest +
      ')" style="left:' +
      (x / W) * 100 +
      '%;top:' +
      (y / H) * 100 +
      '%"><i style="transform:rotate(' +
      angle +
      'rad)"></i></button>';
  }
  return html;
}
function focusHero() {
  hide();
  centerOn(S.pos);
}
function magnify(dir) {
  let sc = scrollBox,
    old = viewScale,
    x = (sc.scrollLeft + sc.clientWidth / 2) / old,
    y = (sc.scrollTop + sc.clientHeight / 2) / old;
  manualMapScale = true;
  viewScale = Math.min(1.7, Math.max(0.59, viewScale + dir * 0.22));
  world.style.width = W * viewScale + 'px';
  world.style.height = H * viewScale + 'px';
  fxSize();
  pins();
  centerXY(x, y);
}
function directions() {
  if (S.road) dialog('В пути', mapDirections());
}
function formationSlots() {
  let slots = Array(16).fill(null),
    out = [];
  let priority = u => (D(u).ranged ? 3 : D(u).pic === 'hero' ? 2 : 1);
  if (!S.manualRanks) {
    let autoList = S.army.map((u, k) => ({ id: u.id, k })).sort((a, b) => priority(a) - priority(b));
    deploy(autoList);
    for (let f of autoList) slots[(f.front ? 0 : 4) + f.col - 1] = S.army[f.k];
    S.reserve.forEach((v, k) => (slots[8 + k] = v));
  } else {
    for (let u of S.army.concat(S.reserve)) {
      let reserve = S.reserve.includes(u),
        p = u.place;
      if (Number.isInteger(p) && p >= 0 && p < 16 && reserve === p >= 8 && !slots[p]) slots[p] = u;
      else out.push(u);
    }
    for (let u of out) {
      let choices = S.reserve.includes(u)
        ? [8, 9, 10, 11, 12, 13, 14, 15]
        : D(u).ranged
          ? [5, 6, 4, 7, 1, 2, 0, 3]
          : [1, 2, 0, 3, 5, 6, 4, 7];
      let p = choices.find(i => !slots[i]);
      if (p !== undefined) slots[p] = u;
    }
    slots.forEach((u, i) => {
      if (u) u.place = i;
    });
  }
  return slots;
}
function deployParty(team) {
  let slots = formationSlots();
  for (let f of team) {
    let p = slots.indexOf(S.army[f.k]);
    f.front = p < 4;
    f.col = 1 + (p % 4);
    f.shift = false;
  }
}
const relics = [
  ['Клык волка', 2, 0, 0, 0, '#ff987e'],
  ['Плащ дозора', 0, 2, 0, 0, '#6cc6ec'],
  ['Перо ветра', 0, 0, 2, 0, '#91edc6'],
  ['Лунный камень', 0, 0, 0, 3, '#c59bff'],
  ['Руна искр', 3, 0, 0, 0, '#ff8b67'],
  ['Перстень гор', 0, 3, 0, 0, '#7cdaff'],
  ['Брошь совы', 1, 0, 1, 1, '#e3b2fb'],
  ['Печать моря', 0, 1, 0, 2, '#6ce0d8'],
  ['Книга рассвета', 2, 0, 0, 1, '#e1ad72'],
  ['Крылатые сапоги', 0, 1, 2, 0, '#83decb'],
  ['Компас странника', 1, 0, 2, 0, '#faca84'],
  ['Корона инея', 1, 1, 0, 2, '#83cefc'],
  ['Знамя отваги', 2, 1, 0, 0, '#ff7784'],
  ['Песочные часы', 0, 0, 3, 0, '#d7adff'],
  ['Маска лиса', 2, 0, 1, 0, '#ff996a'],
  ['Фонарь глубин', 0, 0, 1, 3, '#63e1fc'],
  ['Живица', 0, 0, 0, 0, '#ff7789'],
  ['Ярость', 5, 0, 0, 0, '#ffa464'],
  ['Крепость', 0, 4, 0, 4, '#70ccff'],
  ['Порыв', 0, 0, 4, 0, '#80efbc']
];
function stash() {
  if (!Array.isArray(S.satchel)) S.satchel = [0, 1, 2, 3];
  return S.satchel;
}
function belongings(u) {
  return u.gear || [null, null, null, null];
}
function boost(u, col) {
  return (
    boon20(col) + brewBoost(u, col) + belongings(u).reduce((sum, id) => sum + (relics[id]?.[col] || 0), 0)
  );
}
function inventoryKinds() {
  let kinds = new Set(stash());
  flasks().forEach((n, j) => {
    if (n) kinds.add(j + 16);
  });
  return [...kinds];
}
function roomInBag(id) {
  let kinds = inventoryKinds();
  return kinds.length < 16 || kinds.includes(id);
}
function inventoryCount(id) {
  return id >= 16 ? flasks()[id - 16] : stash().filter(t => t === id).length;
}
function eraseStack(id, all = true) {
  if (id >= 16) flasks()[id - 16] = all ? 0 : Math.max(0, inventoryCount(id) - 1);
  else if (all) S.satchel = stash().filter(i => i !== id);
  else if (stash().includes(id)) stash().splice(stash().indexOf(id), 1);
}
function inspectDiscard(id) {
  if (!active() || !inventoryCount(id)) return;
  dialog(
    relics[id][0] + ' ×' + inventoryCount(id),
    '<div class="center"><img width="74" src="' +
      relicArt(id).toDataURL() +
      '"></div>' +
      btn('Выбросить ×1', 'discard(' + id + ')', 'wide danger') +
      (inventoryCount(id) > 1 ? btn('Выбросить всё', 'discard(' + id + ',true)', 'wide danger') : '') +
      btn('Назад', 'openTonics()', 'wide'),
    false
  );
}
function discard(id, all = false) {
  if (!active() || !inventoryCount(id)) return;
  eraseStack(id, all);
  save();
  openTonics();
}
function holdLoot(id) {
  if (roomInBag(id)) {
    stash().push(id);
    return true;
  }
  (S.unclaimed || (S.unclaimed = [])).push(id);
  return false;
}
function lootChoice() {
  if (!active()) return false;
  let old = inventoryKinds().length > 16;
  while (S.unclaimed?.length && roomInBag(S.unclaimed[0])) stash().push(S.unclaimed.shift());
  if (!old && !S.unclaimed?.length) {
    save();
    return false;
  }
  let id = old ? null : S.unclaimed[0];
  let list = inventoryKinds()
    .map(
      k =>
        '<button class="lootKind" onclick="lootPick(' +
        k +
        ')"><img width="30" src="' +
        relicArt(k).toDataURL() +
        '"><span>' +
        relics[k][0] +
        ' ×' +
        inventoryCount(k) +
        '</span></button>'
    )
    .join('');
  let title = old ? 'Инвентарь заполнен' : relics[id][0];
  dialog(
    title,
    (old ? '' : btn('Оставить находку', 'lootPick(-1)', 'wide')) +
      '<p class="hint">Освободите ячейку. Выберите стопку, которую готовы выбросить.</p><div class="lootGrid">' +
      list +
      '</div>',
    false
  );
  return true;
}
function lootPick(k, ok = false) {
  if (!active()) return;
  if (k === -1) {
    if (!S.unclaimed?.length) return;
    S.unclaimed.shift();
  } else {
    if (!inventoryCount(k)) return;
    if (!ok) {
      dialog(
        relics[k][0] + ' ×' + inventoryCount(k),
        btn('Выбросить всё', 'lootPick(' + k + ',true)', 'wide danger') +
          btn('Назад', 'lootChoice()', 'wide'),
        false
      );
      return;
    }
    eraseStack(k);
  }
  save();
  if (!lootChoice()) post();
}
function salvage(u) {
  if (!u.gear) return;
  for (let id of u.gear) if (relics[id]) holdLoot(id);
  delete u.gear;
}
function spoil(boss = false) {
  const roll = rnd(100);
  if (!boss && roll >= 50 && (S.dryLoot || 0) < 2) {
    S.dryLoot = (S.dryLoot || 0) + 1;
    return '';
  }
  S.dryLoot = 0;
  const tier = roll < 3 ? 2 : boss || roll < 15 ? 1 : 0;
  const pool = [
    [0, 1, 2, 3],
    [4, 5, 6, 7, 8, 9, 10, 12, 13, 14],
    [11, 15]
  ][tier];
  const id = pool[rnd(pool.length)];
  const tag = ['Обычная реликвия', 'Редкая реликвия', 'Легендарная реликвия'][tier];
  const color = ['#b2d8be', '#80d7ff', '#ffd465'][tier];
  const kept = holdLoot(id);
  if (tier) sfx('chest_open');
  return (
    '<p style="color:' +
    color +
    '">' +
    tag +
    ' · ' +
    relics[id][0] +
    (kept ? '' : ' · Инвентарь заполнен') +
    '</p>'
  );
}
function canStation() {
  return !S.road && keeps.includes(S.pos) && S.held[S.pos];
}
function castleSlots(list) {
  let arr = Array(8).fill(null),
    unplaced = [];
  for (let u of list) {
    if (Number.isInteger(u.fortPlace) && u.fortPlace >= 0 && u.fortPlace < 8 && !arr[u.fortPlace])
      arr[u.fortPlace] = u;
    else unplaced.push(u);
  }
  for (let u of unplaced) {
    let order = D(u).ranged ? [5, 6, 4, 7, 1, 2, 0, 3] : [1, 2, 0, 3, 5, 6, 4, 7];
    let p = order.find(i => !arr[i]);
    if (p !== undefined) arr[p] = u;
  }
  return arr;
}
function rosterSlots() {
  return formationSlots().concat(canStation() ? castleSlots(S.forts[S.pos]) : []);
}
function stationOrder(list, team) {
  let places = castleSlots(list);
  for (let f of team) {
    let pos = places.indexOf(list[f.k]);
    f.col = 1 + (pos % 4);
    f.front = pos < 4;
    f.shift = false;
  }
}
function swapPlaces(a, b) {
  if (!active() || a === b) return false;
  let slots = rosterSlots(),
    one = slots[a],
    two = slots[b],
    hero = S.army[0];
  if (![a, b].every(i => Number.isInteger(i) && i >= 0 && i < slots.length)) return false;
  if (!one || (one === hero && b >= 8) || (two === hero && a >= 8)) return false;
  let from = groups()[a >> 3],
    to = groups()[b >> 3];
  if (from !== to) {
    if (two) {
      from[from.indexOf(one)] = two;
      to[to.indexOf(two)] = one;
    } else {
      if (to.length >= capacity) return false;
      from.splice(from.indexOf(one), 1);
      to.push(one);
    }
  }
  slots[a] = two;
  slots[b] = one;
  slots.forEach((v, i) => {
    if (!v) return;
    if (i >= 16) {
      v.fortPlace = i - 16;
      delete v.place;
    } else {
      v.place = i;
      delete v.fortPlace;
    }
  });
  S.manualRanks = true;
  save();
  hud();
  if (a >= 16 || b >= 16) pins();
  return true;
}
let rosterPrompt = null,
  heldRosterPointer = null;
let offerId = null,
  liftSeat = null,
  rosterFocus = null,
  gearSlot = -1,
  bagChoice = -1;
function roomForRecruit() {
  return S.army.length < capacity || S.reserve.length < capacity;
}
function recruitsHere() {
  if (S.road || !S.held[S.pos]) return [];
  return localPool(S.pos).filter(
    id => suits(S.role, id) && (!S.origin20 || S.recruited22?.[S.pos + '-' + id] !== S.day)
  );
}
function firstOffer() {
  return roomForRecruit() ? recruitsHere().find(id => stock[id] <= S.gold) : undefined;
}
function army() {
  if (active() && (S.unclaimed?.length || inventoryKinds().length > 16) && lootChoice()) return;
  if (!active() || !S.army.length) return;
  let slots = rosterSlots(),
    first = slots.find(t => t && available(t));
  if (!rosterFocus || !slots.includes(rosterFocus)) rosterFocus = S.army[0];
  if (firstOffer()) {
    hire();
    return;
  }
  if (first) {
    if (!available(rosterFocus)) rosterFocus = first;
    showParty();
    return;
  }
  openBag();
}
function hire(id = null) {
  if (!active() || !S.army.length) return;
  let first = firstOffer() || recruitsHere()[0];
  if (!first) {
    army();
    return;
  }
  if (!rosterFocus || !rosterSlots().includes(rosterFocus)) rosterFocus = S.army[0];
  offerId = id && recruitsHere().includes(id) ? id : first;
  gearSlot = -1;
  bagChoice = -1;
  rosterScreen();
}
function buy(id) {
  if (!active() || !recruitsHere().includes(id) || S.gold < stock[id]) return;
  let a = S.army.length < capacity ? S.army : S.reserve;
  if (a.length >= capacity) return;
  let hired = unit(id);
  S.gold -= stock[id];
  registerHire22(id);
  a.push(hired);
  rosterFocus = hired;
  save();
  hud();
  hire(id);
  juiceHire(id);
  sfx('hire_recruit');
}
function camp(tab = 0) {
  if (active()) {
    if (tab === 1 && canStation() && S.forts[S.pos].length) rosterFocus = S.forts[S.pos][0];
    army();
  }
}
let branchFocus = null;
const briefSkill = {
  talon: '165%',
  rebirth: '+26 ОЗ',
  miasma: '−6 ОЗ × 3',
  blizzard: '−1',
  quake: '−50%',
  inferno: '135%',
  strike: '×2',
  cover: '−45%',
  volley: '80%',
  heal: '+24 +8%',
  purge: '+30 +10%',
  rush: '+35%',
  drain: '100%',
  venom: '−6 ОЗ × 3',
  curse: '−50%'
};
function viewBranch(j) {
  if (!active() || !rosterFocus || !D(rosterFocus).next[j]) return;
  branchFocus = { u: rosterFocus, j };
  rosterScreen();
}

function showParty() {
  branchFocus = null;
  if (!active() || !S.army.length) return;
  offerId = null;
  gearSlot = -1;
  bagChoice = -1;
  rosterScreen();
}
function openBag(p = -1, keep = false) {
  branchFocus = null;
  if (!active() || !rosterFocus || !rosterSlots().includes(rosterFocus)) return;
  offerId = null;
  let gear = belongings(rosterFocus);
  gearSlot =
    p < 0
      ? Math.max(
          0,
          gear.findIndex(k => k === null)
        )
      : p;
  bagChoice = -1;
  rosterScreen();
}
function layoutPack() {
  let stock = new Set(stash());
  flasks().forEach((n, j) => {
    if (n) stock.add(j + 16);
  });
  let len = 16,
    slots = Array(len).fill(null);
  (S.packLayout || []).slice(0, len).forEach((id, j) => {
    if (stock.delete(id)) slots[j] = id;
  });
  for (let id of stock) if (slots.includes(null)) slots[slots.indexOf(null)] = id;
  return slots;
}
function pickRelic(id) {
  if (id >= 16 && flasks()[id - 16]) {
    bagChoice = id;
    rosterScreen();
    return;
  }
  if (!active() || gearSlot < 0 || !stash().includes(id)) return;
  let gear = belongings(rosterFocus);
  bagChoice = id;
  gearSlot = gear.includes(id) ? gear.indexOf(id) : Math.max(0, gear.indexOf(null));
  rosterScreen();
}
function adjustRelic() {
  let u = rosterFocus,
    id = bagChoice;
  if (!active() || gearSlot < 0 || !u || !rosterSlots().includes(u) || !relics[id]) return;
  let gear = belongings(u),
    worn = gear.indexOf(id);
  if (worn !== -1) {
    gearSlot = worn;
    setGear(null);
    return;
  }
  let empty = gear.indexOf(null);
  if (empty < 0 || !stash().includes(id)) return;
  gearSlot = empty;
  setGear(id);
  wornInfo(empty);
}
function setGear(id) {
  let u = rosterFocus,
    p = gearSlot;
  if (!active() || !u || !rosterSlots().includes(u) || !Number.isInteger(p) || p < 0 || p >= 4) return;
  let pack = stash(),
    gear = belongings(u).slice(),
    old = gear[p];
  if (old != null && !roomInBag(old) && (id == null || inventoryCount(id) > 1)) {
    toast('Инвентарь заполнен');
    return;
  }
  S.packLayout = layoutPack();
  if (id !== null) {
    let at = pack.indexOf(id);
    if (!relics[id] || at < 0 || gear.includes(id)) return;
    pack.splice(at, 1);
  }
  if (relics[old]) pack.push(old);
  gear[p] = id;
  u.gear = gear;
  save();
  hud();
  chime(392, 523);
  gearSlot = id === null ? p : Math.max(0, gear.indexOf(null));
  bagChoice = id === null ? old : id;
  rosterScreen();
}
function partyInfo(p) {
  if (!active()) return;
  let u = rosterSlots()[p];
  if (!u) return;
  rosterFocus = u;
  let d = D(u),
    v = fighter(u, 0);
  let desc =
    (d.lead ? '<h3 class="center gold">' + d.name + '</h3>' : '') +
    profileCard(v) +
    '<p class="center">' +
    u.xp +
    ' оп. · ' +
    upkeep(u) +
    ' м/д</p>' +
    (u.study
      ? '<p class="gold center">Обучение · ' + jobs[u.study.to].name + ' · до дня ' + u.study.ready + '</p>'
      : '');
  let a = p >> 3,
    actions =
      u !== S.army[0]
        ? btn('Действия', 'manage(' + [a, groups()[a].indexOf(u), a === 2 ? 1 : 0] + ')', 'wide')
        : '';
  dialog(
    'Сведения',
    desc +
      btn('Ветки развития', 'branches(' + (100 + p) + ')', 'wide') +
      actions +
      btn('К отряду', 'showParty()', 'wide'),
    false
  );
}
function squadTools() {
  if (!active()) return;
  let n = S.reserve.length,
    m = S.army.length;
  let ops =
    (m > 1 && n + m <= 9 ? btn('Оставить всех', 'group(0)', 'wide') : '') +
    (n && m < 8 ? btn('Пополнить', 'group(1)', 'wide') : '') +
    (n >= m - 1 && m > 1 ? btn('Сменить бойцов', 'group(2)', 'wide') : '');
  let ban = groups()
    .map((g, j) =>
      (j === 2 && !canStation()) || g.length <= (j ? 0 : 1)
        ? ''
        : btn(
            'Распустить группу · ' + ['В строю', 'Лагерь', 'Гарнизон'][j],
            'disband(' + j + ')',
            'wide danger'
          )
    )
    .join('');
  dialog(
    'Отряд',
    '<p>Перетащите бойца или коснитесь его и места назначения. В бой идут два верхних ряда.</p><p>Коснитесь портрета для сведений. Две занятые позиции можно поменять перетаскиванием.</p><p>Жалованье ' +
      payroll() +
      ' м/д</p>' +
      ops +
      ban +
      btn('К отряду', 'showParty()'),
    false
  );
}
function placeCard(from, to) {
  let u = rosterSlots()[from],
    ok = swapPlaces(from, to);
  rosterFocus = u;
  if (gearSlot >= 0) openBag(-1, true);
  else showParty();
  if (ok) chime(392, 523);
  else if (from !== to) {
    const hero = S.army[0];
    const movingHero = (u === hero && to >= 8) || (rosterSlots()[to] === hero && from >= 8);
    toast(movingHero ? 'Герой должен остаться в строю.' : 'Нет свободного места');
  }
}
function tapPlace(i) {
  if (!active() || Date.now() < blockedDrop) return;
  let u = rosterSlots()[i];
  if (!u) {
    if (pickedPlace >= 0) placeCard(pickedPlace, i);
    return;
  }
  rosterFocus = u;
  if (gearSlot >= 0) openBag(-1, true);
  else showParty();
}
function trainee(k) {
  return k >= 100 ? rosterSlots()[k - 100] : S.army[k];
}
function trainingBack(k) {
  if (k >= 100) {
    rosterFocus = trainee(k);
    showParty();
  } else tree(k);
}
function rosterHold(g) {
  if (!active() || !g || g !== cardDrag || g.ghost || overlay.hidden || overlay.dataset.muster !== '1')
    return;
  let u = rosterSlots()[g.from];
  if (!u) return;
  heldRosterPointer = g.id;
  blockedDrop = Date.now() + 650;
  clearCardDrag();
  try {
    if (typeof navigator !== 'undefined' && typeof navigator.vibrate === 'function') navigator.vibrate(32);
  } catch (_) {}
  rosterPrompt = { u, p: g.from };
  rosterScreen();
}
function closeUnitPrompt() {
  if (!rosterPrompt) return;
  rosterPrompt = null;
  rosterScreen();
}
function releaseHeld() {
  if (!active() || !rosterPrompt || heldRosterPointer !== null || overlay.hidden) return;
  let { u, p } = rosterPrompt;
  if (!u || S.army[0] === u || rosterSlots()[p] !== u) return;
  let a = p >> 3,
    k = groups()[a].indexOf(u);
  if (k < 0) return;
  rosterPrompt = null;
  if (rosterFocus === u) rosterFocus = S.army[0];
  release(a, k, a === 2 ? 1 : 0);
}
let liftGear = null;
function takeFromPack(id) {
  if (!active() || !rosterFocus || !stash().includes(id)) return;
  let worn = belongings(rosterFocus);
  if (worn.includes(id)) {
    toast('Такой предмет уже надет');
    return;
  }
  if (!worn.includes(null)) {
    toast('Сначала снимите предмет');
    return;
  }
  gearSlot = worn.indexOf(null);
  setGear(id);
}
function wornInfo(pos) {
  let u = rosterFocus,
    id = belongings(u)[pos];
  if (!active() || !relics[id]) return;
  offerId = null;
  gearSlot = pos;
  bagChoice = -2;
  rosterScreen();
}
function gearLanding(x, y) {
  let el = document.elementFromPoint(x, y);
  if (!el) return null;
  return el.closest('[data-gear-target]') || el.closest('.seat.filled');
}
function endGearDrag(g, el) {
  if (!active() || !el || !rosterSlots().includes(g.owner) || rosterFocus !== g.owner) return;
  let source = belongings(g.owner),
    id = g.item;
  if (id >= 16 && el.dataset.gearTarget !== 'pack') {
    let to = el.dataset.gearTarget === 'portrait' ? g.owner : rosterSlots()[Number(el.dataset.place)];
    if (g.worn < 0 && to) drinkBrew(to, id);
    return;
  }
  if (g.worn >= 0 ? source[g.worn] !== id : !layoutPack().includes(id)) return;
  let role = el.dataset.gearTarget;
  if (role === 'pack') {
    let slots = layoutPack(),
      dest = Number(el.dataset.cell),
      from = slots.indexOf(id);
    if (g.worn >= 0) {
      gearSlot = g.worn;
      setGear(null);
      if (belongings(g.owner)[g.worn] !== null) return;
      if (from >= 0 || !Number.isInteger(dest) || slots[dest] !== null) return;
      slots[dest] = id;
    } else if (Number.isInteger(dest) && from >= 0 && dest !== from) {
      [slots[dest], slots[from]] = [slots[from], slots[dest]];
    } else return;
    S.packLayout = slots;
    save();
    rosterScreen();
    return;
  }
  let recipient = role === 'portrait' ? g.owner : rosterSlots()[Number(el.dataset.place)];
  if (!recipient) return;
  if (g.worn >= 0 && recipient === g.owner) return;
  let to = belongings(recipient).slice(),
    p = to.indexOf(null);
  if (to.includes(id)) {
    toast('Такой предмет уже надет');
    return;
  }
  if (p < 0) {
    toast('Сначала снимите предмет');
    return;
  }
  S.packLayout = layoutPack();
  if (g.worn >= 0) source[g.worn] = null;
  else stash().splice(stash().indexOf(id), 1);
  to[p] = id;
  recipient.gear = to;
  rosterFocus = recipient;
  gearSlot = p;
  bagChoice = -2;
  offerId = null;
  save();
  hud();
  chime(392, 523);
  rosterScreen();
}
