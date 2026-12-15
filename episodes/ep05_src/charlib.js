// ---------- math ----------
const clamp=(x,a=0,b=1)=>Math.max(a,Math.min(b,x));
const lerp=(a,b,u)=>a+(b-a)*u;
const ease=u=>u<.5?2*u*u:1-Math.pow(-2*u+2,2)/2;
const eout=u=>1-Math.pow(1-u,3);
const seg=(t,a,b)=>clamp((t-a)/(b-a));
const S=Math.sin, C=Math.cos, PI=Math.PI;
const INK='#2b2824';
let UID=0;

// lip-sync from voice envelopes
function talk(ch,t){
  let v=0;
  for(const L of TL.lines){ if(L.ch!==ch) continue;
    const k=Math.floor((t-L.start)*TL.fps);
    if(k>=0&&k<L.env.length) v=Math.max(v,L.env[k]); }
  return v;
}

// ---------- shared parts ----------
function glove(x,y,r=34,rot=0){
  return `<g transform="translate(${x},${y}) rotate(${rot})"><ellipse rx="${r}" ry="${r*.88}" fill="#f8f7f2" stroke="#cfcac0" stroke-width="4"/>
  <path d="M${-r*.45},${-r*.05}h${r*.9}M${-r*.38},${r*.3}h${r*.76}" stroke="#cfcac0" stroke-width="3.5" stroke-linecap="round"/>
  <ellipse cx="${-r*.72}" cy="${-r*.38}" rx="${r*.32}" ry="${r*.46}" fill="#f8f7f2" stroke="#cfcac0" stroke-width="3.5"/></g>`;
}
function limb(x1,y1,x2,y2,bend,col=INK,w=16){
  const mx=(x1+x2)/2,my=(y1+y2)/2,dx=x2-x1,dy=y2-y1,l=Math.hypot(dx,dy)||1;
  const cx=mx-dy/l*bend, cy=my+dx/l*bend;
  return `<path d="M${x1},${y1}Q${cx},${cy} ${x2},${y2}" stroke="${col}" stroke-width="${w}" fill="none" stroke-linecap="round"/>`;
}
function sneaker(x,y,upper,sole,stroke){
  return `<g transform="translate(${x},${y})"><path d="M-62,10 Q-62,-30 -20,-32 L25,-32 Q62,-30 62,10 Z" fill="${upper}" stroke="${stroke}" stroke-width="4"/>
  <rect x="-62" y="6" width="124" height="16" rx="7" fill="${sole}"/></g>`;
}
function blob(x,y,fill,stroke){
  return `<g transform="translate(${x},${y})"><ellipse rx="70" ry="30" fill="${fill}" stroke="${stroke}" stroke-width="4"/><ellipse cx="-12" cy="-12" rx="34" ry="10" fill="#fff" opacity=".55"/></g>`;
}
function capTop(w,h,y){ // slanted white spray cap
  const x=w/2;
  return `<path d="M${-x},${y} L${-x},${y-h+20} Q${-x},${y-h} ${-x+22},${y-h-3} L${x-20},${y-h-16} Q${x},${y-h-18} ${x},${y-h+4} L${x},${y} Z" fill="url(#capG)" stroke="#c9d0d6" stroke-width="4"/>
  <circle cx="0" cy="${y-h*.6}" r="6" fill="#7d8a94"/>`;
}
function lavender(x,y,rot,s=1){
  let b='';
  for(let i=0;i<7;i++){const yy=-80-i*18, side=i%2?1:-1;
    b+=`<ellipse cx="${side*12}" cy="${yy}" rx="11" ry="17" transform="rotate(${side*25} ${side*12} ${yy})" fill="${i%3?'#9a7fd6':'#8a6cc9'}" stroke="#7a5cb8" stroke-width="2"/>`;}
  return `<g transform="translate(${x},${y}) rotate(${rot}) scale(${s})"><path d="M0,40 Q4,-60 0,-200" stroke="#5c8a46" stroke-width="7" fill="none" stroke-linecap="round"/>${b}<ellipse cx="0" cy="-205" rx="11" ry="17" fill="#9a7fd6" stroke="#7a5cb8" stroke-width="2"/></g>`;
}
function star(x,y,r,fill='#f6d36b'){
  let p='';for(let i=0;i<10;i++){const a=-PI/2+i*PI/5,rr=i%2?r*.45:r;p+=`${x+rr*C(a)},${y+rr*S(a)} `;}
  return `<polygon points="${p}" fill="${fill}"/>`;
}
function zzz(x,y,t,t0,col='#a9e4da',n=3){
  let o='';
  for(let i=0;i<n;i++){const u=((t-t0)*0.55+i/n)%1; if(t<t0) continue;
    const a=Math.min(1,u*4)*(1-u);
    o+=`<text x="${x+u*90+S(u*6)*10}" y="${y-u*220}" font-family="Inter" font-weight="800" font-size="${34+u*40}" fill="${col}" opacity="${a}">Z</text>`;}
  return o;
}

