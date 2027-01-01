// ==== Бой на тестовом полигоне: характеристики, урон, гибель, ходы. app.py вставляет этот файл в страницу.
// Цифры бойцов берутся из generator/units_v7.py, цифры способностей записаны ниже в RULES по их описаниям.
//
// Урон как в игре 6.2.0: атака минус броня, разброс 15%, не меньше 1. За ход боец может пройти свой ход и один раз ударить или применить способность.
// Чего в описаниях нет, решено здесь: горение отнимает BURN от всех ОЗ за ход, лук вплотную бьёт на CLOSE.
const BURN=.05,CLOSE=.7,SPREAD=.15;
// ETHER — сколько физического урона доходит до духа, BRITTLE — дробящий удар по замёрзшему, BLAZE — горение отравленного, HERD — потолок прибавки зверям от всех укротителей
const ETHER=.25,BRITTLE=1.3,BLAZE=2,HERD=.5;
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
 kupets:OUT,torgovets:OUT,schetovod:OUT,investor:OUT,glavny_investor:OUT,lyubitel_stavok:OUT,azartny_igrok:OUT,vezunchik:OUT,perekupshchik:OUT,schastlivchik:OUT,glava_gildii:OUT,s_shut_korol_vorov:OUT,
 bogach:{m:'pass',purse:5},podkupshchik:{m:'act',once:1,cost:30,bad:merc(3),leave:1},tayny_sovetnik:{m:'act',once:1,cost:50,bad:merc(9),turn:1},
 tolstosum:{m:'hit',gold:.02},denezhny_meshok:{m:'act',cd:3,x:1,strike:1,spend:.25},zolotoy_baron:{m:'hit',gold:.05},
 // Лучник
 arbaletchik:{m:'hit',pierce:.5,reload:1},tyazhely_arbaletchik:{m:'act',self:[ST('aim',0,{aim:.4,inn:-.2,stay:1})]},snayper:{m:'hit',pierce:.5,reload:1,vs:1.5},
 osadnyy_strelok:{m:'hit',shove:1},ballistariy:{m:'hit',pierce:.5,reload:1,xs:[1,.7]},master_ballisty:{m:'act',cd:3,x:1,pierce:.5,strike:1},
 volny_strelok:{m:'act',x:.75,strike:1},lesnoy_strelok:{m:'pass',ambush:1},lesnoy_ataman:{m:'hit',xs:[1,.7],loot:10},korol_lesa:{m:'pass',ambushAll:1},
 yadovity_strelok:{m:'hit',st:[POISON(2,{pct:.05})]},otravitel:{m:'act',x:.7,strike:1},gadyuka:{m:'hit',st:[POISON(2,{pct:.1})]},aspid:{m:'hit',st:[ST('curse',2,{pct:.05})]},
 okhotnik:{m:'pass',beast:.2},sledopyt:{m:'pass',on:1,see:3,st:[POISON(2,{flat:4})]},eger:{m:'pass',on:1,see:3,spread:1,st:[POISON(2,{flat:4})]},lovchiy:{m:'act',x:1,strike:1,st:[ST('trap',1,{move:-2})]},master_okhoty:{m:'pass',beast:.3},
 // Скелет
 skelet:{m:'pass',undead:1},skelet_voin:{m:'pass',front:.25},kostyanoy_latnik:{m:'pass',front:.4},kostyanoy_strazh:{m:'pass',cover:1},vechny_strazh:{m:'pass',front:.5,reborn:[1,.3]},
 rytsar_smerti:{m:'pass',dread:[1,.15,1,.25]},povelitel_uzhasa:{m:'pass',dread:[2,.2,2,.3]},
 skelet_luchnik:{m:'hit',st:[POISON(2,{flat:3})]},kostyanoy_strelok:{m:'act',x:.7,strike:1,st:[POISON(2,{flat:3})]},myortvy_strelok:{m:'hit',xs:[1,.7]},prizrachny_strelok:{m:'act',x:1,strike:1},
 chumnoy_strelok:{m:'hit',spread:1,st:[ST('plague',2,{flat:3})]},vestnik_chumy:{m:'pass',on:1,spread:1,st:[ST('plague',2,{flat:3,mor:1})]},
 kostyanaya_gruda:{m:'act',eat:[1,.5,.2]},kostyanoy_golem:{m:'act',eat:[3,.4,.15]},kostyanoy_koloss:{m:'act',x:.8,toss:1},kostyanoy_titan:{m:'act',x:.8,st:[ST('slow',1,{move:-1})]},
 // Дух
 ogonyok:{m:'pass',ether:1},prizrak:{m:'hit',st:[ST('frost',1,{move:-1})]},moroznyy_prizrak:{m:'hit',st:[ST('frost',1,{move:-2,ini:-1})]},ledyanoy_prizrak:{m:'pass',chill:[1,0]},dukh_zimy:{m:'pass',chill:[2,.05]},
 plakalshchitsa:{m:'act',st:[ST('weak',2,{out:-.1}),ST('slow',2,{ini:-1})]},banshi:{m:'act',st:[ST('fear',1,{ini:-2,skip:.25})]},vestnitsa_smerti:{m:'act',st:[ST('fear',1,{ini:-2,skip:.25})],first:[ST('mark',2,{mark:1.5})]},
 poltergeyst:{m:'act',x:1,push:1},buynyy_dukh:{m:'act',x:.8,toss:1},neupokoennyy:{m:'act',once:1,st:[ST('ghost',1,{own:1})]},oderzhimyy_dukh:{m:'act',once:1,st:[ST('ghost',2,{own:1})]},
 gnevnyy_dukh:{m:'act',cd:1,x:1.1,windy:.5},dukh_buri:{m:'act',x:.9,windy:.5},
 dukh_khranitel:{m:'pass',guard:[1,.2]},predok:{m:'pass',guard:[2,.2],brave:2},dukh_roda:{m:'act',once:1,raise:1,near:1},velikiy_predok:{m:'act',once:1,raise:2,near:2},
 // Великан
 zhelezny_velikan:{m:'act',flat:100,all:1,windup:1},zhelezny_krushitel:{m:'act',cd:2,flat:100,half:1,all:1,club:1},kostolom:{m:'act',cd:2,flat:70,half:1,all:1,club:1,crack:3},zemlekrushitel:{m:'act',cd:2,flat:85,half:1,all:1,club:1,crack:3},
 zhelezny_titan:{m:'hit',stun:[.25,.1]},stalnoy_titan:{m:'hit',stun:[.35,.15],shove:1},nesokrushimy:{m:'pass',solid:1,iron:.2},
 ogromny_velikan:{m:'act',cd:3,flat:50,low:20},shipasty_gromila:{m:'pass',thorns:.1},gruda_myshts:{m:'act',cd:3,flat:45,low:15,st:[ST('slow',2,{move:-1,iniHalf:1})]},goliaf:{m:'pass',thorns:.2},
 zadira:{m:'act',cd:2,st:[ST('taunt',1,{taunt:1})]},buyan:{m:'act',cd:2,leap:1,st:[ST('taunt',1,{taunt:1})]},vozhak_velikanov:{m:'act',cd:2,leap:2,st:[ST('taunt',1,{taunt:1})]},
 bouler:{m:'hit',fall:.2,all:1},kamnekat:{m:'hit',fall:.2,all:1,tip:.3},lavina:{m:'act',cd:2,x:1,fall:.2,all:1},
 metatel_valunov:{m:'act',flat:55,all:1,rock:1},skalolom:{m:'act',flat:42,all:1,rock:1,block:1},syn_gor:{m:'act',flat:55,all:1,rock:1,block:1,first:[ST('stun',1,{stun:1})]},
 // Колдун
 charodey:{m:'hit',st:[FIRE(1)]},ogneduv:{m:'act',x:.8,all:1,st:[FIRE(2)]},piromant:{m:'act',x:.8,st:[FIRE(1)]},povelitel_plameni:{m:'act',cd:2,x:.9,all:1,st:[FIRE(2)]},
 stuzhnik:{m:'act',st:[ST('frost',2,{move:-2,ini:-2})]},vladyka_stuzhi:{m:'act'},
 vedun:{m:'act',st:[ST('weak',2,{out:-.2})]},chernoknizhnik:{m:'act',x:1,drain:1},proklinatel:{m:'act',st:[ST('curse',3,{out:-.3,def:-3,noheal:1})]},cherny_koldun:{m:'pass',reap:[3,.1,.15,5]},
 shaman:{m:'act',once:1},zaklinatel_dukhov:{m:'act',once:1,spirits:.2},grobokopatel:{m:'act',grave:1,life:3},nekromant:{m:'act',grave:1},povelitel_mertvykh:{m:'act',grave:2},lich:{m:'pass',reborn:[2,.5,1]},
 // Шут
 s_shut_nasmeshnik:{m:'act',st:[ST('taunt',1,{only:1,def:-2})]},s_shut_skomorokh:{m:'pass',dodge:.15,mock:1},s_shut_provokator:{m:'act',st:[ST('taunt',1,{only:1,def:-3})],self:[ST('shield',1,{inn:-.25})]},s_shut_korolevsky_shut:{m:'act',strip:1},
 s_shut_zadira:{m:'pass',counter:.5},s_shut_zuboskal:{m:'pass',dodge:.2,laugh:.3},s_shut_peresmeshnik:{m:'act',once:1,mimic:.7},s_shut_chrevoveshchatel:{m:'act',order:2},
 s_shut_kukolnik:{m:'act',cd:3,st:[ST('puppet',1,{puppet:1})],bad:q=>q.hp>=q.max*.5?'Нужен враг, у которого ОЗ ниже 50%':''},
 s_shut_fokusnik:{m:'act',useMove:1,swap:1},s_shut_illyuzionist:{m:'act',ill:1},s_shut_fantom:{m:'act',ill:2,phantom:.4},s_shut_master_mirazhey:{m:'act',once:1,illAll:2},s_shut_naperstochnik:{m:'act',shuffle:3},
 s_shut_zhonglyor:{m:'hit',x:1},s_shut_zhonglyor_klinkov:{m:'act',x:.6,strike:1},s_shut_shtorm_klinkov:{m:'act',x:.6,strike:1,rays:1,volley:7},s_shut_ogneglotatel:{m:'act',x:.7,cone:2,st:[FIRE(2)]},
 s_shut_feyerverker:{m:'act',x:.8,all:1,st:[FIRE(1),ST('down',1,{blind:.3})]},s_shut_karmannik:{m:'hit',steal:[3,30]},s_shut_plut:{m:'act',strip:2},s_shut_master_vor:{m:'act',strip:2},s_shut_medvezhatnik:{m:'act',strip:3},
 s_shut_shuler:{m:'act',later:1},s_shut_korol_shulerov:{m:'act',once:1,ace:1},s_shut_akrobat:{m:'pass',dodge:.1,jump:1},s_shut_kanatokhodets:{m:'act',x:.6,over:1,dodge:.15,vault:1},
 // Приручённые звери. when — когда удар получается особым: hurt цель ранена, back бьёт сзади, run с разбега
 lovchiy_volk:{m:'hit',st:[ST('slow',1,{move:-2})]},volkodav:{m:'hit',st:[ST('trap',1,{move:-99})]},lyutyy_volk:{m:'hit',wounded:.25,leech:.25},vozhak:{m:'pass',pack:[1,.15]},belyy_vozhak:{m:'act',howl:[ST('howl',2,{out:.15,move:1})]},
 boevoy_kaban:{m:'act',x:1,strike:1,push:1},zhelezny_klyk:{m:'act',x:1,strike:1,push:1,breach:1},boevoy_medved:{m:'act',st:[ST('fear',1,{skip:.35})]},medved_strazh:{m:'pass',warden:.3},medved_shatun:{m:'pass',rage:[.1,5]},boevoy_los:{m:'hit',when:'run',run:2},
 molodoy_drakon:{m:'pass',fly:1},ognennyy_drakon:{m:'act',x:1,cone:3,st:[FIRE(2)]},ledyanoy_drakon:{m:'act',x:.9,st:[ST('frost',1,{move:-2})]},yadovitaya_gidra:{m:'hit',x:1,st:[POISON(2,{pct:.05})]},
 // Убийца
 ub_ten:{m:'pass',sneak:1,prey:1.25},ub_nindzya:{m:'pass',sneak:1,again:1,surprise:1.5,prey:1.4},ub_nochnoy:{m:'hit',when:'back',back:1.3,deep:1,prey:1.7},ub_prizrak:{m:'pass',sneak:1,again:1,surprise:1.5,vanish:2,deep:1,prey:2},ub_lovets:{m:'pass',see:3,prey:1.5},ub_oko:{m:'pass',see:99,bare:.2,deep:1,prey:1.7},
 ub_uskolzayushchiy:{m:'pass',slip:.4,prey:1.3},ub_neulovimyy:{m:'pass',slip:.8,deep:1,prey:1.5},ub_otravitel:{m:'hit',prey:1.25,st:[POISON(2,{atk:.3})]},ub_naemnyy:{m:'hit',when:'hurt',wounded:.2,prey:1.5},ub_assasin:{m:'act',prey:1.7,st:[ST('mark',1,{doom:1.2})]},ub_master_gildii:{m:'act',prey:2,st:[ST('mark',1,{doom:1.2,verdict:1})]},
 ub_alkhimik:{m:'act',prey:1.3,st:[POISON(2,{atk:.3})]},ub_master_yadov:{m:'pass',antidote:[1],prey:1.4},ub_duelyant:{m:'pass',parry:.6,prey:1.2},ub_fekhtovalshchik:{m:'act',x:1.5,strike:1,prey:1.4},ub_master_klinka:{m:'act',x:1.8,strike:1,prey:1.6},ub_tantsuyushchiy:{m:'pass',parry:.8,parryAll:1,prey:1.8},
 // Ловец. max — сколько ловушек за бой, field — сколько стоит сразу, per — сколько за одно действие, big — во сколько раз сильнее по большим, hid — враг не видит
 lov_zverolov:{m:'act',snared:1.15,trap:{max:1,st:[ST('slow',1,{move:-2})]}},lov_kapkanshchik:{m:'act',snared:1.2,trap:{max:2,hid:1,dmg:15,st:[ST('trap',1,{move:-99})]}},lov_brakoner:{m:'act',snared:1.3,trap:{per:2,field:3,hid:1,dmg:15,st:[ST('trap',1,{move:-99})]}},
 lov_setochnik:{m:'act',snared:1.3,trap:{st:[ST('trap',1,{move:-99,dodge:-.3}),ST('slow',2,{move:-2})]}},lov_zhelezny:{m:'act',snared:1.4,trap:{max:1,hid:1,dmg:30,st:[ST('trap',1,{move:-99}),ST('slow',2,{move:-2})]}},lov_titanov:{m:'act',snared:1.5,trap:{max:1,hid:1,dmg:70,big:2,st:[ST('trap',1,{move:-99}),ST('crack',0,{def:-4})]}}};
