function afterPromotion(u, to) {
  let max = maxhp({ id: to });
  if (!alive(u)) return 0;
  // Preserve the health fraction when the class changes. Award 30 percentage points once.
  return Math.min(max, Math.round(max * (u.hp / maxhp(u) + 0.3)));
}
function promote(u, to) {
  if (!u || !alive(u) || !jobs[to] || u.id === to) return false;
  let hp = afterPromotion(u, to);
  u.id = to;
  u.hp = hp;
  u.study = null;
  return true;
}
function settleLegacyTraining() {
  for (let group of forces())
    for (let u of group) {
      if (u.study && jobs[u.study.to] && alive(u)) promote(u, u.study.to);
    }
}
function learn(k, n) {
  if (!active()) return;
  let u = trainee(k);
  if (!u || !alive(u) || u.study || !D(u).next[n]) return;
  let e = D(u).next[n],
    z = jobs[e.to],
    future = { ...u, id: z.id, hp: afterPromotion(u, z.id) };
  let info = u.xp < e.xp ? 'Не хватает опыта — ' + (e.xp - u.xp) + '.' : '';
  let change =
    '<div class="promoteRow"><div>' +
    avatar(u, 70) +
    '<b>' +
    u.hp +
    '/' +
    maxhp(u) +
    ' ОЗ</b></div><b>→</b><div>' +
    avatar(future, 70) +
    '<b class="plus">' +
    future.hp +
    '/' +
    maxhp(future) +
    ' ОЗ</b></div></div>';
  dialog(
    z.name,
    change +
      '<p class="hint center">' +
      'Сразу после улучшения · +30% ОЗ' +
      '</p>' +
      statBlock(fighter(future, k)) +
      skillLine(z) +
      '<div class="panel">Жалованье за день <b class="gold">' +
      upkeep(u) +
      ' → ' +
      upkeep(u, z) +
      '</b><small>Баланс казны · ' +
      sign(net() + upkeep(u) - upkeep(u, z)) +
      ' м/д</small></div>' +
      (info ? '<p class="dangerText">' + info + '</p>' : '') +
      btn(
        'Улучшить · ' + e.xp + ' оп.',
        'upgrade(' + k + ',' + n + ')',
        'main wide',
        !!info || !suits(S.role, z.id)
      ) +
      btn('Назад', 'trainingBack(' + k + ')', 'wide'),
    false
  );
}
function upgrade(k, n) {
  if (!active()) return;
  let u = trainee(k);
  if (!u || !alive(u)) return;
  let e = D(u).next[n];
  if (!e || !suits(S.role, e.to) || u.study || u.xp < e.xp) return;
  const from = u.id;
  if (!promote(u, e.to)) return;
  (u.trainingPath ??= []).push({ from, paid: e.xp });
  u.xp -= e.xp;
  save();
  hud();
  pins();
  trainingBack(k >= 100 ? 100 + rosterSlots().indexOf(u) : k);
  juicePromote(u);
  sfx('promotion');
}
function recoverGarrisons() {
  for (let i of keeps)
    if (S.held[i])
      for (let u of S.forts[i])
        if (alive(u)) u.hp = Math.min(maxhp(u), u.hp + Math.ceil(maxhp(u) / (undead(D(u)) ? 4 : 2)));
}
function hasInfirmary() {
  return active() && S.attack === -1 && !S.road && S.held[S.pos] && ['keep', 'town'].includes(kind(S.pos));
}
function wounds(u) {
  return u && alive(u) ? Math.max(0, maxhp(u) - u.hp) : 0;
}
function carePlan(place) {
  if (!hasInfirmary()) return [];
  let slots = rosterSlots(),
    list = place === -1 ? slots.slice(0, 8) : [slots[place]];
  return list
    .filter(u => wounds(u))
    .map(u => {
      let missing = wounds(u),
        perCoin = kind(S.pos) === 'keep' && undead(D(u)) ? 1 : 2,
        price = Math.ceil(missing / perCoin);
      if (place !== -1 && S.gold > 0 && S.gold < price) return { u, price: S.gold, hp: S.gold * perCoin };
      return { u, price, hp: missing };
    });
}
function treat(place) {
  let plan = carePlan(place),
    price = plan.reduce((sum, v) => sum + v.price, 0);
  if (!plan.length || price > S.gold || price <= 0) return;
  S.gold -= price;
  for (let h of plan) h.u.hp += h.hp;
  save();
  hud();
  sfx('heal');
  infirmary();
}
function infirmary() {
  if (!hasInfirmary()) return;
  let slots = rosterSlots(),
    bill = carePlan(-1).reduce((s, h) => s + h.price, 0);
  let body =
    '<div class="row"><b>' +
    home(S.pos) +
    '</b><b class="gold">' +
    icon('coin', 18) +
    ' ' +
    S.gold +
    '</b></div><p class="hint">За каждые 2 недостающих ОЗ · 1 монета. Цена округляется вверх.</p>';
  body += btn('Эликсиры', 'apothecary()', 'wide');
  if (kind(S.pos) === 'keep' && slots.some(u => u && undead(D(u))))
    body += '<p class="hint">В замке лечение нежити стоит 1 монету за 1 ОЗ.</p>';
  if (bill) body += btn('Весь строй · ' + bill + ' м.', 'treat(-1)', 'main wide', bill > S.gold);
  if (!slots.some(wounds)) body += '<div class="panel center plus">Все бойцы здоровы</div>';
  for (let a = 0; a < slots.length / 8; a++) {
    let cards = '';
    for (let n = a * 8; n < a * 8 + 8; n++) {
      let c = carePlan(n)[0];
      if (!c) continue;
      let { u, price, hp } = c;
      let action = btn('+' + hp + ' ОЗ · ' + price + ' м.', 'treat(' + n + ')', '', S.gold < price);
      cards +=
        '<div class="patient">' +
        avatar(u, 44) +
        '<div><b>' +
        rankName(u) +
        '</b>' +
        hpbar(u.hp, maxhp(u)) +
        '<small>' +
        u.hp +
        '/' +
        maxhp(u) +
        ' ОЗ</small></div>' +
        action +
        '</div>';
    }
    if (cards) body += '<h3 class="careGroup">' + ['В строю', 'Лагерь', 'Гарнизон'][a] + '</h3>' + cards;
  }
  dialog('Лечение', body + btn('К отряду', 'army()', 'wide'));
}

