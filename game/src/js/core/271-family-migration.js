// 6.2 ability families. Job ids are unchanged, only skills and routes moved,
// so old saves need just a light pass. Keep this branch for older saves.
// careerAliases maps a retired job id to its replacement (empty for now, other
// modules may add entries before this file runs).
const careerAliases = {};
function migrateFamilies(state, battle) {
  const fix = u => {
    if (!u) return;
    if (careerAliases[u.id] && jobs[careerAliases[u.id]]) u.id = careerAliases[u.id];
    if (u.mastery && !jobs[u.mastery]) delete u.mastery;
    if (u.study && !jobs[u.study.to]) u.study = null;
    // A recorded route that no longer leads to this job would give a wrong refund.
    const last = u.trainingPath?.at(-1);
    if (last && !jobs[last.from]?.next.some(e => e.to === u.id)) u.trainingPath = [];
  };
  for (const group of [state.army, state.reserve, ...(state.forts || [])])
    for (const u of group || []) fix(u);
  if (battle)
    for (const u of battle.team.concat(battle.foes)) {
      fix(u);
      const d = jobs[u.id];
      // Fighters in a saved battle switch to their job's 6.2 skill, cooldowns are kept.
      if (d && d.family !== undefined && d.skill && u.skill !== d.skill && !skill22(u.skill))
        u.skill = d.skill;
      if (!Array.isArray(u.statuses)) u.statuses = [];
    }
  state.families = 1;
}
if (!S.intro && !S.families) migrateFamilies(S, B);
