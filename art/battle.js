// ==== Бой на тестовом полигоне: характеристики, урон, гибель, ходы. app.py вставляет этот файл в страницу.
// Цифры бойцов берутся из generator/units_v7.py, цифры способностей записаны ниже в RULES по их описаниям.
//
// Урон как в игре 6.2.0: атака минус броня, разброс 15%, не меньше 1. За ход боец может пройти свой ход и один раз ударить или применить способность.
// Чего в описаниях нет, решено здесь: горение отнимает BURN от всех ОЗ за ход, лук вплотную бьёт на CLOSE.
const BURN=.05,CLOSE=.7,SPREAD=.15;
const ST=(i,n,v)=>[i,n,v],POISON=(n,v)=>ST('poison',n,v),FIRE=n=>ST('fire',n,{burn:1}),OUT={m:'out'};
// наёмник: не дух и не нежить, их не нанимают
const merc=t=>q=>{const u=base(q);return['spirit','skeleton'].includes(u.branch.id)?'Духов и нежить не подкупить':(u.tier||0)>t?'Только тир '+t+' и ниже':q.hp>=q.max*.4?'Нужен враг, у которого ОЗ ниже 40%':''};
/* m: как работает
     hit   каждый обычный удар такой (своё движение берётся из картинок способности)
     pass  всегда, само
     act   по нажатию
     out   вне боя
   x — доля атаки, xs — доли по целям на линии, fall — на сколько падает урон с каждой целью, flat — урон числом, low — добавка тем, у кого Лвк ниже 6, half — вдвое меньше тем, у кого Лвк выше 10
   st — эффекты [значок, ходов (0 — до конца боя), что делает], self — эффекты на себя, cd — сколько ходов ждать, once — раз за бой, all — задевает и своих, strike — удар оружием: работают яд, золото и прочее */
