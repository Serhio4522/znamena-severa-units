import {G} from './battle.mjs';
import fs from 'fs';
const J=G.jobs;
const roots=[...Object.keys(G.stock),'hero','prelate','shade','woods'];
const best={};
for(const r of roots){
  const q=[{id:r,gold:G.stock[r]||0,xp:0,path:[r]}];
  while(q.length){const c=q.shift();const p=best[c.id];
    if(p&&p.gold<=c.gold&&p.xp<=c.xp)continue;
    if(!p||c.gold<p.gold||(c.gold===p.gold&&c.xp<p.xp))best[c.id]=c;
    for(const e of J[c.id].next)q.push({id:e.to,gold:c.gold+e.price,xp:c.xp+e.xp,path:[...c.path,e.to]});
  }
}
const rr=JSON.parse(fs.readFileSync('rr.json'));const slot=JSON.parse(fs.readFileSync('slot.json'));
const sc={};for(const t in rr)for(const [k,v] of rr[t])sc[k]={rr:Math.round(v*100)};for(const t in slot)for(const [k,v] of slot[t])(sc[k]??={}).slot=Math.round(v*100);
const out=[];
for(const [id,c] of Object.entries(best)){const d=J[id];out.push([d.tier,id,d.name,c.gold,c.xp,d.wage,sc[id]?.rr??'',sc[id]?.slot??'',c.path.join('>')])}
out.sort((a,b)=>a[0]-b[0]||a[3]-b[3]);
console.log(['tier','id','name','gold','xp','wage','rr','slot','path'].join('\t'));
for(const r of out)console.log(r.join('\t'));
fs.writeFileSync('paths.tsv',out.map(r=>r.join('\t')).join('\n'));
