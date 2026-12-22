const abilities = {
  strike: ['Натиск', 'Двойной урон по одной цели.'],
  cover: [
    'Заслон',
    'До следующего хода защитника отряд получает на 45% меньше урона. Духам не помогает против магии.'
  ],
  volley: ['Залп', 'Все враги в радиусе атаки получают 80% урона.'],
  heal: ['Лечение', 'Лечит союзников в радиусе действия на 24 + 8% ОЗ и снимает яд.'],
  venom: [
    'Яд',
    'Обычный удар и отравление на три хода цели. Яд отнимает 6 ОЗ до действия. Нежить невосприимчива.'
  ],
  curse: [
    'Проклятие',
    'На два хода вдвое снижает силу цели и убирает броню и защиту от магии. Бестелесность остаётся.'
  ],
  purge: ['Очищение', 'Снимает оба недуга и лечит союзников в радиусе действия на 30 + 10% ОЗ.'],
  rush: [
    'Клин',
    'Выберите врага прямо впереди. Конница пройдёт до двух свободных клеток и ударит. Каждая клетка разгона даёт +35% к силе удара.'
  ],
  drain: ['Жатва', 'Наносит урон и возвращает здоровье в размере нанесённого урона.']
};
const jobs = {};
function job(id, name, pic, hp, pow, def, ini, wage, tier, skill = '', style = 0) {
  jobs[id] = {
    id,
    name,
    pic,
    hp,
    pow,
    def,
    ini,
    // A full veteran party (hero at half rate plus seven companions) costs at most 120/day.
    wage: Math.min([6, 9, 13, 16][tier] ?? 16, Math.ceil(wage * 0.6)),
    tier,
    skill,
    style,
    next: [],
    ranged: ['bow', 'mage', 'hunter', 'warlock', 'spirit'].includes(pic)
  };
}
job('hero', 'Рыцарь', 'hero', 108, 20, 5, 7, 0, 0);
job('capt', 'Капитан', 'hero', 118, 22, 6, 8, 7, 1);
job('blade', 'Дуэлянт', 'hero', 110, 26, 4, 10, 8, 1, '', 1);
job('lordling', 'Князь', 'hero', 138, 25, 8, 8, 20, 2, 'cover');
job('marshal', 'Маршал', 'hero', 134, 29, 6, 12, 24, 2, 'rush');
job('rage', 'Берсерк', 'hero', 121, 30, 4, 11, 23, 2, 'strike', 1);
job('iron', 'Железный лорд', 'hero', 154, 34, 10, 7, 26, 2);
job('king', 'Верховный князь', 'hero', 168, 34, 11, 10, 47, 3, 'cover');
job('falcon', 'Белый сокол', 'hero', 154, 39, 9, 14, 52, 3, 'rush');
job('storm', 'Гроза Севера', 'hero', 154, 37, 8, 12, 49, 3, 'strike', 1);
job('peasant', 'Крестьянин', 'peasant', 46, 10, 1, 5, 2, 0);
job('bow', 'Лучник', 'bow', 54, 15, 2, 9, 6, 0);
job('guard', 'Стражник', 'guard', 68, 13, 4, 5, 7, 0);
job('mage', 'Послушник', 'mage', 52, 13, 1, 7, 5, 0);
job('rider', 'Всадник', 'horse', 59, 15, 2, 11, 10, 0);
job('militia', 'Ополченец', 'peasant', 66, 16, 4, 6, 6, 1, 'cover');
job('scout', 'Дозорный', 'bow', 60, 19, 2, 12, 13, 1);
job('cross', 'Арбалетчик', 'bow', 64, 21, 3, 7, 14, 1, '', 1);
job('spear', 'Копейщик', 'guard', 77, 19, 5, 7, 15, 1, '', 1);
job('shield', 'Щитоносец', 'guard', 88, 15, 8, 5, 16, 1);
job('student', 'Ученик', 'mage', 55, 18, 3, 8, 13, 1, 'curse');
job('herbal', 'Травник', 'mage', 61, 14, 4, 9, 12, 1, '', 1);
job('horseman', 'Конник', 'horse', 79, 21, 4, 12, 17, 1);
job('runner', 'Гонец', 'horse', 70, 19, 3, 15, 15, 1, 'rush', 1);
job('sniper', 'Снайпер', 'bow', 65, 29, 4, 10, 27, 2);
job('ranger', 'Лесной стрелок', 'bow', 64, 24, 3, 12, 26, 2, 'volley', 1);
job('viper', 'Змеелов', 'bow', 64, 21, 3, 13, 28, 2, 'venom');
job('bastion', 'Бастион', 'guard', 110, 19, 11, 6, 30, 2, 'cover');
job('veteran', 'Ветеран', 'guard', 101, 27, 10, 7, 28, 2, '', 1);
job('knight', 'Рыцарь', 'horse', 94, 24, 7, 11, 32, 2, 'rush');
job('lancer', 'Латник', 'horse', 98, 30, 8, 13, 34, 2, '', 1);
job('healer', 'Целитель', 'mage', 70, 17, 4, 10, 30, 2, 'heal');
job('hex', 'Заклинатель', 'mage', 67, 23, 3, 11, 29, 2, 'curse', 1);
job('eagle', 'Орлиный глаз', 'bow', 80, 35, 5, 13, 47, 3, 'volley', 1);
job('shadow', 'Тень леса', 'bow', 82, 32, 6, 15, 48, 3, 'venom');
job('wall', 'Хранитель', 'guard', 128, 27, 12, 8, 51, 3, 'cover');
job('giant', 'Богатырь', 'guard', 126, 31, 9, 9, 49, 3, 'strike', 1);
job('champ', 'Чемпион', 'horse', 118, 35, 10, 14, 56, 3, 'rush');
job('abbot', 'Наставник', 'mage', 88, 22, 6, 13, 54, 3, 'purge');
job('oracle', 'Оракул', 'mage', 79, 31, 5, 13, 52, 3, 'curse', 1);
job('bandit', 'Разбойник', 'bandit', 35, 10, 1, 7, 0, 0);
job('wolf', 'Налётчик', 'wolf', 47, 12, 3, 6, 0, 0);
job('hunter', 'Стрелок', 'hunter', 32, 11, 0, 10, 0, 0);
job('warlock', 'Чародей', 'warlock', 44, 14, 2, 7, 0, 2, 'curse');
job('lord', 'Барон', 'lord', 142, 22, 6, 9, 0, 3, 'strike');
job('dead', 'Мертвец', 'dead', 52, 12, 3, 4, 0, 2, 'venom');
job('spirit', 'Дух', 'spirit', 38, 12, 1, 12, 0, 2, 'curse');
job('wight', 'Упырь', 'dead', 74, 16, 4, 6, 0, 3, 'drain');
job('raider', 'Налётчик верхом', 'horse', 63, 16, 3, 12, 0, 2, 'rush', 1);
job('merc', 'Наёмник', 'wolf', 61, 15, 4, 6, 0, 2, 'cover');
job('marks', 'Ловчий', 'hunter', 45, 15, 2, 10, 0, 2, 'volley');
job('acolyte', 'Знахарь', 'warlock', 52, 12, 2, 8, 0, 2, 'heal');
job('prelate', 'Архиепископ', 'prelate', 94, 18, 4, 8, 0, 0);
job('dean', 'Проповедник', 'prelate', 106, 21, 5, 9, 7, 1);
job('judge', 'Судья', 'prelate', 104, 24, 5, 9, 8, 1, '', 1);
job('saint', 'Святитель', 'prelate', 121, 24, 7, 10, 23, 2, 'heal');
job('inquisitor', 'Инквизитор', 'prelate', 118, 27, 6, 11, 24, 2, 'curse', 1);
job('legate', 'Легат', 'prelate', 137, 30, 9, 10, 26, 2);
job('patriarch', 'Патриарх', 'prelate', 144, 30, 9, 12, 46, 3, 'purge');
job('dawn', 'Глас зари', 'prelate', 137, 34, 8, 13, 48, 3, 'volley', 1);
job('shade', 'Дух', 'shade', 89, 19, 3, 12, 0, 0);
job('veil', 'Пелена', 'shade', 103, 22, 4, 13, 8, 1);
job('echo', 'Эхо', 'shade', 97, 25, 3, 14, 9, 1, '', 1);
job('hollow', 'Пустотник', 'shade', 115, 25, 6, 13, 23, 2, 'drain');
job('banshee', 'Банши', 'shade', 110, 27, 4, 15, 24, 2, 'curse', 1);
job('night', 'Дух ночи', 'shade', 128, 30, 7, 14, 26, 2);
job('eclipse', 'Затмение', 'shade', 137, 32, 8, 15, 49, 3, 'drain');
job('tempest', 'Буревестник', 'shade', 130, 34, 6, 16, 50, 3, 'volley', 1);
job('bones', 'Костяк', 'dead', 65, 14, 4, 5, 7, 0);
job('wisp', 'Огонёк', 'spirit', 56, 15, 2, 10, 6, 0);
job('dust', 'Тленник', 'dead', 44, 11, 1, 6, 2, 0);
job('grave', 'Могильщик', 'dead', 75, 18, 6, 6, 14, 1);
job('shroud', 'Саван', 'spirit', 60, 20, 3, 12, 14, 1);
job('revenant', 'Восставший', 'dead', 91, 22, 8, 7, 28, 2, 'drain');
job('rot', 'Разносчик', 'dead', 82, 24, 5, 10, 25, 2, 'venom', 1);
job('polter', 'Полтергейст', 'spirit', 69, 25, 4, 12, 28, 2, 'curse');
job('fog', 'Мгла', 'spirit', 75, 29, 5, 13, 29, 2, '', 1);
job('lich', 'Лич', 'spirit', 86, 32, 6, 14, 49, 3, 'volley', 1);
job('boneking', 'Костяной король', 'dead', 116, 30, 10, 10, 50, 3, 'drain');
job('rKnight', 'Рыцарь', 'hero', 74, 16, 5, 8, 0, 0);
job('rPriest', 'Архиепископ', 'prelate', 65, 15, 3, 8, 0, 0);
job('rShade', 'Дух', 'shade', 59, 16, 2, 12, 0, 0);
job('woods', 'Егерь', 'woods', 92, 21, 3, 11, 0, 0);
job('stalker', 'Следопыт', 'woods', 101, 23, 4, 13, 7, 1);
job('falconer', 'Сокольник', 'woods', 109, 22, 5, 11, 8, 1, '', 1);
job('hawkeye', 'Меткий глаз', 'woods', 117, 32, 5, 14, 24, 2);
job('fang', 'Клык леса', 'woods', 114, 26, 6, 14, 24, 2, 'venom');
job('wind', 'Ветер чащи', 'woods', 112, 25, 5, 13, 23, 2, 'volley', 1);
job('hunterking', 'Князь леса', 'woods', 137, 33, 8, 15, 49, 3, 'volley', 1);
job('silent', 'Тихий выстрел', 'woods', 128, 36, 6, 16, 50, 3, 'strike');
job('rWoods', 'Егерь', 'woods', 63, 17, 3, 11, 0, 0);
const leaders = ['hero', 'prelate', 'shade', 'woods'],
  rivalsByRole = ['rKnight', 'rPriest', 'rShade', 'rWoods'];
