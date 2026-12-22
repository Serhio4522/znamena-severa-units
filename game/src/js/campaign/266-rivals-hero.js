// Balance 6: difficulty parameters, rivals with a spare life, the wounded hero.
// See docs/analysis/mechanics-balance.md (changes 1, 2, 6, 7, 21).

// One place for difficulty numbers. Called at runtime only, so it is safe from any file.
function rules(hard = S?.hard) {
  return hard
    ? {
        startGold: 190,
        botGold: 120,
        botBuys: 2,
        botLevelPrice: 70,
        botMinLevelDay: 6,
        baronHunt: 9
      }
    : {
        startGold: 220,
        botGold: 80,
        botBuys: 2,
        botLevelPrice: 70,
        botMinLevelDay: 99,
        baronHunt: 12
      };
}

// A rival beaten for the first time retreats to its castle and returns two days later.
// It leaves the campaign for good after a second defeat or when the player holds its castle.
function rivalRetreats(j) {
  let b = S.bots[j];
  if (!b || b.out || b.beaten || S.held[bases[j]]) return false;
  b.beaten = 1;
  b.training = 0;
  b.pos = -1;
  b.back = S.day + 2;
  b.ranks22 = null;
  b.recruits = [];
  b.size = 4;
  return true;
}
// Taking the castle of a rival who is away (retreating) ends that rival.
function rivalCastleTaken(i) {
  let j = bases.indexOf(i);
  if (j >= 0 && S.bots[j] && !S.bots[j].out && S.bots[j].pos < 0) retire(j, true);
}

// Bring the hero back before losses() removes dead units, preserving formation,
// equipment, XP and the identity of the army leader.
function rescueHero(b) {
  if (b.isLord || S.scar) return false;
  S.scar = true;
  S.falls = 1;
  b.team.find(f => f.k === 0).hp = 1;
  S.gold = Math.floor(S.gold * 0.8);
  S.steps = 0;
  if (b.mode !== 'defend') {
    const safe = sites.map((_, i) => i).filter(i => S.held[i] && !hostile(i));
    if (safe.length) {
      S.pos = safe.sort((a, c) => shortest(S.pos, a).length - shortest(S.pos, c).length)[0];
      S.road = null;
      survey();
    }
  }
  return true;
}
