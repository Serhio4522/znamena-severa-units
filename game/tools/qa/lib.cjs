// Shared helpers for the QA bots of «Знамёна Севера» (ported from work/bugs for 6.1.0).
// Each bot serves the worktree's dist/ itself on a random port (set QA_DIST to test another build)
// and uses /usr/bin/google-chrome through puppeteer-core. One browser at a time: RAM is limited.
const fs = require('fs');
const os = require('os');
const path = require('path');
const http = require('http');
const puppeteer = require('puppeteer-core');

const ROOT = path.resolve(__dirname, '../..');
const DIST = path.resolve(process.env.QA_DIST || path.join(ROOT, 'dist'));
const OUT = path.resolve(process.env.QA_OUT || path.join(ROOT, 'work/qa'));
fs.mkdirSync(path.join(OUT, 'shots'), { recursive: true });
const KEY = 'zn_severa_campaign_5';
const UA = 'Mozilla/5.0 (Linux; Android 13; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0 Mobile Safari/537.36 wv';
const types = { '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.css': 'text/css', '.webp': 'image/webp', '.png': 'image/png', '.ogg': 'audio/ogg', '.mp3': 'audio/mpeg', '.json': 'application/json' };
let BASE = null;
let server = null;

// Static server for dist/. Returns the page URL.
async function serve() {
  if (BASE) return BASE;
  if (!fs.existsSync(path.join(DIST, 'index.html'))) throw new Error('no ' + DIST + '/index.html: run npm run build');
  server = http.createServer((req, res) => {
    const p = path.join(DIST, decodeURIComponent(new URL(req.url, 'http://x').pathname));
    if (!p.startsWith(DIST) || !fs.existsSync(p) || fs.statSync(p).isDirectory()) { res.writeHead(404); res.end(); return; }
    res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' });
    fs.createReadStream(p).pipe(res);
  });
  await new Promise(r => server.listen(0, '127.0.0.1', r));
  BASE = `http://127.0.0.1:${server.address().port}/index.html`;
  return BASE;
}

async function launch() {
  await serve();
  const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'severa-qa-'));
  const browser = await puppeteer.launch({
    executablePath: '/usr/bin/google-chrome',
    headless: true,
    protocolTimeout: 400000,
    userDataDir: profile,
    args: ['--no-sandbox', '--no-first-run', '--mute-audio', '--disable-gpu', '--js-flags=--max-old-space-size=512', '--autoplay-policy=no-user-gesture-required'],
  });
  const close = browser.close.bind(browser);
  browser.close = async () => { await close().catch(() => {}); if (server) server.close(); fs.rmSync(profile, { recursive: true, force: true }); };
  return browser;
}

// Opens the game on a phone viewport. opts: w,h,lang (navigator.language), storage (object to seed
// localStorage once per tab, or null to keep), speed (time acceleration), init (extra function source
// run before the game), errors (array that collects pageerrors / console errors / HTTP errors).
async function openGame(browser, { w = 412, h = 915, lang = 'ru-RU', storage = null, speed = 1, init = null, errors = [] } = {}) {
  const page = await browser.newPage();
  await page.emulate({ viewport: { width: w, height: h, deviceScaleFactor: 1, isMobile: true, hasTouch: true, isLandscape: w > h }, userAgent: UA });
  await page.evaluateOnNewDocument((lang, storage, speed, init) => {
    Object.defineProperty(navigator, 'language', { get: () => lang });
    Object.defineProperty(navigator, 'languages', { get: () => [lang] });
    if (storage !== null && !sessionStorage.getItem('__seeded')) {
      localStorage.clear();
      for (const [k, v] of Object.entries(storage)) localStorage.setItem(k, v);
      sessionStorage.setItem('__seeded', '1');
    }
    window.__errs = [];
    window.addEventListener('error', e => window.__errs.push({ msg: e.message, line: e.lineno, col: e.colno, stack: e.error && e.error.stack }));
    window.addEventListener('unhandledrejection', e => window.__errs.push({ msg: 'unhandled rejection: ' + (e.reason && (e.reason.stack || e.reason)) }));
    if (speed > 1) {
      const st = window.setTimeout, si = window.setInterval, pn = performance.now.bind(performance), t0 = pn();
      window.setTimeout = (f, d, ...a) => st(f, (d || 0) / speed, ...a);
      window.setInterval = (f, d, ...a) => si(f, (d || 0) / speed, ...a);
      performance.now = () => t0 + (pn() - t0) * speed;
      const raf = window.requestAnimationFrame.bind(window);
      window.requestAnimationFrame = cb => raf(t => cb(t0 + (t - t0) * speed));
    }
    if (init) (0, eval)(init);
  }, lang, storage, speed, init);
  page.on('pageerror', e => errors.push({ type: 'pageerror', msg: e.message, stack: e.stack }));
  page.on('console', m => { if (m.type() === 'error') errors.push({ type: 'console.error', msg: m.text() }); });
  page.on('response', r => { if (r.status() >= 400 && !r.url().endsWith('favicon.ico')) errors.push({ type: 'http', msg: 'HTTP ' + r.status() + ' ' + r.url() }); });
  page.__errors = errors;
  await page.goto(BASE, { waitUntil: 'load', timeout: 60000 });
  await sleep(400);
  return page;
}

