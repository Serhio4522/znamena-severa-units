// Живая вода: рельеф волны, плёнка на земле и столб считаются на видеокарте каждый кадр (текст — hero/sea.glsl, тот же, что в игре)
const SEA=(()=>{let gl=null,P,U={},C;const init=()=>{C=document.createElement('canvas');C.width=820;C.height=820;gl=C.getContext('webgl2',{premultipliedAlpha:false,alpha:true,antialias:false,preserveDrawingBuffer:true});if(!gl){gl=0;return}
 const sh=(t,s)=>{const o=gl.createShader(t);gl.shaderSource(o,s);gl.compileShader(o);if(!gl.getShaderParameter(o,gl.COMPILE_STATUS))throw Error('sea '+gl.getShaderInfoLog(o));gl.attachShader(P,o)};P=gl.createProgram();
 sh(gl.VERTEX_SHADER,'#version 300 es\nin vec2 a;void main(){gl_Position=vec4(a,0.,1.);}');sh(gl.FRAGMENT_SHADER,'#version 300 es\nprecision highp float;precision highp int;uniform sampler2D noise;uniform vec2 at;uniform float hh;out vec4 col;\n'+SEAGL+'\nvoid main(){col=sea(vec2(gl_FragCoord.x-.5,hh-gl_FragCoord.y-.5)+at);}');
 gl.linkProgram(P);gl.useProgram(P);const b=gl.createBuffer();gl.bindBuffer(gl.ARRAY_BUFFER,b);gl.bufferData(gl.ARRAY_BUFFER,new Float32Array([-1,-1,3,-1,-1,3]),gl.STATIC_DRAW);const l=gl.getAttribLocation(P,'a');gl.enableVertexAttribArray(l);gl.vertexAttribPointer(l,2,gl.FLOAT,false,0,0);
 // тот же шум, что в игре: 64×64, повторяется
 const D=new Uint8Array(64*64);let n=12345;for(let i=0;i<4096;i++){n=(Math.imul(n,1103515245)+12345)>>>0;D[i]=n>>>16&255}gl.pixelStorei(gl.UNPACK_ALIGNMENT,1);gl.bindTexture(gl.TEXTURE_2D,gl.createTexture());gl.texImage2D(gl.TEXTURE_2D,0,gl.R8,64,64,0,gl.RED,gl.UNSIGNED_BYTE,D);for(const[k,q]of[[gl.TEXTURE_MIN_FILTER,gl.LINEAR],[gl.TEXTURE_MAG_FILTER,gl.LINEAR],[gl.TEXTURE_WRAP_S,gl.REPEAT],[gl.TEXTURE_WRAP_T,gl.REPEAT]])gl.texParameteri(gl.TEXTURE_2D,k,q);
 for(const k of['kind','dir','tt','hold','go','len','wide','tall','seed','rows','at','hh'])U[k]=gl.getUniformLocation(P,k)};
 // нарисовать кусок [x,y,w,h] относительно точки o
 return(q,kind,t,x,y,w,h,rows=[-1e4,1e4])=>{if(gl===null)init();if(!gl)return;x=Math.floor(x);y=Math.floor(y);w=Math.min(C.width,Math.ceil(w));h=Math.min(C.height,Math.ceil(h));if(w<2||h<2)return;gl.viewport(0,0,w,h);gl.enable(gl.SCISSOR_TEST);gl.scissor(0,0,w,h);gl.clearColor(0,0,0,0);gl.clear(gl.COLOR_BUFFER_BIT);
  gl.uniform1f(U.kind,kind);gl.uniform2f(U.dir,...q.n);gl.uniform1f(U.tt,Math.floor(t/48)*.048);for(const k of['hold','go','len','wide','tall','seed'])gl.uniform1f(U[k],q[k]);gl.uniform2f(U.rows,...rows);gl.uniform2f(U.at,x,y);gl.uniform1f(U.hh,h);gl.drawArrays(gl.TRIANGLES,0,3);v.drawImage(C,0,C.height-h,w,h,Math.round(q.o[0])+x,Math.round(q.o[1])+y,w,h)}})();
