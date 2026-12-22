function pauseKey() {
  return '<button class="guideKey pauseKey" aria-label="Пауза" onclick="pauseGame()"><svg viewBox="0 0 8 8" width="22" height="22" shape-rendering="crispEdges" aria-hidden="true"><path fill="currentColor" d="M1 1h2v6h-2zM5 1h2v6h-2z"/></svg></button>';
}
// ---------- unit card ----------
const roleGroups = ['рыцарей', 'святых', 'духов', 'егерей'];
function hookList(fn, id) {
  if (typeof fn !== 'function') return null;
  try {
    const v = fn(id);
    if (!v) return null;
    return Array.isArray(v) ? v : [v];
  } catch (e) {
    return null;
  }
}
function hookText(x) {
  if (typeof x === 'string') return x;
  if (x && typeof x === 'object')
    return (x.name ? '<b>' + x.name + '</b> · ' : '') + (x.text || x.desc || x.label || '');
  return '';
}
function doesLine(g, text) {
  return '<li>' + glyph(g, 20) + '<span>' + text + '</span></li>';
}
function whatItDoes(u) {
  const d = D(u),
    lines = [],
    t = traits(u);
  if (arcane(d))
    lines.push(
      doesLine('arc', 'Колдует · дальность ' + reachLabel(d)),
      doesLine('ward', 'Броня не спасает. Помогает защита от магии.')
    );
  else if (d.ranged)
    lines.push(
      doesLine('reach', 'Стреляет · дальность ' + reachLabel(d)),
      doesLine('scope', 'Чистая линия даёт +10%. В упор урон ниже.')
    );
  else lines.push(doesLine('basic', 'Бьёт в ближнем бою.'));
  lines.push(doesLine('move', pace(u) === 3 ? 'Всадник · 3 очка хода.' : 'Пеший · 2 очка хода.'));
  if (t.phase) lines.push(doesLine('phase', 'Бестелесный · оружие слабее на ' + t.phase + '%'));
  if (undead(d)) lines.push(doesLine('venom', 'Нежить · яд не действует.'));
  const passives = hookList(
    window.unitPassives || (typeof unitPassives === 'function' ? unitPassives : null),
    d.id
  );
  if (passives) for (const p of passives) lines.push(doesLine('plate', hookText(p)));
  const ext = hookList(
    window.unitMatchups || (typeof unitMatchups === 'function' ? unitMatchups : null),
    d.id
  );
  if (ext && ext.length === 1 && ext[0] && typeof ext[0] === 'object' && (ext[0].strong || ext[0].weak)) {
    const m = ext[0];
    if (m.strong && m.strong.length)
      lines.push(doesLine('basic', 'Силён против: ' + [].concat(m.strong).join(', ')));
    if (m.weak && m.weak.length)
      lines.push(doesLine('plate', 'Слаб против: ' + [].concat(m.weak).join(', ')));
  } else if (ext) for (const x of ext) lines.push(doesLine('basic', hookText(x)));
  else if (d.role !== undefined && d.role !== 2) {
    const strong = [0, 1, 2, 3].filter(y => edge(d.role, y) > 0),
      weak = [0, 1, 2, 3].filter(y => edge(d.role, y) < 0);
    if (strong.length)
      lines.push(doesLine('basic', '+20% урона по отрядам ' + strong.map(y => roleGroups[y]).join(', ')));
    if (weak.length)
      lines.push(
        doesLine('plate', 'Получает +20% урона от отрядов ' + weak.map(y => roleGroups[y]).join(', '))
      );
  }
  return '<section class="doesBox"><h3>Что делает</h3><ul>' + lines.join('') + '</ul></section>';
}
// Splits a description into short lines. Each sentence has its own entry in word-pairs.json.
function abilityLines(desc) {
  const parts = String(desc)
    .split(/(?<=\.)\s+/)
    .filter(Boolean);
  return '<ul class="abilityLines">' + parts.map(p => '<li>' + p + '</li>').join('') + '</ul>';
}
