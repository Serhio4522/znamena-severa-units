// Stable ids preserve 5.22 saves, including promotions already in progress.
function addCareers() {
  addFamilyJobs();
  for (const [id, name, hp, pow, def, ini, wage, tier, skill, reach] of [
    ['skirmisher', 'Застрельщик', 56, 16, 1, 13, 10, 1, '', 3],
    ['rockshot', 'Пращник охраны', 74, 21, 6, 10, 22, 2, '', 3],
    ['slingchief', 'Старший пращник', 89, 29, 5, 14, 39, 3, '', 4],
    ['mortar', 'Мортирщик', 97, 49, 5, 5, 42, 3, 'strike', 5],
    ['slingman', 'Метатель', 60, 17, 2, 10, 11, 1, '', 3],
    ['bombard', 'Бомбардир', 64, 20, 3, 6, 13, 1, 'strike', 3],
    ['grenadier', 'Гренадёр', 76, 22, 4, 9, 22, 2, 'volley', 3],
    ['stoneshot', 'Камнемёт', 82, 24, 4, 8, 22, 2, '', 3],
    ['catapult', 'Мастер пращи', 98, 32, 6, 7, 40, 3, '', 4],
    ['firebrand', 'Огненный мастер', 92, 30, 5, 11, 40, 3, 'strike', 3]
  ]) {
    job(id, name, 'peasant', hp, pow, def, ini, wage, tier, skill);
    Object.assign(jobs[id], { ranged: true, reach });
    insignia[id] = skill ? 'fire feather' : 'earth cap';
  }
  job('outrider', 'Конный дозорный', 'horse', 112, 31, 8, 16, 49, 3, 'rush', 1);
  job('axeman', 'Секироносец', 'peasant', 95, 25, 6, 9, 24, 2);
  job('raiderFoot', 'Рубака', 'peasant', 86, 27, 4, 12, 24, 2, '', 1);
  job('bloodaxe', 'Кровавый топор', 'peasant', 110, 32, 7, 11, 42, 3);
  job('wolfguard', 'Волчья стража', 'peasant', 124, 29, 9, 10, 43, 3, '', 1);
  job('darkguard', 'Страж склепа', 'dead', 125, 29, 11, 8, 48, 3);
  job('archwizard', 'Чародей рун', 'mage', 90, 29, 7, 15, 47, 3);
  job('hierophant', 'Иерофант', 'mage', 97, 25, 6, 13, 49, 3);
  job('longbow', 'Мастер длинного лука', 'bow', 83, 30, 5, 15, 42, 3);
  job('runa', 'Ловчая Руна', 'hunter', 95, 20, 3, 12, 0, 1, 'volley');
  job('varg', 'Вожак Варг', 'horse', 120, 23, 6, 13, 0, 1, 'rush');
  job('morana', 'Ведьма Морана', 'warlock', 85, 21, 2, 9, 0, 1, 'curse');
  job('northguard', 'Северный страж', 'guard', 148, 36, 13, 10, 35, 3, 'cover');
  Object.assign(insignia, {
    outrider: 'jade feather',
    axeman: 'iron horn',
    raiderFoot: 'red horn',
    bloodaxe: 'fire horn',
    wolfguard: 'ice tower',
    darkguard: 'purple crown',
    archwizard: 'jade halo',
    hierophant: 'ice cross',
    longbow: 'jade feather',
    runa: 'jade feather',
    varg: 'red feather',
    morana: 'purple crown',
    northguard: 'ice tower'
  });
  jobs.runa.reach = 3;
  jobs.woods.reach = 3;
  jobs.eagle.reach = 5;
  jobs.longbow.reach = 4;
  jobs.shadow.reach = 4;
  for (const [i, id] of leaders.entries()) jobs[id].name = titles[i];
  for (const [id, name] of Object.entries({
    rage: 'Поборник',
    militia: 'Юный берсерк',
    mage: 'Боевой маг',
    capt: 'Храмовник',
    blade: 'Крестоносец',
    king: 'Святой рыцарь',
    tempest: 'Королева тьмы',
    patriarch: 'Архимаг ночи',
    dawn: 'Лич-владыка',
    oath: 'Латный страж',
    canon: 'Епископ',
    watch: 'Лесной дозорный',
    phantom: 'Призрак',
    oak: 'Железный дуб',
    vow: 'Хранитель клятвы',
    peregrine: 'Сапсан',
    yew: 'Тисовый лук',
    umbra: 'Тень луны',
    sniper: 'Стрелок с башни',
    lord: 'Барон Северной марки'
  }))
    jobs[id].name = name;
  for (const d of Object.values(jobs)) {
    d.cls = ['bombard', 'gunner', 'grenadier', 'mortar', 'firebrand', 'petardier', 'culverin'].includes(d.id)
      ? 'artillery'
      : [
            'slinger',
            'slingman',
            'skirmisher',
            'rockshot',
            'stoneshot',
            'catapult',
            'slingchief',
            'sharpsling',
            'headhunter',
            'slingmaster',
            'skullcracker'
          ].includes(d.id)
        ? 'sling'
        : ['shield', 'veteran', 'halberd'].includes(d.id)
          ? 'sword'
          : {
              guard: 'spear',
              horse: 'cav',
              bow: 'bow',
              woods: 'bow',
              hunter: 'bow',
              mage: 'mage',
              warlock: 'mage',
              prelate: 'mage',
              shade: 'spirit',
              spirit: 'spirit',
              dead: 'undead',
              beast: 'beast'
            }[d.pic] || 'sword';
    d.passive = d.cls;
  }
}