// Шут: volley — сколько ножей в обычном броске, vault — прыжок рисует страница: на врага и за него
const troupe=e=>base(e).branch.id==='jester2';
const MODE={hit:'каждый удар',pass:'работает всегда',out:'вне боя'};
// чем бьёт: стрелы и колющее слабее по нежити, дробящее сильнее; магия проходит сквозь бесплотность
const ARROWS='bow xbow xbow_heavy xbow_long leaf bigbow poison poison_big viper curse harpoon tusk bonepoison bonebow deadbow light plague'.split(' '),STAB='throwknife rapier trident bigharpoon dagger snake quill bonespear pike knives manyknives'.split(' '),BLADE='bite claws dragonbite hydrabite katana rust boneaxe scythe hook'.split(' '),HEAVY=['kostyanoy_golem','kostyanoy_koloss','kostyanoy_titan'];
const kindOf=e=>{if(base(e).kind)return base(e).kind;const u=base(e),w=(SD.units[u.id]||{}).w;return['sorcerer','spirit'].includes(u.branch.id)||['fire','rocket','throwrocket'].includes(w)?'magic':ARROWS.includes(w)?'arrow':STAB.includes(w)?'stab':BLADE.includes(w)?'blade':'blunt'};

// ---- боец на поле
let gold=300,turns=true,round=1,fallen=[],floats=[],waits=[],blocks=[],show=false,after=null,wantNext=false,newSide=1,lastFoe={},passT=0,passAt=-1e9,roundAt=-1e9;
let traps=[],gases=[];const NEED={'-1':5,0:10,1:30,2:60,3:120};      // ловушки и ядовитые облака на клетках; сколько опыта до следующего тира
const WOOD=[[-2,-2],[-3,-1],[-1,3],[1,3],[0,4]],wood=c=>WOOD.some(w=>same(w,c));
const base=e=>e.unit||DUM,P=e=>e===me?pos:e.c,live=()=>me.dead?[...foes]:[me,...foes],rl=e=>e.unit&&!e.ill?e.unit.ab.map(a=>a.r):[],has=(e,k)=>rl(e).reduce((m,r)=>r[k]!==undefined&&!(m>r[k])?r[k]:m,0),
 sum=(e,k)=>e.st.reduce((s,x)=>s+(x.v&&x.v[k]||0),0),foeOf=(a,b)=>!!a.ally!==!!b.ally,rnd=()=>Math.random();
function mk(unit,c,ally,f=1){const u=unit||DUM;if(unit)u.img.get();return{unit:unit||undefined,c:[...c],ally:ally?1:0,f,uid:UID++,hp:u.hp,max:u.hp,st:[],cd:{},used:{},hit:-1e9,born:-1e9,mv:u.move,act:1}}
const passive=e=>e.ill||!e.unit&&!e.pl;                                    // мишень и иллюзия сами не ходят
// лучшая прибавка от своих рядом: знамёна, командиры, псалмы
const aura=(e,k)=>{let m=0;for(const a of live())if(!foeOf(a,e)&&!a.ill&&(a!==e||k==='def'))for(const r of rl(a))if(r.aura&&r.aura[k]&&dist(P(a),P(e))<=r.aura.r)m=Math.max(m,r.aura[k]);return m};
const mage=e=>base(e).branch.id==='sorcerer'||kindOf(e)==='magic',rngOf=e=>base(e).range+(has(e,'reachup')&&!e.ran?has(e,'reachup'):0)+(base(e).range>1&&live().some(a=>a!==e&&!foeOf(a,e)&&has(a,'scope')&&dist(P(a),P(e))<=has(a,'scope')[0])?1:0);
// сила воды: у Мага приливов и Хозяина океана она есть, пока на поле есть река, болото или разлив. near — на мосту и в двух клетках от воды
const seaOf=e=>{const S=e.unit&&!e.ill&&has(e,'sea'),F=zones.some(z=>z.kind==='flood');if(!S||earth==='meadow'&&!F)return null;const c=P(e),n=S.near>S.out&&(ring(c,2).some(x=>deep(x))||bridge(c)||zones.some(z=>z.kind==='flood'&&z.l.some(x=>dist(x,c)<=2)));return n?{...S,out:S.near,df:S.ndf}:S};
const armorOf=e=>Math.max(0,(has(e,'goldblood')&&e.hp<e.max*has(e,'goldblood')[0]?has(e,'goldblood')[1]:0)+(seaOf(e)||{df:0}).df+base(e).def+aura(e,'def')+(has(e,'phalanx')?Math.min(has(e,'phalanx'),live().filter(a=>a!==e&&!foeOf(a,e)&&dist(P(a),P(e))===1).length):0)+(has(e,'purse')?Math.min(has(e,'purse'),Math.floor(gold/100)):0)+sum(e,'def')+(e.bones||0)),
 atkOf=e=>base(e).atk*(1+(e.atkUp||0))*(1+(seaOf(e)||{out:0}).out)*(base(e).branch.id==='spirit'?1+Math.max(0,...live().filter(a=>!foeOf(a,e)).map(a=>has(a,'spirits')||0)):1)*(isBeast(e)?1+Math.min(HERD,live().filter(a=>!foeOf(a,e)).reduce((s,a)=>s+(has(a,'herd')||0),0)):1),
 iniOf=e=>Math.max(0,base(e).ini+sum(e,'ini')+aura(e,'ini'))*(sum(e,'iniHalf')?.5:1),moveOf=e=>Math.max(0,base(e).move+sum(e,'move')),
 near2=(e,k,foe)=>live().filter(a=>a!==e&&foeOf(a,e)===foe&&has(a,k)&&dist(P(a),P(e))<=has(a,k)[0]);
// невидимку замечают вплотную, а самых скрытных (deep) и вплотную нет: только чутьём (see)
const hidden=(e,by=me)=>(sum(e,'hide')>0||zones.some(z=>z.kind==='smoke'&&!z.demo&&(!z.bad||!!z.ally===!!e.ally)&&dist(P(e),z.c)<=z.r))&&foeOf(e,by)&&!live().some(a=>!foeOf(a,by)&&!a.ill&&dist(P(a),P(e))<=Math.max(has(a,'see')||0,has(e,'deep')?0:1));
// освящённое оружие ранит духов в полную силу: вся Церковь, кроме Послушника, и Паладин
const holy=e=>base(e).branch.id==='church'&&base(e).id!=='ce_poslushnik'||String(base(e).id).startsWith('hero_paladin'),snared=e=>traps.some(z=>z.got===e&&same(z.c,P(e)));
const big=e=>bulk(base(e))>1||HEAVY.includes(base(e).id),isBeast=e=>base(e).branch.id==='beast';
const light=e=>!(isBeast(e)&&bulk(base(e))>1.2)&&base(e).branch.id!=='giant'&&!HEAVY.includes(base(e).id)&&!has(e,'solid');
const inFront=(t,a)=>{const d=P(a)[0]-P(t)[0],f=t===me?face:t.f||1;return!d||Math.sign(d)===f};
// стоит ли клетка за спиной у бойца. Мишень не оборачивается, к ней любой подойдёт сзади
const ahead=(q,c)=>Math.sign(c[0]-P(q)[0])===(q===me?face:q.f||1);
const behind=(t,c)=>!t.unit||c[0]!==P(t)[0]&&Math.sign(c[0]-P(t)[0])!==(t===me?face:t.f||1);
const gain=(e,n)=>{if(e&&!e.dead&&!e.ill&&e.unit)e.xp=(e.xp||0)+n};
// боец, которого бьют, показывает способность, которая сработала сама: парировал, отскочил, закрыл собой
const react=(q,k)=>{const A=q!==me&&rl(q).length&&q.unit.ab.find(A=>A.r[k]!==undefined&&(A.c||!A.d));if(A)q.pose={t:clock,A};const M=q!==me&&q.unit&&troupe(q)&&q.unit.ab.find(A=>A.r[k]!==undefined);if(M)0};

// сколько урона нанесёт a по t: [от, до]
// бумеранг летит петлёй: туда одной стороной, обратно другой. Клетки под ней по порядку: [клетка, когда над ней: 0–1 туда, 1–2 обратно]
const CRIT=[.2,1.5],KICK=[.2],wild=e=>!!base(e).anims.crit&&!troupe(e),loopOf=e=>has(e,'loop')||(base(e).fly&&base(e).fly.t==='back'?.6:0);
function loopCells(p,t){const v=[t[0]-p[0],t[1]-p[1]],at=c=>[c[0]*HW/2,c[1]*HR],B=at(v),L=Math.hypot(...B)||1,w=Math.min(62,Math.max(32,L*.3)),n=[B[1]/L*w,-B[0]/L*w],near=ring([0,0],dist([0,0],v)+1),l=[];
 for(let i=0;i<81;i++){const k=i/40,u=k<1?k:2-k,s=Math.sin(Math.PI*u)*(k<1?1:-1),q=[B[0]*u+n[0]*s,B[1]*u+n[1]*s];let b=null,d=1e9;for(const c of near){const z=at(c),e=Math.hypot(z[0]-q[0],z[1]-q[1]);if(e<d){d=e;b=c}}if(same(b,[0,0])||same(b,v)||d>28)continue;const o=l[l.length-1];if(o&&same(o[0],b)&&k-o[3]<.1){o[3]=k;if(d<o[2]){o[1]=k;o[2]=d}}else l.push([b,k,d,k])}
 return l.map(z=>[[p[0]+z[0][0],p[1]+z[0][1]],z[1]]).filter(z=>inside(z[0]))}
