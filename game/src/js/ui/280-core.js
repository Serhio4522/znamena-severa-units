function chime(...ns) {
  if (ns.length === 1) AUDIO.click('ui_tap');
  else sfx('ui_confirm');
}
function toast(txt) {
  clearTimeout(toastId);
  if (
    !overlay.hidden &&
    overlay.dataset.muster !== '1' &&
    $('sheet').querySelector &&
    document.documentElement
  ) {
    let t = $('sheet').querySelector('.inlineToast');
    if (!t) {
      t = document.createElement('div');
      t.className = 'inlineToast';
      t.setAttribute('role', 'status');
      $('sheet').insertBefore(t, $('sheet').querySelector('h1').nextSibling);
    }
    t.innerHTML = localize(txt);
    return;
  }
  $('toast').innerHTML = localize(txt);
  $('toast').hidden = false;
  toastId = setTimeout(() => ($('toast').hidden = true), 2400);
}
function hide() {
  rosterPrompt = null;
  heldRosterPointer = null;
  clearCardDrag();
  overlay.dataset.muster = '0';
  liftSeat = null;
  liftGear = null;
  closePeek();
  overlay.hidden = true;
  AUDIO.ambienceDuck(false);
}
function dialog(title, content, canClose = true) {
  lastSheet = [title, content, canClose];
  AUDIO.ambienceDuck(true);
  clearCardDrag();
  closePeek();
  overlay.dataset.muster = content.startsWith('<div class="rollBoard"') ? '1' : '0';
  if (overlay.dataset.muster === '0') liftSeat = null;
  $('toast').hidden = true;
  overlay.hidden = false;
  overlay.dataset.close = canClose ? 1 : 0;
  let growth = content.startsWith('<section class="growth">');
  $('sheet').className = growth ? 'sheet growthSheet' : 'sheet';
  $('sheet').innerHTML = localizeSheet(
    growth
      ? '<div class="growthTop"><button onclick="army()"><i>‹</i> К отряду</button><h1>' +
          title +
          '</h1><button aria-label="Закрыть" onclick="hide()">×</button></div>' +
          content
      : (canClose ? '<button class="close" aria-label="Закрыть" onclick="hide()">×</button>' : '') +
          '<h1>' +
          title +
          '</h1>' +
          content
  );
  $('sheet').scrollTop = 0;
}
overlay.onclick = e => {
  if (e.target === overlay && overlay.dataset.close === '1') hide();
};
function btn(title, action, style = 'main wide', disabled = false) {
  return (
    '<button class="btn ' +
    style +
    '" onclick="' +
    action +
    '" ' +
    (disabled ? 'disabled' : '') +
    '>' +
    title +
    '</button>'
  );
}
const hpbar = (v, m, r = false) =>
  '<div class="hp ' +
  (r ? 'red' : '') +
  '"><i style="width:' +
  Math.min(100, (v / m) * 100) +
  '%"></i></div>';
const scrollBox = $('scrollBox'),
  world = $('world');
