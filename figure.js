// The figure: a pose is a few points and angles (degrees: 0 right, 90 up).
// p pelvis · t [lower, upper] spine · h head · L R feet · a b arms [upper, fore] · A B hands (when they must reach a place)
// w shoulder width (1 front, 0 side) · yaw turns the body · ts shortens a spine that folds toward you · nz which way the nose points
const rad=Math.PI/180, TAU=Math.PI*2;
const S=u=>Math.sin(TAU*u), C=u=>Math.cos(TAU*u), clamp=(x,a,b)=>Math.max(a,Math.min(b,x)), mix=(a,b,k)=>a+(b-a)*k;
const smooth=u=>{u=clamp(u,0,1);return u*u*(3-2*u)}, frac=u=>u-Math.floor(u);
const at=(p,ang,d)=>[p[0]+Math.cos(ang*rad)*d,p[1]+Math.sin(ang*rad)*d];
const FRONT={p:[0,43],t:[90,90],L:[-9,0],R:[9,0],a:[-108,-97],b:[-72,-83],w:1,yaw:0,ts:1,nz:0,kL:-1,kR:1,kA:-1,kB:1,fL:180,fR:0};
const SIDE={p:[0,43],t:[88,90],L:[-5,0],R:[5,0],a:[-98,-86],b:[-84,-74],w:0,yaw:0,ts:1,nz:1,kL:1,kR:1,kA:-1,kB:-1,fL:0,fR:0};
const n=o=>({...FRONT,...o}), s=o=>({...SIDE,...o});
const ANG=new Set(['t','h','a','b','fL','fR','gL','gR','yaw']);
// the same pose seen in a mirror
const mir=o=>{const f=x=>180-x,F=v=>v&&v.map(f),X=v=>v&&[-v[0],v[1]],q={...o,p:X(o.p),t:F(o.t),L:X(o.R),R:X(o.L),a:F(o.b),b:F(o.a),fL:f(o.fR),fR:f(o.fL),kL:-o.kR,kR:-o.kL,kA:-o.kB,kB:-o.kA,yaw:-o.yaw,nz:-o.nz};
  if(o.h!=null)q.h=f(o.h); delete q.A;delete q.B;delete q.gL;delete q.gR; if(o.A)q.B=X(o.A); if(o.B)q.A=X(o.B); if(o.gL)q.gR=F(o.gL); if(o.gR)q.gL=F(o.gR); return q};
// keyframes to motion. flow: smooth, and still at each turning point, so nothing overshoots. hit: arrive fast, then hold.
function seq(keys,mode='flow',snap=.32){
  const N=keys.length, near=(x,r)=>x-360*Math.round((x-r)/360);
  keys=keys.map(k=>k.h==null?{...k,h:k.t[1]}:k);
  // where only some keys say where a hand must be, work out the rest from their angles
  for(const[K,j]of[['A','a'],['B','b']])if(keys.some(k=>k[K]))keys=keys.map(k=>k[K]?k:{...k,[K]:solve({...k,yaw:0})[j][2]});
  const one=(g,ang,i,u)=>{let b=g(i),a=g((i+N-1)%N),c=g((i+1)%N),d=g((i+2)%N);
    if(ang){a=near(a,b);c=near(c,b);d=near(d,c)}
    if(mode==='hit'){return mix(b,c,smooth(u/(snap*1.4)))}
    const m=(x,y,z)=>{const l=y-x,r=z-y;return l*r<=0?0:2*l*r/(l+r)}, m0=m(a,b,c), m1=m(b,c,d), u2=u*u,u3=u2*u;
    return (2*u3-3*u2+1)*b+(u3-2*u2+u)*m0+(-2*u3+3*u2)*c+(u3-u2)*m1};
  return u=>{const x=frac(u)*N,i=Math.floor(x)%N,k=x-Math.floor(x),o={};
    for(const key in keys[i]){const v=keys[i][key],ang=ANG.has(key);
      o[key]=Array.isArray(v)?v.map((_,j)=>one(q=>keys[q][key][j],ang,i,k)):typeof v==='number'?one(q=>keys[q][key],ang,i,k):v}
    return o}}
function reach(from,to,l,k){ // two-bone joint: the bend side is fixed, so knees never flip
  const dx=to[0]-from[0],dy=to[1]-from[1],d0=Math.hypot(dx,dy)||1e-6,d=Math.min(d0,2*l-.02),x=dx/d0,y=dy/d0,h=Math.sqrt(l*l-d*d/4),end=[from[0]+x*d,from[1]+y*d];
  return [[from[0]+x*d/2-y*h*k,from[1]+y*d/2+x*h*k],end,d0-d]}
