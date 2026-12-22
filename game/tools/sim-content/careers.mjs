// Run npm run build first. Exercise the shipped data and the real recruitment gate.
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {loadGame} from './load.mjs';

const G = loadGame('leaders,careerOptions');
const dictionary=JSON.parse(fs.readFileSync(new URL('../../data/i18n/word-pairs.json',import.meta.url)));
const reached=new Set();
let count=0;
function family(d) {
  if(d.lead) return 'leader-'+d.role;
  if(['sword','spear'].includes(d.cls))return 'foot';
  return d.cls;
}
function verify(id,previousXP=0){
  const d=G.jobs[id];
  reached.add(id);
  assert.ok(d.next.length<=3,id+' overflows roster');
  for(const e of d.next){
    const t=G.jobs[e.to], label=id+' → '+e.to;
    assert.equal(t.tier,d.tier+1,label);
    // 6.2: the first fork fixes an ability family, later steps stay inside it.
    if(d.family)assert.equal(t.family,d.family,label);
    assert.ok(t.skill,label);
    assert.ok(G.abilities[t.skill],label);
    assert.equal(family(t),family(d),label);
    assert.equal(t.pic==='horse',d.pic==='horse',label);
    assert.equal(t.ranged,d.ranged,label);
    assert.ok(G.reachOf(t)>=G.reachOf(d),label);
    assert.ok(t.pow>=d.pow&&t.hp>=d.hp,label);
    assert.ok(e.xp>previousXP,label);
    assert.equal(e.price ?? 0,0,label);
    count++;
    verify(e.to,e.xp);
  }
}
for(const k of ['hud','hire','save','juiceHire','sfx'])G.ctx[k]=()=>{};
for(const role of [0,1,2,3]){
  G.S=G.fresh(false,role,'Test');
  verify(G.leaders[role]);
  for(const start of G.trailStarts){
    assert.notEqual(start,28);
    for(const broken of [19,20]){
      G.S.broken=broken;
      assert.ok(G.shortest(start,28).length,'site 28 unreachable');
    }
  }
  for(const i of G.sites.keys()){
    G.S.pos=i; G.S.held[i]=true;
    const pool=G.recruitsHere();
    for(const id of pool)verify(id);
    const artillery=pool.filter(id=>G.jobs[id].cls==='artillery');
    const allowed=i===28&&role!==2;
    assert.equal(artillery.join(','),allowed?'bombard':'');
    const before=G.S.army.length;
    G.S.gold=10000;
    G.buy('bombard');
    assert.equal(G.S.army.length,before+Number(allowed));
  }
}
for(const d of Object.values(G.jobs)){
  assert.equal(dictionary[d.name]?.length,2,d.name);
  if(d.next.length)assert.ok(reached.has(d.id),'orphan '+d.id);
  if(!reached.has(d.id))continue;
  G.S=G.fresh(false,d.lead?d.role:1,'Test');
  for(const o of G.careerOptions(G.unit(d.id))){
    assert.equal(family(G.jobs[o.id]),family(d),d.id+' '+o.mode+' '+o.id);
    if(o.mode==='switch')assert.equal(G.jobs[o.id].family,d.family,d.id+' '+o.mode+' '+o.id);
    if(o.mode==='family')assert.notEqual(G.jobs[o.id].family,d.family,d.id+' '+o.mode+' '+o.id);
  }
}
assert.equal(G.jobs.bow.next.map(e=>e.to).sort().join(','),'cross,scout');
console.log('Career checks passed:',reached.size,'available units,',count,'promotion steps across all hire sites and origins');