// кто кого закрывает: у защитника один подопечный, справа или слева. Тяжёлый щит держит стрелы над тем, кто прямо за ним, камни великанов и катапульты летят поверх
const beside=(a,b)=>P(a)[1]===P(b)[1]&&Math.abs(P(a)[0]-P(b)[0])===2,wardOf=e=>{if(!live().includes(e.ward))e.ward=live().filter(q=>q!==e&&!foeOf(q,e)&&!q.ill&&beside(q,e)&&(has(e,'body')||base(q).branch.id==='trapper')).sort((a,b)=>a.max+armorOf(a)*5-b.max-armorOf(b)*5)[0]||null;return e.ward};
const bulwark=(a,t)=>{if(HUGE.includes(base(a).branch.id)||base(a).lob||dist(P(a),P(t))<2)return false;const way=e=>{const[x,y]=xyOf(P(e)),[u,w]=xyOf(P(t));return Math.atan2(y-w,x-u)},A=way(a);return live().some(g=>{if(g===t||g===a||foeOf(g,t)||!has(g,'cover')||sum(g,'stun')||dist(P(g),P(t))!==1)return false;const d=Math.abs(A-way(g));return Math.min(d,Math.PI*2-d)<(has(g,'cover')>2?1.12:.62)})};
function calc(a,t,o={}){const k=kindOf(a),far=dist(P(a),P(t))>1,shot=k==='arrow'||base(a).range>1&&k!=='magic';let x=o.x??1,def=armorOf(t)*(1-Math.max(o.pierce||0,has(a,'breaker')||0,(o.strike?has(a,'pierce')||0:0)+sum(a,'pierce')));def=Math.max(0,def);
 x*=Math.max(.1,1+sum(a,'out')+(o.strike?sum(a,'aim')+sum(a,'next'):0)+aura(a,'out')-Math.max(0,...near2(a,'dread',true).map(e=>has(e,'dread')[1])));
 if(has(a,'anger')){const g=has(a,'anger');x*=1+Math.min(g[2],Math.floor((1-a.hp/a.max)/g[0])*g[1])}if(has(a,'bane')&&has(a,'bane').includes(base(t).branch.id))x*=has(a,'baneX');
 if(o.strike){if(has(a,'cav')&&base(t).cav)x*=has(a,'cav');if(has(a,'charge'))x*=1+Math.min(has(a,'charge')[1],(a.ran||0)*has(a,'charge')[0]);if(k==='arrow'&&!far&&!(base(a).anims&&base(a).anims.stab))x*=CLOSE;if(sum(a,'hide')&&base(a).range>1)x*=1.3;if(has(a,'vs')&&(base(t).branch.id==='sorcerer'||base(t).range>1))x*=has(a,'vs');if(has(a,'beast')&&isBeast(t))x*=1+has(a,'beast');
  if(has(a,'wounded')&&t.hp<t.max*.5)x*=1+has(a,'wounded');if(has(a,'back')&&behind(t,P(a)))x*=has(a,'back');if(has(a,'surprise')&&(a.amb||sum(a,'hide')))x*=has(a,'surprise');
  if(has(a,'prey')&&(sum(t,'stun')||sum(t,'daze')))x*=has(a,'prey');if(snared(t))x*=Math.max(1,...live().filter(e=>!foeOf(e,a)).map(e=>has(e,'snared')||1));if(k==='blunt'&&t.st.some(e=>e.i==='frost'))x*=BRITTLE}
 if(isBeast(a)&&near2(a,'pack',false).length)x*=1+near2(a,'pack',false)[0].unit.ab.find(A=>A.r.pack).r.pack[1];if(sum(t,'hide')&&live().some(e=>!foeOf(e,a)&&has(e,'bare')))x*=1.2;
 if(a.unit&&!a.ill){const kin=live().filter(e=>!foeOf(e,a)),D=has(a,'doomed'),V=t.st.find(e=>e.v&&e.v.vs&&e.by===a);if(o.strike&&has(a,'steady')&&!a.ran)x*=1+has(a,'steady');if(a.pay)x*=1+a.pay;if(D&&t.hp<t.max*D[0])x*=D[1];if(V)x*=1+V.v.vs;if(has(a,'coldup')&&t.st.some(e=>e.v&&e.v.move<0))x*=1+has(a,'coldup');if(k==='magic')x*=1+Math.max(0,...kin.map(e=>has(e,'magup')||0));if(base(a).branch.id==='skeleton')x*=1+Math.max(0,...kin.map(e=>e===a?0:has(e,'boneup')||0));
  if((a.pet||has(a,'packup'))&&kin.some(e=>has(e,'packup'))&&t.bitR===round&&t.bitBy!==a.uid)x*=1.1}if(o.inn)x*=1-o.inn;
 if(o.shatter&&stonedG(t)){o={...o,flat:o.shatter};x*=2}let n=((o.flat??atkOf(a))+(o.add||0)+(o.flat!==undefined&&o.low&&base(t).agi<6?o.low:0))*x;if(o.half&&base(t).agi>10)n/=2;n=Math.max(1,n-def);
 if(has(t,'undead'))n*=k==='arrow'||k==='stab'?.7:k==='blunt'?1.3:1;if(has(t,'ether')&&k!=='magic'&&!holy(a))n*=ETHER;if(has(t,'iron')&&k!=='magic')n*=1-has(t,'iron');if(k==='magic')n*=1-aura(t,'mag');
 const past=o.breach||o.hook||has(a,'breaker')||o.strike&&has(a,'vs');if(!past&&has(t,'front')&&inFront(t,a))n*=1-has(t,'front');if(shot){if(has(t,'windy'))n*=1-has(t,'windy');
  if(!past&&bulwark(a,t))n=0}
 n*=Math.max(.1,1+sum(t,'inn')+((seaOf(t)||{}).inn||0));if(has(t,'phantom')&&foes.some(q=>q.ill&&q.by===t.uid))n*=1-has(t,'phantom');if(!o.breach)n*=1-Math.max(0,...near2(t,'guard',false).map(e=>has(e,'guard')[1]));if(a.ill)n=0;
 const pure=o.strike&&!a.ill&&has(a,'gold')?gold*has(a,'gold'):0,lo=n?Math.max(1,Math.round(n*(1-SPREAD))):0,hi=n?Math.max(1,Math.round(n*(1+SPREAD))):0;return[lo+Math.round(pure),hi+Math.round(pure)]}
const float=(q,s,col='#fff')=>{const c=P(q),k=floats.filter(f=>same(f.c,c)&&clock-f.t<350).length;floats.push({c:[...c],s,col,t:clock+k*170,up:bulk(base(q))>1?74:60})},wait=(ms,fn)=>waits.push({t:clock+ms,fn});
const noise=(r,q)=>{if(r&&sound&&ac&&ac.state==='running')play(r,0,(P(q)[0]*HW/2-camX)/500)};
function hurt(t,n,src,why){n=Math.round(n);if(t.dead)return 0;
 // щиты и клятвы веток главных героев: часть урона берут на себя другие
 if(n>0&&why!=='клятва'&&why!=='сделка'){if(t.safeR===round){float(t,'неуязвим','#ffe28a');return 0}const S=t.st.find(e=>e.v&&(e.v.share||e.v.cover)&&e.by&&e.by!==t&&!e.by.dead);if(S){const m=Math.round(n*(S.v.cover?1:S.v.share));n-=m;hurt(S.by,m,src,'клятва')}else{const B=live().find(e=>!foeOf(e,t)&&has(e,'bond')&&dist(P(e),P(t))<=has(e,'bond')[0]);if(B){const r=has(B,'bond'),l=live().filter(e=>!foeOf(e,B)&&!e.ill&&dist(P(e),P(B))<=r[0]);if(l.length>1){n=Math.max(1,Math.round(n*(1-r[1])/l.length));for(const e of l)if(e!==t)hurt(e,n,src,'клятва')}}}
  if(t.soak>0){const m=Math.min(t.soak,n);t.soak-=m;n-=m;float(t,'щит −'+m,'#dfe4ec');if(t.soak<=0)t.st=t.st.filter(e=>!(e.v&&e.v.soak));if(!n)return 0}
  for(const e of live()){const p=has(e,'payback');if(p&&e!==t&&!foeOf(e,t)&&foeOf(e,src||t)&&(e.pay||0)<p[1]-.001){e.pay=(e.pay||0)+p[0];float(e,'+'+Math.round(e.pay*100)+'% к удару','#ffb04a')}}
  if(n>=t.hp&&has(t,'last')&&!t.used.last){t.used.last=1;t.safeR=round;n=t.hp-1;fxp('dome',xyOf(P(t)),{ms:1500,grow:200,d:.2});float(t,'последний рубеж','#ffe28a')}if(src)t.bitBy=src.uid;t.bitR=round;const st=t.st.find(e=>e.i==='stone');if(st&&st.v&&src){st.v={...st.v,inn:0}}}
 if(t.im&&n>=t.hp){t.hp=t.max;t.hit=clock;float(t,'−'+n,'#ff8f7a');float(t,'бессмертная','#ffd866');return n}t.hp-=n;float(t,n?'−'+n+(why?' '+why:''):'0',n?'#ff8f7a':'#cfd8dc');if(t!==me)t.hit=clock;if(t.hp<=0)die(t,src,why);return n}
function heal(e,n){if(e.dead)return;if(e.st.some(s=>s.v&&s.v.ini===-2&&s.by&&has(s.by,'coldup')))n*=.5;const ov=has(e,'overheal');if(ov&&e.hp+n>e.max){const m=Math.min(ov,(e.soak||0)+Math.round(e.hp+n-e.max));if(m>(e.soak||0)){e.soak=m;addSt(e,[ST('shield',0,{soak:1})]);float(e,'щит '+m,'#ff7c78')}}if(sum(e,'noheal')){float(e,'не лечится','#c9a6ff');return}n=Math.min(e.max-e.hp,Math.round(n));if(n>0){e.hp+=n;float(e,'+'+n,'#9be88a')}}
function die(t,src,why){t.hp=0;t.dead=clock;const c=[...P(t)],mor=t.st.find(e=>e.v&&e.v.mor),seen=t.st;t.st=[];t.windup=t.leap=null;
 if(t.ill){foes=foes.filter(q=>q!==t);float(t,'иллюзия','#c9a6ff');wayKey='';return}
 const R=has(t,'reborn');if(R&&(t.used.reborn||0)<(has(t,'twice')?2:1)){t.used.reborn=(t.used.reborn||0)+1;if(has(t,'twice'))t.atkUp=(t.atkUp||0)+.1;t.rise={n:R[0],hp:R[1],need:R[2]}}
 for(const e of live())if(has(e,'reap')&&e!==t&&dist(P(e),c)<=has(e,'reap')[0]&&(e.souls||0)<has(e,'reap')[3]){e.souls=(e.souls||0)+1;e.atkUp=(e.atkUp||0)+has(e,'reap')[1];addSt(e,[ST('soul',0,{up:1})]);heal(e,e.max*has(e,'reap')[2])}
 for(const e of live())if(e!==t&&has(e,'oath')&&!foeOf(e,t)&&(e.ward===t||!e.ward&&P(e)[1]===c[1]&&Math.abs(P(e)[0]-c[0])===2)){e.atkUp=(e.atkUp||0)+has(e,'oath');addSt(e,[ST('rage',0,{up:1})]);float(e,'клятва: +30%','#ffd866')}
 mourn(t,src,seen,c);
 if(src&&src!==t&&foeOf(src,t)){gain(src,3);if(src===me&&(src.chain||0)<(has(src,'killstep')||0)){src.chain=(src.chain||0)+1;src.frenzy=1}if(has(src,'frenzy')&&src===me)src.frenzy=1;if(has(src,'terror')&&why==='казнь')for(const e of live())if(e!==t&&!foeOf(e,t)&&dist(P(e),c)===1)addSt(e,[ST('weak',2,{out:-.2})],src);if(has(src,'vanish')){src.out=0;addSt(src,[ST('hide',0,{hide:1})]);float(src,'растворился','#c9a6ff');if(src===me&&turns){me.mv=has(me,'vanish');me.extra=1}}}
 if(!live().some(e=>e!==t&&!foeOf(e,t)&&!e.ill)&&live().some(e=>foeOf(e,t))){for(const e of live())if(foeOf(e,t))gain(e,1);say('Бой выигран: каждому +1 опыта')}
 if(src&&src!==t&&foeOf(src,t)&&has(src,'loot')){gold+=has(src,'loot');float(src,'+'+has(src,'loot')+' золота','#ffd866')}
 const B=SD.body[(SD.units[base(t).id]||{}).body];if(t!==me){foes=foes.filter(q=>q!==t);t.c=c;fallen.push(t);if(B)B[2].forEach(([f,r])=>wait(f*90,()=>noise(r,t)))}
 if(why==='яд'&&mor&&by.skelet)wait(900,()=>{fallen=fallen.filter(q=>q!==t);spawn(by.skelet,c,mor.v.side,2)});wayKey='';panel()}
// новый боец на поле: на саму клетку или на ближайшую свободную
const free=c=>inside(c)&&!same(c,pos)&&!foeAt(c)&&!iced(c)&&!deep(c),closest=(c,r=3)=>{if(c[0]+c[1]&1)c=[c[0]+1,c[1]];for(let i=0;i<=r;i++){const l=ring(c,i).filter(x=>dist(c,x)===i&&free(x));if(l.length)return l[0]}return null};
function spawn(u,c,ally,life,o){c=closest(c);if(!c)return null;const q=Object.assign(mk(u,c,ally,ally?1:-1),{born:clock,life:life||0,done:1},o);foes.push(q);wayKey='';return q}
function revive(t,part){const c=closest(t===me?pos:t.c);if(!c&&t!==me)return;t.dead=0;t.gone=0;t.started=0;t.rise=null;t.hp=Math.max(1,Math.round(t.max*part));t.hit=-1e9;t.done=1;if(t!==me){fallen=fallen.filter(q=>q!==t);t.c=c;t.born=clock;foes.push(t)}float(t,'встал','#9be88a');wayKey=''}

