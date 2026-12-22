const all = b => b.team.concat(b.foes),
  actor = (b = B) => all(b)[b.queue[b.turn]];
const onField = u => alive(u) && !u.out;
const horse = u => D(u).pic === 'horse',
  pace = u => (horse(u) || u.id === 'griffin' ? 3 : 2),
  stepsLeft = u => Math.max(0, pace(u) - (u.spent || 0));
const archer = u => !['sling', 'artillery'].includes(D(u).cls) && D(u).ranged && !arcane(D(u));
const advanceDir = u => (u.foe ? 4 : -4);
const axial = Array.from({ length: 40 }, (_, p) => [column19(p), row19(p) - Math.floor(column19(p) / 2)]);
const board19 = axial.map((_, p) => p).filter(i => i < 24 || i >= 28),
  tiles19 = [...board19, 25, 26];
const gridDist = (x, y) => {
  let dx = axial[x][0] - axial[y][0],
    dz = axial[x][1] - axial[y][1];
  return Math.max(Math.abs(dx), Math.abs(dz), Math.abs(dx + dz));
};
const hexLinks = axial.map((_, p) =>
  axial.map((_, i) => i).filter(i => i !== 24 && i !== 27 && gridDist(p, i) === 1)
);
const cellCSS = p => (p >> 2) + 1 + '/' + ((p % 4) + 1);
const result = b =>
  !b.team.some(onField) || (b.mode !== 'fort' && b.team.some(u => u.k === 0 && !alive(u)))
    ? -1
    : !b.foes.some(onField)
      ? 1
      : 0;
const side = (b, a) => (a.foe ? b.foes : b.team);
const regionsHex = {
  keep: ['Крепость', [8, 15], [9, 14], []],
  town: ['Деревня', [11, 12], [8, 15], []],
  mill: ['Мельничный холм', [], [10, 13], [8, 15]],
  field: ['Нива', [], [8, 15], []],
  shrine: ['Родник', [9, 14], [11, 12], []],
  forest: ['Лес', [8, 15], [10, 13], []],
  ruin: ['Некрополь', [11, 12], [9, 14], []],
  pass: ['Перевал', [8, 15], [], [11, 12]],
  marsh: ['Топь', [9, 14], [8, 15], []],
  bridge: ['Переправа', [8, 11, 12, 15], [], []],
  snow: ['Высокогорье', [11, 12], [8, 15], [9, 14]]
};
const locationTypes = [
  'blue',
  'village',
  'village',
  'stone',
  'village',
  'village',
  'wine',
  'village',
  'village',
  'village',
  'village',
  'village',
  'village',
  'village',
  'amber',
  'village',
  'village',
  'village',
  'slate',
  'cedar',
  'ivory',
  'village',
  'village',
  'village',
  'plum',
  'village',
  'village',
  'village',
  'village',
  'village',
  'village'
];
function groundAt(i) {
  let k = kind(i);
  if ([6, 0, 14, 18, 24].includes(i)) return 'keep';
  if ([8, 11, 25].includes(i)) return 'forest';
  if ([16, 17, 23].includes(i) || (i >= 31 && (i - 31) % 3 === 1)) return 'marsh';
  if ([26, 30].includes(i)) return 'snow';
  if (k === 'mine' || k === 'tower') return 'pass';
  return k;
}
function battlefield(b) {
  let type = groundAt(b.i),
    [title, solid, safe, high] = regionsHex[type];
  let flip = b.i % 2 && type !== 'bridge';
  let pattern = xs => xs.map(p => (flip ? p + 3 - 2 * (p % 4) : p));
  return {
    type,
    title: b.i === 34 ? 'Болото' : b.i === 35 ? 'Руины' : title,
    solid: pattern(solid),
    safe: pattern(safe),
    high: pattern(high)
  };
}
function positionField(b) {
  if (b.grid === 2) return;
  let old = b.grid === 1;
  for (let u of all(b)) {
    if (old) {
      if (u.pos >= 12) u.pos += 4;
    } else {
      u.pos = (u.foe ? (u.front ? 4 : 0) : u.front ? 16 : 20) + u.col - 1;
      u.shift = false;
      u.spent = 0;
      u.run = 0;
      u.out = false;
      if (!u.skill) u.skill = D(u).skill;
    }
  }
  b.grid = 2;
  b.land = battlefield(b);
  if (old) b.land.solid = b.land.solid.filter(p => !all(b).some(u => onField(u) && u.pos === p));
  if (!b.started) delete b.forecast;
  else if (b.forecast) b.forecast.legacy = true;
}
// Sample both sides of exact boundary ties on the cube-coordinate line.
function rayVariants(p, q) {
  let n = gridDist(p, q),
    [x, z] = axial[p],
    [u, v] = axial[q],
    rays = [];
  for (let e of [0.00001, -0.00001]) {
    let path = [];
    for (let j = 1; j < n; j++) {
      let f = j / n,
        X = x + (u - x) * f + e,
        Z = z + (v - z) * f + e * 2,
        Y = -X - Z;
      let a = Math.round(X),
        b = Math.round(Y),
        c = Math.round(Z);
      let da = Math.abs(a - X),
        db = Math.abs(b - Y),
        dc = Math.abs(c - Z);
      if (da > db && da > dc) a = -b - c;
      else if (dc >= db) c = -a - b;
      let t = index19(a, c + Math.floor(a / 2));
      if (t >= 0) path.push(t);
    }
    if (!rays.length || String(path) !== String(rays[0])) rays.push(path);
  }
  return rays;
}
const hexRays = axial.map((_, p) => axial.map((_, t) => rayVariants(p, t)));
const rangeHere = (b, a, p = a.pos) =>
  ['gunner', 'mortar', 'culverin'].includes(a.id)
    ? 5
    : reachOf(D(a)) + (archer(a) && b?.land?.high.includes(p) ? 1 : 0) + rangeBonus(a);
