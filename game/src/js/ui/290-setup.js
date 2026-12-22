let draft = null;
function restart() {
  draft = { role: -1, hard: false, nick: S.nick || '', origin: gameLang };
  setupPage();
}
function setupPage() {
  let r = draft.role,
    d = r < 0 ? null : jobs[leaders[r]];
  let heroes = leaders
    .map(
      (id, k) =>
        '<button class="pathHero" aria-pressed="' +
        (k === r) +
        '" onclick="selectRole(' +
        k +
        ')">' +
        icon(id, 66) +
        '<span>' +
        titles[k] +
        '</span></button>'
    )
    .join('');
  let stats = d ? '<div class="line"><b>' + d.hp + ' ОЗ</b>' + shortStats(d) + '</div>' : '';
  let profile = d
    ? [
        'Ближний бой. Нанимает живых бойцов.',
        'Дальний бой. Объединяет живых и нежить.',
        'Начинает в ближнем бою. Вся армия состоит из нежити.',
        'Дальний бой. Ведёт живых бойцов. Быстрее других идёт по тропам.'
      ][r]
    : 'Выберите героя.';
  let info = '<div class="vow">' + stats + '<p>' + profile + '</p></div>';
  let diff =
    '<div class="modes">' +
    [false, true]
      .map(
        (h, i) =>
          '<button aria-pressed="' +
          (h === draft.hard) +
          '" onclick="chooseLevel(' +
          h +
          ')">' +
          (h ? 'Суровый' : 'Обычный') +
          '</button>'
      )
      .join('') +
    '</div>';
  dialog(
    'Знамёна Севера V',
    '<div class="startPane"><p class="center goal">Победите барона. Срок не ограничен.</p><label for="nickname">Ник героя</label><input id="nickname" autocomplete="off" autocapitalize="words" maxlength="16" spellcheck="false" placeholder="Введите ник" enterkeyhint="done" oninput="draft.nick=this.value" onkeydown="if(event.keyCode===13)this.blur()"><div class="classGrid">' +
      heroes +
      '</div>' +
      info +
      diff +
      '<div id="validation" role="alert"></div>' +
      (!S.intro && !S.end ? '<p class="dangerText center">Новый поход заменит текущий прогресс.</p>' : '') +
      btn('Начать поход', 'launch()') +
      (!S.intro || shell.title ? btn('Назад', 'cancelSetup()', 'wide') : '') +
      '</div>',
    false
  );
  $('nickname').value = draft.nick;
}
function selectRole(r) {
  if (!draft || !leaders[r]) return;
  draft.role = r;
  refreshPage();
}
function chooseLevel(h) {
  if (!draft) return;
  draft.hard = h;
  refreshPage();
}
function refreshPage() {
  let y = $('sheet').scrollTop;
  setupPage();
  $('sheet').scrollTop = y;
}
function cancelSetup() {
  gameLang = draft.origin;
  draft = null;
  pageLanguage();
  S.end ? ending() : menu();
}
function launch() {
  if (!draft) return;
  let name = cleanName($('nickname').value);
  if (!name || !/[\p{L}\p{N}]/u.test(name)) {
    $('validation').textContent = localize('Укажите ник с буквами или цифрами.');
    $('nickname').focus();
    return;
  }
  if (draft.role < 0) {
    $('validation').textContent = localize('Сначала выберите героя.');
    return;
  }
  start(draft.hard, draft.role, name, startTrail20());
}
function start(hard, role, nick, origin = 0) {
  if (!draft || !leaders[role] || !nick) return;
  S = fresh(hard, role, nick);
  if (origin) deploy20(origin);
  stash();
  S.lang = gameLang;
  draft = null;
  persistLanguage();
  B = null;
  survey();
  hide();
  redraw();
  chime(262, 392, 523);
  if (S.escort22) escortMenu22();
  else toast('Начало похода · ' + home(S.pos));
}
function how() {
  dialog(
    'Правила похода',
    '<p>День длится с 06:00 до 21:00. Коснитесь тропы для короткого перехода или стрелки для выбора цели. В пути можно остановиться. На рассвете отряд продолжит путь. В руины ведут узкие тропы.</p><p>Гибель героя завершает поход.</p>' +
      '<p>На карте коснитесь места, чтобы увидеть состав противника до боя.</p>' +
      tacticRules() +
      '<p><b class="gold">Инициатива.</b> В начале раунда к инициативе прибавляется от 1 до 6. Удерживайте бойца, чтобы открыть его карточку и журнал. Короткое касание врага сразу наносит удар.</p><p><b class="gold">Развитие.</b> ' +
      xpRules() +
      ' Для повышения и смены класса нужен только опыт. Герой получает половину жалованья.' +
      ' Улучшение сразу меняет класс бойца и восстанавливает 30% ОЗ.</p><p><b class="gold">Раны.</b> Яд снимает 6 ОЗ до хода трижды. Проклятие на два хода снимает броню и защиту от магии и вдвое снижает силу удара. Эффекты заканчиваются после битвы. Мёртвые не возвращаются.</p><p><b class="gold">Лечение</b> · На рассвете живые бойцы гарнизона восстановят 50% ОЗ. Строй и лагерь сохранят свои раны.</p><p>В своих замках и деревнях можно заплатить за лечение. В замке лечение нежити стоит 1 монету за 1 ОЗ.</p><p><b class="gold">Замки.</b> В своём замке перетащите бойцов в нижние ряды отряда. Он отражает атаки автоматически. Для победы разбейте барона. Сражаться с другими соперниками необязательно.</p><p><b class="gold">Казна.</b> За всех бойцов платят каждый день. При нехватке золота они могут дезертировать. Распущенные бойцы пополняют силы соперников или становятся бродягами.</p>' +
      btn('Задания', 'quest()') +
      btn('К карте', 'hide()', 'wide')
  );
}
