#!/usr/bin/env node
// Ability effect and status icon gallery (src/js/fx/078-ability-fx.js).
//   npm run build && node scripts/fx-gallery/gallery.mjs [--out=work/fx-gallery] [--only=412|360]
// Opens one headless Chrome, starts an arena battle, freezes the turn, puts every status on the
// fighters and plays every abilityFx kind. Saves for each phone size:
//   icons.png               every icon and number badge at 6x
//   statuses-<size>.png     the battlefield with all statuses at once (and -reduced- with reduced motion)
//   strip-<kind>-<size>.png frames 60/200/400/700 ms of the effect around the target
//   effects-<size>.png      all strips stacked (contact sheet)
import fs from 'fs';
import os from 'os';
import path from 'path';
import http from 'http';
import { execFileSync } from 'child_process';
import { fileURLToPath } from 'url';
import puppeteer from 'puppeteer-core';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..');
const arg = (k, d) => (process.argv.find(a => a.startsWith('--' + k + '=')) || '').split('=')[1] || d;
const out = path.resolve(root, arg('out', 'work/fx-gallery'));
const only = arg('only', '');
fs.mkdirSync(out, { recursive: true });
const dir = path.join(root, 'dist');
const types = {
  '.html': 'text/html; charset=utf-8',
  '.js': 'text/javascript',
  '.webp': 'image/webp',
  '.png': 'image/png',
  '.ogg': 'audio/ogg',
  '.json': 'application/json'
};
const server = http.createServer((req, res) => {
  const p = path.join(dir, decodeURIComponent(new URL(req.url, 'http://x').pathname));
  if (!p.startsWith(dir) || !fs.existsSync(p) || fs.statSync(p).isDirectory())
    return (res.writeHead(404), res.end());
  res.writeHead(200, { 'content-type': types[path.extname(p)] || 'application/octet-stream' });
  fs.createReadStream(p).pipe(res);
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const url = `http://127.0.0.1:${server.address().port}/index.html`;
const sleep = ms => new Promise(r => setTimeout(r, ms));
const sizes = [
  { w: 412, h: 915, dpr: 2.625 },
  { w: 360, h: 640, dpr: 2 }
].filter(s => !only || String(s.w) === only);

const profile = fs.mkdtempSync(path.join(os.tmpdir(), 'severa-fx-'));
const browser = await puppeteer.launch({
  executablePath: '/usr/bin/google-chrome',
  headless: true,
  userDataDir: profile,
  args: ['--no-first-run', '--mute-audio', '--js-flags=--max-old-space-size=512']
});
const errors = [];
try {
  const page = await browser.newPage();
  page.on('pageerror', e => errors.push('pageerror: ' + e.message));
  page.on('console', m => m.type() === 'error' && !/favicon/.test(m.text()) && errors.push(m.text()));
  for (const size of sizes) {
    const tag = String(size.w);
    await page.setViewport({
      width: size.w,
      height: size.h,
      deviceScaleFactor: size.dpr,
      isMobile: true,
      hasTouch: true
    });
    await page.evaluateOnNewDocument(() => {
      localStorage.clear();
      let s = 20261219;
      Math.random = () => (s = (Math.imul(s, 1664525) + 1013904223) >>> 0) / 4294967296;
    });
    await page.goto(url, { waitUntil: 'load', timeout: 60000 });
    await sleep(1200);
    await page.evaluate(() => {
      document.getElementById('splash')?.click();
    });
    await sleep(300);
    await page.evaluate(() => document.querySelector('#title [data-act="new"]')?.click());
    await sleep(300);
    await page.evaluate(() => {
      SETTINGS.skipIntro = true;
      draft.nick = 'Test';
      selectRole(0);
      launch();
      if (S.escort22 && typeof chooseEscort22 === 'function') chooseEscort22(escortChoices22()[0]);
      hide();
      practice22(34);
    });
    await sleep(1500);
    // freeze the battle and repaint it ourselves every frame
    const info = await page.evaluate(() => {
      clearTimeout(timer);
      locked = true;
      auto = false;
      JB.intro = null;
      const loop = now => {
        if (!window.__fxPaint) return;
        requestAnimationFrame(loop);
        fieldTime21 = now * 0.001;
        try {
          paintBattle(B, window.__fxActor || actor(), false, []);
        } catch (e) {
          console.error(e.message);
        }
      };
      window.__fxPaint = true;
      requestAnimationFrame(loop);
      const r = document.getElementById('arena').getBoundingClientRect();
      return {
        team: B.team.map(u => u.id + '@' + u.pos),
        foes: B.foes.map(u => u.id + '@' + u.pos),
        arena: [r.x, r.y, r.width, r.height]
      };
    });
    console.log(tag, JSON.stringify(info));
    // icon sheet once
    if (size === sizes[0]) {
      const png = await page.evaluate(() => {
        const kinds = AbilityFx.kinds(),
          k = 6,
          cell = 16 * k,
          cols = 8,
          rows = Math.ceil((kinds.length + 4) / cols);
        const c = document.createElement('canvas');
        c.width = cols * cell;
        c.height = rows * (cell + 18);
        const g = c.getContext('2d');
        g.fillStyle = '#3b4a3a';
        g.fillRect(0, 0, c.width, c.height);
        g.imageSmoothingEnabled = false;
        g.font = '11px sans-serif';
        g.fillStyle = '#fff';
        const items = kinds
          .map(n => [n, AbilityFx.badge(n)])
          .concat([
            ['3', AbilityFx.number(3)],
            ['x2', AbilityFx.number('x2', '#ffd0c0')],
            ['+12', AbilityFx.number('+12')],
            ['0123', AbilityFx.number('0123456789')]
          ]);
        items.forEach(([n, ic], i) => {
          const x = (i % cols) * cell,
            y = Math.floor(i / cols) * (cell + 18),
            kk = ic.width > 14 ? Math.max(1, Math.floor((cell - 8) / ic.width)) : k;
          g.drawImage(
            ic,
            x + (cell - ic.width * kk) / 2,
            y + (cell - ic.height * kk) / 2,
            ic.width * kk,
            ic.height * kk
          );
          g.fillStyle = '#fff';
          g.fillText(n, x + 4, y + cell + 12);
        });
        return c.toDataURL('image/png');
      });
      fs.writeFileSync(path.join(out, 'icons.png'), Buffer.from(png.split(',')[1], 'base64'));
    }
    // every status on the field at once
    await page.evaluate(() => {
      const t = B.team,
        f = B.foes;
      const put = (u, list) => u && (u.statuses = list);
      put(t[0], [{ kind: 'invuln', turns: 1 }]);
      put(t[1], [
        { kind: 'block', turns: 2, charges: 3 },
        { kind: 'buff-dmg', turns: 1 }
      ]);
      put(t[2], [{ kind: 'absorb', turns: 1, charges: 1 }]);
      put(t[3], [
        { kind: 'rage', turns: 1 },
        { kind: 'lifesteal', turns: 1 }
      ]);
      put(t[4], [{ kind: 'buff-move', turns: 1 }, { kind: 'buff-range', turns: 1 }, { kind: 'give-turn' }]);
      put(t[5], [{ kind: 'brace', turns: 1 }]);
      if (t[6]) {
        t[6].guard = true;
        t[6].burning = true;
      }
      put(f[0], [
        { kind: 'mark', turns: 1, mul: 3 },
        { kind: 'curse', turns: 2 },
        { kind: 'poison', turns: 2 },
        { kind: 'burn' },
        { kind: 'stun' }
      ]);
      for (const u of f.slice(1))
        u.statuses = [
          { kind: 'disarm', turns: 1 },
          { kind: 'frost', turns: 1 }
        ];
    });
    await sleep(400);
    const arena = await page.evaluate(() => {
      const r = document.getElementById('arena').getBoundingClientRect();
      return { x: r.x, y: r.y, width: r.width, height: r.height };
    });
    await page.screenshot({ path: path.join(out, 'statuses-' + tag + '.png'), clip: arena });
    await page.screenshot({ path: path.join(out, 'full-' + tag + '.png') });
    // reduced motion: same statuses, no bobbing or pulsing
    await page.evaluate(() => (SETTINGS.reducedMotion = true));
    await sleep(300);
    await page.screenshot({ path: path.join(out, 'statuses-reduced-' + tag + '.png'), clip: arena });
    await page.evaluate(() => (SETTINGS.reducedMotion = null));
    // effect strips: clear statuses, play each kind on a fighter, capture frames around it
    await page.evaluate(() => {
      for (const u of all(B)) {
        u.statuses = [];
        u.guard = u.burning = false;
      }
    });
    const kinds = await page.evaluate(() => AbilityFx.kinds());
    const strips = [];
    for (const kind of kinds) {
      const box = await page.evaluate(k => {
        const tgt =
          k === 'curse' ||
          k === 'mark' ||
          k === 'poison' ||
          k === 'burn' ||
          k === 'disarm' ||
          k === 'stun' ||
          k === 'frost'
            ? B.foes[0]
            : B.team[2];
        const caster = B.team[4];
        const p = juicePoint21(tgt.pos),
          a = Juice.rel(document.getElementById('app'));
        const opts = { charges: 3, mul: 2, value: k === 'trade-coin' ? 15 : k.startsWith('heal') ? 24 : 0 };
        if (['mark', 'give-turn', 'curse', 'heal-strong'].includes(k)) opts.from = caster;
        const target = k === 'trade-coin' ? { x: p.x, y: p.y - p.h * 0.1 } : tgt;
        if (['block', 'invuln', 'absorb', 'mark', 'buff-move', 'buff-range'].includes(k)) {
          tgt.statuses = [{ kind: k, charges: 3, mul: 2, turns: 1 }];
          setTimeout(() => (tgt.statuses = []), 1400);
        }
        abilityFx(k, target, opts);
        const s = Math.round(p.w * 1.7);
        return {
          x: Math.max(0, a.x + p.x - s / 2),
          y: Math.max(0, a.y + p.y - s * 0.62),
          width: s,
          height: s
        };
      }, kind);
      const frames = [];
      const t0 = Date.now();
      for (const ms of [60, 200, 400, 700]) {
        const wait =
          ms + (['mark', 'give-turn', 'curse', 'heal-strong'].includes(kind) ? 260 : 0) - (Date.now() - t0);
        if (wait > 0) await sleep(wait);
        const f = path.join(out, `_f-${kind}-${ms}.png`);
        await page.screenshot({ path: f, clip: box });
        frames.push(f);
      }
      const strip = path.join(out, `strip-${kind}-${tag}.png`);
      execFileSync('python3', ['-I', path.join(root, 'scripts/fx-gallery/strip.py'), strip, kind, ...frames]);
      frames.forEach(f => fs.unlinkSync(f));
      strips.push(strip);
      await sleep(900);
    }
    execFileSync('python3', [
      '-I',
      path.join(root, 'scripts/fx-gallery/strip.py'),
      '--stack',
      path.join(out, `effects-${tag}.png`),
      ...strips
    ]);
    await page.evaluate(() => (window.__fxPaint = false));
  }
} finally {
  await browser.close();
  server.close();
  fs.rmSync(profile, { recursive: true, force: true });
}
console.log(errors.length ? 'ERRORS:\n' + errors.join('\n') : 'no page errors');
console.log('saved to', out);
