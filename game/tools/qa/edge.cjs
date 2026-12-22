#!/usr/bin/env node
// Edge cases: corrupt saves, storage failures, 7 screen sizes x 3 languages (title, setup, map, roster,
// menu, battle, pause), layout audit, rotation mid-roster and mid-battle, double taps, the Android
// back button in every state, auto-battle toggling, pause/resume, turn passing, berserker extra turn,
// Northern Trail stages. Usage: node tools/qa/edge.cjs  -> work/qa/edge.json + work/qa/shots/edge-*.png
const { KEY, launch, openGame, sleep, quickStart, continueGame, passSplash, problems, shot } = require('./lib.cjs');
const P = problems('edge');
const notes = [];
const note = (name, data) => { notes.push({ name, ...data }); console.log('--', name, JSON.stringify(data).slice(0, 300)); };
const errs = list => list.map(e => e.msg).filter(m => !/favicon/.test(m));
const fail = (name, msg, extra = {}) => P.record('edge', name + ': ' + msg, extra);

const AUDIT = () => {
  const out = { overflow: [], offscreen: [], tiny: [] };
  const vw = innerWidth, vh = innerHeight;
  for (const el of document.querySelectorAll('button, h1, h2, h3, small, b, span, p')) {
    const r = el.getBoundingClientRect(); if (!r.width || !r.height) continue;
    const s = getComputedStyle(el); if (s.visibility === 'hidden' || el.closest('[hidden], .overlayGhost')) continue;
    const txt = (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 40);
    if (el.scrollWidth > el.clientWidth + 2 && s.overflow === 'visible' && s.textOverflow !== 'ellipsis' && el.clientWidth > 0 && txt) out.overflow.push(txt + ' (' + el.scrollWidth + '>' + el.clientWidth + ')');
    if (el.tagName === 'BUTTON') {
      const sc = el.closest('#sheet,#scrollBox,.turns');
      if (!sc && (r.right > vw + 1 || r.bottom > vh + 1 || r.left < -1)) out.offscreen.push(txt + ' @' + Math.round(r.left) + ',' + Math.round(r.top));
      if ((r.width < 30 || r.height < 30) && !el.closest('#scrollBox') && !el.classList.contains('fieldTile')) out.tiny.push((txt || el.getAttribute('onclick') || el.className).slice(0, 30) + ' ' + Math.round(r.width) + 'x' + Math.round(r.height));
    }
  }
  out.overflow = [...new Set(out.overflow)].slice(0, 15); out.tiny = [...new Set(out.tiny)].slice(0, 20); out.offscreen = [...new Set(out.offscreen)].slice(0, 10);
  return out;
};
const ONLY = (process.env.ONLY || '1,2,3,4,5,6,7,8').split(',');
const on = n => ONLY.includes(String(n));
const pageErrs = page => page.evaluate(() => window.__errs.splice(0).map(e => e.msg)).catch(() => []);

