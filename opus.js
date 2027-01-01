// Magnum Opus: a walk through the twelve gates, each with a feeling beside it. Only the wheel shows here, not the glass.
// The feelings, their colours and the four responses are from John's Emotions & Value Wheel, as on his page The Twelve Gates. The pairings are this game's own
const FEELS=[['Pride','judged','#f5824d'],['Vigilance','stressed','#f0e442'],['Anger','frustrated','#83e828'],['Fear','anxious','#1fc735'],['Sorrow','hurt','#22a080'],['Weary','numb','#20638c'],['Shame','not good enough','#1f2f8f'],['Curiosity','self-conscious','#411f9f'],['Hope','vulnerable','#8a20c4'],['Love','cared for','#e826e0'],['Joy','relieved','#f23fa8'],['Happiness','calm','#f94f6d']];
// three feelings each, in turn: name, what it does, a kind word, colour
const RESPONSES=[['Fight','break open','Pause. Walk it off.','#f0e03c'],['Flight','go down','It’s OK to rest.','#2b9078'],['Freeze','feed and wait','Be kind to yourself. Choose one small step.','#43278f'],['Flock','give it away','Reach out to one person.','#e8349c']];
// each order says which feeling stands at each of the twelve gates
const ORDERS=[
 {id:'wheel',name:'The wheel',at:[0,1,2,3,4,5,6,7,8,9,10,11],say:'The feelings in their own order, from Pride round to Happiness.'},
 {id:'dance',name:'The dance',at:[2,5,1,9,4,3,6,7,10,0,8,11],say:'The feeling nearest to what the faeries do at each gate.'},
 {id:'gold',name:'Lead to gold',at:[6,5,4,3,2,1,0,7,8,9,10,11],say:'The heaviest first, then lighter and lighter.'},
 {id:'colours',name:'Four colours',at:[3,4,5,6,7,8,0,1,2,9,10,11],say:'Flight for Nigredo, Freeze for Albedo, Fight for Citrinitas, Flock for Rubedo.'},
 {id:'rounds',name:'Three rounds',at:[0,3,6,9,1,4,7,10,2,5,8,11],say:'All four responses, three times over. Four gates make a small round.'}];
// a line for every gate and feeling that meet: 'gate-feeling'
const PAIRS={'0-0':'What was puffed up burns down to what is true.','1-1':'The guard softens at the edges.','2-2':'This is mine to carry. That is not.','3-3':'Once joined, there is something to lose.','4-4':'Leave it be. Grief does its own work.','5-5':'Set hard and heavy. Nothing more to do today.','6-6':'Fed, a little at a time, and kindly.','7-7':'Something lifts, and looks about.','8-8':'New life, working where no one sees.','9-9':'Opened as wide as it will go.','10-10':'Shared, and there is more of it.','11-11':'What it touches turns to gold.',
 '0-2':'Stamp it hot. It burns off cleaner than you’d think.','1-5':'Go soft, and let the floor hold you up.','2-1':'Look all round. Tell this from that.','3-9':'Two by two. Joined, and still two.','5-3':'Gone still, like frost. It thaws in its own time.','8-10':'Something has started to giggle.','9-0':'Take up room. You’re allowed to be seen.','10-8':'The same small step, again and again, on trust.',
 '0-6':'The heaviest thing goes in the fire. You don’t.','2-4':'Some of it is lost. Some of it stays with you.','4-2':'Let it sink and cool. It’ll make good soil.','5-1':'Standing guard, standing still. The watch can change.','6-0':'Pride needs feeding too, in small helpings.',
 '0-3':'Shake, and get warm. Fear has somewhere to go.','1-4':'Tears are a kind of solution.','2-5':'Put down what was never yours to carry.','3-6':'Somebody sits down beside it, and stays.','4-7':'Lift the leaves. Something is busy under there.','5-8':'A bud, holding its shape through the frost.','7-1':'From higher up you can see further, and breathe.','8-2':'It’s bubbling. Leave the lid loose.',
 '1-3':'Fear goes wobbly at the edges, and so may you.','2-6':'You did a thing. You aren’t the thing.','4-1':'The watch is over. Lie down.','5-4':'Grief holds its shape for a while. Let it.','6-7':'One small taste, then another.','7-10':'Up it goes, with nothing to prove.','9-5':'Open wide, even if it’s only a yawn.'};

