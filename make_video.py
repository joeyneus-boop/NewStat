"""Turns the day's post (_last_post.html) into a vertical 1080x1920 video with zooms, callouts and chill music."""
import json, os, re, sys, subprocess, html as H, glob
from datetime import datetime, timezone
import numpy as np

W, Hh, FPS = 1080, 1920, 30
SRC = os.environ.get("VID_SRC", "_last_post.html")
ACC = os.environ.get("VID_ACCENT", "#ff7a2f")
TAG = os.environ.get("VID_TAGLINE", "Free NBA stats, lineups and charts")
VID_OUT = os.environ.get("VID_OUT")   # set for a one-off (non-nightly) video

STAGE = r'''<!doctype html><html><head><meta charset="utf-8"><style>
@import url(https://fonts.googleapis.com/css2?family=Inter:wght@600;800;900&display=swap);
*{box-sizing:border-box;margin:0}html,body{width:1080px;height:1920px;overflow:hidden;background:__BG__;font-family:Inter,"Helvetica Neue",Arial,sans-serif;color:#e9eef7}
#glow{position:absolute;left:0;top:0;width:1080px;height:1920px}
.g{position:absolute;border-radius:50%;filter:blur(120px);opacity:.35}
#card{position:absolute;left:108px;top:466px;transform:scale(.8);transform-origin:0 0;width:1080px;height:1350px;overflow:hidden;box-shadow:0 30px 100px rgba(0,0,0,.5)}
#post{position:absolute;left:0;top:0;transform-origin:0 0}
__CSS__
#post{width:1080px;height:1350px;position:absolute!important;overflow:hidden}
#cap{position:absolute;left:46px;right:46px;top:238px;height:222px;display:flex;flex-direction:column;justify-content:center;align-items:center;text-align:center}
#cap .a{font-size:30px;font-weight:800;letter-spacing:.14em;color:__ACC__}
#cap .b{font-size:56px;font-weight:900;line-height:1.05;margin-top:4px}
#cap .c{font-size:38px;font-weight:800;color:#34d399;margin-top:4px}#cap .d{font-size:28px;font-weight:600;color:#d5def0;margin-top:8px;line-height:1.25}
#bot{position:absolute;left:0;right:0;top:1560px;text-align:center}
#bot b{font-size:44px;font-weight:900;color:__ACC__}#bot span{display:block;font-size:26px;color:#8995ad;font-weight:600;margin-top:6px}
#prog{position:absolute;left:60px;right:60px;top:1850px;height:6px;border-radius:3px;background:rgba(255,255,255,.12)}#prog i{display:block;height:100%;width:0;border-radius:3px;background:__ACC__}
#end{position:absolute;inset:0;background:__BG__;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;opacity:0}
#end .sq{width:240px;height:240px;border-radius:56px;background:__ACC__;display:flex;align-items:center;justify-content:center;font-size:150px;font-weight:900;color:#0b1220}
#end h1{font-size:150px;font-weight:900;margin-top:50px;letter-spacing:-4px;position:static;width:auto}#end h1 span{color:__ACC__}
#end p{font-size:50px;color:#b8c6e6;margin-top:24px;font-weight:600}#end .u{font-size:80px;font-weight:900;color:__ACC__;margin-top:80px}
.ring{fill:none;stroke:#fff;stroke-width:4}
</style></head><body>
<div id="glow"><div class="g" id="g1" style="width:700px;height:700px;background:__ACC__"></div><div class="g" id="g2" style="width:800px;height:800px;background:#2a4cff"></div></div>
<div id="cap"></div>
<div id="card"><div id="post">__BODY__</div></div>
<div id="bot"><b>newstat.app</b><span>__TAG__</span></div><div id="prog"><i></i></div>
<div id="end"><div class="sq">N</div><h1>New<span>-Stat</span></h1><p>__TAG__</p><div class="u">newstat.app</div></div>
<script>
const clamp=(x,a=0,b=1)=>Math.min(b,Math.max(a,x));
const eo=x=>1-Math.pow(1-clamp(x),3),eio=x=>{x=clamp(x);return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},eb=x=>{x=clamp(x);const c=2.70158;return 1+c*Math.pow(x-1,3)+1.70158*Math.pow(x-1,2)};
const post=document.getElementById('post'),card=document.getElementById('card');
const TAKE=post.querySelector('.take');let CH=post.querySelector('.chart'),LIST=post.querySelector('.list');if(CH&&!CH.querySelector('svg')){LIST=LIST||CH;CH=null}
const takeTxt=TAKE?TAKE.innerText.replace(/^\s*TAKEAWAY\s*/i,'').trim():'';
const rectIn=el=>{const a=el.getBoundingClientRect(),b=card.getBoundingClientRect(),k=1/.8;return {x:(a.left-b.left+a.width/2)*k,y:(a.top-b.top+a.height/2)*k,w:a.width*k,h:a.height*k}};
const T={intro:1.3,reveal:2.8};
let targets=[],circles=[],labels=[],rows=[];
// ---- find callout targets
if(CH){const svg=CH.querySelector('svg');
  circles=[...svg.querySelectorAll('circle,image')].filter(c=>!c.classList.contains('bk'));
  labels=[...svg.querySelectorAll('text[paint-order]')];
  const big=circles.filter(c=>c.tagName==='image'||+c.getAttribute('r')>=8);
  labels.forEach(t=>{const tb=rectIn(t);let best=null,bd=1e9;(big.length?big:circles).forEach(c=>{if(c.getAttribute&&c.getAttribute('data-t')===t.textContent.trim()){bd=-1;best=c;return}if(bd<0)return;const cb=rectIn(c);const d=Math.hypot(cb.x-tb.x,cb.y-tb.y);if(d<bd){bd=d;best=c}});
    const name=t.textContent.trim();const m=new RegExp(name.replace(/[.*+?^${}()|[\]\\]/g,'\\$&')+'\\s*\\(([^)]*)\\)').exec(takeTxt);
    if(best)targets.push({t,c:best,name,stat:m?m[1]:'',p:rectIn(best)})});
  const cj=document.getElementById('calls');
  if(cj){const C=JSON.parse(cj.textContent);const byLabel={};targets.forEach(g=>byLabel[g.name]=g);
    const t2=[];C.forEach(c=>{const g=byLabel[c.label];if(g){g.name=c.name;g.stat=c.stat;g.why=c.why;t2.push(g)}});if(t2.length)targets=t2}
  else{targets.sort((a,b)=>(b.stat?1:0)-(a.stat?1:0))}
  targets=targets.slice(0,3);
}else if(LIST){rows=[...(LIST.querySelectorAll('.row').length?LIST.querySelectorAll('.row'):LIST.children)];
  targets=rows.slice(0,3).map(r=>{const nm=r.querySelector('.nm b'),sp=r.querySelector('.nm span'),v=r.querySelector('.v');return {row:r,name:nm?nm.textContent:'',stat:(v?v.innerText.replace(/\s+/g,' ').trim():''),sub:sp?sp.textContent:'',p:rectIn(r)}});
  const num=r=>parseFloat((r.querySelector('.v')||{innerText:''}).innerText),nmOf=r=>(r.querySelector('.nm b')||{textContent:''}).textContent;
  if(rows.length>3){const v=rows.map(num),f=x=>(Math.abs(x)<10?x.toFixed(1):x.toFixed(0));
    targets[0].why=`Leads the list, ${f(v[0]-v[1])} ahead of #2 ${nmOf(rows[1])}.`;
    targets[1].why=`${f(v[0]-v[1])} behind #1, but ${f(v[1]-v[2])} clear of #3 ${nmOf(rows[2])}.`;
    targets[2].why=`The gap from #3 to #10 is ${f(v[2]-v[Math.min(9,rows.length-1)])}. The top of this list is tight.`;
    targets[0].sub=targets[0].sub;}}
const ZS=CH?2.7:Math.min(1.55,Math.max(1,900/((rows[0]&&rectIn(rows[0]).w)||600))),SEG=3.3;
const camKeys=[{t:0,s:1,x:0,y:0}];
const tz=T.intro+T.reveal;
targets.forEach((g,i)=>{const s=ZS,cx=540,cy=CH?560:675;let tx=cx-g.p.x*s,ty=cy-g.p.y*s;tx=clamp(tx,1080-1080*s,0);ty=clamp(ty,1350-1350*s,0);if(!CH){tx=0;ty=clamp(ty,1350-1350*s,0)}
  const t0=tz+i*SEG;g.t0=t0;camKeys.push({t:t0,s:i?camKeys[camKeys.length-1].s:1,x:i?camKeys[camKeys.length-1].x:0,y:i?camKeys[camKeys.length-1].y:0});camKeys.push({t:t0+.6,s,x:tx,y:ty});camKeys.push({t:t0+SEG-.1,s,x:tx,y:ty})});
const tEnd=tz+targets.length*SEG;
if(targets.length){camKeys.push({t:tEnd+.5,s:1,x:0,y:0})}else{camKeys.push({t:tEnd,s:1,x:0,y:0})}
const tTake=tEnd+.7,tTypeEnd=tTake+.4+Math.max(3.2,takeTxt.length/30),tEndCard=tTypeEnd+2.6,TOTAL=tEndCard+1.7;
window.TOTAL=TOTAL;
window.EVENTS=[...targets.map(g=>({t:g.t0,k:'zoom'})),{t:tTake,k:'take'},{t:T.intro+.1,k:'pop'},{t:tEndCard,k:'end'}];
// dots pop order (deterministic)
const order=circles.map((_,i)=>i);let sd=7;order.sort(()=>((sd=(sd*9301+49297)%233280)/233280)-.5);const rank={};order.forEach((v,i)=>rank[v]=i);
circles.forEach(c=>{c.style.transformBox='fill-box';c.style.transformOrigin='center'});
const rings=targets.map(g=>{if(!CH)return null;const r=document.createElementNS('http://www.w3.org/2000/svg','circle');r.setAttribute('class','ring');const im=g.c.tagName==='image';r.setAttribute('cx',im?(+g.c.getAttribute('x')+(+g.c.getAttribute('width'))/2):g.c.getAttribute('cx'));r.setAttribute('cy',im?(+g.c.getAttribute('y')+(+g.c.getAttribute('height'))/2):g.c.getAttribute('cy'));r.setAttribute('r',14);r.style.opacity=0;g.c.parentNode.appendChild(r);return r});
const cap=document.getElementById('cap');
function camAt(t){let a=camKeys[0];for(let i=1;i<camKeys.length;i++){const b=camKeys[i];if(t<=b.t){const k=eio((t-a.t)/Math.max(.001,b.t-a.t));return {s:a.s+(b.s-a.s)*k,x:a.x+(b.x-a.x)*k,y:a.y+(b.y-a.y)*k}}a=b}return a}
const fixed=['.bar','.brand','h1','.sub','.ft'].map(s=>post.querySelector(s)).filter(Boolean);
function render(t){
  document.getElementById('g1').style.transform=`translate(${150+Math.sin(t*.8)*120}px,${200+Math.cos(t*.6)*80}px)`;
  document.getElementById('g2').style.transform=`translate(${450+Math.cos(t*.5)*120}px,${1100+Math.sin(t*.7)*100}px)`;
  document.querySelector('#prog i').style.width=(100*clamp(t/TOTAL))+'%';
  // intro stagger
  fixed.forEach((e,i)=>{const k=eb((t-i*.12)/.5);e.style.opacity=clamp((t-i*.12)/.25);e.style.transform=`translateY(${(1-k)*40}px)`});
  if(CH){const k=eb((t-T.intro)/.6);CH.style.opacity=clamp((t-T.intro)/.3);
    circles.forEach((c,i)=>{const d=T.intro+.15+1.1*rank[i]/Math.max(1,circles.length);const s=eb((t-d)/.35);c.style.transform=`scale(${clamp(s,0,1.4)})`;c.style.opacity=t>d?1:0;const bk=c.previousElementSibling;if(bk&&bk.classList.contains('bk')){bk.style.transformBox='fill-box';bk.style.transformOrigin='center';bk.style.transform=c.style.transform;bk.style.opacity=c.style.opacity}});
    CH.querySelectorAll('svg > *:not(circle)').forEach(e=>{if(!e.hasAttribute('paint-order')&&e.tagName!=='circle')e.style.opacity=clamp((t-T.intro)/.5)});
  }
  if(LIST){rows.forEach((r,i)=>{const d=T.intro+i*.14,k=eb((t-d)/.45);r.style.opacity=clamp((t-d)/.2);r.style.transform=`translateX(${(1-k)*120}px)`})}
  // labels reveal with callouts; others after
  labels.forEach(l=>{const g=targets.find(x=>x.t===l);const when=g?g.t0+.25:tEnd+.3;l.style.opacity=clamp((t-when)/.25)});
  // camera
  const cm=camAt(t),inTake=t>=tTake-.2;
  post.style.transform=`translate(${cm.x}px,${cm.y}px) scale(${cm.s})`;
  // highlights + caption
  let active=null;targets.forEach((g,i)=>{const a=g.t0,b=g.t0+SEG-.1;if(t>=a&&t<b)active=g;
    if(rings[i]){const k=clamp((t-a)/(SEG));rings[i].style.opacity=(t>=a&&t<b)?1:0;const p=((t-a)*1.4)%1;rings[i].setAttribute('r',(CH.querySelector('image')?30:12)+22*p);rings[i].style.opacity=(t>=a&&t<b)?(1-p):0;g.c.style.transform=`scale(${(t>=a&&t<b)?1.5:1})`}
    if(g.row){g.row.style.boxShadow=(t>=a&&t<b)?'0 0 0 4px __ACC__,0 0 50px rgba(__ACCRGB__,.7)':'none'}});
  if(active){const k=eb((t-active.t0)/.4);cap.innerHTML=`<div class="a">${CH?'LOOK AT':'#'+(targets.indexOf(active)+1)}</div><div class="b" style="transform:scale(${.6+.4*k});opacity:${clamp((t-active.t0)/.15)}">${active.name}</div>${active.stat?`<div class="c" style="opacity:${clamp((t-active.t0-.3)/.25)}">${active.stat.replace(/</g,'&lt;')}</div>`:''}${active.why?`<div class="d" style="opacity:${clamp((t-active.t0-.9)/.4)}">${active.why.replace(/</g,'&lt;')}</div>`:''}`}
  else if(t<T.intro+T.reveal){cap.innerHTML=`<div class="a">DAILY NEW-STAT</div><div class="b" style="font-size:60px;opacity:${clamp((t-.3)/.3)}">${CH?'Zoom in 👇':'Today\'s numbers'}</div>`}
  else if(inTake){cap.innerHTML=`<div class="a">THE TAKEAWAY</div>`}
  else cap.innerHTML=`<div class="a">DAILY NEW-STAT</div>`;
  // takeaway
  if(TAKE){const k=eb((t-tTake)/.55);TAKE.style.opacity=t>=tTake-.05?clamp((t-tTake)/.2):0;TAKE.style.transform=`translateY(${(1-k)*260}px)`;
    const n=Math.floor(clamp((t-tTake-.4)/(tTypeEnd-tTake-.4))*takeTxt.length);TAKE.innerHTML='<div><i>TAKEAWAY</i>'+takeTxt.slice(0,n).replace(/</g,'&lt;')+'</div>'}
  // end card
  document.getElementById('end').style.opacity=clamp((t-tEndCard)/.35);
}
window.render=render;render(0);
// ---- "whoosh" mode: long ranked list scrolled top to bottom
const FW=document.getElementById('fullw');
if(FW){
  const ST=document.getElementById('st'),FIN=document.getElementById('fin'),VH=790;
  FW.style.display='block';ST.style.display='none';
  const maxS=FIN.scrollHeight-VH;
  const hot=[...FIN.querySelectorAll('[data-hot]')].sort((a,b)=>a.offsetTop-b.offsetTop);
  const mid=r=>clamp(r.offsetTop+r.offsetHeight/2-VH/2,0,maxS);
  const sv=document.createElementNS('http://www.w3.org/2000/svg','svg');sv.setAttribute('width','0');sv.setAttribute('height','0');sv.style.position='absolute';
  sv.innerHTML='<filter id="mb" x="-5%" y="-50%" width="110%" height="200%"><feGaussianBlur id="mbs" stdDeviation="0 0"/></filter>';document.body.appendChild(sv);
  const mbs=document.getElementById('mbs');
  const lines=document.createElement('div');lines.style.cssText='position:absolute;inset:0;pointer-events:none;opacity:0;background:repeating-linear-gradient(90deg,rgba(255,255,255,0) 0 14px,rgba(255,255,255,.35) 14px 17px,rgba(255,255,255,0) 17px 41px,rgba(255,255,255,.2) 41px 42px)';FW.appendChild(lines);
  const tW=3.6,dW=1.15,tB=tW+dW,tH1=tB+1.9,tH2=tH1+1.0+2.5,tS=tH2+1.0+2.5;
  const e4=x=>{x=clamp(x);return x<.5?8*x*x*x*x:1-Math.pow(-2*x+2,4)/2};
  const pos=t=>{
    if(t<tW)return 0;
    if(t<tB){const k=clamp((t-tW)/dW);return maxS*e4(k)}
    if(t<tH1)return maxS+(t<tB+.25?-18*Math.sin(Math.PI*(t-tB)/.25):0);
    if(t<tH1+1.0){return maxS+(mid(hot[0])-maxS)*eio((t-tH1)/1.0)}
    if(t<tH2)return mid(hot[0]);
    if(t<tH2+1.0)return mid(hot[0])+(mid(hot[1])-mid(hot[0]))*eio((t-tH2)/1.0);
    return mid(hot[1]);};
  const tTake2=tS+.4,tTE=tTake2+.4+Math.max(3.2,takeTxt.length/30),tEnd2=tTE+2.6,TOT=tEnd2+1.7;
  window.TOTAL=TOT;
  window.EVENTS=[{t:tW-.1,k:'whoosh'},{t:tB,k:'zoom'},{t:tH1+1.0,k:'zoom'},{t:tH2+1.0,k:'zoom'},{t:tTake2,k:'take'},{t:T.intro+.1,k:'pop'},{t:tEnd2,k:'end'}];
  function renderFull(t){
    document.getElementById('g1').style.transform=`translate(${150+Math.sin(t*.8)*120}px,${200+Math.cos(t*.6)*80}px)`;
    document.getElementById('g2').style.transform=`translate(${450+Math.cos(t*.5)*120}px,${1100+Math.sin(t*.7)*100}px)`;
    document.querySelector('#prog i').style.width=(100*clamp(t/TOT))+'%';
    fixed.forEach((e,i)=>{const k=eb((t-i*.12)/.5);e.style.opacity=clamp((t-i*.12)/.25);e.style.transform=`translateY(${(1-k)*40}px)`});
    const showFull=t<tS;FW.style.display=showFull?'block':'none';ST.style.display=showFull?'none':'block';
    CH0.style.opacity=clamp((t-T.intro)/.3);CH0.firstElementChild.style.opacity=1;CH0.firstElementChild.style.transform='none';
    const p=pos(t),v=Math.abs(pos(t+.012)-pos(t-.012))/.024;
    FIN.style.transform=`translateY(${-p}px)`;
    const bl=clamp(v/190,0,34);mbs.setAttribute('stdDeviation','0 '+bl.toFixed(1));FIN.style.filter=bl>.8?'url(#mb)':'none';
    lines.style.opacity=clamp(v/2600,0,.9);
    [...FIN.children].forEach((r,i)=>{if(t<tW){const d=T.intro+i*.09,k=eb((t-d)/.45);r.style.opacity=clamp((t-d)/.2);r.style.transform=`translateX(${(1-k)*120}px)`}else{r.style.opacity=1;r.style.transform='none'}});
    // camera shake while whooshing
    const sh=clamp(v/1800,0,1)*7;
    post.style.transform=`translate(${Math.sin(t*95)*sh}px,${Math.cos(t*83)*sh}px)`;
    // highlight hot rows
    hot.forEach((r,i)=>{const a=i?tH2+1.0:tH1+1.0,b=i?tS:tH2;r.style.boxShadow=(t>=a&&t<b)?'0 0 0 4px __ACC__,0 0 50px rgba(__ACCRGB__,.7)':'none'});
    let h='';
    if(t<T.intro+T.reveal)h=`<div class="a">DAILY NEW-STAT</div><div class="b" style="font-size:60px;opacity:${clamp((t-.3)/.3)}">Best defense in the league</div>`;
    else if(t<tW)h=`<div class="a">#1 DEFENSE</div><div class="b">${FW.dataset.top}</div><div class="c">Now watch how far down it goes</div>`;
    else if(t<tB-.05){const z=Math.sin(Math.PI*clamp((t-tW)/dW));h=`<div class="b" style="font-size:${84+30*z}px;color:__ACC__;letter-spacing:.02em;transform:scaleX(${1+.15*z})">WHOOOOOOSH</div>`}
    else if(t<tH1)h=`<div class="a">ALL THE WAY DOWN</div><div class="b">${FW.dataset.bot}</div><div class="c">${FW.dataset.bc}</div>`;
    else if(t<tS){const i=t<tH2?0:1,r=hot[i],a=i?tH2+1.0:tH1+1.0;h=`<div class="a">${r.dataset.hot==='A'?'OFFENSE FIRST':'DEFENSE FIRST'}</div><div class="b" style="transform:scale(${.6+.4*eb((t-a)/.4)})">${r.dataset.name}</div><div class="c">${r.dataset.c}</div><div class="d">${r.dataset.d}</div>`}
    else if(t>=tTake2-.2)h=`<div class="a">THE TAKEAWAY</div>`;
    else h=`<div class="a">TWO PLAYERS, TWO WORLDS</div>`;
    cap.innerHTML=h;
    const k=eb((t-tTake2)/.55);TAKE.style.opacity=t>=tTake2-.05?clamp((t-tTake2)/.2):0;TAKE.style.transform=`translateY(${(1-k)*260}px)`;
    const n=Math.floor(clamp((t-tTake2-.4)/(tTE-tTake2-.4))*takeTxt.length);TAKE.innerHTML='<div><i>TAKEAWAY</i>'+takeTxt.slice(0,n).replace(/</g,'&lt;')+'</div>';
    document.getElementById('end').style.opacity=clamp((t-tEnd2)/.35);
  }
  const CH0=post.querySelector('.chart');
  window.render=renderFull;renderFull(0);
}

</script></body></html>'''

