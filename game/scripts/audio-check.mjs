#!/usr/bin/env node
// Headless audio check: loads the build in /usr/bin/google-chrome, unlocks audio with a real tap,
// drives the game through title -> map day -> night -> threat -> castle -> battle -> victory ->
// boss practice -> defeat -> level-up -> endings, and records which music, layers and ambience beds
// are active at each step (AUDIO.debug()). Also decodes every music/ambience file, checks loop
// points against the decoded length, measures loop seams, settings, mute and background suspend.
//   node scripts/audio-check.mjs [dist] [--json=out.json] [--quick]
// One browser at a time, RAM limited. Exit code 1 when any check fails. Nobody listens: every
// claim here is measured from the AudioContext, the media elements or the manager's own state.
import fs from 'fs';
import os from 'os';
import path from 'path';
import http from 'http';
import puppeteer from 'puppeteer-core';

const args = process.argv.slice(2);
const dir = path.resolve(args.find(a => !a.startsWith('--')) || 'dist');
const jsonOut = (args.find(a => a.startsWith('--json=')) || '').slice(7);
const quick = args.includes('--quick');
const types = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript',
  '.css': 'text/css',
  '.webp': 'image/webp',
  '.png': 'image/png',
  '.ogg': 'audio/ogg',
  '.json': 'application/json'
};
const requests = { audio: new Map(), missing: [] };
// Media elements seek with HTTP Range requests (the Capacitor asset server answers them too).
const server = http.createServer((req, res) => {
  const rel = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  const p = path.join(dir, rel);
  if (!p.startsWith(dir) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) {
    if (!rel.endsWith('favicon.ico')) requests.missing.push(rel);
    res.writeHead(404);
    res.end();
    return;
  }
  if (rel.startsWith('/audio/')) requests.audio.set(rel, (requests.audio.get(rel) || 0) + 1);
  const size = fs.statSync(p).size,
    type = types[path.extname(p)] || 'application/octet-stream';
  const m = /bytes=(\d*)-(\d*)/.exec(req.headers.range || '');
  if (m) {
    const a = m[1] ? +m[1] : size - +m[2],
      b = m[1] && m[2] ? Math.min(+m[2], size - 1) : size - 1;
    res.writeHead(206, {
      'content-type': type,
      'accept-ranges': 'bytes',
      'content-range': `bytes ${a}-${b}/${size}`,
      'content-length': b - a + 1
    });
    fs.createReadStream(p, { start: a, end: b }).pipe(res);
    return;
  }
  res.writeHead(200, { 'content-type': type, 'accept-ranges': 'bytes', 'content-length': size });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const url = `http://127.0.0.1:${server.address().port}/index.html`;

const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'severa-audio-'));
const browser = await puppeteer.launch({
  executablePath: '/usr/bin/google-chrome',
  headless: true,
  userDataDir: profile,
  // No autoplay flag: the audio must be unlocked by the simulated tap, as on a phone.
  args: ['--no-first-run', '--mute-audio', '--window-size=412,860', '--js-flags=--max-old-space-size=512']
});
const log = [],
  rows = [],
  checks = [];
