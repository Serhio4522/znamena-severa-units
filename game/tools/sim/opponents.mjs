// npm run build && node tools/sim/opponents.mjs
import { loadGame } from './load.mjs';
import assert from 'node:assert/strict';
const G = loadGame('opponentsPanel,visit');
let checked = 0;
function check(i, j = G.atBot(i), mode = 'march') {
  const ids = G.roster(i, j);
  const view = G.opponentsPanel(i, j);
  assert.equal(view.length > 0, ids.length > 0);
  assert.equal((view.match(/class="enemyRank"/g) || []).length, ids.length);
  if (!ids.length) return;
  const b = G.forge(G.S.army, ids, i, j, mode);
  for (const u of b.foes) {
    assert.ok(view.includes(G.jobs[u.id].name));
    assert.ok(view.includes(u.hp + ' ОЗ · ' + u.atk + ' ⚔'));
    checked++;
  }
}
for (const role of [0, 1, 2, 3]) {
  const s = (G.S = G.fresh(false, role, 'Test'));
  s.won = 12;
  s.chart.fill(true);
  s.owner[8] = 0;
  s.owner[11] = 1;
  for (let i = 0; i < G.sites.length; i++) check(i);
  s.packs.push({ pos: 7, ids: ['wolf', 'hunter'], wild: true });
  check(7, -1, 'roam');
  s.attack = -2;
  s.raidForce = G.court20();
  check(s.pos, -2, 'defend');
}
console.log('Matched battle roster and stats for', checked, 'enemies');
