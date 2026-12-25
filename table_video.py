"""Shared 'tiles on the table' video: a wide shot of a tile-built New-Stat logo, then the camera visits each slide on the table while its pieces load in.
make_table_video(slides, dur, out, css, accent) -> slides = list of (background_css, inner_html). Light music, no sound effects."""
import json, os, subprocess, sys, importlib.util
from multiprocessing import Process
W, H, FPS = 1080, 1920, 30
CW, CH, PX, PY, PITX, PITY = 1080, 1350, 60, 1520, 1140, 1410
LOGOJS = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "table_logo.js")).read()

def build_html(slides, dur, css, accent):
    n = len(slides); arr = [4.4 + sum(dur[:i]) for i in range(n)]; total = round(arr[-1] + dur[-1] + 4.0, 1); rows = (n + 2) // 3
    slot = {i: (i % 3, i // 3) for i in range(n)}; cells = ""
    for i, (bg, inner) in enumerate(slides):
        cx, cy = slot[i]
        cells += f'<div class="cell" id="c{i}" style="left:{PX+cx*PITX}px;top:{PY+cy*PITY}px"><div class="sb" style="background:{bg}">{inner}</div><div class="ph"><i></i><i></i><i></i><i></i></div></div>'
    html = f'''<!doctype html><meta charset=utf-8><style>{css}
html,body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:#05080f}}
#world{{position:absolute;left:0;top:0;width:3600px;height:{PY+rows*PITY+80}px;transform-origin:0 0;background-color:#070c18;background-image:linear-gradient(rgba(90,120,180,.07) 2px,transparent 2px),linear-gradient(90deg,rgba(90,120,180,.07) 2px,transparent 2px);background-size:60px 60px}}
.cell{{position:absolute;width:{CW}px;height:{CH}px;border-radius:44px;overflow:hidden;border:4px solid rgba(255,255,255,.12);background:#0b1220}}
.cell .sb{{position:absolute;left:0;top:0;width:1080px;height:1350px;overflow:hidden}} .ph{{position:absolute;inset:0;background:#0b1220}} .ph i{{position:absolute;left:80px;height:70px;border-radius:16px;background:rgba(255,255,255,.07)}}
.ph i:nth-child(1){{top:160px;width:620px}}.ph i:nth-child(2){{top:340px;width:860px;height:200px}}.ph i:nth-child(3){{top:640px;width:760px;height:200px}}.ph i:nth-child(4){{top:940px;width:520px}}
#logo{{position:absolute;left:60px;top:60px;width:3420px;height:1400px}}
</style><div id="world"><canvas id="logo"></canvas>{cells}</div><script>
const DUR={json.dumps(dur)},ARR={json.dumps(arr)},N={n},TOTAL={total},SLOT={json.dumps(slot)},PX={PX},PY={PY},PITX={PITX},PITY={PITY},CW={CW},CH={CH};
const E=(x)=>{{x=Math.max(0,Math.min(1,x));return x<.5?4*x*x*x:1-Math.pow(-2*x+2,3)/2}},O=(x)=>{{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)}};
const KEY=i=>{{if(i==="logo")return{{cx:1770,cy:760,s:0.3,ax:540,ay:760}};const s=SLOT[i];return{{cx:PX+s[0]*PITX+CW/2,cy:PY+s[1]*PITY+CH/2,s:1,ax:540,ay:960}}}};
{LOGOJS}
const cells=[...document.querySelectorAll('.cell')];
const items=cells.map(c=>{{const sb=c.querySelector('.sb'),b=sb.querySelector('.body');let out=[],bars=[],hb=[];
  if(b){{const zw=document.createElement('div');while(b.firstChild)zw.appendChild(b.firstChild);b.appendChild(zw);
    [...zw.children].forEach(ch=>{{if(ch.tagName==='STYLE')return;const t=ch.tagName==='TABLE'?[...ch.querySelectorAll('tr')]:[...ch.children];
      if(ch.tagName==='TABLE')out.push(...t);else if(ch.children.length>=5&&!ch.classList.contains('card')&&!ch.classList.contains('tile'))out.push(...t);else out.push(ch)}});
    bars=[...zw.querySelectorAll('div')].filter(d=>/border-radius:(4px 4px 0 0|10px 10px 0 0)/.test(d.getAttribute('style')||''));
    hb=[...zw.querySelectorAll('div')].filter(d=>/height:2[46]px/.test(d.getAttribute('style')||'')&&/width:\\d+%/.test(d.getAttribute('style')||''));
    bars.forEach(d=>d.style.transformOrigin='50% 100%');hb.forEach(d=>d.style.transformOrigin='0 50%')}}
  else out=[...sb.children];
  return{{out,bars,hb,top:sb.querySelector('.top'),lt:sb.querySelector('.lt'),foot:sb.querySelector('.foot'),ph:c.querySelector('.ph')}}}});
const CAMS=[];for(let i=0;i<N;i++)CAMS.push([ARR[i],ARR[i]-1.7,i]);CAMS.push([TOTAL-0.4,ARR[N-1]+DUR[N-1]-0.2,"logo"]);
function camAt(t){{let prev=KEY("logo");for(const c of CAMS){{const k=KEY(c[2]);if(t>=c[0]){{prev=k;continue}}if(t>=c[1]){{const u=E((t-c[1])/(c[0]-c[1]));const dist=Math.hypot(k.cx-prev.cx,k.cy-prev.cy),dip=Math.min(.5,dist/9000);const s=Math.exp(Math.log(prev.s)*(1-u)+Math.log(k.s)*u)*(1-dip*Math.sin(Math.PI*u));return{{cx:prev.cx+(k.cx-prev.cx)*u,cy:prev.cy+(k.cy-prev.cy)*u,s,ax:prev.ax+(k.ax-prev.ax)*u,ay:prev.ay+(k.ay-prev.ay)*u}}}}return prev}}return prev}}
function setT(t){{
  drawLogo(t);const c=camAt(t);let push=1;for(let i=0;i<N;i++)if(t>=ARR[i]&&t<ARR[i]+DUR[i])push=1+0.035*E((t-ARR[i])/DUR[i]);
  const sw=Math.sin(t*.55)*4,sh=Math.cos(t*.4)*3,s=c.s*(c.s>.9?push:1);
  document.getElementById("world").style.transform=`translate(${{c.ax-c.cx*s+sw}}px,${{c.ay-c.cy*s+sh}}px) scale(${{s}})`;
  cells.forEach((el,i)=>{{const a=ARR[i],it=items[i],on=O((t-(a-1.0))/.5);it.ph.style.opacity=1-on;el.style.borderColor=on>.3?"{accent}99":"rgba(255,255,255,.12)";
    const n=it.out.length,gap=Math.min(0.55,(DUR[i]-2.4)/Math.max(n,1));
    [it.top,it.foot].forEach(x=>x&&(x.style.opacity=O((t-a-0.1)/.5)));
    it.out.forEach((ch,k)=>{{const p=O((t-a-0.4-k*gap)/0.55);ch.style.opacity=p;ch.style.transform=`translateY(${{(1-p)*38}}px)`}});
    const tb=a+0.5+Math.min(n,4)*gap*0.5;
    it.bars.forEach((d,k)=>d.style.transform=`scaleY(${{E((t-tb-k*0.035)/0.7)}})`);it.hb.forEach((d,k)=>d.style.transform=`scaleX(${{E((t-a-0.7-k*0.14)/0.7)}})`);
    if(it.lt){{const lp=O((t-a-0.2)/0.5);it.lt.style.opacity=lp;it.lt.style.transform=`translateY(${{(1-lp)*50}}px)`}}}});
}}
</script>'''
    return html, total

def _render(a, b, html_path, fr):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": W, "height": H}); pg.goto("file://" + html_path)
        try: pg.wait_for_load_state("networkidle", timeout=8000)
        except Exception: pass
        pg.wait_for_timeout(800)
        for i in range(a, b):
            pg.evaluate(f"setT({i/FPS})"); pg.screenshot(path=f"{fr}/{i:05d}.jpg", type="jpeg", quality=90)
        br.close()

def make_table_video(slides, dur, out, css, accent="#ff7a2f", work="/tmp/tv"):
    os.makedirs(work, exist_ok=True); html, total = build_html(slides, dur, css, accent); hp = os.path.abspath(work + "/tv.html"); open(hp, "w").write(html)
    n = int(total * FPS); h = n // 2
    ps = [Process(target=_render, args=(0, h, hp, work)), Process(target=_render, args=(h, n, hp, work))]; [p.start() for p in ps]; [p.join() for p in ps]
    sp = importlib.util.spec_from_file_location("mv", os.path.join(os.path.dirname(os.path.abspath(__file__)), "make_video.py")); mv = importlib.util.module_from_spec(sp); sp.loader.exec_module(mv)
    mv.make_music(total, [], work + "/bed.wav", xmas=os.environ.get("TV_XMAS") == "1")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{work}/%05d.jpg", "-i", work + "/bed.wav", "-af", f"afade=t=out:st={total-2}:d=2", "-map", "0:v", "-map", "1:a", "-t", str(total),
                    "-c:v", "libx264", "-crf", "21", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart", out + ".tmp.mp4"], check=True)
    os.replace(out + ".tmp.mp4", out)
    for f in os.listdir(work):
        if f.endswith(".jpg"): os.remove(f"{work}/{f}")
    return total