const titles = ['Паладин', 'Колдун', 'Неупокоенный дух', 'Снайпер'];
const pathsByRole = [
  ['hero', 'capt', 'blade', 'lordling', 'marshal', 'rage', 'iron', 'king', 'falcon', 'storm'],
  ['prelate', 'dean', 'judge', 'saint', 'inquisitor', 'legate', 'patriarch', 'dawn'],
  ['shade', 'veil', 'echo', 'hollow', 'banshee', 'night', 'eclipse', 'tempest'],
  ['woods', 'stalker', 'falconer', 'hawkeye', 'fang', 'wind', 'hunterking', 'silent']
];
for (let r = 0; r < 4; r++)
  for (let id of [...pathsByRole[r], rivalsByRole[r]]) {
    let d = jobs[id];
    d.role = r;
    d.lead = !rivalsByRole.includes(id);
    d.ranged = r !== 0;
    if (d.lead && r === 0) d.def += 2;
  }
const undead = d => ['shade', 'spirit', 'dead'].includes(d.pic);
const suits = (role, id) => role === 1 || undead(jobs[id]) === (role === 2);
function localPool(i) {
  let dark = { field: ['dust'], shrine: ['wisp'], ruin: ['bones', 'wisp', 'dust'] }[kind(i)] || [];
  if ([32, 33, 36, 37].includes(i)) dark.push('lunaris');
  if (ghostPools[i]) dark = ghostPools[i].split(' ');
  if (S.role === 2) return dark;

  if (S.role === 1) return [...locals[i], ...dark];
  return locals[i];
}
function matchup(a, t) {
  let x = D(a).role,
    y = D(t).role;
  if (x === undefined || y === undefined || x === y) return 0;
  return edge(x, y);
}
function edge(x, y) {
  if (x === y || x === 2 || y === 2) return 0;
  if ((x === 1 && y === 3) || (x === 0 && y === 1) || (x === 3 && y === 0)) return 1;
  if ((y === 1 && x === 3) || (y === 0 && x === 1) || (y === 3 && x === 0)) return -1;
  return 0;
}
function rivalPic(j) {
  return ['runa', 'varg', 'morana'][j];
}
function initialRanks22(j, i) {
  let b = S.bots[j],
    guards = factionGuards[j].slice(),
    extras = b.recruits.slice().reverse();
  if (S.day >= 3) guards[0] = guards[5];
  if (S.day >= 6) guards[1] = guards[6];
  let count = Math.min(capacity, Math.max(i === bases[j] || S.day >= 3 ? 4 : 3, b.size, extras.length + 1));
  return [rivalPic(j), ...extras, ...guards].slice(0, count);
}
// Hero disciplines also exist as paid fighter careers. Command and the nickname stay with the leader.
jobs.knight.name = 'Конный рыцарь';
job('oath', 'Рыцарь', 'hero', 106, 23, 8, 8, 30, 2, 'cover');
job('canon', 'Архиепископ', 'prelate', 79, 21, 5, 10, 32, 2, 'heal');
job('watch', 'Егерь', 'woods', 78, 25, 4, 13, 31, 2, 'volley');
job('phantom', 'Дух', 'shade', 71, 22, 3, 12, 32, 2, 'curse');
job('oak', 'Железный лорд', 'hero', 141, 33, 12, 8, 51, 3);
job('vow', 'Верховный князь', 'hero', 143, 30, 10, 9, 53, 3, 'cover');
job('prior', 'Патриарх', 'prelate', 105, 25, 7, 11, 54, 3, 'purge');
job('aurora', 'Глас зари', 'prelate', 97, 30, 5, 12, 55, 3, 'volley', 1);
job('peregrine', 'Князь леса', 'woods', 94, 31, 5, 15, 54, 3, 'volley', 1);
job('yew', 'Тихий выстрел', 'woods', 91, 31, 4, 14, 55, 3, 'strike');
job('umbra', 'Затмение', 'shade', 82, 24, 4, 13, 57, 3, 'drain');
job('squall', 'Буревестник', 'shade', 85, 29, 4, 14, 55, 3, 'volley', 1);
Object.assign(insignia, {
  oath: 'jade feather',
  canon: 'ice cross',
  watch: 'blue leaves',
  phantom: 'purple scarf',
  oak: 'blue tower',
  vow: 'ice crown',
  prior: 'jade halo',
  aurora: 'purple wing',
  peregrine: 'purple bird',
  yew: 'ice crossbow',
  umbra: 'blue halo',
  squall: 'jade wing'
});
for (let id of ['canon', 'watch', 'phantom', 'prior', 'aurora', 'peregrine', 'yew', 'umbra', 'squall'])
  jobs[id].ranged = true;