// Each line forks once into ability families. After that fork every later
// promotion offers variants of the same family only (docs/analysis/families.md).
// Stable class IDs also cover pre-6.2 saves. Other modules can add a line
// later with careerLine() using the same format.
function connectCareers() {
  // Skills before the first fork are the line's neutral starter ability.
  careerLine(
    'hero:cover',
    {
      shield: 'capt:cover lordling:bulwark iron:aegis king:bulwark shieldlord:aegis',
      fury: 'blade:berserk rage:frenzy marshal:rampage storm:bloodrage falcon:rampage'
    },
    [
      ['hero', 'capt/5 blade/6'],
      ['capt', 'lordling/8 iron/9'],
      ['blade', 'rage/9 marshal/10'],
      ['lordling iron', 'king/12 shieldlord/12'],
      ['rage marshal', 'storm/12 falcon/13']
    ]
  );
  careerLine(
    'prelate:haste',
    {
      mercy: 'dean:heal saint:purge mender:mend patriarch:sanctuary lightbearer:mend',
      hex: 'judge:curse inquisitor:disarm doomsayer:mark grandinq:disarm anathema:mark',
      command: 'herald:haste legate:empower wayfarer:swift dawn:farsight exarch:haste'
    },
    [
      ['prelate', 'dean/5 judge/6 herald/6'],
      ['dean', 'saint/9 mender/9'],
      ['judge', 'inquisitor/10 doomsayer/10'],
      ['herald', 'legate/9 wayfarer/9'],
      ['saint mender', 'patriarch/12 lightbearer/12'],
      ['inquisitor doomsayer', 'grandinq/12 anathema/12'],
      ['legate wayfarer', 'dawn/12 exarch/12']
    ]
  );
  careerLine(
    'shade:drain',
    {
      reap: 'veil:drain hollow:siphon night:wail eclipse:siphon tempest:wail',
      hex: 'echo:curse banshee:mark wraith:disarm dread:disarm keener:mark'
    },
    [
      ['shade', 'veil/5 echo/6'],
      ['veil', 'hollow/9 night/8'],
      ['echo', 'banshee/10 wraith/10'],
      ['hollow night', 'eclipse/12 tempest/12'],
      ['banshee wraith', 'dread/12 keener/12']
    ]
  );
  careerLine(
    'woods:strike',
    {
      precision: 'stalker:strike hawkeye:aimed fang:execute silent:aimed deadeye:execute',
      arrows: 'falconer:volley wind:pin galeshot:barrage hunterking:pin skylord:barrage'
    },
    [
      ['woods', 'stalker/5 falconer/6'],
      ['stalker', 'hawkeye/9 fang/9'],
      ['falconer', 'wind/10 galeshot/10'],
      ['hawkeye fang', 'silent/12 deadeye/12'],
      ['wind galeshot', 'hunterking/12 skylord/12']
    ]
  );
  careerLine(
    'rider:rush',
    {
      charge: 'horseman:rush knight:lance lancer:sweep champ:rush cataphract:sweep',
      fury: 'runner:rampage hussar:bloodrage reaver:frenzy outrider:rampage khan:bloodrage'
    },
    [
      ['rider', 'horseman/6 runner/5'],
      ['horseman', 'knight/9 lancer/10'],
      ['runner', 'hussar/9 reaver/10'],
      ['knight lancer', 'champ/13 cataphract/13'],
      ['hussar reaver', 'outrider/12 khan/13']
    ]
  );
  careerLine(
    'peasant:berserk militia:berserk',
    {
      shield: 'axeman:cover wolfguard:bulwark shieldbrother:aegis',
      fury: 'raiderFoot:rampage bloodaxe:bloodrage reaverFoot:frenzy'
    },
    [
      ['peasant', 'militia/3'],
      ['militia', 'axeman/8 raiderFoot/9'],
      ['axeman', 'wolfguard/12 shieldbrother/12'],
      ['raiderFoot', 'bloodaxe/12 reaverFoot/12']
    ]
  );
  careerLine(
    'guard:cover',
    {
      shield: 'shield:cover bastion:bulwark oath:aegis wall:cover vow:aegis',
      pike: 'spear:brace veteran:sweep halberd:lance giant:sweep oak:brace'
    },
    [
      ['guard', 'spear/5 shield/6'],
      ['spear', 'veteran/8 halberd/9'],
      ['shield', 'bastion/9 oath/9'],
      ['veteran halberd', 'giant/12 oak/13'],
      ['bastion oath', 'wall/12 vow/13']
    ]
  );
  careerLine(
    'bow:volley',
    {
      arrows: 'scout:volley ranger:pin watch:barrage eagle:volley peregrine:barrage',
      precision: 'cross:strike sniper:aimed viper:execute yew:aimed shadow:execute'
    },
    [
      ['bow', 'scout/5 cross/6'],
      ['scout', 'ranger/8 watch/10'],
      ['cross', 'sniper/8 viper/9'],
      ['ranger watch', 'eagle/12 peregrine/12'],
      ['sniper viper', 'yew/13 shadow/13']
    ]
  );
  careerLine(
    'pathfinder:venom',
    {
      venom: 'sneak:venom spy:cripple nightblade:plague',
      precision: 'tracker:strike longbow:aimed marksman:execute'
    },
    [
      ['pathfinder', 'sneak/8 tracker/9'],
      ['sneak', 'spy/12 nightblade/12'],
      ['tracker', 'longbow/12 marksman/12']
    ]
  );
  careerLine(
    'slinger:strike',
    {
      stone: 'slingman:daze stoneshot:ricochet rockshot:volley catapult:daze slingchief:ricochet',
      precision:
        'skirmisher:strike sharpsling:aimed headhunter:execute slingmaster:aimed skullcracker:execute'
    },
    [
      ['slinger', 'slingman/4 skirmisher/5'],
      ['slingman', 'stoneshot/8 rockshot/8'],
      ['skirmisher', 'sharpsling/8 headhunter/8'],
      ['stoneshot rockshot', 'catapult/11 slingchief/11'],
      ['sharpsling headhunter', 'slingmaster/11 skullcracker/11']
    ]
  );
  careerLine(
    'bombard:strike',
    {
      fire: 'grenadier:firebomb firebrand:firebomb petardier:volley',
      precision: 'gunner:strike mortar:aimed culverin:execute'
    },
    [
      ['bombard', 'grenadier/8 gunner/10'],
      ['grenadier', 'firebrand/12 petardier/12'],
      ['gunner', 'mortar/12 culverin/12']
    ]
  );
  careerLine(
    'mage:empower student:empower',
    {
      hex: 'hex:curse oracle:mark archwizard:disarm',
      command: 'canon:empower prior:haste aurora:farsight'
    },
    [
      ['mage', 'student/6'],
      ['student', 'hex/9 canon/10'],
      ['hex', 'oracle/12 archwizard/12'],
      ['canon', 'prior/12 aurora/13']
    ]
  );
  careerLine(
    'herbal:heal healer:heal',
    {
      mercy: 'abbot:purge hierophant:sanctuary'
    },
    [
      ['herbal', 'healer/8'],
      ['healer', 'abbot/12 hierophant/12']
    ]
  );
  careerLine(
    'dust:venom bones:venom grave:venom',
    {
      reap: 'revenant:drain boneking:siphon darkguard:wail',
      venom: 'rot:venom plaguelord:plague blight:cripple'
    },
    [
      ['dust bones', 'grave/5'],
      ['grave', 'revenant/9 rot/8'],
      ['revenant', 'boneking/12 darkguard/12'],
      ['rot', 'plaguelord/12 blight/12']
    ]
  );
  careerLine(
    'wisp:curse shroud:curse',
    {
      hex: 'polter:curse lich:mark specter:disarm',
      reap: 'fog:drain phantom:siphon squall:wail umbra:siphon'
    },
    [
      ['wisp', 'shroud/5'],
      ['shroud', 'polter/9 fog/8 phantom/9'],
      ['polter', 'lich/12 specter/12'],
      ['fog', 'squall/12'],
      ['phantom', 'squall/12 umbra/13']
    ]
  );
}
// starters: 'id:skill ...' before the fork. families: { key: 'id:skill ...' }.
// routes: [['from ids', 'to/xp ...']]. Safe to call after load (for example from
// units/176-merchant.js); it recomputes the XP chain for the new routes.
function careerLine(starters, families, routes) {
  for (const pair of starters.split(' ')) {
    const [id, skill] = pair.split(':');
    Object.assign(jobs[id], { skill, family: '' });
  }
  for (const [family, list] of Object.entries(families))
    for (const pair of list.split(' ')) {
      const [id, skill] = pair.split(':');
      Object.assign(jobs[id], { skill, family });
    }
  for (const [from, links] of routes) pathsFrom(from, links);
  if (careerLine.ready) settleCareerXp();
}
// New family variants. Spirits get the same phase-adjusted health as older spirit jobs.
function addFamilyJobs() {
  for (const [id, name, pic, hp, pow, def, ini, wage, tier, mark, reach] of [
    ['shieldlord', 'Щит короны', 'hero', 160, 35, 12, 9, 50, 3, 'ice tower'],
    ['herald', 'Глашатай', 'prelate', 105, 22, 5, 10, 8, 1, 'sun banner'],
    ['mender', 'Милосердный', 'prelate', 124, 25, 7, 10, 24, 2, 'jade halo'],
    ['wayfarer', 'Странник', 'prelate', 128, 27, 7, 12, 24, 2, 'sun wing'],
    ['doomsayer', 'Вестник рока', 'prelate', 116, 28, 6, 11, 25, 2, 'purple mask'],
    ['lightbearer', 'Светоносец', 'prelate', 146, 31, 9, 12, 47, 3, 'sun halo'],
    ['grandinq', 'Великий инквизитор', 'prelate', 140, 33, 8, 12, 48, 3, 'red cross'],
    ['anathema', 'Анафемщик', 'prelate', 136, 35, 7, 13, 48, 3, 'purple crown'],
    ['exarch', 'Экзарх', 'prelate', 148, 32, 9, 13, 48, 3, 'sun crown'],
    ['wraith', 'Призрачный ужас', 'shade', 86, 27, 0, 15, 24, 2, 'purple scarf'],
    ['dread', 'Ужас ночи', 'shade', 102, 33, 0, 16, 49, 3, 'purple wing'],
    ['keener', 'Плакальщица', 'shade', 100, 34, 0, 15, 50, 3, 'ice wing'],
    ['galeshot', 'Шквальный лучник', 'woods', 114, 26, 5, 13, 24, 2, 'jade wing', 3],
    ['deadeye', 'Мёртвый глаз', 'woods', 132, 37, 6, 15, 50, 3, 'red mask', 4],
    ['skylord', 'Повелитель неба', 'woods', 135, 34, 7, 15, 50, 3, 'ice wing', 4],
    ['hussar', 'Гусар', 'horse', 96, 28, 6, 14, 33, 2, 'red banner'],
    ['reaver', 'Конный рубака', 'horse', 92, 29, 5, 13, 33, 2, 'fire horn'],
    ['khan', 'Хан степей', 'horse', 120, 36, 8, 15, 55, 3, 'sun banner'],
    ['cataphract', 'Катафракт', 'horse', 128, 33, 12, 11, 56, 3, 'iron tower'],
    ['reaverFoot', 'Неистовый', 'peasant', 112, 33, 6, 12, 42, 3, 'red horn'],
    ['shieldbrother', 'Щитобрат', 'peasant', 126, 28, 10, 9, 43, 3, 'iron tower'],
    ['halberd', 'Алебардщик', 'guard', 100, 26, 8, 8, 29, 2, 'iron banner'],
    ['nightblade', 'Ядовитый клинок', 'bow', 84, 31, 4, 15, 43, 3, 'green mask', 3],
    ['marksman', 'Меткий стрелок', 'woods', 90, 32, 5, 14, 43, 3, 'ice crossbow', 4],
    ['sharpsling', 'Меткий метатель', 'peasant', 70, 23, 3, 13, 22, 2, 'earth feather', 3],
    ['headhunter', 'Охотник за головами', 'peasant', 68, 24, 2, 14, 22, 2, 'red mask', 3],
    ['slingmaster', 'Мастер броска', 'peasant', 90, 31, 5, 14, 40, 3, 'earth crown', 4],
    ['skullcracker', 'Костолом', 'peasant', 92, 33, 4, 12, 40, 3, 'red horn', 3],
    ['petardier', 'Петардщик', 'peasant', 94, 31, 5, 9, 40, 3, 'fire horn', 3],
    ['culverin', 'Кулевринщик', 'peasant', 96, 50, 4, 5, 42, 3, 'iron feather', 5],
    ['plaguelord', 'Чумной владыка', 'dead', 112, 31, 7, 10, 50, 3, 'green crown'],
    ['blight', 'Гнилостник', 'dead', 106, 32, 5, 11, 48, 3, 'green mask'],
    ['specter', 'Спектр', 'spirit', 66, 31, 0, 14, 50, 3, 'purple scarf']
  ]) {
    job(id, name, pic, hp, pow, def, ini, wage, tier);
    insignia[id] = mark;
    if (reach) Object.assign(jobs[id], { ranged: true, reach });
  }
  for (const [role, ids] of [
    [0, 'shieldlord'],
    [1, 'herald mender wayfarer doomsayer lightbearer grandinq anathema exarch'],
    [2, 'wraith dread keener'],
    [3, 'galeshot deadeye skylord']
  ])
    for (const id of ids.split(' ')) Object.assign(jobs[id], { role, lead: true, ranged: role !== 0 });
  jobs.specter.ranged = jobs.nightblade.ranged = true;
}
const factionGuards = [
  ['hunter', 'wolf', 'bandit', 'hunter', 'wolf', 'marks', 'ranger'],
  ['raider', 'wolf', 'wolf', 'raider', 'wolf', 'horseman', 'knight'],
  ['warlock', 'dead', 'spirit', 'dead', 'acolyte', 'grave', 'wight']
];
Object.assign(stock, {
  herbal: 95,
  militia: 60,
  pathfinder: 80,
  spear: 110,
  slingman: 95,
  shield: 115,
  cross: 120,
  scout: 105,
  bombard: 115,
  shroud: 120,
  grave: 115,
  knight: 300
});
for (const [i, pair] of Object.entries({
  0: 'guard bow',
  1: 'slinger peasant',
  2: 'mage herbal',
  6: 'knight shield',
  7: 'peasant militia',
  8: 'bow pathfinder',
  10: 'rider spear',
  11: 'slinger bow',
  12: 'peasant guard',
  13: 'militia slinger',
  14: 'scout cross',
  15: 'rider griffin',
  16: 'slingman guard',
  18: 'rider shield',
  22: 'shield cross',
  23: 'scout griffin',
  24: 'mage shield',
  25: 'bow herbal',
  27: 'mage phoenix',
  28: 'slinger bombard'
}))
  locals[i] = pair.split(' ');
const ghostPools = {
  0: 'bones wisp',
  1: 'dust bones',
  2: 'wisp dust',
  7: 'dust grave',
  9: 'bones shroud',
  13: 'grave wisp',
  14: 'wisp grave shroud',
  15: 'wisp lunaris dust',
  16: 'bones wisp grave',
  17: 'wisp shroud',
  18: 'bones grave',
  24: 'grave shroud',
  27: 'wisp lunaris',
  29: 'dust shroud',
  31: 'bones wisp dust',
  32: 'grave lunaris',
  33: 'shroud lunaris',
  34: 'bones dust grave',
  35: 'wisp dust shroud',
  36: 'bones lunaris',
  37: 'dust lunaris',
  38: 'bones grave shroud'
};