// ---------- heroes ----------
function heroBody(o){ // o: w,top,bot,grad,stroke,label,labelY,labelSize
  const id='c'+(UID++);
  return {id, svg:`<clipPath id="${id}"><rect x="${-o.w/2}" y="${o.top}" width="${o.w}" height="${o.bot-o.top}" rx="${o.w*.45}"/></clipPath>
  <rect x="${-o.w/2}" y="${o.top}" width="${o.w}" height="${o.bot-o.top}" rx="${o.w*.45}" fill="url(#${o.grad})" stroke="${o.stroke}" stroke-width="5"/>
  <rect x="${o.w/2-50}" y="${o.top+40}" width="15" height="${o.bot-o.top-110}" rx="8" fill="#fff" opacity=".22"/>
  <text x="0" y="0" transform="translate(${o.lx||-14},${o.labelY}) rotate(90)" font-family="Inter" font-weight="800" font-size="${o.labelSize}" letter-spacing="7" fill="#fff" text-anchor="middle">${o.label}</text>`};
}

function Buzz(s){ // s: x,y,sc,t,mouth,lookX,blink,handL,handR,jit,lean,mini,squash,dir
  const t=s.t, m=s.mouth||0, bl=s.blink||0;
  const hL=s.handL||{x:-185,y:-290}, hR=s.handR||{x:195,y:-640};
  const b=heroBody({w:210,top:-760,bot:-125,grad:'buzzG',stroke:'#c4920a',label:'ENERGY',labelY:-330,labelSize:44});
  const steam=[0,1].map(i=>{const ph=t*2+i*1.7;return `<path d="M${hR.x-10+i*22},${hR.y-95} q${8*S(ph)},-22 0,-44 q${-8*S(ph+1)},-22 0,-44" stroke="#c9b48a" stroke-width="5" fill="none" stroke-linecap="round" opacity="${.5+.3*S(ph)}"/>`}).join('');
  const cup=`<g transform="translate(${hR.x},${hR.y})"><path d="M-36,-78 L36,-78 L27,-22 L-27,-22 Z" fill="#fff" stroke="#cfcac0" stroke-width="4"/><path d="M34,-66 q26,0 22,20 q-3,15 -26,12" stroke="#cfcac0" stroke-width="6" fill="none"/><ellipse cx="0" cy="-76" rx="33" ry="8" fill="#6b3a1f"/></g>`;
  const mini=s.mini?`<g transform="translate(${hL.x},${hL.y-40}) rotate(${s.miniRot||0})"><rect x="-13" y="-55" width="26" height="70" rx="12" fill="url(#buzzG)" stroke="#c4920a" stroke-width="3"/><rect x="-11" y="-75" width="22" height="22" rx="4" fill="#eef1f3" stroke="#c9d0d6" stroke-width="2"/></g>`:'';
  const mo=-517, mb=mo+30+42*m;
  const mid='m'+(UID++);
  return `<g transform="translate(${s.x+(s.jit||0)},${s.y}) scale(${s.sc*(s.dir||1)},${s.sc}) rotate(${s.lean||0}) scale(${1/(s.squash||1)**.5},${s.squash||1})">
  <ellipse cx="0" cy="0" rx="190" ry="22" fill="#000" opacity=".16"/>
  ${(()=>{if(s.walk==null) return limb(-35,-130,-62,-35,-10)+limb(35,-130,62,-35,10)+sneaker(-62,-28,'#fff','#e5582c','#cfcac0')+sneaker(66,-28,'#fff','#e5582c','#cfcac0');const w=s.walk,lx=-20+55*Math.sin(w),ly=-28-28*Math.max(0,Math.cos(w)),rx=20-55*Math.sin(w),ry=-28-28*Math.max(0,-Math.cos(w));return limb(-30,-130,lx,ly-8,-10)+limb(30,-130,rx,ry-8,10)+sneaker(lx,ly,'#fff','#e5582c','#cfcac0')+sneaker(rx,ry,'#fff','#e5582c','#cfcac0')})()}
  ${limb(-100,-440,hL.x,hL.y,-60)}${limb(100,-430,hR.x,hR.y+25,50)}
  ${b.svg}
  <rect x="-107" y="-712" width="214" height="34" rx="12" fill="#e5582c"/><rect x="-107" y="-700" width="214" height="7" fill="#ffe2d4"/>
  ${capTop(176,150,-778)}<rect x="-104" y="-792" width="208" height="24" rx="9" fill="#fff" stroke="#cfcac0" stroke-width="4"/>
  ${[-1,1].map(d=>`<ellipse cx="${d*42}" cy="-582" rx="37" ry="${45*(1-bl)+2}" fill="#fff" stroke="${INK}" stroke-width="6"/>
     ${bl<.6?`<circle cx="${d*42+8+(s.lookX||0)}" cy="${-580+(s.lookY||0)}" r="15" fill="${INK}"/><circle cx="${d*42+13+(s.lookX||0)}" cy="-586" r="5" fill="#fff"/>`:''}
     <path d="M${d*75},${-640-(s.brow||0)} Q${d*45},${-664-(s.brow||0)} ${d*12},${-646-(s.brow||0)}" stroke="${INK}" stroke-width="10" fill="none" stroke-linecap="round"/>`).join('')}
  <clipPath id="${mid}"><path d="M-62,${mo} L62,${mo} Q0,${mb+25} -62,${mo} Z"/></clipPath>
  <path d="M-62,${mo} L62,${mo} Q0,${mb+25} -62,${mo} Z" fill="#5a1a14" stroke="${INK}" stroke-width="5" stroke-linejoin="round"/>
  <g clip-path="url(#${mid})"><rect x="-70" y="${mo}" width="140" height="11" fill="#fff"/><ellipse cx="0" cy="${mb+6}" rx="26" ry="13" fill="#e2675a"/></g>
  ${mini}
  ${glove(hL.x,hL.y,34,-10)}
  ${cup}${steam}${glove(hR.x,hR.y-10,34,10)}
  </g>`;
}

