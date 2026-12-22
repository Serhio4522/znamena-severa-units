import {G,rate} from './battle.mjs';
import fs from 'fs';
const tiers={
 0:['peasant','slinger','bow','guard','mage','rider','dust','bones','wisp'],
 1:['militia','pathfinder','scout','cross','spear','shield','student','herbal','horseman','runner','grave','shroud'],
 2:['sniper','ranger','viper','sneak','tracker','gunner','bastion','veteran','oath','knight','lancer','healer','hex','canon','watch','phantom','revenant','rot','polter','fog','griffin','lunaris','phoenix'],
 3:['eagle','shadow','spy','wall','giant','oak','vow','champ','abbot','oracle','prior','aurora','peregrine','yew','umbra','squall','lich','boneking']
};
const N=+process.argv[2]||40;
const out={};
const t0=Date.now();
for(const [t,list] of Object.entries(tiers)){
  const score={};
  for(const a of list){let s=0;for(const b of list){if(a===b)continue;
    const x=rate([a,a,a],[b,b,b],N),y=rate([b,b,b],[a,a,a],N);s+=(x.win+(1-y.win))/2}
    score[a]=s/(list.length-1)}
  out[t]=Object.entries(score).sort((p,q)=>q[1]-p[1]);
  console.log('tier',t,out[t].map(([k,v])=>k+':'+(v*100).toFixed(0)).join(' '),((Date.now()-t0)/1000).toFixed(0)+'s');
}
fs.writeFileSync('rr.json',JSON.stringify(out,null,1));
