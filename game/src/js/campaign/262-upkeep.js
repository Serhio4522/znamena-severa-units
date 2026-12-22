// 6.2.0 upkeep. A small band lives off its lands. Every companion past the third
// eats an extra ration, so a band of four to six slowly drains the treasury and
// battles become the main source of gold. Merchants trade while in the party.
// Runtime only: income(), payroll(), reward(), wages() and the ledger call in here.
const upkeep22 = {
  landFull: 30, // land income counted in full up to this sum
  landHalf: 110, // from landFull to landHalf at one half, beyond at one eighth
  wageRate: 100, // % of the listed wages actually paid (unit cards show 100%)
  fed: 3, // party members (hero included) fed at no extra cost
  ration: 8, // the k-th member past `fed` eats ration·k a day
  maxThrift: 30, // merchants never cut wages by more than 30%
  maxLoot: 50, // nor raise battle gold by more than 50%
  warnDays: 2
};
function landYield22(sum) {
  const { landFull: a, landHalf: b } = upkeep22;
  return Math.floor(Math.min(sum, a) + Math.max(0, Math.min(sum, b) - a) / 2 + Math.max(0, sum - b) / 8);
}
const party22 = () => (S ? [...(S.army || []), ...(S.reserve || [])] : []);
function rations22(n = party22().length) {
  const k = Math.max(0, n - upkeep22.fed);
  return (upkeep22.ration * k * (k + 1)) / 2;
}
// Several merchants do not stack absurdly: the best counts in full, the next at
// one half, then one quarter and so on.
function merchantPerk22(key, list = party22()) {
  return Math.round(
    list
      .map(u => jobs[u.id]?.[key] || 0)
      .filter(v => v > 0)
      .sort((a, b) => b - a)
      .reduce((sum, v, k) => sum + v / 2 ** k, 0)
  );
}
const trade22 = () => merchantPerk22('trade'),
  thrift22 = () => Math.min(upkeep22.maxThrift, merchantPerk22('thrift')),
  loot22 = () => Math.min(upkeep22.maxLoot, merchantPerk22('loot'));
function economyIncome22(sum) {
  return landYield22(sum) + trade22();
}
function paidWages22(wages) {
  return Math.round((wages * upkeep22.wageRate * (100 - thrift22())) / 10000);
}
function upkeepTotal22(wages) {
  return paidWages22(wages) + rations22();
}
function lootBonus22(gold) {
  const p = loot22();
  return p ? Math.round((gold * (100 + p)) / 100) : gold;
}
// Days the treasury lasts at the current balance, or Infinity while it grows.
function daysLeft22() {
  const n = net();
  return n >= 0 ? Infinity : Math.floor(S.gold / -n);
}
// The least valuable companion leaves first: lowest tier, then lowest wage and
// experience. A merchant who earns more than he costs stays to the last.
function leastValued22() {
  const value = u => {
    const d = D(u);
    return d.tier * 100 + upkeep(u) * 2 + (u.xp || 0) + ((d.trade || 0) > upkeep(u) ? 500 : 0);
  };
  return forces()
    .flatMap(g => g.map(u => ({ g, u })))
    .filter(p => p.u !== S.army[0])
    .sort((a, b) => value(a.u) - value(b.u))[0];
}
// First unpaid dawn only warns. Each further unpaid dawn in a row costs one
// companion. Any fully paid dawn restores morale.
function payDay22() {
  const paid = income(),
    cost = payroll();
  S.gold += paid;
  if (S.gold >= cost) {
    S.gold -= cost;
    S.unpaid22 = 0;
  } else {
    S.gold = 0;
    S.unpaid22 = (S.unpaid22 || 0) + 1;
    S.alarm22 = true;
    let gone = S.unpaid22 > 1 && leastValued22();
    if (gone) {
      gone.g.splice(gone.g.indexOf(gone.u), 1);
      const loc = keeps.find(i => S.forts[i] === gone.g);
      S.news.push('Нет жалованья. ' + desert(gone.u, loc === undefined ? S.pos : loc));
    } else
      S.news.push(
        'Казна пуста, жалованье выплачено не полностью. Если завтра платить будет нечем, уйдёт самый слабый боец.'
      );
  }
  S.change = paid - cost;
  const left = daysLeft22();
  if (S.unpaid22 === 0 && left <= upkeep22.warnDays) {
    S.alarm22 = true;
    S.news.push('Дней до пустой казны · ' + left + '. Нужны победы или меньший отряд.');
  }
}
// After the night: show the treasury when money is about to run out.
function upkeepAlarm22() {
  if (!S.alarm22) return;
  S.alarm22 = false;
  if (S.attack === -1 && active()) budget();
}
function balanceLine22() {
  const inc = income(),
    cost = payroll(),
    n = inc - cost;
  return (
    '<b class="plus">+' +
    inc +
    '</b> доход / <b class="dangerText">−' +
    cost +
    '</b> содержание = <b class="' +
    (n < 0 ? 'dangerText' : 'plus') +
    '">' +
    sign(n) +
    '</b> в день'
  );
}
function dayLine22() {
  return '<p class="jNews">' + balanceLine22() + '</p>';
}
function ledger22() {
  const sum = landSum(),
    lands = landYield22(sum),
    trade = trade22(),
    wages = forces().reduce((a, v) => a + wage(v), 0),
    thrift = thrift22(),
    food = rations22(),
    n = net(),
    left = S.gold + n,
    days = daysLeft22(),
    row = (label, value, cl) => '<p class="row">' + label + ' <b class="' + cl + '">' + value + '</b></p>';
  return (
    '<div class="panel"><p class="center">' +
    balanceLine22() +
    '</p>' +
    row('Доход с земель', '+' + lands, 'plus') +
    (lands < sum
      ? '<small>Земли приносят ' + sum + '. С каждой новой землёй в казну доходит меньше.</small>'
      : '') +
    (trade ? row('Торговля', '+' + trade, 'plus') : '') +
    row('Жалованье', '−' + paidWages22(wages), 'dangerText') +
    (thrift ? row('Бережливость', '−' + thrift + '%', 'plus') : '') +
    (food ? row('Провиант', '−' + food, 'dangerText') : '') +
    '<small>Первые трое в отряде едят бесплатно. Каждый следующий обходится дороже.</small>' +
    '<div class="row">К утру <b class="gold">' +
    S.gold +
    ' → ' +
    Math.max(0, left) +
    '</b></div></div>' +
    (left < 0
      ? '<p class="dangerText">Не хватает денег. В первую ночь бойцы будут роптать, а в каждую следующую без жалованья уйдёт самый слабый.</p>'
      : days <= upkeep22.warnDays + 1
        ? '<p class="dangerText">Дней до пустой казны · ' + days + '. Нужны победы.</p>'
        : n < 0
          ? '<p class="hint">Содержание больше дохода. Победы и захваченные земли пополняют казну.</p>'
          : '')
  );
}
