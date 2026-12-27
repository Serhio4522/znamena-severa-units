// Способности ветки: time. Вставляется в страницу после powers.js, общие кисти там. Картинки: props_time.py.
const CLK_t=['vremya','mgnoveniya','chasy','vspyat','minuvshee'],lookT_t=()=>{const i=cur.id.split('_').pop();return CLK_t.includes(i)?i:'vremya'},hand15_t=a=>((Math.round(a/15)%24)+24)%24;
// часы героя. p место, k вид: 'd' стоят, 'g' лежат на земле, 'big' на две клетки, 'd2' башенные; ang(t) угол минутной стрелки в градусах, часовая идёт за ней вдвенадцатеро медленнее (o.h — своя)
function clockAt_t(p,k,ms,ang,o={}){const L=o.look||lookT_t(),n='time_'+k,z=o.z||1;CF.push({t:clock+(o.at||0),ms,c:[0,0],y:o.y??p[1],d:o.d??(k==='g'||k==='big'?-.45:-.08),draw:t=>{const g=soft(t/200)*soft((ms-t)/200),a=ang(t),q=o.jolt?Math.max(0,1-Math.abs(t-o.jolt-60)/90)*3:0;if(g<=.02)return;v.translate(Math.round(p[0]),Math.round(p[1]-q));if(g*z<.99)v.scale(g*z,g*z);const l=(m,b)=>fxAt(`${n}${m}_${L}`,b,0,0);l('',0);l('h',hand15_t(o.h?o.h(t):a/12+300));l('m',hand15_t(a))}})}
const ticks_t=(n,gap,f=1)=>{let t=0;for(let i=0;i<n;i++){wait(t,()=>sing('tick*.9@'+(i%2?.86:1.04)));t+=gap*Math.pow(f,i)}};
// ---- нынешняя картинка бойца: q кто, a ряд, i кадр. У соломенной мишени рядов два
const bodyAt_t=(q,a,i,x,y,f,al=1)=>{const g=v.globalAlpha;v.globalAlpha=g*al;const u=q===me?(cur===DUM?null:cur):q.unit;if(u)put(v,u,a,i%u.anims[a].frames,x,y,f);else{v.save();v.translate(Math.round(x),Math.round(y));if(f<0)v.scale(-1,1);v.drawImage(DU,i%6*96,a==='hurt'?96:0,96,96,-48,-84,96,96);v.restore()}v.globalAlpha=g};
const faceOf_t=q=>q===me?face:q.unit?q.f||1:(friend(q)?1:-1)*(q.c[0]*HW/2>=pos[0]*HW/2?1:-1);
// красит одним цветом всё, что нарисует fn вокруг точки x, y
const TNC_t=document.createElement('canvas'),tnv_t=TNC_t.getContext('2d');TNC_t.width=TNC_t.height=260;
function dyed_t(col,k,x,y,fn,al=1){const o=v;tnv_t.setTransform(1,0,0,1,0,0);tnv_t.globalCompositeOperation='source-over';tnv_t.globalAlpha=1;tnv_t.imageSmoothingEnabled=false;tnv_t.clearRect(0,0,260,260);x=Math.round(x);y=Math.round(y);tnv_t.translate(130-x,190-y);v=tnv_t;try{fn()}finally{v=o}tnv_t.setTransform(1,0,0,1,0,0);tnv_t.globalCompositeOperation='source-atop';tnv_t.globalAlpha=k;tnv_t.fillStyle=col;tnv_t.fillRect(0,0,260,260);const g=v.globalAlpha;v.globalAlpha=g*al;v.drawImage(TNC_t,x-130,y-190);v.globalAlpha=g}
const BLUE_t='#3f9cff',FROZE_t='#6cbcf4',AMBER_t='#f0b040',GILD_t='#ffd860';
const hideFor_t=(q,ms)=>{q.away=[clock-1,clock+ms]};
// ---- Вязкое время: враг рвётся вперёд, но вязнет: кадры еле идут, за ним тянется след
PW.timeslow=C=>{const q=C.foe,g=C.g,ms=2300,L=lookT_t(),M=/vspyat|minuvshee/.test(L)?'azure':'honey',tint=M==='azure'?BLUE_t:AMBER_t,dir=q.unit?q.f||1:Math.sign(C.o[0]-g[0])||1,sg=/vspyat|minuvshee/.test(L)?-1:1;
 clockAt_t([g[0],g[1]+1],'g',ms,t=>sg*(900*(1-Math.pow(1-clamp(t/1500),3))+t*.012),{});ticks_t(9,70,1.32);sing('blow_in*.5@.6');
 fxp('time_goo_'+M,[g[0],g[1]+1],{ms:ms-120,at:120,d:.12,grow:380,out:260});
 hideFor_t(q,ms);CF.push({t:clock,ms,c:[0,0],y:g[1],d:0,draw:t=>{if(q.dead)return;const u=t/ms,X=dir*15*Math.sin(Math.PI*soft(u*1.05))*(1-.12*Math.sin(t*.004)),i=Math.floor(t/310),f=q.unit?dir:faceOf_t(q);shade(g[0]+X,g[1],18);for(let k=3;k;k--){const x=g[0]+X*(1-k*.42)-dir*k*3;dyed_t(tint,.72,x,g[1],()=>bodyAt_t(q,'walk',i,x,g[1]+(k&1),f),(.5-k*.1)*soft(t/300)*soft((ms-t)/300))}dyed_t(tint,.3*soft(t/300)*soft((ms-t)/400),g[0]+X,g[1],()=>bodyAt_t(q,'walk',i,g[0]+X,g[1],f))}});
 later(180,()=>give(q,C.R.st))};
