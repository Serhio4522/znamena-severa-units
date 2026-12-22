function fortBattle(i, j, ids) {
  let group = S.forts[i],
    force = group.slice();
  if (force.length < capacity) force.push(unit(S.role === 2 ? 'wisp' : 'militia'));
  let b = forge(force, ids, i, j, 'fort'),
    ok = simulate(b);
  if (!ok && j >= 0) saveMarch22(j, b.foes);
  let { names } = losses(group, b, i, ok);
  bury(i, b);
  S.news.push(
    home(i) +
      ' · ' +
      (ok ? 'защитники отбились' : 'гарнизон разбит') +
      (names.length ? '. Погибли — ' + names.join(', ') : '')
  );
  if (ok) dropBot(j);
  return ok;
}
function moveEnemy(j, i) {
  let b = S.bots[j];
  b.prev = b.pos;
  b.pos = i;
  seize(i, j);
}
function invade(j, i, ids) {
  if (nowAt(i) && S.attack !== -1) return;
  if (keeps.includes(i) && S.held[i] && (!nowAt(i) || S.forts[i].length)) {
    if (fortBattle(i, j, ids)) return;
  }
  if (nowAt(i)) {
    S.attack = j;
    if (j === -2) S.raidForce = ids;
    S.news.push((j === -2 ? 'Барон' : lords[j].name) + ' атакует ваш отряд!');
    return;
  }
  if (j === -2) seize(i, -1);
  else {
    moveEnemy(j, i);
    if (visible(i)) S.news.push(lords[j].name + ' занимает «' + home(i) + '».');
  }
}

