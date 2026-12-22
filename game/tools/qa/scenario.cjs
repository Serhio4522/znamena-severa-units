#!/usr/bin/env node
// Goal-directed playthrough bot: plays whole campaigns through real taps plus the game's own
// functions. Covers setup, escort, travel, battles (auto, manual, auto toggled on and off mid-battle),
// haste (turn passed to an ally), berserker extra turns, pause and Android back in battle, hiring,
// roster drags, infirmary, side screens, the Northern Trail, reloads with save comparison.
// Usage: node tools/qa/scenario.cjs [campaigns=4] [seed=1]   env: SPEED=6
// Output: work/qa/scenario-<seed>.json
const { launch, openGame, sleep, rng, problems, shot, quickStart, continueGame, tapButton, KEY } = require('./lib.cjs');
const CAMPAIGNS = +(process.argv[2] || 4);
const SEED = +(process.argv[3] || 1);
const SPEED = +(process.env.SPEED || 6);
const { rnd, pick } = rng(SEED);
const P = problems('scenario-' + SEED);
const stats = { battles: 0, manual: 0, autoToggles: 0, pauses: 0, backInBattle: 0, haste: 0, hasteBonus: 0, berserkBonus: 0, northStages: 0, reloads: 0, campaigns: [] };
let log = [], shotN = 0;
const rec = (kind, msg, extra = {}) => P.record(kind, msg, { recent: log.slice(-15), ...extra });

async function run(page, label, fn, ...args) {
  log.push(label);
  try {
    return await Promise.race([page.evaluate(fn, ...args), sleep(20000).then(() => { throw new Error('timeout 20s in ' + label); })]);
  } catch (e) {
    const r = rec('exception', e.message.split('\n')[0] + ' [' + label + ']', { stack: e.message });
    if (r) await snap(page, r);
    return undefined;
  }
}
async function snap(page, r) {
  try {
    r.save = (await page.evaluate(k => localStorage.getItem(k), KEY)) || '';
    if (r.save.length > 20000) r.save = r.save.slice(0, 20000) + '...';
    r.shot = await shot(page, 'scn' + SEED + '-' + ++shotN);
  } catch (e) {}
}
const st = page => page.evaluate(() => ({ day: S.day, pos: S.pos, gold: S.gold, steps: S.steps, army: S.army.map(u => u.id + ':' + u.hp).join(','), attack: S.attack, end: S.end, B: !!B, round: B && B.round, turn: B && B.turn, auto, locked, travel: !!travel, title: shell.title, paused: gameClock.paused, sheet: overlay.hidden ? null : (document.querySelector('#sheet h1') || {}).textContent, lang: gameLang })).catch(() => null);

async function collect(page) {
  const errs = await page.evaluate(() => window.__errs.splice(0)).catch(() => []);
  for (const e of errs.concat(page.__errors.splice(0))) { const r = rec(e.type || 'exception', e.msg + (e.line ? ' @' + e.line : ''), { stack: e.stack, state: await st(page) }); if (r) await snap(page, r); }
  const inv = await page.evaluate(() => {
    const o = [];
    const chk = (v, n) => { if (typeof v !== 'number' || !isFinite(v)) o.push('NaN ' + n); };
    chk(S.gold, 'gold'); chk(S.steps, 'steps'); chk(S.day, 'day');
    for (const g of [S.army, S.reserve, ...S.forts]) for (const u of g) { chk(u.hp, 'hp ' + u.id); if (u.hp > maxhp(u)) o.push('hp>max ' + u.id + ' ' + u.hp + '/' + maxhp(u)); if (u.hp <= 0 && !u.wounded) o.push('dead unit kept in group ' + u.id); }
    if (S.army.length > 8 || S.reserve.length > 8 || S.forts.some(f => f.length > 8)) o.push('group over capacity');
    if (gameClock.paused && !shell.title && overlay.hidden && !document.querySelector('.overlayGhost')) o.push('game clock frozen with no title, pause or dialog');
    if (B && B.bonusAction && B.started && !onField(actor())) o.push('bonus action on a fighter off the field');
    const t = document.body.innerText;
    const m = t.match(/.{0,25}(NaN|undefined|\[object Object\]).{0,25}/); if (m) o.push('bad text: ' + m[0]);
    const clean = t.split(S.nick || '@@').join('').replace(/Русский|Български/g, '');
    if (gameLang === 'en') { const c = clean.match(/.{0,25}[А-Яа-яЁё].{0,25}/); if (c) o.push('untranslated(en): ' + c[0]); }
    if (gameLang === 'bg') { const c = clean.match(/.{0,25}[ыэёЫЭЁ].{0,25}/); if (c) o.push('untranslated(bg): ' + c[0]); }
    return o;
  }).catch(e => ['probe failed ' + e.message]);
  for (const m of inv) { const r = rec('invariant', m, { detail: m, state: await st(page) }); if (r) await snap(page, r); }
}