function phaseIndex(d) {
  if (d.pic !== 'spirit' && d.pic !== 'shade') return -1;
  if (d.id === 'spirit') return 1;
  return d.tier >= 3 ? 2 : d.tier >= 1 ? 1 : 0;
}
for (let d of Object.values(jobs)) {
  if (phaseIndex(d) < 0) continue;
  d.oldHp = d.hp;
  d.hp = Math.round(d.hp * [0.85, 0.81, 0.76, 0.76][d.tier]);
  d.def = 0;
}
job('pathfinder', 'Проводник', 'bow', 54, 16, 2, 13, 10, 1);
job('sneak', 'Лазутчик', 'bow', 67, 22, 3, 14, 22, 2, 'venom');
job('tracker', 'Следопыт', 'woods', 72, 24, 4, 14, 24, 2, 'volley');
job('spy', 'Шпион', 'woods', 88, 30, 5, 16, 43, 3, 'strike', 1);
jobs.tracker.ranged = jobs.spy.ranged = true;
Object.assign(insignia, {
  pathfinder: 'jade cap',
  sneak: 'iron scarf',
  tracker: 'green bird',
  spy: 'purple mask'
});
job('slinger', 'Пращник', 'peasant', 46, 12, 1, 10, 4, 0);
job('gunner', 'Пушкарь', 'peasant', 74, 46, 3, 4, 36, 2);
jobs.gunner.ranged = jobs.slinger.ranged = true;
Object.assign(insignia, { slinger: 'earth cap', gunner: 'fire feather' });
Object.assign(sigils, {
  scope: [
    '#123a49',
    '#56b3bc',
    '#d1fff4',
    '.....yy/..cccyyccc/.cc..cc..cc/.c........c/cc........cc/yyc..ww..cyy/yyc..ww..cyy/cc........cc/.c........c/.cc..cc..cc/..cccyyccc/.....yy'
  ],
  reload: [
    '#3c2948',
    '#ac91dc',
    '#e3d5ff',
    '..yyyyyyyy/..yccccccy/...y....y/...y....y/....y..y/.....yy/.....yy/....y..y/...y.cc.y/...yccccy/..yccccccy/..yyyyyyyy'
  ]
});
const lair22 = { 34: 'hydra', 35: 'titan', 38: 'frostwyrm', 6: 'emberwyrm' };
const skill22 = k => ['inferno', 'blizzard', 'quake', 'miasma', 'talon', 'rebirth'].includes(k);
const isBoss22 = u => !!u && Object.values(lair22).includes(u.id),
  beast22 = id => id === 'lunaris' || isBoss22({ id }) || id === 'griffin' || id === 'phoenix';
