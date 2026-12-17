"""Trade video, 'table' version. Everything sits on one big table. We start wide on a New-Stat logo made of tiny tiles, then the
camera moves to each piece as it is talked about and the charts load in. Timing comes from CUES below (seconds into the voice track).
Usage: python make_trade_table.py VOICE_FILE [frames_dir]    (renders frames with 2 workers, then mixes voice + light music)"""
import base64, json, math, os, subprocess, sys
from multiprocessing import Process
import make_trade_post as T

W, H, FPS = 1080, 1920, 30
VOICE = sys.argv[1]; FR = sys.argv[2] if len(sys.argv) > 2 else "/tmp/tt"; OUT = "posts/trade/nuggets-clippers-trade-table.mp4"
TOTAL = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VOICE]).decode())
CW, CH, PX, PY, RP = 1080, 1300, 60, 1520, 1360            # cell size, table row origin and pitch
WORLD_W, WORLD_H = 3540, 5600
PAY0 = 88.4                                                  # the moment the payroll bar starts to drop
# camera: (arrive_by, start_moving, key)
CAMS = [(4.4, 2.6, "E1"), (13.2, 11.6, "E2"), (20.8, 19.2, "E3"), (31.6, 30.2, "E4"), (44.0, 42.6, "E5"), (55.8, 54.4, "E6"),
        (67.8, 66.3, "E7"), (77.2, 75.8, "E8"), (85.8, 84.3, "E9"), (102.5, 99.0, "logo")]
# when each piece of each element loads in (in the order it appears in the element)
CUE = {"E1": [3.4, 5.4, 8.4], "E2": [13.0, 14.6, 17.0], "E3": [20.8, 22.6, 23.0, 23.4, 27.3],
       "E4": [31.0, 32.3, 34.0, 37.4, 37.7, 38.0, 38.9, 39.2, 39.5, 41.2],
       "E5": [43.8, 45.0, 46.6, 49.4, 49.7, 50.0, 50.6, 50.9, 51.2, 52.6],
       "E6": [55.8, 57.0, 59.0, 61.0, 61.3, 61.6, 62.4, 62.7, 63.0, 64.5],
       "E7": [67.4, 68.6, 71.2, 73.0], "E8": [76.8, 77.6, 79.6, 81.6], "E9": [85.2, 86.0, 87.0]}
LT = [(3.0, "Nuggets and Clippers agree to a trade", "Nuggets get Hachimura, Jones Jr. and Dunn."), (12.0, "Clippers get the pick they needed", "A 5-20 team adds a 2031 first-round pick."),
      (20.0, "Nuggets needed a jolt", "A .583 team with a net rating below zero."), (31.0, "Hachimura: a scorer for the middle of the lineup", "Efficient scoring this season, and a team option for next year."),
      (43.5, "Jones Jr.: depth on an expiring deal", "Can help now and be moved again before the deadline."), (55.5, "Dunn: depth guard, also expiring", "Can help now and be moved again before the deadline."),
      (67.2, "Two expiring deals and one option", "Flexibility on every one of the three."), (76.6, "Doing it early gives Denver options", "Watch the group now, adjust before the deadline."),
      (85.0, "Before: over the second apron", "Nuggets payroll, our estimate."), (100.5, "Follow for more trade breakdowns", "newstat.app · link in bio")]
TICK = "BREAKING: Nuggets acquire Rui Hachimura, Derrick Jones Jr. and Kris Dunn from the Clippers for Aaron Gordon, Zeke Nnaji, a 2031 first-round pick and a second-round pick     ●     "
SLOTS = {"E1": (0, 1), "E2": (1, 1), "E3": (2, 1), "E4": (0, 2), "E5": (1, 2), "E6": (2, 2), "E7": (0, 3), "E8": (1, 3), "E9": (2, 3)}
cellxy = lambda k: (PX + SLOTS[k][0] * 1140, PY + (SLOTS[k][1] - 1) * RP)

