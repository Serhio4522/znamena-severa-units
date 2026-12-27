// ==== Криты Ополчения, Церкви и Пастуха: рисунок у цели. Ключ — полный id бойца. Картинки — hero/props_folk.py
const PICAT=(n,i,x,y,al=1,k=1)=>{v.save();v.translate(Math.round(x),Math.round(y));v.scale(k,k);fxAt(n,i,0,0,1,clamp1(al));v.restore()};
// предмет падает с неба, стоит и тает
const fromSky=(x,n,ms,o={})=>x.paint(-(o.fall||300),ms,o.d??.7,t=>{const F=o.fall||300,k=Math.min(1,t/F),e=t-F;shade(x.g[0],x.g[1]+6,8+(o.w||18)*k);PICAT(n,k<1?0:o.ring&&e<560?1+Math.floor(e/70)%2:0,x.g[0],x.g[1]+(o.y||0)-300*(1-k*k),Math.min(t/60,(ms-t)/(o.out||220)))});
CA.ce_master_kolokolov=x=>{fromSky(x,'bell_s',1250,{fall:360,ring:1,w:16});x.dust(8,GLD,0,{r:26})};
// Регент хора: из груди летит нотный стан, обвивает врага кольцами и сжимается под аккорд
CA.ce_regent_khora=x=>{const S=[x.hand[0]-8*x.f,x.hand[1]+6],C=[x.m[0],x.m[1]+4],Q=['#fff6c0','#ffe28a','#ecb24a'];
 const ring=(half)=>x.paint(-440,1000,half*.3,t=>{const k=soft((t-150)/300),z=t<440?1:Math.max(.42,1-(t-440)/130),al=clamp1((900-t)/200);if(k<=0)return;v.globalAlpha=al;for(let l=0;l<4;l++){for(let i=0;i<40;i++){const a=i/40*6.283+t*.006;if(i/40>k||Math.sign(Math.sin(a))!==half)continue;v.fillStyle=Q[l%3];v.fillRect(Math.round(C[0]+Math.cos(a)*(34+l)*z)-1,Math.round(C[1]-14+l*7+Math.sin(a)*(13+l)*z+Math.sin(a*2)*3)-1,4,2)}}v.globalAlpha=1;
  for(let i=0;i<5;i++){const a=i/5*6.283+t*.006;if(i/5>k||Math.sign(Math.sin(a))!==half)continue;fxAt('note_gold',0,Math.round(C[0]+Math.cos(a)*37*z),Math.round(C[1]-2+Math.sin(a)*15*z+Math.sin(a*2)*3),1,al)}});
 ring(-1);ring(1);
 x.paint(-440,330,.6,t=>{const k=clamp(t/280),q=clamp((t-110)/220);for(let l=0;l<4;l++){v.strokeStyle=Q[l%3];v.lineWidth=2;v.beginPath();for(let i=0;i<=14;i++){const u=q+(k-q)*i/14,p=mixp(S,C,u),y=p[1]-9+l*6+Math.sin(u*9+t*.02)*6;i?v.lineTo(p[0],y):v.moveTo(p[0],y)}v.stroke()}})};
// Мастер града: один камень уходит в небо, оттуда падает град
CA.pa_master_grada=x=>{const h=x.s.shot,L=h?h.ms:200,S=h?[x.o[0]+h.S[0],x.o[1]+h.S[1]]:[x.o[0],x.o[1]-80];
 x.paint(-L-430,360,1.2,t=>{const u=t/360,y=S[1]-300*u*(1.4-.4*u);v.fillStyle='#dff2ff';for(let i=1;i<8;i++){v.globalAlpha=(1-u)*(1-i/8);v.fillRect(Math.round(S[0]-2),Math.round(y+i*9),4,6)}v.globalAlpha=1;PICAT('hail',0,S[0],y,(360-t)/80)});
 x.paint(-330,1000,-.2,t=>shade(x.g[0],x.g[1]+4,34*clamp1(t/250)*clamp1((1000-t)/200)));
 const P=[[0,-2,0],[-24,6,40],[20,-8,80],[-10,-14,120],[27,9,150],[-32,-6,190],[7,13,220],[13,-13,260],[-18,14,300],[33,-3,330],[-3,4,370],[-28,2,400],[18,12,430]];P.forEach(([a,b,at],i)=>{const X=x.g[0]+a,Y=x.g[1]+b,F=200;x.paint(at-F,760,b/HR+.1,t=>{const k=Math.min(1,t/F);if(k<1){v.fillStyle='#b4e8ff';for(let j=1;j<7;j++){v.globalAlpha=.6-j*.08;v.fillRect(Math.round(X-1),Math.round(Y-250*(1-k)-14-j*8),3,6)}v.globalAlpha=1}const e=(t-F)/120,hop=e>0&&e<1?-10*Math.sin(Math.PI*e):0;shade(X,Y+4,4+7*k);PICAT('hail',i%4,X+(e>0?Math.min(1,e)*Math.sign(a||1)*5:0),Y-250*(1-k)+hop,Math.min(t/50,(760-t)/200))});x.dust(4,['#c8cfe0','#8a93ad','#e8f4ff'],at,{p:[X,Y],r:12})})};
