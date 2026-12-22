const combatTypes = {
  spear: 'Копья',
  cav: 'Конница',
  sword: 'Мечи',
  bow: 'Луки',
  sling: 'Метатели',
  artillery: 'Артиллерия',
  mage: 'Маги',
  spirit: 'Духи',
  undead: 'Мертвецы',
  beast: 'Звери'
};
const counters = {
  spear: { cav: 1.35, sword: 0.8, beast: 1.15 },
  cav: { spear: 0.8, sword: 1.3, bow: 1.2, sling: 1.2, artillery: 1.3, mage: 1.1 },
  sword: { spear: 1.3, cav: 0.85 },
  bow: { cav: 0.9, mage: 1.1, undead: 0.85 },
  artillery: { sword: 1.15, spear: 1.15, cav: 0.8 },
  sling: { mage: 1.2, spirit: 0.8, undead: 1.25 },
  mage: { spirit: 1.5, undead: 1.2 },
  spirit: { spear: 1.25, cav: 1.25, sword: 1.25, bow: 1.25, sling: 1.25, mage: 0.7, beast: 1.1 },
  undead: { mage: 0.9 },
  beast: { spear: 1.1, cav: 1.1, sword: 1.1, spirit: 0.9 }
};
const typeMul = (a, t) => counters[D(a).cls]?.[D(t).cls] ?? 1;
function unitMatchups(id) {
  const entries = Object.entries(counters[jobs[id].cls]);
  const list = positive =>
    entries.filter(([, v]) => (positive ? v > 1 : v < 1)).map(([k, v]) => combatTypes[k] + ' ×' + v);
  return { strong: list(true), weak: list(false) };
}
// Final specializations can also be inherited from a sibling through mastery.
const specialties = {
  banner: ['Знамя · соседям +2 брони', 'king wall vow northguard wolfguard'],
  opener: ['Первый удар +25%', 'falcon champ peregrine darkguard'],
  splash: ['Соседу цели 30% урона', 'storm slingman giant axeman rockshot'],
  clear: ['Игнорирует укрытие', 'eagle silent longbow'],
  wound: ['По раненым +20%', 'shadow spy hunterking yew raiderFoot slingchief'],
  mend: ['В начале хода +4 ОЗ', 'oak boneking abbot prior patriarch hierophant'],
  spell: ['Сила умений +15%', 'oracle dawn aurora tempest squall archwizard'],
  leech: ['Возвращает 15% урона в ОЗ', 'eclipse lich umbra bloodaxe'],
  siege: ['По гарнизону +50% · без укрытия', 'catapult mortar'],
  blast: ['При убийстве взрыв −12 ОЗ', 'firebrand'],
  stun: ['25% пропустить ход цели', 'stoneshot'],
  stagger: ['15% замедлить цель', 'slinger skirmisher'],
  fire: ['Ожог −5 ОЗ', 'grenadier'],
  boom: ['Соседям цели −2 инициативы', 'gunner'],
  heavy: ['По гарнизону +25%', 'bombard'],
  pack: ['За каждого союзного всадника +10%', 'varg outrider'],
  tribute: ['За каждую мельницу +5%', 'runa'],
  grave: ['За каждого павшего +5%', 'morana'],
  rage: ['При половине ОЗ +20%', 'lord']
};
const talentById = {};
for (const [key, [, ids]] of Object.entries(specialties))
  for (const id of ids.split(' ')) talentById[id] = key;