// ---- Застывший миг: башенные часы встают за врагом, стрелки сходятся на двенадцати, и всё вокруг цели замирает
PW.timestop=C=>{const g=C.g,ms=2300,S=500,l=foesIn(C.c,1).concat(C.foe.tmp?[C.foe]:[]),A=t=>t<S?-360*(1-t/S)**2:0;clockAt_t([g[0],g[1]-46],'d2',ms,A,{h:A,y:g[1],d:-.75,jolt:S});ticks_t(5,95);
 for(const q of l){const p=at_(q),live0=clock+S;later(S,()=>{hideFor_t(q,ms-S);give(q,C.R.st);fxp('time_rime',p,{ms:ms-S,d:.12,grow:130});bits(p,7,ICY,{ms:500})});CF.push({t:live0,ms:ms-S,c:[0,0],y:p[1],d:0,draw:t=>{if(q.dead)return;const n=ms-S-t,j=n<260?Math.round(Math.sin(n*.09)*1.6):0;shade(p[0],p[1],18);dyed_t(FROZE_t,.56*soft(n/220),p[0]+j,p[1],()=>bodyAt_t(q,'idle',2,p[0]+j,p[1],faceOf_t(q)));v.fillStyle='#fff';for(let k=0;k<6;k++){const a=k*1.05+.4;v.fillRect(Math.round(p[0]+Math.cos(a)*(26+k%3*4)),Math.round(p[1]-26+Math.sin(a)*24),2,2)}}})}
 later(S,()=>{sing('gong*.8+tick')});later(ms-60,()=>{for(const q of l)bits(at_(q),10,ICY,{ms:520})})};
// ---- Лишний миг: часы с ладони летят к своему, стрелки над ним бегут, и из него выбегает его же золотой миг
PW.gift=C=>{const q=C.mate,p=at_(q),f=faceOf_t(q);fling('time_glass',[C.o[0]-14*C.f,C.o[1]-66],[p[0],p[1]-34],380,{flat:1,h:46,trail:'#ffd860'});ticks_t(4,90);later(380,()=>{clockAt_t([p[0],p[1]-34],'d',1500,t=>t*1.1,{look:'mgnoveniya',y:p[1],d:-.75});ticks_t(8,120,.86);bits(p,12,GLD,{up:1,ms:1000});sing('shine');
  CF.push({t:clock+120,ms:1150,c:[0,0],y:p[1],d:.02,draw:t=>{const u=t/1150,X=f*44*Math.sin(Math.PI*u);for(let k=3;k;k--){const x=p[0]+X*(k/3);dyed_t(GILD_t,.7,x,p[1],()=>bodyAt_t(q,'walk',Math.floor(t/60)+k,x,p[1],f),.75*(k/3)*soft(t/150)*soft((1150-t)/200))}}});
  float(q,'ходит следующим','#ffe28a');if(!DEMO){for(const k in q.cd)if(--q.cd[k]<=0)delete q.cd[k];q.qi=90;q.done=0;panel()}})};