def R(inner, style=""): return f'<div class="r" style="position:absolute;{style}">{inner}</div>'
def cnt(v, d=1, pre="", suf=""): return f'{pre}<span class="cnt" data-v="{v}" data-d="{d}">{pre}0{suf}</span>'.replace(f"{pre}<span", "<span", 1) if False else f'<span class="cnt" data-v="{v}" data-d="{d}" data-pre="{pre}" data-suf="{suf}">0</span>'
LOGO = T.logo
def cell(k, body): x, y = cellxy(k); return f'<div class="cell" id="{k}" style="left:{x}px;top:{y}px"><div class="ph"><i></i><i></i><i></i><i></i></div>{body}</div>'
def pl(n): return T.stats[next(p for p in T.stats if T.stats[p]["PLAYER"] == n)]

def e1():
    return cell("E1", R('<div style="font-size:74px;font-weight:900;line-height:1.08">Nuggets and Clippers<br>agree to a trade</div>', "left:60px;top:70px;width:960px") +
        R(f'<div class="lab" style="color:#fec524">NUGGETS GET</div><div style="display:flex;gap:28px;align-items:center;margin-top:14px"><img src="{LOGO("DEN")}" style="width:130px;height:130px"><div style="font-size:56px;font-weight:800;line-height:1.15">Rui Hachimura<br>Derrick Jones Jr.<br>Kris Dunn</div></div>', "left:60px;top:370px;width:960px") +
        R(f'<div class="lab" style="color:#ff5a6e">CLIPPERS GET</div><div style="display:flex;gap:28px;align-items:center;margin-top:14px"><img src="{LOGO("LAC")}" style="width:130px;height:130px"><div style="font-size:46px;font-weight:800;line-height:1.2">Aaron Gordon · Zeke Nnaji<br>2031 first-round pick (via CLE)<br>A second-round pick</div></div>', "left:60px;top:800px;width:960px"))
def e2():
    l = T.lac
    return cell("E2", R(f'<div class="lab" style="color:#ff5a6e">THE CLIPPERS</div><div style="font-size:270px;font-weight:900;line-height:1">{cnt(l["W"],0)}-{cnt(l["L"],0)}</div>', "left:60px;top:110px;width:960px") +
        R(f'<div style="font-size:50px;font-weight:700;color:#9db0d4">Net rating {l["NRTG"]:+.1f}</div>', "left:60px;top:520px;width:960px") +
        R('<div style="background:rgba(255,255,255,.08);border-radius:28px;padding:44px;font-size:62px;font-weight:800;line-height:1.25;border-left:10px solid #ff5a6e">A 2031 first-round pick<br>plus a second-rounder<br><span style="color:#9db0d4;font-weight:600;font-size:40px">Picks are what Los Angeles was after.</span></div>', "left:60px;top:680px;width:960px"))
def e3():
    d = T.den; tile = lambda k, v, d_: f'<div class="tile"><b>{cnt(v, 1)}</b><span>{k}</span></div>'
    return cell("E3", R(f'<div class="lab" style="color:#fec524">THE NUGGETS</div><div style="font-size:270px;font-weight:900;line-height:1">{cnt(d["W"],0)}-{cnt(d["L"],0)}</div>', "left:60px;top:110px;width:960px") +
        R(tile("OFF RTG", round(d["ORTG"], 1), 1), "left:60px;top:560px;width:300px") + R(tile("DEF RTG", round(d["DRTG"], 1), 1), "left:390px;top:560px;width:300px") + R(tile("NET RTG", round(d["NRTG"], 1), 1), "left:720px;top:560px;width:300px") +
        R('<div style="font-size:64px;font-weight:800;line-height:1.25">A team that slipped.<br><span style="color:#fec524">This trade is a jolt.</span></div>', "left:60px;top:850px;width:960px"))
