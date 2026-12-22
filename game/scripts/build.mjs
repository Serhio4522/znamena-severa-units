#!/usr/bin/env node
// Rejoins the split source tree into one HTML file.
//   node build.mjs                 -> dist/index.html (byte-identical to the original when sources are untouched)
//   node build.mjs --check FILE    -> also compare dist/index.html with FILE byte by byte (exit 1 on mismatch)
//   node build.mjs --dev           -> dist-dev/: one <script src> per source file (debugging, readable stack traces)
//   node build.mjs --external      -> dist-external/: PNG strips served as real files, not base64
// Order: all files under src/css and src/js are sorted by their numeric prefix (NNN-), across folders.
// Placeholders inside sources:
//   __INLINE_JSON__(path)    compact JSON.stringify of the JSON file
//   __INLINE_TEXT__(path)    file text without the final newline
//   __INLINE_BASE64__(path)  base64 of the file bytes
//   __INLINE_B64MAP__(path)  {"name": "<base64 of dir/name.png>", ...} in manifest order
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';

const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const flag = f => args.includes(f);
const die = m => { console.error('BUILD ERROR: ' + m); process.exit(1); };

function collect(dir, ext) {
  const res = [];
  const walk = d => { for (const e of fs.readdirSync(d, { withFileTypes: true })) { const p = path.join(d, e.name); if (e.isDirectory()) walk(p); else if (e.name.endsWith(ext)) res.push(p); } };
  walk(dir);
  const key = p => { const m = path.basename(p).match(/^(\d+)-/); if (!m) die('file without numeric prefix: ' + p); return Number(m[1]); };
  res.sort((a, b) => key(a) - key(b));
  for (let i = 1; i < res.length; i++) if (key(res[i]) === key(res[i - 1])) die('duplicate order prefix: ' + res[i - 1] + ' / ' + res[i]);
  return res;
}

const read = p => fs.readFileSync(path.join(ROOT, p));
const expanders = {
  JSON: p => JSON.stringify(JSON.parse(read(p).toString('utf8'))),
  TEXT: p => read(p).toString('utf8').replace(/\n$/, ''),
  BASE64: p => read(p).toString('base64'),
  B64MAP: p => { const dir = path.dirname(p), names = JSON.parse(read(p).toString('utf8')); return '{' + names.map(n => JSON.stringify(n) + ': ' + JSON.stringify(read(path.join(dir, n + '.png')).toString('base64'))).join(', ') + '}'; },
};
const expand = s => s.replace(/__INLINE_(JSON|TEXT|BASE64|B64MAP)__\(\s*['"]?([^)'"\s]+)['"]?\s*\)/g, (_, k, p) => expanders[k](p));

const cssFiles = collect(path.join(ROOT, 'src/css'), '.css');
const jsFiles = collect(path.join(ROOT, 'src/js'), '.js');
const tpl = fs.readFileSync(path.join(ROOT, 'src/index.html'), 'utf8');
if (!tpl.includes('<!--@build:css-->') || !tpl.includes('<!--@build:js-->')) die('template placeholders missing');

const cat = files => files.map(f => fs.readFileSync(f, 'utf8')).join('').replace(/\n$/, '');

function copyPublic(dest) { const pub = path.join(ROOT, 'public'); if (fs.existsSync(pub)) fs.cpSync(pub, dest, { recursive: true }); }
function write(dir, html) { fs.rmSync(dir, { recursive: true, force: true }); fs.mkdirSync(dir, { recursive: true }); fs.writeFileSync(path.join(dir, 'index.html'), html); copyPublic(dir); }
const fill = (css, js) => tpl.replace('<!--@build:css-->', () => css).replace('<!--@build:js-->', () => js);

// ---- default: single-file bundle
const bundle = fill(expand(cat(cssFiles)), expand(cat(jsFiles)));
write(path.join(ROOT, 'dist'), bundle);
console.log('dist/index.html', (Buffer.byteLength(bundle) / 1024).toFixed(1) + ' KB from', cssFiles.length, 'css +', jsFiles.length, 'js files');

const ci = args.indexOf('--check');
if (ci >= 0) {
  const ref = fs.readFileSync(path.resolve(args[ci + 1]));
  const got = Buffer.from(bundle);
  if (ref.equals(got)) console.log('CHECK OK: byte-identical to', args[ci + 1], '(' + ref.length + ' bytes)');
  else {
    let i = 0; while (i < ref.length && ref[i] === got[i]) i++;
    const lineNo = ref.subarray(0, i).toString('utf8').split('\n').length;
    console.error('CHECK FAILED: first difference at byte', i, 'line', lineNo, 'sizes', ref.length, got.length);
    process.exit(1);
  }
}

// ---- dev: separate files, 'use strict' prepended on the first line so line numbers stay 1:1
if (flag('--dev')) {
  const dir = path.join(ROOT, 'dist-dev');
  write(dir, '');
  const rel = f => path.relative(path.join(ROOT, 'src'), f).split(path.sep).join('/');
  for (const f of cssFiles) { fs.mkdirSync(path.dirname(path.join(dir, rel(f))), { recursive: true }); fs.writeFileSync(path.join(dir, rel(f)), expand(fs.readFileSync(f, 'utf8'))); }
  for (const f of jsFiles) { fs.mkdirSync(path.dirname(path.join(dir, rel(f))), { recursive: true }); fs.writeFileSync(path.join(dir, rel(f)), "'use strict';" + expand(fs.readFileSync(f, 'utf8'))); }
  const links = cssFiles.map(f => '<link rel="stylesheet" href="' + rel(f) + '">').join('\n');
  const scripts = jsFiles.map(f => '<script src="' + rel(f) + '"></script>').join('\n');
  // template keeps <style>/<script> wrappers around the placeholders: empty them and append tags
  let html = fill('', '').replace("<script>\n'use strict';\n\n</script>", scripts).replace('<style>\n\n</style>', links);
  fs.writeFileSync(path.join(dir, 'index.html'), html);
  console.log('dist-dev/index.html with', jsFiles.length, 'script tags');
}

// ---- external: binary payloads as files (behavior change: async loading; needs http(s) origin, e.g. Capacitor)
if (flag('--external')) {
  const dir = path.join(ROOT, 'dist-external');
  let js = cat(jsFiles);
  const patch = (from, to) => { if (!js.includes(from)) die('external patch anchor not found: ' + from.slice(0, 60)); js = js.replace(from, () => to); };
  patch("Object.entries(__INLINE_B64MAP__(data/fx/manifest.json))", 'Object.entries(' + JSON.stringify(Object.fromEntries(JSON.parse(read('data/fx/manifest.json')).map(n => [n, n]))) + ')');
  patch("pic.src='data:image/png;base64,'+d", "pic.src='assets/fx/'+d+'.png'");
  write(dir, fill(expand(cat(cssFiles)), expand(js)));
  fs.cpSync(path.join(ROOT, 'data/fx'), path.join(dir, 'assets/fx'), { recursive: true });
  console.log('dist-external/index.html', (fs.statSync(path.join(dir, 'index.html')).size / 1024).toFixed(1) + ' KB');
}
