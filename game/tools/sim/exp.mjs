// Experiments: monkey-patch proposed balance changes into the loaded game and rerun the campaign bot.
import {G,runCampaign} from './campaign.mjs';
const C=G.ctx;
const orig={xpAward:C.xpAward,retire:C.retire,maxSteps:C.maxSteps,deploy20:C.deploy20};
const patches={
  base(){},
  xp(){ // +1 XP base per participating survivor, x1.5 rate
    C.xpAward=function(b,f,won){const r=orig.xpAward(b,f,won);if(r.gain>0)r.gain+=1+Math.floor(b.rate/2);return r};
  },
  bots(){ // beaten rival retreats to its castle and returns stronger; eliminated only if its castle is held by the player
    C.retire=function(j){const S=G.S,b=S.bots[j];
      if(S.held[G.bases[j]]||b.beaten>=2){return orig.retire(j)}
      b.beaten=(b.beaten||0)+1;b.pos=-1;b.back=S.day+2;b.ranks22=null;b.level=Math.min(3,b.level+1);b.gold+=60;b.size=4;b.recruits=[];
    };
  },
  woods(){C.maxSteps=r=>r===3?115:100},
  start(){C.deploy20=function(p){orig.deploy20(p);G.S.gold+=40}},
};
const which=(process.argv[2]||'base').split('+');const N=+process.argv[3]||20;const mode=process.argv[4]||'rate';
for(const k of which)patches[k]();
const avg=a=>a.length?(a.reduce((x,y)=>x+y,0)/a.length).toFixed(1):'-';
for(const hard of [false,true]){const line=[];for(const role of [0,1,2,3]){const L=[];for(let s=1;s<=N;s++)L.push(runCampaign(role,hard,s,{mode,maxRate:2}));
  const W=L.filter(l=>l.end===1);
  const kd=L.map(l=>{const d=l.days.find(x=>x.bots.filter(b=>b.out).length>=3);return d?d.day:null}).filter(x=>x!=null);
  line.push(`r${role}: win ${W.length}/${N} dead ${L.filter(l=>l.end===-2).length} winDay ${avg(W.map(l=>l.endDay))} rivals3Day ${avg(kd)} endTier ${avg(L.map(l=>l.days[l.days.length-1].tier))} promos ${avg(L.map(l=>l.promos.length))} goldEnd ${avg(L.map(l=>l.gold))}`)}
  console.log(which.join('+'),mode,hard?'HARD':'NORM','\n  '+line.join('\n  '))}