// Mutable marching armies are saved independently of the ephemeral battle copies.
// Before the first move keep old campaigns and their pending battle rosters intact.
function enemyParty(j, i) {
  let b = S.bots[j];
  if (!b.ranks22) return initialRanks22(j, i);
  return b.ranks22
    .map(t => t.id)
    .concat(b.recruits)
    .slice(0, capacity);
}
function march22(j) {
  let b = S.bots[j],
    ids = enemyParty(j, b.pos);
  b.ranks22 = ids.map((id, k) => (b.ranks22?.[k]?.id === id ? b.ranks22[k] : { id, hp: null }));
  b.size = ids.length;
  b.recruits = [];
  return b.ranks22;
}
function survivors22(list) {
  return list
    .filter(f => f.hp > 0)
    .sort((a, b) => a.k - b.k)
    .map(f => ({ id: f.id, hp: f.hp, promoted: f.promoted }));
}
function saveMarch22(j, list) {
  let b = S.bots[j],
    captain = list.find(f => f.k === 0);
  if (!captain || b.out) return;
  // A commander put out of action by another computer army escapes badly wounded.
  let ranks = survivors22(list.filter(f => f.k !== 0));
  ranks.unshift({ id: captain.id, hp: Math.max(1, captain.hp) });
  b.ranks22 = ranks;
  b.size = ranks.length;
  b.recruits = [];
  b.fought22 = S.day;
}
function payArmy22(j) {
  let b = S.bots[j],
    ranks = march22(j);
  if (b.fought22 === S.day) return;
  let homeGuard = keeps.includes(b.pos) && S.owner[b.pos] === j;
  // Pay for care before buying one replacement. No free dawn healing or castle healing of undead.
  for (let [k, u] of ranks.entries()) {
    if (u.hp == null || (homeGuard && undead(D(u)))) continue;
    let missing = enemy(u.id, k, b.pos, j).max - u.hp;
    let restored = Math.min(missing, homeGuard ? 32 : 18, 2 * b.gold);
    if (restored > 0) {
      u.hp += restored;
      b.gold -= Math.ceil(restored / 2);
    }
  }
  let limit = Math.min(capacity, 4 + Math.max(0, Math.floor((S.day - 2) / 2)));
  for (let buy = 0; buy < rules().botBuys && ranks.length < limit; buy++) {
    let types = factionGuards[j].slice();
    types.splice(2, 3);
    let slot = S.day >= 6 ? 3 : S.day >= 3 ? 2 : 0;
    let id = types[slot];
    if (ranks.some(x => x.id === id)) id = types[(b.size + S.day) % Math.min(4, slot + 2)];
    let bill = types.indexOf(id) >= 2 ? 75 : 55;
    // A second purchase only when the treasury covers both.
    if (b.gold < bill * (buy ? 2 : 1)) break;
    b.gold -= bill;
    ranks.push({ id, hp: null });
    b.size = ranks.length;
  }
  trainRival(b, ranks);
  let lv = rules();
  if (S.day >= lv.botMinLevelDay && b.level < 1) b.level = 1;
  if (b.size >= 4 && b.gold >= lv.botLevelPrice && b.level < 3) {
    b.gold -= lv.botLevelPrice;
    b.level++;
  }
}
function clashList22() {
  if (!S.clashes22?.length) return '';
  return (
    '<h3>Последние столкновения</h3>' +
    S.clashes22
      .map(({ day, i, j, k, win, lost, fallen }) => {
        let a = lords[j].name,
          z = k >= 0 ? lords[k].name : 'Местная стража';
        return (
          '<div class="panel"><small>День ' +
          day +
          ' · ' +
          (S.chart[i] ? home(i) : 'Вне поля зрения') +
          '</small><b>' +
          a +
          ' ⚔ ' +
          z +
          '</b><p>Потери · ' +
          lost +
          ' / ' +
          fallen +
          '</p><small>Победитель · ' +
          (win ? a : z) +
          '</small></div>'
        );
      })
      .join('')
  );
}
function clash22(j, i, k) {
  let leader = S.bots[j],
    rival = k >= 0 ? S.bots[k] : null;
  if (
    i >= 31 ||
    i === 6 ||
    S.held[i] ||
    roamAt(i) ||
    baronHere(i) ||
    broken20(i) ||
    k === j ||
    (S.attack === k && k >= 0)
  )
    return false;
  let ids = rival ? march22(k).map(t => t.id) : roster(i, -1);
  if (!ids.length) return true;
  let team = march22(j).map((u, n) => ({ ...enemy(u.id, n, i, j), foe: false })),
    foes = ids.map((id, n) => enemy(id, n, i, k));
  deploy(team);
  deploy(foes);
  let b = {
    i,
    j: k,
    mode: 'fort',
    team,
    foes,
    isLord: false,
    round: 0,
    turn: 0,
    started: false,
    applied: false,
    log: [],
    queue: [],
    stream: 1 + rnd(4294967294)
  };
  positionField(b);
  roll(b);
  // Use the ordinary initiative, targeting, abilities, damage and terrain rules.
  // Leaders break contact before their entire column is wiped out.
  let rout = group => group[0].hp <= group[0].max * 0.13 || group.filter(onField).length * 3 <= group.length;
  let n = 0;
  while (n++ < 400 && !prepare(b) && !rout(team) && (!rival || !rout(foes))) {
    resolve(b, ...choose(b));
    completeTurn(b);
  }
  let won = !rout(team) && (rival ? rout(foes) : !foes.some(onField));
  saveMarch22(j, team);
  if (rival) saveMarch22(k, foes);
  else if (!won) (S.watch22 ??= {})[i] = { owner: S.owner[i], ranks: survivors22(foes) };
  let lost = team.length - leader.size,
    fallen = foes.length - (rival ? rival.size : foes.filter(alive).length);
  (S.clashes22 ??= []).unshift({ day: S.day, i, j, k, win: won, lost, fallen });
  S.clashes22.length = Math.min(6, S.clashes22.length);
  if (lost + fallen > 0) bury(i, b);
  if (won && rival) {
    let safe = n =>
      n !== i &&
      n < 31 &&
      n !== 6 &&
      n !== S.pos &&
      n !== S.road?.b &&
      !baronHere(n) &&
      !roamAt(n) &&
      !broken20(n) &&
      atBot(n) < 0 &&
      S.owner[n] === k;
    let refuge = [bases[k], ...near[i], ...sites.map((_, n) => n)].find(safe);
    // A cornered defender can retreat through the vacated attacking position.
    moveEnemy(k, refuge ?? leader.pos);
  }
  return won;
}
function botMove(j) {
  let b = S.bots[j];
  if (b.out) return;
  b.gold += sites.reduce((v, s, i) => v + (S.owner[i] === j ? s[3] : 0), 0);
  if (b.pos < 0) {
    let base = bases[j];
    if (S.day >= b.back && !S.held[base] && atBot(base) < 0 && !baronHere(base)) {
      moveEnemy(j, base);
      if (visible(base)) S.news.push(lords[j].name + ' снова в строю.');
    }
    return;
  }
  if (b.fought22 === S.day || S.attack === j) return;
  payArmy22(j);
  if (b.ranks22.length < 2 && b.gold < 55 && S.owner.some(n => n === j)) return;
  let origin = b.pos;
  botStep(j, b);
  if (
    b.role === 3 &&
    S.day % 3 === 0 &&
    b.pos >= 0 &&
    b.pos !== origin &&
    S.attack !== j &&
    b.fought22 !== S.day &&
    !keeps.includes(b.pos)
  )
    botStep(j, b, true);
}
function botStep(j, b, bonus = false) {
  let here = b.pos;
  function allowed(i) {
    if (i >= 31 || i === 6 || broken20(i) || baronHere(i) || roamAt(i)) return false;
    if (S.day <= 2 && (S.held[i] || i === S.pos || S.road?.b === i)) return false;
    if (i === S.pos && S.attack !== -1) return false;
    let k = atBot(i);
    if (k >= 0 && (S.attack === k || S.bots[k].fought22 === S.day || S.day < 3)) return false;
    return (
      !keeps.includes(i) ||
      (S.held[i] && S.day - S.taken[i] >= 3 && (i !== 0 || S.day >= 6)) ||
      bases[j] === i ||
      (k >= 0 && S.day >= 5)
    );
  }
  let opts = near[here].filter(allowed).filter(i => !bonus || i !== b.prev);
  if (!opts.length) return;
  let score = i => {
    let d = shortest(i, S.pos, k => k !== 6).length - 1;
    let v = (b.prev === i ? -12 : 0) + (S.owner[i] === j ? -16 : 6) + (S.held[i] ? 16 : 0);
    if (S.held[i] && keeps.includes(i)) return 600 - S.forts[i].length * 20;
    if (nowAt(i)) return 500;
    let k = atBot(i);
    if (k >= 0) v += (S.day < 8 ? 82 : 36) + (b.size - S.bots[k].size) * 10;
    else if (S.owner[i] >= 0 && S.owner[i] !== j) v += 24;
    if (j === 0) v += sites[i][3] * (S.owner[i] === j ? 0 : 1.55) - d * 4;
    if (j === 1) v -= d * 28;
    if (j === 2) v += (crossings.includes(i) && S.owner[i] !== j ? 18 : 0) + (S.held[i] ? 22 : 0) - d * 9;
    return v + ((S.day * 13 + i * 19 + j) % 7);
  };
  let dest = opts.sort((a, b) => score(b) - score(a))[0],
    k = atBot(dest);
  if (!S.held[dest] && S.owner[dest] !== j && !clash22(j, dest, k)) return;
  invade(j, dest, roster(dest, j));
}