def card(k, i):
    pid, fr, to, name, sal, opt, role = T.PL[i]; p = T.stats[pid]; c1, c2 = T.COL[to]; ini = "".join(w[0] for w in name.replace(" Jr.", "").split()[:2])
    st = [("PTS", p["PTS"]), ("REB", p["REB"]), ("AST", p["AST"]), ("FG%", p["FG_PCT"]), ("3P%", p["FG3_PCT"]), ("TS%", p["TS_PCT"])]
    tiles = "".join(R(f'<div class="tile"><b>{cnt(round(v,1),1)}</b><span>{a}</span></div>', f"left:{60+(j%3)*330}px;top:{560+(j//3)*176}px;width:300px") for j, (a, v) in enumerate(st))
    return cell(k, R(f'<div style="display:flex;align-items:center;gap:36px"><div style="width:250px;height:250px;border-radius:50%;background:{c2};color:{c1 if to=="DEN" else "#fff"};font-size:110px;font-weight:900;display:flex;align-items:center;justify-content:center;position:relative">{ini}<img src="{LOGO(to)}" style="position:absolute;right:-18px;bottom:-10px;width:96px;height:96px;background:#fff;border-radius:50%;padding:11px"></div><div><div style="font-size:30px;font-weight:700;color:#cfd8ea">{p["POS"]} · Age {p["AGE"]} · {T.NAME[fr]} &rarr; {T.NAME[to]}</div><div style="font-size:74px;font-weight:900;line-height:1.02;margin-top:6px">{name.replace(" ", "<br>", 1)}</div></div></div>', "left:60px;top:60px;width:960px") +
        R(f'<div class="lab" style="color:{c2}">THIS SEASON · {int(p["GP"])} GAMES · {p["MIN"]:.1f} MIN</div>', "left:60px;top:370px;width:960px") +
        R(f'<div style="font-size:40px;line-height:1.3;font-weight:600">{role}</div>', "left:60px;top:430px;width:960px;height:110px") + tiles +
        R(f'<div style="background:rgba(255,255,255,.08);border-radius:26px;padding:30px 36px;border-left:12px solid {c2}"><div style="font-size:54px;font-weight:900">{sal}</div><div style="font-size:36px;font-weight:700;color:#cfd8ea;margin-top:4px">{opt}</div></div>', "left:60px;top:940px;width:960px"))
def e7():
    rows = [("Rui Hachimura", 14.0e6, "#fec524", "Team option next year"), ("Derrick Jones Jr.", 10.476e6, "#4aa3ff", "Expiring"), ("Kris Dunn", 5.685e6, "#4aa3ff", "Expiring")]
    b = "".join(R(f'<div style="display:flex;justify-content:space-between;font-size:52px;font-weight:800"><span>{n}</span><span>{T.M(s)}</span></div><div class="grow" style="height:60px;border-radius:14px;background:{c};width:{int(s/14.0e6*100)}%;margin-top:12px"></div><div style="font-size:36px;font-weight:700;color:#9db0d4;margin-top:8px">{t}</div>', f"left:60px;top:{250+i*300}px;width:960px") for i, (n, s, c, t) in enumerate(rows))
    return cell("E7", R('<div class="lab" style="color:#fec524;font-size:34px">THE CONTRACTS</div>', "left:60px;top:90px;width:960px") + b)
def e8():
    st = [("Trade done: Dec. 16", "Hachimura, Jones Jr. and Dunn join Denver.", "#e11d2e"), ("Weeks to watch the group", "See how the new rotation performs.", "#4aa3ff"), ("Trade deadline", "Time left to shop Jones Jr. and Dunn if it is not working.", "#fec524")]
    s = "".join(R(f'<div style="display:flex;gap:34px;align-items:flex-start"><div style="width:86px;height:86px;border-radius:50%;background:{c};flex:none"></div><div><div style="font-size:60px;font-weight:900;line-height:1.1">{a}</div><div style="font-size:40px;font-weight:600;color:#9db0d4;margin-top:8px;line-height:1.25">{b}</div></div></div>', f"left:60px;top:{260+i*300}px;width:960px") for i, (a, b, c) in enumerate(st))
    return cell("E8", R('<div class="lab" style="color:#fec524;font-size:34px">WHY DO IT NOW</div>', "left:60px;top:90px;width:960px") + s)
