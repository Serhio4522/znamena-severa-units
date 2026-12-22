import {loadGame} from './load.mjs';
export const G=loadGame();
G.S=G.fresh(false,0,'T');G.S.day=1;
// Build a neutral battle (no campaign bonuses) on site i (7 = open field).
export function mk(teamIds,foeIds,{i=7,teamBonus=0,foeBonus=0,seed}={}){
  const team=teamIds.map((id,k)=>{const f=G.fighter({id,hp:G.jobs[id].hp},k,false,false);f.hp+=teamBonus;f.max+=teamBonus;f.atk+=Math.floor(teamBonus/6);return f});
  const foes=foeIds.map((id,k)=>G.fighter({id,hp:G.jobs[id].hp},k,true,false,foeBonus));
  G.deploy(team);G.deploy(foes);
  const b={i,j:-1,mode:'fort',team,foes,isLord:false,round:0,turn:0,started:true,applied:false,log:[],queue:[],stream:seed??(1+Math.floor(Math.random()*4294967294))};
  // positionField + roll are in the global scope; reuse via forge-like path
  return b;
}
export function run(teamIds,foeIds,opt={}){
  const b=mk(teamIds,foeIds,opt);
  G.__pos(b);G.roll(b);
  let n=0;
  while(!G.prepare(b)&&n++<400){G.resolve(b,...G.choose(b));G.completeTurn(b)}
  const r=G.result(b);
  const hpT=b.team.reduce((s,u)=>s+Math.max(0,u.hp),0)/b.team.reduce((s,u)=>s+u.max,0);
  const hpF=b.foes.reduce((s,u)=>s+Math.max(0,u.hp),0)/b.foes.reduce((s,u)=>s+u.max,0);
  return {win:r===1,r,rounds:b.round,hpT,hpF,b};
}
export function rate(teamIds,foeIds,N=200,opt={}){
  let w=0,hp=0,rounds=0,draw=0;
  for(let s=0;s<N;s++){const x=run(teamIds,foeIds,{...opt,seed:1+s*7919});if(x.win)w++;if(x.r===0)draw++;hp+=x.hpT;rounds+=x.rounds}
  return {win:w/N,hp:hp/N,rounds:rounds/N,draw:draw/N};
}
