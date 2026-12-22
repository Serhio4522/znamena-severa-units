// Run npm run build first. 6.2 family balance inside each career line.
// For every line and tier: head-to-head 3 vs 3 mirror between the line's jobs and a
// mixed squad gauntlet ([job, tank, shooter] against a fixed enemy squad, enemy bonus
// calibrated to about 50%). Usage: node tools/sim/families.mjs [N]
import { G, rate } from './battle.mjs';
const N = +process.argv[2] || 12;
const mean = a => a.reduce((s, x) => s + x, 0) / Math.max(1, a.length);
const pct = x => (x * 100).toFixed(0).padStart(3);
const parents = {};
for (const d of Object.values(G.jobs)) for (const e of d.next) (parents[e.to] ??= []).push(d.id);
const lineOf = id => {
  let x = id;
  while (parents[x]?.length) x = parents[x][0];
  return x;
};
const lines = {};
for (const d of Object.values(G.jobs)) if (d.family) ((lines[lineOf(d.id)] ??= {})[d.tier] ??= []).push(d);
const squads = {
  1: [['guard', 'bow'], ['spear', 'scout', 'student']],
  2: [['bastion', 'sniper'], ['knight', 'hex', 'ranger']],
  3: [['wall', 'eagle'], ['champ', 'oracle', 'shadow']]
};
const bonusCache = {};
// Negative values strengthen the player's squad instead of the enemy.
const opt = bonus => (bonus < 0 ? { teamBonus: -bonus } : { foeBonus: bonus });
// Enemy bonus so that the average job of this tier group wins about half the time.
function calibrate(tier, lead) {
  const key = tier + (lead ? 'L' : '');
  if (bonusCache[key] != null) return bonusCache[key];
  const [mates, foes] = squads[tier],
    group = Object.values(G.jobs).filter(d => d.family && !d.merch22 && d.tier === +tier && !!d.lead === lead);
  let best = 0,
    gap = 1;
  for (const bonus of [-60, -40, -25, -10, 0, 10, 20, 30, 45, 60]) {
    const w = mean(group.map(d => rate([d.id, ...mates], foes, 4, opt(bonus)).win));
    if (Math.abs(w - 0.5) < gap) [best, gap] = [bonus, Math.abs(w - 0.5)];
  }
  return (bonusCache[key] = best);
}
function gauntlet(d) {
  const [mates, foes] = squads[d.tier];
  return rate([d.id, ...mates], foes, N * 3, opt(calibrate(d.tier, !!d.lead))).win;
}
function headToHead(list) {
  const score = {};
  for (const a of list) {
    const r = [];
    for (const b of list)
      if (a !== b && a.family !== b.family) {
        const x = rate([a.id, a.id, a.id], [b.id, b.id, b.id], N),
          y = rate([b.id, b.id, b.id], [a.id, a.id, a.id], N);
        r.push((x.win + 1 - y.win) / 2);
      }
    score[a.id] = r.length ? mean(r) : null;
  }
  return score;
}
const summary = [];
for (const [root, tiers] of Object.entries(lines)) {
  for (const [tier, list] of Object.entries(tiers)) {
    if (new Set(list.map(d => d.family)).size < 2 && list.length < 2) continue;
    const h = headToHead(list),
      g = Object.fromEntries(list.map(d => [d.id, gauntlet(d)]));
    const fams = {};
    for (const d of list) (fams[d.family] ??= []).push(d);
    const row = Object.entries(fams).map(([f, ds]) => ({
      f,
      h2h: mean(ds.map(d => h[d.id]).filter(v => v != null)),
      gaunt: mean(ds.map(d => g[d.id])),
      jobs: ds.map(d => d.id + ':' + d.skill + ' ' + pct(g[d.id]).trim()).join(' ')
    }));
    summary.push({ root, tier, row });
    console.log(
      root.padEnd(10),
      'T' + tier,
      row.map(r => r.f + ' h2h' + pct(r.h2h) + ' g' + pct(r.gaunt) + ' [' + r.jobs + ']').join(' | ')
    );
  }
}
// Global view per family: gauntlet average over all lines and tiers.
const fam = {};
for (const s of summary) for (const r of s.row) (fam[r.f] ??= []).push(r.gaunt);
console.log('\nfamily gauntlet average (50 = calibrated neutral):');
for (const [f, v] of Object.entries(fam).sort((p, q) => mean(q[1]) - mean(p[1])))
  console.log(f.padEnd(10), pct(mean(v)), 'over', v.length, 'line tiers');
console.log('enemy bonus by tier:', JSON.stringify(bonusCache));