function Sage(s){ // x,y,sc,t,mouth,lid,armR,offer,glide
  const t=s.t,m=s.mouth||0,lid=s.lid==null?.5:s.lid;
  const hL={x:-150,y:-300}, hR=s.handR||{x:150,y:-300};
  const b=heroBody({w:210,top:-760,bot:-125,grad:'sageG',stroke:'#5b3fa0',label:'CALM',labelY:-360,labelSize:44});
  const eyes=[-1,1].map(d=>{const cx=d*42,cy=-582;
    const ly=cy-45+90*lid;
    return `<ellipse cx="${cx}" cy="${cy}" rx="37" ry="45" fill="#fff"/>
    <circle cx="${cx+4}" cy="${cy+16}" r="15" fill="${INK}"/><circle cx="${cx+9}" cy="${cy+10}" r="4.5" fill="#fff"/>
    <clipPath id="e${UID}${d+1}"><ellipse cx="${cx}" cy="${cy}" rx="37" ry="45"/></clipPath>
    <rect clip-path="url(#e${UID}${d+1})" x="${cx-40}" y="${cy-50}" width="80" height="${ly-cy+50}" fill="#9277dc"/>
    <path d="M${cx-38},${ly} L${cx+38},${ly}" stroke="${INK}" stroke-width="6" stroke-linecap="round"/>
    <ellipse cx="${cx}" cy="${cy}" rx="37" ry="45" fill="none" stroke="${INK}" stroke-width="6"/>
    <path d="M${d*78},-640 Q${d*45},-656 ${d*14},-642" stroke="#4a2d86" stroke-width="8" fill="none" stroke-linecap="round"/>`}).join('');UID++;
  const flower=s.offer?lavender(hR.x+5,hR.y-15,40,.95):lavender(hL.x+15,hL.y-10,-10,.95);
  return `<g transform="translate(${s.x},${s.y+(s.float||0)}) scale(${s.sc*(s.dir||1)},${s.sc})">
  <ellipse cx="0" cy="${-(s.float||0)/s.sc}" rx="190" ry="22" fill="#000" opacity=".14"/>
  ${limb(-30,-130,-55,-40,-8)}${limb(30,-130,55,-40,8)}
  ${blob(-70,-35,'#bfe8dd','#8fcfbf')}${blob(72,-35,'#bfe8dd','#8fcfbf')}
  ${limb(-100,-440,hL.x,hL.y,-55)}${limb(100,-440,hR.x,hR.y,s.offer?40:55)}
  ${b.svg}
  ${capTop(176,150,-778)}<rect x="-104" y="-792" width="208" height="24" rx="9" fill="#fff" stroke="#cfcac0" stroke-width="4"/>
  ${eyes}
  <ellipse cx="-68" cy="-512" rx="20" ry="12" fill="#e58fb6" opacity=".55"/><ellipse cx="68" cy="-512" rx="20" ry="12" fill="#e58fb6" opacity=".55"/>
  <path d="M-30,-505 Q0,${-485+6*m} 30,-505" stroke="${INK}" stroke-width="7" fill="${m>.15?'#3a1d4a':'none'}" stroke-linecap="round"/>
  ${s.offer?'':flower}${glove(hL.x,hL.y,34,-10)}
  ${s.offer?flower:''}${glove(hR.x,hR.y,34,10)}
  </g>`;
}

