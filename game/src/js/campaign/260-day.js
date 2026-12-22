const retinue = ['lord', 'knight', 'knight', 'bastion', 'sniper', 'watch', 'healer', 'warlock'];
const baronGear = [
  [5, 11, 12, 14],
  [5, 4, 9, 0],
  [5, 7, 10, 12],
  [5, 1, 3, 7],
  [5, 2, 4, 10],
  [5, 0, 9, 14],
  [5, 1, 8, 13],
  [5, 3, 4, 15]
];
function init19() {
  delete S.recon;
  // A pre-6.0.1 save may still be waiting for the three secondary victories.
  if (!S.intro && !S.end && !B && done()) {
    S.attack = -1;
    S.end = 1;
  }
  if (S.road) {
    let e = edgeAt(S.road.a, S.road.b);
    if (e >= 56) S.road.k = Math.min(miles[e] - 1, Math.max(1, S.road.k));
  }
  if (!S.finds) S.finds = Array.from({ length: 8 }, (_, k) => !!S.held[31 + k]);
  S.raid = null;
  if (!S.baron) {
    let pos = [26, 28, 30, 25, 27, 29].find(i => !nowAt(i) && atBot(i) < 0 && !roamAt(i));
    S.baron = { pos: pos ?? -1, previous: -1, defeated: false };
  }
  for (let [key, base] of Object.entries({
    owner: -1,
    memory: -1,
    held: false,
    chart: false,
    seen: false,
    taken: 1,
    forts: null
  })) {
    while (S[key].length < sites.length) S[key].push(base ?? []);
  }
}
function baronHere(i) {
  return i >= 0 && S.baron?.pos === i && !S.baron.defeated;
}
function roamBaron() {
  let lord = S.baron;
  if (!lord || lord.defeated || S.attack === -2) return;
  let origin = lord.pos,
    options = (origin < 0 ? [26, 28, 30] : near[origin]).filter(
      i =>
        i < 31 &&
        !broken20(i) &&
        !keeps.includes(i) &&
        !roamAt(i) &&
        atBot(i) < 0 &&
        i !== S.pos &&
        i !== S.road?.b
    );
  if (nowAt(origin)) return;
  let hunting =
    S.day >= rules().baronHunt &&
    S.attack === -1 &&
    !S.road &&
    !keeps.includes(S.pos) &&
    near[origin]?.includes(S.pos) &&
    !roamAt(S.pos);
  if (hunting) {
    S.attack = -2;
    S.raidForce = court20();
    S.baronAttack = true;
    S.news.push('Барон атакует ваш отряд!');
    return;
  }
  let score = i =>
    (i === lord.previous ? 50 : 0) +
    (pts[i][1] > 1420 && S.day < 8 ? 90 : 0) +
    (S.day >= rules().baronHunt ? shortest(i, S.pos).length * 12 : 0) +
    ((i * 7 + S.day * 11) % 23);
  let next = options.sort((a, b) => score(a) - score(b))[0];
  if (next != null) {
    lord.previous = origin;
    lord.pos = next;
  }
}
function baronCard() {
  let l = S.baron,
    seen = l && !l.defeated && l.pos >= 0 && visible(l.pos);
  if (!l) return '';
  return (
    '<div class="panel"><div class="line">' +
    avatar({ id: 'lord' }, 45) +
    '<div class="flex"><b>Барон</b><small>' +
    (l.defeated ? 'Побеждён' : seen ? home(l.pos) : 'Вне поля зрения') +
    '</small></div>' +
    (seen ? btn('Найти', 'inspect(' + l.pos + ')', '') : '') +
    '</div></div>'
  );
}

// 6.2.0: warning first, then one desertion per unpaid dawn (campaign/262-upkeep.js).
function wages() {
  payDay22();
}
function nextDay() {
  if (!active() || S.attack !== -1) return;
  juiceDayBegin();
  S.day++;
  S.steps = maxSteps(S.role);
  S.news = [];
  S.raidForce = null;
  wages();
  recoverGarrisons();
  wander();
  roamBaron();
  for (let k = 0; k < 3; k++) {
    botMove((S.day + k) % 3);
    if (win20()) return;
  }
  survey();
  if (typeof Juice === 'undefined') sfx('new_day');
  redraw();
  briefing();
  juiceDayEnd();
  upkeepAlarm22();
}
function briefing() {
  let j = S.attack,
    news = S.news.map(a => '<p class="hint">' + a + '</p>').join('');
  if (j === -1) {
    hide();
    return;
  }
  if (j !== -1) {
    dialog(
      'Нападение!',
      '<h2 class="center">' +
        home(S.pos) +
        '</h2>' +
        opponentsPanel(S.pos, S.attack) +
        news +
        btn('Держать оборону', 'defend()') +
        (!keeps.includes(S.pos) ? btn('Уступить землю', 'yieldSite()', 'wide') : ''),
      false
    );
  }
}
function defend() {
  let j = S.attack;
  if (j === -1) return;
  hide();
  S.attack = -1;
  fight(S.pos, j, 'defend');
}
function rout(j) {
  let dest = sites
    .map((_, i) => i)
    .filter(i => S.held[i] && !hostile(i) && i !== S.pos)
    .sort((a, b) => shortest(S.pos, a).length - shortest(S.pos, b).length)[0];
  if (dest === undefined) return false;
  if (j === -2) seize(S.pos, -1);
  else moveEnemy(j, S.pos);
  S.pos = dest;
  S.attack = -1;
  survey();
  return true;
}
function yieldSite() {
  if (S.attack < 0) return;
  if (!rout(S.attack)) {
    toast('Нет безопасного пути');
    return;
  }
  hide();
  redraw();
  toast('Отступление · ' + home(S.pos));
}
function rivals() {
  let cards = S.bots
    .map((b, j) => {
      let f = lords[j],
        seen = b.pos >= 0 && visible(b.pos),
        found = S.chart[bases[j]];
      let info = b.out
        ? 'Дом побеждён'
        : b.pos < 0 && b.beaten && S.day < b.back
          ? 'Вернётся на ' + b.back + '-й день'
          : seen
            ? home(b.pos)
            : 'Вне поля зрения';
      return (
        '<div class="panel"><div class="row">' +
        icon(rivalPic(j), 48) +
        '<div class="flex"><h3 style="color:' +
        f.color +
        '">' +
        f.name +
        '</h3><small>' +
        info +
        '</small></div>' +
        (seen ? btn('Найти', 'locate(' + b.pos + ')', '') : '') +
        '</div><p>' +
        jobs[rivalPic(j)].name +
        '</p><small>' +
        f.title +
        (b.out ? '' : '<br>Уровень · ' + b.level + ' · Бойцы · ' + b.size) +
        '</small>' +
        (found
          ? btn(home(bases[j]), 'inspect(' + bases[j] + ')', 'wide')
          : '<small>Ищите крепость ' + ['на западе', 'на востоке', 'на севере'][j] + '.</small>') +
        '</div>'
      );
    })
    .join('');
  dialog(
    'Соперники',
    baronCard() +
      cards +
      clashList22() +
      '<p class="hint">После привала враги делают ход и получают доход со своих земель. Разбитый полководец один раз отступает в свой замок. Второе поражение или потеря замка выводит его из игры.</p>' +
      btn('Задания', 'quest()', 'wide')
  );
}
