"""Original synth arrangement of public-domain carols (Jingle Bells, We Wish You a Merry Christmas): music-box lead, soft bells bass, sleigh-bell shaker.
Usage: python christmas_music.py OUT.wav SECONDS"""
import sys, numpy as np, wave
SR = 44100
def hz(m): return 440 * 2 ** ((m - 69) / 12)
N = dict(C=0, D=2, E=4, F=5, G=7, A=9, B=11)
def n(s):  # "E4", "F#4", "Bb3"
    k = N[s[0]]; o = int(s[-1]); a = s[1:-1]; k += 1 if a == "#" else -1 if a == "b" else 0; return 12 * (o + 1) + k
JB = "E4:1 E4:1 E4:2 E4:1 E4:1 E4:2 E4:1 G4:1 C4:1.5 D4:.5 E4:4 F4:1 F4:1 F4:1.5 F4:.5 F4:1 E4:1 E4:1 E4:.5 E4:.5 E4:1 D4:1 D4:1 E4:1 D4:2 G4:2".split()
WW = "D4:1 G4:1 G4:.5 A4:.5 G4:.5 F#4:.5 E4:1 E4:1 E4:1 A4:1 A4:.5 B4:.5 A4:.5 G4:.5 F#4:1 D4:1 D4:1 B4:1 B4:.5 C5:.5 B4:.5 A4:.5 G4:1 E4:1 E4:1 E4:1 A4:1 F#4:1 G4:3".split()
BPM = 116; BEAT = 60 / BPM
def tone(f, d, vel=1.0):
    t = np.arange(int(SR * (d + 0.6))) / SR
    env = np.exp(-t * 4.2) * (1 - np.exp(-t * 400))
    y = np.sin(2 * np.pi * f * t) + .45 * np.sin(2 * np.pi * 2 * f * t) * np.exp(-t * 6) + .2 * np.sin(2 * np.pi * 4.02 * f * t) * np.exp(-t * 12)
    return y * env * vel
def render(total):
    out = np.zeros(int(SR * (total + 2))); pos = 0.0; rng = np.random.default_rng(3)
    def put(sig, at, g):
        i = int(at * SR)
        if i >= len(out): return
        e = min(len(out), i + len(sig)); out[i:e] += sig[:e - i] * g
    seq = [JB, WW, JB, WW]; si = 0
    while pos < total:
        part = seq[si % len(seq)]; si += 1; start = pos
        for tok in part:
            nm, d = tok.split(":"); d = float(d) * BEAT
            put(tone(hz(n(nm) + 12), d), pos, .26)         # music-box lead, one octave up
            pos += d
        beats = int(round((pos - start) / BEAT))
        for b in range(0, beats, 2):                         # soft low bell on every second beat
            put(tone(hz(n("C3") if si % 2 else n("G2")), BEAT * 2), start + b * BEAT, .16)
        for b in range(beats * 2):                           # sleigh-bell shaker, eighth notes
            ln = int(SR * .09); x = rng.standard_normal(ln); x = np.diff(x, prepend=0); x = np.diff(x, prepend=0)
            put(x * np.exp(-np.arange(ln) / SR * 45) * (1.0 if b % 2 == 0 else .55), start + b * BEAT / 2, .05)
        pos += BEAT * 1.0                                    # breath between verses
    y = out[:int(SR * total)]; fade = int(SR * 2.5); y[-fade:] *= np.linspace(1, 0, fade)
    y = y / (np.abs(y).max() + 1e-9) * .5
    return np.stack([y, np.roll(y, int(SR * .012))], 1)
if __name__ == "__main__":
    a = (render(float(sys.argv[2])) * 32767).astype(np.int16)
    w = wave.open(sys.argv[1], "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(a.tobytes()); w.close()
