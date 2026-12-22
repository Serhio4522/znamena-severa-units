const trailStarts = [1, 13, 15, 16];
function startTrail20() {
  let choices = trailStarts.filter(i => i !== S.origin20),
    p = choices[rnd(choices.length)];
  return p;
}
function deploy20(p) {
  S.origin20 = S.pos = p;
  S.held.fill(false);
  S.seen.fill(false);
  S.chart.fill(false);
  S.held[p] = S.seen[p] = true;
  S.broken = [19, 20][rnd(2)];
  S.finds = Array(8).fill(false);
  S.army.length = 1;
  S.gold = rules().startGold + fameBonus();
  S.escort22 = true;
  S.recruited22 = {};
}
function escortChoices22() {
  return localPool(S.pos).slice(0, 2);
}
function registerHire22(id) {
  if (S.origin20) (S.recruited22 ??= {})[S.pos + '-' + id] = S.day;
}
function escortMenu22() {
  if (!S.escort22) return;
  let cards = escortChoices22()
    .map(id => {
      let d = jobs[id],
        cost = escortPrice(id);
      return (
        '<div class="panel"><div class="line">' +
        avatar({ id }, 64) +
        '<div class="flex"><h3>' +
        d.name +
        '</h3><small>' +
        d.hp +
        ' ОЗ · ' +
        d.wage +
        ' м/д</small></div><b class="plus">' +
        cost +
        ' м.</b></div>' +
        shortStats(d) +
        btn('Нанять · ' + cost + ' м.', "chooseEscort22('" + id + "')", 'wide main', S.gold < cost) +
        '</div>'
      );
    })
    .join('');
  dialog(
    'Первый спутник',
    '<div class="line">' +
      avatar(S.army[0], 42) +
      '<div class="flex"><b>@@PLAYER@@</b><br><small>' +
      home(S.pos) +
      '</small></div><b class="plus">' +
      S.gold +
      ' м.</b></div><p class="center">Выберите одного бойца.</p>' +
      cards +
      '<p class="hint center">В каждом месте доступен один боец каждого типа в день.</p>',
    false
  );
}
function escortPrice(id) {
  return Math.min(stock[id], 70);
}
function chooseEscort22(id) {
  if (
    !S.escort22 ||
    S.army.length !== 1 ||
    S.end ||
    B ||
    travel ||
    !escortChoices22().includes(id) ||
    S.gold < escortPrice(id)
  )
    return false;
  S.gold -= escortPrice(id);
  S.army.push(unit(id));
  registerHire22(id);
  S.escort22 = false;
  hide();
  redraw();
  sfx('hire_recruit');
  toast('Начало похода · ' + home(S.pos));
  return true;
}
function slain20() {
  return Number(!!S.baron?.defeated) + S.bots.filter(b => b.out).length;
}
function win20() {
  if (S.end || !done()) return false;
  S.attack = -1;
  S.end = 1;
  redraw();
  ending();
  return true;
}
function court20() {
  return S.role === 2
    ? ['lord', 'knight', 'knight', 'bastion', 'sniper', 'watch', 'canon', 'canon']
    : retinue.slice();
}
const boons20 = [
  ['Печать предков', '+3 к защите от магии', 4, 3],
  ['Камень грозы', '+3 к силе', 1, 3],
  ['Стальной оберег', '+3 к броне', 2, 3],
  ['Следы в камышах', 'Расширенный обзор', 0, 0],
  ['Меч старой гвардии', '+4 к силе', 1, 4],
  ['Рог дозора', '+3 к инициативе', 3, 3],
  ['Северная звезда', '+4 к защите от магии', 4, 4],
  ['Ледяной панцирь', '+3 к броне', 2, 3]
];
function boon20(col) {
  let n = 0;
  if (!S?.finds) return 0;
  boons20.forEach((v, i) => {
    if (v[2] === col && S.finds[i]) n += v[3];
  });
  return n;
}
function claim20(i) {
  if (i < 31 || i >= 39 || S.finds?.[i - 31]) return '';
  S.finds ??= Array(8).fill(false);
  S.finds[i - 31] = true;
  let [name, desc] = boons20[i - 31],
    exit = routes20.find(r => r[0] === i);
  if (exit) S.chart[exit[1]] = true;
  survey();
  return (
    '<div class="panel"><b class="plus">' +
    name +
    '</b><p>' +
    desc +
    '</p><p>Сила против свиты барона · +' +
    relicForce20() +
    '%</p>' +
    (exit ? '<p>Открыт проход · ' + home(exit[1]) + '</p>' : '') +
    '</div>'
  );
}
function bridgeBill20() {
  return S.hard ? 65 : 45;
}
function rebuild20(i) {
  if (
    !active() ||
    !broken20(i) ||
    S.road ||
    !near[S.pos].includes(i) ||
    S.gold < bridgeBill20() ||
    S.attack !== -1
  )
    return;
  S.gold -= bridgeBill20();
  S.broken = null;
  sfx('quest_complete');
  redraw();
  visit(i);
}
function crossing20(i) {
  let here = !S.road && near[S.pos].includes(i),
    bill = bridgeBill20();
  let text = '<p>Пролёт моста обрушился. Почините его с берега или найдите другую переправу.</p>';
  if (here) text += btn('Восстановить · ' + bill + ' м.', 'rebuild20(' + i + ')', 'wide main', S.gold < bill);
  else {
    let legs = near[i]
      .filter(k => S.chart[k] && route(k))
      .sort((a, b) => distanceTo(route(a)) - distanceTo(route(b)));
    if (legs.length) text += btn('К берегу · ' + home(legs[0]), 'visit(' + legs[0] + ')');
  }
  dialog(home(i), text + btn('Обзор', 'overview()', 'wide'));
}
function sightings20() {
  let a = (S.sightings ??= {});
  for (let [k, u] of [...S.bots, S.baron].entries()) {
    if (u && u.pos >= 0 && visible(u.pos)) a[k] = [u.pos, S.day];
  }
}
function target20(k) {
  let lord = k === 3,
    b = lord ? S.baron : S.bots[k],
    defeated = lord ? b.defeated : b.out;
  let id = lord ? 'lord' : rivalPic(k),
    name = lord ? 'Барон' : lords[k].name,
    seen = b.pos >= 0 && visible(b.pos);
  let last = S.sightings?.[k],
    loc = seen ? b.pos : last?.[0];
  let zone =
    b.pos < 0
      ? 'Вне поля зрения'
      : (pts[b.pos][1] < 950 ? 'Север' : pts[b.pos][1] > 1500 ? 'Юг' : 'Долина') +
        ' · ' +
        (pts[b.pos][0] < 605 ? 'Запад' : pts[b.pos][0] > 1120 ? 'Восток' : 'Центр');
  let hint = defeated ? 'Побеждён' : seen ? home(b.pos) : zone;
  return (
    '<div class="panel"><div class="line">' +
    avatar({ id }, 50) +
    '<div class="flex"><b class="' +
    (defeated ? 'plus' : 'gold') +
    '">' +
    (defeated ? '✓ ' : '') +
    name +
    '</b><small>' +
    hint +
    '</small></div>' +
    (!defeated && loc != null
      ? seen
        ? btn('Найти', 'inspect(' + loc + ')', '')
        : btn('День ' + last[1], 'locate(' + loc + ')', '')
      : '') +
    '</div></div>'
  );
}
function relicForce20() {
  return (
    (S.finds || []).filter(Boolean).length * (S.hard ? 4 : 5) +
    Object.values(S.hunts22 || {}).filter(Boolean).length * 4
  );
}
function quest() {
  let list = [0, 1, 2].map(target20).join('');
  let relics = boons20
    .map(([title, effect], k) =>
      S.finds?.[k] ? '<p class="row"><b>' + title + '</b><small>' + effect + '</small></p>' : ''
    )
    .join('');
  dialog(
    'Задания',
    dailyPanel() +
      '<h2 class="center">Победите барона</h2>' +
      target20(3) +
      '<p class="hint">Сражаться с другими соперниками необязательно.</p>' +
      northButton() +
      list +
      '<p class="hint">Сила против свиты барона · +' +
      relicForce20() +
      '%</p><p class="hint">В тумане указан район поисков. Дата ведёт к месту последней встречи.</p><h3>Находки · ' +
      (S.finds || []).filter(Boolean).length +
      ' / 8</h3>' +
      (relics || '<p class="hint">Ищите просеки, каменные тропы и сухие кочки среди болот.</p>') +
      progressPanel() +
      btn('Обзор', 'overview()', 'wide')
  );
}
function memorial() {
  dialog(
    'Павшие',
    S.lost
      .slice()
      .reverse()
      .map(
        v =>
          '<div class="panel row">' +
          icon(v.id, 36) +
          '<div class="flex">' +
          jobs[v.id].name +
          '<small>День ' +
          v.day +
          ' · ' +
          home(v.i) +
          '</small></div></div>'
      )
      .join('') || '<p class="center">Потерь пока нет.</p>'
  );
}