const prices18 = [16, 22, 22, 18];
const uses18 = ['+40% ОЗ', '+5 к силе', '+4 к броне и оберегу', '+4 к инициативе'];
function flasks() {
  return S.flasks || (S.flasks = [1, 1, 1, 1]);
}
function infused(u, id) {
  return u.brewDay === S.day && !!u.brews?.includes(id);
}
function brewBoost(u, col) {
  if (!u.brews || u.brewDay !== S.day) return 0;
  return u.brews.reduce((v, i) => v + relics[i][col], 0);
}
function openTonics() {
  if (!active()) return;
  if (!rosterFocus || !rosterSlots().includes(rosterFocus)) rosterFocus = S.army[0];
  openBag();
}
function brewTip(id) {
  toast(relics[id][0] + ' · ' + uses18[id - 16] + (id === 16 ? '' : ' · До рассвета'));
}
function drinkBrew(u, id) {
  if (
    !active() ||
    !u ||
    !alive(u) ||
    !rosterSlots().includes(u) ||
    !Number.isInteger(id) ||
    id < 16 ||
    id > 19
  )
    return;
  let doses = flasks(),
    j = id - 16;
  if (!doses[j]) {
    toast('Эликсир закончился');
    return;
  }
  if (id === 16) {
    if (!wounds(u)) {
      toast('Здоровье полное');
      return;
    }
    u.hp += Math.min(wounds(u), Math.ceil(maxhp(u) * 0.4));
  } else {
    if (infused(u, id)) {
      toast('Уже действует до рассвета');
      return;
    }
    if (u.brewDay !== S.day) {
      u.brewDay = S.day;
      u.brews = [];
    }
    u.brews.push(id);
  }
  doses[j]--;
  rosterFocus = u;
  save();
  hud();
  sfx('heal');
  openBag(-1, true);
  return true;
}
function apothecary() {
  if (!hasInfirmary()) return;
  let header =
    '<div class="row"><b>' +
    home(S.pos) +
    '</b><b class="gold">' +
    icon('coin', 18) +
    ' ' +
    S.gold +
    '</b></div>';
  let body = prices18
    .map((price, j) => {
      let id = 16 + j;
      return (
        '<div class="patient"><img width="44" src="' +
        relicArt(id).toDataURL() +
        '"><div><b>' +
        relics[id][0] +
        ' ×' +
        flasks()[j] +
        '</b><small>' +
        uses18[j] +
        (j ? ' · До рассвета' : '') +
        '</small></div>' +
        btn('Купить · ' + price + ' м.', 'buyBrew(' + id + ')', '', S.gold < price) +
        '</div>'
      );
    })
    .join('');
  dialog(
    'Эликсиры',
    header + body + btn('В инвентарь', 'openTonics()', 'wide main') + btn('Лечение', 'infirmary()', 'wide')
  );
}
function buyBrew(id) {
  let k = id - 16,
    cost = prices18[k];
  if (!hasInfirmary() || !cost || S.gold < cost) return;
  if (!roomInBag(id)) {
    toast('Инвентарь заполнен');
    return;
  }
  S.gold -= cost;
  flasks()[k]++;
  save();
  hud();
  sfx('spend');
  apothecary();
}
function groups() {
  return [S.army, S.reserve, S.forts[S.pos]];
}
function group(mode) {
  if (!active()) return;
  if (mode === 0 && S.reserve.length + S.army.length <= capacity + 1) S.reserve.push(...S.army.splice(1));
  if (mode === 1) S.army.push(...S.reserve.splice(0, capacity - S.army.length));
  if (mode === 2 && S.army.length > 1 && S.reserve.length >= S.army.length - 1) {
    let a = S.reserve.splice(0, S.army.length - 1);
    S.reserve.unshift(...S.army.splice(1));
    S.army.push(...a);
  }
  save();
  hud();
  camp();
}
function manage(a, k, tab) {
  let u = groups()[a][k];
  if (u === S.army[0]) return;
  let ops = groups()
    .map((g, b) =>
      b === a || (b === 2 && (S.road || !keeps.includes(S.pos) || !S.held[S.pos]))
        ? ''
        : btn(
            ['В строй', 'В резерв', 'В гарнизон'][b] + (g.length === capacity ? ' · обмен' : ''),
            'transfer(' + [a, k, b] + ')',
            'wide'
          )
    )
    .join('');
  dialog(
    rankName(u),
    pane(u, '<b>' + u.xp + ' оп.</b>', skillLine(D(u))) +
      ops +
      btn('Распустить', 'dismiss(' + [a, k, tab] + ')', 'wide danger') +
      btn('Назад', 'camp(' + tab + ')', 'wide')
  );
}
function transfer(a, k, b, j = -1) {
  if (
    !active() ||
    (S.road && (a === 2 || b === 2)) ||
    a === b ||
    (!a && !k) ||
    (b === 2 && !keeps.includes(S.pos))
  )
    return;
  let from = groups()[a],
    to = groups()[b],
    u = from[k];
  if (!u) return;
  if (to.length < capacity) to.push(from.splice(k, 1)[0]);
  else if (j === -1) {
    dialog(
      'Кого заменить?',
      to
        .map((v, i) => (!b && !i ? '' : pane(v, btn('Обмен', 'transfer(' + [a, k, b, i] + ')', ''))))
        .join('') + btn('Назад', 'camp()', 'wide')
    );
    return;
  } else if ((!b && !j) || !to[j]) return;
  else [from[k], to[j]] = [to[j], from[k]];
  save();
  hud();
  pins();
  camp(a === 2 || b === 2 ? 1 : 0);
}
function dismiss(a, k, tab) {
  let u = groups()[a][k];
  if (!u || (!a && !k)) return;
  dialog(
    'Распустить бойца?',
    pane(u) +
      '<p>Боец уйдёт безвозвратно. Он может примкнуть к противнику или собрать бродячий отряд. Затраты на улучшения не возвращаются.</p>' +
      btn('Распустить', 'release(' + [a, k, tab] + ')', 'danger wide') +
      btn('Отмена', 'camp(' + tab + ')', 'wide'),
    false
  );
}
function release(a, k, tab) {
  if (!active() || (!a && !k) || !groups()[a][k]) return;
  let u = groups()[a].splice(k, 1)[0];
  let msg = desert(u, S.pos);
  redraw();
  camp(tab);
  toast(msg);
}
function disband(which, confirmIt = false) {
  if (!active() || !groups()[which]) return;
  let list = groups()[which],
    cut = which === 0 ? 1 : 0,
    band = list.slice(cut);
  if (!band.length) return;
  if (!confirmIt) {
    dialog(
      'Распустить группу?',
      '<div class="line wrapIcons">' +
        band.map(u => avatar(u, 36)).join('') +
        '</div><p>Бойцов уйдёт — ' +
        band.length +
        '. Жалованье уменьшится на ' +
        wage(band) +
        ' мон. за день.</p><p class="dangerText">Они могут стать вашими противниками. Решение необратимо.</p>' +
        btn('Распустить группу', 'disband(' + which + ',true)', 'wide danger') +
        btn('Назад', 'camp(' + (which === 2 ? 1 : 0) + ')', 'wide'),
      false
    );
    return;
  }
  list.splice(cut);
  let joined = 0;
  for (let u of band) {
    salvage(u);
    let allies = S.bots.filter(b => !b.out && suits(b.role, u.id) && b.recruits.length < capacity - 1);
    if (allies.length && rnd(2) === 0) {
      allies[rnd(allies.length)].recruits.push(u.id);
      joined++;
    } else S.graves.push({ deserter: u.id, delay: 1, i: S.pos });
  }
  redraw();
  camp(which === 2 ? 1 : 0);
  toast('К врагам · ' + joined + ' &nbsp; В бродяги · ' + (band.length - joined));
}
