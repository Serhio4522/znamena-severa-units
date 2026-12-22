function visit(i) {
  if (!active() || !S.chart[i]) return;
  if (broken20(i)) {
    crossing20(i);
    return;
  }
  let [name, x, y, g, , story] = sites[i],
    way = route(i),
    n = way ? way.length - 1 : 0,
    own = S.held[i],
    seen = visible(i),
    j = seen ? atBot(i) : -1;
  let p = seen && roamAt(i);
  let content =
    (!seen ? '<p class="hint center">Место вне поля зрения.</p>' : '') +
    (j >= 0
      ? '<h2 class="center" style="color:' + lords[j].color + '">Армия · ' + lords[j].name + '</h2>'
      : '');
  let cut = blocked(S.pos, i);
  if (cut >= 0)
    content += '<p class="dangerText">× ' + (cut < 6 ? 'Болото' : 'Утёсы') + ' · Прямого пути нет.</p>';
  if (S.road && !way) {
    dialog(name, mapDirections() + opponentsPanel(i));
    return;
  }
  if (!own || i === 0) content += '<p>' + story + '</p>';
  else content += '<p>Под вашим знаменем.' + (i === 5 ? ' Кольчуга уже надета.' : '') + '</p>';
  if (seen && baronHere(i)) content += '<h2 class="dangerText">Барон</h2>';
  if (g) content += '<p class="gold">Доход за день +' + g + '</p>';
  if (seen && hostile(i)) content += '<p class="gold">За победу +' + reward(i, j, p, baronHere(i)) + '</p>';
  if (p)
    content +=
      '<p>' +
      (p.wild ? 'Бродячий отряд' : 'Нежить на поле боя') +
      ' перекрывает путь. Сначала нужно освободить дорогу.</p>';
  if (own && keeps.includes(i))
    content +=
      '<div class="panel">Гарнизон · ' +
      S.forts[i].length +
      '/8' +
      (S.raid && S.raid.i === i ? '<small class="dangerText">Набег в день ' + S.raid.due + '</small>' : '') +
      '</div>';
  content += opponentsPanel(i);
  if (!way) {
    let k = onward(i);
    content +=
      k >= 0
        ? '<p>Сначала займите «' + home(k) + '».</p>' + btn('Показать · ' + home(k), 'inspect(' + k + ')')
        : '<p>Откройте соседние земли.</p>' + btn('К герою', 'locate(S.pos)');
  } else if (!n)
    content +=
      '<p class="plus">Ваш отряд здесь.</p>' +
      btn('Отряд', 'army()', 'wide') +
      (hasInfirmary() ? btn('Лечение', 'infirmary()', 'wide') : '');
  else if (!S.steps) content += btn('Привал', 'rest()');
  else
    content +=
      '<div class="clockLine">' +
      arrival(distanceTo(way)) +
      '</div>' +
      btn(seen && hostile(i) ? 'В бой' : 'В путь', 'go(' + i + ')');
  if (i === 6) content += northButton();
  dialog(name, content);
}
// 6.2.0: a smuggler in the party raises battle gold (campaign/262-upkeep.js).
function reward(i, j, pack, baron = false) {
  return lootBonus22(baseReward22(i, j, pack, baron));
}
function baseReward22(i, j, pack, baron) {
  if (baron) return 360;
  return pack
    ? 45
    : j >= 0
      ? 215
      : lair22[i]
        ? 180
        : bases.includes(i)
          ? 125
          : kind(i) === 'ruin'
            ? 60 + 24 * sites[i][4].length
            : sites[i][4].length >= 3
              ? 85
              : 60;
}
function finish(win) {
  if (B?.mode === 'arena') return leave22(win ? 'Виктория!' : 'Тренировка завершена');
  clearTimeout(timer);
  pendingCard = null;
  let b = B,
    { i, j, mode } = b,
    heroDead = b.team.some(f => f.k === 0 && !alive(f));
  const wounded = heroDead && rescueHero(b);
  if (heroDead) win = false;
  if (!win) S.streak = 0;
  if (!win && j >= 0) saveMarch22(j, b.foes);
  let ominous = mode !== 'north' && bury(i, b),
    { names, receipt } = losses(S.army, b, i, win);
  B = null;
  settleLegacyTraining();
  auto = false;
  locked = false;
  skill = false;
  $('battle').hidden = true;
  if (heroDead && !wounded) {
    sfx('defeat_stinger');
    S.end = -2;
    S.fell = i;
    redraw();
    ending();
    return;
  }
  let report =
    (!win && names.length ? '<p class="dangerText">Погибли · ' + names.join(', ') + '</p>' : '') +
    (ominous ? '<p class="hint">Над полем боя сгущается туман. Здесь может подняться нежить.</p>' : '');
  if (win) {
    if (b.foes.some(isBoss22)) {
      (S.hunts22 ??= {})[i] = true;
      report += '<p>Сила против свиты барона · +4%</p>';
    }
    if (b.isLord) {
      S.baron.defeated = true;
      S.baron.pos = -1;
      holdLoot(5);
      report += '<p>Барон повержен · Перстень гор</p>';
    }
    let amount = mode === 'north' ? clearNorth() : reward(i, j, mode === 'roam', b.isLord);
    S.won++;
    S.gold += amount;
    report += victoryBonus(b, !names.length, amount);
    report += spoil(b.isLord || b.foes.some(isBoss22));
    let retreated = false,
      before = S.armor,
      wasHeld = S.held[i],
      first = false;
    if (mode === 'north') report += northButton();
    else if (mode === 'roam' || (b.isLord && mode !== 'defend')) {
      S.packs = S.packs.filter(p => p.pos !== i);
      if (!hostile(i)) first = conquer(i);
      else report += '<p>Дорога свободна. Местный гарнизон всё ещё держит позицию.</p>';
    } else {
      if (j >= 0) retreated = !dropBot(j);
      first = conquer(i);
    }
    sfx('victory_stinger');
    if (S.held[i]) {
      let clue = claim20(i);
      report += clue;
      if (clue) sfx('chest_open', { delay: 0.21 });
    }
    if (win20()) return;
    let extra =
      bases.includes(i) && !wasHeld
        ? '<p>Замок взят. Оставьте защитников на случай набега.</p>'
        : j >= 0
          ? '<p>' +
            lords[j].name +
            (retreated && !S.bots[j].out ? ' отступает в свой замок.' : ' покидает поход.') +
            '</p>'
          : '';
    if (!wasHeld && S.held[i] && sites[i][3])
      extra += '<p class="plus">Доход за день +' + sites[i][3] + '</p>';
    if (!before && S.armor) extra += '<p>Кольчуга повышает максимум здоровья на 8 ОЗ.</p>';

    let last = !S.steps;
    dialog(
      mode === 'defend' ? 'Атака отбита!' : 'Виктория!',
      '<div class="line">' +
        icon('shield', 38) +
        '<h2>' +
        home(i) +
        '</h2></div><div class="panel"><p>Золото <b class="gold">+' +
        amount +
        '</b></p>' +
        extra +
        report +
        '</div>' +
        xpReport(receipt) +
        (!last && !S.unclaimed?.length ? btn('Отряд', 'army()') : '') +
        btn('Продолжить', 'post()', 'wide'),
      false
    );
  } else {
    if (mode === 'defend' && !rout(j)) {
      seize(S.pos, j >= 0 ? j : -1);
      return lose();
    }
    dialog(
      wounded ? 'Герой тяжело ранен' : 'Отступление',
      (wounded
        ? '<p class="dangerText">Герой выжил с 1 ОЗ. Потеряно 20% золота и остаток дня. Следующая смертельная рана завершит поход.</p>'
        : '') +
        '<p>Отряд отступил. Раны и потери сохранены.</p>' +
        report +
        btn('На карту', 'post()'),
      false
    );
  }
  redraw();
}
function post() {
  hide();
  checkLoss();
  if (active() && S.attack === -1 && S.unclaimed?.length) lootChoice();
}
function lose() {
  S.end = -1;
  save();
  ending();
}
function ending() {
  let won = S.end === 1;
  dialog(
    won ? 'Долина свободна!' : S.end === -2 ? 'Герой пал' : 'Поход окончен',
    '<div class="line">' +
      icon(won ? leaders[S.role] : 'lord', 76) +
      '</div><h2 class="center">@@PLAYER@@</h2><p>' +
      (won
        ? 'Барон повержен. Долина свободна!'
        : S.end === -2
          ? 'Последнее сражение · ' + home(S.fell) + '. Дружина потеряла своего предводителя.'
          : 'Отряд потерял последнюю безопасную землю.') +
      '</p><div class="panel">День ' +
      S.day +
      ' · Земли ' +
      S.held.filter(Boolean).length +
      '/' +
      sites.length +
      '<p>Победы · ' +
      S.won +
      ' &nbsp; Потери · ' +
      S.lost.length +
      '</p></div>' +
      progressPanel() +
      (won ? xpReport(S.lastXP) : '') +
      btn('Новый поход', 'restart()'),
    false
  );
}
