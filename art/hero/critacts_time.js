// Криты ветки: time. Вставляется в страницу после critacts.js, общие кисти там; часы и тени — в powers_time.js.
const tickTo_t=(x,n,gap)=>{for(let i=0;i<n;i++)x.run((i-n+1)*gap-20,()=>sing('tick*.9@'+(i%2?.86:1.04)))},cutAt_t=(x,n,t,q,k=1)=>x.paint(t,266,.6,t=>{v.translate(Math.round(x.m[0]),Math.round(x.m[1]));v.rotate(q);v.scale(k,k);fxAt('time_cut_'+n,t*15/1000,0,0,0)});
const wayQ_t=x=>Math.atan2(x.g[1]-x.o[1],x.g[0]-x.o[0]);
// Повелитель времени: часы за врагом заведены, стрелки несутся всё быстрее и бьют; шестерни в стороны
CA.vremya=x=>{const S=Math.min(x.T,560),q=wayQ_t(x)*180/Math.PI+90;tickTo_t(x,6,85);clockAt_t([x.g[0],x.g[1]-34],'d',S+720,t=>q-(t<S?1440*(1-t/S)**2:0),{at:x.T-S,h:t=>q-(t<S?360*(1-t/S)**2:0),y:x.g[1],d:-.75,jolt:S,look:'vremya'});cutAt_t(x,'gold',0,wayQ_t(x),1.15);x.shake('shiver',0,420);x.run(0,()=>sing('gong*.45@1.2'));
 for(let i=0;i<7;i++){const a=-Math.PI*(.08+i*.14),r=46+i%3*12;x.ball('time_cog',x.m,[x.m[0]+Math.cos(a)*r,x.g[1]-4+i%3*7],420+i%3*70,20+i*8,{h:44+i%2*16,spin:9*(i%2?1:-1),k:i%3?.8:1.1})}};
// Дарящий мгновения: подброшенные часы ещё летят, а он бьёт дважды; потом они падают врагу на голову
CA.mgnoveniya=x=>{const q=wayQ_t(x),hx=[x.o[0]-16*x.f,x.o[1]-58],E=[x.m[0],x.m[1]-18];x.ball('time_glass',hx,E,760,-440,{flat:1,h:74});tickTo_t(x,3,120);clockAt_t([x.g[0],x.g[1]+1],'g',1150,t=>t*1.3,{at:Math.max(0,x.T-300),look:'mgnoveniya'});
 cutAt_t(x,'gold',0,q-.45);x.shake('nudge',0,170);cutAt_t(x,'gold',175,q+.45,1.1);x.run(175,()=>{sing('light_hit*.7@1.2+tick');x.q.fl={k:'nudge',t:clock,ms:140,v:wayTo(x.c,pos)}});
 x.F('time_burst',320,{p:[E[0],E[1]+4]});x.run(320,()=>{sing('stone_hit*.4@1.7+shine*.6');x.q.fl={k:'shiver',t:clock,ms:320,v:[0,0]}});x.dust(12,['#d8ac74','#f4d8a4','#ffd866'],340,{ms:760})};
// Остановивший часы: башенная стрелка срывается с посоха и пригвождает врага, стрелки на земле встают, враг замер
CA.chasy=x=>{const q=wayQ_t(x),S=Math.min(x.T,700),c=Math.cos(q),s=Math.sin(q),tip=[x.m[0]+c*4,x.m[1]+4+s*4],A=q*180/Math.PI+90;tickTo_t(x,4,170);clockAt_t([x.g[0],x.g[1]+1],'g',S+1150,t=>A-(t<S?1080*(1-t/S)**1.6:0),{at:x.T-S,h:t=>A-(t<S?300*(1-t/S):0),jolt:S,look:'chasy'});
 x.ball('time_spear',[x.o[0]+c*46,x.o[1]-34+s*30],tip,130,-130,{});x.run(0,()=>{sing('gong*.7+ice_hit*.6');hideFor_t(x.q,900)});x.F('time_rime',30,{p:x.g,ms:880,d:.12,grow:90});
 x.paint(0,900,.01,t=>{if(x.q.dead)return;const n=900-t,j=t<120?Math.round(Math.sin(t*.12)*3*(1-t/120)):n<240?Math.round(Math.sin(n*.09)*1.6):0;shade(x.g[0],x.g[1],18);dyed_t(FROZE_t,.56*soft(n/200),x.g[0]+j,x.g[1],()=>bodyAt_t(x.q,x.q.unit?'hurt':'idle',1,x.g[0]+j,x.g[1],faceOf_t(x.q)))},x.g[1]);
 x.paint(0,840,.3,t=>{v.translate(Math.round(tip[0]),Math.round(tip[1]));v.rotate(q+(t<200?.09*Math.sin(t*.09)*(1-t/200):0));if(c<0)v.scale(1,-1);fxAt('time_spear',0,0,0,1,clamp((840-t)/120))},x.g[1]);
 x.dust(14,ICY,880,{ms:560,r:44});x.run(880,()=>sing('ice_hit*.7@1.2'))};