function Dozy(s){ // x,y,sc,t,mouth,eyes(0 closed..1 half),yawn,pillow(bool),headTilt
  const t=s.t,m=s.mouth||0,yw=s.yawn||0,eo=s.eyes||0;
  const b=heroBody({w:180,top:-505,bot:-125,grad:'dozyG',stroke:'#1f7f75',label:'SLEEP',labelY:-255,labelSize:40,lx:-10});
  const eyes=[-1,1].map(d=>{const cx=d*38,cy=-445;
    if(eo<.15) return `<path d="M${cx-24},${cy-4} Q${cx},${cy+18} ${cx+24},${cy-4}" stroke="${INK}" stroke-width="6" fill="none" stroke-linecap="round"/>`;
    return `<ellipse cx="${cx}" cy="${cy}" rx="22" ry="${8+12*eo}" fill="#fff" stroke="${INK}" stroke-width="5"/><circle cx="${cx}" cy="${cy+4}" r="7" fill="${INK}"/><path d="M${cx-24},${cy-6*eo} L${cx+24},${cy-6*eo}" stroke="${INK}" stroke-width="5"/>`;}).join('');
  const mr=Math.max(m*.9,yw);
  const pillow=s.pillow?`<g transform="translate(-95,-300) rotate(-8)"><rect x="-70" y="-50" width="140" height="100" rx="30" fill="#f1ecfc" stroke="#c7bde6" stroke-width="5"/><path d="M-40,-20 a22,22 0 1 0 14,34 a17,17 0 1 1 -14,-34Z" fill="#f6d36b"/></g>`:'';
  return `<g transform="translate(${s.x},${s.y}) scale(${s.sc*(s.dir||1)},${s.sc}) rotate(${s.tilt||0} 0 -300)">
  ${s.noShadow?'':`<ellipse cx="0" cy="0" rx="160" ry="20" fill="#000" opacity=".2"/>`}
  ${limb(-28,-130,-55,-40,-8)}${limb(28,-130,55,-40,8)}
  ${blob(-62,-35,'#a9e4da','#7fcfc1')}${blob(64,-35,'#a9e4da','#7fcfc1')}
  ${limb(-85,-290,-110,-290,-30)}${limb(85,-290,150,-200,40)}
  ${b.svg}
  <rect x="-75" y="-575" width="150" height="58" fill="url(#capG)" stroke="#c9d0d6" stroke-width="4"/>
  <rect x="-92" y="-522" width="184" height="22" rx="8" fill="#fff" stroke="#cfcac0" stroke-width="4"/>
  <path d="M-98,-592 C-95,-720 60,-765 150,-695 C180,-670 195,-645 200,-612 L110,-600 Z" fill="#1f5f75" stroke="#16485a" stroke-width="5"/>
  ${star(-5,-668,20)}${star(95,-650,13)}
  <rect x="-102" y="-618" width="204" height="42" rx="21" fill="#f1ecfc" stroke="#c7bde6" stroke-width="5"/>
  <circle cx="${205+4*S(t*2)}" cy="-602" r="27" fill="#f1ecfc" stroke="#c7bde6" stroke-width="5"/>
  <path d="M-62,-478 Q-40,-490 -16,-480 M16,-480 Q40,-490 62,-478" stroke="#1b4f4a" stroke-width="6" fill="none" stroke-linecap="round"/>
  ${eyes}
  <ellipse cx="-62" cy="-410" rx="17" ry="10" fill="#8aa" opacity=".6"/><ellipse cx="62" cy="-410" rx="17" ry="10" fill="#8aa" opacity=".6"/>
  <ellipse cx="0" cy="-392" rx="${9+16*mr}" ry="${11+22*mr}" fill="#3a1d2a"/>
  ${pillow}${glove(-110,-290,30,-10)}${glove(150,-200,30,10)}
  </g>`;
}