const RULES={
 kupets:OUT,torgovets:OUT,schetovod:OUT,investor:OUT,glavny_investor:OUT,lyubitel_stavok:OUT,azartny_igrok:OUT,vezunchik:OUT,perekupshchik:OUT,schastlivchik:OUT,glava_gildii:OUT,shut_korol_vorov:OUT,
 bogach:{m:'pass',purse:5},podkupshchik:{m:'act',once:1,cost:30,bad:merc(3),leave:1},tayny_sovetnik:{m:'act',once:1,cost:50,bad:merc(9),turn:1},
 tolstosum:{m:'hit',gold:.02},denezhny_meshok:{m:'act',cd:3,x:1,strike:1,spend:.25},zolotoy_baron:{m:'hit',gold:.05},
 // Лучник
 arbaletchik:{m:'hit',pierce:.5,reload:1},tyazhely_arbaletchik:{m:'act',self:[ST('shield',0,{pavise:1})]},snayper:{m:'hit',pierce:.5,reload:1,vs:1.5},
 volny_strelok:{m:'act',x:.6,strike:1},lesnoy_strelok:{m:'pass',ambush:1},lesnoy_ataman:{m:'hit',xs:[1,.7],loot:10},korol_lesa:{m:'pass',ambushAll:1},
 yadovity_strelok:{m:'hit',st:[POISON(2,{pct:.05})]},otravitel:{m:'act',x:.7,strike:1},gadyuka:{m:'hit',st:[POISON(2,{pct:.1})]},aspid:{m:'hit',st:[ST('curse',2,{pct:.05})]},
 okhotnik:{m:'pass',beast:.2},sledopyt:{m:'pass',on:1,see:3,st:[POISON(2,{flat:4})]},eger:{m:'pass',on:1,see:3,spread:1,st:[POISON(2,{flat:4})]},lovchiy:{m:'act',x:1,strike:1,st:[ST('trap',1,{move:-2})]},master_okhoty:{m:'pass',beast:.3},
 // Скелет
 skelet:{m:'pass',undead:1},skelet_voin:{m:'pass',front:.25},kostyanoy_latnik:{m:'pass',front:.4},kostyanoy_strazh:{m:'pass',cover:1},vechny_strazh:{m:'pass',front:.5,reborn:[1,.3]},
 rytsar_smerti:{m:'pass',dread:[1,.15,1,.25]},povelitel_uzhasa:{m:'pass',dread:[2,.2,2,.3]},
 skelet_luchnik:{m:'hit',st:[POISON(2,{flat:3})]},kostyanoy_strelok:{m:'act',x:.6,strike:1,st:[POISON(2,{flat:3})]},myortvy_strelok:{m:'hit',xs:[1,.7]},prizrachny_strelok:{m:'act',x:.7,strike:1},
 chumnoy_strelok:{m:'hit',spread:1,st:[ST('plague',2,{flat:3})]},vestnik_chumy:{m:'pass',on:1,spread:1,st:[ST('plague',2,{flat:3,mor:1})]},
 kostyanaya_gruda:{m:'act',eat:[1,.5,.2]},kostyanoy_golem:{m:'act',eat:[3,.4,.15]},kostyanoy_koloss:{m:'act',x:.8,toss:1},kostyanoy_titan:{m:'act',x:.7,st:[ST('slow',1,{move:-1})]},
 // Дух
 ogonyok:{m:'pass',ether:1},prizrak:{m:'hit',st:[ST('frost',1,{move:-1})]},moroznyy_prizrak:{m:'hit',st:[ST('frost',1,{move:-2,ini:-1})]},ledyanoy_prizrak:{m:'pass',chill:[1,0]},dukh_zimy:{m:'pass',chill:[2,.05]},
 plakalshchitsa:{m:'act',st:[ST('weak',2,{out:-.1}),ST('slow',2,{ini:-1})]},banshi:{m:'act',st:[ST('fear',1,{ini:-2,skip:.25})]},vestnitsa_smerti:{m:'act',st:[ST('fear',1,{ini:-2,skip:.25})],first:[ST('mark',2,{mark:1.5})]},
 poltergeyst:{m:'act',x:.8,push:1},buynyy_dukh:{m:'act',x:.6,toss:1},neupokoennyy:{m:'act',once:1,st:[ST('ghost',1,{own:1})]},oderzhimyy_dukh:{m:'act',once:1,st:[ST('ghost',2,{own:1})]},
 gnevnyy_dukh:{m:'act',cd:1,x:.5,windy:.5},dukh_buri:{m:'act',x:.6,windy:.5},
 dukh_khranitel:{m:'pass',guard:[1,.2]},predok:{m:'pass',guard:[2,.2],brave:2},dukh_roda:{m:'act',once:1,raise:1,near:1},velikiy_predok:{m:'act',once:1,raise:2,near:2},
 // Великан
 zhelezny_velikan:{m:'act',flat:100,all:1,windup:1},zhelezny_krushitel:{m:'act',cd:2,flat:100,half:1,all:1,club:1},kostolom:{m:'pass',skin:'zhelezny_krushitel',crack:3},zemlekrushitel:{m:'act',cd:2,flat:120,half:1,all:1,club:1},
 zhelezny_titan:{m:'hit',stun:[.25,.1]},stalnoy_titan:{m:'hit',stun:[.35,.15],shove:1},nesokrushimy:{m:'pass',solid:1,iron:.2},
 ogromny_velikan:{m:'act',cd:3,flat:40,low:20},shipasty_gromila:{m:'pass',thorns:.1},gruda_myshts:{m:'act',cd:3,flat:60,low:20,st:[ST('slow',2,{move:-1,iniHalf:1})]},goliaf:{m:'pass',thorns:.2},
 zadira:{m:'act',cd:2,st:[ST('taunt',1,{taunt:1})]},buyan:{m:'act',cd:2,leap:1,st:[ST('taunt',1,{taunt:1})]},vozhak_velikanov:{m:'act',cd:2,leap:2,st:[ST('taunt',1,{taunt:1})]},
 bouler:{m:'hit',fall:.2,all:1},kamnekat:{m:'hit',fall:.2,all:1,tip:.3},lavina:{m:'act',cd:2,x:1,fall:.2,all:1},
 metatel_valunov:{m:'act',flat:40,all:1,rock:1},skalolom:{m:'pass',skin:'metatel_valunov',block:1},syn_gor:{m:'act',flat:70,all:1,rock:1,first:[ST('stun',1,{stun:1})]},
 // Колдун
 charodey:{m:'hit',st:[FIRE(1)]},ogneduv:{m:'act',x:.8,all:1,st:[FIRE(2)]},piromant:{m:'act',x:.6,st:[FIRE(1)]},povelitel_plameni:{m:'act',cd:2,x:.9,all:1,st:[FIRE(2)]},
 stuzhnik:{m:'act',st:[ST('frost',2,{move:-2,ini:-2})]},vladyka_stuzhi:{m:'act'},
 vedun:{m:'act',st:[ST('weak',2,{out:-.2})]},chernoknizhnik:{m:'act',x:.8,drain:1},proklinatel:{m:'act',st:[ST('curse',3,{out:-.3,def:-3,noheal:1})]},cherny_koldun:{m:'pass',reap:[3,.1,.15,5]},
 shaman:{m:'act',once:1},zaklinatel_dukhov:{m:'act',once:1,spirits:.2},grobokopatel:{m:'act',grave:1,life:3},nekromant:{m:'act',grave:1},povelitel_mertvykh:{m:'act',grave:2},lich:{m:'pass',reborn:[2,.5,1]},
 // Шут. K меняет то, что написано в skills.py
 shut_nasmeshnik:{m:'act',st:[ST('taunt',1,{only:1})]},shut_skomorokh:{m:'pass',dodge:.15,mock:1},shut_provokator:{m:'act',st:[ST('taunt',1,{only:1})],self:[ST('shield',1,{inn:-.25})]},shut_korolevsky_shut:{m:'act',strip:1},
 shut_zadira:{m:'pass',counter:.5},shut_zuboskal:{m:'pass',dodge:.2,laugh:.3},shut_peresmeshnik:{m:'act',once:1,mimic:.7},shut_chrevoveshchatel:{m:'act',order:2},
 shut_kukolnik:{m:'act',cd:3,st:[ST('puppet',1,{puppet:1})],bad:q=>q.hp>=q.max*.5?'Нужен враг, у которого ОЗ ниже 50%':''},
 shut_fokusnik:{m:'act',useMove:1,swap:1,K:{aim:'gaze',r:3,ally:1}},shut_illyuzionist:{m:'act',ill:1},shut_fantom:{m:'act',ill:2,phantom:.4},shut_master_mirazhey:{m:'act',once:1,illAll:2},shut_naperstochnik:{m:'act',shuffle:3},
 shut_zhonglyor:{m:'pass'},shut_zhonglyor_klinkov:{m:'act',x:.6,strike:1,K:{n:3}},shut_shtorm_klinkov:{m:'act',x:.6,strike:1,rays:1},shut_ogneglotatel:{m:'act',x:.7,cone:1,st:[FIRE(2)]},
 shut_feyerverker:{m:'act',x:.8,all:1,st:[FIRE(1),ST('down',1,{blind:.3})],K:{area:1}},shut_karmannik:{m:'pass',steal:[3,30]},shut_plut:{m:'act',strip:2},shut_master_vor:{m:'act',strip:2},shut_medvezhatnik:{m:'act',strip:3},
 shut_shuler:{m:'act',later:1},shut_korol_shulerov:{m:'act',once:1,ace:1},shut_akrobat:{m:'pass',dodge:.1,jump:1},shut_kanatokhodets:{m:'act',x:.6,over:1,dodge:.15}};
const MODE={hit:'каждый удар',pass:'работает всегда',out:'вне боя'};
// чем бьёт: стрелы и колющее слабее по нежити, дробящее сильнее; магия проходит сквозь бесплотность
const ARROWS='bow xbow xbow_heavy xbow_long leaf bigbow poison poison_big viper curse harpoon tusk bonepoison bonebow deadbow light plague'.split(' '),STAB='dagger snake quill bonespear pike knives manyknives'.split(' '),BLADE='rust boneaxe scythe hook'.split(' '),HEAVY=['kostyanoy_golem','kostyanoy_koloss','kostyanoy_titan'];
const kindOf=e=>{const u=base(e),w=(SD.units[u.id]||{}).w;return['sorcerer','spirit'].includes(u.branch.id)||['fire','rocket'].includes(w)?'magic':ARROWS.includes(w)?'arrow':STAB.includes(w)?'stab':BLADE.includes(w)?'blade':'blunt'};

// ---- боец на поле
let gold=300,turns=true,round=1,fallen=[],floats=[],waits=[],blocks=[],show=false,after=null,wantNext=false,newSide=1,lastFoe={},passT=0,passAt=-1e9,roundAt=-1e9;
const WOOD=[[-2,-2],[-3,-1],[-1,3],[1,3],[0,4]],wood=c=>WOOD.some(w=>same(w,c));
const base=e=>e.unit||DUM,P=e=>e===me?pos:e.c,live=()=>me.dead?[...foes]:[me,...foes],rl=e=>e.unit&&!e.ill?e.unit.ab.map(a=>a.r):[],has=(e,k)=>rl(e).reduce((m,r)=>r[k]!==undefined&&!(m>r[k])?r[k]:m,0),
 sum=(e,k)=>e.st.reduce((s,x)=>s+(x.v&&x.v[k]||0),0),foeOf=(a,b)=>!!a.ally!==!!b.ally,rnd=()=>Math.random();
