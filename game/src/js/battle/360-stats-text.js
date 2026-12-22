const spiritScale = [20, 35, 50];
function phasing(d) {
  let i = phaseIndex(d);
  return i < 0 ? 0 : spiritScale[i];
}
function damageRange(b, a, t, s = '', skipCover = false) {
  if (!alive(t)) return [0, 0];
  let type = damageClass(a, s),
    off = traits(a),
    res = traits(t),
    magic = type === 'arc';
  let force = magic ? off.spell : type === 'reach' ? off.ranged : off.atk;
  if (b.isLord && !a.foe) force *= 1 + relicForce20() / 100;
  let factor =
    { strike: 2, volley: 0.8, talon: 1.65, inferno: 1.35, blizzard: 1.15, quake: 1.1, miasma: 0.92 }[s] || 1;
  factor *= variantFactor(b, a, t, s);
  if (!factor) return [0, 0];
  factor *= passiveFactor(b, a, t, type, s);
  const sling = ['sling', 'artillery'].includes(D(a).cls);
  if (a.id === 'woods' && s === 'strike') factor *= 1.1;
  if (type === 'reach') {
    if (archer(a)) factor *= gridDist(a.pos, t.pos) === 1 ? 0.7 : openShot(b, a, t) ? 1.1 : 1;
    if (
      b.land?.safe.includes(t.pos) &&
      !piercing(s) &&
      !talent(a, 'clear') &&
      !talent(a, 'siege') &&
      !(a.id === 'woods' && s === 'strike')
    )
      factor *= sling ? 0.9 : 0.75;
  }
  if (!magic && type !== 'reach' && b.land?.type === 'forest' && b.land.safe.includes(t.pos)) factor *= 0.8;
  if (s === 'rush') factor *= 1 + 0.35 * rushSteps(b, a, t);
  if (matchup(a, t) > 0) factor *= 1.2;
  const banner = side(b, t).some(u => onField(u) && talent(u, 'banner') && gridDist(u.pos, t.pos) === 1);
  let raw =
    force * factor +
    Math.max(0, b.round - 10) * 3 -
    (piercing(s) ? 0 : magic ? res.ward : (res.def + (banner && !t.curse ? 2 : 0)) * (sling ? 0.6 : 1));
  if (!magic) raw *= 1 - res.phase / 100;
  if (!skipCover && !piercing(s) && !(magic && res.phase)) raw *= 1 - auraPower(b, t, 'guard') / 100;
  let mid = Math.max(1, Math.round(raw)),
    spread = Math.max(1, Math.round(mid * 0.15));
  return [Math.max(1, mid - spread), mid + spread];
}
function damageText(b, a, t, s = '') {
  let [low, high] = damageRange(b, a, t, s);
  return low === high ? String(low) : low + '–' + high;
}
function damageLabel(a, s) {
  return { basic: 'Физический урон', arc: 'Магический урон', reach: 'Дальний удар' }[damageClass(a, s)];
}
function statIcon(g, txt, num) {
  return '<div class="statBox">' + glyph(g, 24) + '<span>' + txt + '</span><b>' + num + '</b></div>';
}
function smallStat(key, value) {
  let title = {
    scope: 'Дальность',
    phase: 'Бестелесность',
    basic: 'Физ. атака',
    plate: 'Защита',
    arc: 'Сила магии',
    ward: 'Защита от магии',
    health: 'Здоровье',
    speed: 'Инициатива',
    reach: 'Дальняя атака'
  }[key];
  return (
    '<span data-stat="' +
    key +
    '" aria-label="' +
    title +
    ' ' +
    value +
    '">' +
    glyph(key, 16) +
    value +
    '</span>'
  );
}
function shortStats(d) {
  let u = fighter({ id: d.id, hp: d.hp }, 0),
    t = traits(u);
  let atk = arcane(d) ? 'arc' : d.ranged ? 'reach' : 'basic';
  return (
    '<div class="summaryStats">' +
    smallStat(atk, d.pow) +
    (t.phase ? smallStat('phase', t.phase + '%') : smallStat('plate', t.def)) +
    smallStat('ward', t.ward) +
    smallStat('speed', d.ini) +
    smallStat('scope', reachLabel(d)) +
    '</div>'
  );
}
function phasePanel(s) {
  if (!s.phase) return '';
  return (
    '<div class="phaseNote" data-stat="phase" aria-label="Бестелесность · ' +
    s.phase +
    '%">' +
    glyph('phase', 32) +
    '<div><b>Бестелесность · ' +
    s.phase +
    '%</b><small>Снижает урон от оружия и стрел. От заклинаний спасает только защита от магии.</small></div></div>'
  );
}
function statBlock(u, b = null) {
  let s = traits(u),
    guard = b && auraPower(b, u, 'guard'),
    buff = b && auraPower(b, u, 'empowered');
  let marks =
    (u.poison ? '<span>' + activeIcon('venom', 19) + ' Яд · −6 × ' + u.poison + '</span>' : '') +
    (u.curse ? '<span>' + activeIcon('curse', 19) + ' Проклятие · ' + u.curse + '</span>' : '') +
    (buff ? '<span>' + activeIcon('empower', 19) + ' Боевой дух · +' + buff + '%</span>' : '') +
    (u.bonusPower ? '<span>Ускорение · +' + u.bonusPower + '%</span>' : '') +
    (guard ? '<span>' + activeIcon('cover', 19) + ' Заслон · −' + guard + '%</span>' : '') +
    effectMarks(u);
  return (
    '<div class="statGrid">' +
    statIcon('health', 'Здоровье', u.hp + '/' + u.max) +
    statIcon('speed', 'Инициатива', u.ini) +
    statIcon('basic', 'Физ. атака', s.atk) +
    statIcon('plate', 'Защита', s.def) +
    statIcon('arc', 'Сила магии', s.spell) +
    statIcon('ward', 'Защита от магии', s.ward) +
    (s.ranged ? statIcon('reach', 'Дальняя атака', s.ranged) : '') +
    statIcon('scope', 'Дальность', reachLabel(D(u))) +
    '</div>' +
    (typeof hookList === 'function' ? '' : '<small>' + unitPassives(u.id).join(' · ') + '</small>') +
    (u.mastery ? '<small>' + specialties[talentById[u.mastery]][0] + '</small>' : '') +
    rangeInfo(u) +
    phasePanel(s) +
    (marks ? '<div class="effectRow">' + marks + '</div>' : '')
  );
}
function activeIcon(s, n) {
  return '<span class="activeEffect" data-ability="' + s + '">' + glyph(s, n) + '</span>';
}
function abilityText(key, cd = 0, u = null) {
  if (!key) return '';
  let title = key === 'basic' ? 'Удар' : skillName(key);
  let desc =
    key === 'basic'
      ? 'Атака по одной цели. Урон зависит от защиты и меняется при каждом ударе.'
      : abilities[key][1];
  return (
    '<div class="spellDesc">' +
    glyph(key, 36) +
    '<div><b class="gold">' +
    title +
    '</b>' +
    (u && key === u.skill ? ' ' + familyTag(u.id) : '') +
    (cd ? ' <b class="cooldown"> · ' + cd + '</b>' : '') +
    abilityLines(desc) +
    (u ? '<small>' + skillBonusText(u) + '</small>' : '') +
    '</div></div>'
  );
}
function profileCard(u, b = null, n = 74, showName = true) {
  let team = u.foe ? 'Противник' : 'Союзник';
  return (
    '<div class="unitProfile">' +
    avatar(u, n, 'portrait') +
    '<div><h2>' +
    (showName ? rankName(u) : D(u).lead ? D(u).name : team) +
    '</h2><small>' +
    (showName ? team + ' · ' : '') +
    (alive(u) ? damageLabel(u, '') : 'Погиб') +
    '</small>' +
    hpbar(u.hp, u.max, u.foe) +
    '</div></div>' +
    statBlock(u, b) +
    whatItDoes(u) +
    abilityText(u.skill, u.cd, u)
  );
}
function previewLine(b, a, t, s = '') {
  let range = impactText(b, a, t, s);
  return (
    '<div class="impact">' +
    glyph(damageClass(a, s), 23) +
    '<span>' +
    damageLabel(a, s) +
    (typeMul(a, t) !== 1 ? ' ×' + typeMul(a, t) : '') +
    '</span><b>≈ ' +
    range +
    '</b></div>'
  );
}
function dangerCells20(b, u) {
  if (u.reload) return [];
  let steps = routeCells(b, u, pace(u) - 1);
  return board19.filter(
    pos =>
      pos !== u.pos &&
      !b.land.solid.includes(pos) &&
      steps.some(({ p }) => p !== pos && canReach(b, u, { pos }, p))
  );
}
function dangerView20(b, u) {
  if (!u.foe) return '';
  if (u.reload) return '<p class="hint">Перезарядка · можно только двигаться</p>';
  let c = document.createElement('canvas');
  c.width = 460;
  c.height = 396;
  let g = c.getContext('2d'),
    danger = dangerCells20(b, u);
  g.fillStyle = '#101e29';
  g.fillRect(0, 0, 460, 396);
  for (let pos of board19) {
    let { x, y, w, h } = hexGeom(pos);
    x *= 460;
    y *= 430;
    w *= 222;
    h *= 209;
    let solid = b.land.solid.includes(pos),
      red = danger.includes(pos);
    g.beginPath();
    for (let [a, m] of [
      [-1, 0],
      [-0.5, -1],
      [0.5, -1],
      [1, 0],
      [0.5, 1],
      [-0.5, 1]
    ])
      g.lineTo(x + a * w, y + m * h);
    g.closePath();
    g.fillStyle = solid ? '#0c171b' : pos === u.pos ? '#bc7147' : red ? '#863a49' : '#263e4d';
    g.fill();
    g.lineWidth = 1.6;
    g.strokeStyle = red ? '#ce727b' : '#426072';
    g.stroke();
    if (solid) {
      g.fillStyle = '#65777f';
      g.fillRect(x - 9, y - 3, 18, 6);
    }
    let f = all(b).find(t => onField(t) && t.pos === pos);
    if (!f) continue;
    sprite(null, 0, f.id);
    g.drawImage(portraits[f.id], x - 26, y - 28, 52, 52);
    g.fillStyle = f.foe ? '#ff9383' : '#78e0f9';
    g.fillRect(x - 16, y + 22, 32, 4);
    if (f === u) {
      g.strokeStyle = '#ffdfb4';
      g.lineWidth = 3.5;
      g.stroke();
    }
  }
  return (
    '<div class="panel center"><b>Угроза за ход</b><br><img style="width:100%;max-width:230px;margin:6px auto;image-rendering:auto" alt="" src="' +
    c.toDataURL() +
    '"><small>Красным отмечены цели обычной атаки с учётом движения.</small></div>'
  );
}
