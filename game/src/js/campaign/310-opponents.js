// Use the very same roster, gear and surviving HP as the encounter.
function opponentsPanel(i, j = atBot(i)) {
  const ids = roster(i, j);
  if (!ids.length) return '';
  const mode = S.attack !== -1 && S.pos === i ? 'defend' : roamAt(i) ? 'roam' : 'march';
  const { foes } = encounterEnemies(ids, i, j, mode);
  const rows = foes.map(u => {
    const id = u.id;
    return (
      '<div class="enemyRank">' +
      avatar(u, 40) +
      '<div><b>' +
      jobs[id].name +
      '</b><small>' +
      u.hp +
      ' ОЗ · ' +
      u.atk +
      ' ⚔</small></div></div>'
    );
  });
  return (
    '<section class="panel"><h3>Противник · ' +
    ids.length +
    '</h3><div class="enemyRanks">' +
    rows.join('') +
    '</div></section>'
  );
}
