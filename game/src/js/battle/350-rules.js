const power = u => (u.curse ? Math.ceil(u.atk / 2) : u.atk);
const armor = u => (u.curse ? 0 : u.armor);
const immune = u => undead(D(u));
function record(b, s) {
  b.log.push(s);
  if (b.log.length > 30) b.log.shift();
}
function prepare(b, ticks = null) {
  for (let loop = 0; loop < 30 && !result(b); loop++) {
    if (b.turn === b.queue.length) roll(b);
    let a = actor(b);
    if (!onField(a)) {
      b.turn++;
      b.applied = false;
      continue;
    }
    if (!b.applied) {
      if (b.bonusAction) {
        a.run = 0;
        a.spent = 0;
        a.bonusPower = b.bonusAction.boost;
        b.applied = true;
        break;
      }
      a.guard = false;
      a.empowered = false;
      a.run = 0;
      if (a.swapped !== b.round) a.spent = 0;
      turnStartEffects(b, a);
      if (a.stunned) {
        a.spent = pace(a);
        a.stunned = false;
      }
      if (a.burning) {
        const n = status(a, 'invuln') ? 0 : Math.min(a.hp, 5);
        a.hp -= n;
        a.hurt = (a.hurt || 0) + n;
        ticks?.push([a, -n]);
        a.burning = false;
      }
      const regen = (D(a).cls === 'undead' ? 1 : 0) + (talent(a, 'mend') ? 4 : 0);
      if (regen && alive(a) && b.round <= 10 && a.hp < a.max) {
        let n = Math.min(a.max - a.hp, regen);
        a.hp += n;
        ticks?.push([a, n]);
      }
      if (a.frost22) {
        a.spent++;
        a.frost22 = 0;
      }
      if (a.poison) {
        a.poison--;
        let tick = status(a, 'invuln') ? 0 : Math.min(a.hp, 6);
        a.hp -= tick;
        if (ticks) ticks.push([a, -tick]);
        a.hurt = (a.hurt || 0) + tick;
        let poisoner = all(b)[a.venomFrom];
        if (poisoner) poisoner.dealt = (poisoner.dealt || 0) + tick;
        record(b, rankName(a) + ' · яд −6' + (!a.hp ? ' · погиб' : ''));
      }
      b.applied = true;
      if (!a.hp) {
        b.turn++;
        b.applied = false;
        continue;
      }
      if (!stepsLeft(a) && a.curse) a.curse--;
    }
    if (!stepsLeft(a)) {
      completeTurn(b);
      continue;
    }
    break;
  }
  return result(b);
}
function exchangeOptions(b, a) {
  if (!a || !onField(a) || actor(b) !== a || !stepsLeft(a)) return [];
  let ids = all(b),
    roads = routeCells(b, a, stepsLeft(a) - 1);
  let choices = [];
  for (let u of side(b, a)) {
    if (u === a || !onField(u) || !stepsLeft(u) || u.spent || u.swapped === b.round) continue;
    let index = ids.indexOf(u);
    if (b.queue.indexOf(index, b.turn + 1) < 0) continue;
    let m = roads.find(m => m.n < stepsLeft(u) && gridDist(m.p, u.pos) === 1);
    if (m) choices.push({ partner: index, p: u.pos, n: m.n + 1, path: m.path.concat(u.pos), run: 0 });
  }
  return choices;
}
function swapUnits(b, a, m) {
  let ids = all(b),
    v = ids[m.partner],
    cost = m.n,
    x = a.pos,
    y = v.pos;
  for (let f of [a, v]) {
    f.run = 0;
    f.spent = (f.spent || 0) + cost;
    f.swapped = b.round;
  }
  a.pos = y;
  v.pos = x;
  let summary = 'Обмен · ' + rankName(a) + ' ⇄ ' + rankName(v) + ' · −' + cost;
  if (!b.exchanges) b.exchanges = [];
  b.exchanges.push({
    round: b.round,
    actor: ids.indexOf(a),
    partner: m.partner,
    from: x,
    to: y,
    cost,
    summary
  });
  record(b, summary);
  return summary;
}
function swapWithFighter(n) {
  if (!ready() || skill) return;
  let b = B,
    a = actor(b),
    m = exchangeOptions(b, a).find(o => o.partner === n);
  if (!m) {
    if (all(b)[n] !== a) toast('Обмен недоступен');
    return;
  }
  let summary = swapUnits(b, a, m);
  b.manual = true;
  if (!stepsLeft(a) && a.curse) a.curse--;
  save();
  renderBattle();
  $('note').textContent = localize(localize(summary));

  let ends = !stepsLeft(a);
  animateCombat(a, m.path[0], [], !ends, m.path, false, all(b)[n]);
  if (ends) {
    locked = true;
    clearTimeout(timer);
    timer = setTimeout(() => {
      if (B === b) {
        completeTurn(b);
        advance();
      }
    }, 380);
  }
}
function swapJournal(b) {
  let entries = b.exchanges || [];
  if (!entries.length) return '';
  return (
    '<div class="panel journal"><b>Обмены за бой</b>' +
    entries
      .slice()
      .reverse()
      .map(e => '<small>Раунд ' + e.round + ' · ' + e.summary + '</small>')
      .join('') +
    '</div>'
  );
}
// If the front line is stuck, let a melee fighter relieve an unplayed shooter.
function swapForStrike(b, a, targets) {
  if (reachOf(D(a)) !== 1 || stepsLeft(a) < 2) return null;
  let best = -Infinity,
    plan = null;
  for (let m of exchangeOptions(b, a)) {
    let ally = all(b)[m.partner];
    if (m.n >= stepsLeft(a) || m.n >= stepsLeft(ally) || reachOf(D(ally)) === 1) continue;
    let x = { ...a, pos: m.p, run: 0 };
    for (let t of targets) {
      if (!canReach(b, x, t)) continue;
      let [lo, hi] = damageRange(b, x, t);
      let score = (lo + hi) * 0.5 + (lo >= t.hp ? 60 : 0) - m.n * 5;
      if (score > best) {
        plan = [t, false, m];
        best = score;
      }
    }
  }
  return plan;
}
function actionArea(a, moves, swaps, opts, paths = moves) {
  // An occupied target is a destination only, never a shortcut to another hex.
  let points = stepsLeft(a);
  let approach = [a.pos, ...paths.filter(m => !isGate(m.p) && m.n < points).map(m => m.p)];
  let near = opts.filter(u => points > 0 && approach.some(p => gridDist(p, u.pos) === 1));
  return Array.from(
    new Set([
      a.pos,
      ...moves.filter(m => !isGate(m.p)).map(m => m.p),
      ...swaps.map(m => m.p),
      ...near.map(u => u.pos)
    ])
  );
}

