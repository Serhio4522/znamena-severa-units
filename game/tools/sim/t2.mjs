import {loadGame} from './load.mjs';
const G=loadGame();
G.S=G.fresh(false,0,'T');
let tot=0;G.sites.forEach((s,i)=>{tot+=s[3];console.log(i,s[0],s[6],'inc',s[3],'guards',s[4].join(','),'near',G.near[i].join(','),'reward',G.reward(i,-1,false))});
console.log('total income',tot,'player max/day',Math.floor(tot/2));
console.log('edges',G.edges.length, 'miles avg', G.miles.reduce((a,b)=>a+b)/G.miles.length);