Object.assign(abilities, {
  inferno: ['Пламя бездны', 'Огненная волна обжигает весь отмеченный ряд.'],
  blizzard: ['Метель', 'Лёд отнимает одно очко движения на следующем ходу.'],
  quake: ['Разлом', 'Сотрясение земли лишает защиты и ослабляет удар на один ход.'],
  miasma: ['Ядовитая топь', 'Облако яда отравляет живых на три хода.'],
  talon: ['Когти бури', 'Удар вблизи с силой 165%.'],
  rebirth: ['Живое пламя', 'Снимает яд и проклятие и лечит до 26 ОЗ в радиусе трёх клеток.']
});
job('hydra', 'Болотная гидра', 'beast', 152, 17, 5, 7, 0, 2, 'miasma');
job('titan', 'Каменный титан', 'beast', 191, 23, 9, 5, 0, 2, 'quake');
job('frostwyrm', 'Ледяной змей', 'beast', 239, 22, 6, 9, 0, 3, 'blizzard');
job('emberwyrm', 'Алый дракон', 'beast', 278, 26, 8, 10, 0, 3, 'inferno');
job('griffin', 'Грифон', 'beast', 94, 23, 5, 14, 26, 2, 'talon');
job('lunaris', 'Лунный феникс', 'spirit', 62, 18, 0, 11, 16, 2, 'rebirth');
insignia.lunaris = 'purple wing';
job('phoenix', 'Феникс', 'beast', 74, 20, 4, 12, 26, 2, 'rebirth');
for (let id of [...Object.values(lair22), 'griffin', 'phoenix']) {
  insignia[id] = 'fire feather';
  jobs[id].ranged = !['titan', 'griffin'].includes(id);
}
function host22(i) {
  return [
    lair22[i],
    ...{
      34: ['dead', 'wisp'],
      35: ['wight', 'marks'],
      38: ['shroud', 'merc', 'wight'],
      6: ['merc', 'knight', 'marks', 'hex']
    }[i]
  ];
}
function mark22(b) {
  const a = b.foes.find(v => isBoss22(v) && onField(v));
  if (!a) {
    delete b.warning22;
    return;
  }
  if (b.round % 2 === 0 || b.warning22) return;
  const targets = b.team.filter(onField);
  if (!targets.length) return;
  let pool = board19.filter(p => !b.land.solid.includes(p));
  let aim = t =>
    pool.filter(p => {
      const delta = Math.abs(column19(t.pos) - column19(p));
      if (a.id === 'emberwyrm') return row19(p) === row19(t.pos);
      if (a.id === 'frostwyrm') return !delta;
      if (a.id === 'titan') return (gridDist(p, t.pos) <= 1 && delta > 0) || p === t.pos;
      return gridDist(p, t.pos) <= 1;
    });
  let score = ps => targets.filter(t => ps.includes(t.pos)).length;
  let tiles = targets.map(aim).sort((l, r) => score(r) - score(l))[0];
  b.warning22 = { id: a.id, tiles, round: b.round + 1 };
}
function due22(b, a) {
  return isBoss22(a) && b.warning22?.id === a.id && b.warning22.round <= b.round;
}
function blast22(b, a, path, events, hit) {
  let s = a.skill,
    z = b.warning22,
    targets = b.team.filter(t => onField(t) && z.tiles.includes(t.pos));
  events.misses = z.tiles.filter(p => !targets.some(t => t.pos === p));
  for (let t of targets) {
    if (!hit(t) || !alive(t)) continue;
    if (s === 'miasma' && !immune(t)) {
      t.poison = 3;
      t.venomFrom = all(b).indexOf(a);
    }
    if (s === 'blizzard') t.frost22 = 1;
    if (s === 'quake') t.curse = Math.max(1, t.curse);
  }
  delete b.warning22;
  a.spent = pace(a);
  if (a.curse) a.curse--;
  let title = rankName(a) + ' · ' + skillName(s);
  record(b, title + ' ' + events.map(([u, n]) => rankName(u) + ' ' + sign(n)).join(', '));
  return { a, events, path, title, sfx: s };
}
function bossPins22() {
  return [34, 35, 38, 6]
    .map(i => {
      if (!S.chart[i] || S.held[i] || S.hunts22?.[i]) return '';
      let [x, y] = pts[i];
      return (
        '<button class="mapBoss22" style="left:' +
        (x / W) * 100 +
        '%;top:' +
        ((y - 30) / H) * 100 +
        '%;opacity:' +
        (visible(i) ? 1 : 0.53) +
        '" aria-label="' +
        jobs[lair22[i]].name +
        '" onclick="visit(' +
        i +
        ')">' +
        icon(lair22[i], 60) +
        '</button>'
      );
    })
    .join('');
}
function book22(resultText = '') {
  if (!active()) return;
  let cards = [34, 35, 38, 6]
    .map(i => {
      let d = jobs[lair22[i]],
        done = S.hunts22?.[i];
      return (
        '<section class="bossCard22"><div class="line">' +
        icon(d.id, 62) +
        '<div class="flex"><h3>' +
        d.name +
        '</h3><small>' +
        (done ? '✓ ' : '') +
        (S.chart[i] ? home(i) : 'Не открыто') +
        '</small></div>' +
        glyph(d.skill, 30) +
        '</div><p><b>' +
        skillName(d.skill) +
        '</b> · ' +
        abilities[d.skill][1] +
        '</p><div class="line">' +
        btn('Тренировка', 'practice22(' + i + ')', 'flex') +
        (S.chart[i] ? btn('На карте', 'hide();inspect(' + i + ')', 'flex') : '') +
        '</div></section>'
      );
    })
    .join('');
  dialog(
    'Легенды',
    resultText +
      '<p class="hint">Полосатые клетки попадут под удар в следующем раунде. Тренировка не меняет поход.</p>' +
      cards +
      '<p>За каждую победу над чудовищем на карте вы получите +4% к силе против свиты барона.</p>'
  );
}
function practice22(i) {
  if (!active() || !lair22[i]) return;
  hide();
  B = forge(
    ['hero', 'griffin', 'bastion', 'phoenix', 'sniper', 'watch', 'canon'].map(unit),
    host22(i),
    i,
    -1,
    'arena'
  );
  skill = auto = locked = false;
  showBattle();
}
function leave22(msg = '') {
  if (!B || B.mode !== 'arena') return;
  clearTimeout(timer);
  pendingCard = null;
  B = null;
  auto = locked = skill = false;
  $('battle').hidden = true;
  hide();
  redraw();
  book22(msg ? '<h2>' + msg + '</h2>' : '');
}

