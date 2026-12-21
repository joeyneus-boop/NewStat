"""Thunder video, 'tiles on the table' version: wide shot of the New-Stat logo built from tiles, then the camera glides to each slide on the table
as its pieces load in. Light music, no sound effects. Usage: python make_thunder_table.py [test]"""
import re, os, sys, json, subprocess, importlib.util
from multiprocessing import Process
import make_thunder_post as P
W, H, FPS = 1080, 1920, 30
DUR = [6, 8, 8, 8, 7, 7, 7, 6, 6, 8]; N = len(DUR)
CW, CH, PX, PY, PITX, PITY = 1080, 1350, 60, 1520, 1140, 1410
ARR = [4.4 + sum(DUR[:i]) for i in range(N)]; TOTAL = round(ARR[-1] + DUR[-1] + 4.0, 1)
FR = "/tmp/tht"; OUT = "posts/thunder/thunder-table-video.mp4"
SL = {i: (i % 3, i // 3) for i in range(N)}
css = re.search(r"<style>(.*?)</style>", P.S_[0], re.S).group(1).replace("body{width:1080px;height:1350px;", ".sb{width:1080px;height:1350px;")
cells = ""
for i, h in enumerate(P.S_):
    bg, inner = re.search(r'<body style="background:(.*?)">(.*)</body>', h, re.S).groups()
    cx, cy = SL[i]
    cells += f'<div class="cell" id="c{i}" style="left:{PX+cx*PITX}px;top:{PY+cy*PITY}px"><div class="sb" style="background:{bg}">{inner}</div><div class="ph"><i></i><i></i><i></i><i></i></div></div>'
logojs = open("/tmp/logojs.txt").read().replace("%%", "%")
HTML = f'''<!doctype html><meta charset=utf-8><style>{css}
html,body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:#05080f}}
#world{{position:absolute;left:0;top:0;width:3600px;height:7300px;transform-origin:0 0;background-color:#070c18;background-image:linear-gradient(rgba(90,120,180,.07) 2px,transparent 2px),linear-gradient(90deg,rgba(90,120,180,.07) 2px,transparent 2px);background-size:60px 60px}}
.cell{{position:absolute;width:{CW}px;height:{CH}px;border-radius:44px;overflow:hidden;border:4px solid rgba(255,255,255,.12);background:#0b1220}}
.cell .sb{{position:absolute;left:0;top:0}} .ph{{position:absolute;inset:0;background:#0b1220}} .ph i{{position:absolute;left:80px;height:70px;border-radius:16px;background:rgba(255,255,255,.07)}}
.ph i:nth-child(1){{top:160px;width:620px}}.ph i:nth-child(2){{top:340px;width:860px;height:200px}}.ph i:nth-child(3){{top:640px;width:760px;height:200px}}.ph i:nth-child(4){{top:940px;width:520px}}
#logo{{position:absolute;left:60px;top:60px;width:3420px;height:1400px}}
</style><div id="world"><canvas id="logo"></canvas>{cells}</div><script>
const DUR={DUR},ARR={ARR},N={N},TOTAL={TOTAL},SLOT={json.dumps(SL)},PX={PX},PY={PY},PITX={PITX},PITY={PITY},CW={CW},CH={CH};
const E=(x)=>{{x=Math.max(0,Math.min(1,x));return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2}},O=(x)=>{{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)}};
const KEY=i=>{{if(i==="logo")return{{cx:1770,cy:760,s:0.3,ax:540,ay:760}};const s=SLOT[i];return{{cx:PX+s[0]*PITX+CW/2,cy:PY+s[1]*PITY+CH/2,s:1,ax:540,ay:960}}}};
{logojs}
const cells=[...document.querySelectorAll('.cell')];
const items=cells.map(c=>{{const sb=c.querySelector('.sb'),b=sb.querySelector('.body');const zw=document.createElement('div');while(b.firstChild)zw.appendChild(b.firstChild);b.appendChild(zw);
  let out=[];[...zw.children].forEach(ch=>{{if(ch.tagName==='STYLE')return;const t=ch.tagName==='TABLE'?[...ch.querySelectorAll('tr')]:[...ch.children];
    if(ch.tagName==='TABLE')out.push(...t);else if(ch.children.length>=5&&!ch.classList.contains('card'))out.push(...t);else out.push(ch)}});
  const bars=[...zw.querySelectorAll('div')].filter(d=>/border-radius:(4px 4px 0 0|10px 10px 0 0)/.test(d.getAttribute('style')||''));
  const hb=[...zw.querySelectorAll('div')].filter(d=>/height:2[46]px/.test(d.getAttribute('style')||'')&&/width:\\d+%/.test(d.getAttribute('style')||''));
  bars.forEach(d=>d.style.transformOrigin='50% 100%');hb.forEach(d=>d.style.transformOrigin='0 50%');
  return{{out,bars,hb,top:sb.querySelector('.top'),lt:sb.querySelector('.lt'),foot:sb.querySelector('.foot'),ph:c.querySelector('.ph')}}}});
// camera: wide logo -> each cell -> back to logo
const CAMS=[];for(let i=0;i<N;i++)CAMS.push([ARR[i],ARR[i]-1.7,i]);CAMS.push([TOTAL-0.4,ARR[N-1]+DUR[N-1]-0.2,"logo"]);
function camAt(t){{let prev=KEY("logo");for(const c of CAMS){{const k=KEY(c[2]);if(t>=c[0]){{prev=k;continue}}if(t>=c[1]){{const u=E((t-c[1])/(c[0]-c[1]));const dist=Math.hypot(k.cx-prev.cx,k.cy-prev.cy),dip=Math.min(.5,dist/9000);const s=Math.exp(Math.log(prev.s)*(1-u)+Math.log(k.s)*u)*(1-dip*Math.sin(Math.PI*u));return{{cx:prev.cx+(k.cx-prev.cx)*u,cy:prev.cy+(k.cy-prev.cy)*u,s,ax:prev.ax+(k.ax-prev.ax)*u,ay:prev.ay+(k.ay-prev.ay)*u}}}}return prev}}return prev}}
function setT(t){{
  drawLogo(t);const c=camAt(t);let push=1;for(let i=0;i<N;i++)if(t>=ARR[i]&&t<ARR[i]+DUR[i])push=1+0.035*E((t-ARR[i])/DUR[i]);
  const sw=Math.sin(t*.55)*4,sh=Math.cos(t*.4)*3,s=c.s*(c.s>.9?push:1);
  document.getElementById("world").style.transform=`translate(${{c.ax-c.cx*s+sw}}px,${{c.ay-c.cy*s+sh}}px) scale(${{s}})`;
  cells.forEach((el,i)=>{{const a=ARR[i],it=items[i],on=O((t-(a-1.0))/.5);it.ph.style.opacity=1-on;el.style.borderColor=on>.3?"rgba(43,155,234,.6)":"rgba(255,255,255,.12)";
    const n=it.out.length,gap=Math.min(0.55,(DUR[i]-2.4)/Math.max(n,1));
    [it.top,it.foot].forEach(x=>x&&(x.style.opacity=O((t-a-0.1)/.5)));
    it.out.forEach((ch,k)=>{{const p=O((t-a-0.4-k*gap)/0.55);ch.style.opacity=p;ch.style.transform=`translateY(${{(1-p)*38}}px)`}});
    const tb=a+0.5+Math.min(n,4)*gap*0.5;
    it.bars.forEach((d,k)=>d.style.transform=`scaleY(${{E((t-tb-k*0.035)/0.7)}})`);it.hb.forEach((d,k)=>d.style.transform=`scaleX(${{E((t-a-0.7-k*0.14)/0.7)}})`);
    const lp=O((t-a-0.2)/0.5);it.lt.style.opacity=lp;it.lt.style.transform=`translateY(${{(1-lp)*50}}px)`}});
}}
</script>'''
open("/tmp/tht.html", "w").write(HTML)
def render(a, b):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": W, "height": H}); pg.goto("file:///tmp/tht.html"); pg.wait_for_timeout(700)
        for i in range(a, b):
            pg.evaluate(f"setT({i/FPS})"); pg.screenshot(path=f"{FR}/{i:05d}.jpg", type="jpeg", quality=90)
        br.close()
if __name__ == "__main__":
    os.makedirs(FR, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(); pg = br.new_page(viewport={"width": W, "height": H}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.goto("file:///tmp/tht.html"); pg.wait_for_timeout(700)
            for t in [0.5, 2.2, 3.6, 5.5, 10, 15, 28, 40, 55, 72, 80]:
                pg.evaluate(f"setT({t})"); pg.screenshot(path=f"/tmp/tht_{t}.jpg", type="jpeg", quality=80)
            print(errs, TOTAL); br.close()
        sys.exit()
    n = int(TOTAL * FPS); h = n // 2
    ps = [Process(target=render, args=(0, h)), Process(target=render, args=(h, n))]; [p.start() for p in ps]; [p.join() for p in ps]
    sp = importlib.util.spec_from_file_location("mv", "make_video.py"); mv = importlib.util.module_from_spec(sp); sp.loader.exec_module(mv)
    mv.make_music(TOTAL, [], "/tmp/thbed.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{FR}/%05d.jpg", "-i", "/tmp/thbed.wav", "-af", f"afade=t=out:st={TOTAL-2}:d=2", "-map", "0:v", "-map", "1:a", "-t", str(TOTAL), "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", OUT + ".tmp.mp4"], check=True)
    os.replace(OUT + ".tmp.mp4", OUT); print("done")
