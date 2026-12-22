// The campaign save is replaced by a restart. Keep lifetime records separately.
function gloryRecords() {
  try {
    const meta = JSON.parse(localStorage.getItem('zn_severa_meta'));
    if (meta && Number.isSafeInteger(meta.glory) && meta.glory >= 0 && Array.isArray(meta.badges))
      return meta;
  } catch {}
  return { glory: 0, badges: [], bestDay: null };
}
function fameBonus() {
  return Math.min(5, Math.floor(gloryRecords().glory / 10)) * 10;
}
const campaignBadges = ['Без потерь', 'Все находки', 'Все логова', 'Победа к 12-му дню', 'Пушкарь'];
function recordCampaign() {
  const meta = gloryRecords();
  const total = Math.floor(S.won / 3) + S.bots.filter(b => b.out).length * 5 + (S.baron?.defeated ? 10 : 0);
  const marks = [
    S.streak >= 3,
    S.finds?.filter(Boolean).length >= 8,
    Object.keys(lair22).every(i => S.hunts22?.[i]),
    S.end === 1 && S.day <= 12,
    forces().some(group => group.some(u => u.id === 'gunner'))
  ];
  const freshBadges = campaignBadges.filter((name, k) => marks[k] && !meta.badges.includes(name));
  const earned = Math.max(0, total - (S.gloryEarned || 0));
  const record = S.end === 1 && (!meta.bestDay || S.day < meta.bestDay);
  if (!earned && !freshBadges.length && !record) return;
  if (record) meta.bestDay = S.day;
  meta.glory += earned;
  meta.badges.push(...freshBadges);
  try {
    localStorage.setItem('zn_severa_meta', JSON.stringify(meta));
    S.gloryEarned = total;
  } catch {}
}
function progressPanel() {
  const meta = gloryRecords();
  return (
    '<div class="panel"><b>Слава · ' +
    meta.glory +
    '</b><p>Стартовое золото · +' +
    fameBonus() +
    '</p>' +
    (meta.bestDay ? '<p>Лучшая победа · День ' + meta.bestDay + '</p>' : '') +
    '<small>Достижения · ' +
    meta.badges.length +
    ' / ' +
    campaignBadges.length +
    '</small>' +
    campaignBadges
      .map(name => '<small>' + (meta.badges.includes(name) ? '✓ ' : '◇ ') + name + '</small>')
      .join('') +
    '</div>'
  );
}
function dayGoal() {
  return (S.day - 1) % 3;
}
function dailyPanel() {
  const goal = ['Победите без потерь', 'Одержите две победы', 'Победите без потерь в равном или тяжёлом бою'][
    dayGoal()
  ];
  return (
    '<div class="panel"><b>Цель дня · +' +
    (40 + dayGoal() * 20) +
    '</b><p>' +
    (S.goalDay === S.day ? '✓ ' : '') +
    goal +
    (dayGoal() === 1 ? ' · ' + (S.winDay === S.day ? Math.min(2, S.winsToday) : 0) + '/2' : '') +
    '</p>' +
    '<small>Серия без потерь · ' +
    (S.streak || 0) +
    '</small><small>3+ · +10% золота · 5 · Живица</small></div>'
  );
}
function victoryBonus(b, clean, amount) {
  S.streak = clean ? (S.streak || 0) + 1 : 0;
  S.winsToday = S.winDay === S.day ? S.winsToday + 1 : 1;
  S.winDay = S.day;
  let report = '';
  if (S.streak >= 3) {
    let extra = Math.ceil(amount * 0.1);
    S.gold += extra;
    report += '<p class="plus">Серия без потерь · ' + S.streak + ' · +' + extra + '</p>';
    if (S.streak % 5 === 0) {
      flasks()[0]++;
      report += '<p class="plus">Живица +1</p>';
    }
  }
  if (S.goalDay !== S.day && [clean, S.winsToday >= 2, clean && b.rate >= 3][dayGoal()]) {
    const gold = 40 + dayGoal() * 20;
    S.goalDay = S.day;
    S.gold += gold;
    report += '<p class="plus">✓ Цель дня · +' + gold + '</p>';
  }
  return report;
}