(async () => {
  const browser = await launch();
  try {
    // 1. Corrupt or partial saves must land on a fresh setup and keep a recovery copy.
    if (on(1)) for (const [label, blob] of [['empty object', '{}'], ['S null', '{"S":null,"B":null,"sound":true}'], ['garbage', 'not json'], ['S without army', '{"S":{"day":3},"B":null,"sound":true}'], ['truncated', '{"S":{"day":3,"army":[{"id":"hero","hp":5}]']]) {
      const errors = [];
      const page = await openGame(browser, { storage: { [KEY]: blob }, errors });
      await passSplash(page);
      const info = await page.evaluate(k => ({ intro: !!S.intro, title: shell.title, canContinue: hasCampaign(), recovery: localStorage.getItem(k + '_recovery') }), KEY);
      await page.evaluate(() => titleNew()); await sleep(100);
      const setup = await page.evaluate(() => typeof draft !== 'undefined' && !!draft);
      const e = errs(errors).concat(await pageErrs(page));
      note('corrupt save: ' + label, { info, setup, errors: e });
      if (!info.intro || info.canContinue || !setup || info.recovery !== blob || e.length) fail('corrupt save ' + label, JSON.stringify({ info, setup, e }));
      await page.close();
    }
    // valid save without "sound": sound stays on
    if (on(1)) {
      const p0 = await openGame(browser, { storage: {} }); await quickStart(p0);
      const full = JSON.parse(await p0.evaluate(k => localStorage.getItem(k), KEY)); delete full.sound; await p0.close();
      const page = await openGame(browser, { storage: { [KEY]: JSON.stringify(full) } });
      await continueGame(page);
      const s = await page.evaluate(() => ({ sound, intro: !!S.intro }));
      note('save without sound key', s);
      if (!s.sound || s.intro) fail('save without sound', JSON.stringify(s));
      await page.close();
    }
    // 2. Storage that throws on write (quota / disabled) and a getter that throws
    if (on(2)) {
      const errors = [];
      const page = await openGame(browser, { storage: null, errors, init: "Storage.prototype.setItem = function () { throw new DOMException('quota', 'QuotaExceededError') };" });
      await quickStart(page);
      await page.evaluate(() => menu()); await sleep(100);
      const txt = await page.evaluate(() => document.getElementById('sheet').innerText.slice(0, 300));
      const e = errs(errors).concat(await pageErrs(page));
      note('setItem throws', { errors: e, menu: txt.replace(/\n/g, ' | ') });
      if (e.length) fail('setItem throws', e.join('; '));
      await page.close();
      const e2 = [];
      const p2 = await openGame(browser, { storage: null, errors: e2, init: "Object.defineProperty(window, 'localStorage', { get() { throw new DOMException('denied', 'SecurityError') } });" });
      await passSplash(p2);
      const ok = await p2.evaluate(() => { try { titleNew(); return !!draft; } catch (e) { return String(e); } });
      const ee = errs(e2).concat(await pageErrs(p2));
      note('localStorage getter throws', { errors: ee, setup: ok });
      if (ee.length || ok !== true) fail('localStorage getter throws', JSON.stringify({ ee, ok }));
      await p2.close();
    }
    // 3. Screen sizes x languages
    const sizes = [[412, 915], [320, 568], [280, 653], [360, 640], [915, 412], [412, 1400], [768, 1024]];
    if (on(3)) for (const lang of ['ru', 'en', 'bg']) for (const [w, h] of sizes) {
      if (lang !== 'ru' && ![320, 412].includes(w)) continue;
      const errors = [];
      const page = await openGame(browser, { w, h, lang: lang + '-XX', storage: {}, errors });
      const tag = `${lang}-${w}x${h}`;
      const audits = {};
      await passSplash(page); await sleep(200);
      audits.title = await page.evaluate(AUDIT); await shot(page, `edge-${tag}-0title`);
      await page.evaluate(() => titleNew()); await sleep(150);
      audits.setup = await page.evaluate(AUDIT); await shot(page, `edge-${tag}-1setup`);
      await quickStart(page, { role: 1, nick: 'Длинноеимягероя' });
      audits.map = await page.evaluate(AUDIT); await shot(page, `edge-${tag}-2map`);
      await page.evaluate(() => army()); await sleep(250);
      audits.roster = await page.evaluate(AUDIT); await shot(page, `edge-${tag}-3roster`);
      await page.evaluate(() => { hide(); menu(); }); await sleep(100);
      audits.menu = await page.evaluate(AUDIT); await shot(page, `edge-${tag}-4menu`);
      await page.evaluate(() => { hide(); openSettings('pause'); }); await sleep(100);
      audits.settings = await page.evaluate(AUDIT); await shot(page, `edge-${tag}-4settings`);
      await page.evaluate(() => { hide(); practice22(34); }); await sleep(900);
      audits.battle = await page.evaluate(AUDIT); await shot(page, `edge-${tag}-5battle`);
      await page.evaluate(() => pauseGame()); await sleep(150);
      audits.pause = await page.evaluate(AUDIT); await shot(page, `edge-${tag}-6pause`);
      await page.evaluate(() => { closePause(); if (B) leave22(); }); await sleep(200);
      const e = errs(errors).concat(await pageErrs(page));
      note('layout ' + tag, { audits, errors: e });
      if (e.length) fail('layout ' + tag, e.join('; '));
      for (const [k, a] of Object.entries(audits)) if (a.offscreen.length) P.record('layout-offscreen', tag + ' ' + k + ': ' + a.offscreen.join(', '));
      await page.close();
    }
    // 4. Rotation mid-roster and mid-battle
    if (on(4)) {
      const errors = [];
      const page = await openGame(browser, { storage: {}, errors });
      await quickStart(page);
      await page.evaluate(() => army()); await sleep(200);
      await page.setViewport({ width: 915, height: 412, isMobile: true, hasTouch: true, isLandscape: true }); await sleep(300);
      await shot(page, 'edge-rotate-roster');
      await page.setViewport({ width: 412, height: 915, isMobile: true, hasTouch: true }); await sleep(300);
      await page.evaluate(() => { hide(); practice22(35); }); await sleep(800);
      await page.setViewport({ width: 915, height: 412, isMobile: true, hasTouch: true, isLandscape: true }); await sleep(400);
      await shot(page, 'edge-rotate-battle');
      const e = errs(errors).concat(await pageErrs(page));
      note('rotation', { errors: e });
      if (e.length) fail('rotation', e.join('; '));
      await page.close();
    }
    // 5. Double taps on one-shot buttons
    if (on(5)) {
      const errors = [];
      const page = await openGame(browser, { storage: {}, errors });
      await passSplash(page);
      await page.evaluate(() => { titleNew(); const i = document.getElementById('nickname'); i.value = 'Тест'; i.dispatchEvent(new Event('input')); selectRole(0); });
      const r = await page.evaluate(() => { const b = [...document.querySelectorAll('button')].find(b => /launch/.test(b.getAttribute('onclick'))); const x = b.getBoundingClientRect(); return { x: x.x + x.width / 2, y: x.y + x.height / 2 }; });
      await page.touchscreen.tap(r.x, r.y); await page.touchscreen.tap(r.x, r.y); await sleep(200);
      const esc = await page.evaluate(() => { const b = [...document.querySelectorAll('button')].find(b => /chooseEscort22/.test(b.getAttribute('onclick'))); if (!b) return null; const x = b.getBoundingClientRect(); return { x: x.x + x.width / 2, y: x.y + x.height / 2 }; });
      const g0 = await page.evaluate(() => S.gold);
      if (esc) { await page.touchscreen.tap(esc.x, esc.y); await page.touchscreen.tap(esc.x, esc.y); }
      await sleep(300);
      const after = await page.evaluate(() => ({ gold: S.gold, army: S.army.length, overlay: !overlay.hidden, sheet: (document.querySelector('#sheet h1') || {}).textContent }));
      note('double tap launch/escort', { goldBefore: g0, after, errors: errs(errors) });
      if (after.army !== 2) fail('double tap escort', JSON.stringify(after));
      await page.close();
    }
    // 6. Battle control flow: auto on/off mid-battle, pause/resume, Android back, turn passing, rage
    if (on(6)) {
      const errors = [];
      const page = await openGame(browser, { storage: {}, errors, speed: 4 });
      await quickStart(page, { role: 0 });
      const flow = await page.evaluate(async () => {
        const wait = ms => new Promise(r => realTimeout(r, ms));
        const until = async (f, ms = 8000) => { const t = Date.now(); while (Date.now() - t < ms) { if (f()) return true; await wait(30); } return false; };
        const out = {};
        practice22(34);
        juiceIntroEnd21 && juiceIntroEnd21(true);
        out.entered = !!B && !$('battle').hidden && !gameClock.paused;
        // auto on, let it act, auto off mid-animation, the battle must return control to the player
        autoMode();
        await until(() => locked);
        autoMode();
        out.backToManual = await until(() => ready() || (B && actor().foe && !locked) || !B);
        // toggle repeatedly while locked
        for (let i = 0; i < 7; i++) { autoMode(); await wait(20); }
        if (auto) autoMode();
        out.afterSpam = await until(() => !B || ready() || actor().foe);
        // pause during a foe turn / animation, then resume via the button
        pauseGame();
        out.pausedClock = gameClock.paused && shell.pause && !overlay.hidden;
        closePause();
        out.resumed = !gameClock.paused && !shell.pause && overlay.hidden;
        out.progress = await until(() => !B || ready(), 15000);
        // Android back in battle: opens pause; back again closes it
        backAction();
        out.backOpensPause = shell.pause && !overlay.hidden;
        backAction();
        out.backClosesPause = !shell.pause && overlay.hidden && !gameClock.paused;
        // back into settings from pause, then back twice
        pauseGame(); openSettings('pause'); backAction(); out.settingsBack = !overlay.hidden; backAction(); out.settingsBack2 = overlay.hidden && !gameClock.paused;
        // app sent to background during an auto-battle animation must pause the battle
        if (B && !auto) autoMode();
        await until(() => !B || locked);
        if (B) {
          Object.defineProperty(document, 'hidden', { configurable: true, get: () => true });
          document.dispatchEvent(new Event('visibilitychange'));
          delete document.hidden;
          document.dispatchEvent(new Event('visibilitychange'));
          out.backgroundPauses = shell.pause && gameClock.paused;
          closePause();
        }
        // finish on auto
        if (B && !auto) autoMode();
        out.finished = await until(() => !B, 60000);
        return out;
      });
      note('battle flow', { flow, errors: errs(errors).concat(await pageErrs(page)) });
      for (const [k, v] of Object.entries(flow)) if (v !== true) fail('battle flow', k + '=' + v);
      await page.close();
    }
    // 7. Haste: pass the turn to an ally; berserker extra turn after a kill (rules level)
    if (on(7)) {
      const errors = [];
      const page = await openGame(browser, { storage: {}, errors, speed: 4 });
      await quickStart(page, { role: 0 });
      const r = await page.evaluate(async () => {
        const out = {};
        const wait = ms => new Promise(r => realTimeout(r, ms));
        const until = async (f, ms = 8000) => { const t = Date.now(); while (Date.now() - t < ms) { if (f()) return true; await wait(30); } return false; };
        const hasteId = Object.keys(jobs).find(id => jobs[id].skill === 'haste');
        const rageId = Object.keys(jobs).find(id => jobs[id].skill === 'rampage') || Object.keys(jobs).find(id => jobs[id].skill === 'berserk');
        out.ids = [hasteId, rageId];
        if (!hasteId || !rageId) return out;
        hide();
        B = forge(['hero', hasteId, rageId, 'knight', 'bastion'].map(unit), host22(34), 34, -1, 'arena');
        skill = auto = locked = false;
        showBattle();
        juiceIntroEnd21 && juiceIntroEnd21(true);
        // wait for the haste unit's turn by playing others automatically
        let tries = 0;
        while (B && tries++ < 80) {
          await until(() => !B || ready() || (actor().foe && !locked), 10000);
          if (!B) break;
          if (!ready()) { await wait(50); continue; }
          const a = actor();
          if (a.skill === 'haste' && !a.cd) {
            const allies = hasteTargets(B, a);
            if (!allies.length) { play(...choose(B)); continue; }
            special();
            out.armed = skill === true;
            const v = allies[0], q0 = B.queue.length;
            tapUnit(all(B).indexOf(v));
            out.queued = B.queue.length === q0 + 1;
            await until(() => !B || (!locked && actor() === v), 8000);
            out.allyGotTurn = !!B && actor() === v && !!B.bonusAction;
            if (B && ready()) { const before = B.turn; play(...choose(B)); await until(() => !B || (!locked && B.turn !== before), 8000); out.bonusCleared = !B || !B.bonusAction; }
            break;
          }
          play(...choose(B));
        }
        if (B) { if (!auto) autoMode(); await until(() => !B, 60000); }
        // berserker: rules-level check on a cloned battle
        const b = forge(JSON.parse(JSON.stringify([S.army[0], unit(rageId)])), ['wolf', 'wolf', 'wolf'], 34, -1, 'arena');
        deploy(b.team); deploy(b.foes); positionField(b); prepare(b);
        const rage = b.team.find(u => u.id === rageId);
        b.foes.forEach(f => (f.hp = 1));
        // put the berserker on turn and next to a foe
        b.queue.splice(b.turn, 0, all(b).indexOf(rage)); b.applied = false; prepare(b);
        const foe = b.foes.find(f => onField(f));
        const near = hexLinks[foe.pos].find(p => !all(b).some(u => onField(u) && u.pos === p) && p < 40);
        if (near != null) rage.pos = near;
        const plan = attackPlan(b, rage, foe, false);
        out.rageCanHit = !!plan;
        if (plan) {
          resolve(b, foe, false, plan.move); completeTurn(b);
          prepare(b);
          out.rageBonus = actor(b) === rage && !!b.bonusAction;
          const other = b.foes.find(f => onField(f));
          if (other && out.rageBonus) {
            const p2 = attackPlan(b, rage, other, false);
            if (p2) { resolve(b, other, false, p2.move); completeTurn(b); prepare(b); out.rageOncePerRound = !(actor(b) === rage && b.bonusAction) || !!result(b); }
          }
        }
        return out;
      });
      note('haste and rage', { r, errors: errs(errors).concat(await pageErrs(page)) });
      for (const k of ['armed', 'queued', 'allyGotTurn', 'bonusCleared', 'rageBonus', 'rageOncePerRound']) if (k in r && r[k] !== true) fail('haste/rage', k + '=' + r[k], { r });
      await page.close();
    }
    // 8. Northern Trail: all six stages played on auto, pause and reload in the middle of a stage
    if (on(8)) {
      const errors = [];
      const page = await openGame(browser, { storage: {}, errors, speed: 6 });
      await quickStart(page, { role: 0 });
      const stages = [];
      for (let k = 0; k < 6; k++) {
        const s = await page.evaluate(() => {
          hide();
          S.pos = 6; S.held[6] = true; S.steps = 12;
          for (const u of S.army) u.hp = maxhp(u);
          if (S.army.length < 6) for (const id of ['knight', 'knight', 'bastion', 'healer']) if (jobs[id] && S.army.length < 8) S.army.push(unit(id));
          northPanel();
          const btn = [...document.querySelectorAll('#sheet button')].find(b => /startNorth/.test(b.getAttribute('onclick') || ''));
          if (!btn || btn.disabled) return { noButton: true, text: $('sheet').innerText.slice(0, 200) };
          startNorth();
          return { mode: B && B.mode, foes: B && B.foes.length };
        });
        if (s.noButton) { stages.push(s); break; }
        await sleep(300);
        if (k === 2) { // reload in the middle of a stage
          await page.reload({ waitUntil: 'load' }); await sleep(400); await continueGame(page);
          s.afterReload = await page.evaluate(() => !!B && B.mode === 'north' && !$('battle').hidden);
        }
        if (k === 3) { await page.evaluate(() => pauseGame()); await sleep(100); await page.evaluate(() => backAction()); s.afterBack = await page.evaluate(() => overlay.hidden && !gameClock.paused); }
        const done = await page.evaluate(async () => {
          const wait = ms => new Promise(r => realTimeout(r, ms));
          if (typeof juiceIntroEnd21 === 'function') juiceIntroEnd21(true);
          if (B && !auto) autoMode();
          const t = Date.now();
          while (B && Date.now() - t < 90000) { if (!overlay.hidden && B) { if (shell.pause) closePause(); else resume(); } await wait(100); }
          if (B) { for (const f of B.foes) f.hp = 0; finish(true); return 'forced'; }
          return { won: S.north, sheet: (document.querySelector('#sheet h1') || {}).textContent };
        });
        s.done = done;
        stages.push(s);
      }
      const reward = await page.evaluate(() => { hide(); northPanel(); return $('sheet').innerText.replace(/\n/g, ' | ').slice(0, 300); });
      note('north trail', { stages, reward, errors: errs(errors).concat(await pageErrs(page)) });
      if (stages.some(s => s.afterReload === false || s.afterBack === false)) fail('north trail', JSON.stringify(stages));
      await page.close();
    }
  } finally {
    P.write({ notes });
    await browser.close();
  }
})();