function mk(unit,c,ally,f=1){const u=unit||DUM;return{unit:unit||undefined,c:[...c],ally:ally?1:0,f,uid:UID++,hp:u.hp,max:u.hp,st:[],cd:{},used:{},hit:-1e9,born:-1e9,mv:u.move,act:1}}
const passive=e=>e.ill||!e.unit&&!e.pl;                                    // мишень и иллюзия сами не ходят
const armorOf=e=>Math.max(0,base(e).def+(has(e,'purse')?Math.min(has(e,'purse'),Math.floor(gold/100)):0)+sum(e,'def')),
 atkOf=e=>base(e).atk*(1+(e.atkUp||0))*(base(e).branch.id==='spirit'?1+Math.max(0,...live().filter(a=>!foeOf(a,e)).map(a=>has(a,'spirits')||0)):1),
 iniOf=e=>Math.max(0,base(e).ini+sum(e,'ini'))*(sum(e,'iniHalf')?.5:1),moveOf=e=>Math.max(0,base(e).move+sum(e,'move')),
 near2=(e,k,foe)=>live().filter(a=>a!==e&&foeOf(a,e)===foe&&has(a,k)&&dist(P(a),P(e))<=has(a,k)[0]);
const hidden=(e,by=me)=>sum(e,'hide')>0&&foeOf(e,by)&&!live().some(a=>!foeOf(a,by)&&has(a,'see')&&dist(P(a),P(e))<=has(a,'see'));
const light=e=>base(e).branch.id!=='giant'&&!HEAVY.includes(base(e).id)&&!has(e,'solid');
const inFront=(t,a)=>{const d=P(a)[0]-P(t)[0],f=t===me?face:t.f||1;return!d||Math.sign(d)===f};

// сколько урона нанесёт a по t: [от, до]
function calc(a,t,o={}){const k=kindOf(a),far=dist(P(a),P(t))>1,shot=k==='arrow'||base(a).range>1&&k!=='magic';let x=o.x??1,def=armorOf(t)*(1-Math.max(o.pierce||0,o.strike?has(a,'pierce')||0:0));
 x*=Math.max(.1,1+sum(a,'out')-Math.max(0,...near2(a,'dread',true).map(e=>has(e,'dread')[1])));
 if(o.strike){if(k==='arrow'&&!far)x*=CLOSE;if(sum(a,'hide')&&base(a).range>1)x*=1.3;if(has(a,'vs')&&(base(t).branch.id==='sorcerer'||base(t).range>1))x*=has(a,'vs');if(has(a,'beast')&&base(t).beast)x*=1+has(a,'beast')}
 let n=((o.flat??atkOf(a))+(o.add||0)+(o.flat!==undefined&&o.low&&base(t).agi<6?o.low:0))*x;if(o.half&&base(t).agi>10)n/=2;n=Math.max(1,n-def);
 if(has(t,'undead'))n*=k==='arrow'||k==='stab'?.7:k==='blunt'?1.3:1;if(has(t,'ether')&&k!=='magic')n*=.7;if(has(t,'iron')&&k!=='magic')n*=1-has(t,'iron');
 const past=o.strike&&has(a,'vs');if(!past&&has(t,'front')&&inFront(t,a))n*=1-has(t,'front');if(shot){if(!past&&sum(t,'pavise'))n*=.5;if(has(t,'windy'))n*=1-has(t,'windy');
  if(!past&&live().some(g=>g!==t&&!foeOf(g,t)&&has(g,'cover')&&dist(P(g),P(t))===1&&P(g)[1]===P(t)[1]&&Math.sign(P(g)[0]-P(t)[0])===(g===me?face:g.f||1)&&Math.sign(P(a)[0]-P(t)[0])===(g===me?face:g.f||1)))n=0}
 n*=Math.max(.1,1+sum(t,'inn'));if(has(t,'phantom')&&foes.some(q=>q.ill&&q.by===t.uid))n*=1-has(t,'phantom');n*=1-Math.max(0,...near2(t,'guard',false).map(e=>has(e,'guard')[1]));if(a.ill)n=0;
 const pure=o.strike&&!a.ill&&has(a,'gold')?gold*has(a,'gold'):0,lo=n?Math.max(1,Math.round(n*(1-SPREAD))):0,hi=n?Math.max(1,Math.round(n*(1+SPREAD))):0;return[lo+Math.round(pure),hi+Math.round(pure)]}
const float=(q,s,col='#fff')=>{const c=P(q),k=floats.filter(f=>same(f.c,c)&&clock-f.t<350).length;floats.push({c:[...c],s,col,t:clock+k*170,up:(base(q).scale||1)>1?74:60})},wait=(ms,fn)=>waits.push({t:clock+ms,fn});
const noise=(r,q)=>{if(r&&sound&&ac&&ac.state==='running')play(r,0,(P(q)[0]*HW/2-camX)/500)};
function hurt(t,n,src,why){n=Math.round(n);if(t.dead)return 0;t.hp-=n;float(t,n?'−'+n+(why?' '+why:''):'0',n?'#ff8f7a':'#cfd8dc');if(t!==me)t.hit=clock;if(t.hp<=0)die(t,src,why);return n}
function heal(e,n){if(e.dead)return;if(sum(e,'noheal')){float(e,'не лечится','#c9a6ff');return}n=Math.min(e.max-e.hp,Math.round(n));if(n>0){e.hp+=n;float(e,'+'+n,'#9be88a')}}
function die(t,src,why){t.hp=0;t.dead=clock;const c=[...P(t)],mor=t.st.find(e=>e.v&&e.v.mor),seen=t.st;t.st=[];t.windup=t.leap=null;
 if(t.ill){foes=foes.filter(q=>q!==t);float(t,'иллюзия','#c9a6ff');wayKey='';return}
 const R=has(t,'reborn');if(R&&!t.used.reborn){t.used.reborn=1;t.rise={n:R[0],hp:R[1],need:R[2]}}
 for(const e of live())if(has(e,'reap')&&e!==t&&dist(P(e),c)<=has(e,'reap')[0]&&(e.souls||0)<has(e,'reap')[3]){e.souls=(e.souls||0)+1;e.atkUp=(e.atkUp||0)+has(e,'reap')[1];addSt(e,[ST('soul',0,{up:1})]);heal(e,e.max*has(e,'reap')[2])}
 if(src&&src!==t&&foeOf(src,t)&&has(src,'loot')){gold+=has(src,'loot');float(src,'+'+has(src,'loot')+' золота','#ffd866')}
 const B=SD.body[(SD.units[base(t).id]||{}).body];if(t!==me){foes=foes.filter(q=>q!==t);t.c=c;fallen.push(t);if(B)B[2].forEach(([f,r])=>wait(f*90,()=>noise(r,t)))}
 if(why==='яд'&&mor&&by.skelet)wait(900,()=>{fallen=fallen.filter(q=>q!==t);spawn(by.skelet,c,mor.v.side,2)});wayKey='';panel()}