function stopsShots(b) {
  return b.land && !['bridge', 'marsh', 'shrine'].includes(b.land.type);
}
function sight(b, a, t, p = a.pos) {
  return (
    !archer(a) || !stopsShots(b) || hexRays[p][t.pos].some(ray => ray.every(h => !b.land.solid.includes(h)))
  );
}
function canReach(b, a, t, p = a.pos) {
  return gridDist(p, t.pos) <= rangeHere(b, a, p) && sight(b, a, t, p);
}
function openShot(b, a, t) {
  if (!archer(a) || !t || gridDist(a.pos, t.pos) <= 1) return false;
  return hexRays[a.pos][t.pos].some(ray =>
    ray.every(
      p =>
        (!stopsShots(b) || !b.land.solid.includes(p)) &&
        !all(b).some(u => onField(u) && u.pos === p && (u.k !== a.k || u.foe !== a.foe))
    )
  );
}
// Allies can be walked through but never become a stop. Enemies and rocks block.
function routeCells(b, a, limit = stepsLeft(a), allowExit = false) {
  let closed = new Set(b.land?.solid || []),
    friends = new Set();
  for (let u of all(b)) if (onField(u) && u !== a) (!u.foe === !a.foe ? friends : closed).add(u.pos);
  closed.add(a.pos);
  let q = [{ p: a.pos, n: 0, run: a.run || 0, path: [a.pos] }],
    dir = advanceDir(a);
  for (let i = 0; i < q.length; i++) {
    let { p, n, run } = q[i];
    if (n >= limit || isGate(p)) continue;
    for (let t of [ahead19(p, dir), ...hexLinks[p]]) {
      if (t < 0 || (isGate(t) && !allowExit) || closed.has(t)) continue;
      closed.add(t);
      q.push({
        p: t,
        n: n + 1,
        run: t === ahead19(p, dir) ? run + 1 : 0,
        prev: p,
        path: q[i].path.concat(t),
        through: friends.has(t)
      });
    }
  }
  return q.filter(m => !m.through);
}
function rushSteps(b, a, v) {
  if (!v || !onField(v) || v.foe === a.foe) return 0;
  if (column19(v.pos) !== column19(a.pos)) return 0;
  let dir = advanceDir(a),
    n = (row19(v.pos) - row19(a.pos)) * Math.sign(dir) - 1;
  if (!Number.isInteger(n) || n < 0 || n >= stepsLeft(a)) return 0;
  for (let k = 1; k <= n; k++) {
    let p = ahead19(a.pos, dir, k);
    if (b.land?.solid.includes(p) || all(b).some(u => onField(u) && u.pos === p)) return 0;
  }
  return n + (a.run || 0);
}
function foesOf(b, a) {
  return (a.foe ? b.team : b.foes).filter(onField);
}
function enemiesOf(b, a, special) {
  if (a.reload || stepsLeft(a) < 1) return [];
  let list = foesOf(b, a);
  if (special && a.skill === 'rush') return list.filter(v => rushSteps(b, a, v) > 0);
  return list.filter(u => canReach(b, a, u));
}
function attackPlan(b, a, target, armed = false) {
  if (armed && allySkill(a.skill)) return null;
  if (!target || target.foe === a.foe || !onField(target) || !onField(a) || a.reload || stepsLeft(a) < 1)
    return null;
  if (armed && (!a.skill || a.cd)) return null;
  let s = armed ? a.skill : '';
  if (s === 'rush') return rushSteps(b, a, target) > 0 ? { from: a, move: null } : null;
  if (canReach(b, a, target)) return { from: a, move: null };
  if (D(a).ranged || stepsLeft(a) === 1) return null;
  let best = null,
    value = -Infinity;
  for (let m of routeCells(b, a, stepsLeft(a) - 1)) {
    if (!m.n || !canReach(b, a, target, m.p)) continue;
    if (best && m.n > best.move.n) break;
    let from = { ...a };
    relocate(from, m);
    let [lo, hi] = damageRange(b, from, target, s);
    let score = lo + hi + (b.land.safe.includes(m.p) ? 0.5 : 0);
    if (score > value) {
      best = { from, move: m };
      value = score;
    }
  }
  return best;
}
function turnTargets(b, a, armed = false) {
  if (armed && allySkill(a.skill)) return allyTargets(b, a);
  return foesOf(b, a).filter(t => attackPlan(b, a, t, armed));
}
function impactFrom(b, a, v, armed = false) {
  return attackPlan(b, a, v, armed)?.from || a;
}
function impactText(b, a, t, s = '') {
  if (allySkill(s)) return briefSkill[s] || '+1';
  return damageText(b, impactFrom(b, a, t, !!s), t, s);
}
function relocate(a, m) {
  a.pos = m.p;
  a.run = m.run;
  a.spent = (a.spent || 0) + m.n;
}
function canWithdraw(b) {
  return b.mode !== 'defend' || S.held.some((h, i) => h && i !== S.pos && !hostile(i));
}
function bonusText(b, a) {
  if (a.reload) return 'Перезарядка · можно только двигаться';
  if (b.land?.high.includes(a.pos) && archer(a)) return 'Высота · дальность +1';
  if (b.land?.type === 'forest' && b.land.safe.includes(a.pos)) return 'Лес · вблизи −20%, от стрел −25%';
  if (b.land?.safe.includes(a.pos)) return 'Укрытие · урон от выстрелов −25%';
  return '';
}
function shotText(b, a, t) {
  if (!archer(a) || !t) return '';
  if (!sight(b, a, t)) return 'Обзор закрыт';
  let bonus =
    gridDist(a.pos, t.pos) === 1
      ? 'Стрельба в упор −30%'
      : openShot(b, a, t)
        ? 'Чистый выстрел +10%'
        : 'Помеха на линии огня';
  return bonus + (b.land.safe.includes(t.pos) ? ' · Укрытие −25%' : '');
}