// ---- эффекты под бойцом
const GOOD=['aim','shield','leaf','soul','howl','hide','rage','cure','ward','drum'],BADFEAR=e=>has(e,'undead')||live().some(a=>!foeOf(a,e)&&has(a,'brave')&&dist(P(a),P(e))<=has(a,'brave'));
function addSt(q,l,from){for(const[i,n,v]of l||[]){if(from&&v){
   if((v.pct||v.flat||v.atk)&&has(q,'undead')||v.skip&&BADFEAR(q)||(v.stun||v.down)&&has(q,'solid')){float(q,'не действует','#cfd8dc');continue}}
  const w=v&&{...v};if(w&&w.keep&&q.unit&&heavy(q)){float(q,'не берёт','#cfd8dc');continue}if(w&&w.soakhp)q.soak=Math.max(q.soak||0,w.soakhp);if(w&&w.pair){delete w.pair;const z=live().find(z=>z!==q&&z!==me&&!foeOf(z,q)&&!z.ill&&dist(P(z),pos)<=3&&!sum(z,'block'));if(z)addSt(z,[[i,n,{...w}]],from)}if(w&&w.mor)w.side=from.ally;if(w&&w.atk&&from)w.flat=Math.max(1,Math.round(atkOf(from)*w.atk));const o=q.st.find(e=>e.i===i);if(o){o.n=Math.max(o.n,n);o.t=clock;o.v={...o.v,...w};if(from)o.by=from}else q.st.push({i,n,t:clock,v:w,by:from,fresh:q===me&&!!from&&from===me})}wayKey=''}
const demoSt=(q,l)=>{for(const[i,n]of l||[])if(!q.st.some(e=>e.i===i))q.st.push({i,n,t:clock,demo:1})};
// отбросить на клетку прочь
function shove(q,from,f,wall){if(has(q,'solid')||q===me||q.unit&&!q.unit.move){float(q,'не сдвинуть','#cfd8dc');return}const a=xyOf(from),b=xyOf(q.c),d=[b[0]-a[0]||f,b[1]-a[1]],L=Object.keys(WAY).map(k=>{const c=add(q.c,k),z=xyOf(c);return{c,w:((z[0]-b[0])*d[0]+(z[1]-b[1])*d[1])/Math.hypot(z[0]-b[0],z[1]-b[1])}}).sort((x,y)=>y.w-x.w).slice(0,3),l=L.find(x=>free(x.c));
 if(!l){if(wall){hurt(q,atkOf(me)*wall,me,'об стену');const o=foeAt(L[0].c);if(o&&foeOf(o,me))hurt(o,atkOf(me)*wall,me,'столкнулись')}return}slide(q,l.c)}
// на клетку встала гора: кто там стоял, отлетает на случайную соседнюю
function bounce(q){if(has(q,'solid')||q===me||q.unit&&!q.unit.move)return;const l=Object.keys(WAY).map(k=>add(q.c,k)).filter(free);if(l.length)slide(q,l[Math.floor(Math.random()*l.length)])}
function slide(q,c){q.do={k:'slide',t:clock,from:q.c};q.c=[...c];q.st=q.st.filter(e=>!(e.v&&e.v.stay));wayKey='';if(traps.length)wait(270,()=>snare(q))}
// ---- ловушки на клетках. Свои видны всегда, спрятанные вражеские — только тем, кто умеет их замечать
const seenTrap=z=>z.got||!z.hid||!!z.ally===!!me.ally||live().some(a=>!!a.ally===!!me.ally&&has(a,'see')&&dist(P(a),z.c)<=has(a,'see')),trapAt=c=>traps.find(z=>!z.got&&same(z.c,c));
const laid=A=>traps.filter(z=>z.by===me&&z.n===A.n&&!z.got&&!z.demo).length;
function lay(c,A,demo){if(!inside(c)||trapAt(c))return;traps.push({c:[...c],kind:A.k.trap,n:A.n,ally:me.ally,by:me,born:clock,demo,...A.r.trap});const q=foes.find(q=>same(q.c,c));if(q&&!demo)snare(q)}
// стена пик: колет каждого, кто подошёл на две клетки
function pikes(){for(const q of[...foes])if(foeOf(q,me)&&!me.dead&&has(q,'zone')&&dist(P(q),pos)===2&&ahead(q,pos)&&!sum(q,'stun')){q.par=q.par||[];if(!q.par.includes('z'+me.uid)){q.par.push('z'+me.uid);reply(q,me,has(q,'brace'),'стена пик')}}return!!me.dead}
function snare(q){if(q.dead||q.tmp||q.ill||has(q,'trample'))return false;const z=trapAt(P(q));if(!z||z.demo||!!z.ally===!!q.ally)return false;z.got=q;z.t=clock;noise('trap',q);
 if(z.dmg)hurt(q,Math.max(1,z.dmg*(z.big&&big(q)?z.big:1)-armorOf(q)),z.by,'ловушка');if(!q.dead){addSt(q,z.st,z.by);if(q===me)for(const e of q.st)if(z.st.some(x=>x[0]===e.i))e.fresh=true}say(base(q).name+(q.dead?' погиб в ловушке':z.kind==='set'?' запутался в сети':' попал в ловушку'));return true}
// враг на верёвке идёт след в след: was — клетка, с которой ушёл хозяин
function haul(was){const q=me.tow;if(!q)return;if(q.dead||!foes.includes(q)||dist(q.c,was)>1||snared(q))me.tow=null;else if(dist(q.c,pos)>1&&free(was)){slide(q,was);wait(300,()=>{if(q.dead||snared(q))me.tow=null})}}
const holds=z=>!z.got||!z.got.dead&&same(P(z.got),z.c)&&(clock-z.t<900||z.got.st.some(e=>['trap','slow'].includes(e.i)));

// ---- удар доходит до цели
const PLAIN={m:'hit',x:1,strike:1};
const reply=(t,a,x,why)=>{const[l,h]=calc(t,a,{x}),k=hurt(a,(l+h)/2,t,why||'ответ врага');if(k)say(base(t).name+' ударил в ответ')};
function hitOn(a,t,o){if(t.dead||t.tmp)return false;const close=!o.area&&base(a).range===1&&dist(P(a),P(t))===1&&!sum(t,'stun');
 if(!o.area&&o.inn===undefined&&kindOf(a)!=='arrow'&&base(a).range<=2&&!(base(a).fly&&dist(P(a),P(t))>1)&&dist(P(a),P(t))<=2){const b=live().find(e=>{const y=has(e,'body');return(y||has(e,'warden'))&&e!==t&&e!==a&&!foeOf(e,t)&&foeOf(e,a)&&!sum(e,'stun')&&beside(e,t)&&wardOf(e)===t&&!(y&&e.bodyR===round&&e.bodyN>=y[2])});if(b){const y=has(b,'body');b.bodyN=(b.bodyR===round?b.bodyN:0)+1;b.bodyR=round;if(!y)react(b,'warden');0;hitOn(a,b,{...o,inn:y?y[1]:has(b,'warden')});return false}}
 if(sum(t,'block')&&!o.breach){t.st=t.st.filter(e=>e.i!=='block');float(t,'щит','#8fd0ff');return false}
 if(close&&has(t,'slip')&&evade(t)&&base(t).agi>base(a).agi){const c=ring(P(t),1).filter(c=>!same(c,P(t))&&free(c)).sort((x,y)=>dist(y,P(a))-dist(x,P(a)))[0];if(c){evaded(t);react(t,'slip');0;slide(t,c);reply(t,a,has(t,'slip'));return false}}
 if(close&&has(t,'parry')&&evade(t)){const k=has(t,'parryAll')?a.uid:0;t.par=t.par||[];if(!t.par.includes(k)){t.par.push(k);evaded(t);react(t,'parry');float(t,'блок','#cfd8dc');reply(t,a,has(t,'parry'));return false}}
 if(!o.area&&!sum(a,'aim')&&rnd()<((has(t,'dodge')||0)+sum(t,'dodge')>0&&evade(t)?Math.min(.5,(has(t,'dodge')||0)+sum(t,'dodge')):0)+sum(a,'blind')+dazzled(a)){evaded(t);float(t,'мимо','#cfd8dc');react(t,has(t,'mock')?'mock':has(t,'laugh')?'laugh':'dodge');if(has(t,'mock'))addSt(a,[ST('weak',2,{out:-.15})],t);if(has(t,'laugh')&&rnd()<has(t,'laugh'))addSt(a,[ST('stun',1,{stun:1})],t);return false}
 if(close&&has(t,'brace')&&base(a).cav&&inFront(t,a)&&a.ran){reply(t,a,has(t,'brace'),'упор пики');if(a.dead)return false}
 const[lo,hi]=calc(a,t,o),V=o.strike&&has(a,'vs')&&(base(t).branch.id==='sorcerer'||base(t).range>1),big_=o.strike&&!o.area&&wild(a)&&rnd()<CRIT[0],n=hurt(t,(lo+rnd()*(hi-lo))*(big_?CRIT[1]:1),a,big_?'крит':V?'×'+has(a,'vs'):''),melee=base(a).range===1&&dist(P(a),P(t))===1;if(o.strike&&a.pay)a.pay=0;if(o.strike&&sum(a,'aim'))a.st=a.st.filter(e=>!(e.v&&e.v.aim));if(o.strike&&sum(a,'next'))a.st=a.st.filter(e=>e.i!=='drum');if(n&&has(a,'leech')&&!o.strike&&!o.area&&base(a).folk)heal(a,n*has(a,'leech'));if(n&&o.strike&&has(a,'bladeheal')){const z=live().filter(e=>!foeOf(e,a)&&e.hp<e.max&&dist(P(e),P(a))<=has(a,'bladeheal')[0]).sort((p,q)=>p.hp/p.max-q.hp/q.max)[0];if(z)heal(z,n*has(a,'bladeheal')[1])}if(melee&&n&&sum(t,'thorns'))hurt(a,Math.max(1,n*sum(t,'thorns')),t,'щитом');if(n&&has(t,'thorns')&&base(t).id.startsWith('hero_'))fxp('shards_bone',mid_(t),{k:.7});
 if(n&&!t.dead&&has(t,'rage')&&(t.fury||0)<has(t,'rage')[1]){t.fury=(t.fury||0)+1;t.atkUp=(t.atkUp||0)+has(t,'rage')[0];addSt(t,[ST('rage',0,{up:1})]);float(t,'+'+Math.round(t.fury*has(t,'rage')[0]*100)+'% урона','#ffb04a');react(t,'rage')}
 if(n&&o.strike)zapNext(a,t);if(melee&&n&&has(t,'goldblood')&&t.hp<t.max*has(t,'goldblood')[0]&&!a.dead)hurt(a,has(t,'goldblood')[2],t,'кровь из золота');if(melee&&has(t,'thorns')&&n){react(t,'thorns');const k=hurt(a,Math.max(1,n*has(t,'thorns')),t,'шипы врага');if(k)say(`${base(a).name} укололся о шипы: ${base(t).name} вернул ${Math.round(has(t,'thorns')*100)}% урона`)}if(melee&&o.strike&&!t.dead&&has(t,'counter')&&!sum(t,'stun')&&!a.dead){react(t,'counter');reply(t,a,has(t,'counter'))}
 return{n}}
// всё, что срабатывает при каждом ударе оружием
function onHit(q,n,X,dmg=0){for(const r of rl(me)){if(r.holy&&dmg)for(const e of live())if(e!==me&&!foeOf(e,me)&&dist(P(e),pos)===1)heal(e,dmg*r.holy);if(q.dead)continue;if((r.m==='hit'||r.on)&&r.st)addSt(q,r.st,me);
  if(r.stun&&r.m!=='act'&&rnd()<(base(q).agi>10?r.stun[1]:r.stun[0]))addSt(q,[ST('stun',1,{stun:1})],me);if(r.shove)for(let i=0;i<r.shove;i++)i?wait(i*230,()=>{if(!q.dead)shove(q,pos,X)}):shove(q,pos,X);if(r.ram&&me.line>=r.ram)shove(q,pos,X);if(r.unhorse&&base(q).cav)addSt(q,[ST('down',1,{stun:1})],me);if(r.execute&&q.hp<q.max*r.execute&&!(r.spare&&base(q).branch&&['boss','hero'].includes(base(q).branch.id))){hurt(q,q.hp,me,'казнь');continue}if(r.run&&me.ran)for(let i=0;i<r.run;i++)wait(i*230,()=>{if(!q.dead)shove(q,pos,X)});if(r.tip&&n===0&&rnd()<r.tip){q.do={k:'down',t:clock,f:X};addSt(q,[ST('stun',1,{stun:1})],me)}
  if(r.steal&&(me.stolen||0)<r.steal[1]){me.stolen=(me.stolen||0)+r.steal[0];gold+=r.steal[0];float(me,'+'+r.steal[0]+' золота','#ffd866')}
  if(r.spread)for(const z of foes)if(z!==q&&!foeOf(z,q)&&dist(z.c,q.c)===1)addSt(z,q.st.filter(e=>e.v&&(e.v.pct||e.v.flat)).map(e=>[e.i,e.n,e.v]),me)}
 if(n)return;if(has(me,'behind')){const c=dist(pos,q.c)===1?[2*q.c[0]-pos[0],2*q.c[1]-pos[1]]:[q.c[0]+(q.c[0]-pos[0])/2,q.c[1]+(q.c[1]-pos[1])/2],z=foeAt(c);if(z&&enemy(z))hitOn(me,z,{x:has(me,'behind'),strike:1,area:1})}
 const got=[q];let from=q;for(const x of has(me,'rico')||[]){const z=foes.find(z=>enemy(z)&&!got.includes(z)&&!z.gone&&dist(z.c,from.c)===1);if(!z)break;got.push(z);from=z;wait(got.length*110-110,()=>{if(!z.dead){hitOn(me,z,{x,strike:1,area:1});if(rl(me).some(r=>r.stun)&&rnd()<.15&&!z.dead)addSt(z,[ST('stun',1,{stun:1})],me)}})}}