// which way an elbow bends, facing you: out to the side when the hand is low or across the body, down and out when it is high
function elbow(sh,to,right){let f=Math.atan2(to[1]-sh[1],(to[0]-sh[0])*(right?1:-1))/rad;const t=f>150?clamp((f-160)/20,-1,1):clamp((-40-f)/38,-1,1);return right?t:-t}
// small 3D helpers. x right, y up, z towards you
const V={add:(a,b,k=1)=>[a[0]+b[0]*k,a[1]+b[1]*k,a[2]+b[2]*k],sub:(a,b)=>[a[0]-b[0],a[1]-b[1],a[2]-b[2]],dot:(a,b)=>a[0]*b[0]+a[1]*b[1]+a[2]*b[2],len:a=>Math.hypot(...a),unit:a=>{const l=Math.hypot(...a)||1e-6;return[a[0]/l,a[1]/l,a[2]/l]},cross:(a,b)=>[a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]};
const spinY=(v,d)=>{const c=Math.cos(d*rad),s=Math.sin(d*rad);return[v[0]*c+v[2]*s,v[1],v[2]*c-v[0]*s]};
// where a head looks, from a pose. Side poses look along the page (nz -1: rolled on to the front); front poses look at you, and nz turns the head
function looks(o){const h=(o.h==null?o.t[1]:o.h)*rad,up=[Math.cos(h),Math.sin(h),0];let f;
  if(o.w<.5){const roll=clamp(-o.nz,0,1)*Math.PI;f=[Math.sin(h)*Math.cos(roll),-Math.cos(h)*Math.cos(roll),Math.sin(roll)]}
  else{f=spinY([0,0,1],90*o.nz);f=V.unit(V.add(f,up,-V.dot(f,up)))}
  return{f,up}}
// the one face every figure has: a nose, and an eye each side above it. hd is the middle of the head, f and up are as seen
function drawFace(c,hd,f,up,ink,bg){
  const r=V.cross(up,f),on=(x,y,d)=>V.add(hd,V.unit(V.add(V.add(f,r,x),up,y)),d),ns=on(0,-.12,7.6);
  c.fillStyle=ink;c.beginPath();c.arc(ns[0],ns[1],1.7,0,TAU);c.fill();c.beginPath();c.arc(hd[0],hd[1],7.6,0,TAU);c.fill();if(!bg)return;
  const spot=(v,rr,k,e)=>{const d=V.unit(V.sub(v,hd)),z=d[2];if(z<e)return;c.fillStyle=bg;c.globalAlpha=k*smooth((z-e)/.25);c.beginPath();c.ellipse(v[0],v[1],rr*Math.max(.35,z),rr,Math.atan2(d[1],d[0]),0,TAU);c.fill();c.globalAlpha=1}; // narrower towards the edge of the head
  spot(ns,1.15,.45,.55);for(const x of[-.46,.46])spot(on(x,.24,6.3),1.35,1,.05)}
function solve(o){
  o={...o,p:[o.p[0],o.p[1]+(o.gL?0:2.7*smooth((o.p[1]-20)/12))]}; // hips ride above the ankle, not the floor
  const T=o.t,ts=o.ts,mid=at(o.p,T[0],17*ts),nk=at(mid,T[1],17*ts),hd=at(nk,o.h==null?T[1]:o.h,13),base=at(nk,T[1]+180,3),J={over:0};
  const sh=(g,W)=>at(base,T[1]-90,g*W*o.w), hip=g=>at(o.p,T[0]-90,g*4.5*o.w);
  const arm=(sh,ang,to,k)=>{if(to){const[e,h]=reach(sh,to,15.5,k);return[sh,e,h]}const e=at(sh,ang[0],16);return[sh,e,at(e,ang[1],15)]};
  const leg=(hp,ft,k,g,toe)=>{let kn,f;if(g){kn=at(hp,g[0],22);f=at(kn,g[1],22)}else{const r=reach(hp,[ft[0],ft[1]+2.7],22,k);kn=r[0];f=r[1];J.over=Math.max(J.over,r[2])}return[hp,kn,f,at(f,toe,6)]};
  J.a=arm(sh(-1,7),o.a,o.A,o.w>.5&&o.A&&!o.fix?elbow(sh(-1,7),o.A,0):o.kA);J.b=arm(sh(1,7),o.b,o.B,o.w>.5&&o.B&&!o.fix?elbow(sh(1,7),o.B,1):o.kB);
  J.l=leg(hip(-1),o.L,o.kL,o.gL,o.fL);J.r=leg(hip(1),o.R,o.kR,o.gR,o.fR);
  for(const k of['a','b'])if(J[k][2][1]<2)J[k][2]=[J[k][2][0],2];
  J.spine=[o.p,at(o.p,T[0],11*ts),at(nk,T[1]+180,11*ts),nk];J.head=hd;J.look=looks(o);
  if(o.yaw){const c=Math.cos(o.yaw*rad),f=q=>[o.p[0]+(q[0]-o.p[0])*c,q[1]];for(const k of['a','b','l','r','spine'])J[k]=J[k].map(f);J.head=f(J.head);J.look={f:spinY(J.look.f,o.yaw),up:spinY(J.look.up,o.yaw)}}
  return J}