async function battle(page, manual) {
  stats.battles++; if (manual) stats.manual++;
  let lastSig = '', same = 0;
  for (let n = 0; n < 1200; n++) {
    const s = await page.evaluate(() => ({ B: !!B, ready: ready(), auto, locked, overlay: !overlay.hidden, pause: shell.pause, title: shell.title, sig: B && B.round + ':' + B.turn + ':' + locked, bonus: B && B.bonusAction ? (B.bonusAction.boost ? 'haste' : 'rage') : null, skill: B && actor().skill, cd: B && actor().cd, h: (document.querySelector('#sheet h1') || {}).textContent })).catch(() => ({ B: false }));
    if (!s.B) return true;
    if (s.sig === lastSig && !s.overlay) { if (++same > 250) break; } else { same = 0; lastSig = s.sig; }
    if (s.bonus && s.sig !== page.__bonusSig) { page.__bonusSig = s.sig; if (s.bonus === 'haste') stats.hasteBonus++; else stats.berserkBonus++; }
    if (s.title) { await run(page, 'titleContinue', () => titleContinue()); continue; }
    if (s.overlay) {
      if (s.pause) { if (!(await tapButton(page, /closePause\(\)/, log))) await run(page, 'closePause', () => closePause()); }
      else if (!(await tapButton(page, /resume\(\)|Остаться|Вернуться|pauseMenu\(\)/, log))) await run(page, 'hide/resume', () => { if (B) resume(); else hide(); });
      await sleep(40);
      continue;
    }
    const r0 = rnd();
    // pause / back button / auto toggling at random moments, also while an animation is running
    if (r0 < 0.015) { stats.pauses++; log.push('pause'); await run(page, 'pauseGame', () => pauseGame()); await sleep(60); continue; }
    if (r0 < 0.025) { stats.backInBattle++; log.push('android back'); await run(page, 'backAction', () => backAction()); await sleep(60); continue; }
    if (r0 < 0.04 && n > 3) { stats.autoToggles++; await tapButton(page, /autoMode\(\)/, log) || (await run(page, 'autoMode', () => autoMode())); await sleep(40); continue; }
    if (!manual && !s.auto) { stats.autoToggles++; await tapButton(page, /autoMode\(\)/, log) || (await run(page, 'autoMode', () => autoMode())); continue; }
    if (manual && s.auto && rnd() < 0.3) { stats.autoToggles++; await tapButton(page, /autoMode\(\)/, log); continue; }
    if (manual && s.ready) {
      const r = rnd();
      if (s.skill === 'haste' && !s.cd && r < 0.5) {
        // pass the turn to an ally: arm the skill, then tap the ally tile like a player
        await tapButton(page, /special\(\)/, log) || (await run(page, 'special', () => special()));
        const idx = await page.evaluate(() => { if (!skill) return -1; const t = hasteTargets(B, actor()); return t.length ? all(B).indexOf(t[Math.floor(Math.random() * t.length)]) : -1; });
        if (idx >= 0) { stats.haste++; if (!(await tapButton(page, new RegExp('tapUnit\\(' + idx + '\\)'), log))) await run(page, 'tapUnit ally', i => tapUnit(i), idx); }
      } else if (r < 0.05) await run(page, 'holdPosition', () => holdPosition());
      else if (r < 0.1) await tapButton(page, /special\(\)/, log);
      else if (r < 0.13) {
        const p = await page.evaluate(() => { const e = [...document.querySelectorAll('[data-fighter]')].pop(); if (!e) return null; const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2 }; });
        if (p) { log.push('hold fighter'); await page.touchscreen.touchStart(p.x, p.y); await sleep(400); await page.touchscreen.touchEnd(); }
      } else if (r < 0.16) await tapButton(page, /stepTo\(/, log);
      else {
        const idx = await page.evaluate(() => { const c = choose(B); if (!c[0]) return -1; return all(B).indexOf(c[0]); });
        if (idx >= 0 && !(await tapButton(page, new RegExp('tapUnit\\(' + idx + '\\)'), log))) await run(page, 'play choose', () => { if (ready()) play(...choose(B)); });
        else if (idx < 0) await run(page, 'play choose', () => { if (ready()) play(...choose(B)); });
      }
    }
    await sleep(50);
    if (n % 40 === 0) await collect(page);
  }
  const r = rec('stuck', 'battle did not finish (manual=' + manual + ')', { state: await st(page) });
  if (r) await snap(page, r);
  await run(page, 'force finish', () => { if (B) { if (shell.pause) closePause(); for (const f of B.foes) f.hp = 0; finish(true); } });
  return false;
}