const Opus=(()=>{const $=i=>document.getElementById(i),D=Math.PI/180,esc=s=>s.replace(/&/g,'&amp;');
let order=ORDERS[0],gate=-1,act={},full=null,way=null;/* gate: -1 at the start, 12 after the last */
const feel=i=>FEELS[order.at[i]],resp=i=>RESPONSES[order.at[i]/3|0],line=i=>PAIRS[i+'-'+order.at[i]];
// a paler tint of the feeling's own colour, for words on the dark panel
const tint=h=>{const c=[1,3,5].map(i=>parseInt(h.slice(i,i+2),16)),l=(.299*c[0]+.587*c[1]+.114*c[2])/255,k=Math.max(0,Math.min(.62,(.72-l)*1.1));return`rgb(${c.map(v=>Math.round(v+(255-v)*k))})`};

// ---- the wheel, drawn once for each change, and quite still
const P=(r,a)=>{const t=(a-90)*D;return(r*Math.cos(t)).toFixed(2)+' '+(r*Math.sin(t)).toFixed(2)};
const wedge=(r0,r1,a0,a1)=>`M${P(r0,a0)}L${P(r1,a0)}A${r1} ${r1} 0 0 1 ${P(r1,a1)}L${P(r0,a1)}A${r0} ${r0} 0 0 0 ${P(r0,a0)}Z`;
let n=0;function arc(r,a0,a1,text,size,fill,cls=''){const low=(a0+a1)/2>90&&(a0+a1)/2<270,q=low?r+size*.34:r-size*.34,id='oa'+n++;return`<path id="${id}" fill="none" d="M${P(q,low?a1:a0)}A${q} ${q} 0 0 ${low?0:1} ${P(q,low?a0:a1)}"/><text class="${cls}" font-size="${size}" fill="${fill}" text-anchor="middle"><textPath href="#${id}" startOffset="50%">${text}</textPath></text>`}
// in lines of about the same length
function wrap(s){const k=lay(s,23).length;let w=10;while(lay(s,w).length>k)w++;return lay(s,w)}
function lay(s,w){const out=[''];for(const q of s.split(' ')){const l=out.at(-1);if(l&&(l+' '+q).length>w)out.push(q);else out[out.length-1]=l?l+' '+q:q}return out}
function wheel(){n=0;/* the quarters stand upright, as on the page */const A=i=>[i*30,i*30+30],NIGHT='#1a1348',EDGE='#120c38',GOLD='#e9c46a';let s='';
  // neighbours with the same response join up, so the pattern of the four can be seen
  for(let i=0;i<12;){let j=i+1;while(j<12&&resp(j)===resp(i))j++;const q=resp(i),k=j-i,a=A(i)[0],b=A(j-1)[1],ink=q[0]==='Fight'?'#222':'#fff';s+=`<path d="${wedge(60,172,a,b)}" fill="${q[3]}" stroke="${EDGE}" stroke-width="3"/>`+arc(k>2?134:k>1?130:138,a,b,q[0],k>2?31:k>1?28:22,ink,'b')+(full&&k>2?arc(97,a,b,q[1],17,ink):'');i=j}
  for(let i=0;i<12;i++){const[a,b]=A(i),f=feel(i),now=i===gate;
    s+=`<g data-gate="${i}"><path d="${wedge(172,262,a,b)}" fill="${f[2]}" stroke="${EDGE}" stroke-width="3"/>${arc(217,a,b,f[0],23,[5,6,7,8].includes(order.at[i])?'#fff':'#1c1638','b')}<path d="${wedge(262,318,a,b)}" fill="${now?'#f4cf76':NIGHT}" stroke="${GOLD}" stroke-width="2"/>${arc(full?281:290,a,b,GATES[i].name,21.5,now?'#1b1208':'#f0d489','b')}${full?arc(305,a,b,i+1,14,now?'#1b1208':'#f4dfa4'):''}</g>`}
  if(gate>=0&&gate<12)s+=`<path d="${wedge(172,318,...A(gate))}" fill="none" stroke="#fff" stroke-width="5" stroke-linejoin="round" pointer-events="none"/>`;
  s+=`<circle r="57" fill="#f4f0e6"/><text y="8" font-size="23" class="b" fill="#222" text-anchor="middle">Value</text>`;
  if(full)for(let i=0;i<12;i++){const L=wrap(line(i)),[x,y]=P(338,i*30+15).split(' ').map(Number),h=21,up=L.length-1,y0=i%11===0?y-up*h:i===5||i===6?y+14:i===1||i===10?y+4-up*h*.8:i===4||i===7?y+8-up*h*.2:y-up*h/2+6;s+=`<g data-gate="${i}">`+L.map((t,k)=>`<text x="${x}" y="${y0+k*h}" font-size="17" fill="${i===gate?'#fff':'#cfc3d8'}" class="${i===gate?'b':''}" text-anchor="${i<6?'start':'end'}">${esc(t)}</text>`).join('')+'</g>'}
  const o=$('owheel');o.setAttribute('viewBox',full?'-540 -368 1080 736':'-322 -322 644 644');o.innerHTML=s;o.setAttribute('aria-label',`The twelve gates, each with its feeling, in the order called ${order.name}: `+ORDERS[0].at.map(i=>`${GATES[i].name}, ${feel(i)[0]}`).join('; '))}

// ---- the words
const strip=o=>`linear-gradient(90deg,${o.at.map((f,i)=>`${FEELS[f][2]} ${i/.12}% ${(i+1)/.12}%`).join()})`;
function words(){const q=feel(gate),r=resp(gate),on=gate>=0&&gate<12;
  const pick=`<div class="ords" role="group" aria-label="The order of the feelings">${ORDERS.map(o=>`<button data-order="${o.id}" aria-pressed="${o===order}"><span>${o.name}</span><i style="background:${strip(o)}"></i></button>`).join('')}</div>`;
  const list=`<div class="olist"><h3>${order.name}</h3><p class="d">${order.say}</p>${GATES.map((g,i)=>`<button data-go="${i}" style="--c:${feel(i)[2]}" aria-pressed="${i===gate}"><b>${g.name}</b> <em style="color:${tint(feel(i)[2])}">${feel(i)[0].toLowerCase()}</em><small>${line(i)}</small></button>`).join('')}</div>`;
  $('opus').innerHTML=pick+(on?`<p class="ok">Gate ${gate+1} · ${r[0]}, ${r[1]}</p><h2>${GATES[gate].name} <em style="color:${tint(q[2])}">${q[0].toLowerCase()}, perhaps</em></h2><p class="ol">${line(gate)}</p><p class="ot">${r[2]}</p><div class="ogo"><button data-go="${gate-1}" aria-label="${gate?'The gate before':'Back to the start'}"><svg viewBox="0 0 24 24"><path d="M15 5l-7 7 7 7"/></svg></button><button id="ostay">Stay a while</button><button data-go="${gate+1}" class="on">${gate<11?'Next gate':'And then?'}</button></div><div id="oway" role="status"></div>${list}`
   :gate>11?`<p class="ok">After the twelfth gate</p><h2>That was the Great Work.</h2><p class="ol">Nothing has been finished, and nothing needed to be.</p><div class="ogo two"><button data-go="0">Go round again</button><button id="olet" class="on">Let go</button></div>${list}`
   :`<h2>Magnum Opus</h2><p class="ol">The Great Work: twelve gates, and no prize.</p><p class="d" id="osay">${order.say}</p><button class="obig" data-go="0">Begin at the top</button><p class="ok" style="margin-top:12px">Or start where you are. Which feels closest?</p><div class="opick">${FEELS.map((f,i)=>`<button data-go="${order.at.indexOf(i)}" style="--c:${f[2]}">${f[1][0].toUpperCase()+f[1].slice(1)}</button>`).join('')}</div>`)
   +`<p class="d" style="margin-top:18px">Feelings don’t come in order, and yours may be none of these. If today is heavy, ☰ has people to ring, under Looking after yourself.</p>`;way=null}
function show(){wheel();words()}
function go(i){gate=Math.max(-1,Math.min(12,i));if(gate>=0&&gate<12){Game.gate(gate);Sound.bell(gate)}show();$('panel').scrollTop=0}
// staying offers a way to dance it. The choosing is still the faeries'
function stay(){const a=STEPS.filter(s=>s.gate===gate&&s!==way);way=a[Math.random()*a.length|0];$('oway').innerHTML=`<div class="card"><p class="d">A way to dance it, if you like</p><h3>${way.name}</h3><p>${way.text}</p><p class="d">${GATES[gate].you}</p></div>`;Sound.bell(gate);$('oway').scrollIntoView({block:'nearest'})}
function click(ev){const b=ev.target.closest('button');if(!b)return;const d=b.dataset;
  if(d.order){order=ORDERS.find(o=>o.id===d.order);show();$('opus').querySelector(`[data-order=${d.order}]`).focus({preventScroll:true})}else if(d.go!=null)go(+d.go);else if(b.id==='ostay')stay();else if(b.id==='olet'){gate=-1;act.letGo()}}
// the lines go round the wheel where there's room for them, as on the page
function fit(){const s=$('stage'),w=s.clientWidth,h=s.clientHeight,f=w>=860&&h>=560&&w/h>1.1;if(f===full)return;full=f;$('opus').classList.toggle('full',f);wheel()}
function init(a){act=a;$('opus').addEventListener('click',click);$('owheel').addEventListener('click',ev=>{const g=ev.target.closest('[data-gate]');if(g)go(+g.dataset.gate)});new ResizeObserver(()=>{if(on())fit()}).observe($('stage'))}
const on=()=>document.body.dataset.tab==='opus';
return{init,on,go,turn:k=>go(gate+k),start(){gate=-1;show()},open(){fit();show()},state:()=>({order:order.id,gate,full})}})();
