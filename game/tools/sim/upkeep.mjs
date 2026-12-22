// npm run build && node tools/sim/upkeep.mjs [seeds]
// 6.2.0 upkeep check. Part 1: daily balance table by party size and land.
// Part 2: a passive band that never fights drains. Part 3: the active campaign
// bot (campaign.mjs, oracle) stays afloat. Prints numbers for the report.
import { runCampaign, G } from './campaign.mjs';
const N = +(process.argv[2] || 6);
const C = G.ctx;
const mix = ['bow', 'guard', 'peasant', 'mage', 'rider', 'slinger', 'bow'];
const t1 = ['cross', 'spear', 'militia', 'student', 'horseman', 'slingman', 'scout'];
const t2 = ['sniper', 'veteran', 'axeman', 'hex', 'knight', 'rockshot', 'ranger'];
function band(size, ids, lands) {
  const s = (G.S = G.fresh(false, 0, 'T'));
  s.army = [G.unit('hero'), ...ids.slice(0, size - 1).map(G.unit)];
  s.reserve = [];
  s.held = s.held.map(() => false);
  for (const i of lands) s.held[i] = true;
  return s;
}
const small = [0, 1, 7],
  mid = [0, 1, 7, 10, 11, 13, 15, 16, 2],
  big = mid.concat([3, 4, 5, 8, 12, 14, 18, 19, 20, 21, 22]);
const sum = l => l.reduce((v, i) => v + G.sites[i][3], 0);
console.log('== Daily balance (income − upkeep) by party size, hero included');
console.log('lands(sum→paid)'.padEnd(18) + [2, 3, 4, 5, 6, 7, 8].map(n => ('n=' + n).padStart(14)).join(''));
for (const [name, l] of [
  ['small', small],
  ['mid', mid],
  ['big', big]
])
  for (const [tier, ids] of [
    ['t0', mix],
    ['t1', t1],
    ['t2', t2]
  ]) {
    const cells = [2, 3, 4, 5, 6, 7, 8].map(n => {
      band(n, ids, l);
      return (G.income() + '-' + G.payroll() + '=' + G.net()).padStart(14);
    });
    band(2, ids, l);
    console.log((name + ' ' + tier + ' ' + sum(l) + '→' + G.income()).padEnd(18) + cells.join(''));
  }
// Merchant effect on the same table cell.
for (const ids of [
  ['merchant', ...t1],
  ['trader', ...t1],
  ['guildsman', ...t1],
  ['guildsman', 'trader', ...t1]
].filter(ids => G.jobs[ids[0]])) {
  band(6, ids, mid);
  const plain = band(6, t1, mid) && G.net();
  band(6, ids, mid);
  console.log(
    'mid t1 n=6 with',
    ids[0] + (ids[1] === 'trader' ? '+trader' : ''),
    G.income(),
    '-',
    G.payroll(),
    '=',
    G.net(),
    'vs',
    plain
  );
}
console.log('\n== Passive band: no battles, mid lands, 15 days from 300 gold');
for (const n of [3, 4, 5, 6, 8]) {
  const s = band(n, t1, mid);
  s.gold = 300;
  const trace = [];
  let deserted = 0;
  for (let d = 1; d <= 15; d++) {
    s.news = [];
    const before = G.forces().flat().length;
    G.wages();
    s.day++;
    deserted += before - G.forces().flat().length;
    if (d % 3 === 0) trace.push('d' + d + ':' + s.gold + '/' + s.army.length);
  }
  console.log('n=' + n, trace.join(' '), 'deserted', deserted);
}
// A slower player: at most `cap` attacks a day, otherwise rests.
const go = G.go;
let cap = Infinity,
  today = -1,
  fights = 0;
G.go = i => {
  if (G.S.day !== today) ((today = G.S.day), (fights = 0));
  if (G.hostile(i) && fights >= cap) return;
  if (G.hostile(i)) fights++;
  return go(i);
};
for (const [label, roles, c] of [
  ['oracle, no limit', [0, 1, 3], Infinity],
  ['oracle, at most 1 attack a day', [0], 1]
]) {
  cap = c;
  console.log('\n== Active campaign bot (' + label + '), normal, seeds 1..' + N);
  for (const role of roles) {
    const rows = [];
    for (let seed = 1; seed <= N; seed++) {
      const l = runCampaign(role, false, seed, { mode: 'oracle' });
      const days = l.days;
      const neg = days.filter(d => d.income < d.payroll).length;
      const minGold = Math.min(...days.slice(1).map(d => d.gold));
      rows.push({ l, neg, minGold });
      console.log(
        'role ' + role + ' seed ' + seed,
        'end',
        l.end,
        'day',
        l.endDay,
        'battles',
        l.battles.length,
        'gold',
        l.gold,
        'min',
        minGold,
        'negDays',
        neg + '/' + days.length,
        days.map(d => d.gold + '(' + d.income + '-' + d.payroll + ',' + d.army.length + ')').join(' ')
      );
    }
    const avg = a => (a.reduce((x, y) => x + y, 0) / a.length).toFixed(0);
    console.log(
      'role ' + role + ' avg final gold',
      avg(rows.map(r => r.l.gold)),
      'wins',
      rows.filter(r => r.l.end === 1).length + '/' + N,
      'avg day',
      avg(rows.map(r => r.l.endDay))
    );
  }
}