function choose(b) {
  let a = actor(b),
    s = a.skill,
    can = !!s && !a.cd,
    friends = side(b, a).filter(onField),
    targets = foesOf(b, a);
  let ranged = D(a).ranged,
    moves = routeCells(b, a, Math.max(0, stepsLeft(a) - 1));
  if (a.reload || stepsLeft(a) < 1) return [null, false, null];
  if (due22(b, a)) return [null, true, null];
  if (isBoss22(a)) can = false;
  if (s === 'heal' || s === 'purge' || s === 'rebirth')
    can =
      can &&
      friends.some(
        u =>
          inRange(a, u) && (u.max - u.hp >= 10 || u.poison || ((s === 'purge' || s === 'rebirth') && u.curse))
      );
  if (allySkill(s)) {
    const pick = can ? allyPick(b, a, s, targets) : null;
    if (pick) return [pick, true, null];
    can = false;
  }
  if (can && selfSkill(s)) can = selfWorth(b, a, s, friends, targets);
  if (s === 'empower') can = can && friends.length > 1 && !friends.some(u => u.empowered);
  if (s === 'cover') can = can && friends.length > 1 && !friends.some(v => v.guard);
  if (s === 'volley') can = can && targets.length > 1;
  let support = can && supportSkill(s);
  let best = -Infinity,
    plan = null;
  for (let m of moves) {
    let x = m.n ? { ...a } : a;
    if (m.n) relocate(x, m);
    let cost = m.n * 1.6;
    if (b.land?.safe.includes(m.p) && targets.some(t => D(t).ranged && !arcane(D(t)))) cost -= 3;
    if (archer(a) && b.land?.high.includes(m.p)) cost -= 2.2;
    if (ranged && m.n && support) continue;
    if (ranged && m.n) cost += targets.filter(t => gridDist(m.p, t.pos) === 1).length * 4;
    if (support) {
      let score = -cost + (ranged ? 0 : -Math.min(...targets.map(t => gridDist(m.p, t.pos))) * 3);
      if (score > best) {
        best = score;
        plan = [null, true, m.n ? m : null];
      }
      continue;
    }
    const inVolley = can && s === 'volley' ? targets.filter(t => canReach(b, a, t, m.p)) : null;
    for (let v of inVolley || targets) {
      if (!inVolley && !canReach(b, a, v, m.p)) continue;
      let use =
        can &&
        (!inVolley || inVolley.length > 1) &&
        !(poisonSkill(s) && immune(v)) &&
        (s !== 'rush' || rushSteps(b, x, v) > 0);
      let [lo, hi] = damageRange(b, x, v, use ? s : '');
      let score =
        (v.hp <= lo ? 70 : v.hp <= hi ? 25 : 0) +
        v.atk * 0.45 -
        v.hp * 0.24 +
        Math.min(v.hp, (lo + hi) / 2) * 0.85 -
        cost;
      if (use && s === 'rush') score += 4;
      if (use && s === 'volley') score += inVolley.length * 12;
      if (use) score += variantScore(s, v, friends);
      if (score > best) {
        best = score;
        plan = [v, use, m.n ? m : null];
      }
    }
  }
  if (plan) return plan;
  let relief = swapForStrike(b, a, targets);
  if (relief) return relief;
  // Follow the shortest unoccupied route to an adjacent tile.
  let reachable = routeCells(b, a, 24),
    finish = reachable.find(m => targets.some(t => canReach(b, a, t, m.p)));
  // Stop on the farthest free hex of that route; allies on it are walked through.
  for (let k = finish ? Math.min(finish.n, stepsLeft(a)) : 0; k > 0; k--) {
    let stop = reachable.find(m => m.p === finish.path[k]);
    if (stop) return [null, false, stop];
  }
  return [null, false, null];
}
function resolve(b, v, special, move = null) {
  let a = actor(b),
    s = special && a.cd === 0 ? a.skill : '',
    friends = side(b, a).filter(onField),
    events = [];
  let old = a.pos,
    path = [old],
    partner = null;
  if (move && move.partner != null) {
    let swap = exchangeOptions(b, a).find(m => m.partner === move.partner);
    if (swap) {
      partner = all(b)[swap.partner];
      swapUnits(b, a, swap);
      path = swap.path;
    }
  } else if (move) {
    let legal = routeCells(b, a).find(m => m.p === move.p);
    if (legal && legal.n) {
      relocate(a, legal);
      path = legal.path;
    }
  }
  if (s === 'rush' && rushSteps(b, a, v) > 0) {
    let p = ahead19(v.pos, -advanceDir(a)),
      n = Math.abs(row19(p) - row19(a.pos));
    if (n) {
      for (let j = 1; j <= n; j++) path.push(ahead19(a.pos, advanceDir(a), j));
      relocate(a, { p, n, run: (a.run || 0) + n });
    }
  }
  if (due22(b, a)) {
    s = a.skill;
    return blast22(b, a, path, events, hit);
  }
  let enemies = enemiesOf(b, a, !!s);
  if (
    !stepsLeft(a) ||
    a.reload ||
    (allySkill(s) && !allyTargets(b, a, s).includes(v)) ||
    (!supportSkill(s) && !enemies.includes(v))
  ) {
    let title = rankName(a) + ' · ' + (a.pos === old ? 'Пропуск хода' : 'Манёвр');
    record(b, title);
    if (a.curse) a.curse--;
    return { a, events, title, path };
  }
  function heal(t, h) {
    if (!onField(t)) return;
    let m = Math.min(t.max - t.hp, Math.max(0, h - Math.max(0, b.round - 10) * 5));
    t.hp += m;
    if (m > 0) {
      events.push([t, m]);
      a.healed = (a.healed || 0) + m;
    }
  }
  function hit(t, part = 1) {
    let [lo, hi] = damageRange(b, a, t, s);
    let roll = hi > lo ? combatRoll(b) : 0;
    let n = Math.min(t.hp, Math.round(part * (lo + Math.floor(roll * (hi - lo + 1)))));
    if (warded(t) && !status(a, 'disarm')) spendWard(t);
    let shield = side(b, t).find(f => onField(f) && f.guard);
    if (shield) {
      let [low, high] = damageRange(b, a, t, s, true);
      let without = Math.min(t.hp, low + Math.floor(roll * (high - low + 1)));
      if (without > n) shield.blocked = (shield.blocked || 0) + without - n;
    }
    if (n > 0) {
      a.dealt = (a.dealt || 0) + n;
      t.hurt = (t.hurt || 0) + n;
    }
    t.hp -= n;
    events.push([t, n ? -n : 0]);
    passiveHit(b, a, t, n, events, heal);
    return n;
  }
  if (['gunner', 'mortar', 'culverin'].includes(a.id)) a.reload = 2;
  if (s) a.cd = skillCooldown(s);
  if (variantAction(b, a, v, s, { hit, heal, events, friends })) {
  } else if (s === 'haste') {
    v.hasteRound = b.round;
    if (D(a).lead && D(a).role === 1) {
      v.poison = 0;
      v.curse = 0;
    }
    bonusAction(b, v, 10 + 5 * skillRank(a));
    events.push([v, 0]);
  } else if (s === 'empower') {
    a.empowered = true;
    friends.forEach(t => events.push([t, 0]));
  } else if (s === 'cover') {
    a.guard = true;
    if (a.id === 'hero') heal(a, 10);
    for (const t of friends) if (!events.some(([u]) => t === u)) events.push([t, 0]);
  } else if (s === 'heal' || s === 'purge' || s === 'rebirth')
    friends
      .filter(t => inRange(a, t))
      .forEach(t => {
        heal(
          t,
          s === 'rebirth'
            ? 26
            : 3 * skillRank(a) +
                (s === 'purge' ? 30 + Math.round(t.max * 0.1) : 24 + Math.round(t.max * 0.08))
        );
        if (t.poison) a.cleansed = (a.cleansed || 0) + 1;
        t.poison = 0;
        if ((s === 'purge' || s === 'rebirth') && t.curse) {
          a.cleansed = (a.cleansed || 0) + 1;
          t.curse = 0;
        }
      });
  else if (s === 'volley') enemies.forEach(t => hit(t));
  else {
    let dmg = hit(v);
    if (dmg && s === 'venom' && !immune(v)) {
      v.poison = 3;
      v.venomFrom = all(b).indexOf(a);
    }
    if (dmg && s === 'curse') {
      v.curse = 2;
      if (D(a).lead && D(a).role === 1 && !immune(v)) {
        v.poison = Math.max(v.poison, 1);
        v.venomFrom = all(b).indexOf(a);
      }
    }
    if (s === 'drain') heal(a, dmg);
  }
  if (!supportSkill(s)) braceReply(b, a, events);
  let capture = !!(
    v &&
    v.foe !== a.foe &&
    !alive(v) &&
    alive(a) &&
    reachOf(D(a)) === 1 &&
    s !== 'volley' &&
    gridDist(a.pos, v.pos) === 1
  );
  if (capture) a.pos = v.pos;
  a.spent = pace(a);
  if (
    a.skill === 'rampage' &&
    a.rageRound !== b.round &&
    !result(b) &&
    events.some(([t, n]) => n < 0 && !alive(t) && t.foe !== a.foe)
  ) {
    a.rageRound = b.round;
    bonusAction(b, a, 0);
  }
  let title =
    (a.foe ? 'Враг · ' : '') +
    rankName(a) +
    ' · ' +
    (!supportSkill(s) && events.length === 1 && events[0][1] === 0 ? 'Иммунитет' : s ? skillName(s) : 'удар');
  record(
    b,
    title + ' ' + events.map(([u, n]) => rankName(u) + ' ' + sign(n) + (u.hp === 0 ? ' †' : '')).join(', ')
  );
  if (a.curse) a.curse--;
  return { a, events, title, path, capture, partner, sfx: variantLook[s] || s };
}
function completeTurn(b) {
  if (b.bonusAction) {
    const u = actor(b);
    u.bonusPower = 0;
    u.spent = b.bonusAction.spent;
    delete b.bonusAction;
  }
  b.turn++;
  if (b.nextBonus) {
    b.bonusAction = { ...b.nextBonus, spent: actor(b).spent || 0 };
    delete b.nextBonus;
  }
  b.applied = false;
}
function simulate(b) {
  let n = 0;
  while (!prepare(b) && n++ < 400) {
    resolve(b, ...choose(b));
    completeTurn(b);
  }
  return result(b) === 1;
}
function fight(i, j = atBot(i), mode = 'march') {
  let ids = roster(i, j);
  if (!ids.length) return;
  B = forge(S.army, ids, i, j, mode);
  skill = false;
  auto = false;
  locked = false;
  showBattle();
}
function showBattle() {
  syncSoundscape();
  if (!B.started && typeof Juice === 'undefined') sfx('battle_start_horn');
  if (B.team.some(u => u.front == null)) deploy(B.team, true);
  if (B.foes.some(u => u.front == null)) deploy(B.foes, true);
  positionField(B);
  readyForecast(B);
  $('battle').hidden = false;
  drawField();
  let fresh = !B.started;
  B.started = true;
  $('toast').hidden = true;
  advance();
  if (fresh) juiceIntro21();
}
function advance() {
  let ticks = [],
    outcome = prepare(B, ticks);
  if (ticks.length) {
    let b = B,
      a = ticks[0][0];
    locked = true;
    let dur = animateCombat(a, a.pos, ticks, false, [a.pos], false, null, 'poison');
    timer = setTimeout(() => {
      if (B === b) advance();
    }, dur + 20);
    return;
  }
  if (outcome) return battleOutcome(B, outcome === 1);
  locked = false;
  skill = false;
  save();
  renderBattle();
  let request = pendingCard;
  pendingCard = null;
  if (request && request.battle === B) {
    info(request.idx);
    return;
  }
  schedule();
}
function schedule() {
  clearTimeout(timer);
  if (!B || !B.started || locked || !overlay.hidden || (!auto && !actor().foe) || (gesture && gesture.freeze))
    return;
  timer = setTimeout(
    () => {
      if (B && !locked && overlay.hidden) play(...choose(B));
    },
    auto ? 150 : 530
  );
}
Object.assign(sigils, {
  phase: [
    '#29315a',
    '#927adc',
    '#cbfaff',
    '....yyyy/...ywwwwy/..ywwwwwwy/.ywwccwwccy/.ywwccwwccy/.ywwwwwwwwy/.ywwyyyywwy/.ywwyyywwwy/.ywyycyywwy/.yyycccyywy/.yy.cc..yyy/.y.......yy'
  ],
  health: [
    '#6d2039',
    '#df4261',
    '#ff8994',
    '..yyy..yyy./.ywwyyyyyyyc/ywwyycccyyyc/ywyycccccyyc/yyyycccccyyc/yyccccccccyc/.yccccccccy/..yccccccy/...yccccy/....yccy/.....yy'
  ],
  plate: [
    '#1b3853',
    '#569bd5',
    '#a5dfff',
    '....yyyy/...ywccwy/..ywwccwwy/.ywccyyccwy/.yycywwycyy/.yccywwyccy/.ycccyycccy/..yccccccy/..yyccccyy/...yyccyy/....yyyy/.....yy'
  ],
  arc: [
    '#3c246b',
    '#9c6bee',
    '#f6b2ff',
    '.....w/....ywy/...ywwcy/..ywwcccy/.ywwcccccy/ywwccyycccy/.yccywwycy/..yccyycy/...ycccy/....ycy/.....y'
  ],
  ward: [
    '#134661',
    '#18bdb2',
    '#93f8f2',
    '.....w/...yywyy/.yyccwccyy/.yc..y..cy/.yc..w..cy/.yc.ywy.cy/.y.wwwww.y/..y.ywy.y/..yc.w.cy/...y.c.y/....ycy/.....y'
  ],
  reach: [
    '#214039',
    '#40987c',
    '#bfffe5',
    '..yy....yyyy/....yy...ywy/......y.y.yy/.....c.y../....c.y.y./...c.y..y./..c.y....y/.c.y.....y/.yy.......y/yy........y/y.........y'
  ],
  speed: [
    '#354460',
    '#789be4',
    '#d9e7ff',
    '......yyyy/.....ywwy/....ywwy/...ywwy/..ywwyyyyy/.yyyyywwy/.....ywy/....ywy/....yy/...yy/..y'
  ]
});

function arcane(d) {
  return (d.pic === 'beast' && d.ranged) || ['mage', 'warlock', 'prelate', 'spirit', 'shade'].includes(d.pic);
}
function traits(u) {
  let d = D(u),
    mag = arcane(d),
    p = power(u),
    def = armor(u);
  let atk = mag ? 0 : p;
  let spell = mag || u.skill === 'drain' || u.skill === 'curse' ? p : 0;
  let phase = phasing(d);
  let ward = u.curse
    ? 0
    : phase
      ? 2 + d.tier + (d.lead && d.role === 2 ? 3 : 0)
      : Math.max(1, Math.round(def * 0.55) + d.tier + (mag || d.role === 0 ? 3 : undead(d) ? 2 : 1));
  if (!u.curse) ward += u.wardBonus || 0;
  return { atk, def, spell, ward, phase, ranged: d.ranged && !mag ? p : 0 };
}
function damageClass(a, s) {
  if (arcane(D(a)) || s === 'curse' || s === 'drain') return 'arc';
  return D(a).ranged ? 'reach' : 'basic';
}