// ==== Перемотка. REW запоминает, кто где стоял и какой кадр играл (картинок не хранит), и проигрывает это назад.
// l — снимки боя {t часы, w время без простоя, r круг, e [бойцы]}, fx и fl — эффекты и числа, что были на поле. Снимок не чаще раза в 45 мс, простой не пишется, старше двух кругов не хранится; если снимков больше 420, старая половина прореживается
const REW={l:[],fx:[],fl:[],cur:null,last:0,w:0,play:null,eye:null,sig:'',
 wipe(){this.l=[];this.fx=[];this.fl=[];this.cur=null;this.play=this.eye=null;this.sig='';this.w=0},
 hides(q){return!!this.play&&clock<this.play.end&&(!this.play.only||this.play.only===q)},
 open(){if(this.play&&clock>=this.play.end)this.play=this.eye=null;this.cur=!this.play&&clock-this.last>=45?{t:clock,w:0,r:round,e:[],s:[]}:null},
 add(q,u,a,i,x,y,f,ang,al){if(this.cur&&al>.05)this.cur.e.push({q,u,a,i,x:Math.round(x),y:Math.round(y),f,g:ang||0,al,hp:q.hp})},
 shot(u,w,x,y,g){if(this.cur&&w)this.cur.s.push({u,w,x,y,g})},
 close(){const c=this.cur;this.cur=null;if(!c)return;const still=!job&&!floats.length&&c.e.every(e=>e.a==='idle'),sig=still?c.e.map(e=>e.x+','+e.y).join(';'):'';if(still&&sig===this.sig)return;this.sig=sig;this.w+=Math.min(90,clock-this.last);this.last=clock;c.w=this.w;const l=this.l;l.push(c);
  for(const e of CF)if(!e.rec&&!e.own){e.rec=1;this.fx.push(e)}for(const f of floats)if(!f.rec){f.rec=1;this.fl.push(f)}
  if(l[0].r<round-1){const n=l.findIndex(e=>e.r>=round-1);l.splice(0,n)}if(l.length>420)this.l=l.filter((e,i)=>i>210||i%2);const t0=this.l[0].t-1500;if(this.fx.length>140||this.fx[0]&&this.fx[0].t<t0)this.fx=this.fx.filter(e=>e.t>=t0).slice(-140);if(this.fl.length>80||this.fl[0]&&this.fl[0].t<t0)this.fl=this.fl.filter(e=>e.t>=t0).slice(-80)},
 since(r){return this.l.filter(e=>e.r>=r)}};
