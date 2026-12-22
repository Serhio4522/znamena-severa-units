import {G,rate} from './battle.mjs';
import fs from 'fs';
const tiers={
 1:{base:['spear','shield','cross'],neutral:'scout',list:['militia','pathfinder','scout','cross','spear','shield','student','herbal','horseman','runner','grave','shroud']},
 2:{base:['veteran','knight','sniper'],neutral:'hex',list:['sniper','ranger','viper','sneak','tracker','gunner','bastion','veteran','oath','knight','lancer','healer','hex','canon','watch','phantom','revenant','rot','polter','fog','griffin','lunaris','phoenix']},
 3:{base:['giant','oak','eagle'],neutral:'oracle',list:['eagle','shadow','spy','wall','giant','oak','vow','champ','abbot','oracle','prior','aurora','peregrine','yew','umbra','squall','lich','boneking']}
};
const N=+process.argv[2]||60;const out={};
for(const [t,cfg] of Object.entries(tiers)){
  const foe=[...cfg.base,cfg.neutral];
  // calibrate foe bonus so neutral is ~50%
  let bonus=0;
  const res={};
  for(const x of cfg.list){
    const a=rate([...cfg.base,x],foe,N),b=rate(foe,[...cfg.base,x],N);
    res[x]=((a.win+(1-b.win))/2);
  }
  out[t]=Object.entries(res).sort((p,q)=>q[1]-p[1]);
  console.log('tier',t,out[t].map(([k,v])=>k+':'+(v*100).toFixed(0)).join(' '));
}
fs.writeFileSync('slot.json',JSON.stringify(out));
