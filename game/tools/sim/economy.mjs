// npm run build && node tools/sim/economy.mjs
// Test spending, not combat. Assume victories on connected starting routes,
// no loot, daily goals, fame, opponent movement or additional income from raids.
// 6.2.0: a full band no longer lives off its lands. Hiring is funded by a stipend
// standing in for battle gold, and the veteran band must drain, warn, then shrink.
import assert from 'node:assert/strict';
import { loadGame } from './load.mjs';
const G = loadGame('upgrade,careerOptions,retrain,ledger,upkeep,baseReward22,thrift22');
for (const name of [
  'hud',
  'pins',
  'redraw',
  'save',
  'trainingBack',
  'juicePromote',
  'juiceCapture',
  'juiceHire',
  'hire',
  'sfx',
  'toast',
  'hide'
])
  G.ctx[name] = () => {};
const paths = {
  1: [1, 15, 16, 7, 0, 10, 11, 13, 2],
  13: [13, 11, 10, 0, 2, 7, 16, 15, 1],
  15: [15, 1, 16, 7, 0, 10, 11, 13, 2],
  16: [16, 15, 1, 7, 0, 10, 11, 13, 2]
};
let runs = 0,
  minNet = Infinity,
  maxPay = 0;
for (const hard of [false, true])
  for (let role = 0; role < 4; role++)
    for (const start of G.trailStarts) {
      const s = (G.S = G.fresh(hard, role, 'Test'));
      G.deploy20(start);
      assert.ok(G.chooseEscort22(G.escortChoices22().sort((a, b) => G.stock[a] - G.stock[b])[0]));
      for (const [index, i] of paths[start].entries()) {
        if (index) {
          assert.ok(G.near[s.pos].includes(i));
          if (G.hostile(i)) s.gold += G.reward(i, -1, false);
          G.conquer(i);
        }
        s.gold += 400;
        const choices = G.recruitsHere()
          .filter(id => !G.jobs[id].trade && G.jobs[id].next.length)
          .sort((a, b) => G.stock[a] - G.stock[b]);
        for (const id of choices) {
          if (s.army.length === 8 || G.stock[id] > s.gold) break;
          G.buy(id);
        }
        if (index % 2 === 0) {
          G.wages();
          s.day++;
        }
      }
      assert.equal(s.army.length, 8, JSON.stringify({ role, hard, start, gold: s.gold }));
      s.gold = 0;
      // Grant exactly enough XP for each chosen promotion. Every upgrade must
      // work at zero gold and leave zero XP. No paid promotion is permitted.
      for (const [k, u] of s.army.entries()) {
        for (let n = 0; n < 6 && G.jobs[u.id].tier < 3; n++) {
          const d = G.jobs[u.id];
          const j = d.next.findIndex(e => G.suits(role, e.to));
          assert.ok(j >= 0, d.id);
          const e = d.next[j];
          u.xp = e.xp;
          assert.ok(G.available(u));
          G.upgrade(k, j);
          assert.equal(u.id, e.to);
          assert.equal(u.xp, 0);
          assert.equal(s.gold, 0);
        }
        assert.equal(G.jobs[u.id].tier, 3, u.id);
      }
      maxPay = Math.max(maxPay, G.payroll());
      minNet = Math.min(minNet, G.net());
      assert.ok(G.net() < 0, 'eight veterans must cost more than the lands bring');
      s.unpaid22 = 0;
      s.news = [];
      G.wages();
      s.day++;
      assert.equal(s.army.length, 8, 'the first unpaid dawn only warns');
      assert.equal(s.unpaid22, 1);
      for (let day = 2; day <= 30; day++) {
        const before = s.army.length;
        G.wages();
        s.day++;
        assert.ok(before - s.army.length <= 1, 'at most one deserter a dawn');
      }
      assert.ok(s.army.length >= 3 && s.army.length < 8 && G.net() >= 0, 'the band settles at an affordable size');
      assert.ok(G.jobs[s.army[0].id].lead, 'the hero never deserts');
      runs++;
    }
const s = (G.S = G.fresh(false, 0, 'Test'));
const u = s.army[0];
s.gold = 0;
G.upgrade(0, 0);
assert.equal(u.id, 'hero');
u.xp = G.jobs.hero.next[0].xp;
G.upgrade(0, 0);
// 6.2: capt and blade are different families, so this is a family change.
const choice = G.careerOptions(u).find(o => o.mode === 'switch' || o.mode === 'family');
assert.ok(choice.xp > 0);
G.retrain(0, choice.id, choice.mode);
assert.notEqual(u.id, choice.id);
u.xp = choice.xp;
G.retrain(0, choice.id, choice.mode);
assert.equal(u.id, choice.id);
assert.equal(u.xp, 0);
assert.equal(s.gold, 0);
u.trainingPath = [{ from: 'missing', paid: 999 }];
const back = G.careerOptions(u).find(o => o.mode === 'back');
assert.equal(Math.abs(back.xp), 0);
G.retrain(0, back.id, back.mode);
assert.equal(u.xp, 0);
assert.equal(s.gold, 0);
console.log({ runs, minNet, maxPay, productiveSites: G.sites.filter(site => site[3]).length });
// Merchants: trade with diminishing returns, loot bonus, thrift cap.
{
  const s = (G.S = G.fresh(false, 0, 'Test'));
  s.reserve = [];
  s.army = [G.unit('hero')];
  const base = G.income();
  s.army.push(G.unit('merchant'));
  assert.equal(G.income(), base + G.jobs.merchant.trade);
  s.army.push(G.unit('merchant'));
  assert.equal(G.income(), base + Math.round(G.jobs.merchant.trade * 1.5));
  s.army = [G.unit('hero'), G.unit('fence')];
  assert.equal(G.reward(1, -1, false), Math.round(G.baseReward22(1, -1, false) * (1 + G.jobs.fence.loot / 100)));
  s.army = [G.unit('hero'), ...Array.from({ length: 7 }, () => G.unit('quartermaster'))];
  assert.ok(G.thrift22() <= 30);
  for (const id of ['merchant', 'trader', 'smuggler', 'purser']) assert.ok(G.jobs[id].next.length >= 1, id);
  assert.ok(G.locals[10].includes('merchant') && G.locals[22].includes('merchant'));
}