// один боец из снимка, как он тогда выглядел
function shotOf(e,dx,dy,al){v.save();v.globalAlpha*=al*e.al;v.translate(Math.round(e.x+dx),Math.round(e.y+dy));if(e.g)v.rotate(e.g*Math.PI/180);if(e.u)put(v,e.u,e.a,e.i,0,0,e.f);else{if(e.f<0)v.scale(-1,1);v.drawImage(DU,e.i%6*96,e.a==='hurt'?96:0,96,96,-48,-84,96,96)}v.restore()}
const RWC=document.createElement('canvas'),rwv=RWC.getContext('2d');
// проиграть снимки назад за ms. o: only — один боец, to(q) — точка, где он обязан оказаться, fx — вернуть удары и числа, loop — вернуться в настоящее (когда откатывать ещё нечего)
function rewindShow(l,ms,o={}){if(l.length<2)return;const w0=l[0].w,w1=l[l.length-1].w,W0=w1-w0||1,sp=W0/ms,fx=o.fx?REW.fx.slice():[],fl=o.fx?REW.fl.slice():[],n=l.length;
 const at=w=>{let a=0,b=n-1;while(a<b){const m=a+b+1>>1;l[m].w<=w?a=m:b=m-1}return a};
 REW.play={end:clock+ms,only:o.only||null};REW.cur=null;me.veil=[clock-1,clock+ms];REW.eye=null;
 const E={t:clock,ms,own:1,c:[0,0],y:o.only?xyOf(pos)[1]:9999,d:0,draw:t=>{const u=t/ms,k=soft(o.loop?1-Math.abs(1-2*u):u),w=w1-W0*k,i=at(w),c=l[i],now=c.t+Math.min(90,w-c.w),X0=ox,Y0=oy;
  if(RWC.width!==W||RWC.height!==H){RWC.width=W;RWC.height=H}rwv.setTransform(1,0,0,1,0,0);rwv.globalCompositeOperation='source-over';rwv.globalAlpha=1;rwv.imageSmoothingEnabled=false;rwv.clearRect(0,0,W,H);rwv.translate(X0,Y0);const tone=clamp(t/160)*clamp((ms-t)/160);
  if(o.fx){v.fillStyle='#143a86';v.globalAlpha=.3*tone;v.fillRect(-X0,-Y0,W,H);v.globalAlpha=1;for(const e of fx)if(e.d<0)old(e,now)}
  const fix=e=>{if(!o.to||o.loop)return[0,0];const z=o.to(e.q);if(!z)return[0,0];const s=soft((u-.7)/.3),f=l[0].e.find(x=>x.q===e.q)||e;return[(z[0]-f.x)*s,(z[1]-f.y)*s]},pick=c=>c.e.filter(e=>!o.only||e.q===o.only).sort((a,b)=>a.y-b.y);
  const hero=c.e.find(e=>e.q===me);if(hero){const z=fix(hero);REW.eye=[hero.x+z[0],hero.y+z[1]]}const main=v;v=rwv;try{for(const[b,a]of[[210,.22],[130,.36],[60,.55]]){const c2=l[at(Math.min(w1,w+b*Math.max(1,sp)*(o.loop&&u>.5?-1:1)))];for(const e of pick(c2)){const m=c.e.find(x=>x.q===e.q);if(m&&(Math.abs(m.x-e.x)+Math.abs(m.y-e.y)>3||m.a!==e.a))shotOf(e,...fix(e),a)}}for(const e of pick(c))shotOf(e,...fix(e),1)}finally{v=main}
  rwv.setTransform(1,0,0,1,0,0);rwv.globalCompositeOperation='source-atop';rwv.globalAlpha=.3+.32*tone;rwv.fillStyle=BLUE_t;rwv.fillRect(0,0,W,H);
  for(const e of pick(c)){v.globalAlpha=1;shade(e.x+fix(e)[0],e.y+fix(e)[1],18)}v.globalAlpha=1;v.drawImage(RWC,-X0,-Y0);
  if(o.fx){for(const s of c.s){v.save();v.translate(Math.round(s.x),Math.round(s.y));v.rotate(s.g*Math.PI/180);v.drawImage(s.u.ai,s.w.col*s.w.cell,0,s.w.cell,s.w.cell,-s.w.cell/2,-s.w.cell/2,s.w.cell,s.w.cell);v.restore()}for(const e of fx)if(e.d>=0)old(e,now);
   for(const e of pick(c)){if(e.hp<=0)continue;const z=Object.create(e.q);z.hp=e.hp;z.dead=0;z.gone=0;const p=fix(e);bar(z,e.x+p[0],e.y+p[1])}
   // числа урона опускаются обратно в бойца; при быстрой перемотке держатся на виду чуть дольше
   v.font='bold 11px Segoe UI';v.textAlign='center';const life=Math.max(1100,sp*300);for(const f of fl){const z=(now-f.t)/life;if(!f.s||z<0||z>1)continue;const x=Math.round(f.c[0]*HW/2),y=Math.round(f.c[1]*HR-f.up+30-40*z);v.globalAlpha=clamp(z*5)*clamp((1-z)*5);v.lineWidth=3;v.strokeStyle='#111325';v.strokeText(f.s,x,y);v.fillStyle=f.col;v.fillText(f.s,x,y)}v.globalAlpha=1;
   v.fillStyle='#bfe4ff';for(let j=0;j<26;j++){const a=j*2.4,z=1-(t*.0011+j*.618)%1;v.globalAlpha=.8*tone*(1-z);v.fillRect(Math.round(X2(j)*W-X0),Math.round(H*z-Y0),2,3+j%4)}v.globalAlpha=1}}};
 const X2=j=>(j*.381+.07)%1,old=(e,now)=>{const z=now-e.t;if(z<0||z>=e.ms)return;v.save();try{v.globalAlpha=1;e.draw(z)}catch(x){}v.restore();v.globalAlpha=1;v.filter='none'};CF.push(E)}