const sleep = ms => new Promise(r => setTimeout(r, ms));

// 6.1 boot flow: splash -> title. Taps the splash like a player would.
async function passSplash(page) {
  await page.evaluate(() => { const s = document.getElementById('splash'); if (s && shell.splash) s.click(); });
  await sleep(150);
}
// From the title (or anywhere) to the new-campaign setup sheet.
async function toSetup(page) {
  await passSplash(page);
  await page.evaluate(() => {
    if (typeof draft !== 'undefined' && draft) return;
    if (!shell.title) toTitle();
    titleNew();
    if (!draft && /beginNewCampaign/.test(document.getElementById('sheet').innerHTML)) beginNewCampaign();
  });
  await sleep(100);
}
// Fill the setup sheet and launch. Picks the first escort when asked.
async function quickStart(page, { role = 0, nick = 'Тест', hard = false, lang = null, escort = true } = {}) {
  await toSetup(page);
  await page.evaluate((r, n, h, l) => {
    if (l) setSeveraLanguage(l);
    const i = document.getElementById('nickname'); i.value = n; i.dispatchEvent(new Event('input'));
    selectRole(r); if (h) chooseLevel(true); launch();
  }, role, nick, hard, lang);
  await sleep(200);
  if (escort) await page.evaluate(() => { if (S.escort22) chooseEscort22(escortChoices22()[0]); hide(); });
  await sleep(100);
}
// Continue an existing campaign from the title.
async function continueGame(page) {
  await passSplash(page);
  await page.evaluate(() => { if (shell.title && hasCampaign()) titleContinue(); });
  await sleep(150);
}

async function tapPoint(page, x, y) { await page.touchscreen.tap(x, y); }
// Tap a visible, enabled, not covered button whose onclick+text matches the regexp.
async function tapButton(page, re, log) {
  const pt = await page.evaluate(src => {
    const re = new RegExp(src);
    const els = [...document.querySelectorAll('button')].filter(b => !b.disabled && re.test((b.getAttribute('onclick') || '') + ' ' + b.textContent));
    for (const b of els) {
      b.scrollIntoView({ block: 'center' });
      const r = b.getBoundingClientRect(); if (r.width < 1) continue;
      const x = r.x + r.width / 2, y = r.y + r.height / 2, top = document.elementFromPoint(x, y);
      if (top && (top === b || b.contains(top))) return { x, y, t: b.textContent.trim().slice(0, 30) };
    }
    return null;
  }, re.source);
  if (!pt) return false;
  if (log) log.push('tap ' + pt.t);
  await page.touchscreen.tap(pt.x, pt.y);
  await sleep(80);
  return true;
}

// Seeded PRNG for the bot's own decisions.
function rng(seed) {
  let s = seed >>> 0 || 1;
  const rnd = () => ((s = (Math.imul(s, 1103515245) + 12345) >>> 0) / 4294967296);
  return { rnd, pick: a => a[Math.floor(rnd() * a.length)] };
}

// Problem store with de-duplication; writes OUT/<name>.json.
function problems(name) {
  const map = new Map();
  return {
    map,
    record(kind, msg, extra = {}) {
      const key = kind + '|' + String(msg).replace(/\d{2,}/g, '#').slice(0, 160);
      if (map.has(key)) { map.get(key).count++; return null; }
      const rec = { kind, msg: String(msg), count: 1, ...extra };
      map.set(key, rec);
      console.log('[' + kind + ']', String(msg).slice(0, 300));
      return rec;
    },
    write(extra = {}) {
      const f = path.join(OUT, name + '.json');
      fs.writeFileSync(f, JSON.stringify({ ...extra, problems: [...map.values()] }, null, 1));
      console.log(name + ':', map.size, 'unique problems ->', path.relative(ROOT, f));
      return f;
    },
  };
}
async function shot(page, tag) {
  const f = path.join(OUT, 'shots', tag + '.png');
  try { await page.screenshot({ path: f }); return path.relative(ROOT, f); } catch (e) { return null; }
}

module.exports = { ROOT, DIST, OUT, KEY, serve, launch, openGame, sleep, passSplash, toSetup, quickStart, continueGame, tapPoint, tapButton, rng, problems, shot, base: () => BASE };