const talent = (u, key) => talentById[u.id] === key || talentById[u.mastery] === key;
const leaderPerks = [
  'Аура веры · соседи получают меньше урона',
  'Чародей · ускорение снимает яд и проклятие',
  'Холод могилы · удар снижает инициативу',
  'Глаз · по не ходившим врагам +10%'
];
function unitPassives(id) {
  const d = jobs[id],
    t = d.tier;
  const text = {
    spear: 'В строю −' + (5 + 3 * t) + '%',
    cav: 'Первый удар +' + (10 + 5 * t) + '%',
    sword: 'В ближнем бою −' + (8 + 3 * t) + '%',
    bow: 'По раненым +' + (5 + 2 * t) + '%',
    sling: 'Игнорирует 40% брони',
    artillery: 'Игнорирует 40% брони',
    mage: 'Против духов +' + (10 + 5 * t) + '%',
    spirit: 'Бестелесность · −' + phasing(d) + '%',
    undead: 'Иммунитет к яду · +1 ОЗ',
    beast: 'Физический урон −10%'
  };
  return [
    combatTypes[d.cls] + ' · ' + text[d.cls],
    personalPerks[id]?.text,
    d.skill === 'rampage' && 'Ярость · после убийства ещё один ход раз за раунд',
    d.lead &&
      (d.role === 1 && d.skill !== 'haste' ? 'Порча · проклятие отравляет цель' : leaderPerks[d.role]),
    specialties[talentById[id]]?.[0]
  ].filter(Boolean);
}
function passiveFactor(b, a, t, type, s) {
  const x = D(a),
    y = D(t),
    near = side(b, t).filter(u => u !== t && onField(u) && gridDist(u.pos, t.pos) === 1);
  let mul = typeMul(a, t);
  const perk = personalPerks[a.id];
  if (perk?.test(b, a, t)) mul *= perk.factor;
  if (s && !isBoss22(a) && s !== 'berserk') mul *= 1 + 0.05 * skillRank(a);
  if (s === 'berserk') mul *= 1.4 + 0.1 * skillRank(a);
  if (a.bonusPower) mul *= 1 + a.bonusPower / 100;
  const buff = auraPower(b, a, 'empowered');
  if (buff) mul *= 1 + buff / 100;
  if (y.cls === 'spear' && near.some(u => D(u).cls === 'spear')) mul *= 1 - (5 + 3 * y.tier) / 100;
  if (y.cls === 'sword' && type === 'basic') mul *= 1 - (8 + 3 * y.tier) / 100;
  if (y.cls === 'beast' && type !== 'arc') mul *= 0.9;
  if (x.cls === 'cav' && !a.struck) mul *= 1.1 + 0.05 * x.tier;
  if (x.cls === 'mage' && y.cls === 'spirit') mul *= 1.1 + 0.05 * x.tier;
  if (x.cls === 'bow' && t.hp < t.max / 2) mul *= 1.05 + 0.02 * x.tier;
  const paladin = near.find(u => D(u).lead && D(u).role === 0);
  if (paladin) mul *= 0.9 - D(paladin).tier * 0.03;
  if (x.lead && x.role === 3 && !b.queue.slice(0, b.turn).includes(all(b).indexOf(t))) mul *= 1.1;
  if (talent(a, 'opener') && !a.struck) mul *= 1.25;
  if (talent(a, 'spell') && s) mul *= 1.15;
  if (talent(a, 'wound') && t.hp < t.max / 2) mul *= 1.2;
  if (talent(a, 'rage') && a.hp <= a.max / 2) mul *= 1.2;
  if (talent(a, 'pack'))
    mul *= 1 + 0.1 * side(b, a).filter(u => u !== a && onField(u) && D(u).cls === 'cav').length;
  if (talent(a, 'grave')) mul *= 1 + 0.05 * all(b).filter(u => !alive(u)).length;
  if (talent(a, 'tribute')) mul *= 1 + 0.05 * S.owner.filter((j, i) => j === 0 && kind(i) === 'mill').length;
  if (b.mode === 'fort' || keeps.includes(b.i)) {
    if (talent(a, 'heavy')) mul *= 1.25;
    if (talent(a, 'siege')) mul *= 1.5;
  }
  return mul;
}
function passiveHit(b, a, t, n, events, heal) {
  if (!n) return;
  a.struck = true;
  if (talent(a, 'leech')) heal(a, Math.ceil(n * 0.15));
  if (talent(a, 'stagger') && combatRoll(b) < 0.15) t.frost22 = 1;
  if (talent(a, 'stun') && combatRoll(b) < 0.25) t.stunned = true;
  if (talent(a, 'fire')) t.burning = true;
  if (D(a).lead && D(a).role === 2) t.chill = 1;
  if (!talent(a, 'boom') && !talent(a, 'blast') && !talent(a, 'splash')) return;
  for (const u of side(b, t)) {
    if (!onField(u) || gridDist(t.pos, u.pos) !== 1) continue;
    if (talent(a, 'boom')) u.chill = 2;
    const splash = talent(a, 'splash');
    let dmg = Math.min(u.hp, splash ? Math.round(n * 0.3) : !alive(t) && talent(a, 'blast') ? 12 : 0);
    if (!dmg || warded(u)) continue;
    u.hp -= dmg;
    u.hurt = (u.hurt || 0) + dmg;
    a.dealt += dmg;
    events.push([u, -dmg]);
    if (splash) break;
  }
}