// новый боец на поле: на саму клетку или на ближайшую свободную
const free=c=>inside(c)&&!same(c,pos)&&!foeAt(c)&&!iced(c),closest=(c,r=3)=>{for(let i=0;i<=r;i++){const l=ring(c,i).filter(x=>dist(c,x)===i&&free(x));if(l.length)return l[0]}return null};
function spawn(u,c,ally,life,o){c=closest(c);if(!c)return null;const q=Object.assign(mk(u,c,ally,ally?1:-1),{born:clock,life:life||0,done:1},o);foes.push(q);wayKey='';return q}
function revive(t,part){const c=closest(t===me?pos:t.c);if(!c&&t!==me)return;t.dead=0;t.gone=0;t.started=0;t.rise=null;t.hp=Math.max(1,Math.round(t.max*part));t.hit=-1e9;t.done=1;if(t!==me){fallen=fallen.filter(q=>q!==t);t.c=c;t.born=clock;foes.push(t)}float(t,'встал','#9be88a');wayKey=''}

// ---- эффекты под бойцом
const GOOD=['shield','leaf','soul'],BADFEAR=e=>has(e,'undead')||live().some(a=>!foeOf(a,e)&&has(a,'brave')&&dist(P(a),P(e))<=has(a,'brave'));
function addSt(q,l,from){for(const[i,n,v]of l||[]){if(from&&v){
   if((v.pct||v.flat)&&has(q,'undead')||v.skip&&BADFEAR(q)||(v.stun||v.down)&&has(q,'solid')){float(q,'не действует','#cfd8dc');continue}}
  const w=v&&{...v};if(w&&w.mor)w.side=from.ally;const o=q.st.find(e=>e.i===i);if(o){o.n=Math.max(o.n,n);o.t=clock;o.v={...o.v,...w};if(from)o.by=from}else q.st.push({i,n,t:clock,v:w,by:from,fresh:q===me&&!!from&&from===me})}wayKey=''}
const demoSt=(q,l)=>{for(const[i,n]of l||[])if(!q.st.some(e=>e.i===i))q.st.push({i,n,t:clock,demo:1})};
// отбросить на клетку прочь
function shove(q,from,f){if(has(q,'solid')||q===me){float(q,'не сдвинуть','#cfd8dc');return}const a=xyOf(from),b=xyOf(q.c),d=[b[0]-a[0]||f,b[1]-a[1]],l=Object.keys(WAY).map(k=>{const c=add(q.c,k),z=xyOf(c);return{c,w:((z[0]-b[0])*d[0]+(z[1]-b[1])*d[1])/Math.hypot(z[0]-b[0],z[1]-b[1])}}).sort((x,y)=>y.w-x.w).slice(0,3).find(x=>free(x.c));
 if(!l)return;slide(q,l.c)}
function slide(q,c){q.do={k:'slide',t:clock,from:q.c};q.c=[...c];q.st=q.st.filter(e=>!(e.v&&e.v.pavise));wayKey=''}

// ---- удар доходит до цели
const PLAIN={m:'hit',x:1,strike:1};
function hitOn(a,t,o){if(t.dead||t.tmp)return false;if(!o.area&&rnd()<(has(t,'dodge')||0)+sum(a,'blind')){float(t,'мимо','#cfd8dc');if(has(t,'mock'))addSt(a,[ST('weak',2,{out:-.15})],t);if(has(t,'laugh')&&rnd()<has(t,'laugh'))addSt(a,[ST('stun',1,{stun:1})],t);return false}
 const[lo,hi]=calc(a,t,o),n=hurt(t,lo+rnd()*(hi-lo),a),melee=base(a).range===1&&dist(P(a),P(t))===1;
 if(melee&&has(t,'thorns')&&n)hurt(a,Math.max(1,n*has(t,'thorns')),t,'шипы');if(melee&&o.strike&&!t.dead&&has(t,'counter')&&!sum(t,'stun')&&!a.dead){const[l,h]=calc(t,a,{x:has(t,'counter')});hurt(a,(l+h)/2,t,'ответ')}
 return{n}}
// всё, что срабатывает при каждом ударе оружием
function onHit(q,n,X){for(const r of rl(me)){if(q.dead)break;if((r.m==='hit'||r.on)&&r.st)addSt(q,r.st,me);
  if(r.stun&&rnd()<(base(q).agi>10?r.stun[1]:r.stun[0]))addSt(q,[ST('stun',1,{stun:1})],me);if(r.shove)shove(q,pos,X);if(r.tip&&n===0&&rnd()<r.tip){q.do={k:'down',t:clock,f:X};addSt(q,[ST('stun',1,{stun:1})],me)}
  if(r.steal&&(me.stolen||0)<r.steal[1]){me.stolen=(me.stolen||0)+r.steal[0];gold+=r.steal[0];float(me,'+'+r.steal[0]+' золота','#ffd866')}
  if(r.spread)for(const z of foes)if(z!==q&&!foeOf(z,q)&&dist(z.c,q.c)===1)addSt(z,q.st.filter(e=>e.v&&(e.v.pct||e.v.flat)).map(e=>[e.i,e.n,e.v]),me)}}
function land(q,s,n,use){const K=ab.k,R=use?ab.r:PLAIN,X=Math.sign((q.c||pos)[0]-pos[0])||s.f;if(q.tmp){q.hit=clock;return}
 if(use&&special(R,q,s,n))return;const deals=R.m==='hit'||R.x||R.flat,o={x:R.xs?R.xs[Math.min(n,R.xs.length-1)]:R.fall?Math.max(.2,(R.x||1)-R.fall*(s.ord?s.ord[n]:n)):R.x||1,flat:R.flat,low:R.low,half:R.half,pierce:R.pierce,strike:R.m==='hit'||R.strike,add:R.spend?me.spent||0:0,area:!!(R.flat||use&&(K.area||K.aim==='around'))};
 let ok=!deals;if(deals){const times=use&&K.n>1&&n===0?1+Math.max(0,K.n-s.foes.length):1;for(let i=0;i<times;i++){const h=hitOn(me,q,o);if(h){ok=true;if(o.strike)onHit(q,n,X);if(R.drain)heal(me,h.n)}}}
 if(q.dead||!ok)return;if(use&&R.m!=='hit')addSt(q,R.st,me);if(use&&R.first&&q===s.foe)addSt(q,R.first,me);if(R.push||R.toss&&light(q))shove(q,pos,X);
 if(use&&R.club&&has(me,'crack')){addSt(q,[ST('crack',2,{def:-has(me,'crack')})],me);q.st=q.st.filter(e=>e.i!=='shield')}
 }
