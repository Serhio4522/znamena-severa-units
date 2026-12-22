// Loads the game script from the built dist/index.html into a Node vm with DOM stubs.
// Run `npm run build` first. READ-ONLY: never writes to the game file.
// Override the bundle with SEVERA_SRC=/path/to/index.html.
import fs from 'fs';
import vm from 'vm';
import path from 'path';
import {fileURLToPath} from 'url';
const here=path.dirname(fileURLToPath(import.meta.url));
const SRC=process.env.SEVERA_SRC?path.resolve(process.env.SEVERA_SRC):path.resolve(here,'../../dist/index.html');

function makeAny(){
  const f=function(){};
  const any=new Proxy(f,{
    get(t,k){
      if(k===Symbol.toPrimitive)return ()=>0;
      if(k==='valueOf')return ()=>0;
      if(k==='toString')return ()=>'';
      if(k===Symbol.iterator)return function*(){};
      if(k==='then')return undefined;
      if(k==='length'||k==='width'||k==='height'||k==='clientWidth'||k==='clientHeight'||k==='scrollWidth')return 0;
      if(k==='hidden')return true;
      if(k==='dataset')return {};
      if(k==='style')return { setProperty(){}, removeProperty(){} };
      if(k==='data')return new Uint8ClampedArray(4096*4);
      return any;
    },
    apply(){return any},
    construct(){return any},
    set(){return true}
  });
  return any;
}
export function loadGame(extraExports=''){
  const html=fs.readFileSync(SRC,'utf8');
  // the bundle has exactly one classic <script> with the whole game
  const a=html.indexOf('<script>'),z=html.lastIndexOf('</script>');
  if(a<0||z<a)throw new Error('no <script> in '+SRC);
  let code=html.slice(a+8,z);
  const any=makeAny();
  const store={};
  const ctx={
    console, Math, JSON, Date, Array, Object, Set, Map, Number, String, Symbol, Promise, Proxy, Reflect, Uint8Array, Uint8ClampedArray, Float32Array, Int16Array, TextDecoder,
    MutationObserver:any, document:any, window:any, navigator:{language:'ru',userAgent:'node'}, location:any,
    localStorage:{getItem:k=>store[k]??null,setItem:(k,v)=>{store[k]=String(v)},removeItem:k=>{delete store[k]}},
    Image:function(){return any}, Audio:function(){return any}, AudioContext:function(){return any},
    performance:{now:()=>0}, requestAnimationFrame:()=>0, cancelAnimationFrame:()=>0,
    setTimeout:()=>0, clearTimeout:()=>0, setInterval:()=>0, clearInterval:()=>0,
    atob:s=>Buffer.from(s,'base64').toString('binary'), btoa:s=>Buffer.from(s,'binary').toString('base64'),
    matchMedia:()=>({matches:false,addEventListener(){}}), addEventListener(){}, fetch:()=>({then(){return this},catch(){}}),
    OffscreenCanvas:function(){return any}, Path2D:function(){return any}, ImageData:function(){return any}, createImageBitmap:()=>any,
    devicePixelRatio:1, innerWidth:400, innerHeight:800, speechSynthesis:any, CSS:any, getComputedStyle:()=>any, Intl,
  };
  ctx.globalThis=ctx; ctx.self=ctx;
  vm.createContext(ctx);
  const exportCode=`
;globalThis.G={
 get S(){return S}, set S(v){S=v}, get B(){return B}, set B(v){B=v},
 jobs,abilities,relics,sites,edges,near,miles,keeps,bases,lords,stock,locals,lair22,host22,
 fresh,start,deploy20,unit,maxhp,income,payroll,net,wages,nextDay,botMove,botStep,payArmy22,march22,enemyParty,initialRanks22,
 enemy,fighter,forge,simulate,result,deploy,roll,choose,resolve,prepare,completeTurn,damageRange,traits,teamPower,stakes,xpAward,losses,
 reward,fortBattle,invade,roster,conquer,court20,retinue,baronGear,roamBaron,reachOf,pace,arcane,phasing,phaseIndex,matchup,edge,
 boons20,relicForce20,maxSteps,route,distanceTo,itinerary,shortest,localPool,suits,undead,promote,afterPromotion,spoil,
 kind,clash22,__pos:positionField,go,settle,get travel(){return travel},set travel(v){travel=v},post,defend,fight,finish,buy,recruitsHere,treat,carePlan,hasInfirmary,chooseEscort22,rebuild20,active,hostile,atBot,roamAt,baronHere,available,wage,forces,lootChoice,holdLoot,escortChoices22,startTrail20,checkLoss,broken20,secret20,trailStarts,rest,bonus:0,crossings,survey,visible,init19,win20,slain20,bury,wander,recoverGarrisons,stash,boost,flasks,prices18,
 ${extraExports}
};`;
  // stub-run: errors from drawing code are tolerated by wrapping each top-level? keep simple first
  vm.runInContext(code+exportCode,ctx,{filename:'index.html.js'});
  ctx.G.ctx=ctx;
  return ctx.G;
}
