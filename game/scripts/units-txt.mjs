// Generates docs/UNITS.txt: every unit, its stats, skill, family, passive and promotion tree, from the built game.
// Usage: npm run build && node scripts/units-txt.mjs
import fs from 'fs';
import path from 'path';
import {fileURLToPath} from 'url';
import {loadGame} from '../tools/sim/load.mjs';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'..');
const G=loadGame('skillFamilies,personalPerks,merchantPerkText22:typeof merchantPerkText22==="function"?merchantPerkText22:null');
G.S=G.fresh(false,0,'T');
const J=G.jobs, A=G.abilities, F=G.skillFamilies, P=G.personalPerks, stock=G.stock;
const parents={};for(const d of Object.values(J))for(const e of d.next)(parents[e.to]??=[]).push(d.id);
const roots=Object.keys(J).filter(k=>!parents[k]);
const siteName=i=>{const s=G.sites[i];return (Array.isArray(s)?s[0]:s?.name)||('точка '+i)};
const hireAt={};
G.sites.forEach((s,i)=>{let pool=[];try{pool=G.localPool(i)||[]}catch(e){}for(const id of pool)(hireAt[id]??=new Set()).add(siteName(i))});
const clean=s=>String(s??'').replace(/<[^>]+>/g,'').replace(/\s+/g,' ').trim();
function info(id){
  const d=J[id];const out=[];
  out.push(`ОЗ ${d.hp}, атака ${d.pow}, броня ${d.def}, инициатива ${d.ini}${d.ranged?', дальний бой':''}, жалованье ${d.wage}/день`);
  if(stock[id]!=null)out.push(`наём: ${stock[id]} золота${hireAt[id]?' ('+[...hireAt[id]].join(', ')+')':''}`);
  if(d.family&&F[d.family])out.push(`семья: ${F[d.family][0]}`);
  if(d.skill&&A[d.skill])out.push(`умение: ${A[d.skill][0]}. ${clean(A[d.skill][1])}`);
  const pk=P?.[id]?.text||(typeof d.passive==='string'?d.passive:d.passive?.text);
  if(pk)out.push(`пассивка: ${clean(pk)}`);
  if(G.merchantPerkText22){try{const t=clean(G.merchantPerkText22(id));if(t)out.push(`торговля: ${t}`)}catch(e){}}
  return out;
}
const lines=[];const seen=new Set();
function walk(id,depth,xp){
  const d=J[id];const pad='    '.repeat(depth);
  const again=seen.has(id);seen.add(id);
  lines.push(`${pad}${depth?'└─ ':''}${d.name} [${id}], тир ${d.tier}${xp!=null?`, повышение за ${xp} опыта`:''}${again?' (см. выше)':''}`);
  if(again)return;
  for(const s of info(id))lines.push(`${pad}${depth?'     ':''}  · ${s}`);
  for(const e of d.next)walk(e.to,depth+1,e.xp);
}
const tree=id=>{const ids=new Set();const go=k=>{if(ids.has(k))return;ids.add(k);for(const e of J[k].next)go(e.to)};go(id);return ids};
const hireable=roots.filter(r=>[...tree(r)].some(k=>stock[k]!=null));
const other=roots.filter(r=>!hireable.includes(r));
lines.push('ЗНАМЁНА СЕВЕРА — ЮНИТЫ И ПРОКАЧКА');
lines.push(`Версия ${JSON.parse(fs.readFileSync(path.join(root,'package.json'),'utf8')).version}. Файл собран автоматически из данных игры (scripts/units-txt.mjs).`);
lines.push(`Всего юнитов: ${Object.keys(J).length}. Первый выбор ветки задаёт семью умения, дальше открываются только её разновидности.`);
lines.push('');lines.push('СЕМЬИ УМЕНИЙ');
for(const [k,v] of Object.entries(F))lines.push(`  ${v[0]} (${k})`);
lines.push('');lines.push('='.repeat(70));lines.push('ЛИНИИ, КОТОРЫЕ МОЖНО НАНЯТЬ');lines.push('='.repeat(70));
for(const r of hireable){lines.push('');walk(r,0,null)}
lines.push('');lines.push('='.repeat(70));lines.push('ГЕРОИ, СОПЕРНИКИ, ВРАГИ И БОССЫ');lines.push('='.repeat(70));
for(const r of other){lines.push('');walk(r,0,null)}
const missed=Object.keys(J).filter(k=>!seen.has(k));
if(missed.length){lines.push('');lines.push('ПРОЧИЕ');for(const k of missed)walk(k,0,null)}
fs.writeFileSync(path.join(root,'docs/UNITS.txt'),lines.join('\n')+'\n');
console.log('docs/UNITS.txt',lines.length,'lines,',Object.keys(J).length,'units');