// короткая запись для показа по кнопке: враг подходит и бьёт, герой отвечает
function rewStory(q){const l=[],P0=at_(q),O=xyOf(pos),s=Math.sign(P0[0]-O[0])||1,B=dist(q.c,pos)<=1?P0:[O[0]+52*s,O[1]+(P0[1]-O[1])*.15],qu=q.unit||null,hu=cur===DUM?null:cur,rest=[...foes].filter(z=>z!==q&&!z.gone&&!z.dead),qf=qu?-s:faceOf_t(q),fl=[],fr=(u,a,t)=>u&&u.anims[a]?Math.min(u.anims[a].frames-1,Math.max(0,Math.floor(t*u.anims[a].fps/1000))):0;
 for(let t=0;t<=1900;t+=50){const k=soft(t/440),b=t-440,h=t-1080,lunge=b>200&&b<440?-18*s*Math.sin((b-200)/240*Math.PI):0,e=[],push=(q,u,a,i,x,y,f)=>e.push({q,u,a,i,x,y,f,g:0,al:1,hp:q.hp});
  for(const z of rest)push(z,z.unit||null,'idle',0,...at_(z),faceOf_t(z));const hurtQ=h>360&&h<760,x=B[0]*k+P0[0]*(1-k)+lunge+(hurtQ?7*s:0),y=B[1]*k+P0[1]*(1-k)-(qu||t>440?0:7*Math.abs(Math.sin(t/70)));
  push(q,qu,hurtQ?'hurt':t<440?'walk':b<640?'attack_side':'idle',hurtQ?fr(qu,'hurt',h-360)||(qu?0:Math.floor((h-360)/90)):t<440?Math.floor(t/60)%8:b<640?fr(qu,'attack_side',b):Math.floor(t/160)%6,x,y,qf);
  const hs=b>360&&b<620&&hu&&hu.anims.hurt;push(me,hu,hs?'hurt':h>0&&h<660?'attack_side':'idle',hs?fr(hu,'hurt',b-360):h>0&&h<660?fr(hu,'attack_side',h):0,O[0]-(hs?6*s:0)+(h>330&&h<520?12*s:0),O[1],s);l.push({t,w:t,r:0,e,s:[]})}
 fl.push({c:pos,s:'−'+Math.max(1,Math.round(base(q).atk*.7)),col:'#ff8f7a',t:800,up:60},{c:[(B[0])/(HW/2),B[1]/HR],s:'−'+Math.round(cur.atk*.9),col:'#ffb0a0',t:1440,up:60});return{l,fl,B}}
