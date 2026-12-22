function fighter(u, k, foe = false, fort = false, bonus = 0) {
  let d = D(u),
    extra = foe ? bonus : fort ? 10 : 0,
    bonus20 = col => boost(u, col) - (foe ? boon20(col) : 0);
  return {
    id: u.id,
    mastery: u.mastery,
    k,
    foe,
    hp: u.hp + extra,
    max: (foe ? u.hp : maxhp(u)) + extra,
    wardBonus: bonus20(4),
    armor: d.def + bonus20(2) + (fort && !foe ? 3 : 0),
    atk: d.pow + bonus20(1) + (foe && S.hard && d.tier > 0 ? 1 : 0) + (foe ? Math.floor(bonus / 6) : 0),
    ini: d.ini + bonus20(3),
    skill: d.skill,
    cd: 0,
    poison: 0,
    curse: 0,
    guard: false
  };
}
function enemy(id, k, i, j = -1, special = false) {
  let d = jobs[id],
    bonus = special
      ? 0
      : i === 6
        ? S.hard
          ? 10
          : 4
        : j >= 0
          ? S.bots[j].level * 4
          : bases.includes(i)
            ? 1
            : 0;
  if (S.hard) bonus += 1;
  // A small capped health boost, plus one attack at the last milestone.
  bonus += 2 * enemyTraining();
  let gear = j >= 0 ? [k === 0 ? 5 : 1, ...(S.day >= 4 ? [4] : [])] : [];
  if (j >= 0) bonus += 4 + Math.min(18, Math.floor(S.day * 1.5));
  let u = fighter({ id, hp: d.hp, gear }, k, true, false, bonus);
  u.equipped = gear;
  let stored =
    j >= 0
      ? S.bots[j].ranks22?.[k]
      : j === -1 && !special && !roamAt(i) && !baronHere(i) && S.watch22?.[i]?.owner === S.owner[i]
        ? S.watch22[i].ranks[k]
        : null;
  if (stored?.id === id && stored.promoted) u.promoted = true;
  if (stored?.id === id && stored.hp != null) u.hp = Math.max(1, Math.min(u.max, stored.hp));
  return u;
}
function deploy(list, legacy = false) {
  let fighters = list.filter(u => !D(u).ranged);
  let size = legacy
    ? Math.min(4, Math.max(Math.min(2, list.length), list.length - 4))
    : Math.min(4, Math.max(Math.ceil(list.length / 2), fighters.length));
  let order = legacy ? list.slice() : fighters.concat(list.filter(u => D(u).ranged));
  for (let row = 0; row < 2; row++) {
    let members = row === 0 ? order.slice(0, size) : order.slice(size);
    let columns = [[], [2], [2, 3], [2, 1, 3], [2, 3, 1, 4]][members.length];
    members.forEach((unit, i) => {
      unit.front = row === 0;
      unit.col = columns[i];
      unit.shift = members.length % 2 === 1;
    });
  }
}

function encounterEnemies(ids, i, j, mode) {
  let isLord = j < 0 && ids.length === 8 && ids[0] === 'lord';
  let foes = ids.map((id, k) => {
    if (!isLord) return enemy(id, k, i, j, mode === 'roam' || (mode === 'fort' && j < 0));
    let gear = baronGear[k].slice(),
      f = fighter({ id, hp: jobs[id].hp, gear }, k, true, false, (k ? 8 : 28) + 2 * enemyTraining());
    f.equipped = gear;
    return f;
  });
  return { isLord, foes };
}
function forge(list, ids, i, j, mode) {
  let front = u => (D(u).ranged ? 3 : D(u).pic === 'hero' ? 2 : 1);
  let team = list.map((u, k) => fighter(u, k, false, mode === 'fort')).sort((a, b) => front(a) - front(b));
  const { isLord, foes } = encounterEnemies(ids, i, j, mode);
  if (list === S.army && mode !== 'fort') deployParty(team);
  else if (mode === 'fort' && list.some(u => Number.isInteger(u.fortPlace))) stationOrder(list, team);
  else deploy(team);
  deploy(foes);
  let b = {
    i,
    j,
    mode,
    team,
    foes,
    isLord,
    round: 0,
    turn: 0,
    started: false,
    applied: false,
    log: [],
    queue: []
  };
  positionField(b);
  b.stream = 1 + rnd(4294967294);
  b.rate = stakes(b);
  roll(b);
  return b;
}
function roll(b) {
  b.round++;
  b.turn = 0;
  b.applied = false;
  let q = [];
  for (let [n, u] of b.team.concat(b.foes).entries())
    if (onField(u)) {
      u.spent = 0;
      u.run = 0;
      u.roll = u.ini - (u.chill || 0) + 1 + Math.floor(combatRoll(b) * 6);
      u.chill = 0;
      u.tie = combatRoll(b);
      if (u.reload) u.reload--;
      if (u.cd) u.cd--;
      q.push([n, u]);
    }
  b.queue = q.sort((a, c) => c[1].roll - a[1].roll || c[1].tie - a[1].tie).map(p => p[0]);
  mark22(b);
}