LO, HI, CX0, CWID = 150e6, 240e6, 60, 960
X = lambda a: CX0 + (a - LO) / (HI - LO) * CWID
def e9():
    lines = "".join(f'<div style="position:absolute;left:{X(a)-2}px;top:600px;height:420px;border-left:4px dashed {c}"></div><div style="position:absolute;left:{X(a)-110}px;top:{540 if i%2==0 else 1030}px;width:220px;text-align:center;font-size:30px;font-weight:700;color:{c}">{n}<br>{T.M(a)}</div>' for i, (a, n, c) in enumerate([(200.4e6, "Tax line", "#e0a030"), (209.0e6, "1st apron", "#e2733a"), (221.7e6, "2nd apron", "#d94b4b")]))
    return cell("E9", R('<div class="lab" style="color:#fec524;font-size:34px">THE PAYROLL</div>', "left:60px;top:90px;width:960px") +
        R(f'<div id="payLab" class="lab" style="color:#9db0d4">NUGGETS PAYROLL BEFORE THE TRADE</div><div id="payNum" style="font-size:190px;font-weight:900;line-height:1.05;color:#d94b4b">$223.1M</div>', "left:60px;top:150px;width:960px") +
        R(lines + '<div id="payBar" style="position:absolute;left:60px;top:740px;height:110px;border-radius:16px;width:0;background:#d94b4b"></div><div id="payPill" style="position:absolute;left:0;width:1080px;top:395px;text-align:center;opacity:0"><span style="display:inline-block;background:#2fa36b;color:#fff;font-weight:900;font-size:54px;padding:18px 38px;border-radius:16px">UNDER THE SECOND APRON</span></div>' +
          '<div style="position:absolute;left:60px;top:1120px;width:960px;font-size:28px;color:#8995ad;font-weight:600;line-height:1.3">Nuggets payroll, our estimate from the contract list. Cap holds and two-way deals are not counted. Scale starts at $150M.</div>', "left:0;top:0;width:1080px;height:1300px"))