const flash_t=(p,ms=360)=>CF.push({t:clock,ms,own:1,c:[0,0],y:9998,d:1,draw:t=>{v.globalAlpha=.42*(1-t/ms)**2;v.fillStyle="#bfe2ff";v.fillRect(-ox,-oy,W,H);v.globalAlpha=1}});
// ---- Шаг в прошлое: герой один уходит назад по собственным следам синей тенью
PW.stepback=C=>{const w=me.past,to=DEMO||!w||!free(w.c)&&!same(w.c,pos)?closest([pos[0]-4*C.f,pos[1]],2):w.c,a=xyOf(pos),b=xyOf(to),hu=cur===DUM?null:cur;let l=DEMO?[]:REW.since(round-1).map(e=>({...e,e:e.e.filter(x=>x.q===me)})).filter(e=>e.e.length);{let w=0,k='';l=l.filter(e=>{const z=e.e[0],n=z.x+','+z.y+(z.a==='idle'?'':z.a+z.i);if(n===k)return false;k=n;e.w=w+=45;return true})}
 const dx=l.length?Math.max(...l.map(e=>Math.abs(e.e[0].x-a[0])+Math.abs(e.e[0].y-a[1]))):0;if(l.length<14||dx<20){l=[];const f=Math.sign(a[0]-b[0])||C.f,A=hu&&hu.anims.attack_side;for(let t=0;t<=1300;t+=45){const k=clamp(t/760),z=t-780;l.push({t,w:t,r:0,s:[],e:[{q:me,u:hu,a:z<0?'walk':'attack_side',i:z<0?Math.floor(t/70)%8:A?Math.min(A.frames-1,Math.floor(z*A.fps/1000)):0,x:b[0]+(a[0]-b[0])*k,y:b[1]+(a[1]-b[1])*k,f,g:0,al:1,hp:me.hp}]})}}
 const D=1250;C.s.dur=Math.max(C.s.dur,C.T+D+700);clockAt_t([a[0],a[1]+1],'g',D+100,t=>-t*.9);ticks_t(9,150,.95);sing('blow_in*.7@1.3');rewindShow(l,D,{only:me,to:()=>b});
 later(D,()=>{heroTo(to,{ms:1100});bits(b,10,['#8cd4ff','#e4f6ff','#ffe28a'],{ms:600});sing('gong*.35@1.3+shine*.6');if(!DEMO&&w){const n=w.hp-me.hp;if(n>0)heal(me,n);me.hp=Math.max(1,Math.min(me.max,Math.max(me.hp,w.hp)));panel()}else float(me,'прежние ОЗ','#9be88a')})};
// ---- Откат времени: бой на глазах отматывается назад
PRE.rewind=C=>{const q=C.foe;if(!DEMO||!q||q===me)return;const S=C.story=rewStory(q),ms=C.T;hideFor_t(q,ms+40);CF.push({t:clock,ms:ms+20,own:1,c:[0,0],y:C.o[1],d:.02,draw:t=>{const e=S.l[Math.min(S.l.length-1,Math.floor(t/ms*440/50))].e.find(e=>e.q===q);shade(e.x,at_(q)[1],18);shotOf(e,0,0,1)}})};
PW.rewind=C=>{const Z=DEMO?null:HIST[Math.max(0,HIST.length-2)],S=C.story;let l=DEMO?S?S.l:[]:REW.since(round-(HIST.length>1?1:0)),loop=0;if(!DEMO&&!Z){l=l.slice(-60);loop=1}const D=l.length<2?900:DEMO?1700:Math.round(1500+700*clamp((l[l.length-1].w-l[0].w-3000)/16000));
 C.s.dur=Math.max(C.s.dur,C.T+D+650);clockAt_t([C.o[0],C.o[1]+2],'big',D+200,t=>-t*1.1,{look:'minuvshee',h:t=>-t*.25});ticks_t(16,150,.94);sing('blow_in@.6+gong*.4');
 if(DEMO&&S){const keep=REW.fl,kf=REW.fx;REW.fl=S.fl;REW.fx=[];rewindShow(l,D,{fx:1});REW.fl=keep;REW.fx=kf}else if(l.length>1)rewindShow(l,D,{fx:1,loop,to:Z?q=>{const z=Z.find(z=>z.e===q);return z&&xyOf(z.c)}:null});
 later(D,()=>{sing('gong+shine');flash_t(C.o);if(DEMO||!Z){for(const q of live())float(q,'два хода назад','#ffe28a');if(!DEMO)for(const q of matesIn(pos,99))heal(q,q.max*.2);return}
  REW.l=REW.l.filter(e=>e.r<round-(HIST.length>1?1:0));REW.fx=[];REW.fl=[];
  for(const z of Z){const e=z.e;if(e.dead){fallen=fallen.filter(q=>q!==e);if(e!==me&&!foes.includes(e)){e.dead=0;e.gone=0;foes.push(e)}e.dead=0}if(e===me)pos=[...z.c];else if(foes.includes(e)){slide(e,z.c);e.do=null}e.hp=z.hp;e.st=z.st.map(s=>({...s}))}for(const q of matesIn(pos,99))heal(q,q.max*.2);wayKey='';panel()})};