// способности, которые делают что-то особенное с целью
function special(R,q,s,n){
 if(R.leave){gold-=R.cost;q.do={k:'leave',t:clock,f:Math.sign(q.c[0]-pos[0])||s.f};q.gone=1;wait(1150,()=>{foes=foes.filter(x=>x!==q);wayKey='';panel()});return 1}
 if(R.turn){gold-=R.cost;q.ally=me.ally;q.st=[];addSt(q,[ST('puppet',0,{})]);float(q,'теперь за нас','#c9a6ff');return 1}
 if(R.grave){const l=[q,...fallen.filter(x=>x!==q&&dist(x.c,pos)<=ab.k.r)].slice(0,R.grave);for(const x of l)wait(650,()=>{fallen=fallen.filter(y=>y!==x);spawn(by.skelet||null,x.c,me.ally,R.life,{by:me.uid})});return 1}
 if(R.raise){const l=[q,...fallen.filter(x=>x!==q&&!foeOf(x,me)&&dist(x.c,pos)<=R.near)].slice(0,R.raise);l.forEach(x=>revive(x,.3));return 1}
 if(R.swap){const c=q.c;q.c=[...pos];pos=[...c];q.born=clock;wayKey='';return 1}
 if(R.strip){const l=q.st.filter(e=>GOOD.includes(e.i)&&(R.strip!==3||e.i==='shield'));q.st=q.st.filter(e=>!l.includes(e));float(q,l.length?'без усилений':'усилений нет','#ffd866');if(R.strip===2)for(const e of l.slice(0,1))me.st.push({...e,t:clock,fresh:true});return 1}
 if(R.later){const a=me.qi||0;me.qi=99;q.qi=-99;float(q,'ходит последним','#ffd866');return 1}
 if(R.ace){q.done=1;me.again=1;float(q,'теряет ход','#ffd866');return 1}
 if(R.order){pickCell={q,l:ring(q.c,R.order).filter(c=>free(c))};say('Куда шагнёт враг? Нажмите на жёлтую клетку');return 1}
 if(R.mimic){const L=lastFoe[me.ally?0:1];if(!L)return 1;const T=foes.filter(x=>foeOf(x,me)&&(x===q||(L.k.area&&dist(x.c,q.c)<=L.k.area)||(L.k.aim==='around'&&dist(x.c,pos)<=L.k.r)));for(const x of T){if(L.r.x||L.r.flat)hitOn(me,x,{x:(L.r.flat?1:L.r.x)*R.mimic,flat:L.r.flat,area:1});if(!x.dead)addSt(x,L.r.st,me)}float(me,L.n,'#ffd866');return 1}
 if(R.over){const c=[2*q.c[0]-pos[0],2*q.c[1]-pos[1]];if(hitOn(me,q,{x:R.x,strike:1}))onHit(q,0,1);if(free(c)){pos=c;wayKey=''}return 1}
 return 0}
let pickCell=null;
// способности на себя
function selfDo(A){const R=A.r;addSt(me,R.self,me);
 if(R.eat){const l=foes.filter(q=>!foeOf(q,me)&&q.unit&&q.unit.id==='skelet'&&dist(q.c,pos)===1).slice(0,R.eat[0]-(me.eaten||0));for(const q of l){foes=foes.filter(x=>x!==q);me.eaten=(me.eaten||0)+1;const h=Math.round(base(me).hp*R.eat[1]);me.max+=h;me.hp+=h;me.atkUp=(me.atkUp||0)+R.eat[2];float(me,'+'+h+' ОЗ','#9be88a')}wayKey=''}
 if(R.ill){foes=foes.filter(q=>!(q.ill&&q.by===me.uid));for(let i=0;i<R.ill;i++)spawn(cur,pos,me.ally,0,{ill:1,hp:1,max:1,by:me.uid,f:face})}
 if(R.illAll)for(const e of live().filter(e=>!foeOf(e,me)&&!e.ill))spawn(e.unit,P(e),me.ally,R.illAll,{ill:1,hp:1,max:1,by:e.uid,f:e===me?face:e.f});
 if(R.shuffle){const l=foes.filter(q=>!foeOf(q,me)&&dist(q.c,pos)<=3).slice(0,R.shuffle),c=l.map(q=>q.c);l.forEach((q,i)=>{q.do={k:'slide',t:clock,from:q.c};q.c=c[(i+1)%c.length]});foes.forEach(q=>q.st=q.st.filter(e=>!(e.v&&e.v.only)));wayKey=''}
 panel()}
// почему способность сейчас не применить; '' — можно
function blocked(A,q){const R=A.r;if(me.dead)return'Боец погиб';if(turns){if(R.useMove?me.mv<=0||me.act<=0:me.act<=0)return'Этот боец уже сходил';if(me.cd[A.n])return'Перезарядка: ещё '+me.cd[A.n]+(me.cd[A.n]===1?' ход':' хода');if(R.once&&me.used[A.n])return'Раз за бой: уже применил'}
 if(turns&&R.strike&&me.cd.shot)return'Оружие перезаряжается';if(R.cost&&gold<R.cost)return'Нужно '+R.cost+' золота';if(R.eat){if((me.eaten||0)>=R.eat[0])return'Больше не поглотит';if(!foes.some(x=>!foeOf(x,me)&&x.unit&&x.unit.id==='skelet'&&dist(x.c,pos)===1))return'Рядом нет своего Скелета. Перетащите его правой кнопкой'}
 if(R.mimic&&!lastFoe[me.ally?0:1])return'Враг ещё не применял умений';if(R.shuffle&&foes.filter(x=>!foeOf(x,me)&&dist(x.c,pos)<=3).length<2)return'Рядом нужно двое своих';
 if(q&&q!==me){const t=me.st.find(e=>e.v&&e.v.only&&e.by&&!e.by.dead);if(t&&!A.k.ally&&foeOf(q,me)&&q!==t.by)return'Его дразнит '+base(t.by).name+': бить можно только его';if(R.bad)return R.bad(q)}return''}