function land(q,s,n,use){const K=ab.k,R=use?ab.r:PLAIN,X=Math.sign((q.c||pos)[0]-pos[0])||s.f;if(q.tmp){q.hit=clock;return}
 if(use&&special(R,q,s,n))return;const deals=R.m==='hit'||R.x||R.flat,o={x:R.xs?R.xs[Math.min(n,R.xs.length-1)]:R.fall?Math.max(.2,(R.x||1)-R.fall*(s.ord?s.ord[n]:n)):R.x||1,flat:R.flat,low:R.low,half:R.half,pierce:R.pierce,shatter:R.shatter,strike:R.m==='hit'||R.strike,add:R.spend?me.spent||0:0,breach:R.breach,area:!!(R.flat||use&&!K.most&&(K.area||K.aim==='around')),hook:R.hook};
 if(cur.folk&&o.strike&&(!use||R.m==='hit'))for(const r of rl(me))if(r.m==='hit'){for(const k of['pierce','breach','hook'])if(r[k])o[k]=r[k];if(r.x)o.x=Math.max(o.x,r.x)}
 if(s.mul)o.x*=s.mul;
 if(loopOf(me)&&!n&&o.strike&&(!use||K.aim==='shot'&&!K.area&&!K.line)){const g=me.grip||1,part=loopOf(me);o.x*=g;me.grip=1;let i=0,back=0;for(const[c,k]of loopCells(pos,q.c)){const z=foeAt(c);if(!z||!enemy(z)||z===q)continue;if(k>1)back=1;wait(90*++i,()=>{if(!z.dead)hitOn(me,z,{x:part*g,strike:1,area:1})})}if(!back&&has(me,'catch')){me.grip=1+has(me,'catch');wait(500,()=>float(me,'поймал: +20%','#ffd866'))}}
 let ok=!deals;if(deals){const times=use&&K.n>1&&n===0?1+Math.max(0,K.n-s.foes.length):1;for(let i=0;i<times;i++){const h=hitOn(me,q,o);if(h){ok=true;if(o.strike)onHit(q,n,X,h.n);if(R.drain)heal(me,h.n);if(o.strike&&has(me,'leech'))heal(me,h.n*has(me,'leech'))}}}
 if((R.breach||o_breach(R))&&ok)q.st=q.st.filter(e=>e.i!=='shield'&&e.i!=='block');if(use&&n===s.foes.length-1)after_(R,s);if(q.dead||!ok)return;if(use&&R.each){q.used=q.used||{};q.used[ab.n]=1}
 if(use&&R.stun&&R.m==='act'&&!n&&rnd()<R.stun[0])addSt(q,[ST('stun',1,{stun:1})],me);if(use&&R.strip&&R.x)strip(q,R.strip);
 if(use&&R.pull&&dist(pos,q.c)>1&&!has(q,'solid')){const bait=c=>{const z=trapAt(c);return z&&!!z.ally===!!me.ally?0:1},c=ring(pos,1).filter(c=>!same(c,pos)&&free(c)).sort((a,b)=>bait(a)-bait(b)||dist(a,q.c)-dist(b,q.c))[0];if(c){slide(q,c);if(lassos())q.do.ms=440;if(R.tow){me.tow=q;me.mv=moveOf(me);me.extra=1;say('Враг на верёвке: ведите его за собой')}}}if(use&&R.m!=='hit')addSt(q,R.st,me);if(use&&R.first&&q===s.foe)addSt(q,R.first,me);if(R.push&&!(s.mul&&n<s.foes.length/2)||R.toss&&light(q))for(let i=0;i<(R.push||1);i++)i?wait(i*230,()=>{if(!q.dead)shove(q,pos,X)}):shove(q,cur.folk&&K.area?s.foe.c:pos,X,R.wall);
 if(use&&R.club&&has(me,'crack')){addSt(q,[ST('crack',2,{def:-has(me,'crack')})],me);q.st=q.st.filter(e=>e.i!=='shield')}
 }
const o_breach=R=>cur.folk&&(R.m==='hit'||R===PLAIN)&&rl(me).some(r=>r.m==='hit'&&r.breach);
const strip=(q,n)=>{const l=q.st.filter(e=>GOOD.includes(e.i)).slice(0,n);q.st=q.st.filter(e=>!l.includes(e));float(q,l.length?'без усилений':'усилений нет','#ffd866')};
// после последнего удара: конь проносится дальше, арканщик действует ещё раз
function after_(R,s){if(R.more)me.act=1;if(R.trample){const e=s.foes[s.foes.length-1].c,d=Math.max(1,dist(pos,s.foe.c)),c=closest([e[0]+Math.round((s.foe.c[0]-pos[0])/d),e[1]+Math.round((s.foe.c[1]-pos[1])/d)],2);if(c){pos=c;wayKey=''}}}
// способности, которые делают что-то особенное с целью
function special(R,q,s,n){
 if(R.tame){q.ally=me.ally;q.st=[];q.done=1;0;wayKey='';return 1}
 if(R.heal){if(q.dead){me.used.miracle=1;revive(q,R.heal)}else{heal(q,q.max*R.heal);if(R.clean)q.st=q.st.filter(e=>!(e.v&&(e.v.pct||e.v.flat||R.clean&&e.v.burn&&HUGE.includes(base(me).branch.id))));addSt(q,[ST('heart',1)])}return 1}
 if(R.leave){gold-=R.cost;q.do={k:'leave',t:clock,f:Math.sign(q.c[0]-pos[0])||s.f};q.gone=1;wait(1150,()=>{foes=foes.filter(x=>x!==q);wayKey='';panel()});return 1}
 if(R.turn){gold-=R.cost;q.ally=me.ally;q.st=[];addSt(q,[ST('puppet',0,{})]);0;return 1}
 if(R.grave){const l=[q,...fallen.filter(x=>x!==q&&dist(x.c,pos)<=ab.k.r)].slice(0,R.grave);for(const x of l)wait(650,()=>{fallen=fallen.filter(y=>y!==x);spawn(by.skelet||null,x.c,me.ally,R.life,{by:me.uid})});return 1}
 if(R.raise){const l=[q,...fallen.filter(x=>x!==q&&!foeOf(x,me)&&dist(x.c,pos)<=R.near)].slice(0,R.raise);l.forEach(x=>revive(x,.3));return 1}
 if(R.swap){const c=q.c;q.c=[...pos];pos=[...c];q.born=clock;wayKey='';snare(q);snare(me);return 1}
 if(R.strip&&!R.x){const l=q.st.filter(e=>GOOD.includes(e.i)&&(R.strip!==3||e.i==='shield'));q.st=q.st.filter(e=>!l.includes(e));float(q,l.length?'без усилений':'усилений нет','#ffd866');if(R.strip===2)for(const e of l.slice(0,1))me.st.push({...e,t:clock,fresh:true});return 1}
 if(R.later){const a=me.qi||0;me.qi=99;q.qi=-99;float(q,'ходит последним','#ffd866');return 1}
 if(R.ace){stealCard(q);q.done=1;me.again=1;float(q,'теряет ход','#ffd866');return 1}
 if(R.order){pickCell={l:ring(q.c,R.order).filter(c=>free(c)),fn:c=>slide(q,c)};say('Куда шагнёт враг? Нажмите на жёлтую клетку');return 1}
 if(R.mimic){const L=lastFoe[me.ally?0:1];if(!L)return 1;const T=foes.filter(x=>foeOf(x,me)&&(x===q||(L.k.area&&dist(x.c,q.c)<=L.k.area)||(L.k.aim==='around'&&dist(x.c,pos)<=L.k.r)));for(const x of T){if(L.r.x||L.r.flat)hitOn(me,x,{x:(L.r.flat?1:L.r.x)*R.mimic,flat:L.r.flat,area:1});if(!x.dead)addSt(x,L.r.st,me)}0;return 1}
 if(R.over){const c=[2*q.c[0]-pos[0],2*q.c[1]-pos[1]];if(hitOn(me,q,{x:R.x,strike:1}))onHit(q,0,1);if(!R.vault&&s.over){pos=c;wayKey=''}return 1}
 return 0}
let pickCell=null;
// способности на себя
function selfDo(A){const R=A.r;if(R.wide!==undefined){for(const e of live())if(!foeOf(e,me)&&dist(P(e),pos)<=R.wide&&(e!==me||R.me)){addSt(e,R.st,me);if(R.cleanse){e.st=e.st.filter(s=>!(s.v&&(s.v.skip||s.v.stun||s.v.move<0)));float(e,'очищен','#9be88a')}if(R.heal){heal(e,e.max*R.heal);if(R.clean)e.st=e.st.filter(s=>!(s.v&&(s.v.pct||s.v.flat||s.v.burn)))}}if(R.dread2)for(const e of foes)if(enemy(e)&&['skeleton','spirit'].includes(base(e).branch.id)&&dist(e.c,pos)<=R.dread2)addSt(e,[ST('stun',1,{stun:1})],me)}addSt(me,R.self,me);if(R.howl)for(const e of live())if(!foeOf(e,me)&&isBeast(e))addSt(e,R.howl,me);
 if(R.eat){const l=foes.filter(q=>!foeOf(q,me)&&q.unit&&q.unit.id==='skelet'&&dist(q.c,pos)===1).slice(0,R.eat[0]-(me.eaten||0));for(const q of l){foes=foes.filter(x=>x!==q);me.eaten=(me.eaten||0)+1;const h=Math.round(base(me).hp*R.eat[1]);me.max+=h;me.hp+=h;me.atkUp=(me.atkUp||0)+R.eat[2];float(me,'+'+h+' ОЗ','#9be88a')}wayKey=''}
 if(R.ill){foes=foes.filter(q=>!(q.ill&&q.by===me.uid));for(let i=0;i<R.ill;i++)spawn(cur,pos,me.ally,0,{ill:1,hp:1,max:1,by:me.uid,f:face})}
 if(R.illAll)for(const e of live().filter(e=>!foeOf(e,me)&&!e.ill))spawn(e.unit,P(e),me.ally,R.illAll,{ill:1,hp:1,max:1,by:e.uid,f:e===me?face:e.f});
 if(R.shuffle){const l=foes.filter(q=>!foeOf(q,me)&&dist(q.c,pos)<=3).slice(0,R.shuffle),c=l.map(q=>q.c);l.forEach((q,i)=>{q.do={k:'slide',t:clock,from:q.c};q.c=c[(i+1)%c.length]});foes.forEach(q=>q.st=q.st.filter(e=>!(e.v&&e.v.only)));wayKey=''}
 panel()}
// почему способность сейчас не применить; '' — можно
function blocked(A,q){const R=A.r;if(me.dead)return'Боец погиб';if(sum(me,'mute'))return'Немота: не может применять способности';if(R.pw==='hay'&&hayWhy())return hayWhy();if(turns){if(R.useMove?me.mv<=0||me.act<=0:me.act<=0)return'Этот боец уже сходил';if(me.cd[A.n])return'Перезарядка: ещё '+me.cd[A.n]+(me.cd[A.n]===1?' ход':' хода');if(R.once&&me.used[A.n])return'Раз за бой: уже применил'}
 if(turns&&R.strike&&me.cd.shot)return'Оружие перезаряжается';if(R.cost&&gold<R.cost)return'Нужно '+R.cost+' золота';if(R.eat){if((me.eaten||0)>=R.eat[0])return'Больше не поглотит';if(!foes.some(x=>!foeOf(x,me)&&x.unit&&x.unit.id==='skelet'&&dist(x.c,pos)===1))return'Рядом нет своего Скелета. Перетащите его правой кнопкой'}
 if(R.trap){const T=R.trap;if(turns&&T.max&&(me.used[A.n]||0)>=T.max)return T.max===1?'Раз за бой: уже поставил':'За бой только '+T.max+', все поставлены';if(T.field&&laid(A)>=T.field)return'На поле уже '+T.field}
 if(R.mimic&&!lastFoe[me.ally?0:1])return'Враг ещё не применял умений';if(R.shuffle&&foes.filter(x=>!foeOf(x,me)&&dist(x.c,pos)<=3).length<2)return'Рядом нужно двое своих';
 if(q&&q!==me){const t=me.st.find(e=>e.v&&e.v.only&&e.by&&!e.by.dead);if(t&&!A.k.ally&&foeOf(q,me)&&q!==t.by)return'Его дразнит '+base(t.by).name+': бить можно только его';if(R.bad)return R.bad(q);if(R.mage&&!mage(q))return'Действует только на магов';if(R.each&&q.used&&q.used[A.n])return'Этому уже помог';
  if(R.tame){if(!isBeast(q)||q.hp>=q.max*R.tame[1])return'Нужен зверь, у которого ОЗ ниже '+R.tame[1]*100+'%';const S=['small','big','monster'],s=/drakon|gidra/.test(base(q).id)?2:bulk(base(q))>1.2?1:0;if(s>S.indexOf(R.tame[0]))return'Такого зверя ему не приручить'}}return''}
