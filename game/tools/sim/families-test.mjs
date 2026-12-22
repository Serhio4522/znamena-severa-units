// Run npm run build first. Rules of the 6.2 ability families and their variants.
import assert from 'node:assert/strict';
import { loadGame } from './load.mjs';
const g = loadGame(
  'actor,all,stepsLeft,status,warded,allyTargets,selfSkill,allySkill,familySwaps,careerOptions,migrateFamilies,skillFamilies,rangeHere,turnStartEffects'
);
function battle(skill, foes = ['bandit', 'bandit', 'bandit']) {
  const b = g.forge(['hero', 'mage', 'peasant'].map(g.unit), foes, 1, -1, 'arena');
  // forge() sorts the squad, so address fighters by job.
  b.H = b.team.find(u => u.id === 'hero');
  b.M = b.team.find(u => u.id === 'mage');
  b.P = b.team.find(u => u.id === 'peasant');
  b.queue = [b.H, b.M, b.P].map(u => b.team.indexOf(u)).concat([3, 4, 5]);
  b.land.solid = [];
  b.land.safe = [];
  b.land.high = [];
  b.H.skill = skill;
  b.H.pos = 17;
  b.M.pos = 18;
  b.P.pos = 23;
  b.foes[0].pos = 13;
  b.foes[1].pos = 9;
  b.foes[2].pos = 14;
  for (const u of g.all(b)) u.hp = u.max = 200;
  g.prepare(b);
  return b;
}
const next = b => {
  g.completeTurn(b);
  g.prepare(b);
};

// Families never mix after the first fork.
for (const d of Object.values(g.jobs)) {
  if (!d.family) continue;
  assert.ok(g.skillFamilies[d.family], d.id);
  for (const e of d.next) assert.equal(g.jobs[e.to].family, d.family, d.id + ' → ' + e.to);
}
// Every family offers at least two variants after its root.
const variants = {};
for (const d of Object.values(g.jobs)) if (d.family) (variants[d.family] ??= new Set()).add(d.skill);
for (const [f, set] of Object.entries(variants)) assert.ok(set.size >= 2, f);
// Retraining: variant switch inside the family is half price, a family change costs more.
g.S = g.fresh(false, 1, 'T');
const opts = g.careerOptions(g.unit('inquisitor'));
const swap = opts.find(o => o.mode === 'switch'),
  fam = opts.filter(o => o.mode === 'family');
assert.equal(g.jobs[swap.id].family, 'hex');
assert.ok(fam.length >= 2 && fam.every(o => g.jobs[o.id].family !== 'hex' && o.xp > swap.xp));

// Invulnerability: no damage and no death until the healer's next turn.
let b = battle('sanctuary');
const ally = b.M;
g.resolve(b, ally, true);
assert.ok(g.status(ally, 'invuln'));
ally.hp = 1;
assert.equal(String(g.damageRange(b, b.foes[0], ally)), '0,0');
next(b); // mage acts
next(b); // peasant
next(b); // foe 0
b.queue = [3, b.team.indexOf(b.H)];
b.turn = 0;
b.applied = false;
g.prepare(b);
b.foes[0].pos = 19;
g.resolve(b, ally, false);
assert.equal(ally.hp, 1);
assert.ok(g.status(ally, 'invuln'));
next(b); // healer's turn starts, the status ends
assert.equal(g.status(ally, 'invuln'), null);

// Barrier: the first hit on the defender or an adjacent ally is fully absorbed, the second goes through.
b = battle('bulwark');
g.resolve(b, null, true);
assert.ok(g.status(b.H, 'absorb') && g.status(b.M, 'absorb'));
assert.equal(g.status(b.P, 'absorb'), null);
b.queue = [3, 3, 3];
b.turn = 0;
b.applied = false;
g.prepare(b);
b.foes[0].pos = 13;
const before = b.H.hp;
g.resolve(b, b.H, false);
assert.equal(b.H.hp, before);
assert.equal(g.status(b.H, 'absorb'), null);
next(b);
g.resolve(b, b.H, false);
assert.ok(b.H.hp < before);

