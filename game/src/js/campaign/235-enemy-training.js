// Only campaign victories count. Resting and replaying the arena never raise this level.
function enemyTraining() {
  const wins = S.won || 0;
  return wins >= 12 ? 3 : wins >= 7 ? 2 : wins >= 3 ? 1 : 0;
}

// Preserve each army's theme. One troop per milestone, never replace a captain or boss.
const enemyPromotions = {
  bandit: 'merc',
  wolf: 'merc',
  hunter: 'marks',
  warlock: 'hex',
  bones: 'grave',
  dust: 'grave',
  wisp: 'shroud',
  dead: 'wight',
  spirit: 'shroud',
  guard: 'spear',
  bow: 'cross',
  raider: 'knight',
  merc: 'bastion',
  marks: 'ranger',
  acolyte: 'healer',
  spear: 'veteran',
  horseman: 'knight',
  scout: 'ranger'
};
function trainedGuard(ids) {
  let left = enemyTraining();
  if (!left) return ids;
  return ids.map(id => {
    if (!left || !enemyPromotions[id]) return id;
    left--;
    return enemyPromotions[id];
  });
}
function trainRival(b, ranks) {
  const level = enemyTraining();
  while ((b.training || 0) < level) {
    const recruit = ranks.find((u, k) => k && !u.promoted && enemyPromotions[u.id]);
    if (!recruit) break;
    const next = enemyPromotions[recruit.id];
    // Carry existing wounds into the new class.
    if (recruit.hp != null) recruit.hp += jobs[next].hp - jobs[recruit.id].hp;
    recruit.id = next;
    recruit.promoted = true;
    b.training = (b.training || 0) + 1;
  }
}