// кого можно выбрать целью
const pool=A=>A.r.grave?fallen.filter(q=>q.unit||1):A.r.raise?fallen.filter(q=>!foeOf(q,me)):foes.filter(q=>!q.gone&&mine(q,A)&&!hidden(q)&&!(A.r.swap&&q===me));

// ---- ходы
const order=()=>live().filter(e=>!e.done).sort((a,b)=>(b.qi||0)-(a.qi||0)||iniOf(b)-iniOf(a)||a.uid-b.uid);
// что случается с бойцом в начале его хода. true — ход пропал или боец погиб
function upkeep(e){e.started=1;e.act=1;e.mv=moveOf(e);if(e.cd.shot)float(e,'перезаряжает','#cfd8dc');
 for(const a of near2(e,'chill',true)){e.mv=Math.max(0,e.mv-1);const p=has(a,'chill')[1];float(e,'−1 ход','#8fd0ff');if(p)hurt(e,e.max*p,a,'холод')}
 if(fires.some(f=>same(f.c,P(e))))addSt(e,[FIRE(1)],{ally:!e.ally});
 for(const s of[...e.st])if(s.v&&!e.dead){if(s.v.pct||s.v.flat)hurt(e,s.v.flat||e.max*s.v.pct,s.by,'яд');if(s.v.burn&&!e.dead)hurt(e,e.max*BURN,s.by,'огонь')}
 if(e.dead)return true;const f=e.st.find(s=>s.v&&s.v.skip);if(sum(e,'stun')||f&&rnd()<f.v.skip){float(e,f&&!sum(e,'stun')?'боится':'пропускает ход','#ffd866');e.mv=e.act=0;return true}
 return false}
function finishTurn(e){if(e.done)return;e.done=1;e.started=0;if(turns)e.act=e.mv=0;e.qi=0;if(e.flip){e.ally=e.ally?0:1;e.flip=0}
 for(const s of[...e.st]){if(s.fresh){s.fresh=false;continue}if(s.n&&--s.n<=0){e.st=e.st.filter(x=>x!==s);if(s.v&&s.v.mark&&s.by&&!e.dead)hurt(e,atkOf(s.by)*s.v.mark,s.by,'метка')}}
 for(const k in e.cd)if(--e.cd[k]<=0)delete e.cd[k];for(const a of live())if(a.leap)a.leap.who=a.leap.who.filter(u=>u!==e.uid);
 if(e.life&&--e.life<=0&&!e.dead){if(e===me){e.hp=0;e.dead=clock}else{foes=foes.filter(q=>q!==e);float(e,'исчез','#cfd8dc')}}wayKey=''}
function newRound(){round++;fires=fires.filter(e=>--e.n>0);walls=walls.filter(e=>--e.n>0);blocks=blocks.filter(e=>--e.n>0);for(const e of live())e.done=0;
 for(const t of[...fallen,...(me.dead?[me]:[])])if(t.rise&&--t.rise.n<0){if(!t.rise.need||live().some(q=>q.by===t.uid&&!foeOf(q,t)&&q.unit&&q.unit.id==='skelet'))revive(t,t.rise.hp);else t.rise=null}
 float({c:pos,unit:null},'Круг '+round,'#ffd866');wayKey=''}
// сходил — ход сам переходит к следующему. Боец, которому ещё есть что делать, ждёт решения игрока
const spent=()=>me.act<=0||me.mv<=0&&!foes.some(q=>enemy(q)&&!hidden(q)&&reach(q.c))&&!cur.ab.some(A=>A.r.m==='act'&&!blocked(A)&&(A.k.aim==='self'||pool(A).some(q=>!blocked(A,q)&&spot(q.c,A))));
function passOn(){if(!turns||job||after||waits.length||pickCell||putting||carry||me.dead||me.done||!spent()){passT=0;return}
 if(!passT){passT=clock+350;return}if(clock<passT)return;passT=0;passAt=performance.now();finishTurn(me);advance()}
// Enter с клавиатуры и кнопка. Если круг только что сменился сам, нажатие не должно съесть и следующий
function pressEnd(){if(performance.now()-roundAt<500)return;nextTurn()}
// Enter: сразу новый круг. Кто не успел сходить, пропускает ход, но яд и огонь на нём срабатывают
function nextTurn(){if(job||after||waits.length){wantNext=true;return}wantNext=false;passT=0;auto=null;pickCell=null;tmp=[];show=false;
 if(!turns){for(const e of live()){e.done=0;upkeep(e);if(!e.dead)finishTurn(e);e.done=0;e.act=1;e.mv=moveOf(e)}newRound();if(me.dead)fell();panel();return}
 for(const e of live())if(!e.done&&!e.dead){if(!e.started)upkeep(e);if(!e.dead)finishTurn(e)}
 newRound();say('Круг '+round);advance()}
// щелчок по самому себе: боец пропускает остаток хода
function skipTurn(){if(!turns||job||after||waits.length||me.dead)return;pickCell=null;tmp=[];passT=0;finishTurn(me);advance()}
function advance(){for(let guard=0;guard<400;guard++){
  const L=live().find(e=>e.leap&&!e.leap.who.some(u=>live().some(q=>q.uid===u)));if(L){leapNow(L);return}
  const l=order();if(!l.length){if(!live().some(e=>!passive(e))){say('Бойцов не осталось. Нажмите «Всё на место» или «Вылечить всех»');panel();return}newRound();roundAt=performance.now();say('Все сходили. Круг '+round);continue}
  const e=l[0];if(passive(e)&&!e.st.some(s=>s.v&&(s.v.taunt||s.v.only||s.v.own)&&!sum(e,'stun'))){upkeep(e);if(!e.dead)finishTurn(e);continue}
  startTurn(e);return}}
