import {runCampaign} from './campaign.mjs';
import fs from 'fs';
const N=+process.argv[2]||20, modes=(process.argv[3]||'oracle,rate').split(',');
const all=[];
for(const mode of modes)for(const hard of [false,true])for(const role of [0,1,2,3]){
  const t=Date.now();const res=[];
  for(let s=1;s<=N;s++){let l;try{l=runCampaign(role,hard,s,{mode,maxRate:2})}catch(e){l={err:String(e.stack).slice(0,300),role,hard,seed:s}};res.push(l)}
  const ok=res.filter(l=>!l.err);
  const wins=ok.filter(l=>l.end===1),dead=ok.filter(l=>l.end===-2),tout=ok.filter(l=>l.end===-1);
  const avg=a=>a.length?(a.reduce((x,y)=>x+y,0)/a.length).toFixed(1):'-';
  console.log(`${mode} ${hard?'hard':'norm'} role${role}: win ${wins.length}/${N} dead ${dead.length} timeout ${tout.length} err ${res.length-ok.length} | winDay ${avg(wins.map(l=>l.endDay))} deadDay ${avg(dead.map(l=>l.endDay))} lostUnits ${avg(ok.map(l=>l.lost))} ${((Date.now()-t)/1000).toFixed(0)}s`);
  all.push(...res.map(l=>({...l,mode})));
}
fs.mkdirSync('out',{recursive:true});fs.writeFileSync('out/batch_'+(process.env.TAG?process.env.TAG+'_':'')+modes.join('_')+'.json',JSON.stringify(all));
