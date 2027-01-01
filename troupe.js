// The troupe: two faeries who choose their own movements. The gate says what kind, the colour says how they dance it together
// a movement with one figure in its list is a solo
for(const k in M)if(M[k].figs&&M[k].figs.length<2){M[k].f=M[k].figs[0].f;delete M[k].figs}
const Troupe=(()=>{const lim=(v,a,b)=>Math.max(a,Math.min(b,v)),PARTS=['a','b','l','r','spine'];
let cur=null,out=[],from=null,k=1,recent=[],pair=true,held=false,tell=()=>{};
const TEMPO=[.74,.9,1.14,1]; // Nigredo is slowest, Citrinitas quickest
const place=(J,x,y,f)=>{const g=v=>[v[0]*f+x,v[1]+y],d=v=>[v[0]*f,v[1],v[2]],Q={};for(const p of PARTS)Q[p]=J[p].map(g);Q.head=g(J.head);Q.look={f:d(J.look.f),up:d(J.look.up)};return Q};
const blend=(A,B,u)=>{const v=(p,q)=>p.map((n,i)=>n+(q[i]-n)*u),Q={};for(const p of PARTS)Q[p]=A[p].map((n,i)=>v(n,B[p][i]));Q.head=v(A.head,B.head);const un=n=>{const l=Math.hypot(...n)||1;return n.map(z=>z/l)};Q.look={f:un(v(A.look.f,B.look.f)),up:un(v(A.look.up,B.look.up))};return Q};
const wide=J=>{const X=PARTS.flatMap(p=>J[p].map(v=>v[0])).concat(J.head[0]);return[Math.min(...X),Math.max(...X)]};
// a movement from this gate and this colour, not one they have just done. In the Meeting room and in Industry they lean towards the movements that belong there
function choose(gate,hue,home){const ok=s=>s.gate===gate&&(pair||!M[s.id].figs),here=STEPS.filter(s=>ok(s)&&s.hue===hue),local=home?STEPS.filter(s=>ok(s)&&s.home===home):[];
  let p=local.length&&Math.random()<.5?local:here;const f=p.filter(s=>!recent.includes(s.id));if(f.length)p=f;else if(p.length>1)p=p.filter(s=>s.id!==recent[recent.length-1]);const s=p[Math.random()*p.length|0];recent.push(s.id);if(recent.length>4)recent.shift();return s}
// in Bee Breath the fingers rest over the eyes; art.js draws them once the hands are near
const veil=()=>cur.step.id==='bee-breath'?1:0;
function shot(){const m=M[cur.step.id],u=cur.t/m.d,h=cur.hue;
  if(m.figs&&pair){const F=[m.figs[0],m.figs[m.figs.length-1]],c=(F[0].x+F[1].x)/2,d=Math.abs(F[1].x-F[0].x),q=d&&d<26?26/d:Math.min(1,72/d);return F.map(f=>({J:place(solve(f.f(u+(f.lag||0))),(f.x-c)*q,0,f.flip?-1:1),u,x:(f.x-c)*q,y:0,f:f.flip?-1:1,c}))}
  const at=(v,x,y,f)=>({veil:veil(),J:place(solve(m.f(v)),x,y,f),u:v,x,y,f});if(!pair)return[at(u,0,0,1)];
  if(cur.low==null){let W=0,H=0;for(let i=0;i<8;i++){const J=solve(m.f(i/8)),[a,b]=wide(J);W=Math.max(W,b-a);H+=J.head[1]/8}cur.low=W>62&&H<58}
  // apart and in their own time · one echoes the other · facing, in a mirror · close, as one
  const[x,lag,fa,fb]=[[34,-.5,-1,1],[27,-.11,1,1],[27,0,1,-1],[18,0,1,1]][h],w=cur.low?x*.4:x;return[at(u,-w,cur.low?-5:0,fa),at(u+lag,w,cur.low?17:0,fb)]}
function update(dt,speed,gate,hue,two,home){let why=!cur||cur.gate!==gate||cur.hue!==hue;if(two!==pair){pair=two;if(cur){from=out;k=0;if(M[cur.step.id].figs)why=true}}
  if(!why&&cur.age>cur.len)why=true;if(held&&cur)why=false;/* no new movement while Opus's doors are closing, so the small dancer there has the same one */if(why){from=out.length?out:null;k=from?0:1;const step=choose(gate,hue,home),m=M[step.id];cur={step,gate,hue,t:0,age:0,len:lim(2.3*m.d,12,24)};tell(step,hue)}
  const v=dt*speed*TEMPO[hue];cur.t+=v;cur.age+=dt*Math.min(1,speed);k=Math.min(1,k+dt/1.3);const now=shot(),e=k*k*(3-2*k);out=k<1&&from?now.map((n,i)=>({...n,veil:from[i]?(from[i].veil||0)*(1-e)+(n.veil||0)*e:n.veil,J:from[i]?blend(from[i].J,n.J,e):n.J,fade:from[i]?1:e})):now;return out}
// one still picture of a movement, for thumbnails and print
function pose(step,hue,u,two=true){pair=two;cur={step,gate:step.gate,hue,t:u*M[step.id].d,age:0,len:99};k=1;return out=shot()}
// a movement borrowed for one drawing, leaving their own dance as it was
function lend(step,t,hue,fn){const was=[cur,out,from,k,pair];pair=true;cur={step,gate:step.gate,hue,t:t*TEMPO[hue],age:0,len:99};from=null;k=1;out=shot();fn();[cur,out,from,k,pair]=was}
// their own dance from now on, already t seconds in: where Opus left off
function adopt(step,t,hue){if(M[step.id].figs&&!pair)return;if(cur?.step===step){cur.age=0;return}recent.push(step.id);if(recent.length>4)recent.shift();cur={step,gate:step.gate,hue,t:t*TEMPO[hue],age:0,len:lim(2.3*M[step.id].d,12,24)};from=null;k=1;out=shot();tell(step,hue)}
return{lend,adopt,hold(v){held=v},pose,update,list:()=>out,now:()=>cur,solid:()=>k,wide,on(f){tell=f},pair:()=>pair}})();