// Мастер пращи: золотой камень отскакивает ото лба вверх и падает на голову
CA.pa_master_prashchi=x=>{const A=[x.m[0],x.m[1]-6];x.paint(0,1000,.8,t=>{if(t<620){const u=t/620,y=A[1]-150*4*u*(1-u)*.75,X=A[0]+x.f*18*Math.sin(Math.PI*u);v.fillStyle='#ffe28a';for(let i=1;i<9;i++){const w=Math.max(0,u-i*.022),yy=A[1]-150*3*w*(1-w);v.globalAlpha=.7-i*.075;v.fillRect(Math.round(A[0]+x.f*18*Math.sin(Math.PI*w)-3+i*.2),Math.round(yy-3),6-i*.4,6-i*.4)}v.globalAlpha=1;v.save();v.translate(Math.round(X),Math.round(y));v.rotate(u*14);fxAt('goldstone',0,0,0);v.restore()}else{const u=(t-620)/380;PICAT('goldstone',0,A[0]-x.f*34*u,A[1]-26*Math.sin(Math.PI*Math.min(1,u*1.3))+30*u*u,1-u)}})};
// Тюремщик защёлкивает на враге кандалы
CA.op_tyuremshchik=x=>{x.paint(-250,1150,.4,t=>{const k=Math.min(1,t/250),z=1+.7*(1-k);PICAT('chainring',0,x.g[0]+(k<1?0:Math.sin(t*.05)*Math.max(0,1-(t-250)/260)*4),x.g[1]-4-30*(1-k),Math.min(t/80,(1150-t)/200),z)});x.shake('shiver',0,420)};
// Верховный палач: с неба падает лезвие больше самого врага
CA.op_verkhovnyy_palach=x=>{fromSky(x,'axefall',1050,{fall:260,w:26,y:3});x.gone;x.dust(12,RED,0,{r:36});x.shake('trip',0,620);
 x.paint(0,620,-.3,t=>{const k=clamp(t/110),al=clamp1((620-t)/240);v.globalAlpha=al;for(const[s,n]of[[-1,5],[1,5]])for(let i=0;i<n;i++){v.fillStyle=i%2?'#3a1420':'#140a14';const w=9-i*1.4;if(i/n<k)v.fillRect(Math.round(x.g[0]+s*(8+i*9)-5),Math.round(x.g[1]+4+(i%2?2:-2)),10,Math.max(2,w/2))}v.globalAlpha=1})};
// Бастион: из земли под врагом поднимается башня и подбрасывает его
CA.op_bastion=x=>{const c=[x.g[0],x.g[1]+2];x.rise(56,900,0);x.paint(0,980,-.25,t=>{const up=(t<140?t/140*1.12:t<220?1.12-.12*(t-140)/80:t<720?1:Math.max(0,1-(t-720)/240)),h=60*up;v.save();v.beginPath();v.rect(c[0]-40,c[1]-80,80,88);v.clip();PICAT('tower',0,c[0]+(t<240?Math.round(Math.sin(t*.09)*2):0),c[1]+60-h,1);v.restore()});x.dust(14,EAR,0,{r:38});x.dust(8,EAR,820,{r:28})};
// Таранщик подбрасывает врага рогами
CA.op_taranshchik=x=>{x.rise(74,820,0);x.dust(8,EAR,820,{r:30});x.F('wave_dust',820,{low:1});x.shake('trip',820,360)};
