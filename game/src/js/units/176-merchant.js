// 6.2.0 merchant line. Near non-combat companions who march with the party and
// earn gold. Fields read by campaign/262-upkeep.js:
//   trade  — gold a day while in the line or the camp reserve,
//   loot   — % more gold for each victory,
//   thrift — % off the wages of the whole army.
// Several merchants give diminishing returns (best in full, next one half...).
// The first promotion picks a family. The next tier offers two variants of it.
// Skills: see careerLine() below, one ability family per first promotion.
const merchantLine22 = [
  // id, name, hp, pow, def, ini, wage, tier, skill, perks, insignia
  ['merchant', 'Торговец', 64, 6, 3, 6, 8, 0, 'cover', { trade: 10 }, 'sun purse'],
  ['trader', 'Купец', 80, 8, 4, 7, 13, 1, 'cover', { trade: 16 }, 'sun scales'],
  ['guildsman', 'Гильдейский купец', 96, 9, 5, 7, 20, 2, 'cover', { trade: 26 }, 'sun scales'],
  ['caravaneer', 'Караванщик', 108, 10, 7, 8, 20, 2, 'cover', { trade: 18, thrift: 10 }, 'earth cart'],
  ['smuggler', 'Контрабандист', 70, 11, 3, 10, 13, 1, 'cover', { trade: 8, loot: 15 }, 'iron purse'],
  ['fence', 'Скупщик краденого', 84, 12, 4, 11, 20, 2, 'cover', { trade: 10, loot: 30 }, 'iron scales'],
  ['courier', 'Ночной курьер', 82, 15, 4, 14, 20, 2, 'cover', { trade: 8, loot: 20 }, 'purple purse'],
  ['purser', 'Казначей', 74, 8, 4, 8, 13, 1, 'cover', { trade: 10, thrift: 6 }, 'jade purse'],
  ['quartermaster', 'Квартирмейстер', 92, 9, 6, 8, 20, 2, 'cover', { trade: 12, thrift: 15 }, 'jade cart'],
  ['banker', 'Ростовщик', 86, 8, 5, 9, 20, 2, 'cover', { trade: 18, thrift: 8 }, 'jade scales']
];
const merchantIds22 = merchantLine22.map(row => row[0]);
for (const [id, name, hp, pow, def, ini, wage, tier, skill, perks, mark] of merchantLine22) {
  job(id, name, 'peasant', hp, pow, def, ini, wage, tier, skill);
  // Melee survival passive of swordsmen. No counters of its own.
  Object.assign(jobs[id], perks, { merch22: true, cls: 'sword', passive: 'sword' });
  insignia[id] = mark;
}
// 6.2 ability families (units/175-careers.js): money buys the squad tempo,
// loot exposes the enemy, savings shelter the party.
careerLine(
  'merchant:cover',
  {
    money: 'trader:empower guildsman:haste caravaneer:swift',
    loot: 'smuggler:mark fence:disarm courier:daze',
    savings: 'purser:cover quartermaster:bulwark banker:aegis'
  },
  [
    ['merchant', 'trader/5 smuggler/5 purser/5'],
    ['trader', 'guildsman/9 caravaneer/9'],
    ['smuggler', 'fence/9 courier/9'],
    ['purser', 'quartermaster/9 banker/9']
  ]
);
stock.merchant = 60;
// Market towns: Дозор, where merchants pay the toll, and Каменец under the mountains.
for (const i of [10, 22]) if (!locals[i].includes('merchant')) locals[i].push('merchant');
function merchantPerkText22(id) {
  const d = jobs[id];
  return [
    d.trade && 'Торговля · +' + d.trade + ' золота в день',
    d.loot && 'Добыча · +' + d.loot + '% золота за победу',
    d.thrift && 'Бережливость · жалованье отряда −' + d.thrift + '%'
  ]
    .filter(Boolean)
    .join(' · ');
}
// Coin purse, scales and a pack frame, drawn by character() through one hook.
function merchantArt22(part, k) {
  const { r, l, Pn, gem, c } = k;
  if (part === 'pack') {
    // Pack frame on the back, taller for the cart variants.
    const cart = k.mark === 'cart',
      top = cart ? 18 : 24;
    r(c.K, 12, top - 1, 12, 46 - top);
    r(c.O, 13, top, 10, 44 - top);
    r(c.H, 14, top + 1, 8, 4);
    r(c.G, 13, top + 8, 10, 2);
    l(c.K, 3, 12, top + 2, 12, 47);
    l(c.Y, 1, 22, top + 1, 22, 45);
    if (cart) {
      gem(14, 49, c.K, 7);
      gem(14, 49, c.O, 5);
      gem(14, 49, c.Y, 2);
    }
    return;
  }
  // Hand: a walking staff with a purse, or scales held up.
  if (k.mark === 'scales') {
    r(c.K, -2, -24, 4, 30);
    r(c.G, -1, -23, 2, 28);
    l(c.K, 3, -10, -22, 10, -22);
    l(c.Y, 1, -10, -22, 10, -22);
    for (const x of [-9, 9]) {
      l(c.Y, 1, x, -21, x - 3, -14, x + 3, -14, x, -21);
      Pn(c.G, x - 4, -14, x + 4, -14, x + 2, -11, x - 2, -11);
    }
    gem(0, -25, c.Y, 3);
  } else {
    r(c.K, -2, -20, 4, 36);
    r(c.O, -1, -19, 2, 34);
    l(c.K, 2, 1, -14, 5, -9);
    Pn(c.K, 1, -10, 9, -10, 11, -3, 5, 1, -1, -3);
    Pn(c.G, 2, -9, 8, -9, 10, -3, 5, 0, 0, -3);
    r(c.Y, 3, -10, 4, 2);
    gem(5, -4, k.attack > 0.5 ? c.W : c.Y, 2);
  }
}
