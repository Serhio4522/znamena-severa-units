import {G} from './battle.mjs';
const S=G.S;
for(const hard of [false,true]){S.hard=hard;
 for(const [day,lvl] of [[1,0],[3,0],[5,0],[5,1],[8,1],[10,2],[12,3],[15,3],[20,3]]){
  S.day=day;S.bots[0].level=lvl;S.bots[0].ranks22=null;
  const cap=G.enemy('rKnight',0,14,0),w=G.enemy('wolf',1,14,0),sh=G.enemy('shield',2,14,0);
  console.log(`${hard?'hard':'norm'} day ${day} lvl ${lvl}: captain rKnight hp ${cap.hp} atk ${cap.atk} arm ${cap.armor} skill ${cap.skill||'-'} | wolf hp ${w.hp} atk ${w.atk} arm ${w.armor} | shield hp ${sh.hp} atk ${sh.atk} arm ${sh.armor}`);
 }}
S.hard=false;S.day=1;
// neutral guards
console.log('neutral bandit at 1:',JSON.stringify((({hp,atk,armor})=>({hp,atk,armor}))(G.enemy('bandit',0,1,-1))),'base 14:',JSON.stringify((({hp,atk,armor})=>({hp,atk,armor}))(G.enemy('wolf',0,14,-1))),'site6 merc:',JSON.stringify((({hp,atk,armor})=>({hp,atk,armor}))(G.enemy('merc',0,6,-1))));
// baron
const ids=G.court20();const b=G.forge(['hero'].map(G.unit),ids,26,-1,'march');
console.log('baron court:',b.foes.map(f=>`${f.id} hp${f.hp} atk${f.atk} arm${f.armor} ward+${f.wardBonus} ini${f.ini}`).join(' | '));
for(const i of [34,35,38,6]){const bb=G.forge(['hero'].map(G.unit),G.host22(i),i,-1,'march');console.log('lair',i,bb.foes.map(f=>`${f.id} hp${f.hp} atk${f.atk} arm${f.armor}`).join(' | '))}
