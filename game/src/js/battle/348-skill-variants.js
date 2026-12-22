// 6.2 ability families. The first fork of a career line fixes a family,
// every later promotion offers variants of that family only.
// Fighter statuses use the shared format u.statuses = [{ kind, turns, charges, src }].
//   src    index of the caster in all(b); the status ticks at the caster's turn start
//   own    the status ticks at the bearer's own turn start instead
//   turns  remaining ticks, charges  remaining blocked hits
const skillFamilies = {
  shield: ['Щит', '#7fb2e5'],
  fury: ['Ярость', '#e8654f'],
  mercy: ['Целительство', '#74d68f'],
  hex: ['Порча', '#b48af0'],
  command: ['Поддержка', '#ecc45f'],
  venom: ['Яд', '#a5d23c'],
  fire: ['Огонь', '#ff9440'],
  charge: ['Натиск', '#d8a46a'],
  pike: ['Строй копий', '#c9b36a'],
  arrows: ['Стрелы', '#79cbe6'],
  precision: ['Меткость', '#e6e6e6'],
  reap: ['Жатва', '#5fc4b4'],
  stone: ['Камни', '#b9a27f'],
  money: ['Деньги', '#f0c419'],
  loot: ['Добыча', '#d0704f'],
  savings: ['Сбережения', '#5fb0a0']
};
Object.assign(abilities, {
  bulwark: [
    'Стена щитов',
    'Защитник и соседние союзники получают барьер. Барьер полностью поглощает первый удар и держится до следующего хода защитника.'
  ],
  aegis: [
    'Эгида',
    'Выберите союзника. Он полностью отражает следующие три удара. Эгида держится два хода защитника.'
  ],
  rampage: ['Неудержимость', 'Удар 125%. После любого убийства боец ходит ещё раз, раз за раунд.'],
  bloodrage: ['Кровавая ярость', 'Удар 120%. Возвращает 45% нанесённого урона в ОЗ.'],
  frenzy: [
    'Безумие',
    'Удар 110%. Чем меньше ОЗ у бойца, тем сильнее удар: почти двойной урон при последних ОЗ.'
  ],
  mend: ['Сильное лечение', 'Выберите союзника. Лечит на 40 + 30% ОЗ и снимает яд.'],
  sanctuary: [
    'Неуязвимость',
    'Выберите союзника. До следующего хода целителя его нельзя ранить и убить. Лечит на 20 + 10% ОЗ.'
  ],
  disarm: ['Бессилие', 'Удар 40%. На своём следующем ходу цель не наносит урона.'],
  mark: [
    'Метка жертвы',
    'Удар 60%. До следующего хода колдуна все удары отряда по цели наносят двойной урон.'
  ],
  swift: ['Попутный ветер', 'Все союзники получают +2 шага и +25% к урону на своём следующем ходу.'],
  farsight: [
    'Орлиный взор',
    'Удар 130%. До следующего хода заклинателя стрелки и маги отряда бьют на одну клетку дальше и на 15% сильнее.'
  ],
  plague: ['Мор', 'Обычный удар. Цель и враги рядом с ней отравлены на три хода. Нежить невосприимчива.'],
  cripple: ['Парализующий яд', 'Обычный удар. Яд на три хода, и на следующем ходу цель теряет один шаг.'],
  firebomb: [
    'Зажигательный снаряд',
    'Удар по цели, соседи цели получают 60%. Все задетые горят: −5 ОЗ в начале хода.'
  ],
  lance: ['Пронзающий удар', 'Удар по цели и 90% врагу прямо за ней.'],
  sweep: ['Размах', 'Удар по цели и 80% всем другим врагам рядом с бойцом.'],
  brace: [
    'Упор копий',
    'Обычный удар. До следующего хода копейщик и соседние союзники получают на 30% меньше урона. Кто ударит их вблизи, получает ответ в 60% урона.'
  ],
  pin: ['Пригвоздить', 'Удар 120%. На следующем ходу цель теряет один шаг: либо идёт, либо бьёт.'],
  aimed: ['Прицельный выстрел', 'Удар 135%. Не учитывает броню и укрытие.'],
  execute: ['Добивание', 'Удар 110%. По цели с половиной ОЗ или меньше урон двойной.'],
  barrage: ['Шквал', 'Два удара по одной цели, по 65% каждый. Каждый снимает барьер или заряд защиты.'],
  siphon: ['Перелив', 'Удар 130%. Лечит самого раненого союзника на весь нанесённый урон.'],
  wail: [
    'Вой',
    'Все враги в радиусе атаки, не меньше двух клеток, получают 90% магического урона и теряют шаг на следующем ходу.'
  ],
  daze: ['Оглушение', 'Удар 80%. Цель пропускает свой следующий ход.'],
  ricochet: ['Рикошет', 'Удар по цели и 60% ближайшему другому врагу в двух клетках от неё.']
});
abilities.drain = ['Жатва', 'Удар 120%. Возвращает здоровье в размере нанесённого урона.'];
Object.assign(briefSkill, {
  bulwark: '1 удар',
  aegis: '3 удара',
  rampage: '125% +ход',
  bloodrage: '120% +45%',
  frenzy: '110–200%',
  mend: '+40 +30%',
  sanctuary: '0 урона',
  disarm: '40% · 0',
  mark: '×2',
  swift: '+2 +25%',
  farsight: '130% +1',
  plague: '−6 × 3',
  cripple: '−1',
  firebomb: '−5',
  lance: '+90%',
  sweep: '+80%',
  brace: '60%',
  pin: '−1',
  aimed: '135%',
  execute: '×2',
  barrage: '2 × 65%',
  siphon: '+100%',
  wail: '90%',
  daze: '−1 ход',
  ricochet: '+60%'
});
// Older ability each variant borrows its icon and battle animation from.
const variantLook = {
  bulwark: 'cover',
  aegis: 'cover',
  rampage: 'strike',
  bloodrage: 'drain',
  frenzy: 'strike',
  mend: 'heal',
  sanctuary: 'purge',
  disarm: 'curse',
  mark: 'curse',
  swift: 'rush',
  farsight: 'volley',
  plague: 'venom',
  cripple: 'venom',
  firebomb: 'strike',
  lance: 'rush',
  sweep: 'strike',
  brace: 'cover',
  pin: 'volley',
  aimed: 'strike',
  execute: 'strike',
  barrage: 'volley',
  siphon: 'drain',
  wail: 'curse',
  daze: 'strike',
  ricochet: 'volley'
};
for (const [key, like] of Object.entries(variantLook))
  if (!sigils[key]) sigils[key] = sigils[like] || sigils.strike;