def build_stage():
    doc = open(SRC).read()
    css = re.search(r"<style>(.*?)</style>", doc, re.S).group(1)
    body = doc.split("</style>", 1)[1]
    css = re.sub(r"@import url\([^)]*\);", "", css)
    bg = re.search(r"body\{[^}]*?background:([^;}]+(?:\([^)]*\))?[^;}]*)", css)
    bgv = bg.group(1) if bg else "linear-gradient(#0b1220,#142241)"
    css = css.replace("body{", "#post{", 1)
    h = ACC.lstrip("#"); rgb = ",".join(str(int(h[i:i+2], 16)) for i in (0, 2, 4))
    return STAGE.replace("__ACCRGB__", rgb).replace("__ACC__", ACC).replace("__TAG__", TAG).replace("__BG__", bgv).replace("__CSS__", css).replace("__BODY__", body)

# ---------------- music ----------------
SR = 44100
def midi(n): return 440.0 * 2 ** ((n - 69) / 12)

def ep(freq, dur, vel=1.0):
    t = np.arange(int(SR * dur)) / SR
    s = np.sin(2*np.pi*freq*t) + .35*np.sin(2*np.pi*freq*2*t)*np.exp(-t*5) + .12*np.sin(2*np.pi*freq*3*t)*np.exp(-t*8)
    env = np.minimum(1, t*80) * np.exp(-t*2.4)
    return s * env * vel

