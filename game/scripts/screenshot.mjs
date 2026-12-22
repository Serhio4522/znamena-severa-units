#!/usr/bin/env node
// Скриншот игры в мобильном вьюпорте через Playwright + системный Google Chrome.
//
//   node scripts/screenshot.mjs [опции]
//     --dir=dist|game     что раздавать (по умолчанию dist, если есть, иначе game)
//     --wait=3000         сколько ждать после загрузки, мс
//     --out=имя.png       имя файла в work/shots/ (по умолчанию shot-<время>.png)
//     --width=412 --height=915
//     --tap=x,y           тапнуть в точку перед ожиданием (можно несколько раз)
//     --headed            показать окно браузера
//
// Код выхода 1, если в консоли страницы были ошибки (console.error / pageerror).
import http from 'node:http';
import { createReadStream, existsSync, mkdirSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import path from 'node:path';
import { chromium } from 'playwright';

const root = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = Object.fromEntries(
  process.argv.slice(2).map((a) => {
    const m = a.match(/^--([^=]+)(?:=(.*))?$/);
    return m ? [m[1], m[2] ?? true] : [a, true];
  }),
);
const taps = process.argv.slice(2).filter((a) => a.startsWith('--tap=')).map((a) => a.slice(6).split(',').map(Number));

const dirName = args.dir || (existsSync(path.join(root, 'dist', 'index.html')) ? 'dist' : 'game');
const serveDir = path.join(root, dirName);
const waitMs = Number(args.wait ?? 3000);
const width = Number(args.width ?? 412);
const height = Number(args.height ?? 915);
const shotsDir = path.join(root, 'work', 'shots');
mkdirSync(shotsDir, { recursive: true });
const stamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
const outFile = path.join(shotsDir, args.out || `shot-${stamp}.png`);

const MIME = {
  '.html': 'text/html; charset=utf-8', '.js': 'text/javascript', '.mjs': 'text/javascript',
  '.css': 'text/css', '.json': 'application/json', '.png': 'image/png', '.webp': 'image/webp',
  '.jpg': 'image/jpeg', '.svg': 'image/svg+xml', '.ogg': 'audio/ogg', '.opus': 'audio/ogg',
  '.m4a': 'audio/mp4', '.mp3': 'audio/mpeg', '.wav': 'audio/wav', '.woff2': 'font/woff2',
};

// Минимальный статический сервер (только чтение, только внутри serveDir).
const server = http.createServer((req, res) => {
  let p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
  if (p.endsWith('/')) p += 'index.html';
  const file = path.join(serveDir, path.normalize(p));
  if (!file.startsWith(serveDir) || !existsSync(file) || !statSync(file).isFile()) {
    res.writeHead(404); res.end('not found'); return;
  }
  res.writeHead(200, { 'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream' });
  createReadStream(file).pipe(res);
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const url = `http://127.0.0.1:${server.address().port}/`;

const errors = [];
const browser = await chromium.launch({
  channel: 'chrome', // /usr/bin/google-chrome — без скачивания отдельного Chromium
  headless: !args.headed,
  args: ['--autoplay-policy=no-user-gesture-required'],
});
try {
  const context = await browser.newContext({
    viewport: { width, height },
    deviceScaleFactor: 2.625,
    isMobile: true,
    hasTouch: true,
    locale: 'ru-RU',
    userAgent:
      'Mozilla/5.0 (Linux; Android 14; Pixel 7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0 Mobile Safari/537.36',
  });
  const page = await context.newPage();
  page.on('console', (m) => {
    if (m.type() !== 'error') return;
    const where = m.location()?.url;
    if (/\/favicon\.ico$/.test(where || '')) return; // браузер сам просит favicon, игре он не нужен
    errors.push(`console.error: ${m.text()}${where ? `  [${where}]` : ''}`);
  });
  page.on('pageerror', (e) => errors.push(`pageerror: ${e.message}`));
  page.on('requestfailed', (r) => errors.push(`requestfailed: ${r.url()} ${r.failure()?.errorText}`));
  page.on('response', (r) => { if (r.status() >= 400) errors.push(`HTTP ${r.status()}: ${r.url()}`); });

  await page.goto(url, { waitUntil: 'load' });
  for (const [x, y] of taps) { await page.touchscreen.tap(x, y); await page.waitForTimeout(400); }
  await page.waitForTimeout(waitMs);
  await page.screenshot({ path: outFile });
} finally {
  await browser.close();
  server.close();
}

console.log(`Раздавалось: ${dirName}/  (${url})`);
console.log(`Скриншот: ${outFile}`);
if (errors.length) {
  console.log(`Ошибки в консоли (${errors.length}):`);
  for (const e of errors) console.log('  ' + e);
  process.exitCode = 1;
} else {
  console.log('Ошибок в консоли нет.');
}