// ---------- villains ----------
function Ciggy(s){ // x,y,sc,t,mouth,cough,offer,asleep,lookX,dir
  const t=s.t,m=s.mouth||0,cg=s.cough||0;
  const tilt=6+1.6*S(t*1.3)+cg*4*S(t*40);
  const hR=s.offer?{x:210,y:-470}:(s.cupMouth?{x:85,y:-520}:{x:115,y:-560});
  const smoke=`<path d="M0,-850 q${-30+10*S(t*2)},-40 0,-80 q${30+10*S(t*2+1)},-40 0,-85 q-20,-25 -5,-55" stroke="#6f6a66" stroke-width="15" fill="none" stroke-linecap="round" opacity=".85"/>
  <path d="M40,-865 q${18+6*S(t*2.4)},-30 0,-62 q-14,-18 -3,-40" stroke="#6f6a66" stroke-width="11" fill="none" stroke-linecap="round" opacity=".8"/>`;
  const eyes=s.asleep?[-1,1].map(d=>`<path d="M${d*38-24},-652 Q${d*38},-632 ${d*38+24},-652" stroke="${INK}" stroke-width="6" fill="none" stroke-linecap="round"/>`).join(''):
   [-1,1].map(d=>{const cx=d*38,cy=-655;return `<ellipse cx="${cx}" cy="${cy}" rx="32" ry="37" fill="#f4edc9"/>
     <circle cx="${cx+(s.lookX||4)}" cy="${cy+10}" r="10" fill="${INK}"/>
     <path d="M${cx+d*14},${cy+12} l${d*14},-5 M${cx+d*14},${cy+20} l${d*14},4" stroke="#d6452f" stroke-width="2.5"/>
     <clipPath id="g${UID}${d+1}"><ellipse cx="${cx}" cy="${cy}" rx="32" ry="37"/></clipPath>
     <rect clip-path="url(#g${UID}${d+1})" x="${cx-35}" y="${cy-40}" width="70" height="${32-cg*8}" fill="#e6dec2"/>
     <path d="M${cx-33},${cy-8-cg*8} L${cx+33},${cy-8-cg*8}" stroke="${INK}" stroke-width="5"/>
     <ellipse cx="${cx}" cy="${cy}" rx="32" ry="37" fill="none" stroke="${INK}" stroke-width="5"/>`}).join('');UID++;
  const bags=[-1,1].map(d=>`<path d="M${d*38-26},-608 Q${d*38},-592 ${d*38+26},-608 M${d*38-20},-596 Q${d*38},-584 ${d*38+20},-596" stroke="#8a6aa0" stroke-width="4" fill="none" stroke-linecap="round"/>`).join('');
  const mouth=s.asleep?`<path d="M-22,-560 Q0,-540 22,-560" stroke="${INK}" stroke-width="6" fill="none" stroke-linecap="round"/>`:
    `<ellipse cx="0" cy="-555" rx="${17+6*Math.max(m,cg)}" ry="${12+16*Math.max(m,cg)}" fill="#3d1f1a" stroke="#2a1512" stroke-width="3"/>`;
  const pack=s.offer?`<g transform="translate(${hR.x+10},${hR.y-55}) rotate(8)"><rect x="-24" y="-38" width="48" height="66" rx="4" fill="#d9d2c4" stroke="#8a7f6e" stroke-width="3"/><rect x="-24" y="-38" width="48" height="20" fill="#b8402e"/><rect x="-14" y="-52" width="9" height="20" fill="#efe7d0"/><rect x="-2" y="-56" width="9" height="24" fill="#efe7d0"/><rect x="-14" y="-52" width="9" height="7" fill="#d89048"/><rect x="-2" y="-56" width="9" height="7" fill="#d89048"/></g>`:'';
  return `<g transform="translate(${s.x},${s.y}) scale(${s.sc*(s.dir||1)},${s.sc})">
  <ellipse cx="0" cy="0" rx="190" ry="22" fill="#000" opacity=".2"/>
  ${limb(-150,-300,-168,0,4,'#6b4a2e',11)}
  ${limb(-30,-120,-40,-28,8,'#8f8882',16)}${limb(30,-120,55,-28,-12,'#8f8882',16)}
  <path d="M-95,-2 Q-95,-40 -45,-40 L10,-42 Q20,-20 15,4 Z" fill="#5a4535" stroke="#3e2f24" stroke-width="4"/>
  <path d="M15,-4 Q15,-48 60,-46 L95,-44 Q118,-40 112,0 Z" fill="#5a4535" stroke="#3e2f24" stroke-width="4"/>
  <g transform="rotate(${tilt} 0 -120)">
   ${limb(-70,-470,-150,-310,40,'#8f8882',15)}${limb(70,-470,hR.x,hR.y,s.offer?-30:-70,'#8f8882',15)}
   ${s.asleep?'':smoke}
   <rect x="-78" y="-800" width="156" height="480" fill="url(#cigG)" stroke="#a99a70" stroke-width="4"/>
   <path d="M-78,-326 L78,-326 L78,-136 Q78,-120 62,-120 L-62,-120 Q-78,-120 -78,-136 Z" fill="url(#filG)" stroke="#a8692c" stroke-width="4"/>
   <rect x="-78" y="-332" width="156" height="12" fill="#f3ead2"/>
   ${[[-30,-290],[25,-270],[-40,-215],[40,-200],[-10,-160],[50,-150]].map(p=>`<circle cx="${p[0]}" cy="${p[1]}" r="4" fill="#a8692c"/>`).join('')}
   <rect x="-80" y="-812" width="160" height="7" fill="#f2a33a"/><rect x="-80" y="-818" width="160" height="6" fill="#e5532d"/>
   <path d="M-80,-818 L-80,-848 L-55,-866 L-30,-846 L-5,-870 L25,-850 L50,-872 L80,-858 L80,-818 Z" fill="#8a8580" stroke="#6d6863" stroke-width="4"/>
   <ellipse cx="32" cy="-748" rx="24" ry="17" fill="#bfae84" opacity=".8"/><ellipse cx="-42" cy="-430" rx="19" ry="28" fill="#bfae84" opacity=".8"/><ellipse cx="38" cy="-385" rx="14" ry="10" fill="#bfae84" opacity=".8"/>
   <rect x="-55" y="-770" width="9" height="9" fill="#8a8580"/>
   ${s.asleep?'':`<path d="M-70,-706 Q-42,-728 -14,-708" stroke="#4a3a30" stroke-width="8" fill="none" stroke-linecap="round"/><path d="M12,-714 Q42,-736 70,-712" stroke="#4a3a30" stroke-width="8" fill="none" stroke-linecap="round"/>`}
   ${eyes}${bags}${mouth}
   ${s.pillowOn?`<g transform="translate(0,-880) rotate(-14)"><rect x="-75" y="-50" width="150" height="100" rx="30" fill="#f1ecfc" stroke="#c7bde6" stroke-width="5"/><path d="M-40,-20 a22,22 0 1 0 14,34 a17,17 0 1 1 -14,-34Z" fill="#f6d36b"/></g>`:''}
   <path d="M-150,-300 Q-150,-350 -118,-346 Q-100,-342 -104,-318" stroke="#6b4a2e" stroke-width="11" fill="none" stroke-linecap="round"/>
   ${glove(-150,-310,34,-8)}${pack}${glove(hR.x,hR.y,34,10)}
  </g></g>`;
}

