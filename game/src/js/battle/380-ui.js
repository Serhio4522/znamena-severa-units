function resume() {
  hide();
  renderBattle();
  schedule();
}
function plate(u) {
  let badge =
    (u.poison ? activeIcon('venom', 14) + u.poison : '') +
    (u.curse ? activeIcon('curse', 14) + u.curse : '') +
    (u.guard ? activeIcon('cover', 14) : '');
  return (
    '<div class="identity"><span>' +
    rankName(u) +
    '</span><b>' +
    (u.hp || '†') +
    '</b></div>' +
    hpbar(u.hp, u.max, u.foe) +
    (alive(u) && badge ? '<div class="markers">' + badge + '</div>' : '')
  );
}
function battleCell(u, n, a, can, view) {
  if (!onField(u)) return '';
  let target = can && view.opts.includes(u),
    status =
      (u.foe ? 'foe ' : '') +
      (a === u ? 'active ' : '') +
      (target ? 'target ' : '') +
      (u.hp ? '' : 'dead ') +
      (u.shift ? 'offset' : '');
  if (can && !skill && view.swaps.some(m => m.partner === n)) status += ' swappable';
  if (can && u.foe && !target) status += ' distant';
  let damage = target ? view.damage.get(u) : '';
  let estimate = target
    ? '<span class="estimate' +
      (damage.length > 5 ? ' longHit' : '') +
      '">' +
      (damage.length > 5 || !u.foe ? '' : '≈') +
      damage +
      '</span>'
    : '';
  let ability = u.reload
    ? '<i class="skillTile">' + glyph('reload', 18) + '</i>'
    : u.skill && u.hp
      ? '<i data-ability="' +
        u.skill +
        '" class="skillTile ' +
        (u.cd ? 'waiting' : '') +
        '">' +
        glyph(u.skill, 18) +
        (u.cd ? '<b>' + u.cd + '</b>' : '') +
        '</i>'
      : '';
  return (
    '<button id="u' +
    n +
    '" data-fighter="' +
    n +
    '" class="unit ' +
    status +
    '" ' +
    tileStyle(u.pos) +
    ' onclick="tapUnit(' +
    n +
    ')" aria-label="' +
    (u.foe ? 'Враги' : 'Союзники') +
    ' · ' +
    rankName(u) +
    ' · ' +
    u.hp +
    ' ОЗ">' +
    avatar(u, 102) +
    estimate +
    ability +
    '<div class="plate">' +
    plate(u) +
    '</div></button>'
  );
}
function battleCommand(a, can) {
  if (!can || !a.skill) return '';
  let label = skill ? 'Отмена' : skillName(a.skill) + (a.cd ? ' · ' + a.cd : '');
  return (
    '<button class="btn abilityOnly ' +
    (skill ? 'armed' : a.cd ? 'cooling' : 'main') +
    '" data-ability="' +
    a.skill +
    '" onclick="special()" ' +
    (a.cd ? 'aria-disabled="true"' : '') +
    '>' +
    glyph(a.skill, 25) +
    '<span>' +
    label +
    '</span></button>'
  );
}
function tacticRules() {
  return '<p><b class="gold">Движение и атака</b><br>У пешего бойца два очка, у всадника три. Шаг стоит одно очко. Атака тратит весь остаток и завершает ход. Можно потратить все очки на движение. Сквозь союзника можно пройти, но нельзя остановиться на его клетке.</p><p><b class="gold">Выбор цели</b><br>Синим отмечен путь, красным подсвечены доступные цели. Для выстрела сначала выберите позицию, затем цель. Светлый пунктир показывает дальность. В ближнем бою можно подойти автоматически. Победитель ближнего боя занимает место павшего. Чтобы выбрать позицию самому, сначала нажмите на землю.</p><p><b class="gold">Обмен местами</b><br>Коснитесь союзника с мятной подсветкой, чтобы поменяться местами. Удерживайте его, чтобы узнать стоимость обмена для каждого бойца. Если у бойца останутся очки, он сможет атаковать.</p><p><b class="gold">Стрельба</b><br>Чистая линия даёт стрелку +10%. Другой боец на линии снимает бонус. При стрельбе в упор сила падает на 30%. Скалы, стены и деревья перекрывают обзор. Магия и пушечный огонь проходят над ними.</p><p><b class="gold">Местность</b><br>▲ Высота увеличивает дальность стрелка на один шаг. Щит снижает силу выстрелов на 25%. Над водой можно стрелять.</p><p><b class="gold">Выход</b><br>Два выхода внизу позволяют вывести бойцов по одному. Если уйдут все, отряд отступит.</p>';
}
function fieldHelp() {
  if (!B || locked || !overlay.hidden) return;
  clearTimeout(timer);
  dialog(
    'Тактика',
    (B.mode === 'arena' ? btn('Завершить тренировку', 'leave22()') : '') +
      tacticRules() +
      swapJournal(B) +
      (!canWithdraw(B) ? '<p class="dangerText">Нет безопасной земли для отступления.</p>' : '') +
      btn('К бою', 'resume()'),
    false
  );
}
function tacticNote(u) {
  let desc = pace(u) === 3 ? 'Три очка движения' : 'Два очка движения';
  let bonus = bonusText(B, u);
  let exchange = exchangeOptions(B, actor()).find(m => all(B)[m.partner] === u);
  if (exchange && !auto && !skill) bonus = 'Обмен местами · −' + exchange.n;
  if (u.swapped === B.round) bonus = 'Смена позиции · ' + stepsLeft(u) + '/' + pace(u);
  if (!actor().foe && u.foe) {
    let a = actor(),
      d = gridDist(a.pos, u.pos),
      plan = attackPlan(B, a, u, skill);
    bonus = [
      bonus,
      'Расстояние · ' + d,
      plan
        ? [plan.move ? 'Подход · ' + plan.move.n : '', shotText(B, plan.from, u)].filter(Boolean).join('<br>')
        : d <= rangeHere(B, a) && !sight(B, a, u)
          ? 'Обзор закрыт'
          : 'Цель вне досягаемости'
    ]
      .filter(Boolean)
      .join('<br>');
  }
  return (
    '<div class="fieldTrait">' +
    glyph('move', 21) +
    '<div>' +
    desc +
    (bonus ? '<small>' + bonus + '</small>' : '') +
    '</div></div>'
  );
}
function legalMoves(b, a) {
  return routeCells(b, a, stepsLeft(a), !a.foe && canWithdraw(b)).slice(1);
}
function stepTo(p) {
  if (!ready() || skill) return;
  let a = actor(),
    m = legalMoves(B, a).find(m => m.p === p);
  if (!m) return;
  if (isGate(p)) {
    let last = B.team.filter(onField).length === 1;
    let desc = last
      ? B.mode === 'defend'
        ? 'Отряд отступит и потеряет эту землю.'
        : 'Отряд отступит. Время в пути не вернётся.'
      : 'Боец пропустит остаток боя и сохранит текущее здоровье.';
    dialog(
      'Покинуть поле?',
      profileCard(a, B, 54) +
        '<p>' +
        desc +
        '</p>' +
        btn('Выйти из боя', 'withdraw(' + p + ')', 'wide danger') +
        btn('Остаться', 'resume()'),
      false
    );
    return;
  }
  if (m.n === stepsLeft(a)) {
    play(null, false, m);
    return;
  }
  let old = a.pos;
  relocate(a, m);
  B.manual = true;
  save();
  renderBattle();
  animateStep(a, old, m.path);
}
function withdraw(p) {
  if (
    !B ||
    locked ||
    auto ||
    actor().foe ||
    overlay.hidden ||
    !isGate(p) ||
    !legalMoves(B, actor()).some(m => m.p === p)
  )
    return;
  let a = actor();
  hide();
  a.out = true;
  a.guard = false;
  B.manual = true;
  record(B, rankName(a) + ' · Выход');
  sfx('retreat');
  completeTurn(B);
  advance();
}
function holdPosition() {
  if (!ready()) return;
  skill = false;
  play(null, false);
}
function tileStyle(p) {
  let g = hexGeom(p);
  return (
    'data-hex="' +
    p +
    '" style="left:' +
    g.x * 100 +
    '%;top:' +
    g.y * 100 +
    '%;width:' +
    g.w * 100 +
    '%;height:' +
    g.h * 100 +
    '%"'
  );
}
function cells(b, possible) {
  let occupied = new Set(
    all(b)
      .filter(onField)
      .map(u => u.pos)
  );
  let markup = '';
  for (let p of tiles19) {
    if (occupied.has(p)) continue;
    let exit = isGate(p),
      m = possible.find(x => x.p === p),
      body = exit
        ? 'Выход'
        : b.land.solid.includes(p)
          ? 'Преграда'
          : b.land.safe.includes(p)
            ? 'Укрытие'
            : b.land.high.includes(p)
              ? 'Высота'
              : 'Шаг';
    markup +=
      '<button class="fieldTile' +
      (m ? ' reachable' : '') +
      (exit ? ' gate' : '') +
      '" ' +
      tileStyle(p) +
      ' aria-label="' +
      body +
      (m ? ' ' + m.n : '') +
      '" ' +
      (m
        ? 'onclick="stepTo(' + p + ')"'
        : !exit && body !== 'Шаг'
          ? 'onclick="landHint(' + p + ')"'
          : 'disabled') +
      '></button>';
  }
  return markup;
}
function landHint(p) {
  if (!B || locked || !overlay.hidden) return;
  let t = B.land;
  if (t.solid.includes(p))
    toast(stopsShots(B) ? 'Нет прохода · обзор закрыт' : 'Нет прохода · можно стрелять');
  else if (t.type === 'forest' && t.safe.includes(p)) toast('Лес · вблизи −20%, от стрел −25%');
  else if (t.safe.includes(p)) toast('Укрытие · урон от выстрелов −25%');
  else if (t.high.includes(p)) toast('Высота · дальность +1');
}
// Rebuild the turn's targeting data after an action or UI change, not on
// every idle animation frame. Input always checks legality against live data.
let displayedTurn;
function targetingView(b, a, can) {
  const opts = can ? turnTargets(b, a, skill) : [];
  return {
    b,
    a,
    can,
    armed: skill,
    opts,
    moves: can && !skill ? legalMoves(b, a) : [],
    swaps: can && !skill ? exchangeOptions(b, a) : [],
    damage: new Map(opts.map(t => [t, impactText(b, a, t, skill ? a.skill : '')]))
  };
}
function currentView(b, a, can) {
  const v = displayedTurn;
  if (v?.b === b && v.a === a && v.can === can && v.armed === skill) return v;
  return targetingView(b, a, can);
}
function updateBattleBar() {
  const bar = $('battleBar');
  // Keep the actual button mounted: replacing it between pointerdown and
  // pointerup used to swallow taps during fast automatic turns.
  if (!bar.lastElementChild)
    bar.innerHTML = localize(
      pauseKey() +
        '<div class="center"><span style="display:flex;align-items:baseline;gap:4px;max-width:100%"><b></b><small style="white-space:nowrap;flex:none"></small></span></div><button class="gold" onclick="autoMode()"></button>'
    );
  const title = bar.querySelector('b'),
    round = bar.querySelector('small'),
    toggle = bar.lastElementChild;
  const place = localize(home(B.i)),
    number = localize('· Раунд ' + B.round),
    label = localize(auto ? 'Пауза' : 'Автобой');
  if (title.textContent !== place) title.textContent = place;
  if (round.textContent !== number) round.textContent = number;
  if (toggle.textContent !== label) toggle.textContent = label;
  toggle.setAttribute('aria-pressed', String(auto));
}
function renderBattle() {
  closePeek();
  hexSeq++;
  let a = actor(),
    can = B.started && !auto && !a.foe,
    ids = all(B);
  displayedTurn = targetingView(B, a, can);
  const { opts, moves, swaps } = displayedTurn;
  updateBattleBar();
  $('fighters').innerHTML = localize(
    cells(B, moves) + ids.map((u, n) => battleCell(u, n, a, can, displayedTurn)).join('')
  );
  let label = a.foe ? 'Ход врага' : auto ? 'Автобой' : 'Ваш ход';
  let hint = skill
    ? 'Выберите цель умения'
    : can
      ? bonusText(B, a) ||
        (opts.length
          ? 'Нажмите на красную цель для атаки. Удерживайте для сведений.'
          : stepsLeft(a) && moves.length
            ? 'Синяя область показывает, куда можно пойти'
            : 'Нет цели рядом. Завершите ход.')
      : B.log[B.log.length - 1] || label;
  if (can && a.skill === 'rush' && !a.cd && enemiesOf(B, a, true).length)
    hint = skill
      ? 'Разгон +' + 35 * rushSteps(B, a, opts[0]) + '% · Выберите цель умения'
      : 'Клин · выберите умение для разгона';
  if (can && !skill && opts.some(t => attackPlan(B, a, t)?.move))
    hint = 'Нажмите на красную цель для подхода и атаки';
  if (can && !canWithdraw(B) && row19(a.pos) >= 5 && !skill) hint = 'Нет безопасной земли для отступления.';
  if (can && !skill && archer(a) && opts.length)
    hint =
      opts.length > 1
        ? 'Разброс урона над целью. Удерживайте цель для подробностей.'
        : shotText(B, impactFrom(B, a, opts[0]), opts[0]);
  if (can && !skill && a.reload) hint = 'Перезарядка · можно только двигаться';
  else if (can && !skill && !opts.length && D(a).ranged)
    hint =
      stepsLeft(a) && moves.length
        ? 'Цель вне досягаемости · подойдите ближе'
        : 'Нет цели рядом. Завершите ход.';
  if (can && !skill && !opts.length && swaps.length)
    hint = 'Для обмена коснитесь союзника с мятной подсветкой';
  let warning = B.warning22;
  if (warning && !B.foes.some(t => t.id === warning.id && onField(t))) warning = null;
  if (warning && can && !skill)
    hint =
      skillName(jobs[warning.id].skill) +
      ' · ' +
      (warning.tiles.includes(a.pos) ? 'Уйдите с полосатой клетки!' : 'Удар в раунде ' + warning.round);
  if (can && skill && allySkill(a.skill))
    hint = a.skill === 'haste' ? 'Выберите союзника для дополнительного хода' : 'Выберите союзника';
  if (can && !skill && B.bonusAction)
    hint = B.bonusAction.boost ? 'Ускорение · дополнительный ход' : 'Ярость · дополнительный ход';
  let controls = can ? '<button class="endKey" onclick="holdPosition()">Конец хода</button>' : '';
  let movement = can
    ? '<div class="moveLeft"><span>' +
      glyph('move', 16) +
      stepsLeft(a) +
      '/' +
      pace(a) +
      '</span><span data-stat="scope" aria-label="Дальность ' +
      rangeHere(B, a) +
      '">' +
      glyph('scope', 15) +
      rangeHere(B, a) +
      '</span></div>'
    : '';
  $('orders').innerHTML = localize(
    turnOrder() +
      '<div class="actionRow"><div class="current' +
      (a.foe ? ' enemy22' : '') +
      '"><small>' +
      label +
      ' · Ин. ' +
      a.roll +
      '</small><h3>' +
      rankName(a) +
      '</h3></div>' +
      movement +
      battleCommand(a, can) +
      controls +
      '</div><p id="note" class="' +
      (warning ? 'alert22' : '') +
      '">' +
      hint +
      '</p>'
  );
  paintBattle(B, a, can, opts, null, displayedTurn);
  juiceTurn21(a);
  slideTurnRail();
}
function autoMode() {
  if (!B) return;
  auto = !auto;
  skill = false;
  if (locked) updateBattleBar();
  else {
    if (actor().foe) updateBattleBar();
    else renderBattle();
    schedule();
  }
}
const ready = () => B && B.started && !locked && !auto && !actor().foe && overlay.hidden;
function play(v, s, move = null) {
  if (!B || locked) return;
  $('toast').hidden = true;
  closePeek();
  locked = true;
  if (!actor().foe && !auto) B.manual = true;
  let b = B,
    old = actor().pos,
    { a, events, title, path, capture, partner, sfx } = resolve(b, v, s, move);
  if (sfx && ['heal', 'purge', 'cover', 'rebirth'].includes(sfx) && !events.length) events.push([a, 0]);
  let dur = animateCombat(
    a,
    old,
    events,
    false,
    path,
    capture,
    partner,
    { haste: 'cover', empower: 'cover', berserk: 'strike' }[sfx] || sfx || ''
  );
  $('note').textContent = localize(title);
  timer = setTimeout(() => {
    if (B === b) {
      completeTurn(b);
      advance();
    }
  }, dur + 25);
}
