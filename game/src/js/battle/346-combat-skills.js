// Specializations may be inherited. Personal bonuses always follow the current job.
const personalPerks = {};
function personalBonus(label, test, values) {
  for (const [id, pct] of Object.entries(values))
    personalPerks[id] = { text: label + ' +' + pct + '%', test, factor: 1 + pct / 100 };
}
personalBonus('Урон по целям с полной шкалой ОЗ', (b, a, t) => t.hp === t.max, {
  bow: 8,
  scout: 10,
  sniper: 14,
  woods: 12,
  hawkeye: 16,
  peregrine: 18,
  hunter: 9,
  falcon: 15,
  griffin: 17,
  longbow: 13
});
personalBonus('Урон по целям с бронёй от 5', (b, a, t) => armor(t) >= 5, {
  cross: 12,
  lancer: 14,
  giant: 16,
  slingman: 9,
  gunner: 18,
  bombard: 11,
  catapult: 15,
  stoneshot: 13,
  mortar: 17,
  rockshot: 10
});
personalBonus('Урон после движения', (b, a) => a.spent > 0, {
  rider: 7,
  runner: 10,
  horseman: 9,
  marshal: 13,
  champ: 14,
  raider: 11,
  varg: 12,
  pathfinder: 8,
  outrider: 15,
  axeman: 16
});
personalBonus(
  'Урон рядом с союзником',
  (b, a) => side(b, a).some(u => onField(u) && u.pos !== a.pos && gridDist(u.pos, a.pos) === 1),
  {
    peasant: 8,
    militia: 10,
    guard: 9,
    hero: 7,
    lordling: 11,
    king: 12,
    wall: 13,
    bastion: 14,
    rKnight: 15,
    wolfguard: 16
  }
);
personalBonus('Урон по стрелкам и магам', (b, a, t) => D(t).ranged, {
  bandit: 10,
  wolf: 12,
  blade: 11,
  knight: 14,
  stalker: 9,
  shadow: 16,
  spy: 15,
  raiderFoot: 13,
  skirmisher: 8
});
personalBonus('Урон по всадникам', (b, a, t) => horse(t), {
  spear: 14,
  shield: 12,
  veteran: 16,
  merc: 17,
  oath: 18,
  vow: 19,
  northguard: 20
});
personalBonus('Урон по раненым целям', (b, a, t) => t.hp < t.max, {
  wight: 9,
  dead: 7,
  grave: 8,
  rot: 11,
  hydra: 12,
  fang: 10,
  viper: 13,
  slingchief: 14,
  bloodaxe: 15
});
personalBonus('Урон при ОЗ ниже половины', (b, a) => a.hp * 2 < a.max, {
  rage: 18,
  iron: 15,
  revenant: 16,
  bones: 10,
  dust: 12,
  oak: 14,
  titan: 17,
  phoenix: 19,
  darkguard: 20
});
personalBonus('Урон с расстояния от трёх клеток', (b, a, t) => gridDist(a.pos, t.pos) >= 3, {
  ranger: 12,
  eagle: 16,
  watch: 14,
  falconer: 10,
  wind: 11,
  silent: 17,
  rWoods: 13,
  tracker: 9,
  marks: 8,
  grenadier: 15
});
personalBonus('Урон по целям с большим запасом ОЗ', (b, a, t) => t.hp > a.hp, {
  mage: 9,
  student: 11,
  herbal: 10,
  acolyte: 12,
  healer: 13,
  abbot: 14,
  canon: 15,
  prior: 16,
  oracle: 17,
  archwizard: 18
});
personalBonus('Урон со второго раунда', b => b.round >= 2, {
  prelate: 6,
  dean: 7,
  judge: 8,
  saint: 9,
  inquisitor: 10,
  legate: 11,
  patriarch: 12,
  dawn: 13,
  rPriest: 14,
  hierophant: 15
});
personalBonus('Урон по воинам ближнего боя', (b, a, t) => !D(t).ranged, {
  shade: 6,
  veil: 7,
  echo: 8,
  hollow: 9,
  banshee: 10,
  night: 11,
  eclipse: 12,
  tempest: 13,
  rShade: 14,
  spirit: 15
});
personalBonus('Урон в первом раунде', b => b.round === 1, {
  wisp: 10,
  shroud: 12,
  polter: 14,
  fog: 16,
  phantom: 15,
  lich: 17,
  boneking: 18,
  umbra: 19,
  lunaris: 20
});
personalBonus('Урон по целям без брони', (b, a, t) => armor(t) === 0, {
  slinger: 10,
  sneak: 15,
  runa: 14,
  yew: 18,
  hunterking: 17,
  firebrand: 19,
  storm: 16
});
personalBonus('Урон по целям с половиной ОЗ или меньше', (b, a, t) => t.hp * 2 <= t.max, {
  hex: 12,
  warlock: 13,
  lord: 15,
  squall: 14,
  aurora: 16,
  morana: 17,
  emberwyrm: 18,
  frostwyrm: 19,
  capt: 11
});
Object.assign(abilities, {
  empower: ['Боевой дух', 'Весь отряд получает от +25% до +40% к атаке до следующего хода мага.'],
  haste: [
    'Ускорение',
    'Выберите союзника для немедленного дополнительного хода с бонусом к атаке от 10% до 25%.'
  ],
  berserk: ['Яростный удар', 'Наносит от 140% до 170% урона.'],
  cover: [
    'Заслон',
    'До следующего хода защитника отряд получает на 35–50% меньше урона. Духам не помогает против магии.'
  ]
});
Object.assign(briefSkill, { empower: '+25–40%', haste: '+1', berserk: '140–170%', cover: '−35–50%' });
Object.assign(sigils, {
  empower: sigils.basic || sigils.strike,
  haste: sigils.move || sigils.rush,
  berserk: sigils.strike
});
const skillRank = a => Math.min(3, Math.max(0, D(a).tier || 0));
function skillBonusText(u) {
  const t = skillRank(u);
  switch (u.skill) {
    case 'cover':
      return 'Урон по отряду −' + (35 + 5 * t) + '%';
    case 'empower':
      return 'Атака отряда +' + (25 + 5 * t) + '%';
    case 'haste':
      return 'Атака в дополнительный ход +' + (10 + 5 * t) + '%';
    case 'berserk':
      return 'Урон умения ' + (140 + 10 * t) + '%';
    case 'heal':
    case 'purge':
      return t ? 'Бонус ранга к лечению +' + 3 * t : '';
    default:
      if (variantRankText(u)) return variantRankText(u);
      return u.skill && t && !isBoss22(u) ? 'Бонус ранга к урону умения +' + 5 * t + '%' : '';
  }
}
function auraPower(b, u, key) {
  let best = 0;
  for (const f of side(b, u))
    if (onField(f) && f[key]) best = Math.max(best, (key === 'guard' ? 35 : 25) + 5 * skillRank(f));
  return best;
}
function hasteTargets(b, a) {
  return side(b, a).filter(u => u !== a && onField(u) && !u.reload && !u.stunned && u.hasteRound !== b.round);
}
// The inserted entry is serialized with the battle. Do not tick damage over time,
// reset cooldowns or spend the recipient's normal place in the initiative queue.
function bonusAction(b, u, boost) {
  b.queue.splice(b.turn + 1, 0, all(b).indexOf(u));
  b.nextBonus = { boost };
}