function startTurn(e){if(e!==me)control(e);if(e.started){settle();panel();return}const lost=upkeep(e);settle();if(e.dead){fell();return}
 if(lost){say(base(e).name+' пропускает ход');wait(800,()=>{if(me===e&&!job){finishTurn(e);advance()}});panel();return}
 if(e.windup){const w=e.windup;e.windup=null;ab=w.A;const f=foeAt(w.c)||Object.assign(mk(null,w.c,!e.ally),{tmp:1}),q=[];q.push(cast(q,pos,face,f));begin(q,null,'');panel();return}
 const D=near2(e,'dread',true).map(a=>has(a,'dread')).find(d=>(base(e).tier??9)<=d[2]);if(D&&!BADFEAR(e)&&e.unit&&rnd()<D[3]){say(base(e).name+' в страхе бежит');const from=near2(e,'dread',true)[0],l=Object.values(route()).filter(o=>o.n&&!o.busy).sort((a,b)=>dist(b.c,P(from))-dist(a.c,P(from)));e.act=0;after=()=>{finishTurn(me);advance()};if(l.length)go(l[0].c);else{const f=after;after=null;f()}panel();return}
 const own=e.st.find(s=>s.v&&s.v.own),pup=e.st.find(s=>s.v&&s.v.puppet),tn=e.st.find(s=>s.v&&(s.v.taunt||s.v.only&&passive(e))&&s.by&&!s.by.dead);
 if(own||pup){e.flip=1;e.ally=e.ally?0:1;wayKey=''}
 if(own){say(base(e).name+' одержим и бьёт своих');force(foes.filter(q=>foeOf(q,e)&&!q.gone).sort((a,b)=>dist(pos,a.c)-dist(pos,b.c))[0]);return}
 if(tn&&foeOf(tn.by,e)){say(base(e).name+' бьёт того, кто его дразнит');force(tn.by);return}
 panel()}
// ход без игрока: дойти и ударить
function force(q){after=()=>{finishTurn(me);advance()};const stop=()=>{const f=after;after=null;wait(400,()=>f&&f())};if(!q){stop();return}
 if(can(q)){go(q.c);if(!job)stop();panel();return}me.act=0;const l=Object.values(route()).filter(o=>o.n&&!o.busy).sort((a,b)=>dist(a.c,q.c)-dist(b.c,q.c)||a.n-b.n);if(l.length&&dist(l[0].c,q.c)<dist(pos,q.c))go(l[0].c);else stop();panel()}
const can=q=>cur.range>1?dist(pos,q.c)<=cur.range&&!me.cd.shot:Object.values(route()).some(o=>!o.busy&&dist(o.c,q.c)===1);
// Злой прыжок: враги отбили свои удары, теперь прыжок
function leapNow(e){const r=e.leap.r;e.leap=null;const back=me;if(e!==me)control(e);const A=cur.ab.find(a=>a.r.leap);ab={...A,r:{m:'act',flat:40,low:20},k:{...A.k,r,st:[],area:0}};const q=[],l=foes.filter(x=>foeOf(x,me)&&dist(x.c,pos)<=r),f=l[0]||Object.assign(mk(null,[pos[0]+2*face,pos[1]],!me.ally),{tmp:1});q.push(cast(q,pos,face,f));
 after=()=>{me.done=1;advance()};const d=me.done;begin(q,null,'',true);say(cur.name+' прыгает')}
// боец под управлением погиб: показать гибель и передать ход
function fell(){me.gone=1;after=()=>{me.done=1;if(turns)advance();else{const q=foes.find(x=>!passive(x));if(q)control(q)}panel()};job=null;begin([{a:cur.anims.death?'death':'hurt',f:face}],null,'',true)}
// засада: стрелок в кустах невидим, пока не выстрелит
function settle(){for(const e of live()){const w=wood(P(e));if(!w){e.seen=0;if(sum(e,'hide'))e.st=e.st.filter(s=>s.i!=='leaf')}else if(e.seen){if(sum(e,'hide'))e.st=e.st.filter(s=>s.i!=='leaf')}else if(!sum(e,'hide')&&base(e).range>1&&(has(e,'ambush')||live().some(a=>!foeOf(a,e)&&has(a,'ambushAll'))))addSt(e,[ST('leaf',0,{hide:1})])}}
// движение закончилось
function settled(j){settle();if(me.dead&&!me.gone){after=null;fell();return true}if(after){const f=after;after=null;f();return true}
 if(me.again){me.again=0;me.act=1;me.mv=moveOf(me);say('Ещё один ход: '+cur.name)}
 if(wantNext){nextTurn();return true}panel();return false}
// сколько стоит движение
function pay(q,A,free){const acts=q.some(s=>s.a.startsWith('attack')||s.a==='skill'||s.pay),steps=q.filter(s=>s.a==='walk').length;if(steps)me.st=me.st.filter(e=>!(e.v&&e.v.pavise));
 if(acts&&!free){const plain=q.some(s=>s.a.startsWith('attack')),R=plain?PLAIN:A.r;if(turns&&!R.useMove){me.act=0;me.mv=0}else if(R.useMove)me.mv=0;
  if(!plain){if(R.cd)me.cd[A.n]=R.cd+1;if(R.once)me.used[A.n]=1;if(R.spend){me.spent=Math.round(gold*R.spend);gold-=me.spent;float(me,'−'+me.spent+' золота','#ffd866')}if(R.m==='act')lastFoe[me.ally?1:0]={r:R,k:A.k,n:A.n}}
  if((plain||R.m==='hit'||R.strike)&&has(me,'reload'))me.cd.shot=2;if(cur.range>1&&sum(me,'hide')){me.seen=1}}
 else if(steps)me.mv=Math.max(0,me.mv-steps);wayKey=''}
const mvLeft=()=>me.dead?0:turns?Math.max(0,me.mv):moveOf(me),canHit=()=>!me.dead&&(!turns||me.act>0)&&!(turns&&me.cd.shot);
// зона контроля: вошёл на клетку рядом с врагом ближнего боя — остановился. Духи и акробат проходят
const zoned=c=>!ghost()&&!has(me,'jump')&&!sum(me,'hide')&&foes.some(q=>foeOf(q,me)&&!q.ill&&base(q).range===1&&dist(q.c,c)===1);
function healAll(){for(const t of[...fallen]){t.hp=t.max;revive(t,1)}if(me.dead)revive(me,1);for(const e of live()){Object.assign(e,{hp:e.max,st:[],cd:{},used:{},souls:0,stolen:0,windup:null,leap:null,seen:0});if(!e.eaten)e.atkUp=0}floats=[];fires=[];walls=[];blocks=[];me.done=0;me.act=1;me.mv=moveOf(me);wayKey='';settle();panel()}
// взять бойца под управление по правой кнопке: если он ещё не ходил, начинается его ход
function take(q){if(!foes.includes(q))return;if(q.ill){say('Это иллюзия, она ходить не умеет');return}after=null;pickCell=null;q.pl=1;if(turns&&!q.done&&!q.started){startTurn(q);say('Ходит '+cur.name)}else{control(q);say(turns&&q.done?cur.name+' уже сходил в этом круге':'Теперь вы ходите за бойца «'+cur.name+'»')}panel()}
function bout(){if(wantNext&&!job&&!after&&!waits.length)nextTurn();passOn();for(let i=0;i<waits.length;i++)if(clock>=waits[i].t){const w=waits.splice(i--,1)[0];w.fn()}floats=floats.filter(f=>clock-f.t<1100);for(const q of[me,...foes,...tmp])if(q.st.some(e=>e.demo&&clock-e.t>2400))q.st=q.st.filter(e=>!(e.demo&&clock-e.t>2400))}

