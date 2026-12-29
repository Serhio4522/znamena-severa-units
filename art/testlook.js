// Помощник проверки (testlook.py). Время идёт только по команде, поэтому картинки повторяемы.
// look.row(id,{crit:1|hit:1|skill:N, foe:[x,y], mate:[x,y], turn:1}) — строка; клетки: [2,0] сосед справа, [1,-1] справа вверх, [4,0] через одну.
// await look.sheet([строки], [мс от попадания], 'имя', {w,h,zoom}) — раскадровка в out/имя.png. await look.sweep('hero_mag_') — прогон всех способностей и критов ветки: ошибки, зависания.
sound=false;try{ac&&ac.suspend();AudioContext.prototype.resume=()=>Promise.resolve();AudioBufferSourceNode.prototype.start=()=>{}}catch(e){}      // проверки всегда без звука
window.requestAnimationFrame = () => 0;
window.look = (() => {
 let T0 = performance.now(); const st = cv.style; st.cssText = 'position:fixed;left:0;top:0;width:1000px;height:760px;z-index:9';
 const run = (ms, q = 33) => { for (let t = 0; t < ms; t += q) { T0 += q; frame(T0) } }, sleep = ms => new Promise(r => setTimeout(r, ms));
 const warm = async id => { let n = 0; const u = by[id]; while (u.img && !u.img.get() && n++ < 100) await sleep(20); await sleep(120) };
 const setup = (id, o = {}) => { document.querySelector('#reset').onclick(); pick(id); pos = [0, 0]; face = 1; const e = foes.filter(q => !friend(q)), m = foes.filter(q => friend(q)); foes = [e[0]]; e[0].c = [...(o.foe || [2, 0])]; if (o.mate && m[0]) { m[0].c = [...o.mate]; foes.push(m[0]) } (o.more || []).forEach((c, i) => { if (e[i + 1]) { e[i + 1].c = [...c]; foes.push(e[i + 1]) } }); wayKey = ''; run(66); return e[0] };
 const go = (id, o) => { const q = setup(id, o); if (o.skill !== undefined) { user('skill' + o.skill) } else { critNow = o.crit ? 1 : 0; const l = []; strike(l, pos, face, q); begin(l, null, 'side') } return q };
 const row = (id, o = {}) => ({ id, o });
 async function sheet(rows, times, name, S = {}) {
  const w = S.w || 250, h = S.h || 210, z = S.zoom || 2, C = document.createElement('canvas'); C.width = w * z * times.length; C.height = h * z * rows.length; const g = C.getContext('2d'); g.imageSmoothingEnabled = false; zoom = z;
  for (let r = 0; r < rows.length; r++) {
   const { id, o } = rows[r]; pick(id); run(33); await warm(id); go(id, o); while (job && job.q[job.i].a === 'turn') run(33); run(33); let t = 33; const s = job && job.q[job.i], T = !s ? 400 : s.crit ? s.crit.T : s.hitT || (s.shot ? s.shot.t0 + s.shot.ms : 400), c = o.foe || [2, 0];
   times.forEach((q, k) => { const at = Math.max(33, T + q); while (t < at) { run(33); t += 33 } const D = cv.width / W; g.drawImage(cv, (ox + c[0] * HW / 4 - w / 2) * D, (oy + c[1] * HR / 2 - h * .68) * D, w * D, h * D, k * w * z, r * h * z, w * z, h * z) });
   g.fillStyle = '#fff'; g.font = '14px sans-serif'; g.fillText(by[id].name + ' ' + (o.skill !== undefined ? by[id].ab[o.skill].n : o.crit ? 'крит' : 'удар') + ' ' + c + '  T=' + Math.round(T), 6, r * h * z + 16); run(4000, 65)
  }
  await fetch('/save/' + name, { method: 'POST', body: C.toDataURL('image/png') }); return name + ' ' + C.width + 'x' + C.height }
 async function sweep(pre, o = {}) {
  const bad = [], seen = {}; let n = 0, slow = 0; zoom = 1; for (const id of Object.keys(by).filter(i => i.startsWith(pre))) { const u = by[id]; pick(id); run(33);
   if (u.anims.crit) for (const c of u.range > 1 ? [[4, 0], [-3, -1], [0, 2]] : [[2, 0], [-1, -1], [1, 1]]) { try { go(id, { crit: 1, foe: c }); run(5200, 65); n++; if (job) bad.push('завис крит ' + id + c) } catch (e) { bad.push(id + c + ' ' + e.message) } }
   if (!o.crits) for (let i = 0; i < u.ab.length; i++) { const k = u.ab[i].n; if (seen[k]) continue; seen[k] = 1; try { setup(id, { foe: [4, 0], mate: [-2, 0] }); user('skill' + i); const a = performance.now(); run(5200, 65); bad.push(...lost().map(x => id + ' ' + k + ': ' + x)); if (window.LOST) { bad.push('пропал ' + k + ' ' + LOST); LOST = 0 } slow = Math.max(slow, (performance.now() - a) / 80); n++; if (job) bad.push('зависла ' + k) } catch (e) { bad.push(id + ' ' + k + ' ' + e.message) } } await sleep(0) }
  return JSON.stringify({ n, msPerFrame: +slow.toFixed(1), bad }) }
 const lost = () => foes.filter(q => q.c[0] + q.c[1] & 1).map(q => (q.unit ? q.unit.name : 'мишень') + ' между клеток ' + q.c);
 const abil = id => by[id].ab.map((a, i) => i + ' ' + a.n + (a.r && a.r.pw ? ' PW.' + a.r.pw : '')).join('\n');
 return { run, setup, go, row, sheet, sweep, lost, abil, warm } })(); 'look готов'