// кого можно выбрать целью
const pool=A=>A.r.grave?fallen.filter(q=>q.unit||1):A.r.raise?fallen.filter(q=>!foeOf(q,me)):A.r.pw==='encore'?foes.filter(q=>friend(q)&&!q.gone&&!q.dead&&(q.done||!turns)):foes.filter(q=>!q.gone&&mine(q,A)&&!hidden(q)&&!(A.r.swap&&q===me)&&!(A.r.heal&&q.hp>=q.max)).concat(A.r.miracle&&!me.used.miracle?fallen.filter(q=>!foeOf(q,me)):[]);

// ---- ходы
// увернулся раз за круг (Танцующий клинок два), дальше удары проходят. Без ходов чередует: увернулся, пропустил
const evade=t=>{const ok=(t.evR===round?t.ev||0:0)<(has(t,'parryAll')?2:1);if(!ok&&!turns)t.ev=0;return ok},evaded=t=>{t.ev=(t.evR===round?t.ev||0:0)+1;t.evR=round};
const order=()=>live().filter(e=>!e.done).sort((a,b)=>(b.qi||0)-(a.qi||0)||iniOf(b)-iniOf(a)||a.uid-b.uid);
// что случается с бойцом в начале его хода. true — ход пропал или боец погиб
function upkeep(e){e.started=1;e.act=1;e.ran=0;e.fought=0;e.mv=moveOf(e);if(e.cd.shot)float(e,'перезаряжает','#cfd8dc');
 for(const a of near2(e,'chill',true)){e.mv=Math.max(0,e.mv-1);const p=has(a,'chill')[1];float(e,'−1 ход','#8fd0ff');if(p)hurt(e,e.max*p,a,'холод')}
 if(auras(e))return true;
 if(fires.some(f=>same(f.c,P(e))))addSt(e,[FIRE(1)],{ally:!e.ally});
 const rg=aura(e,'regen')+sum(e,'regen');if(rg&&e.hp<e.max)heal(e,e.max*rg);const W_=seaOf(e);if(W_&&W_.regen&&e.hp<e.max){heal(e,e.max*W_.regen);fxp('mag_spray',mid_(e))}const G=gases.find(g=>same(g.c,P(e))&&!!g.ally!==!!e.ally);if(G)addSt(e,G.st,G.by);const safe=near2(e,'antidote',false).length,weak=live().some(a=>!foeOf(a,e)&&has(a,'antidote'));
 for(const s of[...e.st])if(s.v&&!e.dead){if(s.v.bell){e.st=e.st.filter(x=>x!==s);sun_(at_(e),760,300);sing('bell_dark*.8+dark_magic*.5');for(const q of live())if(q!==e&&!q.dead&&!foeOf(q,e)&&dist(P(q),P(e))===1)hurt(q,s.v.crowd,s.by,'час настал');hurt(e,s.v.bell,s.by,'час настал');continue}if(s.v.doom){e.st=e.st.filter(x=>x!==s);hurt(e,atkOf(s.by)*s.v.doom,s.by,'метка');if(e.dead&&s.v.verdict&&!s.by.dead){Object.assign(s.by,{done:0,started:0,qi:50});addSt(s.by,[ST('hide',0,{hide:1})]);float(s.by,'приговор: ходит ещё раз','#ffd866')}continue}
  if(s.v.pct||s.v.flat){if(safe)float(e,'яд не берёт','#9be88a');else hurt(e,(s.v.flat||e.max*s.v.pct)*(weak?.5:1),s.by,'яд')}if(s.v.burn&&!e.dead)hurt(e,e.max*BURN*(e.st.some(z=>z.v&&(z.v.pct||z.v.flat))?BLAZE:1),s.by,'огонь')}
 if(e.dead)return true;const f=e.st.find(s=>s.v&&s.v.skip);if(sum(e,'stun')||f&&rnd()<f.v.skip){float(e,f&&!sum(e,'stun')?'боится':'пропускает ход','#ffd866');for(const s of e.st)if(s.v&&s.v.stun){s.v={daze:1};s.n=1;s.fresh=true}      // очнулся, но до конца своего следующего хода ещё шатается: убийцы успевают добить
  e.mv=e.act=0;return true}
 return false}
function finishTurn(e){if(e.done)return;e.done=1;e.started=0;if(turns)e.act=e.mv=0;e.qi=0;e.extra=e.amb=0;if(has(e,'again')&&!e.fought&&!e.dead){e.out=0;if(!sum(e,'hide'))addSt(e,[ST('hide',0,{hide:1})])}e.fought=0;if(e.flip){e.ally=e.ally?0:1;e.flip=0}
 for(const s of[...e.st]){if(s.fresh){s.fresh=false;continue}if(s.n&&--s.n<=0){e.st=e.st.filter(x=>x!==s);if(s.v&&s.v.mark&&s.by&&!e.dead)hurt(e,atkOf(s.by)*s.v.mark,s.by,'метка')}}
 for(const k in e.cd)if((e.cd[k]-=k!=='shot'&&(seaOf(e)||{}).fast?2:1)<=0)delete e.cd[k];for(const a of live())if(a.leap)a.leap.who=a.leap.who.filter(u=>u!==e.uid);
 if(e.life&&--e.life<=0&&!e.dead){if(e===me){e.hp=0;e.dead=clock}else{foes=foes.filter(q=>q!==e);0}}wayKey=''}
function newRound(){round++;zones=zones.filter(z=>z.demo||--z.n>0);HIST.push(live().map(e=>({e,c:[...P(e)],hp:e.hp,st:e.st.map(s=>({...s}))})));if(HIST.length>4)HIST.shift();fires=fires.filter(e=>--e.n>0);walls=walls.filter(e=>--e.n>0);blocks=blocks.filter(e=>--e.n>0);gases=gases.filter(e=>e.demo||--e.n>0);for(const e of live()){e.done=0;e.par=[]}
 for(const t of[...fallen,...(me.dead?[me]:[])])if(t.rise&&--t.rise.n<=0){if(!t.rise.need||live().some(q=>q.by===t.uid&&!foeOf(q,t)&&q.unit&&q.unit.id==='skelet')){revive(t,t.rise.hp);t.risen=clock;const S=SD.units[base(t).id];if(S)S.skill.forEach(([f,r])=>wait(f*110,()=>noise(r,t)))}else{t.rise=null;float(t,'не встал: нет его Скелета','#cfd8dc')}}
 float({c:pos,unit:null},'Круг '+round,'#ffd866');wayKey=''}
// сходил — ход сам переходит к следующему. Боец, которому ещё есть что делать, ждёт решения игрока
const spent=()=>me.act<=0&&!(me.extra&&me.mv>0)||me.mv<=0&&!foes.some(q=>enemy(q)&&!hidden(q)&&reach(q.c))&&!cur.ab.some(A=>A.r.m==='act'&&!blocked(A)&&(A.k.aim==='self'||A.k.trap||pool(A).some(q=>!blocked(A,q)&&spot(q.c,A))));
function passOn(){if(!turns||job||after||waits.length||pickCell||putting||carry||me.dead||me.done||!spent()){passT=0;return}
 if(!passT){passT=clock+350;return}if(clock<passT)return;passT=0;passAt=performance.now();finishTurn(me);advance()}
// Enter с клавиатуры и кнопка. Если круг только что сменился сам, нажатие не должно съесть и следующий
function pressEnd(){if(performance.now()-roundAt<500)return;nextTurn()}
// Enter: сразу новый круг. Кто не успел сходить, пропускает ход, но яд и огонь на нём срабатывают
function nextTurn(){if(job||after||waits.length){wantNext=true;return}me.tow=null;wantNext=false;passT=0;auto=null;pickCell=null;tmp=[];show=false;
 if(!turns){for(const e of live()){e.done=0;upkeep(e);if(!e.dead)finishTurn(e);e.done=0;e.act=1;e.mv=moveOf(e)}newRound();if(me.dead)fell();panel();return}
 for(const e of live())if(!e.done&&!e.dead){if(!e.started)upkeep(e);if(!e.dead)finishTurn(e)}
 newRound();say('Круг '+round);advance()}
// щелчок по самому себе: боец пропускает остаток хода
function skipTurn(){if(!turns||job||after||waits.length||me.dead)return;pickCell=null;tmp=[];passT=0;finishTurn(me);advance()}
function advance(){for(let guard=0;guard<400;guard++){
  const L=live().find(e=>e.leap&&!e.leap.who.some(u=>live().some(q=>q.uid===u)));if(L){leapNow(L);return}
  const l=order();if(!l.length){if(!live().some(e=>!passive(e))&&!(live().length&&[me,...fallen].some(t=>t.dead&&t.rise))){say('Бойцов не осталось. Нажмите «Всё на место» или «Вылечить всех»');panel();return}newRound();roundAt=performance.now();say('Все сходили. Круг '+round);continue}
  const e=l[0];if(passive(e)&&!e.st.some(s=>s.v&&(s.v.taunt||s.v.only||s.v.own)&&!sum(e,'stun'))){upkeep(e);if(!e.dead)finishTurn(e);continue}
  startTurn(e);return}}
function startTurn(e){if(e!==me)control(e);if(e.started){settle();panel();return}const lost=upkeep(e);settle();if(e.dead){fell();return}
 if(lost){say(base(e).name+' пропускает ход');wait(800,()=>{if(me===e&&!job){finishTurn(e);advance()}});panel();return}
 if(e.windup){const w=e.windup;e.windup=null;ab=w.A;const f=foeAt(w.c)||Object.assign(mk(null,w.c,!e.ally),{tmp:1}),q=[];q.push(cast(q,pos,face,f));begin(q,null,'');panel();return}
 const D=near2(e,'dread',true).map(a=>has(a,'dread')).find(d=>(base(e).tier??9)<=d[2]);if(D&&!BADFEAR(e)&&e.unit&&rnd()<D[3]){say(base(e).name+' в страхе бежит');const from=near2(e,'dread',true)[0],l=Object.values(route()).filter(o=>o.n&&!o.busy).sort((a,b)=>dist(b.c,P(from))-dist(a.c,P(from)));e.act=0;after=()=>{finishTurn(me);advance()};if(l.length)go(l[0].c);else{const f=after;after=null;f()}panel();return}
 if(sum(e,'wild')&&!sum(e,'stun')){foes.forEach(q=>q.lot=rnd());const q=foes.filter(q=>!q.gone&&!q.dead&&!hidden(q,e)).sort((a,b)=>dist(pos,a.c)-dist(pos,b.c)||a.lot-b.lot)[0];if(q&&friend(q)){e.flip=1;e.ally=e.ally?0:1;wayKey=''}say(q?'Демон не разбирает своих: '+base(e).name+' идёт на ближайшего':'Демон один на поле');force(q);return}
 const own=e.st.find(s=>s.v&&s.v.own),pup=e.st.find(s=>s.v&&s.v.puppet),tn=e.st.find(s=>s.v&&(s.v.taunt||s.v.only&&passive(e))&&s.by&&!s.by.dead);
 if(own||pup){e.flip=1;e.ally=e.ally?0:1;wayKey=''}
 if(own){say(base(e).name+' одержим и бьёт своих');force(foes.filter(q=>foeOf(q,e)&&!q.gone).sort((a,b)=>dist(pos,a.c)-dist(pos,b.c))[0]);return}
 if(tn&&foeOf(tn.by,e)){say(base(e).name+' бьёт того, кто его дразнит');force(tn.by);return}
 panel()}
// ход без игрока: дойти и ударить
function force(q){after=()=>{finishTurn(me);advance()};const stop=()=>{const f=after;after=null;wait(400,()=>f&&f())};if(!q){stop();return}
 if(can(q)){go(q.c);if(!job)stop();panel();return}me.act=0;const l=Object.values(route()).filter(o=>o.n&&!o.busy).sort((a,b)=>dist(a.c,q.c)-dist(b.c,q.c)||a.n-b.n);if(l.length&&dist(l[0].c,q.c)<dist(pos,q.c))go(l[0].c);else stop();panel()}