// ---- рисование
function bush(x,y,k){const o=[[-15,5],[13,6],[-3,11],[4,-4],[-9,-3]];for(const[a,b]of o){const X=Math.round(x+a),Y=Math.round(y+b);v.fillStyle='#1c3524';v.fillRect(X-7,Y-6,14,10);v.fillRect(X-5,Y-8,10,14);v.fillStyle='#2f6b3a';v.fillRect(X-6,Y-5,12,8);v.fillRect(X-4,Y-7,8,11);v.fillStyle='#4f9a4a';v.fillRect(X-4,Y-6,5,3);v.fillRect(X+1,Y-3,3,2);v.fillStyle='#8fca62';v.fillRect(X-3,Y-6,2,1)}}
function rockAt(x,y){v.fillStyle='#111325';v.fillRect(x-15,y-16,30,20);v.fillRect(x-11,y-20,22,26);v.fillStyle='#6d6f7c';v.fillRect(x-14,y-15,28,18);v.fillRect(x-10,y-19,20,24);v.fillStyle='#9a9ba6';v.fillRect(x-10,y-17,14,6);v.fillStyle='#4a4b59';v.fillRect(x-8,y-2,20,5);v.fillRect(x+3,y-12,2,8)}
function bar(e,x,y){if(e.dead||e.tmp||e.gone)return;const w=34,h=Math.max(0,Math.min(1,e.hp/e.max));x=Math.round(x);y=Math.round(y)+4;v.fillStyle='#111325';v.fillRect(x-w/2-1,y-1,w+2,6);v.fillStyle='#4a2a2e';v.fillRect(x-w/2,y,w,4);v.fillStyle=e.ally?h>.35?'#6fc46a':'#d9b23c':h>.35?'#e0604e':'#d98a3c';v.fillRect(x-w/2,y,Math.max(h?1:0,Math.round(w*h)),4)}
function corpse(q,X,Y){const x=Math.round(X+q.c[0]*HW/2),y=Math.round(Y+q.c[1]*HR),ms=clock-q.dead;v.save();v.globalAlpha=ms<2200?1:.6;if(q.unit){const A=q.unit.anims.death,n=Math.min(A.frames-1,Math.max(0,Math.floor(ms*A.fps/1000)));put(v,q.unit,'death',n,x,y,q.f||1)}else{v.translate(x,y);v.rotate(1.45*Math.min(1,ms/260)*(q.f||1));v.drawImage(DU,0,0,96,96,-48,-84,96,96)}v.restore();if(q.rise){icon('skull',x,y-8)}}
function drawFloats(X,Y){v.font='bold 11px Segoe UI';v.textAlign='center';for(const f of floats){const u=(clock-f.t)/1100;if(u<0)continue;const x=Math.round(X+f.c[0]*HW/2),y=Math.round(Y+f.c[1]*HR-f.up+12-22*Math.min(1,u*1.6));v.globalAlpha=u>.75?(1-u)*4:1;v.lineWidth=3;v.strokeStyle='#111325';v.strokeText(f.s,x,y);v.fillStyle=f.col;v.fillText(f.s,x,y)}v.globalAlpha=1}
// ---- панель бойца и очередь
let railKey='',panelT=0;
function panel(){if(!cur||!$('#stats'))return;const u=base(me),n=(t,x,b)=>'<span>'+t+' <b'+(x>b?' class="up"':x<b?' class="dn"':'')+'>'+x+'</b></span>',atk=Math.round(atkOf(me)*(1+Math.max(-.9,sum(me,'out'))));
 $('#stats').innerHTML='<span class="hp">ОЗ <b>'+Math.max(0,me.hp)+'</b> из '+me.max+'</span>'+n('Атака',atk,u.atk)+n('Броня',armorOf(me),u.def)+n('Инициатива',Math.round(iniOf(me)),u.ini)+n('Ловкость',u.agi,u.agi)+n('Ход',moveOf(me),u.move)+(u.range>1?n('Дальность',u.range,u.range):'<span>Ближний бой</span>');
 if(document.activeElement!==$('#gold'))$('#gold').value=gold;
 $('#left').textContent=!turns?'Ходы выключены: бейте и ходите сколько угодно':me.dead?'Погиб':me.done?'Уже сходил в этом круге':me.act>0?'Может пройти '+mvLeft()+' и ударить'+(me.cd.shot?'. Оружие перезаряжается':''):'Сходил';$('#end').textContent='Новый круг (Enter)';
 cur.ab.forEach((A,i)=>{const b=document.querySelector('#abs [data-i="'+i+'"]');if(!b)return;const w=A.r.m==='act'?blocked(A):'';b.classList.toggle('off',!!w);b.querySelector('small').textContent=A.r.m==='act'?w||(A.r.cd?'перезарядка '+A.r.cd:A.r.once?'раз за бой':'можно применить'):MODE[A.r.m]});rail()}
function rail(){const l=turns?[me,...order().filter(e=>e!==me&&!passive(e))].filter(e=>!e.dead):[],key=round+'|'+l.map(e=>e.uid+':'+e.ally).join();if(key===railKey)return;railKey=key;const box=$('#rail');box.replaceChildren();if(!turns)return;const t=document.createElement('b');t.textContent='Круг '+round;box.append(t);
 for(const e of l){const c=document.createElement('canvas');c.width=c.height=48;const g=c.getContext('2d'),u=base(e);g.imageSmoothingEnabled=false;const draw=()=>put(g,u,'idle',0,24,u===DUM?54:(u.scale||1)>1?56:52,1,1);if(u.img.complete&&u.img.width)draw();else u.img.onload=draw;c.title=u.name;c.className=(e.ally?'a':'f')+(e===me?' now':'');c.onclick=()=>{if(e!==me&&!job)take(e)};box.append(c)}}
function about(q){const u=base(q);let t=u.name+(q.ill?' (иллюзия)':'')+': ОЗ '+q.hp+' из '+q.max+', атака '+Math.round(atkOf(q))+', броня '+armorOf(q)+', инициатива '+Math.round(iniOf(q))+', ловкость '+u.agi;if(foeOf(q,me)&&!me.dead){const H=cur.ab.find(A=>A.r.m==='hit'),r=calc(me,q,{x:H&&H.r.x||1,strike:1,pierce:H&&H.r.pierce});t+='. Ваш удар: '+r[0]+'–'+r[1]}return t}