world.onclick = onMapTap;
let manualMapScale = false;
function resize() {
  if (!overlay.hidden && $('sheet').className === 'sheet muster' && active()) rosterScreen();
  let rect = map.getBoundingClientRect();
  if (!manualMapScale && rect.width) viewScale = Math.max(0.87, Math.min(1.4, rect.width / 390));
  world.style.width = W * viewScale + 'px';
  world.style.height = H * viewScale + 'px';
  if (land.width !== W || land.height !== H) {
    land.width = W;
    land.height = H;
  }
  fxSize();
  terrain();
  mist();
  pins();
  centerOn(S.pos);
  if (B && B.grid === 2 && !$('battle').hidden) {
    drawField();
    if (!locked) renderBattle();
  }
}
function centerXY(x, y) {
  scrollBox.scrollLeft = x * viewScale - scrollBox.clientWidth / 2;
  scrollBox.scrollTop = y * viewScale - scrollBox.clientHeight / 2;
}
function centerOn(i) {
  let [x, y] = S.road && S.pos === i ? standing() : pts[i];
  centerXY(x, y - 17);
}
function locate(i) {
  hide();
  centerOn(i);
  if (i !== S.pos) toast(home(i));
}
function tint(i) {
  let j = remember(i);
  return S.held[i] ? '#79c9ff' : j >= 0 ? lords[j].color : mapHostile(i) ? '#ed8f67' : '#d7ebe5';
}
function pins() {
  $('labels').innerHTML = localize(
    sites
      .map(([name], i) => {
        if (!S.chart[i]) return '';
        let j = visible(i) ? atBot(i) : -1,
          o = remember(i);
        let mark = broken20(i)
          ? 'Обвал'
          : visible(i) && baronHere(i)
            ? 'Барон'
            : visible(i) && roamAt(i)
              ? roamAt(i).wild
                ? 'Бродяги'
                : 'Нежить'
              : S.held[i] && keeps.includes(i)
                ? S.raid && S.raid.i === i
                  ? 'Набег · ' + S.raid.due + ' д.'
                  : 'Щит · ' + S.forts[i].length
                : '';
        return (
          '<button aria-label="' +
          name +
          '" class="pin ' +
          (S.held[i] ? 'own' : mapHostile(i) ? 'hostile' : '') +
          (nowAt(i) ? ' here' : '') +
          (visible(i) ? '' : ' dim') +
          '" style="left:' +
          (pts[i][0] / W) * 100 +
          '%;top:calc(' +
          (pts[i][1] / H) * 100 +
          '% + 27px)" onclick="visit(' +
          i +
          ')">' +
          (j >= 0
            ? '<b class="armyTag" style="background:' +
              lords[j].fill +
              ';border-color:' +
              lords[j].color +
              '">' +
              lords[j].name +
              '</b>'
            : '') +
          '<span style="border-color:' +
          tint(i) +
          (o >= 0 ? ';background:' + lords[o].fill : '') +
          '">' +
          (S.held[i]
            ? icon('shield', 14)
            : bases.includes(i)
              ? '♜'
              : mapHostile(i)
                ? icon('sword', 14)
                : '✦') +
          name +
          '</span>' +
          (mark
            ? '<b class="armyTag" style="background:#292444;border-color:#dfa078">' + mark + '</b>'
            : '') +
          '</button>'
        );
      })
      .join('') +
      barrierPins() +
      bossPins22() +
      markers() +
      mapHero()
  );
  if (travel) return;
  $('dock').innerHTML = localize(
    '<button onclick="overview()">' +
      icon('scroll', 20) +
      'Обзор</button>' +
      (S.road
        ? '<button onclick="directions()">' + glyph('move', 19) + 'Тропа</button>'
        : '<button onclick="rivals()">' + icon('flag', 19) + 'Соперники · ' + (4 - slain20()) + '</button>') +
      '<button onclick="centerOn(S.pos);army()">' +
      avatar(S.army[0] || { id: leaders[S.role] }, 24) +
      'Герой</button>'
  );
}
function overview() {
  let marks = pts
    .map(([x, y], i) => {
      if (!S.chart[i]) return '';
      let j = visible(i) ? atBot(i) : -1,
        col = tint(i),
        sym = nowAt(i)
          ? '★'
          : j >= 0 || (visible(i) && (roamAt(i) || baronHere(i)))
            ? '◆'
            : keeps.includes(i)
              ? '♜'
              : '●';
      return (
        '<button aria-label="' +
        home(i) +
        '" class="dot" style="top:' +
        (100 * (y - 6)) / H +
        '%;left:' +
        (x / W) * 100 +
        '%;color:' +
        (i === S.pos ? '#75f1ce' : col) +
        '" onclick="inspect(' +
        i +
        ')"><strong>' +
        sym +
        '</strong></button>'
      );
    })
    .join('');
  if (S.road) {
    let [x, y] = standing();
    marks +=
      '<button class="dot" style="top:' +
      (100 * (y - 6)) / H +
      '%;left:' +
      (100 * x) / W +
      '%;color:#96ffe5" onclick="focusHero()"><strong>★</strong></button>';
  }
  dialog(
    'Земли Севера',
    '<div id="atlas"><canvas id="mini" width="432" height="600"></canvas>' +
      marks +
      '</div><p class="hint center">★ @@PLAYER@@ &nbsp; ◆ Армия &nbsp; ♜ Замок<br>Нажмите на метку, чтобы выбрать цель.</p>' +
      btn('Соперники', 'rivals()', 'wide')
  );
  let mc = $('mini').getContext('2d');
  let img = $('ground');
  if (img.complete && img.naturalWidth) mc.drawImage(img, 0, 0, 432, 600);
  mc.drawImage(land, 0, 0, 432, 600);
  mc.drawImage($('mist'), 0, 0, 432, 600);
}
function inspect(i) {
  centerOn(i);
  visit(i);
}
function survey() {
  sightings20();
  for (let [k, [a, b]] of obstacles.entries()) if (visible(a) || visible(b)) S.chart[31 + k] = true;
  const p = S.pos;
  if (!S.road) S.seen[p] = true;
  for (let i = 0; i < sites.length; i++)
    if (visible(i)) {
      S.memory[i] = S.owner[i];
      S.chart[i] = true;
    }
}
function visible(i) {
  if (S.road) return S.road.a === i || S.road.b === i;
  return (
    i === S.pos ||
    (near[S.pos].includes(i) && !secret20(i, S.pos)) ||
    !!(S.finds?.[3] && near[S.pos].some(n => !secret20(n, S.pos) && near[n].includes(i) && !secret20(i, n)))
  );
}
function remember(i) {
  return visible(i) || S.held[i] ? S.owner[i] : S.memory[i];
}
function mist() {
  let f = $('mist');
  f.width = W / 4;
  f.height = H / 4;
  let c = f.getContext('2d');
  c.setTransform(1, 0, 0, 1, 0, 0);
  c.fillStyle = '#061219';
  c.fillRect(0, 0, W, H);
  let n = 47;
  for (let i = 0; i < 1450; i++) {
    n = (n * 16807) % 2147483647;
    c.fillStyle = i % 4 ? '#26375139' : '#35446266';
    c.fillRect((n % W) / 4, ((n >> 8) % H) / 4, 1, 1);
  }
  function openArea(x, y, a, b) {
    x /= 4;
    y /= 4;
    a /= 4;
    b /= 4;
    let g = c.createRadialGradient(x, y, a, x, y, b);
    g.addColorStop(0, 'rgba(0,0,0,1)');
    g.addColorStop(0.63, 'rgba(0,0,0,.49)');
    g.addColorStop(1, 'rgba(0,0,0,0)');
    c.fillStyle = g;
    c.fillRect(x - b, y - b, b * 2, b * 2);
  }
  for (let live of [false, true]) {
    c.globalCompositeOperation = 'destination-out';
    pts.forEach(([x, y], i) => {
      if (live ? visible(i) : S.chart[i]) openArea(x, y - 24, 98, 205);
    });
    edges.forEach(([a, b], i) => {
      if (live ? !(visible(a) && visible(b)) : !(S.chart[a] && S.chart[b])) return;
      let t = tracks[i];
      for (let j = 0; j < t.length; j += 64) openArea(t[j][0], t[j][1], 75, 129);
    });
    c.globalCompositeOperation = 'source-over';
    if (!live) {
      c.fillStyle = 'rgba(4,11,30,.59)';
      c.fillRect(0, 0, W, H);
    }
  }
  c.globalCompositeOperation = 'destination-out';
  openArea(...standing(), 162, 270);
  c.globalCompositeOperation = 'source-over';
  lighting(S.steps);
}
function hud() {
  let hp = S.army.reduce((a, u) => a + u.hp, 0),
    total = S.army.reduce((a, u) => a + maxhp(u), 0),
    count = rosterSlots().filter(u => u && available(u)).length;
  $('bar').innerHTML = localize(
    '<button onclick="quest()">' +
      icon('scroll', 22) +
      'День ' +
      S.day +
      '</button><i class="sep"></i><button onclick="budget()">' +
      icon('coin', 23) +
      S.gold +
      '<span class="plus" style="color:' +
      (net() < 0 ? '#ffa494' : '#91dfa9') +
      '">' +
      sign(net()) +
      '</span></button><i class="sep"></i><button onclick="how()">' +
      sunAt(S.steps) +
      '</button><i class="sep"></i><button aria-label="Меню" onclick="menu()">' +
      icon('menu', 26) +
      '</button>'
  );
  $('foot').innerHTML = localize(
    '<div class="row"><button class="row flex" onclick="army()">' +
      avatar(S.army[0] || { id: 'hero' }, 49, 'portrait') +
      '<div class="flex"><h2>@@PLAYER@@ <small class="gold">· ' +
      where() +
      '</small></h2>' +
      hpbar(hp, total) +
      '<small>Отряд ' +
      S.army.length +
      '/8 · ' +
      hp +
      '/' +
      total +
      ' ОЗ</small></div></button>' +
      btn(icon('moon', 21) + 'Привал', 'rest()', 'main') +
      '</div><nav><button onclick="army()">' +
      icon('shield', 23) +
      'Отряд' +
      (count ? '<em>' + count + '</em>' : '') +
      '</button><button class="gate22" onclick="book22()">' +
      icon('emberwyrm', 37) +
      'Легенды</button></nav>'
  );
  juiceHud();
}
function redraw() {
  hud();
  terrain();
  mist();
  pins();
  centerOn(S.pos);
  save();
}
function menu() {
  if (travel) return;
  dialog(
    'Знамёна Севера V',
    '<div class="line">' +
      icon(leaders[S.role], 64) +
      icon('flag', 34) +
      icon('lord', 64) +
      '</div><p style="text-align:center">@@PLAYER@@ · ' +
      titles[S.role] +
      '<br>' +
      (S.hard ? 'Суровый поход' : 'Обычный поход') +
      ' · День ' +
      S.day +
      '<br><small>' +
      (saveOK ? 'Прогресс сохраняется автоматически' : 'Сохранение недоступно в этом браузере') +
      '</small></p>' +
      btn('Продолжить', 'hide()') +
      (S.lastXP ? btn('Боевой опыт', 'lastExperience()', 'wide') : '') +
      btn('Задания', 'quest()', 'wide') +
      btn('Гарнизоны', 'castles()', 'wide') +
      btn('Как играть', 'how()', 'wide') +
      btn('Настройки', "openSettings('map')", 'wide') +
      btn('Главное меню', 'toTitle()', 'wide')
  );
}
function toggleSound() {
  sound = !sound;
  applyAudioSettings({ muted: !sound });
  save();
  chime(330, 523);
  menu();
}
function notice() {
  return baronCard();
}
function castles() {
  let cards = strongholds
    .map(
      i =>
        '<div class="panel"><div class="row"><div class="flex"><h3>' +
        home(i) +
        '</h3><small>' +
        (S.held[i]
          ? 'Гарнизон ' + S.forts[i].length + '/8 · ' + wage(S.forts[i]) + ' м/д'
          : S.chart[i]
            ? 'Под чужим знаменем'
            : 'Не открыто') +
        '</small></div>' +
        (nowAt(i)
          ? btn('Состав', 'camp(1)', 'main')
          : S.chart[i]
            ? btn('На карте', 'inspect(' + i + ')', '')
            : '') +
        '</div>' +
        (S.forts[i].length
          ? '<div class="line wrapIcons">' + S.forts[i].map(u => avatar(u, 32)).join('') + '</div>'
          : '') +
        '</div>'
    )
    .join('');
  dialog(
    'Замки',
    notice() +
      cards +
      '<p class="hint">В своём замке перетащите бойцов в нижние ряды отряда. Стены дают защитникам +3 брони и 10 временных ОЗ. При свободном месте на помощь приходит местный защитник. Разбитый гарнизон погибает.</p>' +
      btn('Отряд', 'army()', 'wide') +
      btn('На карту', 'hide()', 'wide')
  );
}
function ledger() {
  return ledger22();
}
function dailyReport() {
  return S.news.map(a => '<p class="hint">' + a + '</p>').join('');
}
function budget() {
  dialog(
    'Казна · ' + S.gold,
    ledger() +
      dailyReport() +
      '<h3>Сегодня · ' +
      payroll() +
      ' монет</h3><div class="panel">В строю · ' +
      paidWages22(wage(S.army)) +
      ' &nbsp; Резерв · ' +
      paidWages22(wage(S.reserve)) +
      keeps
        .filter(i => S.held[i])
        .map(i => '<small>' + home(i) + ' · ' + paidWages22(wage(S.forts[i])) + '</small>')
        .join('') +
      '</div>' +
      btn('Гарнизоны', 'castles()', 'wide') +
      btn('Распорядиться отрядом', 'camp()', 'wide') +
      '<h3 style="margin-top:14px">Владения</h3>' +
      sites
        .map(([n, x, y, g], i) =>
          g && S.held[i] ? '<div class="panel row">' + n + '<b class="plus">+' + g + '</b></div>' : ''
        )
        .join('') +
      btn('К карте', 'hide()', 'wide')
  );
}
function rest() {
  if (!active()) return;
  dialog(
    'Привал · день ' + (S.day + 1),
    ledger() +
      notice() +
      '<p>На рассвете живые бойцы гарнизона восстановят 50% ОЗ. Строй и лагерь сохранят свои раны.</p><p class="hint">Противники сделают свой ход. Павших исцелить нельзя.</p>' +
      (hasInfirmary() && rosterSlots().some(wounds) ? btn('Лечение', 'infirmary()', 'wide') : '') +
      btn('Отдохнуть до утра', 'nextDay()') +
      btn('Гарнизоны', 'castles()', 'wide') +
      btn('Отряд', 'army()', 'wide')
  );
}