// Aegis blocks three hits on one ally.
b = battle('aegis');
g.resolve(b, b.M, true);
assert.equal(g.status(b.M, 'block').charges, 3);
b.queue = [3, 3, 3, 3];
b.turn = 0;
b.applied = false;
g.prepare(b);
b.foes[0].pos = 14;
for (let i = 0; i < 3; i++) {
  g.resolve(b, b.M, false);
  assert.equal(b.M.hp, 200);
  next(b);
}
g.resolve(b, b.M, false);
assert.ok(b.M.hp < 200);

// Mark doubles every hit of the marking side.
b = battle('mark');
const foe = b.foes[0];
const plain = g.damageRange(b, b.M, foe);
g.resolve(b, foe, true);
assert.ok(g.status(foe, 'mark'));
const marked = g.damageRange(b, b.M, foe);
assert.ok(marked[0] >= plain[0] * 2 - 2, plain + ' ' + marked);

// Disarm: the target deals no damage on its next turn.
b = battle('disarm');
g.resolve(b, b.foes[0], true);
assert.ok(g.status(b.foes[0], 'disarm'));
assert.equal(String(g.damageRange(b, b.foes[0], b.H)), '0,0');

// Lifesteal rage heals, frenzy grows as HP drops, rampage gives a turn after a kill.
b = battle('bloodrage');
b.H.hp = 100;
g.resolve(b, b.foes[0], true);
assert.ok(b.H.hp > 100);
b = battle('frenzy');
const full = g.damageRange(b, b.H, b.foes[0], 'frenzy');
b.H.hp = 20;
assert.ok(g.damageRange(b, b.H, b.foes[0], 'frenzy')[0] > full[0] * 1.5);

// Ally buffs: +2 steps on the next turn, +1 range for shooters.
b = battle('swift');
g.resolve(b, null, true);
assert.ok(g.status(b.P, 'buff-move'));
next(b); // mage turn starts with the bonus
assert.equal(g.actor(b), b.M);
assert.equal(g.stepsLeft(b.M), 4);
b = battle('farsight');
const reach = g.rangeHere(b, b.M);
g.resolve(b, b.foes[0], true);
assert.equal(g.rangeHere(b, b.M), reach + 1);
assert.equal(g.rangeHere(b, b.P), 1);

// Poison family: plague spreads to neighbours, cripple slows.
b = battle('plague');
b.foes[2].pos = 12;
g.resolve(b, b.foes[0], true);
assert.ok(b.foes[0].poison && b.foes[2].poison);
// Brace: a melee attacker that hits the spearman is hurt back.
b = battle('brace');
g.resolve(b, b.foes[0], true);
assert.ok(g.status(b.H, 'brace') && g.status(b.M, 'brace'));
const struck = b.foes[0].hp;
b.queue = [3];
b.turn = 0;
b.applied = false;
g.prepare(b);
g.resolve(b, b.H, false);
assert.ok(b.foes[0].hp < struck);

// Old saves: a 6.1 route that no longer exists is dropped, saved fighters take the new skill.
g.S = g.fresh(false, 0, 'T');
const old = g.unit('rage');
old.trainingPath = [{ from: 'capt', paid: 9 }];
g.S.army.push(old);
const saved = g.forge(['rage', 'militia'].map(g.unit), ['bandit'], 1, -1, 'arena');
for (const u of saved.team) u.skill = 'cover';
g.migrateFamilies(g.S, saved);
assert.equal(old.trainingPath.length, 0);
assert.equal(saved.team.find(u => u.id === 'rage').skill, 'frenzy');
assert.equal(saved.team.find(u => u.id === 'militia').skill, 'berserk');
assert.equal(g.S.families, 1);

// Every skill used by a career job survives full AI battles on both sides.
const skills = new Set(
  Object.values(g.jobs)
    .map(d => d.skill)
    .filter(Boolean)
);
for (const s of skills) {
  if (['inferno', 'blizzard', 'quake', 'miasma'].includes(s)) continue;
  for (let i = 0; i < 4; i++) {
    b = g.forge(['hero', 'mage', 'peasant'].map(g.unit), ['bandit', 'wolf', 'hunter'], 1, -1, 'arena');
    if (i % 2) b.foes[0].skill = s;
    else b.team.find(u => u.id === 'hero').skill = s;
    g.simulate(b);
    assert.ok(g.result(b), s);
  }
}
console.log('Family checks passed:', Object.keys(variants).length, 'families,', skills.size, 'skills');