// Visual cue from the abilityfx branch (fx/078-ability-fx.js), if present.
function abilityCue(kind, u, opts) {
  if (typeof abilityFx === 'function') abilityFx(kind, u, opts);
}
const selfSkill = s =>
  ['heal', 'purge', 'cover', 'rebirth', 'empower', 'bulwark', 'swift', 'wail'].includes(s);
const allySkill = s => ['haste', 'aegis', 'mend', 'sanctuary'].includes(s);
const supportSkill = s => selfSkill(s) || allySkill(s);
const skillCooldown = s => ({ wail: 3, disarm: 4, daze: 4 })[s] || (supportSkill(s) ? 2 : 3);
const poisonSkill = s => ['venom', 'plague', 'cripple'].includes(s);
const familyOf = id => jobs[id]?.family || '';
function familyName(key) {
  return skillFamilies[key]?.[0] || '';
}
function familyTag(id) {
  const f = familyOf(id);
  if (!f) return '';
  return (
    '<span class="familyTag" style="--fam:' + skillFamilies[f][1] + '">' + skillFamilies[f][0] + '</span>'
  );
}

function status(u, kind) {
  return u?.statuses?.find(x => x.kind === kind) || null;
}
function addStatus(u, kind, opts = {}) {
  dropStatus(u, kind);
  (u.statuses ||= []).push({ kind, ...opts });
  abilityCue(kind, u, opts);
}
function dropStatus(u, kind) {
  if (u.statuses) u.statuses = u.statuses.filter(x => x.kind !== kind);
}
// A hit on this fighter is fully stopped (invulnerability, barrier or aegis charge).
const warded = u => !!(status(u, 'invuln') || status(u, 'absorb') || status(u, 'block'));
function allyTargets(b, a, s = a.skill) {
  if (s === 'haste') return hasteTargets(b, a);
  return side(b, a).filter(onField);
}
// Called once per normal turn start (not for bonus actions), before poison ticks.
function turnStartEffects(b, a) {
  const me = all(b).indexOf(a);
  for (const f of all(b)) {
    if (!f.statuses?.length) continue;
    f.statuses = f.statuses.filter(x => {
      // A status whose caster has fallen ends at the bearer's own turn.
      if (!x.own && f === a && x.src !== me && !onField(all(b)[x.src] || {})) return false;
      const mine = x.own ? f === a : x.src === me;
      if (!mine) return true;
      x.turns = (x.turns || 1) - 1;
      return x.turns > (x.own ? -1 : 0);
    });
  }
  const move = status(a, 'buff-move');
  if (move) {
    a.spent = (a.spent || 0) - 2;
    dropStatus(a, 'buff-move');
  }
}
// Damage multiplier of the variant itself and of statuses. Returns 0 for a stopped hit.
function variantFactor(b, a, t, s) {
  if (warded(t) || status(a, 'disarm')) return 0;
  let f =
    {
      rampage: 1.25,
      drain: 1.2,
      bloodrage: 1.2,
      disarm: 0.4,
      farsight: 1.3,
      mark: 0.6,
      aimed: 1.35,
      pin: 1.2,
      siphon: 1.3,
      execute: 1.1,
      barrage: 0.65,
      wail: 0.9,
      daze: 0.8
    }[s] || 1;
  if (s === 'frenzy') f = 1.1 * (1 + 0.8 * (1 - a.hp / a.max));
  if (s === 'execute' && t.hp * 2 <= t.max) f *= 2;
  const mark = status(t, 'mark');
  if (mark && a.foe !== t.foe) f *= mark.mul || 2;
  if (status(a, 'buff-dmg')) f *= 1.25;
  if (status(a, 'buff-range') && D(a).ranged) f *= 1.15;
  if (status(t, 'brace')) f *= 0.7;
  return f;
}
const piercing = s => s === 'aimed';
const wailRadius = a => Math.max(2, reachOf(D(a)));
function rangeBonus(a) {
  return status(a, 'buff-range') && D(a).ranged ? 1 : 0;
}
// Spend one protection layer of the target after a hit. Invulnerability is never spent.
function spendWard(t) {
  if (status(t, 'invuln')) return;
  if (status(t, 'absorb')) return dropStatus(t, 'absorb');
  const block = status(t, 'block');
  if (block && --block.charges <= 0) dropStatus(t, 'block');
}
function mostWounded(list) {
  return list.filter(u => u.hp < u.max).sort((u, v) => u.hp / u.max - v.hp / v.max)[0] || null;
}
// AI choice for skills cast on a single ally. Returns null when the skill is not worth it.
function allyPick(b, a, s, foes) {
  const list = allyTargets(b, a, s);
  if (!list.length) return null;
  if (s === 'haste') {
    // Only hand a turn to an ally that can strike right away.
    const ready = list.filter(u => foes.some(t => canReach(b, u, t)));
    return ready.sort((u, v) => v.atk - u.atk)[0] || null;
  }
  if (s === 'mend') {
    const u = list.slice().sort((u, v) => v.max - v.hp - (u.max - u.hp))[0];
    return u.max - u.hp >= 25 ? u : null;
  }
  const threatened = list.filter(u => !warded(u) && foes.some(t => canReach(b, t, u)));
  const pool = threatened.length ? threatened : list.filter(u => !warded(u));
  const weak = pool.slice().sort((u, v) => u.hp / u.max - v.hp / v.max)[0];
  if (!weak) return null;
  if (s === 'sanctuary') return weak.hp / weak.max < 0.6 ? weak : null;
  if (s === 'aegis') return threatened.length ? weak : null;
  return null;
}
// AI gate for self-cast variants. Older skills keep their checks in choose().
function selfWorth(b, a, s, friends, foes) {
  switch (s) {
    case 'bulwark':
      return friends.some(u => u !== a && gridDist(u.pos, a.pos) === 1 && !warded(u));
    case 'swift':
      return friends.length > 1 && !friends.some(u => status(u, 'buff-move'));
    case 'wail':
      return foes.some(t => gridDist(t.pos, a.pos) <= wailRadius(a));
  }
  return true;
}
// Extra AI score for a single-target variant against v.
function variantScore(s, v, friends) {
  if (['firebomb', 'lance', 'sweep', 'ricochet', 'plague'].includes(s)) return 6;
  if (s === 'disarm') return v.atk * 0.5;
  if (s === 'daze') return v.atk * 0.4;
  if (s === 'mark') return friends.length > 1 ? 4 * (friends.length - 1) : -20;
  if (s === 'pin' || s === 'cripple') return 3;
  if (s === 'farsight') return 4 * (friends.length - 1);
  return 0;
}
// Resolve one of the 6.2 variants. Returns false for skills handled by the old code.
function variantAction(b, a, v, s, x) {
  const { hit, heal, events, friends } = x,
    me = all(b).indexOf(a),
    foes = foesOf(b, a),
    near = (p, list) => list.filter(u => onField(u) && gridDist(u.pos, p) === 1);
  const touch = (t, kind) => {
    if (!events.some(([u]) => u === t)) events.push([t, 0]);
    abilityCue(kind, t);
  };
  const poisonUp = (t, turns) => {
    if (!onField(t) || immune(t)) return;
    t.poison = Math.max(t.poison || 0, turns);
    t.venomFrom = me;
    abilityCue('poison', t);
  };
  switch (s) {
    case 'bulwark':
      for (const t of [a, ...near(a.pos, friends)]) {
        addStatus(t, 'absorb', { src: me, turns: 1, charges: 1 });
        touch(t, 'absorb');
      }
      return true;
    case 'aegis':
      addStatus(v, 'block', { src: me, turns: 2, charges: 3 });
      touch(v, 'block');
      return true;
    case 'sanctuary':
      addStatus(v, 'invuln', { src: me, turns: 1 });
      heal(v, 20 + Math.round(v.max * 0.1));
      touch(v, 'invuln');
      return true;
    case 'mend':
      if (v.poison) a.cleansed = (a.cleansed || 0) + 1;
      v.poison = 0;
      heal(v, 40 + Math.round(v.max * 0.3) + 3 * skillRank(a));
      touch(v, 'heal-strong');
      return true;
    case 'swift':
      for (const t of friends) {
        addStatus(t, 'buff-move', { own: true, turns: 2, charges: 1 });
        addStatus(t, 'buff-dmg', { own: true, turns: t === a ? 2 : 1 });
        touch(t, 'buff-move');
      }
      return true;
    case 'farsight':
      hit(v);
      for (const t of friends) {
        addStatus(t, 'buff-range', { src: me, turns: 1 });
        touch(t, 'buff-range');
      }
      return true;
    case 'brace':
      hit(v);
      for (const t of [a, ...near(a.pos, friends)]) {
        addStatus(t, 'brace', { src: me, turns: 1 });
        touch(t, 'guard-team');
      }
      return true;
    case 'wail':
      for (const t of foes.filter(t => gridDist(t.pos, a.pos) <= wailRadius(a)))
        if (hit(t) && alive(t)) t.frost22 = 1;
      return true;
    case 'rampage':
    case 'frenzy':
    case 'aimed':
    case 'execute':
      hit(v);
      if (s !== 'aimed' && s !== 'execute') abilityCue('rage', a);
      return true;
    case 'bloodrage': {
      const n = hit(v);
      heal(a, Math.round(n * 0.45));
      abilityCue('lifesteal', a);
      return true;
    }
    case 'siphon': {
      const n = hit(v),
        t = mostWounded(friends) || a;
      heal(t, n);
      abilityCue('lifesteal', t);
      return true;
    }
    case 'disarm':
      hit(v);
      if (alive(v)) {
        addStatus(v, 'disarm', { own: true, turns: 1 });
        abilityCue('curse', v);
      }
      return true;
    case 'mark':
      hit(v);
      if (alive(v)) addStatus(v, 'mark', { src: me, turns: 1, mul: 2 });
      return true;
    case 'plague':
      hit(v);
      for (const t of [v, ...near(v.pos, foes)]) poisonUp(t, 3);
      return true;
    case 'cripple':
      if (hit(v) && alive(v)) {
        poisonUp(v, 3);
        v.frost22 = 1;
      }
      return true;
    case 'pin':
      if (hit(v) && alive(v)) v.frost22 = 1;
      return true;
    case 'daze':
      if (hit(v) && alive(v) && !isBoss22(v)) v.stunned = true;
      return true;
    case 'firebomb': {
      const around = near(v.pos, foes);
      if (hit(v) && alive(v)) v.burning = true;
      for (const t of around) if (hit(t, 0.6) && alive(t)) t.burning = true;
      abilityCue('burn', v);
      return true;
    }
    case 'lance': {
      const p = ahead19(v.pos, advanceDir(a)),
        back = foes.find(t => t !== v && t.pos === p && onField(t));
      hit(v);
      if (back) hit(back, 0.9);
      return true;
    }
    case 'sweep': {
      const around = near(a.pos, foes).filter(t => t !== v);
      hit(v);
      for (const t of around) hit(t, 0.8);
      return true;
    }
    case 'ricochet': {
      hit(v);
      const next = foes
        .filter(t => t !== v && onField(t) && gridDist(t.pos, v.pos) <= 2)
        .sort((t, u) => gridDist(t.pos, v.pos) - gridDist(u.pos, v.pos))[0];
      if (next) hit(next, 0.6);
      return true;
    }
    case 'barrage':
      hit(v);
      if (onField(v)) hit(v);
      return true;
  }
  return false;
}
// Spear stance: a melee attacker that hit the bracer takes 60% of the bracer's damage back.
function braceReply(b, a, events) {
  if (!alive(a)) return;
  for (const [t] of events) {
    if (t.foe === a.foe || !alive(t) || !status(t, 'brace') || gridDist(t.pos, a.pos) !== 1) continue;
    if (warded(a)) {
      spendWard(a);
      continue;
    }
    const [lo] = damageRange(b, t, a);
    const n = Math.min(a.hp, Math.max(1, Math.round(lo * 0.6)));
    a.hp -= n;
    a.hurt = (a.hurt || 0) + n;
    t.dealt = (t.dealt || 0) + n;
    events.push([a, -n]);
    return;
  }
}
function variantRankText(u) {
  const t = skillRank(u);
  switch (u.skill) {
    case 'mend':
      return t ? 'Бонус ранга к лечению +' + 3 * t : '';
    case 'aegis':
      return 'Отражает 3 удара';
  }
  return '';
}
// Effect chips for the unit card.
function effectMarks(u) {
  const label = {
    invuln: 'Неуязвимость',
    absorb: 'Барьер · 1 удар',
    block: 'Эгида',
    mark: 'Метка жертвы · ×2',
    disarm: 'Бессилие',
    'buff-move': 'Попутный ветер · +2 шага',
    'buff-dmg': 'Попутный ветер · +25%',
    'buff-range': 'Орлиный взор · +1',
    brace: 'Упор копий'
  };
  const icon = {
    invuln: 'sanctuary',
    absorb: 'bulwark',
    block: 'aegis',
    mark: 'mark',
    disarm: 'disarm',
    'buff-move': 'swift',
    'buff-dmg': 'swift',
    'buff-range': 'farsight',
    brace: 'brace'
  };
  return (u.statuses || [])
    .filter(x => label[x.kind])
    .map(
      x =>
        '<span>' +
        activeIcon(icon[x.kind], 19) +
        ' ' +
        label[x.kind] +
        (x.kind === 'block' ? ' · ' + x.charges : '') +
        '</span>'
    )
    .join('');
}
// Personal bonuses for the 6.2 jobs, in the same categories as the older ones.
personalBonus(
  'Урон рядом с союзником',
  (b, a) => side(b, a).some(u => onField(u) && u.pos !== a.pos && gridDist(u.pos, a.pos) === 1),
  {
    shieldlord: 14,
    shieldbrother: 15,
    halberd: 12
  }
);
personalBonus('Урон со второго раунда', b => b.round >= 2, {
  herald: 8,
  mender: 10,
  wayfarer: 10,
  lightbearer: 13,
  exarch: 13
});
personalBonus('Урон по целям с половиной ОЗ или меньше', (b, a, t) => t.hp * 2 <= t.max, {
  doomsayer: 12,
  grandinq: 15,
  anathema: 16,
  khan: 15
});
personalBonus('Урон по воинам ближнего боя', (b, a, t) => !D(t).ranged, {
  wraith: 10,
  dread: 13,
  keener: 13,
  specter: 14
});
personalBonus('Урон с расстояния от трёх клеток', (b, a, t) => gridDist(a.pos, t.pos) >= 3, {
  galeshot: 11,
  skylord: 15,
  marksman: 14,
  slingmaster: 13,
  culverin: 15
});
personalBonus('Урон по целям с полной шкалой ОЗ', (b, a, t) => t.hp === t.max, {
  deadeye: 16,
  sharpsling: 11
});
personalBonus('Урон после движения', (b, a) => a.spent > 0, {
  hussar: 12,
  reaver: 13,
  cataphract: 13
});
personalBonus('Урон при ОЗ ниже половины', (b, a) => a.hp * 2 < a.max, {
  reaverFoot: 17
});
personalBonus('Урон по раненым целям', (b, a, t) => t.hp < t.max, {
  nightblade: 14,
  headhunter: 12,
  skullcracker: 14,
  plaguelord: 14,
  blight: 14
});
personalBonus('Урон по целям с бронёй от 5', (b, a, t) => armor(t) >= 5, {
  petardier: 15
});