const sleep = ms => new Promise(r => setTimeout(r, ms));
const ok = (name, pass, info = '') => {
  checks.push({ name, pass: !!pass, info });
  console.log((pass ? 'PASS ' : 'FAIL ') + name + (info ? '  ' + info : ''));
};
try {
  const page = await browser.newPage();
  await page.setViewport({ width: 412, height: 860, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  await page.evaluateOnNewDocument(() => {
    let s = 20261219;
    Math.random = () => (s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296;
    // background simulation: the page can flip document.hidden
    let fakeHidden = null;
    const desc = Object.getOwnPropertyDescriptor(Document.prototype, 'hidden');
    Object.defineProperty(Document.prototype, 'hidden', {
      configurable: true,
      get() {
        return fakeHidden ?? desc.get.call(this);
      }
    });
    // a stand-in for the Capacitor App plugin, to fire pause/resume like the APK does
    window.__app = {};
    window.Capacitor = { Plugins: { App: { addListener: (n, f) => (window.__app[n] = f) } } };
    window.__setHidden = h => {
      fakeHidden = h;
      document.dispatchEvent(new Event('visibilitychange'));
    };
  });
  page.on('console', m => {
    const t = m.text();
    if (['error', 'warn', 'warning', 'assert'].includes(m.type()) || /^\[audio\]/.test(t))
      log.push(m.type() + ': ' + t);
  });
  page.on('pageerror', e => log.push('pageerror: ' + e.message));
  page.on('requestfailed', r => {
    if (r.resourceType() === 'media' && r.failure()?.errorText === 'net::ERR_ABORTED') return;
    log.push('requestfailed: ' + r.url().slice(0, 120) + ' ' + r.failure()?.errorText);
  });
  await page.goto(url, { waitUntil: 'load', timeout: 60000 });
  await sleep(1200);

  // ---- snapshot: works with AUDIO.debug() and falls back to AUDIO.state() (older builds)
  const snap = () =>
    page.evaluate(() => {
      const T = AUDIO.tracks;
      if (AUDIO.debug) return AUDIO.debug();
      const st = AUDIO.state(),
        id = f => Object.keys(T).find(k => T[k].file === f);
      const ids = st.players.map(id).filter(Boolean);
      return {
        legacy: true,
        ctx: st.ctx,
        unlocked: st.unlocked,
        music: {
          state: st.music,
          loop: st.loop,
          track: ids.filter(i => T[i].kind !== 'ambience').pop() || null
        },
        layers: {},
        overlay: null,
        beds: ids.filter(i => T[i].kind === 'ambience').map(track => ({ track, vol: null })),
        stats: AUDIO.stats
      };
    });
  const audible = b => b.filter(x => x.vol == null || x.vol > 0.02).map(x => x.track);
  // expected: { music, stinger, layer, beds (all must be present), noBeds (must be absent) }
  async function step(name, expect, note = '') {
    const d = await snap();
    const beds = audible(d.beds || []);
    const layers = Object.keys(d.layers || {}).filter(k => d.layers[k].on);
    const playing = d.overlay || d.music.track || 'none';
    const want = expect.stinger || expect.music || 'none';
    let verdict = 'yes';
    const why = [];
    if (want !== playing && !(Array.isArray(expect.music) && expect.music.includes(playing))) {
      verdict = playing === 'none' ? 'no' : 'wrong';
      why.push('music ' + playing);
    }
    for (const b of expect.beds || [])
      if (!beds.includes(b)) {
        verdict = verdict === 'yes' ? 'partial' : verdict;
        why.push('no ' + b);
      }
    for (const b of expect.noBeds || [])
      if (beds.includes(b)) {
        verdict = verdict === 'yes' ? 'partial' : verdict;
        why.push('extra ' + b);
      }
    if (expect.layer && !layers.includes(expect.layer)) {
      verdict = verdict === 'yes' ? 'partial' : verdict;
      why.push('no layer ' + expect.layer);
    }
    if (expect.noLayer && layers.includes(expect.noLayer)) {
      verdict = verdict === 'yes' ? 'partial' : verdict;
      why.push('layer ' + expect.noLayer + ' still on');
    }
    if (expect.music && !d.legacy && d.music.paused && !d.overlay) {
      verdict = 'no';
      why.push('element paused');
    }
    const row = {
      state: name,
      expected: [want, ...(expect.layer ? ['+' + expect.layer] : []), ...(expect.beds || [])].join(' + '),
      playing: [playing, ...layers.map(l => '+' + l), ...beds].join(' + '),
      verdict,
      why: why.join(', '),
      note
    };
    rows.push(row);
    console.log(
      `${verdict.padEnd(7)} ${name.padEnd(22)} ${row.playing}${row.why ? '   [' + row.why + ']' : ''}`
    );
    return d;
  }

  // ---- 0. asset integrity: every music/ambience file decodes, loop points fit the decoded length
  const assets = await page.evaluate(async () => {
    const out = [],
      C = new OfflineAudioContext(1, 1, 48000);
    for (const [id, t] of Object.entries(AUDIO.tracks)) {
      const r = { id, file: t.file };
      try {
        const res = await fetch('audio/' + t.file);
        r.http = res.status;
        const buf = await C.decodeAudioData(await res.arrayBuffer());
        r.dur = +buf.duration.toFixed(3);
        r.ok = t.end <= buf.duration + 0.02 && t.start < t.end && (!t.loop || t.end - t.start > 2);
        r.postRoll = +(buf.duration - t.end).toFixed(3);
      } catch (e) {
        r.ok = false;
        r.err = String(e.message || e);
      }
      out.push(r);
    }
    return out;
  });
  for (const a of assets)
    if (!a.ok) ok('asset ' + a.id, false, a.err || `http ${a.http} dur ${a.dur} vs loop end`);
  ok(
    'all ' + assets.length + ' music/ambience files decode, loop points inside the file',
    assets.every(a => a.ok)
  );
  const used = new Set();

  // ---- 1. title: unlock with a real tap on the splash
  const box = await page.evaluate(() => {
    const r = document.getElementById('splash')?.getBoundingClientRect();
    return r ? { x: r.x + r.width / 2, y: r.y + r.height / 2 } : null;
  });
  if (box) await page.touchscreen.tap(box.x, box.y);
  else await page.mouse.click(200, 400);
  await sleep(3500);
  let d = await step('title', { music: 'title', noBeds: ['amb-wind-day'] });
  ok('tap unlocks the AudioContext', d.ctx === 'running' && d.unlocked, d.ctx);

  // ---- 2. map day
  await page.evaluate(() => {
    titleNew();
    draft.nick = 'Audio';
    selectRole(0);
    launch();
    if (S.escort22 && typeof chooseEscort22 === 'function') chooseEscort22(escortChoices22()[0]);
    hide();
    S.steps = ticks();
  });
  await sleep(5500);
  d = await step('map day', {
    music: 'map-day',
    beds: ['amb-wind-day', 'amb-birds-day'],
    noBeds: ['amb-night'],
    noLayer: 'threat-drums'
  });
  const dayPos = d.music.t;

  // river near a crossing
  await page.evaluate(() => {
    S.pos = crossings[0];
    survey();
  });
  await sleep(2500);
  await step('map day, river', { music: 'map-day', beds: ['amb-wind-day', 'amb-birds-day', 'amb-river'] });

  // ---- 3. night by the in-game clock (moon icon from 1 - steps/ticks > 0.81)
  await page.evaluate(() => {
    S.pos = 0;
    survey();
    S.steps = Math.floor(ticks() * 0.1);
  });
  await sleep(7000);
  await step('map night', {
    music: 'map-night',
    beds: ['amb-wind-night', 'amb-night'],
    noBeds: ['amb-wind-day', 'amb-birds-day']
  });

  // ---- 4. threat: an invasion is announced (S.attack) -> drum layer over the map music
  await page.evaluate(() => {
    S.steps = ticks();
    S.attack = -2;
  });
  await sleep(3500);
  d = await step('threat (invasion)', { music: 'map-day', layer: 'threat-drums', beds: ['amb-wind-day'] });
  {
    const L = d.layers?.['threat-drums'],
      tr = await page.evaluate(() => AUDIO.tracks['threat-drums']);
    ok(
      'threat layer loops sample-exact on loopStart/loopEnd of the manifest',
      L &&
        L.loop &&
        L.loop[0] &&
        Math.abs(L.loop[1] - tr.start) < 0.002 &&
        Math.abs(L.loop[2] - tr.end) < 0.002,
      JSON.stringify(L)
    );
  }
  await page.evaluate(() => {
    S.attack = -1;
  });
  await sleep(3500);
  await step('threat over', { music: 'map-day', noLayer: 'threat-drums' });
  // enemy lord in view
  const lordInView = await page.evaluate(() => {
    const b = S.bots.find(x => !x.out);
    if (!b) return false;
    b.__oldPos = b.pos;
    b.pos = near[S.pos].find(i => visible(i) && !bases.includes(i));
    return b.pos != null;
  });
  if (lordInView) {
    await sleep(3000);
    await step('threat (lord in view)', { music: 'map-day', layer: 'threat-drums' });
    await page.evaluate(() => {
      const b = S.bots.find(x => '__oldPos' in x);
      b.pos = b.__oldPos;
      delete b.__oldPos;
    });
  }

  // ---- 5. castle / own keep with a panel open
  await page.evaluate(() => {
    S.pos = 0;
    S.held[0] = true;
    survey();
    army();
  });
  await sleep(4000);
  await step('castle', { music: 'castle', beds: ['amb-town'], noBeds: ['amb-birds-day'] });
  await page.evaluate(() => hide());
  await sleep(4500);
  d = await step('back to map', { music: 'map-day', beds: ['amb-wind-day'] });
  ok('map music resumes where it stopped', d.legacy || d.music.t > dayPos, `t=${d.music.t} before ${dayPos}`);

  // ---- 6. a normal map battle, won
  const target = await page.evaluate(() => {
    const i = near[S.pos].find(k => hostile(k)) ?? sites.findIndex((_, k) => hostile(k) && k !== S.pos);
    if (i == null || i < 0) return null;
    fight(i, -1);
    return B ? i : null;
  });
  await sleep(2500);
  d = await step(
    'battle',
    {
      music: ['battle', 'battle-alt'],
      beds: ['amb-battle-wind'],
      noBeds: ['amb-birds-day']
    },
    'site ' + target
  );
  await page.evaluate(() => {
    for (const f of B.foes) f.hp = 0;
    juiceOutro21(true);
  });
  await sleep(1200);
  await step('battle victory', { stinger: 'victory' });
  await sleep(8000);
  d = await step('after victory', { music: 'map-day', beds: ['amb-wind-day'] });
  await page.evaluate(() => {
    try {
      hide();
    } catch (e) {}
  });

  // ---- 7. boss practice (lair arena) and its victory
  await page.evaluate(() => {
    S.attack = -1;
    practice22(34);
    if (typeof juiceIntroEnd21 === 'function') juiceIntroEnd21(true);
  });
  await sleep(2500);
  await step('boss practice', { music: 'boss', beds: ['amb-battle-wind'] });
  await page.evaluate(() => {
    for (const f of B.foes) f.hp = 0;
    juiceOutro21(true);
  });
  await sleep(1200);
  await step('boss victory', { stinger: 'victory-big' });
  await sleep(13000);
  await page.evaluate(() => hide());
  await step('after boss', { music: 'map-day' });

  // ---- 8. a lost battle (hero survives)
  await page.evaluate(() => {
    const i = sites.findIndex((_, k) => hostile(k) && k !== S.pos);
    fight(i, -1);
  });
  await sleep(2500);
  await step('battle 2', { music: ['battle', 'battle-alt'] });
  await page.evaluate(() => {
    for (const f of B.team) if (f.k !== 0) f.hp = 0;
    juiceOutro21(false);
  });
  await sleep(1200);
  await step('battle defeat', { stinger: 'defeat' });
  await sleep(8500);
  await page.evaluate(() => {
    try {
      hide();
    } catch (e) {}
  });
  await step('after defeat', { music: 'map-day' });

  // ---- 8b. battle variants: rival lord (hard theme), Northern trail in snow, a night battle in rain
  const abort = () =>
    page.evaluate(() => {
      B = null;
      auto = locked = skill = false;
      $('battle').hidden = true;
      try {
        hide();
      } catch (e) {}
    });
  const rival = await page.evaluate(() => {
    const j = S.bots.findIndex(b => !b.out && b.pos >= 0);
    if (j < 0) return null;
    fight(S.bots[j].pos, j);
    return B ? lords[j].name : null;
  });
  if (rival) {
    await sleep(2500);
    await step('battle vs rival lord', { music: 'battle-hard', beds: ['amb-battle-wind'] }, rival);
    await abort();
  }
  await page.evaluate(() => {
    S.pos = 6;
    S.held[6] = true;
    S.steps = 12;
    S.attack = -1;
    if (typeof northPanel === 'function') {
      northPanel();
      startNorth();
    }
  });
  await sleep(3500);
  if (await page.evaluate(() => !!B && B.mode === 'north'))
    await step('northern trail', { music: 'battle-hard', beds: ['amb-snowstorm'] });
  await abort();
  await page.evaluate(() => {
    S.pos = 16;
    S.steps = 10;
    survey();
    const i = sites.findIndex((_, k) => hostile(k) && pts[k][1] > 900);
    fight(i, -1);
  });
  await sleep(3500);
  await step('night battle', { music: ['battle', 'battle-alt'], beds: ['amb-rain'] });
  await abort();
  await page.evaluate(() => {
    S.steps = ticks();
  });
  await sleep(4500);

  // ---- 9. level-up jingle over the map music
  await page.evaluate(() => sfx('level_up'));
  await sleep(300);
  d = await snap();
  rows.push({
    state: 'level-up',
    expected: 'levelup jingle over map-day',
    playing: (d.overlay || '-') + ' over ' + d.music.track,
    verdict: d.overlay === 'levelup' && d.music.track === 'map-day' ? 'yes' : d.legacy ? 'no' : 'wrong'
  });
  console.log(rows.at(-1).verdict.padEnd(8) + 'level-up               ' + rows.at(-1).playing);
  await sleep(2500);

  // ---- 10. settings, mute and background
  if (!quick) {
    const g = await page.evaluate(async () => {
      const wait = ms => new Promise(r => setTimeout(r, ms));
      const out = {};
      const save = Object.assign({}, SETTINGS);
      SETTINGS.music = 0;
      applyAudioSettings(SETTINGS);
      await wait(400);
      out.music0 = AUDIO.debug ? AUDIO.debug().buses.music : null;
      SETTINGS.ambient = 0;
      applyAudioSettings(SETTINGS);
      await wait(400);
      out.amb0 = AUDIO.debug ? AUDIO.debug().buses.ambient : null;
      Object.assign(SETTINGS, save);
      applyAudioSettings(SETTINGS);
      await wait(400);
      out.restored = AUDIO.debug ? AUDIO.debug().buses : null;
      toggleSound();
      await wait(400);
      out.mutedMaster = AUDIO.debug ? AUDIO.debug().buses.master : null;
      out.mutedPaused = AUDIO.debug ? AUDIO.debug().elements.every(e => e.paused) : null;
      toggleSound();
      await wait(800);
      out.unmutedPlaying = AUDIO.debug ? AUDIO.debug().elements.some(e => !e.paused) : null;
      window.__setHidden(true);
      await wait(600);
      out.hiddenCtx = AUDIO.state().ctx;
      out.hiddenPaused = AUDIO.debug ? AUDIO.debug().elements.every(e => e.paused) : null;
      window.__setHidden(false);
      await wait(1200);
      out.shownCtx = AUDIO.state().ctx;
      out.shownPlaying = AUDIO.debug ? AUDIO.debug().elements.some(e => !e.paused) : null;
      if (window.__app.pause) {
        window.__app.pause();
        await wait(600);
        out.appPauseCtx = AUDIO.state().ctx;
        out.appPaused = AUDIO.debug().elements.every(e => e.paused);
        window.__app.resume();
        await wait(1200);
        out.appResumeCtx = AUDIO.state().ctx;
        out.appPlaying = AUDIO.debug().elements.some(e => !e.paused);
      }
      return out;
    });
    ok(
      'music volume 0 silences the music bus',
      g.music0 != null && g.music0 < 0.01,
      JSON.stringify(g.music0)
    );
    ok('ambient volume 0 silences the ambience bus', g.amb0 != null && g.amb0 < 0.01, JSON.stringify(g.amb0));
    ok('volumes restore', g.restored && g.restored.music > 0.05 && g.restored.ambient > 0.02);
    ok('mute: master 0 and media paused', g.mutedMaster === 0 && g.mutedPaused, JSON.stringify(g));
    ok('unmute resumes media', g.unmutedPlaying);
    ok('background suspends context and media', g.hiddenCtx === 'suspended' && g.hiddenPaused, g.hiddenCtx);
    ok('foreground resumes', g.shownCtx === 'running' && g.shownPlaying, g.shownCtx);
    ok('Capacitor App pause suspends', g.appPauseCtx === 'suspended' && g.appPaused, g.appPauseCtx);
    ok('Capacitor App resume resumes', g.appResumeCtx === 'running' && g.appPlaying, g.appResumeCtx);

    // ---- 11. loop seam: jump to just before loopEnd and watch the crossfade into loopStart
    for (const which of ['music', 'music', 'music', 'bed']) {
      const r = await page.evaluate(async which => {
        if (!AUDIO.debug || !AUDIO.test) return { skipped: true };
        const wait = ms => new Promise(r => setTimeout(r, ms));
        const before = AUDIO.debug().seams.length;
        const info = AUDIO.test.seekBeforeLoopEnd(which, 1.5);
        await wait(2600);
        const s = AUDIO.debug().seams.slice(before);
        return { info, seams: s, now: AUDIO.debug()[which === 'music' ? 'music' : 'beds'] };
      }, which);
      if (r.skipped) {
        ok('loop seam (' + which + ')', false, 'no AUDIO.test hook');
        continue;
      }
      const s = r.seams[0];
      ok(
        'loop seam (' + which + ') jumps to loopStart, aligned within 30 ms',
        s && Math.abs(s.align) < 0.03 && s.to < s.start + 1.5,
        JSON.stringify({ track: r.info && r.info.track, seam: s })
      );
    }
    // ---- 12. endings
    await page.evaluate(() => {
      S.end = 1;
      ending();
    });
    await sleep(1500);
    await step('campaign won', { stinger: 'victory-big' });
    await sleep(12000);
    await step('campaign won, loop', { music: 'ending-victory', noBeds: ['amb-wind-day'] });
    await page.evaluate(() => {
      S.end = -2;
      S.fell = 0;
      ending();
    });
    await sleep(4000);
    await step('campaign lost', { music: 'ending-defeat' });
  }
  // ---- 13. credits: every author in the shipped LICENSES files is named on the About screen
  const about = await page.evaluate(() => {
    try {
      hide();
    } catch (e) {}
    about();
    return document.getElementById('audioLicenses')?.innerText || '';
  });
  const authors = new Set();
  for (const g of ['music', 'ambience', 'battle', 'ui']) {
    const f = path.join(dir, 'audio', g, 'LICENSES.md');
    if (!fs.existsSync(f)) continue;
    for (const line of fs.readFileSync(f, 'utf8').split('\n')) {
      const c = line.split('|').map(x => x.trim());
      if (!/^`(music|ambience)\//.test(c[1] || '') && !/^`.*\.(ogg|wav|mp3|flac)`$/.test(c[1] || ''))
        continue;
      if (/^`music\/alt\//.test(c[1])) continue; // alternates are not shipped
      const who = (/^`(music|ambience)\//.test(c[1]) ? c[3] : c[2]).split(/[,(]/)[0].replace(/"/g, '').trim();
      if (who) authors.add(who);
    }
    if (g === 'ui' && /Kenney/.test(fs.readFileSync(f, 'utf8'))) authors.add('Kenney');
  }
  const absent = [...authors].filter(a => !about.includes(a));
  ok(
    'About lists all ' + authors.size + ' CC0 authors from LICENSES.md',
    authors.size > 10 && !absent.length,
    absent.join(', ')
  );
  await page.evaluate(() => hide());

  d = await snap();
  const st = d.stats || {};
  ok('no decode errors', !(st.decodeErrors || []).length, (st.decodeErrors || []).join('; '));
  ok(
    'no missing audio files',
    !(st.missing || []).length && !requests.missing.length,
    [...(st.missing || []), ...requests.missing].join('; ')
  );
  for (const k of requests.audio.keys()) used.add(k.replace('/audio/', ''));
  const tracks = await page.evaluate(() => AUDIO.tracks);
  const neverLoaded = Object.values(tracks)
    .map(t => t.file)
    .filter(f => !used.has(f));
  console.log('track files never requested: ' + (neverLoaded.join(', ') || 'none'));
  const errs = log.filter(l => !/^warn|favicon|\[audio\] unknown/.test(l) && !/^log:/.test(l));
  ok('no page errors', !errs.length, errs.join('\n'));
  console.log('\n| state | expected | actually playing | ok |\n|---|---|---|---|');
  for (const r of rows)
    console.log(
      `| ${r.state} | ${r.expected} | ${r.playing} | ${r.verdict}${r.why ? ' (' + r.why + ')' : ''} |`
    );
  if (jsonOut) fs.writeFileSync(jsonOut, JSON.stringify({ rows, checks, assets, neverLoaded, log }, null, 1));
  if (checks.some(c => !c.pass) || rows.some(r => r.verdict !== 'yes')) process.exitCode = 1;
} finally {
  await browser.close();
  server.close();
  fs.rmSync(profile, { recursive: true, force: true });
}
