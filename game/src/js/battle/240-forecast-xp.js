function combatRoll(b) {
  let x = b.stream | 0;
  x ^= x << 13;
  x ^= x >>> 17;
  x ^= x << 5;
  b.stream = x >>> 0;
  return b.stream / 4294967296;
}
function teamPower(b, group, opponents) {
  const targets = opponents.filter(alive);
  let health = 0,
    pressure = 0;
  for (let a of group) {
    if (!alive(a)) continue;
    const weight = isBoss22(a) ? 1.4 : 1;
    health += a.hp * weight;
    let impact =
      targets.reduce((sum, t) => {
        let [lo, hi] = damageRange(b, a, t);
        return sum + (lo + hi) / 2;
      }, 0) / Math.max(1, targets.length);
    let support =
      {
        miasma: 1.32,
        inferno: 1.46,
        blizzard: 1.35,
        quake: 1.36,
        rebirth: 1.35,
        talon: 1.21,
        cover: 1.16,
        heal: 1.25,
        purge: 1.32,
        volley: 1 + 0.08 * Math.min(5, targets.length - 1),
        strike: 1.23,
        rush: 1.13,
        venom: 1.14,
        curse: 1.18,
        drain: 1.2
      }[a.skill] || 1;
    pressure += weight * impact * support * (1 + Math.min(18, a.ini) * 0.009);
  }
  return Math.sqrt(Math.max(1, health * pressure));
}
function stakes(b) {
  const ratio = teamPower(b, b.foes, b.team) / teamPower(b, b.team, b.foes);
  return ratio < 0.38 ? 1 : ratio < 0.66 ? 2 : ratio < 0.97 ? 3 : 4;
}
function readyForecast(b) {
  if (!b.stream) b.stream = 1 + rnd(4294967294);
  if (!b.rate) b.rate = stakes(b);
  if (b.forecast || b.mode === 'fort') return;
  if (b.started) {
    // Save from a previous release. Never invent a starting outcome halfway through combat.
    b.forecast = { legacy: true, fallen: [] };
    for (let f of b.team) {
      let u = S.army[f.k];
      if (u && u.id === f.id && u.hp > f.hp) f.hurt = u.hp - f.hp;
    }
    return;
  }
  // The starting queue and random stream must survive save/resume. Do not run
  // a complete parallel battle on the critical path to the first frame.
  if (b.mode !== 'arena') b.forecast = { initial: JSON.stringify(b) };
}
function battleOutcome(b, won) {
  const snapshot = b.forecast?.initial;
  if (!won || !b.manual || !snapshot || b.forecast.legacy || b.mode === 'arena' || b.mode === 'fort')
    return juiceOutro21(won);
  // Only a manual win can earn the comparison bonus. Replay in small tasks
  // that yield to input/painting and follow the same turn cap as simulate().
  locked = true;
  let copy,
    turns = 0;
  function step() {
    if (B !== b) return;
    try {
      if (!copy) copy = JSON.parse(snapshot);
      const until = performance.now() + 3;
      do {
        if (prepare(copy) || turns++ >= 400) {
          b.forecast = { result: result(copy), fallen: copy.team.filter(u => !alive(u)).map(u => u.k) };
          break;
        }
        resolve(copy, ...choose(copy));
        completeTurn(copy);
      } while (performance.now() < until);
    } catch (error) {
      // An incompatible saved snapshot must never prevent exiting a battle.
      console.warn('Skipping unavailable bonus replay', error);
      b.forecast = { legacy: true, fallen: [] };
    }
    if (b.forecast.initial) setTimeout(step, 0);
    else juiceOutro21(true);
  }
  setTimeout(step, 0);
}
function xpRate(rate) {
  return '<div class="xpRate"><b>' + (rate + 1) + ' оп.</b></div>';
}
function locationMark(u) {
  return '<span class="rankMark">' + (u.front ? 'Ⅰ' : 'Ⅱ') + ' · ' + u.col + '</span>';
}
function xpRules() {
  return 'Опыт за победу получают уцелевшие бойцы за урон, лечение, снятие эффектов и прикрытие. Больше половины здоровья потеряно за бой — ещё 1 очко, от 75% — ещё 2. Чем слабее враг, тем меньше награда.';
}
function xpAward(b, f, won) {
  let active = !!(f.dealt || f.hurt || f.healed || f.cleansed || f.blocked);
  let factor = 1,
    p = b.forecast;
  if (!won || !alive(f) || !active) return { gain: 0, factor: 1 };
  if (b.manual && b.mode !== 'fort' && p && !p.legacy) {
    if (p.result === -1) factor = 3;
    else if (p.result === 1 && p.fallen.includes(f.k)) factor = 2;
  }
  let injury = f.hurt * 4 >= f.max * 3 ? 2 : f.hurt * 2 > f.max ? 1 : 0;
  return {
    gain: (1 + b.rate) * factor + injury + Number(b.mode !== 'fort' && S.lastXP?.day !== S.day),
    factor,
    injury
  };
}
function xpReport(r) {
  if (!r) return '';
  let rows = r.rows
    .map(f => {
      let tags = [];
      if (f.dealt) tags.push('Урон ' + f.dealt);
      if (f.hurt) tags.push('Получено ' + f.hurt);
      if (f.healed) tags.push('Лечение ' + f.healed);
      if (f.blocked) tags.push('Прикрытие ' + f.blocked);
      if (f.cleansed) tags.push('Снято эффектов ' + f.cleansed);
      if (f.injury) tags.push('За ранение +' + f.injury);
      let status = f.dead ? 'Погиб' : tags.length ? tags.join(' · ') : 'Без участия';
      let badge = f.factor > 1 ? '<span class="xpBoost">×' + f.factor + '</span>' : '';
      return (
        '<div class="earnedRow ' +
        (f.gain ? '' : 'noGain') +
        '">' +
        avatar(f, 39) +
        '<div class="earnedName"><b>' +
        rankName(f) +
        '</b> ' +
        locationMark(f) +
        '<small>' +
        status +
        '</small></div><div class="earnedValue">' +
        badge +
        '<b>+' +
        f.gain +
        '</b></div></div>'
      );
    })
    .join('');
  let note = '';
  return (
    '<div class="xpReport"><h3>Боевой опыт</h3>' +
    xpRate(r.rate) +
    (note ? '<p class="xpNote">' + note + '</p>' : '') +
    rows +
    '</div>'
  );
}
function lastExperience() {
  if (S.lastXP)
    dialog(home(S.lastXP.i) + ' · День ' + S.lastXP.day, xpReport(S.lastXP) + btn('Назад', 'menu()', 'wide'));
}
function losses(list, b, i, won) {
  let names = [],
    rows = [];
  for (let f of b.team) {
    let u = list[f.k];
    if (!u) continue;
    u.hp = Math.min(maxhp(u), f.hp, b.mode === 'fort' ? u.hp : maxhp(u));
    let award = xpAward(b, f, won);
    if (!alive(u)) {
      salvage(u);
      names.push(rankName(u));
      S.lost.push({ id: u.id, i, day: S.day });
    } else u.xp += award.gain;
    rows.push({
      id: f.id,
      k: f.k,
      col: f.col,
      front: f.front,
      dead: !alive(u),
      dealt: f.dealt,
      hurt: f.hurt,
      healed: f.healed,
      blocked: f.blocked,
      cleansed: f.cleansed,
      ...award
    });
  }
  for (let k = list.length - 1; k >= 0; k--) if (!alive(list[k])) list.splice(k, 1);
  let receipt = { i, day: S.day, rate: b.rate, rows: rows.sort((a, c) => a.k - c.k) };
  if (won && b.mode !== 'fort') S.lastXP = receipt;
  return { names, receipt };
}
function dropBot(j) {
  return j >= 0 ? retire(j) : false;
}