function reachOf(d) {
  if (d.reach) return d.reach;
  if (d.id === 'hydra') return 2;
  if (!d.ranged) return 1;
  if (d.id === 'gunner') return 5;
  if (['shade', 'wisp', 'spirit', 'rShade', 'veil'].includes(d.id)) return 1;
  if (['sniper', 'eagle', 'silent', 'yew', 'hawkeye', 'hunterking', 'peregrine'].includes(d.id)) return 4;
  if (['cross', 'marks', 'watch', 'spy', 'tracker', 'stalker', 'falconer', 'pathfinder'].includes(d.id))
    return 3;
  if (d.pic === 'spirit' || d.pic === 'shade') return d.tier >= 3 ? 3 : 2;
  return d.tier >= 2 ? 3 : 2;
}
const reachLabel = d => reachOf(d);
const inRange = (a, t, p = a.pos) => gridDist(p, t.pos) <= reachOf(D(a));
function rangeInfo(u) {
  if (!['gunner', 'mortar', 'culverin'].includes(u.id)) return '';
  return (
    '<div class="fieldTrait">' +
    glyph('reload', 23) +
    '<div>' +
    (u.reload
      ? 'Перезарядка · можно только двигаться'
      : 'Дальность: 5 клеток. После выстрела пропускает одну атаку, но может двигаться.') +
    '</div></div>'
  );
}
addCareers();
const db = Object.fromEntries(Object.values(jobs).map(a => [a.id, [a.name, a.hp, a.pow]]));
function pathsFrom(from, links) {
  for (let f of from.split(' '))
    for (let entry of links.split(' ')) {
      // Legacy route tables still encode a price and duration after XP.
      const [to, xp] = entry.split('/');
      jobs[f].next.push({ to, xp: +xp });
    }
}
connectCareers();
// Entry paths can converge. Require at least two more XP than the most expensive incoming step.
// Balance 6: the old +2/+4 tier surcharge was removed (docs/analysis/mechanics-balance.md, change 5).
function settleCareerXp() {
  for (let pass = 0; pass < Object.keys(jobs).length; pass++) {
    let changed = false;
    for (let d of Object.values(jobs))
      for (let edge of d.next)
        for (let next of jobs[edge.to].next) {
          if (next.xp < edge.xp + 2) {
            next.xp = edge.xp + 2;
            changed = true;
          }
        }
    if (!changed) break;
  }
}
settleCareerXp();
careerLine.ready = true;
const stock = {
  slinger: 42,
  guard: 65,
  bow: 70,
  peasant: 28,
  mage: 62,
  rider: 94,
  bones: 64,
  wisp: 68,
  dust: 27
};
const locals = sites.map(
  (_, i) =>
    ({ keep: ['guard', 'bow'], mill: ['bow', 'slinger'], shrine: ['mage'], field: ['peasant'] })[kind(i)] ||
    ([10, 15, 23].includes(i) ? ['rider'] : [])
);
stock.lunaris = 180;
stock.griffin = 220;
stock.phoenix = 230;
for (let i of [15, 23]) locals[i].push('griffin');
for (let i of [2, 27]) locals[i].push('phoenix');
const home = i => sites[i][0],
  D = u => jobs[u.id],
  rankName = u => (D(u).lead ? '@@PLAYER@@' : D(u).name);
