const capacity = 8;
const key = 'zn_severa_campaign_5';
let S,
  B = null,
  sound = true,
  toastId,
  saveOK = true,
  timer,
  auto = false,
  skill = false,
  locked = false;
const strongholds = [0, ...bases];

const landSum = () => sites.reduce((v, s, i) => v + (S.held[i] ? s[3] : 0), 0);
// 6.2.0: diminishing land income plus merchant trade, see campaign/262-upkeep.js.
const income = () => economyIncome22(landSum());
const done = () => !!S.baron?.defeated;
const atBot = i => S.bots.findIndex(b => b.pos === i && i >= 0 && !b.out);
const roamAt = i => S.packs.find(p => p.pos === i);
const hostile = i => !!roster(i).length;
const mapHostile = i =>
  visible(i) ? hostile(i) : !S.held[i] && (remember(i) >= 0 || sites[i][4].length > 0);
const rnd = n => Math.floor(Math.random() * n);
