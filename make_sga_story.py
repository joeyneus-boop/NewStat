"""Story (1080x1920) video: the last time the Heat lost by 40+.
Facts: Basketnews/AP (Game 4, 2025 East R1, CLE 138-83); ESPN/NBA.com/AP (Dec 29 2020, MIL 144-97); Yahoo/ClutchPoints (this season's worst, CHI 143-110, Dec 23 2026)."""
import base64, os, subprocess, sys, shutil
ROOT = os.path.dirname(os.path.abspath(__file__)); os.chdir(ROOT); sys.path.insert(0, ROOT)
def logo(c): return "data:image/svg+xml;base64," + base64.b64encode(open(f"assets/logos/{c}.svg", "rb").read()).decode()
OR, RD = "#ff7a3d", "#4db3ff"
BG = "radial-gradient(1100px 900px at 78% 0%,#0d3a66 0%,#071a30 55%,#030b16 100%)"
HTML = f'''<!doctype html><meta charset=utf-8><style>
@import url("https://fonts.googleapis.com/css2?family=Inter:wght@500;700;900&display=swap");
*{{box-sizing:border-box;margin:0}} body{{width:1080px;height:1920px;overflow:hidden;font-family:Inter,Arial,sans-serif;color:#fff;background:{BG}}}
.sc{{position:absolute;inset:0;padding:110px 70px;opacity:0}} .brand{{position:absolute;top:70px;left:70px;right:70px;display:flex;justify-content:space-between;font-weight:900;font-size:30px;letter-spacing:3px;color:#fff}}
.big{{font-size:430px;font-weight:900;line-height:.9;color:{RD};letter-spacing:-12px}} .k{{font-size:40px;font-weight:800;letter-spacing:4px;color:{OR}}}
.h{{font-size:84px;font-weight:900;line-height:1.05}} .p{{font-size:40px;font-weight:700;color:#cfe3f5;line-height:1.3}}
.card{{background:rgba(0,0,0,.38);border-radius:30px;padding:34px 40px;border-left:10px solid {RD}}} .row{{display:flex;align-items:center}}
.pill{{display:inline-block;background:{OR};color:#1a0a00;font-weight:900;font-size:30px;padding:10px 22px;border-radius:40px;letter-spacing:2px}}
</style>
<div class=brand style="top:96px"><span>NEW-STAT</span><span>@newstat.app</span></div>
<div class=sc id=s1 style="padding-top:330px"><div class=k>THUNDER HISTORY</div>
<div class=h style="margin-top:20px">SGA passes KD for the most 30-point games</div>
<div class="card" id=sc1 style="margin-top:70px"><div class=row style="justify-content:space-between"><div class=row style="gap:22px"><img src="{logo("okc")}" width=110><div style="font-size:52px;font-weight:900">Shai Gilgeous-Alexander</div></div></div>
<div style="font-size:230px;font-weight:900;color:{OR};line-height:1.05" id=n>0</div>
<div class=p style="margin-top:-10px">30-point games with OKC</div></div>
<div class="card" id=kd style="margin-top:40px;border-left-color:#8fb4d6"><div class=row style="justify-content:space-between"><div style="font-size:52px;font-weight:900">Kevin Durant</div><div style="font-size:110px;font-weight:900;color:#fff">239</div></div></div>
<div class=p id=t1 style="margin-top:50px">Since the franchise moved to Oklahoma City in 2008.</div></div>
<div class=sc id=s2 style="padding-top:330px"><div class=k>NOW LET'S LOOK AT THE ALL-TIME LIST</div><div class=h style="margin-top:20px">Most 30-point games, regular season</div>
<div class=card id=c1 style="margin-top:80px"><div class=row style="justify-content:space-between"><div style="font-size:52px;font-weight:900">LeBron James</div><div style="font-size:120px;font-weight:900;color:{OR};line-height:1">577</div></div></div>
<div class=card id=c2 style="margin-top:44px;border-left-color:{OR}"><div class=row style="justify-content:space-between"><div style="font-size:52px;font-weight:900">Michael Jordan</div><div style="font-size:120px;font-weight:900;line-height:1">562</div></div></div>
<div class=card id=c3 style="margin-top:44px;border-left-color:#8fb4d6"><div class=row style="justify-content:space-between"><div style="font-size:52px;font-weight:900">Wilt Chamberlain</div><div style="font-size:120px;font-weight:900;line-height:1">516</div></div></div>
<div class=p id=c4 style="margin-top:50px">Wilt also owns the single-season record: 78 games with 30+ in 1961-62.</div></div>
<div class=sc id=s3 style="padding-top:330px"><div class=k>NEXT UP</div><div class=h style="margin-top:20px">Longest streaks of 30-point games</div>
<div class="card" id=d1 style="margin-top:60px">
<div class=row style="justify-content:space-between"><div style="font-size:48px;font-weight:900">Wilt Chamberlain, 1961-62</div><div style="font-size:90px;font-weight:900;color:{OR}">65</div></div>
<div class=row style="justify-content:space-between;margin-top:14px"><div style="font-size:48px;font-weight:900">James Harden, 2018-19</div><div style="font-size:90px;font-weight:900">32</div></div>
<div class=row style="justify-content:space-between;margin-top:14px"><div style="font-size:48px;font-weight:900">Wilt Chamberlain, 1962</div><div style="font-size:90px;font-weight:900">31</div></div>
<div class=row style="justify-content:space-between;margin-top:14px"><div style="font-size:48px;font-weight:900">Wilt Chamberlain, 1960</div><div style="font-size:90px;font-weight:900">25</div></div>
<div class=row style="justify-content:space-between;margin-top:14px"><div style="font-size:48px;font-weight:900">Joel Embiid, 2023-24</div><div style="font-size:90px;font-weight:900">22</div></div></div>
<div class=p id=d2 style="margin-top:60px">Wilt's 65 in a row is still untouched.</div>
<div id=d3 style="margin-top:80px"><span class=pill>NEWSTAT.APP</span><div class=p style="margin-top:22px">Every stat, every season. Follow for daily breakdowns.</div></div></div>
<script>
const E=(a,b,t)=>Math.min(1,Math.max(0,(t-a)/(b-a))), ez=x=>1-Math.pow(1-x,3), $=i=>document.getElementById(i);
function pop(id,a,t,dy=40){{const p=ez(E(a,a+.5,t));$(id).style.opacity=p;$(id).style.transform=`translateY(${{(1-p)*dy}}px)`}}
function setT(t){{t=t/1.65;
  const o=(a,b)=>E(a,a+.4,t)*(1-E(b-.4,b,t));
  $("s1").style.opacity=o(0,5.4);$("s2").style.opacity=o(5.0,10.6);$("s3").style.opacity=E(10.2,10.6,t);
  $("n").textContent=Math.round(240*ez(E(.5,2.6,t)));
  pop("sc1",.6,t);pop("kd",2.0,t);pop("t1",3.0,t,20);
  pop("c1",5.6,t);pop("c2",6.6,t);pop("c3",7.8,t);pop("c4",9.0,t,20);
  pop("d1",11.0,t);pop("d2",13.0,t,20);pop("d3",14.0,t,20);
}}
setT(0);</script>'''
def render(out, dur=26.0, fps=30, work="/tmp/sgastory"):
    from playwright.sync_api import sync_playwright
    import make_video as mv
    shutil.rmtree(work, ignore_errors=True); os.makedirs(work)
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.set_content(HTML); pg.wait_for_timeout(1200)
        for i in range(int(dur * fps)):
            pg.evaluate(f"setT({i/fps})"); pg.screenshot(path=f"{work}/f{i:05d}.jpg", type="jpeg", quality=92)
        b.close()
    mv.make_music(dur, [], f"{work}/bed.wav", xmas=False)
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(fps), "-i", f"{work}/f%05d.jpg", "-i", f"{work}/bed.wav", "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", "-shortest", out + ".tmp.mp4"], check=True)
    os.replace(out + ".tmp.mp4", out)
if __name__ == "__main__":
    os.makedirs("posts/sga", exist_ok=True)
    if sys.argv[1:] == ["frames"]:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920}); pg.set_content(HTML); pg.wait_for_timeout(1500)
            for k, t in enumerate((5.5, 15.0, 25.0), 1): pg.evaluate(f"setT({t})"); pg.screenshot(path=f"posts/sga/story-{k}.png")
            b.close()
    else: render("posts/sga/sga-story.mp4")