CSS = '''*{box-sizing:border-box;margin:0}html,body{width:1080px;height:1920px;overflow:hidden;background:#05080f;font-family:Inter,"Helvetica Neue",Arial,sans-serif;color:#e9eef7}
#world{position:absolute;left:0;top:0;width:%dpx;height:%dpx;transform-origin:0 0;background-color:#070c18;background-image:linear-gradient(rgba(90,120,180,.07) 2px,transparent 2px),linear-gradient(90deg,rgba(90,120,180,.07) 2px,transparent 2px);background-size:60px 60px}
.cell{position:absolute;width:%dpx;height:%dpx;border-radius:44px;border:4px solid rgba(255,255,255,.10);background:rgba(15,26,51,.55);overflow:hidden}
.cell.on{border-color:rgba(255,122,47,.55);background:linear-gradient(#0f1a33,#0b1220)}
.ph{position:absolute;inset:0}.ph i{position:absolute;left:80px;height:70px;border-radius:16px;background:rgba(255,255,255,.07)}.ph i:nth-child(1){top:120px;width:620px}.ph i:nth-child(2){top:320px;width:860px;height:200px}.ph i:nth-child(3){top:620px;width:760px;height:200px}.ph i:nth-child(4){top:920px;width:520px}
.r{opacity:0}.lab{font-size:30px;font-weight:800;letter-spacing:3px}
.tile{background:rgba(255,255,255,.08);border-radius:26px;padding:26px 8px;text-align:center}.tile b{display:block;font-size:84px;font-weight:900}.tile span{font-size:30px;color:#9db0d4;font-weight:800;letter-spacing:2px}
#top{position:absolute;left:0;top:0;width:1080px;height:120px;background:linear-gradient(#0b1220,rgba(7,11,20,.92));display:flex;align-items:center;padding:0 44px;gap:18px;opacity:0}
#top .brk{background:#e11d2e;color:#fff;font-weight:900;font-size:34px;padding:8px 22px;letter-spacing:2px;border-radius:6px}#top .tg{font-weight:800;font-size:34px}#top .br{margin-left:auto;color:#ff7a2f;font-weight:800;font-size:32px}
#lt{position:absolute;left:0;top:1420px;width:1080px;height:430px;padding:30px 54px;background:linear-gradient(#0f1a33,#0b1220);border-top:8px solid #e11d2e;opacity:0}#lt h2{font-size:62px;line-height:1.05;font-weight:900}#lt p{font-size:34px;line-height:1.3;color:#9db0d4;margin-top:18px;font-weight:600}
#tk{position:absolute;left:0;top:1850px;width:1080px;height:70px;background:#e11d2e;overflow:hidden}#tk div{white-space:nowrap;font:800 34px/70px Inter,Arial;color:#fff;position:absolute;left:0;top:0}
#logo{position:absolute;left:60px;top:60px;width:3420px;height:1400px}
''' % (WORLD_W, WORLD_H, CW, CH)
JS = r'''
const CAMS=__CAMS__,CUE=__CUE__,LT=__LT__,SL=__SL__,PX=%d,PY=%d,RP=%d,CW=%d,CH=%d,PAY0=%f,TOTAL=%f;
const E=(x)=>{x=Math.max(0,Math.min(1,x));return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2},O=(x)=>{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)};
const cellC=k=>{const s=SL[k];return [PX+s[0]*1140+CW/2,PY+(s[1]-1)*RP+CH/2]};
const KEY=k=>{if(k==="wide")return{cx:%d/2,cy:%d/2,s:0.3,ax:540,ay:960};if(k==="logo")return{cx:1770,cy:760,s:0.3,ax:540,ay:760};const c=cellC(k);return{cx:c[0],cy:c[1],s:1,ax:540,ay:770}};
// ---- logo made of tiles
const lg=document.getElementById("logo"),lx=lg.getContext("2d");lg.width=3420;lg.height=1400;
const og=document.createElement("canvas");og.width=171;og.height=70;const ox=og.getContext("2d");
ox.fillStyle="#fff";ox.beginPath();ox.roundRect(4,7,56,56,12);ox.fill();ox.globalCompositeOperation="destination-out";ox.fillRect(17,38,7,13);ox.fillRect(30,22,7,29);ox.fillRect(43,31,7,20);ox.globalCompositeOperation="source-over";
const ICON=ox.getImageData(0,0,171,70);const og2=document.createElement("canvas");og2.width=171;og2.height=70;const o2=og2.getContext("2d");o2.fillStyle="#fff";o2.font="900 40px Inter,Arial";const mw=o2.measureText("NEW-STAT").width;o2.font=`900 ${Math.floor(40*98/mw)}px Inter,Arial`;o2.textBaseline="middle";o2.fillText("NEW-STAT",68,38);const TXT=o2.getImageData(0,0,171,70);
let seed=7;const rnd=()=>{seed=(seed*16807)%%2147483647;return seed/2147483647};
const chips=[];for(let y=0;y<70;y++)for(let x=0;x<171;x++){const i=(y*171+x)*4;const ic=ICON.data[i+3]>128,tx=TXT.data[i+3]>128;if(!ic&&!tx)continue;const l=rnd();chips.push({x:x*20,y:y*20,c:ic?`hsl(22 100%% ${52+l*14}%%)`:`hsl(${214+l*12} 40%% ${78+l*18}%%)`,sx:(rnd()-.5)*5200,sy:(rnd()-.2)*6000,d:rnd()*1.2})}
let logoDone=-1;
function drawLogo(t){const k=t>2.6?1:0;if(k&&logoDone===1)return;logoDone=k;lx.clearRect(0,0,3420,1400);for(const c of chips){const p=k?1:E((t-0.1-c.d)/1.3);if(p<=0)continue;lx.globalAlpha=Math.min(1,p*1.6);lx.fillStyle=c.c;const x=c.x+(1-p)*c.sx,y=c.y+(1-p)*c.sy;lx.beginPath();lx.roundRect(x+2,y+2,16,16,4);lx.fill()}lx.globalAlpha=1}
const cells=[...document.querySelectorAll(".cell")];
function camAt(t){let prev=KEY("wide"),cur=prev;for(const c of CAMS){const k=KEY(c[2]);if(t>=c[0]){prev=k;cur=k;continue}if(t>=c[1]){const u=E((t-c[1])/(c[0]-c[1]));const dist=Math.hypot(k.cx-prev.cx,k.cy-prev.cy),dip=Math.min(.55,dist/9000);const s=Math.exp(Math.log(prev.s)*(1-u)+Math.log(k.s)*u)*(1-dip*Math.sin(Math.PI*u));return{cx:prev.cx+(k.cx-prev.cx)*u,cy:prev.cy+(k.cy-prev.cy)*u,s,ax:prev.ax+(k.ax-prev.ax)*u,ay:prev.ay+(k.ay-prev.ay)*u}}return prev===cur?cur:cur}return cur}
function payV(t){const u=E((t-PAY0)/3.4);return 223.11+(212.15-223.11)*u}
function setT(t){
  drawLogo(t);
  const c=camAt(t),sw=Math.sin(t*.55)*5,sh=Math.cos(t*.4)*4;
  document.getElementById("world").style.transform=`translate(${c.ax-c.cx*c.s+sw}px,${c.ay-c.cy*c.s+sh}px) scale(${c.s})`;
  for(const el of cells){const k=el.id,ts=CUE[k],on=O((t-(ts[0]-.9))/.6);el.classList.toggle("on",on>.3);el.querySelector(".ph").style.opacity=1-on;
    el.querySelectorAll(":scope > .r").forEach((r,i)=>{const t0=ts[Math.min(i,ts.length-1)]+(i>=ts.length?(i-ts.length+1)*.22:0);const p=O((t-t0)/.6);r.style.opacity=p;r.style.transform=`translateY(${(1-p)*46}px) scale(${.95+.05*p})`;
      r.querySelectorAll(".cnt").forEach(n=>{const v=+n.dataset.v,d=+n.dataset.d;n.textContent=n.dataset.pre+(v*E((t-t0)/1.1)).toFixed(d)+n.dataset.suf});r.querySelectorAll(".grow").forEach(g=>{g.style.transform=`scaleX(${E((t-t0-.2)/.9)})`;g.style.transformOrigin="0 50%%"})})}
  // payroll scene
  const v=payV(t),A2=221.686,under=v<A2,bar=document.getElementById("payBar");bar.style.width=((v*1e6-150e6)/90e6*960)+"px";bar.style.background=under?(v>213.7?"#e2733a":"#2fa36b"):"#d94b4b";
  const pn=document.getElementById("payNum");pn.textContent="$"+v.toFixed(1)+"M";pn.style.color=bar.style.background;document.getElementById("payLab").textContent=under?"NUGGETS PAYROLL AFTER THE TRADE":"NUGGETS PAYROLL BEFORE THE TRADE";
  const k=under?Math.min(1,(A2-v)/1.8):0,pill=document.getElementById("payPill");pill.style.opacity=Math.min(1,k*1.6);pill.style.transform=`scale(${.6+.4*Math.min(1,k*1.4)+.06*Math.max(0,1-Math.abs(k-.55)*4)})`;
  // overlays
  document.getElementById("top").style.opacity=O((t-0.8)/.7);
  let li=-1;LT.forEach((l,i)=>{if(t>=l[0])li=i});if(li>=0){const l=LT[li],p=O((t-l[0])/.5),h=(li===8&&under)?"After: out of the second apron":l[1],s=(li===8)?(v.toFixed(1)>=0?"$"+v.toFixed(1)+"M against a $221.7M line.":""):l[2];const e=document.getElementById("lt");e.style.opacity=p;e.style.transform=`translateY(${(1-p)*40}px)`;e.querySelector("h2").textContent=h;e.querySelector("p").textContent=s}
  const tk=document.querySelector("#tk div");tk.style.transform=`translateX(${-((t*170)%%__TW__)}px)`;
}
'''
def build_html():
    sl = json.dumps(SLOTS)
    js = (JS % (PX, PY, RP, CW, CH, PAY0, TOTAL, WORLD_W, WORLD_H)).replace("__CAMS__", json.dumps(CAMS)).replace("__CUE__", json.dumps(CUE)).replace("__LT__", json.dumps(LT)).replace("__SL__", sl)
    body = f'<div id="world"><canvas id="logo"></canvas>{e1()}{e2()}{e3()}{card("E4",0)}{card("E5",1)}{card("E6",2)}{e7()}{e8()}{e9()}</div>' \
           f'<div id="top"><span class=brk>BREAKING</span><span class=tg>TRADE</span><span class=br>NEW-STAT</span></div><div id="lt"><h2></h2><p></p></div><div id="tk"><div>{TICK*4}</div></div>'
    return f"<!doctype html><meta charset=utf-8><style>{CSS}</style>{body}<script>{js}</script>"