def lowpass(x, cutoff):
    f = np.fft.rfft(x); fr = np.fft.rfftfreq(len(x), 1/SR); f *= 1/(1+(fr/cutoff)**4); return np.fft.irfft(f, len(x))

def add(buf, o, s, g=1.0):
    if o < 0 or o >= len(buf): return
    m = min(len(s), len(buf) - o); buf[o:o+m] += s[:m] * g

def make_music(total, events, path, xmas=False):
    n = int(SR * (total + 1)); L = np.zeros(n); R = np.zeros(n)
    bpm = 78; beat = 60 / bpm
    chords = [[60,64,67,71],[57,60,64,67],[62,65,69,72],[55,59,62,65]]  # Cmaj7 Am7 Dm7 G7
    bass = [36,33,38,31]
    rng = np.random.default_rng(3)
    nb = int(total / beat) + 4
    tt = np.arange(int(SR*.25))/SR; kick = np.sin(2*np.pi*(55+90*np.exp(-tt*28))*tt) * np.exp(-tt*9) * .55
    for b in range(nb):
        t0 = b * beat; ch = chords[(b // 4) % 4]; i0 = int(t0 * SR)
        if b % 4 in (0, 2):
            for k, nn in enumerate(ch):
                s = ep(midi(nn), 2.2, .16); o = i0 + int(k * .018 * SR); add(L, o, s); add(R, o, s, .9)
        if b % 4 == 1:
            s = ep(midi(ch[(b // 4) % 3 + 1] + 12), 1.2, .13); o = i0 + int(beat*.5*SR); add(L, o, s, .8); add(R, o, s)
        if b % 4 in (0, 3):
            s = ep(midi(bass[(b // 4) % 4]), beat*1.6, .5); add(L, i0, s); add(R, i0, s)
        if b % 4 in (0, 2): add(L, i0, kick); add(R, i0, kick)
        o = i0 + int(.5*beat*SR); hh = rng.standard_normal(int(SR*.05)) * np.exp(-np.arange(int(SR*.05))/SR*70) * .06; add(L, o, hh); add(R, o, hh)
        if b % 2 == 1:
            sn = rng.standard_normal(int(SR*.14)) * np.exp(-np.arange(int(SR*.14))/SR*24) * .18; add(L, i0, sn); add(R, i0, sn)
    # vinyl crackle
    cr = (rng.random(n) > .9993) * rng.standard_normal(n) * .08; L += cr; R += cr
    L = lowpass(L, 3200); R = lowpass(R, 3200)
    # echo
    d = int(beat*.75*SR)
    for rep, g in ((1, .28), (2, .12)):
        L[d*rep:] += R[:-d*rep]*g; R[d*rep:] += L[:-d*rep]*g
    if xmas:  # sleigh bells, bell sparkles over the chords, and a soft celesta hint of Jingle Bells (public domain)
        for b in range(nb):
            i0 = int(b * beat * SR); ch = chords[(b // 4) % 4]
            for h in (0, 1):
                o = i0 + int(h * .5 * beat * SR); ln = int(SR * .13); x = rng.standard_normal(ln); x = np.diff(x, prepend=0); x = np.diff(x, prepend=0)
                j = x * np.exp(-np.arange(ln) / SR * 32) * (.085 if (b % 2 == 0 and h == 0) else .05); add(L, o, j); add(R, o, j, .85)
                nn = ch[[0, 2, 1, 3, 2, 1, 3, 2][(b * 2 + h) % 8]] + 24; tb = np.arange(int(SR * 1.1)) / SR
                sp = (np.sin(2*np.pi*midi(nn)*tb) + .35*np.sin(2*np.pi*midi(nn)*2.76*tb)*np.exp(-tb*9)) * np.exp(-tb*5.5) * .07; add(L, o, sp, 1.0 if h else .6); add(R, o, sp, .6 if h else 1.0)
        jb = [(64,1),(64,1),(64,2),(64,1),(64,1),(64,2),(64,1),(67,1),(60,1.5),(62,.5),(64,4)]
        for rep in range(0, int(total / beat / 32) + 1):
            t = (rep * 32 + 16) * beat
            for nn, d in jb:
                tb = np.arange(int(SR * 1.3)) / SR; c = (np.sin(2*np.pi*midi(nn+12)*tb) + .3*np.sin(2*np.pi*midi(nn+12)*3*tb)) * np.exp(-tb*3.6) * .10
                add(L, int(t * SR), c, .9); add(R, int(t * SR), c); t += d * beat
    # sfx
    for e in events:
        i0 = int(e["t"] * SR)
        if e["k"] in ("zoom", "pop"):
            tt = np.arange(int(SR*.18))/SR; s = np.sin(2*np.pi*(700+900*tt/.18)*tt)*np.exp(-tt*16)*.22
        elif e["k"] == "whoosh":
            tt = np.arange(int(SR*1.5))/SR; x = rng.standard_normal(len(tt)); env = np.sin(np.pi*np.clip(tt/1.3, 0, 1))**1.5
            y = np.zeros_like(x); lp = 0.0
            for i_ in range(len(x)):                       # swept one-pole filter: rising then falling
                a_ = .03 + .6*env[i_]; lp += a_*(x[i_]-lp); y[i_] = x[i_]-lp if i_ > len(x)*.4 else lp
            s = y*env*.55 + np.sin(2*np.pi*(120+500*env)*tt)*env*.12
        elif e["k"] == "take":
            tt = np.arange(int(SR*.45))/SR; s = rng.standard_normal(len(tt)) * np.sin(np.pi*tt/.45)**2 * .10; s = lowpass(s, 2500)
        else:
            tt = np.arange(int(SR*.5))/SR; s = (np.sin(2*np.pi*660*tt)+np.sin(2*np.pi*880*tt))*np.exp(-tt*6)*.12
        add(L, i0, s); add(R, i0, s)
    # fades and normalize
    fi = np.minimum(1, np.arange(n)/(SR*1.2)); fo = np.minimum(1, np.maximum(0, (n - np.arange(n))/(SR*1.5)))
    st = np.stack([L*fi*fo, R*fi*fo], 1); st = st / (np.abs(st).max() + 1e-9) * float(os.environ.get("MUSIC_GAIN", "0.4"))
    import wave
    with wave.open(path, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())

def main():
    from playwright.sync_api import sync_playwright
    open("_stage.html", "w").write(build_stage())
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": W, "height": Hh})
        errs = []; pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto("file://" + os.path.abspath("_stage.html")); pg.wait_for_timeout(1500)
        total = pg.evaluate("window.TOTAL"); events = pg.evaluate("window.EVENTS")
        print("video length", round(total, 1), "s, callouts:", sum(1 for e in events if e["k"] == "zoom"), errs)
        n = int(round(total * FPS))
        ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                               "-c:v", "libx264", "-crf", "23", "-preset", "veryfast", "-pix_fmt", "yuv420p", "_silent.mp4"], stdin=subprocess.PIPE)
        for i in range(n):
            pg.evaluate("t => render(t)", i / FPS)
            ff.stdin.write(pg.screenshot(type="jpeg", quality=88))
        ff.stdin.close(); ff.wait(); b.close()
    make_music(total, events, "_music.wav")
    ds = datetime.now(timezone.utc).date().isoformat()
    out = VID_OUT or f"posts/{ds}.mp4"
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", "_silent.mp4", "-i", "_music.wav", "-map", "0:v", "-map", "1:a", "-c:v", "copy",
                    "-c:a", "aac", "-b:a", "128k", "-t", f"{total:.2f}", "-movflags", "+faststart", out], check=True)
    import shutil
    if not VID_OUT: shutil.copyfile(out, "posts/latest.mp4")
    for f in ("_silent.mp4", "_music.wav", "_stage.html"):
        try: os.remove(f)
        except OSError: pass
    if VID_OUT: return
    try:
        hist = json.load(open("posts/index.json"))
        for h in hist:
            if h["date"] == ds and h.get("league") != "NFL" and not str(h.get("key", "")).startswith("nfl"): h["video"] = out
        json.dump(hist, open("posts/index.json", "w"), indent=1, ensure_ascii=False)
        keep = {h["date"] for h in hist}
        for f in glob.glob("posts/2*.mp4"):
            if os.path.basename(f)[:-4] not in keep: os.remove(f)
    except Exception as e:
        print("index update skipped:", e)

if __name__ == "__main__":
    main()
