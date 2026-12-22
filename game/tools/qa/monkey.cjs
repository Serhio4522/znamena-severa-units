#!/usr/bin/env node
// Random-tapping monkey bot. Taps, long presses, double taps, drags, resizes, reloads and the
// Android back button (backAction(), the function the Capacitor backButton listener calls).
// Usage: node tools/qa/monkey.cjs [steps=3000] [seed=1]   env: SPEED=4 LANGS=ru,en,bg EPISODE=700
// Output: work/qa/monkey-<seed>.json, work/qa/shots/monkey<seed>-<n>.png
const { launch, openGame, sleep, rng, problems, shot, KEY } = require('./lib.cjs');
const STEPS = +(process.argv[2] || 3000);
const SEED = +(process.argv[3] || 1);
const SPEED = +(process.env.SPEED || 4);
const LANGS = (process.env.LANGS || 'ru,en,bg').split(',');
const EPISODE = +(process.env.EPISODE || 700);
const { rnd, pick } = rng(SEED);
const P = problems('monkey-' + SEED);
let actions = [], shotN = 0, globalStep = 0;

const PROBE = () => {
  const out = { cands: [], inv: [] };
  const sh = document.getElementById('sheet');
  if (sh && !overlay.hidden && sh.scrollHeight > sh.clientHeight + 4 && Math.random() < 0.5)
    sh.scrollTop = Math.random() < 0.5 ? sh.scrollHeight : Math.random() * sh.scrollHeight;
  const vis = el => {
    const r = el.getBoundingClientRect();
    if (r.width < 2 || r.height < 2) return null;
    const cx = r.x + r.width / 2, cy = r.y + r.height / 2;
    if (cx < 0 || cy < 0 || cx > innerWidth || cy > innerHeight) return null;
    const top = document.elementFromPoint(cx, cy);
    if (!top || !(el === top || el.contains(top))) return null;
    return { x: cx, y: cy, w: r.width, h: r.height };
  };
  const sel = 'button,[onclick],[data-fighter],.seat,.packToken,.heroDrop,input[type=range],input[type=checkbox],.dot,#splash';
  const seen = new Set();
  for (const el of document.querySelectorAll(sel)) {
    if (seen.has(el) || el.disabled) continue;
    seen.add(el);
    const v = vis(el);
    if (!v) continue;
    out.cands.push({ ...v, t: (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 40), on: (el.getAttribute('onclick') || '').slice(0, 60), cls: typeof el.className === 'string' ? el.className.slice(0, 40) : '', tag: el.tagName, drag: !!el.closest('.seat,.packToken,.heroDrop'), id: el.id });
  }
  try {
    const num = (v, n) => { if (typeof v !== 'number' || !isFinite(v)) out.inv.push('NaN/invalid ' + n + '=' + v); };
    num(S.gold, 'S.gold'); num(S.day, 'S.day'); num(S.steps, 'S.steps');
    if (S.steps < 0) out.inv.push('negative steps ' + S.steps);
    const groups = [S.army, S.reserve, ...(S.forts || [])];
    groups.forEach((g, gi) => (g || []).forEach(u => {
      if (!u || !u.id) { out.inv.push('broken unit in group ' + gi); return; }
      if (typeof u.hp !== 'number' || !isFinite(u.hp)) out.inv.push('unit hp NaN ' + u.id + ' g' + gi);
      try { if (u.hp > maxhp(u)) out.inv.push('hp>max ' + u.id + ' ' + u.hp + '/' + maxhp(u)); } catch (e) {}
      if (!jobs[u.id]) out.inv.push('unknown unit id ' + u.id);
    }));
    if (S.army.length > 8) out.inv.push('army >8: ' + S.army.length);
    if (S.reserve && S.reserve.length > 8) out.inv.push('reserve >8: ' + S.reserve.length);
    (S.forts || []).forEach((f, i) => { if (f.length > 8) out.inv.push('fort ' + i + ' >8: ' + f.length); });
    if (B) {
      for (const u of B.team.concat(B.foes)) if (typeof u.hp !== 'number' || !isFinite(u.hp)) out.inv.push('battle hp NaN ' + u.id);
      if (document.getElementById('battle').hidden && overlay.hidden && !S.end && !shell.title && !shell.splash) out.inv.push('B exists but battle screen hidden');
      if (B.bonusAction && B.started && !onField(actor())) out.inv.push('bonus action on a fighter off the field');
    }
    if (gameClock.paused && !shell.title && !shell.splash && overlay.hidden && !document.querySelector('.overlayGhost')) out.inv.push('game clock frozen with no title, pause or dialog');
    const txt = (document.body.innerText || '');
    if (/NaN|undefined|\[object/.test(txt)) out.inv.push('bad text: ' + (txt.match(/.{0,30}(NaN|undefined|\[object).{0,30}/) || [''])[0].replace(/\n/g, ' '));
    const nick = S.nick || '@@none@@';
    const clean = txt.split(nick).join('').replace(/Русский|Български/g, '');
    if (gameLang === 'en') { const m = clean.match(/[^\n]{0,20}[А-Яа-яЁё]+[^\n]{0,20}/); if (m) out.inv.push('untranslated(en): ' + m[0]); }
    if (gameLang === 'bg') { const m = clean.match(/[^\n]{0,20}[ыэёЫЭЁ][^\n]{0,20}/); if (m) out.inv.push('untranslated(bg): ' + m[0]); }
  } catch (e) { out.inv.push('probe exception ' + e.message); }
  out.state = (() => { try { return { day: S.day, pos: S.pos, gold: S.gold, army: S.army.map(u => u.id + ':' + u.hp).join(','), steps: S.steps, attack: S.attack, end: S.end, intro: !!S.intro, lang: gameLang, battle: !!B, round: B && B.round, turn: B && B.turn, auto, locked, travel: !!travel, overlay: !overlay.hidden, title: shell.title, splash: shell.splash, pause: shell.pause, paused: gameClock.paused, draft: typeof draft !== 'undefined' && !!draft, sheet: (document.querySelector('#sheet h1') || {}).textContent }; } catch (e) { return { err: String(e) }; } })();
  out.errs = window.__errs.splice(0);
  return out;
};

async function snapshot(page, rec) {
  try {
    rec.save = (await page.evaluate(k => localStorage.getItem(k), KEY)) || '';
    if (rec.save.length > 20000) rec.save = rec.save.slice(0, 20000) + '...';
    rec.shot = await shot(page, 'monkey' + SEED + '-' + ++shotN);
  } catch (e) {}
}

// The monkey cannot type: fill the nickname whenever the setup sheet is open.
async function fillSetup(page) {
  const open = await page.evaluate(() => typeof draft !== 'undefined' && !!draft && !!document.getElementById('nickname') && !document.getElementById('nickname').value);
  if (!open) return;
  const l = pick(LANGS);
  const nick = pick(['Тест', 'Hero', 'Ёжик 42', 'АААААААААААААААА', '<b>x</b>', 'Ω']);
  const switchLang = rnd() < 0.5;
  await page.evaluate((l, n, sw) => {
    if (sw) setSeveraLanguage(l);
    const i = document.getElementById('nickname');
    if (i) { i.value = n; i.dispatchEvent(new Event('input')); }
  }, l, nick, switchLang);
  actions.push('setup lang=' + l + ' nick=' + nick);
}

async function step(page) {
  const pr = await Promise.race([page.evaluate(PROBE), sleep(15000).then(() => null)]);
  if (!pr) { P.record('hang', 'probe timed out (main thread busy >15s)', { lastActions: actions.slice(-12) }); return 'reload'; }
  for (const e of pr.errs) { const r = P.record('exception', e.msg + ' @' + e.line, { stack: e.stack, state: pr.state, step: globalStep, lastActions: actions.slice(-12) }); if (r) await snapshot(page, r); }
  for (const e of page.__errors.splice(0)) { const r = P.record(e.type, e.msg, { stack: e.stack, state: pr.state, step: globalStep, lastActions: actions.slice(-12) }); if (r) await snapshot(page, r); }
  for (const m of pr.inv) { const r = P.record('invariant', m, { state: pr.state, step: globalStep, lastActions: actions.slice(-12) }); if (r) await snapshot(page, r); }
  const s = pr.state;
  if (!pr.cands.length) {
    page.__noCands = (page.__noCands || 0) + 1;
    if (page.__noCands > 25) { const r = P.record('stuck', 'no tappable element for 25 steps', { state: s, lastActions: actions.slice(-12) }); if (r) await snapshot(page, r); page.__noCands = 0; return 'reload'; }
  } else page.__noCands = 0;
  // battle progress watchdog: same round/turn with the overlay closed and the clock running
  if (s.battle && !s.overlay && !s.title && !s.paused) {
    const sig = s.round + ':' + s.turn + ':' + s.locked;
    if (sig === page.__bsig) page.__bsame = (page.__bsame || 0) + 1; else { page.__bsig = sig; page.__bsame = 0; }
    if (page.__bsame > 150) { const r = P.record('stuck', 'battle turn does not advance for 150 steps (locked=' + s.locked + ' auto=' + s.auto + ')', { state: s, lastActions: actions.slice(-12) }); if (r) await snapshot(page, r); page.__bsame = 0; }
  }
  if (s.draft) await fillSetup(page);
  const x = rnd();
  if (x < 0.004) { actions.push('reload'); return 'reload-keep'; }
  if (x < 0.010) {
    const sizes = [[412, 915], [320, 568], [360, 640], [915, 412], [412, 1400], [280, 653], [768, 1024]];
    const [w, h] = pick(sizes);
    actions.push('resize ' + w + 'x' + h);
    await page.setViewport({ width: w, height: h, isMobile: true, hasTouch: true, isLandscape: w > h });
    await sleep(150);
    if (rnd() < 0.5) { await sleep(50); await page.setViewport({ width: 412, height: 915, isMobile: true, hasTouch: true }); actions.push('resize back'); }
    return;
  }
  if (x < 0.035) { actions.push('android back'); await page.evaluate(() => backAction()); await sleep(60); return; }
  if (x < 0.038) { actions.push('app hidden/visible'); await page.evaluate(() => { Object.defineProperty(document, 'hidden', { configurable: true, get: () => true }); document.dispatchEvent(new Event('visibilitychange')); delete document.hidden; document.dispatchEvent(new Event('visibilitychange')); }); return; }
  // destructive actions are rare, except «Новый поход» on a title without a campaign
  const fresh = s.intro && s.title;
  let cands = pr.cands.filter(c => !/exitApp\(\)/.test(c.on) && !(/beginNewCampaign\(\)|restart\(\)|lose\(\)|titleNew\(\)/.test(c.on) && !(fresh && /titleNew/.test(c.on)) && rnd() < 0.9) && c.id !== 'nickname');
  if (!cands.length) { await sleep(100); return; }
  const dragables = cands.filter(c => c.drag);
  if (dragables.length && rnd() < 0.3) {
    const a = pick(dragables), b = pick(cands.filter(c => c.drag || /seat|heroDrop|pack/.test(c.cls)).concat(dragables));
    actions.push('drag ' + a.t + ' -> ' + b.t);
    await page.touchscreen.touchStart(a.x, a.y);
    for (let i = 1; i <= 6; i++) { await page.touchscreen.touchMove(a.x + ((b.x - a.x) * i) / 6, a.y + ((b.y - a.y) * i) / 6); await sleep(16); }
    await page.touchscreen.touchEnd();
    await sleep(60);
    return;
  }
  const weighted = [];
  for (const c of cands) {
    const w = /go\(|nextDay|rest\(|post\(|autoMode|defend|hire|launch|tapUnit|holdPosition|special|army\(|lootPick|chooseEscort|buy|titleContinue|selectRole|closePause|startNorth|splash/.test(c.on + ' ' + c.id) ? 4 : /visit\(/.test(c.on) ? 3 : 1;
    for (let i = 0; i < w; i++) weighted.push(c);
  }
  const c = pick(weighted);
  const label = c.tag + ' "' + c.t + '" ' + c.on;
  if (rnd() < 0.08) { actions.push('hold ' + label); await page.touchscreen.touchStart(c.x, c.y); await sleep(650 / Math.min(SPEED, 2)); await page.touchscreen.touchEnd(); }
  else if (rnd() < 0.04) { actions.push('double ' + label); await page.touchscreen.tap(c.x, c.y); await page.touchscreen.tap(c.x, c.y); }
  else { actions.push('tap ' + label); await page.touchscreen.tap(c.x, c.y); }
  if (actions.length > 60) actions = actions.slice(-30);
  await sleep(40 + rnd() * 120);
}

const snap = page => page.evaluate(() => JSON.stringify({ day: S.day, pos: S.pos, gold: S.gold, n: S.army.length, B: !!B })).catch(() => null);

(async () => {
  const browser = await launch();
  let page = null, lang = pick(LANGS), epSteps = 0, episodes = 0;
  const t0 = Date.now();
  try {
    for (globalStep = 0; globalStep < STEPS; globalStep++) {
      if (!page || epSteps >= EPISODE) {
        if (page) await page.close();
        lang = pick(LANGS) + '-XX';
        page = await openGame(browser, { lang, storage: {}, speed: SPEED, errors: [] });
        epSteps = 0; episodes++;
        actions = ['new episode navigator.language=' + lang];
      }
      epSteps++;
      let r;
      try { r = await step(page); } catch (e) { P.record('bot', e.message, {}); r = 'reload-keep'; }
      if (r === 'reload' || r === 'reload-keep') {
        const before = await snap(page);
        await page.close();
        page = await openGame(browser, { lang, storage: null, speed: SPEED, errors: [] });
        const after = await snap(page);
        if (before && after && before !== after) P.record('save', 'state differs after reload', { before, after, lastActions: actions.slice(-8) });
      }
      if (globalStep % 250 === 0) console.log('step', globalStep, 'episodes', episodes, 'problems', P.map.size, Math.round((Date.now() - t0) / 1000) + 's', await page.evaluate(() => JSON.stringify({ day: S.day, pos: S.pos, gold: S.gold, end: S.end, B: !!B, title: shell.title, held: S.held.filter(Boolean).length, lang: gameLang })).catch(() => null));
    }
  } finally {
    P.write({ steps: STEPS, episodes, seconds: Math.round((Date.now() - t0) / 1000) });
    await browser.close();
  }
})();
