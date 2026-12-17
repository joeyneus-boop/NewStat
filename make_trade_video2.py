"""Second cut of the trade video: moving transitions, slow push-ins, an animated payroll scene, and the host's own voice track.
Usage: python make_trade_video2.py VOICE_FILE   (voice file = the recording with the voice on it; its audio is used as is)"""
import os, subprocess, sys
from playwright.sync_api import sync_playwright
import make_trade_post as T

VOICE = sys.argv[1]; TMP = "/tmp/tradevid"; OUT = "posts/trade/nuggets-clippers-trade-v2.mp4"
TOTAL = float(subprocess.check_output(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", VOICE]).decode())
SC = [("s1", 9, "slideleft"), ("s2", 11, "smoothleft"), ("s3", 10, "circleopen"), ("p0", 12, "slideleft"), ("p1", 12, "slideleft"), ("p2", 12, "wipeup"), ("s7", 10, "smoothleft"), ("s8", 10, "zoomin"), ("s9", 14, "circleclose"), ("s10", 0, None)]
SC[-1] = ("s10", round(TOTAL - sum(d for _, d, _ in SC[:-1]), 2), None)
TR = 0.5

def run(*a):
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", *a], check=True)

def payroll_frames():
    os.makedirs(f"{TMP}/pf", exist_ok=True); n = 105; A2 = 221.686e6
    ease = lambda t: 4 * t ** 3 if t < .5 else 1 - (-2 * t + 2) ** 3 / 2
    with sync_playwright() as pw:
        b = pw.chromium.launch(); pg = b.new_page(viewport={"width": 1080, "height": 1920})
        for i in range(n):
            v = T.before + (T.after - T.before) * ease(i / (n - 1)); under = v < A2
            col = "#2fa36b" if under else "#d94b4b"
            if under and v > T.after + 1.5e6: col = "#e2733a"
            pill = ""
            if under:
                k = min(1, (A2 - v) / 1.8e6); sc = .6 + .4 * min(1, k * 1.4) + .06 * max(0, 1 - abs(k - .55) * 4)
                pill = f'<div style="position:absolute;left:0;right:0;top:366px;text-align:center;opacity:{min(1, k*1.6)}"><span style="display:inline-block;transform:scale({sc});background:#2fa36b;color:#fff;font-weight:900;font-size:50px;padding:16px 34px;border-radius:14px;letter-spacing:1px">UNDER THE SECOND APRON</span></div>'
            html = T.chrome(T.payroll(v, "NUGGETS PAYROLL AFTER THE TRADE" if under else "NUGGETS PAYROLL", col) + pill, "After: out of the second apron" if under else "Before: over the second apron", f"{T.M(v)} against a {T.M(A2)} line.")
            pg.set_content(html); pg.screenshot(path=f"{TMP}/pf/{i:03d}.jpg", type="jpeg", quality=92)
        b.close()

def build_s9():
    run("-loop", "1", "-framerate", "30", "-i", f"{TMP}/s9a.png", "-t", "5", "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", f"{TMP}/s9_a.tmp.mp4")
    run("-framerate", "30", "-i", f"{TMP}/pf/%03d.jpg", "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", f"{TMP}/s9_b.tmp.mp4")
    run("-loop", "1", "-framerate", "30", "-i", f"{TMP}/pf/104.jpg", "-t", "6.5", "-vf", "format=yuv420p", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", f"{TMP}/s9_c.tmp.mp4")
    open(f"{TMP}/s9l.txt", "w").write("".join(f"file '{TMP}/s9_{x}.tmp.mp4'\n" for x in "abc"))
    run("-f", "concat", "-safe", "0", "-i", f"{TMP}/s9l.txt", "-c", "copy", f"{TMP}/s9.tmp.mp4"); os.replace(f"{TMP}/s9.tmp.mp4", f"{TMP}/s9.mp4")

def music():
    import numpy as np, importlib.util
    sp = importlib.util.spec_from_file_location("mv", "make_video.py"); mv = importlib.util.module_from_spec(sp); sp.loader.exec_module(mv)
    ev, t = [], 0.0
    for i in range(len(SC) - 1):
        t += SC[i][1]; ev.append({"t": t - .15, "k": "whoosh"})
    ev.append({"t": 5.0 + 0.6 + sum(d for _, d, _ in SC[:8]), "k": "pop"})  # payroll crosses the apron line
    mv.make_music(TOTAL, ev, f"{TMP}/bed.wav"); return f"{TMP}/bed.wav"

def main():
    bed = music(); payroll_frames(); build_s9()
    inputs, filt, labels = [], [], []
    for i, (k, d, _) in enumerate(SC):
        L = d + (TR if i < len(SC) - 1 else 0)
        if k == "s9":
            inputs += ["-i", f"{TMP}/s9.mp4"]; filt.append(f"[{i}:v]trim=duration={L},setpts=PTS-STARTPTS,fps=30,format=yuv420p[v{i}]")
        else:
            inputs += ["-loop", "1", "-framerate", "30", "-t", f"{L}", "-i", f"{TMP}/{k}.png"]
            filt.append(f"[{i}:v]scale=1458:2592,zoompan=z='min(1.0+0.00028*on,1.07)':x='iw/2-(iw/zoom/2)':y='ih/2-(ih/zoom/2)':d=1:s=1080x1920:fps=30,format=yuv420p[v{i}]")
    inputs += ["-loop", "1", "-i", f"{TMP}/ticker.png", "-i", VOICE, "-i", bed]
    cur, t = "v0", 0.0
    for i in range(1, len(SC)):
        t += SC[i - 1][1]; filt.append(f"[{cur}][v{i}]xfade=transition={SC[i-1][2]}:duration={TR}:offset={t:.2f}[x{i}]"); cur = f"x{i}"
    tw = float(open(f"{TMP}/tw.txt").read()) if os.path.exists(f"{TMP}/tw.txt") else 2600
    n = len(SC)
    filt.append(f"[{cur}][{n}:v]overlay=x='-mod(t*160\\,{tw:.0f})':y=1850:shortest=0[o]")
    filt.append(f"[o]fade=t=in:st=0:d=0.4,format=yuv420p[vout]")
    # voice up front, music underneath and ducked while the voice is talking
    filt.append(f"[{n+1}:a]loudnorm=I=-16:TP=-1.5:LRA=11,asplit=2[vo][vsc]")
    filt.append(f"[{n+2}:a]volume=0.5,aformat=sample_rates=44100:channel_layouts=stereo[mus]")
    filt.append("[mus][vsc]sidechaincompress=threshold=0.02:ratio=10:attack=30:release=500:makeup=1[duck]")
    filt.append("[vo]aformat=sample_rates=44100:channel_layouts=stereo[vst];[vst][duck]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[aout]")
    run(*inputs, "-filter_complex", ";".join(filt), "-map", "[vout]", "-map", "[aout]", "-t", f"{TOTAL:.2f}", "-c:v", "libx264", "-crf", "20", "-preset", "veryfast", "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "192k", OUT + ".tmp.mp4")
    os.replace(OUT + ".tmp.mp4", OUT); print("done", TOTAL)

if __name__ == "__main__":
    main()
