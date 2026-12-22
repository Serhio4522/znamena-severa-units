import {loadGame} from './load.mjs';
import fs from 'fs';
const G=loadGame();
G.S=G.fresh(false,0,'T');
const J=G.jobs;
// sources
const recruit=new Set(Object.keys(G.stock));
const reach={};for(const d of Object.values(J))for(const e of d.next)(reach[e.to]??=[]).push(d.id+'('+e.xp+'оп/'+e.price+'м)');
const rows=[];
for(const d of Object.values(J)){
  const u=G.fighter({id:d.id,hp:d.hp},0);
  const t=G.traits(u);
  rows.push({id:d.id,name:d.name,pic:d.pic,tier:d.tier,role:d.role??'',lead:d.lead?1:0,hp:d.hp,pow:d.pow,def:d.def,ward:t.ward,phase:t.phase,ini:d.ini,pace:G.pace(u),range:d.id==='gunner'?99:G.reachOf(d),dmg:G.arcane(d)?'arc':d.ranged?'reach':'basic',skill:d.skill||'',wage:d.wage,cost:G.stock[d.id]??'',next:d.next.map(e=>e.to+'/'+e.xp+'/'+e.price).join(' '),from:(reach[d.id]||[]).join(' ')});
}
fs.writeFileSync('units.json',JSON.stringify(rows,null,1));
const hdr=['id','name','pic','tier','role','hp','pow','def','ward','phase','ini','pace','range','dmg','skill','wage','cost','next'];
console.log(hdr.join('\t'));
for(const r of rows)console.log(hdr.map(h=>r[h]).join('\t'));