def render(a, b, html_path):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": W, "height": H}); pg.goto("file://" + html_path); pg.wait_for_timeout(700)
        for i in range(a, b):
            pg.evaluate(f"setT({i/FPS})"); pg.screenshot(path=f"{FR}/{i:05d}.jpg", type="jpeg", quality=90)
        br.close()

def main():
    os.makedirs(FR, exist_ok=True); html = build_html()
    # ticker width placeholder is replaced after measuring: measure once here
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": W, "height": H}); pg.set_content(f'<style>{CSS}</style><div id=tk><div style="position:static;display:inline-block">{TICK}</div></div>'); tw = pg.evaluate("document.querySelector('#tk div').getBoundingClientRect().width"); br.close()
    html = html.replace("__TW__", str(tw)).replace("%%", "%").replace('<div>' + TICK * 4 + '</div>', '<div>' + TICK * 4 + '</div>')
    hp = "/tmp/table.html"; open(hp, "w").write(html)
    n = int(TOTAL * FPS); half = n // 2
    ps = [Process(target=render, args=(0, half, hp)), Process(target=render, args=(half, n, hp))]
    [p.start() for p in ps]; [p.join() for p in ps]
    # light music under the voice (no sound effects), ducked while talking
    import importlib.util
    sp = importlib.util.spec_from_file_location("mv", "make_video.py"); mv = importlib.util.module_from_spec(sp); sp.loader.exec_module(mv)
    mv.make_music(TOTAL, [{"t": PAY0 + 1.2, "k": "pop"}], "/tmp/bed.wav")
    fc = ("[1:a]loudnorm=I=-16:TP=-1.5:LRA=11,asplit=2[vo][vsc];[2:a]volume=0.5,aformat=sample_rates=44100:channel_layouts=stereo[mus];"
          "[mus][vsc]sidechaincompress=threshold=0.02:ratio=10:attack=30:release=500:makeup=1[duck];[vo]aformat=sample_rates=44100:channel_layouts=stereo[vst];"
          "[vst][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{FR}/%05d.jpg", "-i", VOICE, "-i", "/tmp/bed.wav", "-filter_complex", fc, "-map", "0:v", "-map", "[aout]", "-t", f"{TOTAL:.2f}",
                    "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", OUT + ".tmp.mp4"], check=True)
    os.replace(OUT + ".tmp.mp4", OUT); print("done")

if __name__ == "__main__":
    main()
