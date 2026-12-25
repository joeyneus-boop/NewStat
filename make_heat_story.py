"""Story (1080x1920) video: the last time the Heat lost by 40+.
Facts: Basketnews/AP (Game 4, 2025 East R1, CLE 138-83); ESPN/NBA.com/AP (Dec 29 2020, MIL 144-97); Yahoo/ClutchPoints (this season's worst, CHI 143-110, Dec 23 2026)."""
import base64, os, subprocess, sys, shutil
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT); sys.path.insert(0, ROOT)
def logo(c): return "data:image/svg+xml;base64," + base64.b64encode(open(f"assets/logos/{c}.svg", "rb").read()).decode()
OR, RD = "#ffd23f", "#ff4d5a"
GR = "#3ddc97"
CAN = "repeating-linear-gradient(45deg,#fff 0 14px,#d4202f 14px 28px)"
SNOW = ",".join(f"radial-gradient(circle at {x}% {y}%,rgba(255,255,255,{o}) 0 {r}px,transparent {r+1}px)" for x, y, r, o in [(8,14,3,.7),(22,30,2,.5),(35,9,4,.6),(47,24,2,.5),(61,12,3,.7),(74,28,2,.6),(88,10,4,.6),(95,36,2,.5),(14,48,2,.5),(29,58,3,.6),(52,46,2,.4),(68,56,3,.6),(83,50,2,.5),(6,72,3,.6),(40,76,2,.5),(57,82,3,.5),(78,74,2,.6),(92,84,3,.6),(18,90,2,.5),(33,38,2,.4)])
BG = SNOW + ",radial-gradient(1100px 900px at 78% 0%,#14583c 0%,#0a2e20 55%,#06170f 100%)"
HTML = f'''<!doctype html><meta charset=utf-8><style>
@import url("https://fonts.googleapis.com/css2?family=Inter:wght@500;700;900&display=swap");
*{{box-sizing:border-box;margin:0}} body{{width:1080px;height:1920px;overflow:hidden;font-family:Inter,Arial,sans-serif;color:#fff;background:{BG}}}
.sc{{position:absolute;inset:0;padding:110px 70px;opacity:0}} .brand{{position:absolute;top:70px;left:70px;right:70px;display:flex;justify-content:space-between;font-weight:900;font-size:30px;letter-spacing:3px;color:#fff}}
.big{{font-size:430px;font-weight:900;line-height:.9;color:{RD};letter-spacing:-12px}} .k{{font-size:40px;font-weight:800;letter-spacing:4px;color:{OR}}}
.h{{font-size:84px;font-weight:900;line-height:1.05}} .p{{font-size:40px;font-weight:700;color:#e3f3ea;line-height:1.3}}
.card{{background:rgba(0,0,0,.38);border-radius:30px;padding:34px 40px;border-left:10px solid {RD}}} .row{{display:flex;align-items:center}}
.pill{{display:inline-block;background:{RD};color:#fff;font-weight:900;font-size:30px;padding:10px 22px;border-radius:40px;letter-spacing:2px}}
</style>
<div style="position:absolute;top:0;left:0;right:0;height:26px;background:{CAN}"></div><div class=brand style="top:96px"><span>NEW-STAT</span><span>@newstat.app</span></div>
<div class=sc id=s1 style="padding-top:380px"><div class=k>CHRISTMAS DAY, TD GARDEN</div><div class=big id=n style="margin-top:30px">0</div>
<div class=h style="margin-top:10px">points. Ouch, Miami.</div>
<div class="card" id=sc1 style="margin-top:70px"><div class=row style="justify-content:space-between"><div class=row style="gap:22px"><img src="{logo("bos")}" width=110><div style="font-size:52px;font-weight:900">Celtics</div></div><div style="font-size:110px;font-weight:900">131</div></div>
<div class=row style="justify-content:space-between;margin-top:14px"><div class=row style="gap:22px"><img src="{logo("mia")}" width=110><div style="font-size:52px;font-weight:900">Heat</div></div><div style="font-size:110px;font-weight:900;color:{RD}">85</div></div></div>
<div class=p id=t1 style="margin-top:70px">Boston led 60-41 at the half and never let up.</div></div>
<div class=sc id=s2 style="padding-top:350px"><div class=k>THE LAST TIME THE HEAT LOST BY 40+</div><div class=h style="margin-top:20px">Today. Before this: Dec 2020</div>
<div class=card id=c1 style="margin-top:80px"><div class=row style="justify-content:space-between"><div style="font-size:120px;font-weight:900;color:{RD};line-height:1;width:240px">4th</div><div class=p style="width:560px">worst regular-season loss in Heat history, behind 68, 47 and 47</div></div></div>
<div class=card id=c2 style="margin-top:44px;border-left-color:{GR}"><div class=row style="justify-content:space-between"><div style="font-size:120px;font-weight:900;color:{GR};line-height:1;width:240px">47</div><div class=p style="width:560px">the one before: Bucks 144, Heat 97 on Dec 29, 2020</div></div></div>
<div class=card id=c3 style="margin-top:44px;border-left-color:{OR}"><div class=row style="justify-content:space-between"><div style="font-size:120px;font-weight:900;line-height:1;color:{OR};width:240px">55</div><div class=p style="width:560px">the last in the playoffs: Cavs 138, Heat 83 in April 2025</div></div></div></div>
<div class=sc id=s3 style="padding-top:380px"><div class=k>AFTER THE GIFT EXCHANGE</div><div class=h style="margin-top:20px">Boston stays on top of the East</div>
<div class="card" id=d1 style="margin-top:60px"><div class=row style="justify-content:space-between"><div style="font-size:52px;font-weight:900">Celtics</div><div style="font-size:90px;font-weight:900;color:{GR}">23-8</div></div>
<div class=row style="justify-content:space-between;margin-top:10px"><div style="font-size:52px;font-weight:900">Heat</div><div style="font-size:90px;font-weight:900;color:{RD}">20-11</div></div></div>
<div class=p id=d2 style="margin-top:70px">Miami came in 20-10 and second in the East. A 46-point lesson, wrapped for Christmas.</div>
<div id=d3 style="margin-top:130px"><span class=pill>NEWSTAT.APP</span><div class=p style="margin-top:22px">Every stat, every season. Merry Christmas!</div></div></div>
<script>
const E=(a,b,t)=>Math.min(1,Math.max(0,(t-a)/(b-a))), ez=x=>1-Math.pow(1-x,3), $=i=>document.getElementById(i);
function pop(id,a,t,dy=40){{const p=ez(E(a,a+.5,t));$(id).style.opacity=p;$(id).style.transform=`translateY(${{(1-p)*dy}}px)`}}
function setT(t){{t=t/1.65;
  const o=(a,b)=>E(a,a+.4,t)*(1-E(b-.4,b,t));
  $("s1").style.opacity=o(0,5.2);$("s2").style.opacity=o(5.0,10.4);$("s3").style.opacity=E(10.2,10.6,t);
  $("n").textContent=Math.round(46*ez(E(.3,2.2,t)));
  pop("sc1",1.4,t);pop("t1",2.4,t,20);
  pop("c1",5.6,t);pop("c2",6.6,t);pop("c3",7.8,t);
  pop("d1",11.0,t);pop("d2",12.2,t,20);pop("d3",13.4,t,20);
}}
setT(0);</script>'''
def render(out, dur=26.0, fps=30, work="/tmp/heatstory"):
    from playwright.sync_api import sync_playwright
    import make_video as mv
    shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.set_content(HTML); pg.wait_for_timeout(1200)
        for i in range(int(dur * fps)):
            pg.evaluate(f"setT({i/fps})"); pg.screenshot(path=f"{work}/f{i:05d}.jpg", type="jpeg", quality=92)
        b.close()
    mv.make_music(dur, [], f"{work}/bed.wav", xmas=True)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{work}/f%05d.jpg", "-i", f"{work}/bed.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out + ".tmp.mp4"], check=True)
    os.replace(out + ".tmp.mp4", out)
if __name__ == "__main__":
    os.makedirs("posts/heat", exist_ok=True)
    if sys.argv[1:] == ["frames"]:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.set_content(HTML); pg.wait_for_timeout(1500)
            for k, t in enumerate((5.5, 15.0, 25.0), 1): pg.evaluate(f"setT({t})"); pg.screenshot(path=f"posts/heat/story-{k}.png")
            b.close()
    else: render("posts/heat/heat-story.mp4")
