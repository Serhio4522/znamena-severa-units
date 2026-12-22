import {G} from './battle.mjs';
const b={land:{type:'field',safe:[],high:[],solid:[]},round:1,team:[],foes:[],isLord:false,i:7};
function F(id,foe){const f=G.fighter({id,hp:G.jobs[id].hp},0,foe);f.pos=foe?1:21;return f}
const att=['hero','king','prelate','shade','woods','silent','bow','guard','mage','rider','cross','student','sniper','gunner','lancer','hex','eagle','yew','oracle','champ','wisp','shroud','lich','griffin','wight','lord'];
const def=['bandit','wolf','hunter','merc','warlock','dead','spirit','wight','knight','bastion','lord','hydra','titan','emberwyrm','shade','tempest','wall'];
console.log(['att\\def',...def].join('\t'));
for(const a of att){const A=F(a,false);const row=[a];for(const d of def){const T=F(d,true);b.team=[A];b.foes=[T];const [lo,hi]=G.damageRange(b,A,T,'');row.push(Math.round((lo+hi)/2)+'('+Math.ceil(T.hp/((lo+hi)/2))+')')}console.log(row.join('\t'))}