function Puff(s){ // x,y,sc,t,mouth,dead,sit,batt,lash,smile
  const t=s.t,m=s.mouth||0,sit=s.sit||0,dead=s.dead||0;
  const lift=130*sit;
  const blink=(S(t*(dead?0:(6+8*(s.panic||0))))>0)?1:.25;
  const drops=[[-125,-600,0],[125,-680,.5],[135,-620,1.1]].map(([x,y,o])=>{const u=((t*.8+o)%1.4)/1.4;
    return `<path d="M${x},${y+u*80} q-10,18 0,26 q10,-8 0,-26Z" fill="#6cc3f0" opacity="${1-u}" transform="scale(1.4) translate(${-x*.29},${-(y+u*80)*.29})"/>`}).join('');
  const spiral=(cx,cy,r)=>{let d=`M${cx},${cy}`;const rot=t*6;for(let a=0;a<PI*5;a+=.3){const rr=r*a/(PI*5);d+=` L${cx+rr*C(a+rot)},${cy+rr*S(a+rot)}`}return d};
  const eyes=[-1,1].map(d=>{const cx=d*42,cy=-625;
    return `<circle cx="${cx}" cy="${cy}" r="36" fill="#fff" stroke="${INK}" stroke-width="5"/>`+
    (dead?`<path d="M${cx-16},${cy-16} L${cx+16},${cy+16} M${cx+16},${cy-16} L${cx-16},${cy+16}" stroke="${INK}" stroke-width="7" stroke-linecap="round"/>`:
     `<path d="${spiral(cx,cy,28)}" stroke="${INK}" stroke-width="4" fill="none"/>`)+
    (s.lash?`<path d="M${cx-24},${cy-28} l-8,-14 M${cx-6},${cy-35} l-2,-16 M${cx+12},${cy-33} l4,-15" stroke="${INK}" stroke-width="5" stroke-linecap="round"/>`:'')}).join('');
  const mouth=s.smile?`<path d="M-45,-510 Q0,-470 45,-510" stroke="${INK}" stroke-width="6" fill="${m>.15?'#3a1530':'none'}" stroke-linecap="round"/>`:
    (m>.12?`<path d="M-45,-510 q11,-12 22,0 t22,0 t22,0 t22,0 Q0,${-470+10*m} -45,-510Z" fill="#3a1530" stroke="${INK}" stroke-width="5"/>`:
    `<path d="M-45,-505 q11,-12 22,0 t22,0 t22,0 t22,0" stroke="${INK}" stroke-width="6" fill="none" stroke-linecap="round"/>`);
  const cloud=dead?'':[[0,-960,48],[55,-985,60],[110,-950,44],[160,-1000,28],[35,-920,36]].map(([x,y,r],i)=>`<circle cx="${x+4*S(t*1.5+i)}" cy="${y+3*S(t*2+i)}" r="${r*(1+.06*S(t*2.2+i))}" fill="#5f5468"/>`).join('');
  const legs=sit>0.5?`${limb(-35,-150+lift,-120,-14,-20,'#9a94a3',16)}${limb(35,-150+lift,120,-14,20,'#9a94a3',16)}
     <rect x="-178" y="-38" width="100" height="42" rx="21" fill="#8e8896" stroke="#6b6573" stroke-width="4"/><rect x="78" y="-38" width="100" height="42" rx="21" fill="#8e8896" stroke="#6b6573" stroke-width="4"/>`:
    `${limb(-35,-150,-55,-40,-20,'#9a94a3',16)}${limb(35,-150,55,-40,20,'#9a94a3',16)}
     <rect x="-110" y="-46" width="110" height="46" rx="23" fill="#8e8896" stroke="#6b6573" stroke-width="4"/><rect x="0" y="-46" width="110" height="46" rx="23" fill="#8e8896" stroke="#6b6573" stroke-width="4"/>`;
  return `<g transform="translate(${s.x},${s.y}) scale(${s.sc*(s.dir||1)},${s.sc})">
  <ellipse cx="0" cy="0" rx="190" ry="22" fill="#000" opacity=".2"/>
  ${legs}
  <g transform="translate(0,${lift}) rotate(${(s.sway!=null?s.sway:3*S(t*1.7))-14*sit} 0 -150)">
  ${limb(-100,-470,-80,-330,95,'#9a94a3',15)}${limb(100,-470,165,-270,-60,'#9a94a3',15)}
  ${cloud}
  <path d="M-62,-760 L-52,-870 Q-50,-884 -36,-884 L36,-884 Q50,-884 52,-870 L62,-760 Z" fill="#333238" stroke="#1e1d22" stroke-width="4"/>
  <path d="M-30,-870 L-36,-770" stroke="#555" stroke-width="8" stroke-linecap="round" opacity=".7"/>
  <rect x="-100" y="-765" width="200" height="615" rx="45" fill="url(#puffG)" stroke="#7d2e61" stroke-width="5"/>
  <rect x="52" y="-730" width="15" height="500" rx="8" fill="#fff" opacity=".2"/>
  <ellipse cx="0" cy="-560" rx="90" ry="102" fill="${dead?'#97a873':'#a6b97e'}"/>
  <path d="M-75,-695 Q-48,-715 -20,-700 M20,-700 Q48,-715 75,-695" stroke="#5a1b3f" stroke-width="7" fill="none" stroke-linecap="round"/>
  ${eyes}
  <path d="M-70,-575 Q-42,-560 -15,-575 M15,-575 Q42,-560 70,-575" stroke="#6f4a86" stroke-width="5" fill="none" stroke-linecap="round"/>
  ${mouth}
  ${s.smile?'':`<path d="M42,-505 L150,-552" stroke="#f3f3f3" stroke-width="13" stroke-linecap="round"/><path d="M50,-509 L118,-539" stroke="#e04848" stroke-width="5" stroke-linecap="round"/><circle cx="44" cy="-505" r="10" fill="#e04848"/>`}
  <rect x="-37" y="-330" width="70" height="38" rx="7" fill="none" stroke="#fff" stroke-width="5"/><rect x="34" y="-320" width="8" height="18" rx="2" fill="#fff"/>
  ${(s.batt||0)>0?`<rect x="-30" y="-323" width="${14*(s.batt)}" height="24" rx="3" fill="#ff4040" opacity="${(s.battBlink&&S(t*25)<0)?.2:1}"/>`:''}
  <circle cx="0" cy="-230" r="${dead?9:20}" fill="#ff4a4a" opacity="${dead?0:.3*blink}"/><circle cx="0" cy="-230" r="9" fill="${dead?'#5a2a3e':'#ff4a4a'}" opacity="${dead?1:blink}"/>
  ${dead?'':drops}
  ${glove(-80,-330,34,0)}${glove(165,-270,34,0)}
  </g></g>`;
}


