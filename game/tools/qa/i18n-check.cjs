#!/usr/bin/env node
// Static i18n check: every Cyrillic string literal in src/js is run through the game's own
// translateText() for en and bg. Leftover Russian is reported with file and line.
// Literals glued on one line are also checked joined with a number, as they appear at runtime.
// Usage: node tools/qa/i18n-check.cjs   -> work/qa/i18n.json
const fs = require('fs');
const path = require('path');
const { ROOT, launch, openGame, problems } = require('./lib.cjs');
const P = problems('i18n');
const files = [];
(function walk(d) { for (const f of fs.readdirSync(d)) { const p = path.join(d, f); if (fs.statSync(p).isDirectory()) walk(p); else if (p.endsWith('.js')) files.push(p); } })(path.join(ROOT, 'src/js'));
const lits = [];
for (const f of files.sort()) {
  const rel = path.relative(ROOT, f);
  fs.readFileSync(f, 'utf8').split('\n').forEach((l, n) => {
    if (l.length > 3000 || /^\s*\/\//.test(l)) return;
    const parts = [];
    for (const m of l.matchAll(/'((?:[^'\\]|\\.)*)'|"((?:[^"\\]|\\.)*)"|`([^`]*)`/g)) {
      const s = m[1] ?? m[2] ?? m[3];
      if (/[А-Яа-яЁё]/.test(s)) { lits.push({ at: rel + ':' + (n + 1), s }); parts.push(s); }
    }
    if (parts.length > 1) lits.push({ at: rel + ':' + (n + 1), s: parts.join('7'), joined: true });
  });
}
(async () => {
  const b = await launch();
  try {
    const p = await openGame(b, {});
    const res = await p.evaluate(lits => {
      const out = [];
      const keep = gameLang;
      for (const lang of ['en', 'bg']) {
        gameLang = lang;
        for (const { at, s, joined } of lits) {
          const plain = s.replace(/<[^>]*>/g, ' ').replace(/&[a-z]+;/g, ' ').replace(/@@PLAYER@@/g, '');
          const t = translateText(plain);
          const bad = lang === 'en' ? t.match(/[А-Яа-яЁё][А-Яа-яЁё.\- ]*/g) : t.match(/\S*[ыэЫЭёЁ]\S*/g);
          if (bad) { const left = [...new Set(bad.map(x => x.trim()).filter(x => x.length > 1))].slice(0, 6); if (left.length) out.push({ lang, at, joined: !!joined, src: s.slice(0, 140), left }); }
        }
      }
      gameLang = keep;
      return out;
    }, lits);
    // Strings that are data keys, language labels or comments in code are not shown to the player.
    const ignore = /Русский|Български|^\s*$/;
    for (const r of res) if (!r.left.every(x => ignore.test(x))) P.record('untranslated-' + r.lang, r.at + ' ' + r.left.join(' | '), r);
    console.log('literals', lits.length, 'problems en', res.filter(r => r.lang === 'en').length, 'bg', res.filter(r => r.lang === 'bg').length);
  } finally {
    P.write({ literals: lits.length });
    await b.close();
  }
})();
