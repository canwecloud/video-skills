"""python mix.py : voice + synthesised music + synthesised sound effects -> audio/mix.wav (48 kHz stereo, -14 LUFS, true peak < -1 dB).
Every sound is made here from sines and noise: no samples, no licences. Event times live in finish/cues.json.
Stems for checking: --stems writes audio/mix_music.wav, mix_sfx.wav, mix_voice.wav."""
import json, wave, subprocess, re, sys, os
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR = 48000; TARGET, CEIL = -14.0, -1.6                         # AAC adds a little peak, so the wav stays lower than -1
tl = json.load(open("timeline.json", encoding="utf-8")); DUR = tl["dur"]; N = int(round(DUR * SR))
segs = {s["id"]: s for s in tl["segs"]}; ST = [s["start"] for s in tl["segs"]]
NAMES = ["hook", "globe", "hose", "layers", "fibre", "repeater", "anchor", "repair", "end"]
CUT = [0.0] + [x - .12 for x in ST[1:]] + [DUR]; SHOT = {n: (CUT[i], CUT[i + 1]) for i, n in enumerate(NAMES)}
CJ = json.load(open("finish/cues.json", encoding="utf-8")); LV = {k: 10 ** (v / 20) for k, v in CJ["levels_db"].items()}
def when(v):
    if isinstance(v, (int, float)): return float(v)
    m = re.match(r"^(\w+):(.+?)([+-][\d.]+)?$", v); a, w, o = m.group(1), m.group(2), float(m.group(3) or 0)
    if a == "cut": return SHOT[w][0] + o
    hit = [x[1] for x in segs[a]["words"] if x[0].startswith(w)]
    if not hit: raise SystemExit(f"cues.json: no word {w!r} in {a}")
    return hit[0] + o
CUES = {k: (when(c["t"]), when(c["end"]) if "end" in c else None, 10 ** (c.get("gain", 0) / 20)) for k, c in CJ["cues"].items()}
at = lambda k: CUES[k][0]; upto = lambda k: CUES[k][1]; gn = lambda k: CUES[k][2]
rs = np.random.RandomState(7); TAU = 2 * np.pi