const DEFS=`<defs>
<linearGradient id="buzzG"><stop offset="0" stop-color="#d79e06"/><stop offset=".45" stop-color="#ffd848"/><stop offset=".8" stop-color="#f0bb22"/><stop offset="1" stop-color="#d39a08"/></linearGradient>
<linearGradient id="sageG"><stop offset="0" stop-color="#7457c2"/><stop offset=".45" stop-color="#a98be8"/><stop offset="1" stop-color="#7356c0"/></linearGradient>
<linearGradient id="dozyG"><stop offset="0" stop-color="#2a9e91"/><stop offset=".45" stop-color="#6fdcc9"/><stop offset="1" stop-color="#2a9e91"/></linearGradient>
<linearGradient id="puffG"><stop offset="0" stop-color="#a8457f"/><stop offset=".45" stop-color="#da88bb"/><stop offset="1" stop-color="#9b3d75"/></linearGradient>
<linearGradient id="cigG"><stop offset="0" stop-color="#d2c7a6"/><stop offset=".4" stop-color="#f0e8d2"/><stop offset="1" stop-color="#cbbf9c"/></linearGradient>
<linearGradient id="filG"><stop offset="0" stop-color="#bd7432"/><stop offset=".5" stop-color="#e49d55"/><stop offset="1" stop-color="#b56b2b"/></linearGradient>
<linearGradient id="capG"><stop offset="0" stop-color="#dfe4e8"/><stop offset=".5" stop-color="#fbfcfc"/><stop offset="1" stop-color="#d3d9de"/></linearGradient>
<linearGradient id="skyG" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#b9a999"/><stop offset=".6" stop-color="#cdbba6"/><stop offset="1" stop-color="#d9c5ad"/></linearGradient>
<linearGradient id="topFade" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#1b1714" stop-opacity=".75"/><stop offset="1" stop-color="#1b1714" stop-opacity="0"/></linearGradient>
</defs>`;
