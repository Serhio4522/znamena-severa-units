#!/usr/bin/env node
// Headless smoke test: loads a build in /usr/bin/google-chrome, plays a short deterministic
// scenario and prints console errors plus a fingerprint of the final game state.
//   node test-load.mjs <dir-with-index.html> [label] [--file]
// One browser per run (RAM is limited). Math.random is replaced by a seeded PRNG so two
// builds that behave identically produce the same state fingerprint.
import fs from 'fs';
import os from 'os';
import path from 'path';
import http from 'http';
import crypto from 'crypto';
import puppeteer from 'puppeteer-core';

const dir = path.resolve(process.argv[2]);
const label = process.argv[3] || path.basename(dir);
const useFile = process.argv.includes('--file');
const types = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript',
  '.css': 'text/css',
  '.webp': 'image/webp',
  '.png': 'image/png',
  '.ogg': 'audio/ogg',
  '.mp3': 'audio/mpeg',
  '.json': 'application/json'
};
const server = http.createServer((req, res) => {
  const p = path.join(dir, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(dir) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) {
    res.writeHead(404);
    res.end();
    return;
  }
  res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const url = useFile
  ? 'file://' + path.join(dir, 'index.html')
  : `http://127.0.0.1:${server.address().port}/index.html`;

const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'severa-chrome-'));
const browser = await puppeteer.launch({
  executablePath: '/usr/bin/google-chrome',
  headless: true,
  userDataDir: profile,
  args: [
    '--no-first-run',
    '--mute-audio',
    '--autoplay-policy=no-user-gesture-required',
    '--window-size=412,860',
    '--js-flags=--max-old-space-size=512'
  ]
});
const log = [];
try {
  const page = await browser.newPage();
  await page.setViewport({ width: 412, height: 860, deviceScaleFactor: 1, isMobile: true, hasTouch: true });
  await page.evaluateOnNewDocument(() => {
    let s = 20261218;
    Math.random = () => (s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296;
  });
  page.on('console', m => {
    if (['error', 'warn', 'warning', 'assert'].includes(m.type())) log.push(m.type() + ': ' + m.text());
  });
  page.on('pageerror', e => log.push('pageerror: ' + e.message));
  page.on('requestfailed', r => {
    // Switching the backing track cancels pending HTMLMediaElement reads in Chrome.
    if (r.resourceType() === 'media' && r.failure()?.errorText === 'net::ERR_ABORTED') return;
    log.push('requestfailed: ' + r.url().slice(0, 120) + ' ' + r.failure()?.errorText);
  });
  page.on('response', r => {
    if (r.status() >= 400 && !r.url().endsWith('/favicon.ico'))
      log.push('http ' + r.status() + ': ' + r.url().slice(0, 120));
  });

  await page.goto(url, { waitUntil: 'load', timeout: 60000 });
  await new Promise(r => setTimeout(r, 1500));
  const wait = async (fn, ms = 90000) => {
    const t = Date.now();
    while (Date.now() - t < ms) {
      if (await page.evaluate(fn)) return true;
      await new Promise(r => setTimeout(r, 250));
    }
    return false;
  };
  if (process.argv.includes('--regression')) {
    await (await import('./regression.mjs')).regression(page);
    if (log.some(line => !line.startsWith('warn:'))) throw new Error(log.join('\n'));
  } else {
    const steps = {};
    // boot flow: splash -> title -> «Новый поход» opens the campaign setup
    steps.splash = await page.evaluate(() => {
      const s = document.getElementById('splash');
      if (!s) return false;
      s.click();
      return true;
    });
    await new Promise(r => setTimeout(r, 300));
    steps.title = await page.evaluate(() => {
      const b = document.querySelector('#title [data-act="new"]');
      if (!b) return false;
      b.click();
      return true;
    });
    await new Promise(r => setTimeout(r, 300));
    steps.intro = await page.evaluate(() => !!document.querySelector('#sheet .startPane'));
    // new campaign: knight, nick Test
    await page.evaluate(() => {
      draft.nick = 'Test';
      selectRole(0);
      launch();
    });
    await page.evaluate(() => {
      if (S.escort22 && typeof chooseEscort22 === 'function') chooseEscort22(escortChoices22()[0]);
    });
    steps.started = await page.evaluate(() => !!S && !S.intro && S.army.length > 0);
    // screens
    await page.evaluate(() => {
      menu();
      hide();
      army();
      hide();
      rivals();
      hide();
      quest();
      hide();
      toggleSound();
      toggleSound();
      hide();
    });
    // arena battle vs hydra on auto
    await page.evaluate(() => {
      practice22(34);
      autoMode();
    });
    steps.arenaStarted = await page.evaluate(() => !!B && B.mode === 'arena');
    steps.arenaDone = await wait(
      () =>
        !B || (document.querySelector('#sheet') && !document.getElementById('overlay').hidden && B === null)
    );
    await page.evaluate(() => {
      try {
        hide();
      } catch (e) {}
    });
    // a real map fight against the nearest hostile neighbour (if any), on auto
    steps.mapFight = await page.evaluate(() => {
      const i = near[S.pos].find(k => hostile(k));
      if (i == null) return 'no target';
      fight(i);
      if (!B) return 'no battle';
      autoMode();
      return 'site ' + i;
    });
    if (String(steps.mapFight).startsWith('site')) steps.mapFightDone = await wait(() => !B);
    await page.evaluate(() => {
      try {
        if (typeof post === 'function' && !document.getElementById('overlay').hidden) hide();
      } catch (e) {}
    });
    // next day, then legacy IV
    await page.evaluate(() => {
      try {
        nextDay();
      } catch (e) {
        console.error('nextDay threw ' + e.message);
      }
      hide();
    });
    steps.legacyButtons = await page.evaluate(() => {
      menu();
      const n = document.querySelectorAll('#sheet [onclick*="classic"]').length;
      hide();
      return n;
    });
    const hasClassic = await page.evaluate(() => typeof classic === 'function');
    if (hasClassic) await page.evaluate(() => classic());
    steps.legacy = !hasClassic
      ? 'removed'
      : await (async () => {
          for (let k = 0; k < 40; k++) {
            const t = await page.evaluate(() => {
              const f = document.querySelector('#legacy iframe');
              try {
                return f && f.contentDocument && f.contentDocument.title;
              } catch (e) {
                return 'cross-origin';
              }
            });
            if (t) return t;
            await new Promise(r => setTimeout(r, 250));
          }
          return null;
        })();
    if (hasClassic) await page.evaluate(() => document.querySelector('#legacy button').click());
    await new Promise(r => setTimeout(r, 500));
    const state = await page.evaluate(() => JSON.stringify(S));
    const shot = path.join(
      path.dirname(new URL(import.meta.url).pathname),
      '..',
      'work',
      'shots',
      label + '.png'
    );
    fs.mkdirSync(path.dirname(shot), { recursive: true });
    await page.screenshot({ path: shot });
    const fp = crypto.createHash('sha1').update(state).digest('hex').slice(0, 12);
    console.log(
      JSON.stringify(
        {
          label,
          url: url.replace(/^http:\/\/[^/]+/, 'http://'),
          steps,
          day: JSON.parse(state).day,
          gold: JSON.parse(state).gold,
          stateSha1: fp,
          problems: log
        },
        null,
        1
      )
    );
    if (
      Object.values(steps).includes(false) ||
      steps.legacy !== 'removed' ||
      steps.legacyButtons ||
      log.some(line => !line.startsWith('warn:'))
    )
      process.exitCode = 1;
  }
} finally {
  await browser.close();
  server.close();
  fs.rmSync(profile, { recursive: true, force: true });
}
