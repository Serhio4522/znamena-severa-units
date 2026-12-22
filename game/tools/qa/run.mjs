#!/usr/bin/env node
// QA bots for «Знамёна Севера». Builds dist/ and runs the bots one after another (one Chrome at a time).
//   npm run qa                      all bots with default sizes
//   npm run qa -- i18n edge         only the named bots
//   QA_MONKEY_STEPS=3000 QA_SCENARIO_CAMPAIGNS=4 QA_SEED=21 npm run qa
//   QA_SKIP_BUILD=1 to test the existing dist/, QA_DIST=<dir> for another build.
// Reports: work/qa/*.json, screenshots in work/qa/shots/.
import { spawnSync } from 'node:child_process';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const here = path.dirname(fileURLToPath(import.meta.url));
const root = path.resolve(here, '../..');
const seed = process.env.QA_SEED || '21';
const bots = {
  i18n: ['i18n-check.cjs'],
  edge: ['edge.cjs'],
  scenario: ['scenario.cjs', process.env.QA_SCENARIO_CAMPAIGNS || '4', seed],
  monkey: ['monkey.cjs', process.env.QA_MONKEY_STEPS || '3000', seed]
};
const want = process.argv.slice(2).filter(a => bots[a]);
const list = want.length ? want : Object.keys(bots);
if (!process.env.QA_SKIP_BUILD && !process.env.QA_DIST) {
  const b = spawnSync('node', ['scripts/build.mjs'], { cwd: root, stdio: 'inherit' });
  if (b.status) process.exit(b.status);
}
let failed = 0;
for (const name of list) {
  const [file, ...args] = bots[name];
  console.log('\n=== ' + name + ' ' + args.join(' '));
  const env = { SPEED: name === 'monkey' ? '4' : '6', ...process.env };
  const r = spawnSync('node', [path.join(here, file), ...args], { cwd: root, stdio: 'inherit', env });
  if (r.status) failed++;
}
console.log('\nReports in work/qa/. Bots with a crash: ' + failed);
process.exit(failed ? 1 : 0);