// Идущий вспять: первый удар он сам, второй — его вчерашняя синяя тень с другой стороны
CA.vspyat=x=>{const q=wayQ_t(x),u=cur,m=u.anims.attack_side,k=1000/m.fps,H=230,s=Math.sign(x.g[0]-x.o[0])||x.f,p=[x.g[0]+56*s,x.g[1]+2],b=H-(m.hit+.3)*k;tickTo_t(x,4,110);clockAt_t([x.g[0],x.g[1]+1],'g',1500,t=>-t*.9,{at:Math.max(0,x.T-450),look:'vspyat'});
 cutAt_t(x,'aqua',0,q);x.shake('nudge',0,190);
 x.paint(b-220,H-b+620,.04,t=>{const e=t-220,i=e<0?0:Math.min(m.frames-1,Math.floor(e/k)),z=e<0?1-soft(t/220):0,d=e>(m.hit-.6)*k&&e<(m.hit+1.6)*k?-12*s:0,a=clamp(t/160)*clamp((H-b+620-t)/260);for(let j=2;j>=0;j--)dyed_t(BLUE_t,.66,p[0]+34*s*z+d+j*7*s,p[1],()=>put(v,u,e<0?'walk':'attack_side',e<0?Math.floor(t/60)%8:i,p[0]+34*s*z+d+j*7*s,p[1],-s),a*[.9,.4,.2][j])},p[1]);
 cutAt_t(x,'aqua',H,q+Math.PI,1.1);x.run(H,()=>{sing('ghost_touch*.6+light_hit*.6@.9');x.q.fl={k:'nudge',t:clock,ms:260,v:[s,0]}});x.dust(9,['#8cd4ff','#e4f6ff','#3f9cff'],H,{ms:560})};
// Хозяин минувшего: прошлое врага сходится на нём: синие тени отовсюду, где он был, врезаются в него одна за другой
CA.minuvshee=x=>{const S=Math.min(x.T,620);tickTo_t(x,7,85);clockAt_t([x.g[0],x.g[1]+2],'big',S+640,t=>-t*1.3,{at:x.T-S,h:t=>-t*.3,look:'minuvshee'});
 [[-84,-34,-300],[88,-20,-200],[-70,44,-90],[78,46,20]].forEach(([dx,dy,t0],i)=>{const at=t0+80,L=330;x.paint(at-L,L,.02,t=>{if(x.q.dead)return;const w=t/L,z=1-w*w,f=dx<0?1:-1;for(let j=2;j>=0;j--){const e=Math.min(1,z+j*.09),X=x.g[0]+dx*e,Y=x.g[1]+dy*e;dyed_t(BLUE_t,.68,X,Y,()=>bodyAt_t(x.q,'walk',Math.floor(t/50)+i*2,X,Y,x.q.unit?f:faceOf_t(x.q)),[.9,.42,.2][j]*clamp(t/90))}},x.g[1]+dy*.4);x.run(at,()=>{sing('ghost_touch*.4+tick');if(i<3)x.q.fl={k:'shiver',t:clock,ms:110,v:[0,0]}})});
 cutAt_t(x,'aqua',0,wayQ_t(x),1.3);x.dust(16,['#8cd4ff','#e4f6ff','#ffd866'],110,{ms:700,r:48})};