function unit(id) {
  return { id, hp: jobs[id].hp + (S && S.armor ? 8 : 0), xp: 0, study: null };
}
const maxhp = u => D(u).hp + (S.armor ? 8 : 0),
  alive = u => u.hp > 0,
  active = () => !travel && !B && !S.end && !S.escort22;
const available = u => !u.study && D(u).next.some(e => u.xp >= e.xp && suits(S.role, e.to));
const skillName = s => (s ? abilities[s][0] : 'Без умения');
const sign = v => (v > 0 ? '+' : '') + v;
const upkeep = (u, career = D(u)) => (u === S.army[0] ? Math.ceil(career.wage / 2) : career.wage);
const wage = list => list.reduce((v, u) => v + upkeep(u), 0);
const forces = () => [S.army, S.reserve, ...keeps.map(i => S.forts[i])];
// 6.2.0: rations and merchant thrift are added in campaign/262-upkeep.js.
const payroll = () => upkeepTotal22(forces().reduce((a, v) => a + wage(v), 0));
const net = () => income() - payroll();
function attributes(d) {
  return d.hp + ' ОЗ · Атк ' + d.pow + ' · Броня ' + d.def + ' · Ин ' + d.ini;
}
function skillLine(d) {
  return d.skill
    ? '<small><b class="gold">' + namedSkill(d.skill) + '.</b> ' + abilities[d.skill][1] + '</small>'
    : '';
}
function pane(u, button = '', extra = '') {
  let d = D(u);
  return (
    '<div class="panel roster"><div class="row">' +
    avatar(u, 40, 'portrait') +
    '<div class="flex"><h3>' +
    rankName(u) +
    '</h3>' +
    (d.lead ? '<small class="gold">' + d.name + '</small>' : '') +
    '' +
    hpbar(u.hp, maxhp(u)) +
    '<small>' +
    u.hp +
    '/' +
    maxhp(u) +
    ' ОЗ · ' +
    upkeep(u) +
    ' м/д</small></div>' +
    button +
    '</div>' +
    extra +
    (u.study
      ? '<small class="gold">Обучение · ' + jobs[u.study.to].name + ' · до дня ' + u.study.ready + '</small>'
      : '') +
    '</div>'
  );
}
