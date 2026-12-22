// Refund half the XP actually paid on the last valid route. Veterans may have no recorded path.
function careerOptions(u) {
  const d = D(u),
    history = u.trainingPath || [],
    step = history.at(-1),
    last = jobs[step?.from]?.next.some(e => e.to === d.id) ? step : null,
    options = [],
    seen = new Set();
  for (const parent of Object.values(jobs)) {
    if (!parent.next.some(e => e.to === d.id) || !suits(S.role, parent.id) || parent.tier > d.tier) continue;
    if (last ? parent.id === last.from : !options.some(o => o.mode === 'back'))
      options.push({ mode: 'back', id: parent.id, xp: -Math.floor((last?.paid || 0) / 2) });
    for (const e of parent.next) {
      const other = jobs[e.to];
      if (
        other.tier !== d.tier ||
        (other.family || '') !== (d.family || '') ||
        e.to === u.id ||
        seen.has(e.to) ||
        !suits(S.role, e.to) ||
        !!other.lead !== !!d.lead
      )
        continue;
      seen.add(e.to);
      options.push({ mode: 'switch', id: e.to, xp: Math.ceil(e.xp / 2), from: parent.id });
      if (
        !u.mastery &&
        !d.next.length &&
        !other.next.length &&
        talentById[e.to] &&
        talentById[e.to] !== talentById[u.id]
      ) {
        options.push({ mode: 'master', id: e.to, xp: 15 });
      }
    }
  }
  // Changing the ability family costs the full price of that promotion plus 5 XP.
  for (const id of familySwaps(d)) {
    if (seen.has(id) || !suits(S.role, id)) continue;
    seen.add(id);
    const step = Object.values(jobs)
      .flatMap(p => p.next.filter(e => e.to === id))
      .reduce((m, e) => Math.min(m, e.xp), Infinity);
    options.push({ mode: 'family', id, xp: (Number.isFinite(step) ? step : 10) + 5 });
  }
  return options;
}
// Same-tier jobs of other families that grow from the same fork as this job.
function familySwaps(d) {
  if (!d.family) return [];
  const parents = id => Object.values(jobs).filter(p => p.next.some(e => e.to === id));
  let fork = null,
    level = [d];
  for (let n = 0; n < 4 && level.length && !fork; n++) {
    level = level.flatMap(x => parents(x.id));
    fork = level.find(p => !p.family) || null;
  }
  if (!fork) return [];
  const found = new Set(),
    walk = [fork];
  while (walk.length) {
    const x = walk.pop();
    for (const e of x.next) {
      const t = jobs[e.to];
      if (found.has(t.id)) continue;
      found.add(t.id);
      walk.push(t);
    }
  }
  return [...found].filter(id => {
    const t = jobs[id];
    return t.tier === d.tier && t.family && t.family !== d.family && !!t.lead === !!d.lead;
  });
}
function canStudyCareer(u, option) {
  return (
    active() && alive(u) && !u.study && (option.mode === 'master' || hasInfirmary()) && u.xp >= option.xp
  );
}
function retrain(k, id, mode) {
  const u = trainee(k);
  if (!u) return;
  const choice = careerOptions(u).find(o => o.mode === mode && o.id === id);
  if (!choice || !canStudyCareer(u, choice)) return;
  u.xp -= choice.xp;
  if (mode === 'master') u.mastery = id;
  else {
    const history = u.trainingPath || [];
    if (mode === 'back') {
      if (history.at(-1)?.from === id) history.pop();
      else history.length = 0;
    } else if (mode === 'family') {
      history.length = 0;
    } else if (history.length && history.at(-1).from !== choice.from) {
      // A converging branch must not unlock an unrelated route for free.
      history.length = 0;
    }
    const ratio = u.hp / maxhp(u);
    u.id = id;
    u.hp = Math.max(1, Math.min(maxhp(u), Math.round(maxhp(u) * ratio)));
    delete u.mastery;
  }
  save();
  hud();
  pins();
  trainingBack(k >= 100 ? 100 + rosterSlots().indexOf(u) : k);
}
function branches(k) {
  if (!active()) return;
  const u = trainee(k);
  if (!u) return;
  const options = careerOptions(u);
  let body = '<p>' + D(u).name + ' · ' + u.xp + ' оп.</p>';
  body +=
    '<p class="hint">' +
    (D(u).family
      ? 'Семья умений · ' + familyName(D(u).family) + '. Дальше только её варианты.'
      : 'Первая развилка выбирает семью умений. Потом другие семьи не появятся.') +
    '</p>';
  if (u.mastery) body += '<p>Мастерство · ' + specialties[talentById[u.mastery]][0] + '</p>';
  if (!hasInfirmary() && options.some(o => o.mode !== 'master'))
    body += '<p class="hint">Переобучение в своём замке или городе</p>';
  for (const o of options) {
    const name = jobs[o.id].name,
      label =
        o.mode === 'master'
          ? 'Мастерство'
          : o.mode === 'back'
            ? 'Вернуться'
            : o.mode === 'family'
              ? 'Сменить семью умений'
              : 'Сменить ветку';
    const cost = o.xp < 0 ? '+' + -o.xp + ' оп.' : o.xp + ' оп.';
    if (o.mode === 'master') body += '<small>' + specialties[talentById[o.id]][0] + '</small>';
    else if (jobs[o.id].skill)
      body += '<small>' + familyTag(o.id) + ' ' + namedSkill(jobs[o.id].skill) + '</small>';
    body += btn(
      label + ' · ' + name + ' · ' + cost,
      'retrain(' + k + ",'" + o.id + "','" + o.mode + "')",
      'wide',
      !canStudyCareer(u, o)
    );
  }
  let level = [D(u)];
  const visited = new Set();
  while (level.length) {
    const next = new Set();
    for (const d of level) {
      if (visited.has(d.id)) continue;
      visited.add(d.id);
      body +=
        '<div class="panel"><b>' +
        d.name +
        '</b> ' +
        familyTag(d.id) +
        (d.skill ? '<small>' + namedSkill(d.skill) + ' · ' + abilities[d.skill][1] + '</small>' : '') +
        '<small>' +
        unitPassives(d.id).join(' · ') +
        '</small>';
      if (d.next.length) body += '<p>→ ' + d.next.map(e => jobs[e.to].name).join(' / ') + '</p>';
      body += '</div>';
      for (const e of d.next) next.add(jobs[e.to]);
    }
    level = [...next];
  }
  dialog('Ветки развития', body + btn('Назад', 'trainingBack(' + k + ')', 'wide'));
}
