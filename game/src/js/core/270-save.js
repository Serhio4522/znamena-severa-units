function save() {
  if (!S.intro && S.nick) recordCampaign();
  if (S.manualRanks) {
    for (let i of keeps) for (let u of S.forts[i]) delete u.place;
    formationSlots();
  }
  try {
    localStorage.setItem(key, JSON.stringify({ S, B, sound }));
    saveOK = true;
  } catch (e) {
    saveOK = false;
  }
}
// Validate the envelope before any migration can dereference a partial save.
function validateCampaign(data) {
  const state = data.S,
    battle = data.B;
  const validGroup = group =>
    Array.isArray(group) &&
    group.length <= capacity &&
    group.every(u => u && Object.hasOwn(jobs, u.id) && Number.isFinite(u.hp));
  if (
    !state ||
    !validGroup(state.army) ||
    (!state.army.length && !state.end) ||
    !validGroup(state.reserve) ||
    !Array.isArray(state.forts) ||
    !state.forts.every(validGroup) ||
    !Number.isInteger(state.pos) ||
    !pts[state.pos] ||
    !Number.isInteger(state.role) ||
    !leaders[state.role] ||
    !['held', 'owner', 'memory', 'seen', 'chart', 'taken', 'bots', 'news', 'packs', 'graves', 'lost'].every(
      k => Array.isArray(state[k])
    ) ||
    state.bots.length !== bases.length ||
    state.bots.some(b => !b || !Array.isArray(b.recruits)) ||
    (battle &&
      (!validGroup(battle.team) ||
        !validGroup(battle.foes) ||
        !battle.team.length ||
        !battle.foes.length ||
        !Array.isArray(battle.queue)))
  )
    throw new Error('Invalid campaign');
}
function loadCampaign() {
  let raw;
  try {
    raw = localStorage.getItem(key);
    if (raw) {
      const data = JSON.parse(raw);
      validateCampaign(data);
      const { S: state, B: battle } = data;
      S = state;
      B = battle || null;
      sound = data.sound !== false;
      return;
    }
  } catch (e) {
    if (raw) {
      try {
        localStorage.setItem(key + '_recovery', raw);
      } catch {
        saveOK = false;
      }
    }
  }
  S = fresh();
  S.intro = true;
  B = null;
}
loadCampaign();
if (!S.intro) {
  S.lang = gameLang = restoredLanguage();
  pageLanguage();
}

stash();
if (!S.mistVersion) {
  function adaptGhost(u, battle) {
    let d = D(u);
    if (!d.oldHp) return;
    let before = battle ? u.max : d.oldHp + (S.armor ? 8 : 0),
      after = before - d.oldHp + d.hp;
    if (u.hp > 0) u.hp = Math.max(1, Math.min(after, Math.round((u.hp * after) / before)));
    if (battle) {
      u.max = after;
      u.armor = 0;
    }
  }
  for (let group of forces()) for (let u of group) adaptGhost(u, false);
  if (B) for (let u of B.team.concat(B.foes)) adaptGhost(u, true);
  S.mistVersion = 1;
}
if (!S.stride) {
  if (S.role === 3 && !S.end) S.steps = Math.min(4, S.steps + 1);
  S.stride = true;
}

if (!S.clockwork) {
  S.steps = Math.min(
    maxSteps(S.role),
    Math.max(0, Math.round(((S.steps || 0) * maxSteps(S.role)) / (S.role === 3 ? 4 : 3)))
  );
  S.clockwork = true;
  S.road = null;
}
