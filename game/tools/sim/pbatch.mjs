// Parallel campaign batch: one child process per (mode, difficulty, role) cell.
//   node pbatch.mjs N [modes=rate,oracle] [jobs=3]      env TAG=name writes out/batch_<TAG>.json
// Prints the same per-cell summary as batch.mjs plus hero falls, gold and bots alive.
import { fork } from 'child_process';
import fs from 'fs';
import path from 'path';
import { fileURLToPath } from 'url';
const here = path.dirname(fileURLToPath(import.meta.url));

if (process.argv[2] === '--cell') {
  const { runCampaign } = await import('./campaign.mjs');
  const [mode, hard, role, N] = [process.argv[3], process.argv[4] === 'hard', +process.argv[5], +process.argv[6]];
  const res = [];
  for (let s = 1; s <= N; s++) {
    let l;
    try {
      l = runCampaign(role, hard, s, { mode, maxRate: 2 });
    } catch (e) {
      l = { err: String(e.stack).slice(0, 400), role, hard, seed: s };
    }
    res.push({ ...l, mode });
  }
  process.send(res);
  process.exit(0);
}

const N = +process.argv[2] || 20,
  modes = (process.argv[3] || 'rate,oracle').split(','),
  jobs = +process.argv[4] || 3;
const cells = [];
for (const mode of modes) for (const hard of [false, true]) for (const role of [0, 1, 2, 3]) cells.push([mode, hard, role]);
const avg = a => (a.length ? (a.reduce((x, y) => x + y, 0) / a.length).toFixed(1) : '-');
const results = new Map();
function summary([mode, hard, role], res) {
  const ok = res.filter(l => !l.err);
  const wins = ok.filter(l => l.end === 1),
    dead = ok.filter(l => l.end === -2),
    tout = ok.filter(l => l.end === -1);
  const botsAt = d => avg(ok.map(l => l.days.find(x => x.day === d)).filter(Boolean).map(x => x.bots.filter(b => !b.out).length));
  const goldAt = d => avg(ok.map(l => l.days.find(x => x.day === d)).filter(Boolean).map(x => x.gold));
  const tierEnd = avg(ok.map(l => l.days[l.days.length - 1].tier));
  return (
    `${mode} ${hard ? 'hard' : 'norm'} role${role}: win ${wins.length}/${res.length} (${Math.round((100 * wins.length) / res.length)}%) dead ${dead.length} timeout ${tout.length} err ${res.length - ok.length}` +
    ` | winDay ${avg(wins.map(l => l.endDay))} falls ${avg(ok.map(l => l.falls || 0))} lost ${avg(ok.map(l => l.lost))}` +
    ` | gold d5 ${goldAt(5)} d10 ${goldAt(10)} d15 ${goldAt(15)} end ${avg(ok.map(l => l.gold))} | tierEnd ${tierEnd}` +
    ` | bots d4 ${botsAt(4)} d8 ${botsAt(8)} d12 ${botsAt(12)} d16 ${botsAt(16)}` +
    (res.length - ok.length ? '\n   ERR ' + res.find(l => l.err).err : '')
  );
}
let next = 0;
await new Promise(done => {
  let running = 0;
  const launch = () => {
    while (running < jobs && next < cells.length) {
      const cell = cells[next++];
      running++;
      const child = fork(fileURLToPath(import.meta.url), ['--cell', cell[0], cell[1] ? 'hard' : 'norm', cell[2], N], { cwd: here });
      child.on('message', res => results.set(cell.join(), res));
      child.on('exit', () => {
        running--;
        const res = results.get(cell.join()) || [];
        console.log(summary(cell, res));
        if (next >= cells.length && !running) done();
        else launch();
      });
    }
  };
  launch();
});
const all = cells.flatMap(c => results.get(c.join()) || []);
fs.mkdirSync(path.join(here, 'out'), { recursive: true });
fs.writeFileSync(path.join(here, 'out', 'batch_' + (process.env.TAG || modes.join('_')) + '.json'), JSON.stringify(all));