# ------------------------------------------------------------ tools
T = lambda d: np.arange(int(d * SR)) / SR
midi = lambda m: 440 * 2 ** ((m - 69) / 12)
def fast(n): k = 2 ** max(0, int(np.log2(n)) - 3); return -(-n // k) * k                    # FFT length with small factors
def filt(x, lo=0, hi=0, order=4):
    n = len(x); m = fast(n + 4096); X = np.fft.rfft(x, m, axis=0); f = np.fft.rfftfreq(m, 1 / SR); g = np.ones(len(f))
    if hi: g /= np.sqrt(1 + (f / hi) ** (2 * order))
    if lo: g *= (f / lo) ** order / np.sqrt(1 + (f / lo) ** (2 * order))
    return np.fft.irfft(X * (g[:, None] if x.ndim > 1 else g), m, axis=0)[:n]
def eq(x, f0, db, q):                                         # smooth bell
    m = fast(len(x) + 4096); X = np.fft.rfft(x, m); f = np.maximum(np.fft.rfftfreq(m, 1 / SR), 1); return np.fft.irfft(X * 10 ** (db / 20 * np.exp(-(np.log2(f / f0) / q) ** 2)), m)[:len(x)]
def env(n, a, r):
    e = np.ones(n); na, nr = min(n, int(a * SR)), min(n, int(r * SR))
    if na: e[:na] *= .5 - .5 * np.cos(np.pi * np.arange(na) / na)
    if nr: e[-nr:] *= .5 + .5 * np.cos(np.pi * np.arange(nr) / nr)
    return e
norm = lambda x: x / max(1e-9, np.abs(x).max())
noise = lambda n: rs.randn(n)
def sweep(n, fc, bw=.5, src=None):
    """noise through a band-pass whose centre follows fc (array, Hz): overlap-add of short blocks"""
    x = noise(n) if src is None else src; W = 2048; hop = W // 4; w = np.hanning(W); out = np.zeros(n + 2 * W); x = np.pad(x, (W, W)); f = np.maximum(np.fft.rfftfreq(W, 1 / SR), 1)
    for i in range(0, n + W, hop):
        c = fc[min(n - 1, max(0, i - W // 2))]; out[i:i + W] += np.fft.irfft(np.fft.rfft(x[i:i + W] * w) * np.exp(-(np.log2(f / c) / bw) ** 2)) * w
    return out[W:W + n]
def tone(f):  return np.sin(TAU * np.cumsum(f) / SR)          # f: Hz per sample
def bus(): return np.zeros((N, 2))
def put(b, x, t, g=1., pan=0.):
    """constant power pan for mono, straight add for stereo"""
    i = int(round(t * SR))
    if i < 0: x = x[-i:]; i = 0
    x = x[:max(0, N - i)]
    if not len(x): return
    if x.ndim == 1: a = (pan + 1) * np.pi / 4; x = np.stack([x * np.cos(a), x * np.sin(a)], 1) * 1.414
    b[i:i + len(x)] += x * g
def reverb(x, rt, hi, pre=.02, seed=3):
    n = int(rt * 1.3 * SR); r = np.random.RandomState(seed); ir = r.randn(n, 2) * np.exp(-6.9 * np.arange(n) / SR / rt)[:, None]; ir = filt(ir, 180, hi, 2); ir = np.concatenate([np.zeros((int(pre * SR), 2)), ir]); ir /= np.sqrt((ir ** 2).sum(0))
    m = fast(len(x) + len(ir)); return np.fft.irfft(np.fft.rfft(x, m, axis=0) * np.fft.rfft(ir, m, axis=0), m, axis=0)[:len(x)]
def smooth(x, ms):
    n = max(1, int(ms * SR / 1000)); c = np.cumsum(np.concatenate([[0.], np.pad(x, (n // 2 + 1, n - n // 2 - 1 + 1), "edge")])); return ((c[n:] - c[:-n]) / n)[1:len(x) + 1]
def curve(pts): p = np.array(pts, float); return np.interp(np.arange(N) / SR, p[:, 0], p[:, 1])
def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout; return np.frombuffer(raw, np.float32).astype(float)

# ------------------------------------------------------------ voice
vm = np.zeros(N)
for s in tl["segs"]:
    x = filt(load(f"audio/{s['id']}.wav"), 80, 0, 3); a = np.abs(x); act = a > .05 * a.max(); x = x / np.sqrt((x[act] ** 2).mean()) * .16        # same loudness for every line
    x *= env(len(x), .004, .012); i = int(round(s["start"] * SR)); k = min(len(x), N - i); vm[i:i + k] += x[:k]
vm = eq(eq(eq(vm, 260, -1.5, .7), 3200, 2.2, .9), 11000, 1.5, .8)
lv = np.sqrt(smooth(vm ** 2, 25) + 1e-9); g = np.minimum(1, (.13 / lv) ** .45); vm = vm * smooth(g, 12) * 1.25             # 1.8 : 1 compression
ss = filt(vm, 5500, 0); sl = np.sqrt(smooth(ss ** 2, 8) + 1e-12); vm -= ss * (1 - np.minimum(1, .035 / sl) ** .6)              # de-esser
voice = np.stack([vm, vm], 1); voice += reverb(voice, .35, 5000, .012, 11) * .045
talk = np.clip(np.sqrt(smooth(vm ** 2, 60)) / .035, 0, 1); talk = np.maximum(smooth(talk, 220), 0)                              # 0..1 speech activity, rises a little early

# ------------------------------------------------------------ music: A minor, one downbeat on every picture cut
drums, low, pads, plk = bus(), bus(), bus(), bus()
Am, F, C, G, Dm, Em, E7 = [57, 60, 64, 71], [53, 57, 60, 67], [48, 55, 64, 67], [55, 59, 62, 69], [50, 57, 60, 65], [52, 59, 62, 67], [52, 56, 62, 64]
B0 = .578                                                                       # nominal beat; each shot stretches it a few % so that a whole number fits
#            chords (one per 4 beats)     kick hat bass arp  pad-cutoff
ARR = dict(hook=([Am, F],                 0,  0,  .5, 0,   700), globe=([Am, F, C],  1, .7, 1, .7, 1500), hose=([Dm, F, G],    .7, .5, .8, .5, 1100),
           layers=([Am, F, C, G],        .5, .4, .7, .8, 1200), fibre=([F, G, Am, C],  1, 1, 1, 1.2, 2200), repeater=([Dm, Am, F, G], .5, .4, .7, .5, 900),
           anchor=([Am, Dm, E7, E7],     .5, .2, 1, .15, 600), repair=([F, G, Am, C],  .7, .6, .9, .8, 1500), end=([F, G, C, Am],  1, .8, 1, .9, 1900))
def kick(): t = T(.34); return np.sin(TAU * (46 * t + 95 / 30 * (1 - np.exp(-30 * t)))) * np.exp(-t * 11) + filt(noise(len(t)), 2000, 6000) * np.exp(-t * 260) * .10
def hat(d=60): t = T(.09); return filt(noise(len(t)), 7500, 0) * np.exp(-t * d) * .22
def clap(): t = T(.22); e = sum(np.exp(-np.maximum(t - o, 0) * 55) * (t >= o) for o in (0, .011, .022)); return filt(noise(len(t)), 900, 5200) * e * .16
def pluck(m, bright=1.):
    t = T(.9); f = midi(m); return sum(np.sin(TAU * f * k * t + .3 * k) * np.exp(-t * (5 + 4.5 * k)) * a for k, a in ((1, 1), (2, .45 * bright), (3, .2 * bright), (5, .07 * bright))) * np.minimum(1, t / .003)
def pad(ch, d, hi):
    t = T(d + .9); L = np.zeros((len(t), 2))
    for i, m in enumerate(ch):
        for j, det in enumerate((-.0032, .0027)): ph = TAU * midi(m) * (1 + det) * t + i * 1.7 + j; L[:, j] += np.sin(ph) + .5 * np.sin(2 * ph) + .33 * np.sin(3 * ph) + .22 * np.sin(4 * ph) + .15 * np.sin(5 * ph); L[:, 1 - j] += .4 * np.sin(ph)
    return filt(L, 120, hi, 2) * env(len(t), .35, .9)[:, None]
K, HT, CL = kick(), hat(), clap(); side = np.ones(N); beats = []
for n in NAMES:
    chs, kk, hh, bb, ar, hi = ARR[n]; a, b = SHOT[n]; nb = max(4, round((b - a) / B0)); bt = (b - a) / nb; beats.append((n, nb, round(60 / bt, 1)))
    for q in range(0, nb, 4):
        ch = chs[(q // 4) % len(chs)]; d = min(4, nb - q) * bt; put(pads, pad(ch, d, hi), a + q * bt, .050)
        r = ch[0] - 12 if ch[0] > 52 else ch[0]
        for h in range(int(round(d / bt * 2))):
            t0 = a + q * bt + h * bt / 2; t = T(bt * .55); f = midi(r - (12 if h % 8 < 6 or r < 45 else 0))
            if n == "hook" and h % 4: continue
            put(low, np.tanh(1.6 * np.sin(TAU * f * t) + .5 * np.sin(2 * TAU * f * t)) * env(len(t), .006, .12) * np.exp(-t * 2.5), t0, .20 * bb * (1 if h % 2 == 0 else .7))
    for q in range(nb):
        t0 = a + q * bt; last = q >= nb - 1
        if n == "anchor" and at("anchor_drag") - .05 < t0 < at("snap") + .9: continue                                              # the drop: only drag, then the snap
        if n == "repeater" and at("signal_fade") < t0 < at("signal_restore") - .05 and q % 2: continue
        if kk and not (n == "end" and t0 > DUR - 1.7):
            put(drums, K, t0, .50 * kk); i = int(t0 * SR); m = min(N - i, int(.3 * SR)); side[i:i + m] = np.minimum(side[i:i + m], 1 - .45 * kk * np.exp(-np.arange(m) / SR * 11))
            if kk >= .7 and q % 2: put(drums, CL, t0, .8 * kk, .08)
        if hh and not (n == "end" and t0 > DUR - 1.7):
            for h in range(4 if hh > .6 else 2): put(drums, HT, t0 + h * bt / (4 if hh > .6 else 2), hh * (.9 if h % 2 else .45) * (.8 + .2 * rs.rand()), .35 * (-1) ** h)
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    for h in range(nb * 2 if ar < 1 else nb * 4):                                                                                 # arpeggio: "data"
        st = bt / (2 if ar < 1 else 4); t0 = a + h * st; ch = chs[int(h * st / bt / 4 + 1e-6) % len(chs)]
        if not ar or (n == "end" and t0 > DUR - 1.8): continue
        if n == "anchor" and at("anchor_drag") - .05 < t0 < at("snap") + .9: continue
        gain = .085 * ar * (.35 if n == "repeater" and at("signal_fade") + .3 < t0 < at("signal_restore") else 1) * (1 if h % 4 == 0 else .7)
        put(plk, pluck(ch[pat[h % 8]] + 12 + (12 if h % 8 == 7 else 0), .5 + .6 * ar), t0, gain, .55 * np.sin(h * 1.9))
pads *= side[:, None]; low *= (side ** 1.3)[:, None]; plk += reverb(plk, 1.6, 5200, .03, 5) * .35; pads += reverb(pads, 2.4, 3000, .04, 6) * .3
music = pads + low + drums + plk
# "under water" colour while the picture is under water or the signal dies: cross-fade to a dull copy
dull = filt(music, 0, 420, 2); sp, sn = at("splash"), at("snap"); fa, fr = at("signal_fade"), at("signal_restore")
wet = np.clip(curve([(0, .15), (sp, .15), (sp + .12, .95), (CUT[1] - .5, .8), (CUT[1], 0), (fa, 0), (upto("signal_fade"), .85), (fr - .15, .9), (fr + .1, 0), (at("chain"), .1), (at("anchor_drag"), .9), (sn - .05, 1), (sn + .5, .8), (sn + 1.6, .25), (CUT[7] - .3, .3), (CUT[7], 0), (DUR, 0)]), 0, 1)[:, None]
music = music * np.cos(wet * np.pi / 2) + dull * np.sin(wet * np.pi / 2) * 1.05
vol = curve([(0, .55), (sp - .05, .75), (sp + .1, .8), (CUT[1] - .35, .55), (CUT[1], 1), (CUT[3], .85), (CUT[4] - .4, .95), (CUT[4], 1.12), (CUT[5], 1), (fa, .85), (fr - .1, .5), (fr + .05, 1.05), (CUT[6], .9), (at("anchor_drag"), .6), (sn - .06, .25), (sn, .7), (CUT[7] - .1, .75), (CUT[7], .9), (at("light_back"), 1), (at("online_ding"), 1.12), (CUT[8] + 2, 1.05), (DUR - 1.6, .85), (DUR, .30)])
music *= vol[:, None]

# ------------------------------------------------------------ sound effects
sfx, beds, wetb = bus(), bus(), bus()                             # wetb feeds the big reverb
def fx(x, t, g=1., pan=0., rv=.25): put(sfx, x, t, g, pan); put(wetb, x, t, g * rv, pan)
def whoosh(d, f0, f1, peak=.5, bw=.7):
    n = int(d * SR); u = np.arange(n) / n; fc = f0 * (f1 / f0) ** u; e = np.where(u < peak, (u / peak) ** 2, ((1 - u) / (1 - peak)) ** 1.5); return norm(sweep(n, fc, bw)) * e
def boom(f=42, d=1.4, k=4.): t = T(d); return np.sin(TAU * (f * t + f * 1.6 / 18 * (1 - np.exp(-18 * t)))) * np.exp(-t * k) + norm(filt(noise(len(t)), 40, 260)) * np.exp(-t * 9) * .35
def bell(fs, d, k, tilt=.65): t = T(d); return sum(np.sin(TAU * f * t + i) * np.exp(-t * k * (1 + .35 * i)) * tilt ** i for i, f in enumerate(fs)) * np.minimum(1, t / .002)
def riser(d, f0=250, f1=5000): n = int(d * SR); u = np.arange(n) / n; return norm(sweep(n, f0 * (f1 / f0) ** (u ** 1.5), .6)) * u ** 2.2 * env(n, .01, .03)
def shimmer(d=1.6, base=81, seed=1):
    r = np.random.RandomState(seed); out = np.zeros((int((d + .8) * SR), 2)); sc = [0, 3, 7, 10, 12, 15, 19, 24]
    for i in range(int(d * 16)): x = bell([midi(base + sc[r.randint(8)])] * 1 + [midi(base + 12 + sc[r.randint(6)])], .7, 9, .3); j = int(r.rand() * d * SR); p = r.rand(); k = min(len(x), len(out) - j); out[j:j + k] += x[:k, None] * [1 - p, p] * np.sin(np.pi * min(1, j / SR / d + .08)) ** .6
    return out
buzz = lambda: (lambda t: filt(np.sign(np.sin(TAU * 146 * t)) + np.sign(np.sin(TAU * 155 * t)), 90, 1800) * ((t < .11) | ((t > .15) & (t < .30))) * env(len(t), .004, .03))(T(.33))
def pop(m): t = T(.5); f = midi(m); return tone(f * (1 + .5 * np.exp(-t * 60))) * np.exp(-t * 11) + .4 * np.sin(TAU * 2 * f * t) * np.exp(-t * 16) + .12 * np.sin(TAU * 3.01 * f * t) * np.exp(-t * 22)
def metal(fs, d, k, seed): r = np.random.RandomState(seed); t = T(d); return norm(sum(np.sin(TAU * f * (1 + .003 * r.randn()) * t + r.rand() * 6) * np.exp(-t * k * (.6 + i * .25)) / (1 + .35 * i) for i, f in enumerate(fs)))

# places
def sea(a, b, g, fi, fo, seed):                                    # open sea: two slow swells, hiss of foam, different left and right
    n = int((b - a) * SR); t = np.arange(n) / SR + seed; o = []
    for c in (0, 1):
        s1 = .5 + .5 * np.sin(TAU * .19 * t + c * 1.1); s2 = .5 + .5 * np.sin(TAU * .31 * t + 2 + c * .8); o.append(norm(filt(noise(n), 90, 700, 2)) * (.45 + .55 * s1) + norm(filt(noise(n), 900, 5000, 1)) * (.10 + .30 * s2 ** 2))
    put(beds, np.stack(o, 1) * env(n, fi, fo)[:, None], a, g)
def deep(a, b, g, fi=.3, fo=.35, seed=0):                          # under water: rumble, slow pressure, a few far creaks
    n = int((b - a) * SR); t = np.arange(n) / SR; o = np.stack([norm(filt(noise(n), 35, 170, 2)) * (.7 + .3 * np.sin(TAU * .23 * t + c)) + norm(filt(noise(n), 250, 700, 2)) * .10 for c in (0, 1)], 1); put(beds, o * env(n, fi, fo)[:, None], a, g)
sea(0, sp + .25, .20, .01, .22, 3); sea(CUT[8] - .25, DUR, .20, .6, .01, 40); deep(sp, CUT[1] + .1, .34, .05); deep(CUT[5] - .1, CUT[6] + .1, .24); deep(CUT[6], CUT[7] + .1, .30); deep(CUT[7], CUT[8] + .15, .20)
t = T(CUT[2] - CUT[1] + .3); put(beds, (np.sin(TAU * 55 * t) + .5 * np.sin(TAU * 82.4 * t + np.sin(TAU * .3 * t))) * env(len(t), .3, .4), CUT[1], .05)          # space hum

# cuts: air before the cut, soft impact on it
for i, c in enumerate(CUT[1:-1]): d = .55; fx(whoosh(d, 350, 3800 if i % 2 else 2600, .72), c - d * .72, .15, .45 * (-1) ** i, .2); fx(boom(44, .9, 6), c, .26 if i in (0, 3) else .13, 0, .1)
fx(riser(1.1, 300, 4500), CUT[1] - 1.1, .09); fx(riser(1.3, 300, 6000), CUT[4] - 1.3, .10)

# 1 phone falls, splash, sinks
fx(whoosh(upto("phone_fall") - at("phone_fall"), 300, 2200, .93, .8), at("phone_fall"), .30 * gn("phone_fall"), 0, .1)
t = T(1.8); spl = norm(filt(noise(len(t)), 250, 6500, 1)) * (np.exp(-t * 7) + .35 * np.exp(-t * 2.2)) + norm(filt(noise(len(t)), 60, 500, 2)) * np.exp(-t * 5) * 1.0
plop = tone(np.where(t < .25, 95 + 260 * np.minimum(t / .25, 1) ** 2, 355)) * np.exp(-np.abs(t - .16) * 14) * .5
spl2 = norm(filt(noise(len(t)), 250, 6500, 1)) * (np.exp(-t * 7) + .35 * np.exp(-t * 2.2)) + norm(filt(noise(len(t)), 60, 500, 2)) * np.exp(-t * 5); spl = np.stack([.75 * spl + .4 * spl2, .4 * spl + .75 * spl2], 1); fx(spl, sp, .62 * gn("splash"), 0, .35); fx(boom(50, 1.2, 4.5) + plop[:int(1.2 * SR)], sp, .55 * gn("splash"), 0, .2)
def bubble(r): d = r.uniform(.035, .11); t = T(d); f = r.uniform(350, 1500); return tone(f * (1 + r.uniform(.4, 1.1) * t / d)) * np.sin(np.pi * t / d) ** 1.3 * r.uniform(.3, 1) * (700 / f) ** .3
r = np.random.RandomState(9); a, b = at("bubbles"), upto("bubbles")
for k in range(95): put(sfx, bubble(r), a + (b - a) * r.beta(1., 2.4), .085 * gn("bubbles"), r.uniform(-.8, .8))
fx(boom(58, .7, 8), at("phone_lands"), .22 * gn("phone_lands")); fx(norm(filt(noise(int(.6 * SR)), 200, 1500)) * np.exp(-T(.6) * 8), at("phone_lands"), .07 * gn("phone_lands"))
for k in ("no_1", "no_2"): fx(buzz(), at(k), .055 * gn(k), 0, .1)

# 2 globe: routes draw as a run of small pings, number lands
a, b = at("globe_routes"), upto("globe_routes"); fx(whoosh(b - a, 600, 5200, .6, .45), a, .06)
for k in range(12): fx(pluck([69, 72, 76, 79, 81, 84][k % 6] + 12, .8), a + (b - a) * (k / 12) ** .8, .05 * gn("globe_routes"), .8 * np.sin(k * 2.2), .6)
fx(pop(76), at("stat_99"), .17 * gn("stat_99"), 0, .4); fx(boom(50, .8, 7), at("stat_99"), .22 * gn("stat_99"))
# 3 cable and hose slide in
fx(whoosh(.75, 220, 1300, .45), at("cable_in"), .20 * gn("cable_in"), -.3); fx(whoosh(.6, 300, 1900, .45), at("hose_in"), .22 * gn("hose_in"), .3)
fx(boom(70, .4, 14), at("hose_in") + .42, .24 * gn("hose_in")); fx(pop(72), at("hose_in") + .28, .10 * gn("hose_in"))
# 4 layers: each material has its own slide and stop
def slide(d, f0, f1, rough): n = int(d * SR); u = np.arange(n) / n; x = sweep(n, f0 * (f1 / f0) ** u, .35); return norm(x * (1 - rough + rough * (np.sin(TAU * np.cumsum(28 + 70 * np.sin(np.pi * u)) / SR) > 0))) * np.sin(np.pi * np.minimum(1, u * 1.02)) ** .7
fx(boom(64, .5, 11), at("layer_open"), .22 * gn("layer_open")); fx(slide(.5, 400, 900, .3), at("layer_open"), .10 * gn("layer_open"))
fx(boom(110, .25, 22), at("layer_plastic"), .25 * gn("layer_plastic")); fx(pop(64), at("layer_plastic"), .08 * gn("layer_plastic"))
LAY = [("layer_copper", 1100, 2400, .35, [620, 1490, 2380, 3300], 5.5), ("layer_steel", 1700, 4600, .6, [1240, 2210, 3470, 5120, 6900], 4.5), ("layer_gel", 500, 1400, .15, [410, 830, 1250], 12), ("layer_fibres", 2600, 7000, .1, [2637, 3951, 5274, 7040], 4.)]
for i, (k, f0, f1, ro, fs, kk) in enumerate(LAY):
    p = -.35 + .25 * i; fx(slide(.62, f0, f1, ro), at(k), .25 * gn(k), p, .3); fx(metal(fs, 1.3, kk, i), at(k) + .60, (.15, .17, .10, .11)[i] * gn(k), p + .1, .7); fx(boom(88, .3, 18), at(k) + .60, .26 * gn(k))
    if k == "layer_steel":
        for q in range(6): fx(metal(fs, .35, 14, 20 + q), at(k) + .30 + q * .055, .055 * gn(k), p + .06 * q, .5)
fx(shimmer(1.3, 81, 4), at("fibre_light"), .10 * gn("fibre_light"), 0, .8)
# 5 light: message turns to light, then speed
fx(riser(.45, 800, 7000), at("message_light") - .45, .07); fx(shimmer(1.8, 76, 2), at("message_light"), .13 * gn("message_light"), 0, .8); fx(bell([midi(88), midi(95), midi(100)], 1.4, 4.5), at("message_light"), .10 * gn("message_light"), 0, .8)
r = np.random.RandomState(4)
for k in range(17):                                               # light pulses passing the camera
    a, b = SHOT["fibre"]; q = a + .2 + (b - a - .6) * (k + .6 * r.rand()) / 17; n = int(.34 * SR); u = np.arange(n) / n; p = (-1) ** k; x = tone(1500 * (1.25 - .5 * u)) * .25 + norm(sweep(n, 3800 * (.45 ** u), .4)); x = x * np.exp(-((u - .45) / .17) ** 2); w = np.clip(.5 + p * (u - .5) * 1.4, 0, 1); put(sfx, np.stack([x * w, x * (1 - w)], 1), q, .065); put(wetb, x, q, .02)
a, b = at("light_speed"), upto("light_speed"); fx(riser(b - a, 400, 6500), a, .18 * gn("light_speed"), 0, .4); fx(pop(79), at("light_speed") + .35, .18 * gn("light_speed"), 0, .4)
# 6 the signal dies and comes back
a, b = at("signal_fade"), upto("signal_fade"); d = b - a; t = T(d); u = t / d; fl = .6 + .4 * np.sin(TAU * np.cumsum(5 + 9 * u) / SR); fx((tone(660 * 2 ** (-u * 1.1)) + .35 * tone(1320 * 2 ** (-u * 1.1))) * fl * (1 - u) ** 1.1 * env(len(t), .04, .05), a, .075 * gn("signal_fade"), 0, .5)
fx(metal([180, 362, 545, 910], 1.6, 3.5, 8), at("repeater_seen"), .10 * gn("repeater_seen"), 0, .5); fx(boom(48, 1.0, 5), at("repeater_seen"), .28 * gn("repeater_seen"))
a = at("signal_restore"); fx(riser(.5, 500, 6000), a - .5, .13 * gn("signal_restore")); fx(boom(52, 1., 5), a, .30 * gn("signal_restore")); fx(shimmer(1.5, 81, 6), a, .08 * gn("signal_restore"), 0, .8); t = T(.7); fx((tone(330 * 2 ** (2 * np.minimum(t / .3, 1))) + .4 * tone(660 * 2 ** (2 * np.minimum(t / .3, 1)))) * np.exp(-t * 5) * np.minimum(1, t / .01), a, .06 * gn("signal_restore"), 0, .7)
# 7 chain, anchor hits the sand, drags, cable snaps
r = np.random.RandomState(12); a, b = at("chain"), upto("chain"); q = a
while q < b: fx(metal(np.array([870, 1530, 2290, 3410, 4620]) * r.uniform(.8, 1.25), .22, r.uniform(16, 26), r.randint(999)), q, .060 * gn("chain") * r.uniform(.5, 1.), r.uniform(.0, .6), .35); q += r.uniform(.05, .11)
a = at("anchor_lands"); fx(boom(40, 1.2, 5), a, .55 * gn("anchor_lands"), -.1, .3); fx(metal([210, 437, 690, 1130], 1., 6, 31), a, .14 * gn("anchor_lands"), -.1, .5)
a, b = at("anchor_drag"), upto("anchor_drag"); n = int((b - a) * SR); u = np.arange(n) / n; dr = norm(sweep(n, 160 + 260 * u, .8)) * (.6 + .4 * filt(np.abs(noise(n)), 0, 18)) + norm(sweep(n, 700 + 1500 * u ** 2, .3)) * .35 * u; fx(norm(dr) * (.35 + .65 * u) * env(n, .12, .02), a, .34 * gn("anchor_drag"), 0, .2)
t = T(min(.45, b - a)); u = t / t[-1]; fx(tone(140 + 420 * u ** 2) * u ** 2 * .6 + tone(147 + 431 * u ** 2) * u ** 2 * .5, b - len(t) / SR, .07, 0, .3)           # tension in the cable
t = T(1.6); crack = norm(filt(noise(len(t)), 1200, 9000, 2)) * np.exp(-t * 55); arc = norm(filt(noise(len(t)), 2500, 9000, 2)) * (np.random.RandomState(3).rand(len(t) // 400 + 1).repeat(400)[:len(t)] > .72) * np.exp(-t * 3.2) * (t > .03)
zap = np.sign(tone(70 + 900 * np.exp(-t * 9))) * np.exp(-t * 9); fx(crack * .8 + arc * .16 + filt(zap, 60, 5000) * .20, sn, .55 * gn("snap"), 0, .4); fx(boom(38, 1.6, 3.2), sn, .85 * gn("snap"), 0, .4); fx(metal([330, 742, 1180, 2050], 1.4, 4, 44), sn, .10 * gn("snap"), 0, .7)
fx(pop(57), at("stat_150"), .15 * gn("stat_150"), 0, .4); fx(boom(46, .8, 7), at("stat_150"), .24 * gn("stat_150"))
# 8 ship, winch, weld, light returns
a, b = at("ship_engine"), upto("ship_engine"); t = T(b - a); ph = TAU * np.cumsum(7.2 - .7 * t / t[-1]) / SR; eng = (np.sin(TAU * 46 * t) + .7 * np.sin(TAU * 92 * t + 1) + .35 * np.sin(TAU * 138 * t)) * (.55 + .45 * np.sin(ph)) + norm(filt(noise(len(t)), 80, 480, 2)) * (.5 + .5 * np.sin(ph + .6)) * .8; fx(norm(eng) * env(len(t), .35, 1.1), a, .26 * gn("ship_engine"), 0, .15)
r = np.random.RandomState(15); a, b = at("winch"), upto("winch"); q = a; n = int((b - a) * SR); u = np.arange(n) / n; fx(norm(filt(np.sign(tone(88 + 40 * np.sin(np.pi * u))), 120, 1400)) * env(n, .12, .18), a, .035 * gn("winch"), .1, .3)
while q < b: fx(metal([540, 1290, 2410], .12, 40, r.randint(99)), q, .045 * gn("winch"), .15, .3); q += .085
a = at("weld"); t = T(.8); fz = np.random.RandomState(6).rand(len(t) // 260 + 1).repeat(260)[:len(t)]; fx(norm(filt(noise(len(t)), 2200, 10000, 2)) * (fz > .38) * np.exp(-t * 3.2) + .25 * filt(np.sign(np.sin(TAU * 100 * t)), 90, 3000) * np.exp(-t * 4), a, .17 * gn("weld"), 0, .3); fx(metal([392, 1010, 1730, 2900], 1.1, 5, 51), a + .12, .11 * gn("weld"), 0, .5); fx(boom(60, .6, 9), a + .12, .28 * gn("weld"))
a = at("light_back"); fx(riser(at("online_ding") - a, 400, 6000), a, .11 * gn("light_back"), 0, .4); fx(shimmer(1.6, 81, 7), a, .07 * gn("light_back"), 0, .8)
a = at("online_ding"); fx(bell([midi(84), midi(91), midi(96), midi(103)], 1.8, 3.6), a, .10 * gn("online_ding"), -.15, .8); fx(bell([midi(88), midi(95), midi(100)], 1.8, 3.6), a + .10, .09 * gn("online_ding"), .15, .8); fx(boom(50, .9, 6), a, .22 * gn("online_ding"))
# 9 phone comes out of the sea, tap, chime, swell into the loop
a = at("phone_rises"); t = T(1.4); ris = np.stack([norm(filt(noise(len(t)), 300, 5000, 1)) for _ in (0, 1)], 1) * (np.minimum(1, t / .09) * (np.exp(-t * 5) + .3 * np.exp(-t * 2)))[:, None]; fx(ris, a, .34 * gn("phone_rises"), 0, .3); r = np.random.RandomState(19)
for k in range(26): x = bubble(r); put(sfx, x, a + .35 + r.beta(1.2, 2.5) * 1.6, .035, r.uniform(-.7, .7))                               # drips
a = at("final_chime")
for i, m in enumerate((81, 84, 88, 93)): fx(bell([midi(m), midi(m + 12), midi(m + 19)], 2.4, 2.6, .4), a + i * .085, .075 * gn("final_chime"), -.3 + .2 * i, .9)
a, b = at("loop_swell"), upto("loop_swell"); n = int((b - a) * SR); fx(norm(sweep(n, 500 + 900 * np.arange(n) / n, .8)) * (np.arange(n) / n) ** 2 * env(n, .1, .02), a, .10 * gn("loop_swell"))

# text layer: motion/render.cjs writes motion/accents.json with the exact time of every text move; each gets a very quiet interface sound
def swish(d, f0, f1): return whoosh(d, f0, f1, .4, .5)
def tick(f=3200, k=120): t = T(.05); return np.sin(TAU * f * t) * np.exp(-t * k) + norm(filt(noise(len(t)), 2500, 9000)) * np.exp(-t * 260) * .5
ACC = json.load(open("motion/accents.json", encoding="utf-8")) if os.path.exists("motion/accents.json") else []; ui = LV.get("ui", 1.); seen = {}
for x in ACC:
    t0, k = float(x["t"]), x["type"]; i = seen[k] = seen.get(k, -1) + 1; p = .35 * (-1) ** i
    if k in ("reveal", "underline"): fx(swish(.35, 900, 3800), t0 - .06, .055 * ui, p, .4)
    elif k == "strike": fx(swish(.24, 3800, 700), t0 - .02, .11 * ui, p, .2)
    elif k == "label": fx(tick(), t0, .10 * ui, p, .5); fx(pluck(88 + 3 * (i % 4), .5), t0 + .02, .05 * ui, p, .6)
    elif k == "roll":
        e = min([float(y["t"]) for y in ACC if y["type"] == "land" and float(y["t"]) > t0] + [t0 + .9])
        for q in range(16): fx(tick(2600 + 40 * q, 200), t0 + (e - t0) * (1 - (1 - q / 16) ** 1.8), .040 * ui, 0, .2)
    elif k == "step": fx(pop(72 + 3 * i), t0, .075 * ui, p, .4)
    elif k == "pop": fx(pop(79), t0, .10 * ui, 0, .4)
    elif k == "tap": fx(pop(84), t0, .085 * ui, .1, .3); fx(tick(1800, 160), t0, .16 * ui, .1, .1)
if any(x["type"] == "tap" for x in ACC): pass
else: a = at("follow_tap"); fx(pop(84), a, .11 * gn("follow_tap"), .1, .3)

# under water the reverb is dark, above it is open
big = reverb(wetb, 2.1, 6000, .02, 21); dark = filt(big, 0, 900, 2); under = np.clip(curve([(0, 0), (sp, 0), (sp + .1, 1), (CUT[1], 1), (CUT[1] + .05, 0), (CUT[5], 0), (CUT[5] + .1, .6), (CUT[7], .7), (CUT[8] - .1, .5), (CUT[8], 0), (DUR, 0)]), 0, 1)[:, None]
sfx += (big * (1 - under) + dark * under * 1.4) * .9

# ------------------------------------------------------------ mix: voice first
dM, dS = 1 - (1 - LV["duck_music"]) * talk, 1 - (1 - LV["duck_sfx"]) * talk
mid = lambda x: filt(filt(x, 900, 0, 2), 0, 4500, 2)
music = (music - mid(music) * (.45 * talk)[:, None]) * dM[:, None]; sfx = (sfx - mid(sfx) * (.35 * talk)[:, None]) * dS[:, None]; beds = beds * (1 - .35 * talk)[:, None]
V, M, X, Z = voice * LV["voice"], music * LV["music"] * .92, sfx * LV["sfx"] * .80, beds * LV["beds"]
edge = env(N, .004, .012)[:, None]; mix = filt((V + M + X + Z) * edge, 28, 0, 2)

def save(p, x):
    d = np.random.RandomState(1).rand(*x.shape) - np.random.RandomState(2).rand(*x.shape); w = wave.open(p, "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(np.clip(np.round(x * 32767 + d), -32768, 32767).astype("<i2").tobytes()); w.close()
def measure(x):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-f", "f32le", "-ar", str(SR), "-ac", "2", "-i", "-", "-af", "ebur128=peak=true", "-f", "null", "-"], input=x.astype("<f4").tobytes(), capture_output=True).stderr.decode(); r = r[r.rindex("Summary"):]
    g = lambda k: float(re.search(k + r":\s+(-?[\d.]+|-inf)", r).group(1)); return dict(I=g("I"), LRA=g("LRA"), TP=g("Peak"))
def limit(x, ceil):
    """look-ahead limiter on the 4x oversampled peak, 4 ms attack window, about 80 ms release"""
    c = 10 ** (ceil / 20); n = len(x); Y = np.fft.rfft(x, axis=0); up = np.fft.irfft(np.pad(Y, ((0, 2 * n - n // 2 - 1 + 1), (0, 0))), 4 * n, axis=0) * 4; pk = np.abs(up).max(1).reshape(n, 4).max(1); need = np.minimum(1, c / np.maximum(pk, 1e-9)); h = 192
    p = np.pad(need, (h, h), constant_values=1.); mn = np.lib.stride_tricks.sliding_window_view(p, 2 * h + 1)[:n].min(1); rel = np.exp(-1 / (.08 * SR)); g = mn.copy(); step = 48                   # release at 1 ms steps
    b = np.minimum.reduceat(mn, np.arange(0, n, step)); z = 1.
    for i in range(len(b)): z = min(b[i], 1 - (1 - z) * rel ** step); b[i] = z
    g = np.minimum(mn, np.repeat(b, step)[:n]); w = np.hanning(h + 2)[1:-1]; w /= w.sum(); g = np.convolve(np.pad(g, (h, h), "edge"), w, "same")[h:h + n]; return x * np.minimum(g, 1)[:, None]
glue = np.tanh(mix * 1.15) / 1.15; gain = 1.; m = measure(glue)
for _ in range(5): gain *= 10 ** ((TARGET - m["I"]) / 20); out = limit(glue * gain, CEIL); m = measure(out); 
save("audio/mix.wav", out); print("mix.wav", {k: round(v, 2) for k, v in m.items()}, f"dur {len(out) / SR:.3f}", "tempo", beats)
act = talk > .6; rms = lambda x: 20 * np.log10(np.sqrt((filt(x, 300, 5000, 2)[act] ** 2).mean()) + 1e-9); print("speech band while talking, dB: voice %.1f music %.1f sfx %.1f beds %.1f" % (rms(V), rms(M), rms(X), rms(Z)))
for s in tl["segs"]:
    i, j = int(s["start"] * SR), int(s["end"] * SR); a = (talk > .6)[i:j]; q = lambda x: 20 * np.log10(np.sqrt((x[i:j][a] ** 2).mean()) + 1e-9); print(s["id"], "voice over the rest: %.1f dB" % (q(filt(V, 300, 5000, 2)) - q(filt(M + X + Z, 300, 5000, 2))))
print("cues:", " ".join(f"{k}={v[0]:.2f}" for k, v in CUES.items()))
if "--stems" in sys.argv: [save(f"audio/mix_{n}.wav", np.clip(x * gain, -1, 1)) for n, x in (("voice", V), ("music", M), ("sfx", X + Z))]
