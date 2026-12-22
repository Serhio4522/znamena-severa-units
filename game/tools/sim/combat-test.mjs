import assert from 'node:assert/strict';
import { loadGame } from './load.mjs';
const g = loadGame(
  'personalPerks,unitPassives,actor,all,hasteTargets,auraPower,turnTargets,stepsLeft,skillBonusText'
);
for (const id of Object.keys(g.jobs)) {
  assert.ok(g.personalPerks[id], id);
  assert(!g.unitPassives(id).join('').includes('undefined'), id);
}
function battle(skill) {
  const b = g.forge(['hero', 'mage', 'peasant'].map(g.unit), ['bandit', 'bandit', 'bandit'], 1, -1, 'arena');
  b.queue = [0, 1, 2, 3, 4, 5];
  b.land.solid = [];
  b.team[0].skill = skill;
  b.team[0].pos = 17;
  b.foes[0].pos = 13;
  b.foes[1].pos = 9;
  g.prepare(b);
  return b;
}
let b = battle('haste');
const ally = b.team[1];
ally.poison = 2;
assert.equal(g.turnTargets(b, g.actor(b), true).length, 2);
assert.ok(g.choose(b)[1]);
g.resolve(b, ally, true);
g.completeTurn(b);
g.prepare(b);
assert.equal(g.actor(b), ally);
assert.equal(ally.poison, 2);
assert.equal(ally.bonusPower, 10);
b = JSON.parse(JSON.stringify(b));
g.completeTurn(b);
g.prepare(b);
assert.equal(g.actor(b), b.team[1]);
assert.equal(g.actor(b).poison, 1);
assert.equal(g.actor(b).bonusPower, 0);
b = battle('rampage');
b.foes[0].hp = b.foes[1].hp = 1;
g.resolve(b, b.foes[0], true);
g.completeTurn(b);
g.prepare(b);
assert.equal(g.actor(b), b.team[0]);
assert.ok(g.stepsLeft(g.actor(b)));
g.resolve(b, b.foes[1], false);
g.completeTurn(b);
g.prepare(b);
assert.equal(g.actor(b), b.team[1]);
assert.equal(b.foes[1].hp, 0);
for (const [skill, key] of [
  ['cover', 'guard'],
  ['empower', 'empowered']
]) {
  b = battle(skill);
  g.resolve(b, null, true);
  assert.ok(g.auraPower(b, b.team[1], key) > 0);
  b.team[0].hp = 0;
  assert.equal(g.auraPower(b, b.team[1], key), 0);
}
for (const skill of ['cover', 'empower', 'haste', 'berserk'])
  for (let i = 0; i < 5; i++) {
    b = battle(skill);
    g.simulate(b);
    assert.ok(g.result(b));
  }
console.log('Combat OK', Object.keys(g.jobs).length);
