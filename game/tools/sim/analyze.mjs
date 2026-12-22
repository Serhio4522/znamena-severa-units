import fs from 'fs';
const f=process.argv[2]||'batch_oracle.json';
const all=JSON.parse(fs.readFileSync(f)).filter(l=>!l.err);
const avg=a=>a.length?a.reduce((x,y)=>x+y,0)/a.length:NaN;
for(const hard of [false,true])for(const role of [0,1,2,3]){
  const L=all.filter(l=>l.role===role&&l.hard===hard);if(!L.length)continue;
  console.log(`\n== ${L[0].mode} ${hard?'hard':'norm'} role ${role} (n=${L.length})`);
  const rows=[];
  for(const d of [1,2,3,4,5,6,8,10,12,15,18,21,24,27]){
    const ds=L.map(l=>l.days.find(x=>x.day===d)).filter(Boolean);if(ds.length<3)continue;
    rows.push(`d${d}(n${ds.length}) gold ${avg(ds.map(x=>x.gold)).toFixed(0)} inc ${avg(ds.map(x=>x.income)).toFixed(0)} pay ${avg(ds.map(x=>x.payroll)).toFixed(0)} size ${avg(ds.map(x=>x.army.length)).toFixed(1)} tier ${avg(ds.map(x=>x.tier)).toFixed(2)} held ${avg(ds.map(x=>x.held)).toFixed(1)} botsAlive ${avg(ds.map(x=>x.bots.filter(b=>!b.out).length)).toFixed(1)} botLvl ${avg(ds.flatMap(x=>x.bots.filter(b=>!b.out).map(b=>b.lvl))).toFixed(1)} botSize ${avg(ds.flatMap(x=>x.bots.filter(b=>!b.out).map(b=>b.size))).toFixed(1)}`);
  }
  console.log(rows.join('\n'));
  // kill days
  const kd=[];for(const l of L){const first=k=>{const d=l.days.find(x=>x.bots.filter(b=>b.out).length>=k);return d?d.day:null};kd.push([1,2,3].map(first))}
  console.log('bot kills by day (1st,2nd,3rd):',[0,1,2].map(k=>avg(kd.map(x=>x[k]).filter(x=>x!=null)).toFixed(1)).join(', '),' baron day:',avg(L.map(l=>{const d=l.days.find(x=>x.baron);return d?d.day:null}).filter(x=>x!=null)).toFixed(1));
  console.log('battles/run',avg(L.map(l=>l.battles.length)).toFixed(1),'losses(battles lost)',avg(L.map(l=>l.battles.filter(b=>!b.win).length)).toFixed(1),'promos',avg(L.map(l=>l.promos.length)).toFixed(1),'hires',avg(L.map(l=>l.hires.length)).toFixed(1),'gold: hire',avg(L.map(l=>l.hireGold)).toFixed(0),'promo',avg(L.map(l=>l.promoGold)).toFixed(0),'heal',avg(L.map(l=>l.healGold)).toFixed(0),'defends',avg(L.map(l=>l.defends||0)).toFixed(1),'yields',avg(L.map(l=>l.yields||0)).toFixed(1));
  const rates={};for(const l of L)for(const b of l.battles)rates[b.rate]=(rates[b.rate]||0)+1;console.log('battle rate distribution',JSON.stringify(rates));
  const ends={};for(const l of L)ends[l.end]=(ends[l.end]||0)+1;console.log('ends',JSON.stringify(ends));
  // final army
  console.log('final armies sample:',L.slice(0,3).map(l=>l.days[l.days.length-1].army.join(',')).join(' | '));
  const deaths=L.filter(l=>l.end===-2).map(l=>{const b=l.battles[l.battles.length-1];return `d${b.day}@${b.i} j${b.j} r${b.rate} [${b.foes}]`});if(deaths.length)console.log('hero deaths:',deaths.join(' ; '));
}
