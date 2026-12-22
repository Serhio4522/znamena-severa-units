function fresh(hard = false, role = 0, nick = '') {
  let opponents = [0, 1, 2, 3].filter(k => k !== role);
  if (nick)
    for (let k = 2; k > 0; k--) {
      let j = rnd(k + 1);
      [opponents[k], opponents[j]] = [opponents[j], opponents[k]];
    }

  let owner = sites.map((_, i) => bases.indexOf(i)),
    empty = () => sites.map(() => false);
  return {
    role,
    nick,
    finds: Array(8).fill(false),
    road: null,
    clockwork: true,
    mistVersion: 1,
    lang: gameLang,
    day: 1,
    gold: rules(hard).startGold,
    steps: maxSteps(role),
    stride: true,
    pos: 0,
    held: sites.map((_, i) => !i),
    hard,
    army: [leaders[role], ['bow', 'guard', 'wisp', 'guard'][role], ...(role === 2 ? ['dust'] : [])].map(
      id => ({ id, hp: jobs[id].hp, xp: 0, study: null })
    ),
    reserve: [],
    end: 0,
    armor: false,
    owner,
    seen: sites.map((_, i) => !i),
    chart: empty(),
    memory: sites.map(() => -1),
    bots: bases.map((pos, j) => ({
      role: opponents[j],
      pos,
      back: 0,
      out: false,
      gold: rules(hard).botGold,
      size: 3,
      level: 0,
      prev: -1,
      recruits: []
    })),
    news: [],
    attack: -1,
    forts: sites.map(() => []),
    lost: [],
    packs: [],
    graves: [],
    taken: sites.map(() => 1),
    baron: { pos: 26, previous: -1, defeated: false },
    raid: null,
    won: 0,
    raidForce: null
  };
}
function roster(i, j = atBot(i)) {
  if (j === -2) return S.raidForce || [];
  if (j < 0 && baronHere(i)) return court20();
  if (j >= 0) {
    return enemyParty(j, i);
  }
  if (roamAt(i)) return roamAt(i).ids;
  if (S.held[i]) return [];
  if (lair22[i] && !S.hunts22?.[i]) return trainedGuard(host22(i));
  if (S.watch22?.[i]?.owner === S.owner[i]) return S.watch22[i].ranks.map(v => v.id);
  return trainedGuard(siteGuard(i));
}
function siteGuard(i) {
  if (S.owner[i] >= 0 && S.bots[S.owner[i]].role === 2)
    return bases.includes(i) ? ['bones', 'bones', 'wisp', 'wisp'] : ['bones', 'wisp'];
  if (S.owner[i] >= 0 && bases.includes(i) && !S.bots[S.owner[i]].out)
    return ['wolf', 'bandit', 'hunter', 'hunter'];
  if (S.seen[i] && keeps.includes(i)) return ['merc', 'bandit', 'hunter'];
  if (S.owner[i] >= 0 && !bases.includes(i)) return ['bandit', 'hunter'];
  if (i === 6) return sites[i][4].concat(['wolf', 'bandit', 'hunter', 'hunter']);
  return sites[i][4];
}
function shortest(from, to, allowed = () => true) {
  let q = [[from]],
    hit = new Set([from]);
  while (q.length) {
    let p = q.shift(),
      i = p[p.length - 1];
    if (i === to) return p;
    for (let j of near[i])
      if (!hit.has(j) && allowed(j) && !secret20(i, j) && !broken20(j)) {
        hit.add(j);
        q.push(p.concat(j));
      }
  }
  return [];
}
function maxSteps(role) {
  return role === 3 ? 120 : 100;
}
function ticks() {
  return maxSteps(S.role);
}
function clock(left = S.steps) {
  let time = 360 + Math.round(900 * (1 - Math.max(0, Math.min(ticks(), left)) / ticks()));
  return String(Math.floor(time / 60)).padStart(2, '0') + ':' + String(time % 60).padStart(2, '0');
}
function sunAt(left) {
  let hour = 1 - left / ticks();
  return icon(hour > 0.81 ? 'moon' : 'sun', 19) + '<b id="watch">' + clock(left) + '</b>';
}
function lighting(left) {
  let h = 1 - left / ticks();
  $('light').style.background =
    h < 0.25
      ? 'rgba(255,157,83,' + 0.136 * (1 - h * 4) + ')'
      : h < 0.7
        ? 'transparent'
        : h < 0.86
          ? 'rgba(246,119,51,' + (h - 0.7) * 0.98 + ')'
          : 'rgba(34,28,84,' + (0.1 + (h - 0.86) * 2.1) + ')';
}
function edgeAt(a, b) {
  return edges.findIndex(pair => pair.includes(a) && pair.includes(b) && a !== b);
}
function edgeAtStep(a, b, k) {
  let i = edgeAt(a, b),
    path = tracks[i],
    n = miles[i],
    idx = Math.min(n, Math.max(0, k));
  if (a !== edges[i][0]) idx = n - idx;
  const p = ((path.length - 1) * idx) / n;
  const left = Math.floor(p),
    t = p - left;
  const [x, y] = path[left],
    [tx, ty] = path[Math.min(left + 1, path.length - 1)];
  return [x + (tx - x) * t, y + (ty - y) * t];
}
function standing() {
  if (S.road) return edgeAtStep(S.road.a, S.road.b, S.road.k);
  return siteStanding(S.pos);
}
function siteStanding(i) {
  const [x, y] = pts[i];
  return crossings.includes(i) ? [x, y + 16] : [x + (keeps.includes(i) ? 67 : 50), y + 3];
}
function nowAt(i) {
  return !S.road && S.pos === i;
}
function where() {
  return S.road ? 'В пути' : home(S.pos);
}
function route(goal) {
  if (!S.chart[goal] || broken20(goal)) return null;
  if (S.road) {
    let { a, b } = S.road;
    return goal === a ? [b, a] : goal === b ? [a, b] : null;
  }
  // Shortest travel time among roads already under the player's control.
  let buf = [[0, [S.pos]]],
    closed = new Set();
  while (buf.length) {
    buf.sort((a, b) => a[0] - b[0]);
    let [cost, seq] = buf.shift(),
      i = seq[seq.length - 1];
    if (i === goal) return seq;
    if (closed.has(i)) continue;
    closed.add(i);
    if (i !== S.pos && hostile(i)) continue;
    for (let j of near[i])
      if (!broken20(j) && !secret20(i, j) && !closed.has(j) && (goal === j || S.held[j]))
        buf.push([cost + miles[edgeAt(i, j)], seq.concat(j)]);
  }
  return null;
}
function itinerary(way) {
  let out = [];
  for (let n = 1; n < way.length; n++) {
    let a = way[n - 1],
      b = way[n],
      idx = edgeAt(a, b),
      len = miles[idx],
      start = S.road && n === 1 ? (a === S.road.a ? S.road.k : len - S.road.k) : 0;
    out.push({ a, b, len, start, cost: len - start, idx });
  }
  return out;
}
function distanceTo(way) {
  return itinerary(way).reduce((sum, m) => sum + m.cost, 0);
}
function arrival(cost) {
  if (cost <= S.steps) return 'Прибытие · ' + clock(S.steps - cost);
  let extra = cost - S.steps,
    daysMore = Math.ceil(extra / ticks());
  return 'Ночлег в пути · День ' + (S.day + daysMore) + ' · ' + clock(daysMore * ticks() - extra);
}
function mapDirections() {
  if (!S.road) return '';
  let { a, b, k } = S.road;
  return (
    '<p class="hint">Сначала дойдите до одного из концов тропы.</p>' +
    btn('→ ' + home(b), 'visit(' + b + ')') +
    btn('← ' + home(a), 'visit(' + a + ')', 'wide')
  );
}
function travelPoint(ride, step) {
  for (let leg of ride.legs) {
    if (step <= leg.cost) return edgeAtStep(leg.a, leg.b, leg.start + step);
    step -= leg.cost;
  }
  return pts[ride.goal];
}
function go(i, limit = Infinity, tail = null) {
  if (!active() || S.attack !== -1 || !S.steps) return;
  let way = tail || route(i);
  if (!way || way.length < 2) return;
  let legs = itinerary(way),
    length = distanceTo(way),
    cost = Math.min(S.steps, length, limit);
  if (cost < 1) return;
  hide();
  chime(330, 392);
  let costLeft = cost;
  const arrivalLeg = legs.find(leg => {
    costLeft -= leg.cost;
    return costLeft <= 0;
  });
  travel = {
    arrival: arrivalLeg.b,
    startPoint: standing(),
    endPoint: costLeft === 0 && !hostile(arrivalLeg.b) ? siteStanding(arrivalLeg.b) : null,
    goal: i,
    legs,
    length,
    cost,
    remaining: Math.min(length, limit) - cost,
    start: performance.now(),
    ms: Math.max(240, (cost * 65) / SETTINGS.travelSpeed),
    elapsed: 0
  };
  $('dock').innerHTML = localize(
    '<div class="roadBanner">' +
      icon('flag', 17) +
      '<b>' +
      home(i) +
      '</b><small>' +
      clock(S.steps - cost) +
      '</small></div><button id="halt" onclick="haltWalk()">Остановиться</button>'
  );
  $('labels').style.pointerEvents = 'none';
  $('map').dataset.walk = 'yes';
}
function haltWalk() {
  if (!travel) return;
  travel.remaining = 0;
  settle(Math.min(travel.cost, Math.max(0, Math.round(travel.elapsed))));
}
function settle(amount) {
  let ride = travel;
  if (!ride) return;
  travel = null;
  $('map').dataset.walk = '';
  $('labels').style.pointerEvents = '';
  S.steps -= amount;
  let destination = S.pos,
    partial = false;
  for (let leg of ride.legs) {
    let { a, b, start, len, cost } = leg;
    if (amount < cost) {
      let k = amount + start;
      if (k) {
        if (S.road && a !== S.road.a) S.road.k = len - k;
        else S.road = { a, b, k };
        partial = true;
      }
      break;
    }
    amount -= cost;
    destination = b;
    if (hostile(b)) {
      if (!S.held[S.pos]) {
        if (S.road && a !== S.road.a) S.road.k = 2;
        else S.road = { a, b, k: len - 2 };
      } else S.road = null;
      survey();
      fight(b, atBot(b), roamAt(b) ? 'roam' : 'march');
      return;
    }
    S.road = null;
    if (b !== ride.goal) {
      S.pos = b;
      survey();
    }
    if (!amount) break;
  }
  let first = false;
  if (!partial && destination !== S.pos) first = conquer(destination);
  let dawn = !S.steps;
  survey();
  redraw();
  checkLoss();
  if (dawn && ride.remaining > 0 && active() && S.attack === -1 && S.steps) {
    let ix = ride.legs.findIndex(l => (S.road ? edgeAt(S.road.a, S.road.b) === l.idx : l.a === S.pos));
    if (ix >= 0) {
      let seq = ride.legs
        .slice(ix)
        .map(l => l.a)
        .concat(ride.goal);
      go(ride.goal, ride.remaining, seq);
      return;
    }
  }
  if (
    !partial &&
    destination === ride.goal &&
    S.held[destination] &&
    S.steps &&
    S.attack === -1 &&
    active() &&
    overlay.hidden
  )
    army();
}
function checkLoss() {
  if (S.end || B || S.attack !== -1 || S.steps > 0) return;
  nextDay();
}
function tapRoad(x, y) {
  if (!active() || !overlay.hidden || S.attack !== -1 || !S.steps) return;
  let best = null,
    margin = 27 / viewScale;
  for (let goal of S.road ? [S.road.a, S.road.b] : near[S.pos]) {
    let path = route(goal);
    if (!path || path.length !== 2) continue;
    let leg = itinerary(path)[0];
    for (let k = 1; k <= leg.cost; k++) {
      let [px, py] = edgeAtStep(leg.a, leg.b, leg.start + k),
        dist = Math.hypot(x - px, y - py);
      if (dist < margin) {
        margin = dist;
        best = { goal, k, last: k === leg.cost };
      }
    }
  }
  if (!best) return;
  if (best.last && best.goal >= 31) barrier(best.goal - 31);
  else if (best.last) visit(best.goal);
  else go(best.goal, best.k);
}
function onMapTap(e) {
  if (e.target.closest && e.target.closest('button')) return;
  let rect = world.getBoundingClientRect();
  tapRoad((e.clientX - rect.left) / viewScale, (e.clientY - rect.top) / viewScale);
}
function onward(i) {
  let path = shortest(S.pos, i, k => S.chart[k] && !broken20(k));
  if (!path.length) return -1;
  let obstacle = path.find(j => !S.held[j]);
  return obstacle === undefined ? -1 : obstacle;
}
function retire(j, final = false) {
  let b = S.bots[j];
  if (!final && rivalRetreats(j)) return false;
  b.pos = -1;
  b.out = true;
  b.back = 0;
  for (let i = 0; i < sites.length; i++)
    if (S.owner[i] === j) {
      S.owner[i] = -1;
      S.memory[i] = -1;
    }
  return true;
}
function conquer(i) {
  juiceCapture(i, !S.held[i]);
  if (S.watch22) delete S.watch22[i];
  let first = !S.seen[i];
  S.pos = i;
  S.road = null;
  if (!S.held[i]) S.taken[i] = S.day;
  S.held[i] = true;
  S.owner[i] = -1;
  S.memory[i] = -1;

  if (i === 5 && !S.armor) S.armor = true;
  rivalCastleTaken(i);

  survey();
  return first;
}
function seize(i, j) {
  if (S.held[i] && S.forts[i]?.length) {
    for (const u of S.forts[i].splice(0)) S.news.push(desert(u, i));
  }
  if (S.watch22) delete S.watch22[i];
  if (S.held[i]) {
    S.news.push('Потеряно · ' + home(i));
    S.memory[i] = -1;
  }
  S.held[i] = false;
  S.owner[i] = j;
}
function safePlace(i) {
  return !broken20(i) && !baronHere(i) && !keeps.includes(i) && atBot(i) < 0 && !roamAt(i) && i !== S.pos;
}
function desert(u, i) {
  salvage(u);
  let candidates = S.bots
    .map((b, j) => j)
    .filter(j => !S.bots[j].out && suits(S.bots[j].role, u.id) && S.bots[j].recruits.length < capacity - 1);
  if (candidates.length && rnd(2) === 0) {
    let j = candidates[rnd(candidates.length)];
    S.bots[j].recruits.push(u.id);
    return rankName(u) + ' переходит к противнику · ' + lords[j].name;
  }
  let spots = sites
    .map((_, n) => n)
    .filter(safePlace)
    .sort((a, b) => shortest(i, a).length - shortest(i, b).length);
  if (spots.length) S.packs.push({ pos: spots[0], ids: [u.id, 'bandit'], wild: true });
  else {
    let group = S.packs.find(p => p.wild && p.ids.length < capacity);
    if (group) group.ids.push(u.id);
    else S.graves.push({ i, delay: 1, deserter: u.id });
  }
  return rankName(u) + ' собирает бродячий отряд';
}
function bury(i, b) {
  let dead = all(b).filter(u => !alive(u) && !immune(u)).length;
  if (dead && i !== 6 && rnd(100) < Math.min(75, 22 + dead * 11)) {
    S.graves.push({
      i,
      delay: 1 + rnd(2),
      ids: dead >= 3 ? ['dead', 'spirit'] : rnd(2) ? ['dead'] : ['spirit']
    });
    return true;
  }
  return false;
}
function wander() {
  for (let p of S.packs) {
    if (!p.wild && rnd(3)) continue;
    let opts = near[p.pos].filter(i => safePlace(i) && !secret20(p.pos, i));
    if (opts.length) p.pos = opts[rnd(opts.length)];
  }
  S.graves = S.graves.filter(g => {
    if (--g.delay > 0) return true;
    let pos = g.i;
    if (g.deserter || keeps.includes(pos)) {
      if (g.deserter) {
        let pack = S.packs.find(p => p.wild && near[pos].includes(p.pos) && p.ids.length < capacity);
        if (pack) {
          pack.ids.push(g.deserter);
          return false;
        }
      }
      let spots = near[pos].filter(safePlace);
      if (!spots.length) return true;
      pos = spots[rnd(spots.length)];
    }
    if (!safePlace(pos)) return true;
    S.packs.push({ pos, ids: g.deserter ? [g.deserter, 'bandit'] : g.ids, wild: !!g.deserter });
    if (visible(pos)) S.news.push(home(pos) + ' · ' + (g.deserter ? 'бродячий отряд' : 'восстала нежить'));
    return false;
  });
}
// Each battle owns its random stream. A forecast plays on a copy, including the first queue.