// body, shoulders and neck in one piece. S the spine, A B the shoulders, H the head, all as seen. The shoulders slope up into the neck
function trunk(c,S,A,B,H){
  const m=[(A[0]+B[0])/2,(A[1]+B[1])/2],n=[H[0]-m[0],H[1]-m[1]],up=k=>[m[0]+n[0]*k,m[1]+n[1]*k],top=up(.3),nk=up(.62);
  c.lineCap=c.lineJoin='round';c.lineWidth=9;c.beginPath();c.moveTo(S[0][0],S[0][1]);c.bezierCurveTo(S[1][0],S[1][1],S[2][0],S[2][1],m[0],m[1]);c.stroke();
  c.lineWidth=4.4;const l=Math.hypot(...n)||1,q=[-n[1]/l*2.2,n[0]/l*2.2]; // from the side the shoulders are hidden, so the body itself narrows into the neck
  for(const[a,b]of[[A,B],[[m[0]+q[0],m[1]+q[1]],[m[0]-q[0],m[1]-q[1]]]]){c.beginPath();c.moveTo(a[0],a[1]);c.lineTo(top[0],top[1]);c.lineTo(b[0],b[1]);c.closePath();c.fill();c.stroke()}
  c.lineWidth=5.6;c.beginPath();c.moveTo(m[0],m[1]);c.lineTo(nk[0],nk[1]);c.stroke()}
function drawFigure(c,J,ink,bg){
  c.strokeStyle=c.fillStyle=ink;c.lineCap=c.lineJoin='round';
  const line=(q,w)=>{c.lineWidth=w;c.beginPath();q.forEach((z,i)=>i?c.lineTo(z[0],z[1]):c.moveTo(z[0],z[1]));c.stroke()};
  line(J.l,5.4);line(J.r,5.4);line(J.a,4.4);line(J.b,4.4);
  trunk(c,J.spine,J.a[0],J.b[0],J.head);
  drawFace(c,[J.head[0],J.head[1],0],J.look.f,J.look.up,ink,bg)}
const pose=(f,v)=>f.solid?f.solid(v):solve(f.f(v)); // a movement written only in 3D gives its own
const TRAIL={L:J=>J.a[2],R:J=>J.b[2],P:J=>J.spine[0],H:J=>J.head,F:J=>J.r[2],G:J=>J.l[2]};
// one frame of a movement, u in turns of its loop
function drawMove(c,m,u,o){ // o: w,h px · ink · mark · bg, the colour behind · mirror · still
  if(m.people)return drawTurn(c,m,u,{...o,turn:0,flat:1});
  const wide=m.figs?172:124, k=Math.min(o.w/wide,o.h/134);
  c.save();c.translate(o.w/2,o.h-(o.h-k*134)/2-k*13);c.scale(k*(o.mirror?-1:1),-k);if(m.slope)c.rotate(m.slope*rad); // uphill, in degrees
  c.lineCap='round';c.strokeStyle=o.mark;c.globalAlpha=.55;c.lineWidth=1.2;c.beginPath();
  const W=wide/2-6; if(m.go){const off=frac(u*m.go/18)*18;for(let x=-W-off;x<W;x+=18){const a=Math.max(x,-W),b=Math.min(x+10,W);if(b>a){c.moveTo(a,-.6);c.lineTo(b,-.6)}}}else{c.moveTo(-W,-.6);c.lineTo(W,-.6)}if(m.floor!==0)c.stroke();c.globalAlpha=1;
  if(m.back)m.back(c,u,o);
  for(const f of m.figs||(m.one=m.one||[{f:m.f,solid:m.solid,x:0}])){c.save();c.translate(f.x,0);if(f.flip)c.scale(-1,1);const v=u+(f.lag||0),J=pose(f,v);
    const tr=f.tr==null?m.tr:f.tr, len=m.len||.16;
    if(tr)for(const key of tr){const N=30;let prev=null;c.strokeStyle=o.mark;c.lineCap='butt'; // a fading trace of where a hand, foot or head has been; the hips' path is drawn on the floor
      if(key==='P'&&f.mid==null){let y=0;for(let i=0;i<24;i++)y+=pose(f,i/24).spine[0][1]/24;f.mid=y}
      for(let i=N;i>=0;i--){let z=TRAIL[key](i?pose(f,v-len*i/N):J);if(key==='P')z=[z[0]*1.5,-7+(z[1]-f.mid)*.9];if(prev){c.globalAlpha=.8*(1-i/N)+.04;c.lineWidth=1+2.2*(1-i/N);c.beginPath();c.moveTo(prev[0],prev[1]);c.lineTo(z[0],z[1]);c.stroke()}prev=z}c.globalAlpha=1}
    drawFigure(c,J,o.ink,o.bg);c.restore()}
  if(m.front)m.front(c,u,o);
  c.restore()}
