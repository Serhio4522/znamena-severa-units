// Automated campaign runner using the real game code (greedy "perfect forecast" player).
import {loadGame} from './load.mjs';
import fs from 'fs';
export const G=loadGame();
const C=G.ctx;
for(const f of ['terrain','mist','pins','hud','redraw','save','dialog','toast','hide','showBattle','lighting','centerOn','chime','audio21','sample21','briefing','escortMenu22','ending','camp','army','infirmary','visit','rosterScreen','showParty','openBag','lootChoice'])C[f]=()=>{};
C.lootChoice=()=>false;
function mulberry(a){return function(){a|=0;a=a+0x6D2B79F5|0;let t=Math.imul(a^a>>>15,1|a);t=t+Math.imul(t^t>>>7,61|t)^t;return((t^t>>>14)>>>0)/4294967296}}
const J=G.jobs;
let POL={mode:'oracle',maxRate:2};let pending=null;const origForge=G.forge;C.forge=(...a)=>{if(pending){const b=clone(pending);pending=null;return b}return origForge(...a)};
const pref={bow:5,rider:6,guard:4,slinger:3,mage:2,peasant:1,bones:5,wisp:3,dust:1,griffin:9,phoenix:7,lunaris:8};
function clone(x){return JSON.parse(JSON.stringify(x))}
function forecast(i){
  const S=G.S,j=G.atBot(i),ids=G.roster(i,j);if(!ids.length)return {win:true,hp:1,fallen:0,free:true};
  const mode=G.roamAt(i)?'roam':'march';
  const b=G.forge(S.army,ids,i,j,mode);
  const c=clone(b);G.simulate(c);
  if(POL.mode==='rate'){return {win:b.rate<=POL.maxRate,hp:1,fallen:0,j,ids,b,rate:b.rate,boss:ids.some(id=>G.lair22[i]===id),lord:ids[0]==='lord'&&ids.length===8}}
  const r=G.result(c);
  const hp=c.team.reduce((s,u)=>s+Math.max(0,u.hp),0)/c.team.reduce((s,u)=>s+u.max,0);
  return {win:r===1,hp,fallen:c.team.filter(u=>u.hp<=0).length,j,ids,b,rate:b.rate,boss:ids.some(id=>G.lair22[i]===id),lord:ids[0]==='lord'&&ids.length===8};
}
function payrollAfter(d){return G.payroll()+d}
function manage(log){
  const S=G.S;
  // relics
  const pack=G.stash();
  for(const u of S.army){
    u.gear=u.gear||[null,null,null,null];
    for(let p=0;p<4;p++)if(u.gear[p]==null){
      const k=pack.findIndex(id=>id<16&&!u.gear.includes(id));if(k<0)break;
      u.gear[p]=pack.splice(k,1)[0];
    }
  }
  // heal
  if(G.hasInfirmary()){
    const plan=G.carePlan(-1),price=plan.reduce((s,v)=>s+v.price,0);
    if(price>0&&S.gold-price>=Math.max(0,G.payroll()-G.income())){G.treat(-1);log.healGold+=price}
  }
  // promote
  for(const u of [...S.army]){
    const d=J[u.id];
    const opts=d.next.filter(e=>u.xp>=e.xp&&G.suits(S.role,e.to));
    if(!opts.length)continue;
    opts.sort((a,b)=>J[b.to].tier-J[a.to].tier||J[b.to].pow+J[b.to].hp/5-J[a.to].pow-J[a.to].hp/5);
    const e=opts[0];
    G.promote(u,e.to);u.xp-=e.xp;log.promos.push(S.day+':'+d.id+'>'+e.to);
  }
  // hire
  for(let tries=0;tries<4;tries++){
    if(S.army.length>=8)break;
    const pool=G.recruitsHere().filter(id=>G.stock[id]<=S.gold).sort((a,b)=>(pref[b]||0)-(pref[a]||0));
    const id=pool.find(id=>S.gold-G.stock[id]>=Math.max(0,payrollAfter(J[id].wage)-G.income()));
    if(!id)break;
    G.buy(id);log.hireGold+=G.stock[id];log.hires.push(S.day+':'+id);
  }
  // bridge
  if(Number.isInteger(S.broken)&&G.near[S.pos].includes(S.broken)&&!S.road&&S.gold>=(S.hard?65:45)+G.payroll())G.rebuild20(S.broken);
}
function pickTarget(){
  const S=G.S;let best=null,bv=-Infinity;
  const hpFrac=S.army.reduce((s,u)=>s+u.hp,0)/S.army.reduce((s,u)=>s+G.maxhp(u),0);
  for(let i=0;i<G.sites.length;i++){
    if(i===S.pos&&!S.road)continue;
    const host=G.hostile(i);
    if(S.held[i]&&!host){
      // healing trip
      if(hpFrac<.6&&['keep','town'].includes(G.kind(i))){const w=G.route(i);if(w){const d=G.distanceTo(w);const v=200-d;if(v>bv){bv=v;best={i,heal:true}}}}
      continue;
    }
    const way=G.route(i);if(!way)continue;
    const dist=G.distanceTo(way);
    let f=forecast(i);
    if(!f.win||f.hp<.25)continue;
    if(f.fallen&&f.hp<.5&&!(f.j>=0||f.lord))continue;
    let v=(f.free?0:G.reward(i,f.j??-1,G.roamAt(i)))+G.sites[i][3]*4+(f.j>=0?500:0)+(f.lord?800:0)+(f.boss?120:0)+(f.free?20:0)-f.fallen*60+f.hp*40;
    v=v/(1+dist/30);
    if(v>bv){bv=v;best={i,f}}
  }
  return best;
}
function resolveBattle(log){
  if(!G.B)return;
  const b=G.B;G.simulate(b);const w=G.result(b)===1;
  log.battles.push({day:G.S.day,i:b.i,j:b.j,mode:b.mode,win:w,rate:b.rate,foes:b.foes.map(u=>u.id).join(','),army:b.team.map(u=>u.id).join(','),lord:b.isLord});
  G.finish(w);G.post();
}
export function runCampaign(role=0,hard=false,seed=1,policy={}){
  POL={mode:'oracle',maxRate:2,yieldBad:true,...policy};pending=null;
  C.Math=Object.create(Math);C.Math.random=mulberry(seed);
  G.S=G.fresh(hard,role,'T');G.deploy20(G.startTrail20());G.stash();G.B=null;G.survey();
  const S0=G.S;
  G.chooseEscort22(G.escortChoices22()[0]);
  const log={role,hard,seed,start:G.S.pos,days:[],battles:[],promos:[],hires:[],healGold:0,promoGold:0,hireGold:0};
  let lastDay=0,stall=0;
  for(let it=0;it<6000&&!G.S.end;it++){
    const S=G.S;
    if(S.day!==lastDay){lastDay=S.day;stall=0;
      log.days.push({day:S.day,gold:S.gold,income:G.income(),payroll:G.payroll(),army:S.army.map(u=>u.id),tier:S.army.reduce((s,u)=>s+J[u.id].tier,0)/S.army.length,held:S.held.filter(Boolean).length,bots:S.bots.map(b=>({out:b.out,lvl:b.level,size:b.ranks22?b.ranks22.length:b.size,gold:b.gold})),baron:S.baron.defeated,xp:S.army.map(u=>u.xp)})}
    if(S.attack!==-1){
      const j=S.attack,ids=G.roster(S.pos,j);
      const b=origForge(S.army,ids,S.pos,j,'defend');const c=clone(b);G.simulate(c);
      log.defends=(log.defends||0)+1;
      if(G.result(c)!==1&&!G.keeps.includes(S.pos)&&POL.yieldBad){C.yieldSite();if(S.attack===-1){log.yields=(log.yields||0)+1;continue}}
      if(POL.mode==='oracle')pending=b;
      G.defend();pending=null;resolveBattle(log);continue}
    if(G.travel){G.settle(G.travel.cost);resolveBattle(log);continue}
    if(G.B){resolveBattle(log);continue}
    if(!S.steps){G.checkLoss();continue}
    manage(log);
    const t=pickTarget();
    if(!t||++stall>12){ G.nextDay();continue}
    pending=(POL.mode==='oracle'&&t.f&&t.f.b)?t.f.b:null;
    G.go(t.i);
    if(!G.travel){G.nextDay();continue}
    G.settle(G.travel.cost);pending=null;resolveBattle(log);
    if(t.heal)manage(log);
  }
  const S=G.S;
  log.finds=(S.finds||[]).filter(Boolean).length;log.hunts=Object.values(S.hunts22||{}).filter(Boolean).length;log.relicForce=G.relicForce20();log.end=S.end;log.endDay=S.day;log.slain=G.slain20();log.gold=S.gold;log.lost=S.lost.length;log.won=S.won;
  return log;
}
if(process.argv[1].endsWith('campaign.mjs')){
  const role=+(process.argv[2]??0),hard=process.argv[3]==='hard',N=+(process.argv[4]??10),mode=process.argv[5]||'oracle';
  const res=[];
  for(let s=1;s<=N;s++){const l=runCampaign(role,hard,s,{mode});res.push(l);console.log(`seed ${s} start ${l.start} end ${l.end} day ${l.endDay} slain ${l.slain} won ${l.won} lost ${l.lost} gold ${l.gold}`)}
  fs.mkdirSync("out",{recursive:true});fs.writeFileSync(`out/camp_r${role}_${hard?'h':'n'}_${mode}.json`,JSON.stringify(res));
}