const can=q=>cur.range>1?dist(pos,q.c)<=rngOf(me)&&!me.cd.shot:Object.values(route()).some(o=>!o.busy&&dist(o.c,q.c)===1);
// Злой прыжок: враги отбили свои удары, теперь прыжок
function leapNow(e){const r=e.leap.r;e.leap=null;const back=me;if(e!==me)control(e);const A=cur.ab.find(a=>a.r.leap);ab={...A,r:{m:'act',flat:40,low:15},k:{...A.k,r,st:[],area:0}};const q=[],l=foes.filter(x=>foeOf(x,me)&&dist(x.c,pos)<=r),f=l[0]||Object.assign(mk(null,[pos[0]+2*face,pos[1]],!me.ally),{tmp:1});q.push(cast(q,pos,face,f));
 after=()=>{me.done=1;advance()};const d=me.done;begin(q,null,'',true);say(cur.name+' прыгает')}
// боец под управлением погиб: показать гибель и передать ход
function fell(){me.gone=1;after=()=>{me.done=1;if(turns)advance();else{const q=foes.find(x=>!passive(x));if(q)control(q)}panel()};job=null;begin([{a:cur.anims.death?'death':'hurt',f:face}],null,'',true)}
// засада: стрелок в кустах невидим, пока не выстрелит
function settle(){packs();for(const e of live()){if(has(e,'feast')&&!e.fed){e.fed=1;for(const a of live())if(!foeOf(a,e)){a.hp+=Math.round(a.max*has(e,'feast'));float(a,'+'+Math.round(a.max*has(e,'feast'))+' ОЗ','#9be88a')}}if(has(e,'sneak')&&!e.out&&!sum(e,'hide'))addSt(e,[ST('hide',0,{hide:1})]);const w=wood(P(e));if(!w){e.seen=0;if(sum(e,'hide'))e.st=e.st.filter(s=>s.i!=='leaf')}else if(e.seen){if(sum(e,'hide'))e.st=e.st.filter(s=>s.i!=='leaf')}else if(!sum(e,'hide')&&base(e).range>1&&(has(e,'ambush')||live().some(a=>!foeOf(a,e)&&has(a,'ambushAll'))))addSt(e,[ST('leaf',0,{hide:1})])}}
// движение закончилось
// Викинг, добив врага, сразу бьёт ещё одного, Берсерк ещё двоих. С места не сходит
function rampage(){me.frenzy=0;const f=foes.filter(q=>enemy(q)&&!q.dead&&!q.gone&&!hidden(q)&&dist(pos,q.c)<=rngOf(me)).sort((a,b)=>a.hp-b.hp)[0];if(!f)return false;const q=[];ab=NOAB;strike(q,pos,Math.sign(f.c[0]-pos[0])||face,f);0;begin(q,null,'',true);return true}
function settled(j){settle();if(me.dead&&!me.gone){after=null;fell();return true}if(me.frenzy&&rampage())return true;me.chain=0;if(after){const f=after;after=null;f();return true}
 if(me.again){me.again=0;me.act=1;me.mv=moveOf(me);say('Ещё один ход: '+cur.name)}
 if(wantNext){nextTurn();return true}panel();return false}
// сколько стоит движение
function pay(q,A,free){const acts=q.some(s=>s.a.startsWith('attack')||s.a==='skill'||s.pay),steps=q.filter(s=>s.a==='walk'&&!s.dash).length;me.undo={act:me.act,cd:{...me.cd},used:{...me.used},gold,xp:me.xp};me.ran=steps||(turns?me.ran:0);if(steps){me.line=0;let d='';for(const s of q)if(s.a==='walk'){const k=(s.to[0]-s.from[0])+','+(s.to[1]-s.from[1]);me.line=k===d?me.line+1:1;d=k}}else if(!turns)me.line=0;if(steps)me.st=me.st.filter(e=>!(e.v&&e.v.stay));
 if(acts&&!free){const plain=q.some(s=>s.a.startsWith('attack')),R=plain?PLAIN:A.r;gain(me,1);if(!R.useMove){me.fought=1;me.amb=0;if(sum(me,'hide')&&me.st.some(e=>e.i==='hide')){me.amb=1;me.out=1;me.st=me.st.filter(e=>e.i!=='hide')}}if(turns&&!R.useMove){me.act=0;if(plain&&has(me,'skirm')){me.mv=Math.max(0,me.mv-steps);me.extra=1}else me.mv=0}else if(R.useMove)me.mv=0;
  if(!plain&&troupe(me))0;if(!plain){if(R.cd)me.cd[A.n]=R.cd+1;if(R.once)me.used[A.n]=1;if(R.trap&&R.trap.max)me.used[A.n]=(me.used[A.n]||0)+1;if(R.spend){me.spent=Math.round(gold*R.spend);gold-=me.spent;float(me,'−'+me.spent+' золота','#ffd866')}if(R.m==='act')lastFoe[me.ally?1:0]={r:R,k:A.k,n:A.n}}
  if((plain||R.m==='hit'||R.strike)&&has(me,'reload'))me.cd.shot=2;if(cur.range>1&&sum(me,'hide')){me.seen=1}}
 else if(steps)me.mv=Math.max(0,me.mv-steps);wayKey=''}
const mvLeft=()=>me.dead?0:turns?Math.max(0,me.mv):moveOf(me),canHit=()=>!me.dead&&(!turns||me.act>0)&&!(turns&&me.cd.shot);
// зона контроля: вошёл на клетку рядом с врагом ближнего боя — остановился. Духи, конница и акробат проходят
const zoned=c=>!ghost()&&!base(me).cav&&!has(me,'jump')&&!sum(me,'hide')&&foes.some(q=>foeOf(q,me)&&!q.ill&&(base(q).range===1&&dist(q.c,c)<=1||has(q,'zone')&&dist(q.c,c)<=has(q,'zone')&&ahead(q,c)));
function healAll(){for(const t of[...fallen]){t.hp=t.max;revive(t,1)}if(me.dead)revive(me,1);for(const e of live()){Object.assign(e,{hp:e.max,st:[],cd:{},used:{},souls:0,fury:0,soak:0,pay:0,bones:0,wins:0,out:0,par:[],stolen:0,windup:null,leap:null,seen:0});if(!e.eaten)e.atkUp=0}floats=[];fires=[];walls=[];blocks=[];traps=[];gases=[];me.done=0;me.act=1;me.mv=moveOf(me);wayKey='';settle();panel()}
// взять бойца под управление по правой кнопке: если он ещё не ходил, начинается его ход
function take(q){if(!foes.includes(q))return;if(q.ill){say('Это иллюзия, она ходить не умеет');return}after=null;pickCell=null;q.pl=1;if(turns&&!q.done&&!q.started){startTurn(q);say('Ходит '+cur.name)}else{control(q);say(turns&&q.done?cur.name+' уже сходил в этом круге':'Теперь вы ходите за бойца «'+cur.name+'»')}panel()}
function bout(){if(traps.some(z=>!holds(z)))traps=traps.filter(holds);if(wantNext&&!job&&!after&&!waits.length)nextTurn();passOn();for(let i=0;i<waits.length;i++)if(clock>=waits[i].t){const w=waits.splice(i--,1)[0];w.fn()}floats=floats.filter(f=>clock-f.t<1100);for(const q of[me,...foes,...tmp])if(q.st.some(e=>e.demo&&clock-e.t>2400))q.st=q.st.filter(e=>!(e.demo&&clock-e.t>2400))}