// капли считает сама страница: шейдеру так легче. Те же формулы в игре, scripts/sea.gd
const seaDrops=(q,kind,t,rows)=>{t=Math.floor(t/48)*.048;const H=(x,y)=>{const s=Math.sin(x*12.9898+y*78.233)*43758.5453;return .1+.8*(s-Math.floor(s))},S=(a,b,x)=>{x=Math.max(0,Math.min(1,(x-a)/(b-a)));return x*x*(3-2*x)},{hold,go,wide,tall,n,o}=q;
 for(let j=0;j<(kind===1?22:30);j++){const r1=H(j,q.seed),life=.42+.3*H(j,q.seed+9),x=t/life+r1*5,s=(Math.floor(x)-r1*5)*life,u=t-s,r2=H(j+.5,Math.floor(x)),r3=H(j+40.5,Math.floor(x));let X,Y,k;
  if(kind===1){const a=S(hold*.22,hold*1.08,s)*(1-S(hold+go*.86,hold+go+.24,s))*(.35+.65*S(hold*.75,hold+go*.16,s)),z=tall*a*.8+u*(60+110*r1)-330*u*u;if(s<hold*.4||a<.25||z<=0)continue;const l=seaLead(q,s)+4+u*(90+150*r3),w=(r2-.5)*2.2*wide,gy=n[1]*l+n[0]*w;if(gy<rows[0]||gy>=rows[1])continue;X=n[0]*l-n[1]*w;Y=gy-z;k=r3>.55?2:1}
  else{if(s<0||s>=go)continue;const low=j>17;X=low?(r2-.5)*2*wide*1.6+(r2-.5)*u*190:(r2-.5)*wide*2+(r2-.5)*u*230;Y=low?4-u*(90+120*r3)+260*u*u:-tall*S(0,.17,s)-u*(40+90*r3)+330*u*u;if(Y>=12)continue;k=r3>.5?2:1}
  v.fillStyle=r2>.5?'#fff':'#a4f1ec';v.fillRect(Math.round(o[0])+Math.floor(X)-k+1,Math.round(o[1])+Math.floor(Y)-k+1,2*k-1,2*k-1)}};
const seaLead=(q,t)=>{if(t<q.hold)return 0;const u=(t-q.hold)/q.go;return u<1?q.len*(.25*u*u+.75*u):q.len+44*(1-Math.exp(-(t-q.hold-q.go)*6))};
// через сколько мс от начала движения гребень дойдёт до s
const seaAt=(q,s)=>q.go*1000*(Math.sqrt(.5625+Math.max(0,Math.min(1,s/q.len)))-.75)*2;
/* волна: из точки A в сторону n на len; hold и go в секундах */
function billow(A,n,len,o={}){const q={o:A,n,len,hold:.4,go:1.4,wide:88,tall:42,seed:Math.floor(Math.random()*60),...o},T=(q.hold+q.go)*1000,t0=clock+(o.at||0),s=[-n[1],n[0]];
 const ex=Math.abs(s[0])*q.wide+24,ey=Math.abs(s[1])*q.wide+24,bx=44*Math.abs(n[0]),by_=44*Math.abs(n[1]),B=[0,len+56].map(l=>[n[0]*l,n[1]*l]),x0=Math.min(B[0][0],B[1][0])-ex-bx,x1=Math.max(B[0][0],B[1][0])+ex+bx,y0=Math.min(B[0][1],B[1][1])-ey-by_,y1=Math.max(B[0][1],B[1][1])+ey+by_;
 CF.push({t:t0,ms:T+2100,c:[0,0],y:-9999,d:0,draw:t=>SEA(q,0,t,x0,y0,x1-x0,y1-y0)});
 const base=Math.round(A[1]/HR)*HR-A[1];for(let r=Math.floor((y0-base)/HR)-1;r<=Math.ceil((y1-base)/HR);r++){const a=base+r*HR+3,b=a+HR;CF.push({t:t0,ms:T+500,c:[0,0],y:A[1]+a+HR/2,d:0,draw:t=>{seaDrops(q,1,t,[a,b]);const l=seaLead(q,t/1000),cx=n[0]*l,cy=n[1]*l,X=Math.abs(n[0])*74+ex,Y=Math.abs(n[1])*74+ey,u=Math.max(a,cy-Y),w=Math.min(b,cy+Y);if(w<=u)return;const top=u-q.tall*2.1;SEA(q,1,t,cx-X,top,2*X,w-top,[a,b])}})}
 return q}
function geyser(p,ms,H,y){const q={o:p,n:[1,0],len:1,hold:0,go:ms/1000,wide:17,tall:H,seed:Math.floor(Math.random()*60)};CF.push({t:clock,ms:ms+420,c:[0,0],y,d:-.06,draw:t=>{SEA(q,2,t,-74,-H-34,148,H+52);seaDrops(q,2,t)}})}
