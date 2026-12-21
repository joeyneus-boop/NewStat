"""Thunder video (1080x1920, ~62 s): each slide's pieces load in one by one, bars grow, light music, no sound effects. Usage: python make_thunder_video.py"""
import re, os, subprocess, importlib.util
from multiprocessing import Process
import make_thunder_post as P
W, H, FPS = 1080, 1920, 30
DUR = [6, 8, 8, 8, 7, 7, 7, 6, 6, 8]; XF = 0.45
TOTAL = sum(DUR)
FR = "/tmp/thv"; OUT = "posts/thunder/thunder-video.mp4"
css = re.search(r"<style>(.*?)</style>", P.S_[0], re.S).group(1)
parts = []
for h in P.S_:
    bg, inner = re.search(r'<body style="background:(.*?)">(.*)</body>', h, re.S).groups()
    parts.append(f'<div class="sl" style="background:{bg}">{inner}</div>')
HTML = f'''<!doctype html><meta charset=utf-8><style>{css}
html,body{{margin:0;width:1080px;height:1920px;overflow:hidden;background:#070b14}}
.sl{{position:absolute;left:0;top:0;width:1080px;height:1920px;overflow:hidden;opacity:0}}
.sl .body{{top:110px;height:1480px;padding:20px 54px 0}} .sl .zw{{zoom:1.22;width:795px}}
.sl .lt{{top:1600px;height:320px}} .sl .lt h2{{font-size:60px}} .sl .lt p{{font-size:33px}} .sl .foot{{top:1560px}}
.sl .top{{height:110px}} .sl .zw div[style*='font-size:250px']{{font-size:190px !important}} .sl .row span{{white-space:nowrap}}
</style>{"".join(parts)}<script>
const DUR={DUR},XF={XF},NS=DUR.length;let st=[0];for(let i=0;i<NS;i++)st.push(st[i]+DUR[i]);
const E=x=>{{x=Math.max(0,Math.min(1,x));return 1-Math.pow(1-x,3)}};
const sl=[...document.querySelectorAll('.sl')];
const items=sl.map(s=>{{const b=s.querySelector('.body');const zw=document.createElement('div');zw.className='zw';while(b.firstChild)zw.appendChild(b.firstChild);b.appendChild(zw);
  let out=[];[...zw.children].forEach(c=>{{if(c.tagName==='STYLE')return;const t=c.tagName==='TABLE'?[...c.querySelectorAll('tr')]:[...c.children];
    if(t.length>=5&&c.tagName!=='TABLE'&&!c.classList.contains('card')&&c.children.length>=5)out.push(...t);else if(c.tagName==='TABLE')out.push(...t);else out.push(c)}});
  const bars=[...zw.querySelectorAll('div')].filter(d=>/border-radius:(4px 4px 0 0|10px 10px 0 0)/.test(d.getAttribute('style')||''));
  const hb=[...zw.querySelectorAll('div')].filter(d=>/height:2[46]px/.test(d.getAttribute('style')||'')&&/width:\\d+%/.test(d.getAttribute('style')||''));
  bars.forEach(d=>d.style.transformOrigin='50% 100%');hb.forEach(d=>d.style.transformOrigin='0 50%');
  return {{out,bars,hb,lt:s.querySelector('.lt'),top:s.querySelector('.top')}}}});
function setT(t){{
  sl.forEach((s,i)=>{{const a=st[i],b=st[i+1],it=items[i];
    const vis=E((t-a)/XF)*(1-E((t-(b-XF*0.5))/XF*2));let o=i===0?(t<b-XF*.5?1:1-E((t-(b-XF*.5))/XF*2)):vis;
    if(i===NS-1&&t>b-XF)o=1;
    s.style.opacity=Math.max(0,Math.min(1,o));s.style.transform=`scale(${{1+0.004*(t-a)}})`;s.style.transformOrigin='50% 40%';
    if(t<a-0.1||t>b+0.1){{return}}
    const n=it.out.length,gap=Math.min(0.55,(DUR[i]-2.4)/Math.max(n,1));
    it.out.forEach((c,k)=>{{const p=E((t-a-0.5-k*gap)/0.55);c.style.opacity=p;c.style.transform=`translateY(${{(1-p)*38}}px)`}});
    const tb=a+0.5+Math.min(n,4)*gap*0.5;
    it.bars.forEach((d,k)=>{{d.style.transform=`scaleY(${{E((t-tb-k*0.035)/0.7)}})`}});
    it.hb.forEach((d,k)=>{{d.style.transform=`scaleX(${{E((t-a-0.7-k*0.14)/0.7)}})`}});
    const lp=E((t-a-0.2)/0.5);it.lt.style.transform=`translateY(${{(1-lp)*60}}px)`;it.lt.style.opacity=lp;
  }});
}}
</script>'''
open("/tmp/thv.html", "w").write(HTML)
def render(a, b):
    from playwright.sync_api import sync_playwright
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": W, "height": H}); pg.goto("file:///tmp/thv.html"); pg.wait_for_timeout(600)
        for i in range(a, b):
            pg.evaluate(f"setT({i/FPS})"); pg.screenshot(path=f"{FR}/{i:05d}.jpg", type="jpeg", quality=90)
        br.close()
if __name__ == "__main__":
    import sys
    os.makedirs(FR, exist_ok=True)
    if len(sys.argv) > 1 and sys.argv[1] == "test":
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(); pg = br.new_page(viewport={"width": W, "height": H}); errs = []; pg.on("pageerror", lambda e: errs.append(str(e)[:200])); pg.goto("file:///tmp/thv.html"); pg.wait_for_timeout(600)
            for t in [1.5, 4, 10, 18, 24, 36, 43, 50, 56, 60]:
                pg.evaluate(f"setT({t})"); pg.screenshot(path=f"/tmp/thv_{t}.jpg", type="jpeg", quality=80)
            print(errs); br.close()
        sys.exit()
    n = int(TOTAL * FPS); h = n // 2
    ps = [Process(target=render, args=(0, h)), Process(target=render, args=(h, n))]; [p.start() for p in ps]; [p.join() for p in ps]
    sp = importlib.util.spec_from_file_location("mv", "make_video.py"); mv = importlib.util.module_from_spec(sp); sp.loader.exec_module(mv)
    mv.make_music(TOTAL, [], "/tmp/thbed.wav")
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(FPS), "-i", f"{FR}/%05d.jpg", "-i", "/tmp/thbed.wav", "-af", f"afade=t=out:st={TOTAL-2}:d=2", "-map", "0:v", "-map", "1:a", "-t", str(TOTAL), "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k", OUT + ".tmp.mp4"], check=True)
    os.replace(OUT + ".tmp.mp4", OUT); print("done")