// ---- рисование
function bush(x,y,k){const o=[[-15,5],[13,6],[-3,11],[4,-4],[-9,-3]];for(const[a,b]of o){const X=Math.round(x+a),Y=Math.round(y+b);v.fillStyle='#1c3524';v.fillRect(X-7,Y-6,14,10);v.fillRect(X-5,Y-8,10,14);v.fillStyle='#2f6b3a';v.fillRect(X-6,Y-5,12,8);v.fillRect(X-4,Y-7,8,11);v.fillStyle='#4f9a4a';v.fillRect(X-4,Y-6,5,3);v.fillRect(X+1,Y-3,3,2);v.fillStyle='#8fca62';v.fillRect(X-3,Y-6,2,1)}}
function rockAt(x,y){v.fillStyle='#111325';v.fillRect(x-15,y-16,30,20);v.fillRect(x-11,y-20,22,26);v.fillStyle='#6d6f7c';v.fillRect(x-14,y-15,28,18);v.fillRect(x-10,y-19,20,24);v.fillStyle='#9a9ba6';v.fillRect(x-10,y-17,14,6);v.fillStyle='#4a4b59';v.fillRect(x-8,y-2,20,5);v.fillRect(x+3,y-12,2,8)}
function bar(e,x,y){if(e.dead||e.tmp||e.gone)return;const w=34,h=Math.max(0,Math.min(1,e.hp/e.max));x=Math.round(x);y=Math.round(y)+4;v.fillStyle='#111325';v.fillRect(x-w/2-1,y-1,w+2,6);v.fillStyle='#4a2a2e';v.fillRect(x-w/2,y,w,4);v.fillStyle=e.ally?h>.35?'#6fc46a':'#d9b23c':h>.35?'#e0604e':'#d98a3c';v.fillRect(x-w/2,y,Math.max(h?1:0,Math.round(w*h)),4)}
function corpse(q,X,Y){const x=Math.round(X+q.c[0]*HW/2),y=Math.round(Y+q.c[1]*HR),ms=clock-q.dead;v.save();v.globalAlpha=ms<2200?1:.6;if(q.unit){const A=q.unit.anims.death,n=Math.min(A.frames-1,Math.max(0,Math.floor(ms*A.fps/1000)));put(v,q.unit,'death',n,x,y,q.f||1);REW.add(q,q.unit,'death',n,x-X,y-Y,q.f||1,0,1)}else{v.translate(x,y);v.rotate(1.45*Math.min(1,ms/260)*(q.f||1));v.drawImage(DU,0,0,96,96,-48,-84,96,96)}v.restore();if(q.rise)riseAt(q,x,y-(q.unit&&q.unit.scale>1?60:48))}
// погибший, который встанет сам: череп и сколько кругов осталось
function riseAt(q,x,y){v.fillStyle='#1f2933';v.beginPath();v.arc(x,y,10.5,0,7);v.fill();v.fillStyle='#9be88a';v.beginPath();v.arc(x,y,9,0,7);v.fill();icon('skull',x,y);v.font='bold 10px Segoe UI';v.textAlign='center';v.fillStyle='#1f2933';v.fillRect(x+3,y+2,10,11);v.fillStyle='#fff';v.fillText(Math.max(1,q.rise.n),x+8,y+11)}
function drawFloats(X,Y){v.font='bold 11px Segoe UI';v.textAlign='center';for(const f of floats){const u=(clock-f.t)/1100;if(u<0)continue;const x=Math.round(X+f.c[0]*HW/2),y=Math.round(Y+f.c[1]*HR-f.up+12-22*Math.min(1,u*1.6));v.globalAlpha=u>.75?(1-u)*4:1;v.lineWidth=3;v.strokeStyle='#111325';v.strokeText(f.s,x,y);v.fillStyle=f.col;v.fillText(f.s,x,y)}v.globalAlpha=1}
// ловушка на клетке: 0 стоит, 1–3 щёлкает, 4 держит пойманного
function trapPic(z,X,Y){if(!seenTrap(z))return;const n=z.got?Math.min(TM.frames-1,1+Math.floor((clock-z.t)*TM.fps/1000)):0;v.save();v.globalAlpha=z.got?1:Math.min(1,(clock-z.born)/200)*(z.hid?.72:1);v.drawImage(TI,n*TM.w,TM.rows.indexOf(z.kind)*TM.h,TM.w,TM.h,Math.round(X+z.c[0]*HW/2)-TM.anchor[0],Math.round(Y+z.c[1]*HR)-TM.anchor[1],TM.w,TM.h);v.restore()}
// огонь, яд и лёд: кадры из art/fx (рисует tools/flame.py в игре), точка опоры в x, y
function fxAt(n,i,x,y,loop=1,al=1){const m=FXD[n];if(!m||i<0||!loop&&i>=m.at.length)return;const q=m.at[Math.floor(i)%m.at.length],a=v.globalAlpha;v.globalAlpha=a*al;v.drawImage(m.p?PRS[m.p]||PRI:FI,q[0],q[1],m.w,m.h,Math.round(x)-m.x,Math.round(y)-m.y,m.w,m.h);v.globalAlpha=a}
const loopAt=(n,s)=>Math.floor(clock/1000*FXD[n].fps*(.88+Math.abs(s*7919)%25*.01))+Math.abs(s*31)%8,once=(n,ms,x,y)=>ms>=0&&fxAt(n,Math.floor(ms*FXD[n].fps/1000),x,y,0);
const lick=(n,s,x,y,al=1)=>fxAt(n,loopAt(n,s),x,y,1,al);
const BLASTS=['charodey','ogneduv','piromant','povelitel_plameni','ognennyy_drakon','s_shut_ogneglotatel'];
// горящая клетка: языки огня позади того, кто на ней стоит
function hearth(x,y,k){for(const[n,a,b]of[['fire_m',-13,-5],['fire_n',15,-7],['fire_n',2,4]])lick(n,k+a,x+a,y+b);const u=(clock/1000+Math.abs(k)%13*.31)%2.6;if(u<.88)fxAt('smoke',u*9,x-6+Math.abs(k)%13,y-26)}
// пузыри яда всплывают и лопаются
function bubbles(x,y,s,n,wide,high){for(let i=0;i<n;i++){const u=clock/1500+i/n+Math.abs(s*37%100)*.01,j=Math.floor(u),k=u-j,r=Math.abs(Math.sin((j*7+i*131+s)*12.9898)*43758.5453)%1;fxAt('bubble',k*7,x+(r*2-1)*wide+2*Math.sin(k*9+i),y-6-high*k)}}
function gasAt(x,y,k,near){near?(lick('gas2',k,x,y+12,.72),bubbles(x,y,k,3,23,26)):lick('gas',k,x,y-7,.95)}
// выдох по клетке: k от 0 до 1, насколько разгорелось
// дыхание дракона: клубы вылетают из пасти один за другим, растут и остывают. Те же формулы в игре: scripts/battle.gd, plume
const PLUME={ice:['#ffffff','#dff6ff','#a6e0fb','#6db9ec','#4a86cc'],fire:['#fff6c8','#ffd257','#ff8f2b','#dc4226','#74222c']},PLN=84,PLE=430,PLL=380;
const puff=(x,y,r,c)=>{v.fillStyle=c;const R=Math.round;for(const[a,b]of[[1,.45],[.8,.8],[.45,1]])v.fillRect(R(x-r*a),R(y-r*b),Math.max(1,R(2*r*a)),Math.max(1,R(2*r*b)))};
function plume(x0,y0,x1,y1,t,ice){const C=PLUME[ice?'ice':'fire'],L=Math.hypot(x1-x0,y1-y0)||1,dx=(x1-x0)/L,dy=(y1-y0)/L;for(let i=0;i<PLN;i++){const u=(t-i/PLN*PLE)/PLL;if(u<=0||u>=1)continue;const g=(i*.618)%1,h=(i*.377)%1,far=L*u*(1.3-.3*u)*(.86+.2*h),side=(g-.5)*(5+L*.34*u),r=(3.4+(6+3*h)*Math.min(1,u*1.5))*(u>.72?(1-u)/.28:1),x=x0+dx*far-dy*side,y=y0+dy*far+dx*side*.8-(ice?0:9*u*u);if(i%6===5){puff(x-dy*r*1.5,y+dx*r*1.5-4,1.2,C[0]);continue}const n=Math.min(4,Math.floor(u*3.6+h*1.5));puff(x,y,r,C[n]);if(n&&r>3.5)puff(x-r*.2,y-r*.28,r*.5,C[n-1])}}
// иней на земле: белая корка с искрами, без торчащих кристаллов
function hoar(x,y,s,k){const R=Math.round;for(let i=0;i<15;i++){const a=i*2.4+s,r=(.2+.8*((i*.618)%1))*22*k;v.fillStyle=['#a6e0fb','#dff6ff','#ffffff'][i%3];v.fillRect(R(x+Math.cos(a)*r)-4+i%3,R(y+3+Math.sin(a)*r*.42)-1,8-i%3*2,3-i%2)}for(let i=0;i<4;i++){const u=(clock/900+i*.27)%1,q=R(x+((i*.618)%1-.5)*34),w=R(y-2-16*u);v.fillStyle='#ffffff';if(k*(1-u)>.3){v.fillRect(q-1,w,3,1);v.fillRect(q,w-1,1,3)}}}
function blow(x,y,s,k,ice){if(ice){hoar(x,y,s,k);return}const n=k>.75?'fire_l':k>.4?'fire_m':'fire_s',l=k>.6?'fire_n':'fire_s';lick(n,s-11,x-11,y-4);lick(n,s+13,x+13,y-7);lick(l,s,x+1,y+6)}
// кольцо огня Пироманта: side -1 дальняя половина, 1 ближняя
function wreath(x,y,k,side){for(let j=0;j<14;j++){const z=j/14*6.2832+.2;if(Math.sign(Math.sin(z))===side){const n=k>.5&&j%3===0?'fire_m':k>.3?'fire_n':'fire_s';lick(n,j*5,x+Math.cos(z)*72*k,y+(Math.sin(z)*40-4)*k)}}}
// горит или отравлен
const ails=q=>{let hot=0,sick=0;for(const e of q&&q.st||[]){const w=e.v||{};if(e.i==='fire'||w.burn)hot=1;if(e.i==='poison'||w.pct||w.flat){sick=1}}return{hot,sick}};
const tone=q=>{const{hot,sick}=ails(q);if(!hot&&!sick)return'none';const w=.5+.5*Math.sin(clock*.013+(q.uid||0));return hot?`sepia(.35) saturate(1.5) brightness(${(1.04+.14*w).toFixed(2)})`:'sepia(.55) hue-rotate(48deg) saturate(1.7)'};
function ail(q,x,y,k,side){if(!q||q.dead)return;const{hot,sick}=ails(q),s=q.uid||0,each=(l,j)=>l.forEach(([n,a,b])=>lick(n,s*j+a,x+a*k,y+b*k));
 if(side<0){if(sick){lick('puddle',s,x,y+2);const e=q.st.find(e=>e.i==='poison'||e.v&&(e.v.pct||e.v.flat));if(!e.demo)once('splash',clock-e.t,x,y-18)}if(hot)each([['fire_n',-15,-3],['fire_n',14,-5],['fire_s',-17,-22],['fire_s',17,-26]],3);return}
 if(hot)each([['fire_s',-9,3],['fire_s',10,2],['fire_s',1,5]],5);if(sick){for(const[a,b]of[[-13,-21],[12,-16]]){const u=(clock/1000+s*.7+a*.13+9)%1.7;if(u<.78)fxAt('drip',u*9,x+a*k,y+b*k)}bubbles(x,y,s,4,17*k,44*k)}}
// ---- панель бойца и очередь
let railKey='',panelT=0;
function panel(){if(!cur||!$('#stats'))return;const u=base(me),n=(t,x,b)=>'<span>'+t+' <b'+(x>b?' class="up"':x<b?' class="dn"':'')+'>'+x+'</b></span>',atk=Math.round(atkOf(me)*(1+Math.max(-.9,sum(me,'out'))));
 $('#stats').innerHTML='<span class="hp">ОЗ <b>'+Math.max(0,me.hp)+'</b> из '+me.max+'</span>'+n('Атака',atk,u.atk)+n('Броня',armorOf(me),u.def)+n('Инициатива',Math.round(iniOf(me)),u.ini)+n('Ловкость',u.agi,u.agi)+n('Ход',moveOf(me),u.move)+(u.range>1?n('Дальность',u.range,u.range):'<span>Ближний бой</span>')+(me.unit?'<span>Опыт <b>'+(me.xp||0)+'</b>'+(NEED[u.tier]?' из '+(u.xp||NEED[u.tier]):', выше некуда')+'</span>':'');
 if(document.activeElement!==$('#gold'))$('#gold').value=gold;
 $('#left').textContent=!turns?'Ходы выключены: бейте и ходите сколько угодно':me.dead?'Погиб':me.done?'Уже сходил в этом круге':me.act>0?'Может пройти '+mvLeft()+' и ударить'+(me.cd.shot?'. Оружие перезаряжается':''):'Сходил';$('#end').textContent='Новый круг (Enter)';$('#skip').disabled=!turns||!!me.dead||!!me.done;
 cur.ab.forEach((A,i)=>{const b=document.querySelector('#abs [data-i="'+i+'"]');if(!b)return;const w=A.r.m==='act'?blocked(A):'';b.classList.toggle('off',!!w);b.querySelector('small').textContent=A.r.m==='act'?w||(A.r.cd?'перезарядка '+A.r.cd:A.r.once?'раз за бой':'можно применить'):MODE[A.r.m]});rail()}
function rail(){const l=turns?[me,...(me.again?[me]:[]),...order().filter(e=>e!==me&&!passive(e))].filter(e=>!e.dead):[],key=round+'|'+l.map(e=>e.uid+':'+e.ally).join();if(key===railKey)return;railKey=key;const box=$('#rail');box.replaceChildren();if(!turns)return;const t=document.createElement('b');t.textContent='Круг '+round;box.append(t);
 l.forEach((e,i)=>{const u=base(e),c=portrait(u);c.dataset.u=e.uid;c.title=u.name+(i&&e===me?': ещё один ход':'');c.className=(e.ally?'a':'f')+(e===me?i?' twice':' now':'');c.onclick=()=>{if(e!==me&&!job)take(e)};box.append(c)})}
function portrait(u){const c=document.createElement('canvas');c.width=c.height=48;const g=c.getContext('2d');g.imageSmoothingEnabled=false;const draw=()=>put(g,u,'idle',0,24,u===DUM?54:bulk(u)>1?56:52,1,1);const I=u.mi||u.img;if(I.complete&&I.width)draw();else I.addEventListener('load',draw,{once:true});return c}
// Козырь в рукаве: карта врага вылетает из очереди ходов в руку Короля, оттуда в очередь возвращается его собственная
function stealCard(q){const box=$('#rail'),S=$('#stage').getBoundingClientRect(),old=box.querySelector('[data-u="'+q.uid+'"]'),b=(old||box.lastElementChild||box).getBoundingClientRect(),a=old?b:{left:b.right+6,top:b.top+(b.height||46)-46},H=[(ox+pos[0]*HW/2+18*face)*zoom,(oy+pos[1]*HR-54)*zoom],
  fly=(u,cls,A,Z,ms)=>{const c=portrait(u);c.className='steal '+cls;$('#stage').append(c);const M=[(A[0]+Z[0])/2,Math.min(A[1],Z[1])-40],at=(p,s,r)=>`translate(${p[0]-23}px,${p[1]-23}px) scale(${s}) rotate(${r}deg)`;c.animate([{transform:at(A,1,0),opacity:1},{transform:at(M,1.7,200),opacity:1,offset:.55},{transform:at(Z,1,360),opacity:1}],{duration:ms/speed,fill:'both',easing:'ease-in-out'}).onfinish=()=>c.remove()},A0=[a.left-S.left+23,a.top-S.top+23];
 if(old)old.style.visibility='hidden';fly(base(q),'f',A0,H,900);const m=base(me);setTimeout(()=>{const own=$('#rail .now');if(!own)return;const S=$('#stage').getBoundingClientRect(),n=own.getBoundingClientRect();fly(m,'a',H,[n.right-S.left+28,n.bottom-S.top-23],700)},950/speed)}      // место в очереди меряем в миг вылета: панель могла сдвинуть поле
function about(q){const u=base(q);let t=u.name+(q.ill?' (иллюзия)':'')+': ОЗ '+q.hp+' из '+q.max+', атака '+Math.round(atkOf(q))+', броня '+armorOf(q)+', инициатива '+Math.round(iniOf(q))+', ловкость '+u.agi;if(foeOf(q,me)&&!me.dead){const H=cur.ab.find(A=>A.r.m==='hit'),r=calc(me,q,{x:H&&H.r.x||1,strike:1,pierce:H&&H.r.pierce});t+='. Ваш удар: '+r[0]+'–'+r[1]}return t}
// живая змея Гадюки: ползёт по земле к врагу, у ног встаёт, кусает и исчезает в траве
function crawl(s){const h=s.shot,S=[pos[0]*HW/2+h.S[0],pos[1]*HR+h.S[1]],T=[pos[0]*HW/2+h.T[0],pos[1]*HR+h.T[1]],go=h.ms-140,g=Math.abs(T[0]-S[0])>14?Math.sign(T[0]-S[0]):s.f;
 CF.push({t:clock,ms:h.ms+620,c:[0,0],y:T[1],d:.3,draw:t=>{const k=Math.min(1,t/go),x=S[0]+(T[0]-S[0])*k,y=S[1]+(T[1]-S[1])*k,n=(t-go)/125;v.save();v.translate(Math.round(x),Math.round(y));v.scale(g,1);shade(-20,2,15);k<1?fxAt('snake',Math.floor(t/62),0,0,1,Math.min(1,t/70)):fxAt('snake_bite',n<1?0:n<2?1:n<4.4?2+Math.floor(n)%2:4,0,0,1,Math.max(0,Math.min(1,(h.ms+620-t)/170)));v.restore()}})}
