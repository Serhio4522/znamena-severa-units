// The expedition uses the peak as its map anchor. Only a victory advances the trail.
const northStages = [
  ['spear scout veteran', 120],
  ['horseman bastion ranger hex', 160],
  ['knight lancer healer eagle', 200],
  ['bastion sniper giant champ oracle', 260],
  ['healer wall giant champ eagle shadow', 320],
  ['northguard wall champ eagle abbot oracle', 450]
];
function northButton() {
  const depth = S.northDepth || 0;
  return btn('Северная тропа · ' + depth + '/6', 'northPanel()', 'wide');
}
function northPanel() {
  if (!active()) return;
  const depth = S.northDepth || 0,
    stage = northStages[depth];
  let body = '<p>Багровый пик · ' + depth + '/6</p>';
  if (!stage) {
    body += '<p class="plus">Северная тропа пройдена</p>';
    if (!S.northGuard)
      body +=
        btn('Северный страж', 'takeNorthGuard()', 'wide', !roomForRecruit()) +
        (!roomForRecruit() ? '<p>Нет свободного места</p>' : '');
  } else {
    const ids = stage[0].split(' ');
    body +=
      '<div class="panel"><h2>Противник · ' +
      ids.length +
      '</h2>' +
      ids.map(id => '<div class="line">' + avatar({ id }, 36) + jobs[id].name + '</div>').join('') +
      '<p class="gold">Золото +' +
      stage[1] +
      '</p></div>';
    if (!nowAt(6) || !S.held[6])
      body += '<p>Начало пути — Багровый пик</p>' + btn('Показать · ' + home(6), 'locate(6)');
    else body += btn('В бой · 1 ч.', 'startNorth()', 'wide main', !S.steps || S.attack !== -1);
  }
  dialog('Северная тропа', body);
}
function takeNorthGuard() {
  if (!active() || S.northDepth !== 6 || S.northGuard || !roomForRecruit()) return;
  S.northGuard = true;
  (S.army.length < capacity ? S.army : S.reserve).push(unit('northguard'));
  redraw();
  army();
}
function startNorth() {
  const depth = S.northDepth || 0,
    stage = northStages[depth];
  if (!active() || !stage || !nowAt(6) || !S.held[6] || !S.steps || S.attack !== -1) return;
  hide();
  S.steps--;
  B = forge(S.army, stage[0].split(' '), 6, -1, 'north');
  B.foes.forEach((f, k) => {
    const gear = depth >= 4 ? baronGear[k].slice() : [];
    const fresh = fighter({ id: f.id, hp: jobs[f.id].hp, gear }, k, true, false, 6 * (depth + 1));
    Object.assign(f, fresh, { equipped: gear });
    f.max += S.day;
    f.hp = f.max;
  });
  B.rate = stakes(B);
  locked = auto = skill = false;
  showBattle();
}
function clearNorth() {
  const depth = S.northDepth || 0;
  S.northDepth = depth + 1;
  if (depth === 1 || depth === 4) holdLoot(depth === 1 ? 4 : 5);
  return northStages[depth][1];
}