async function handleDialog(page) {
  const h = await page.evaluate(() => overlay.hidden ? null : { h: (document.querySelector('#sheet h1') || {}).textContent, btns: [...document.querySelectorAll('#sheet button')].map(b => b.getAttribute('onclick') || '') });
  if (!h) return false;
  const on = h.btns.join(' ');
  if (/chooseEscort22/.test(on)) return tapButton(page, /chooseEscort22/, log);
  if (/defend\(\)/.test(on)) return tapButton(page, rnd() < 0.8 || !/yieldSite/.test(on) ? /defend\(\)/ : /yieldSite\(\)/, log);
  if (/post\(\)/.test(on)) { if (rnd() < 0.3 && /army\(\)/.test(on)) return tapButton(page, /army\(\)/, log); return tapButton(page, /post\(\)/, log); }
  if (/lootPick\(-1\)/.test(on)) return tapButton(page, /lootPick\(-1\)/, log);
  if (/lootPick\(/.test(on)) return tapButton(page, /lootPick\(/, log);
  if (await page.evaluate(() => !!S.end)) return 'ending';
  if (/launch\(\)/.test(on)) return 'setup';
  if (/nextDay\(\)/.test(on)) return tapButton(page, /nextDay\(\)/, log);
  if (/lose\(\)/.test(on)) return tapButton(page, /lose\(\)/, log);
  if (/go\(/.test(on) && rnd() < 0.85) return tapButton(page, /go\(/, log);
  if (rnd() < 0.3) { log.push('back on dialog'); await run(page, 'backAction', () => backAction()); return true; }
  await run(page, 'hide', () => { const b = [...document.querySelectorAll('#sheet button')].find(b => /hide\(\)|post\(\)|resume\(\)|closePause|army\(\)|Назад|Продолжить|Back|Continue/.test((b.getAttribute('onclick') || '') + b.textContent)); if (b) b.click(); else hide(); });
  return true;
}

async function sideTrip(page) {
  const r = rnd();
  if (r < 0.15) {
    await tapButton(page, /army\(\)/, log); await sleep(120);
    await tapButton(page, /buy\(/, log); await sleep(100);
    const pts = await page.evaluate(() => [...document.querySelectorAll('.seat')].map(e => { const r = e.getBoundingClientRect(); return { x: r.x + r.width / 2, y: r.y + r.height / 2, f: e.classList.contains('filled') }; }));
    const from = pts.filter(p => p.f);
    if (from.length && pts.length) { const a = pick(from), b = pick(pts); log.push('drag seat'); await page.touchscreen.touchStart(a.x, a.y); for (let i = 1; i <= 8; i++) { await page.touchscreen.touchMove(a.x + ((b.x - a.x) * i) / 8, a.y + ((b.y - a.y) * i) / 8); await sleep(15); } await page.touchscreen.touchEnd(); await sleep(100); }
    const g = await page.evaluate(() => { const a = document.querySelector('.packToken'), b = document.querySelector('[data-gear-target="portrait"]') || document.querySelector('.heroDrop'); if (!a || !b) return null; const r1 = a.getBoundingClientRect(), r2 = b.getBoundingClientRect(); return [r1.x + r1.width / 2, r1.y + r1.height / 2, r2.x + r2.width / 2, r2.y + r2.height / 2]; });
    if (g) { log.push('drag gear'); await page.touchscreen.touchStart(g[0], g[1]); for (let i = 1; i <= 8; i++) { await page.touchscreen.touchMove(g[0] + ((g[2] - g[0]) * i) / 8, g[1] + ((g[3] - g[1]) * i) / 8); await sleep(15); } await page.touchscreen.touchEnd(); }
    await run(page, 'hide', () => hide());
  } else if (r < 0.25) {
    await run(page, 'infirmary', () => { if (hasInfirmary()) infirmary(); });
    await tapButton(page, /treat\(/, log); await tapButton(page, /apothecary\(\)/, log); await tapButton(page, /buyBrew\(/, log); await tapButton(page, /openTonics\(\)/, log);
    await run(page, 'hide', () => hide());
  } else if (r < 0.35) {
    for (const f of ['overview()', 'rivals()', 'quest()', 'menu()', 'budget()', 'castles()', 'how()', 'book22()', 'lastExperience()', 'memorial()', 'tree()', 'squadTools()', "openSettings('pause')", 'about()', 'pauseGame()']) { await run(page, f, s => eval(s), f); await sleep(30); await collect(page); }
    await run(page, 'hide', () => hide());
  } else if (r < 0.4) {
    await run(page, 'tree', () => tree()); await tapButton(page, /learn\(|retrain|career|branch/, log); await tapButton(page, /upgrade\(|promote/, log); await collect(page); await run(page, 'hide', () => hide());
  } else if (r < 0.43) {
    await run(page, 'practice', () => { if (S.attack === -1 && !S.escort22) practice22(34); });
    if (await page.evaluate(() => !!B)) await battle(page, rnd() < 0.6);
    await run(page, 'hide', () => hide());
  } else if (r < 0.45) {
    const [w, h] = pick([[320, 568], [360, 640], [915, 412], [412, 1400], [280, 653]]);
    log.push('resize ' + w + 'x' + h);
    await page.setViewport({ width: w, height: h, isMobile: true, hasTouch: true, isLandscape: w > h }); await sleep(200); await collect(page);
    await page.setViewport({ width: 412, height: 915, isMobile: true, hasTouch: true });
  } else if (r < 0.5) {
    // Northern Trail, if open here
    const can = await page.evaluate(() => typeof northButton === 'function' && !!northButton());
    if (can) {
      await run(page, 'northPanel', () => northPanel());
      if (await tapButton(page, /startNorth\(\)/, log)) { stats.northStages++; if (await page.evaluate(() => !!B)) await battle(page, rnd() < 0.5); }
      await tapButton(page, /takeNorthGuard\(\)/, log);
      await run(page, 'hide', () => hide());
    }
  }
}

async function campaign(browser, c) {
  const lang = pick(['ru', 'en', 'bg']);
  let page = await openGame(browser, { lang: lang + '-XX', storage: {}, speed: SPEED, errors: [] });
  log = ['campaign ' + c + ' lang ' + lang];
  const role = c % 4, hard = rnd() < 0.4;
  await quickStart(page, { role, hard, nick: pick(['Тест', 'Hero', 'Длинноеимягероя']), escort: false });
  const god = c % 2 === 1;
  if (god) await run(page, 'god army', () => { if (S.escort22) chooseEscort22(escortChoices22()[0]); hide(); const ids = S.role === 2 ? ['grave', 'grave', 'shroud', 'shroud', 'wisp'] : ['knight', 'prelate', 'peasant', 'merchant', 'bastion', 'sniper', 'healer']; for (const id of ids) if (jobs[id] && suits(S.role, id) && S.army.length < 8) S.army.push(unit(id)); S.gold += 1500; save(); redraw(); });
  log.push('god=' + god);
  let lastDay = 0, sameDay = 0, it;
  for (it = 0; it < 1500; it++) {
    await collect(page);
    const s = await st(page);
    if (!s) { rec('stuck', 'page unresponsive'); break; }
    if (s.end) break;
    if (s.day === lastDay) sameDay++; else { sameDay = 0; lastDay = s.day; }
    if (sameDay > 120) { const r = rec('stuck', 'day does not advance for 120 iterations', { state: s }); if (r) await snap(page, r); await run(page, 'force nextDay', () => { hide(); S.steps = 0; checkLoss(); }); sameDay = 0; }
    if (s.title) { await run(page, 'titleContinue', () => titleContinue()); continue; }
    if (s.B) { await battle(page, rnd() < 0.4); continue; }
    if (s.travel) { if (rnd() < 0.05) await tapButton(page, /haltWalk/, log); await sleep(120); continue; }
    if (s.sheet) { const h = await handleDialog(page); if (h === 'ending') break; if (h === 'setup') { rec('stuck', 'setup screen still open (launch failed)', { state: s }); break; } continue; }
    if (rnd() < 0.25) { await sideTrip(page); continue; }
    if (rnd() < 0.02) {
      stats.reloads++;
      const before = await st(page);
      await page.close();
      page = await openGame(browser, { lang: lang + '-XX', storage: null, speed: SPEED, errors: [] });
      await continueGame(page);
      const after = await st(page);
      for (const k of ['day', 'pos', 'gold', 'army', 'steps', 'end', 'B']) if (before[k] !== after[k]) rec('save', 'reload changed ' + k, { before, after });
      continue;
    }
    const target = await page.evaluate(r => {
      const opts = near[S.pos].concat(S.road ? [S.road.a, S.road.b] : []).filter(i => S.chart[i] && route(i) && route(i).length > 1);
      if (!opts.length || !S.steps) return null;
      const wins = i => { try { const ids = roster(i); if (!ids.length) return true; const b = forge(JSON.parse(JSON.stringify(S.army)), ids, i, atBot(i), 'march'); return simulate(b); } catch (e) { return false; } };
      const hero = S.army[0], weak = hero.hp < maxhp(hero) * 0.5;
      const safe = opts.filter(i => !hostile(i)), good = opts.filter(i => hostile(i) && !weak && wins(i));
      const list = good.length && r < 0.7 ? good : safe.length ? safe : r < 0.2 ? opts : [];
      return list.length ? list[Math.floor(r * 997) % list.length] : null;
    }, rnd());
    if (await page.evaluate(() => hasInfirmary() && S.army.some(u => u.hp < maxhp(u) * 0.7) && S.gold > 20)) { await run(page, 'infirmary', () => infirmary()); await tapButton(page, /treat\(-1\)/, log); await tapButton(page, /treat\(/, log); await run(page, 'hide', () => hide()); }
    if (await page.evaluate(() => firstOffer() && S.gold > 120)) { await run(page, 'hire', () => hire()); await tapButton(page, /buy\(/, log); await run(page, 'hide', () => hide()); }
    if (target == null || rnd() < 0.08) { await tapButton(page, /rest\(\)/, log); await tapButton(page, /nextDay\(\)|lose\(\)/, log); continue; }
    await run(page, 'centerOn ' + target, i => centerOn(i), target);
    if (!(await tapButton(page, new RegExp('visit\\(' + target + '\\)'), log))) await run(page, 'visit ' + target, i => visit(i), target);
    if (!(await tapButton(page, new RegExp('go\\(' + target + '\\)'), log))) await run(page, 'hide', () => hide());
  }
  const fin = await page.evaluate(() => ({ day: S.day, end: S.end, held: S.held.filter(Boolean).length, gold: S.gold, army: S.army.length, bots: S.bots.filter(b => !b.out).length })).catch(() => null);
  stats.campaigns.push({ c, role, hard, god, lang, iterations: it, ...fin });
  console.log('campaign', c, JSON.stringify(stats.campaigns.at(-1)));
  await collect(page);
  await page.close();
}

(async () => {
  const browser = await launch();
  try { for (let c = 0; c < CAMPAIGNS; c++) await campaign(browser, c + SEED * 10); }
  finally { P.write({ stats }); console.log(JSON.stringify(stats)); await browser.close(); }
})();
