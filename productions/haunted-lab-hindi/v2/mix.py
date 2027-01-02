"""python mix.py : voice + synthesised music + synthesised sound effects -> audio/mix.wav (48 kHz stereo, -14 LUFS, true peak < -1 dB).
Every sound is made here from sines and noise: no samples, no licences. Event times come from ../motion/accents.json.
Stems for checking: --stems writes audio/mix_music.wav, mix_sfx.wav, mix_voice.wav."""
import json, wave, subprocess, re, sys, os
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR = 48000; TARGET, CEIL = -14.0, -2.6                         # AAC adds a little peak, so the wav stays lower than -1
tl = json.load(open("timeline.json", encoding="utf-8")); DUR = tl["dur"]; N = int(round(DUR * SR))
segs = {s["id"]: s for s in tl["segs"]}; ST = [s["start"] for s in tl["segs"]]
NAMES = ["hook", "case", "shape", "empty", "blade", "fan", "wave", "test", "end"]
CUT = [0.0] + [x - .12 for x in ST[1:]] + [DUR]; SHOT = {n: (CUT[i], CUT[i + 1]) for i, n in enumerate(NAMES)}
LV = {k: 10 ** (v / 20) for k, v in dict(voice=0, music=5.5, sfx=3, beds=7, ui=0, duck_music=-5, duck_sfx=-2).items()}
def when(v):
    if isinstance(v, (int, float)): return float(v)
    m = re.match(r"^(\w+):(.+?)([+-][\d.]+)?$", v); a, w, o = m.group(1), m.group(2), float(m.group(3) or 0)
    if a == "cut": return SHOT[w][0] + o
    hit = [x[1] for x in segs[a]["words"] if x[0].startswith(w)]
    if not hit: raise SystemExit(f"cues.json: no word {w!r} in {a}")
    return hit[0] + o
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
    x = filt(load(f"../audio/{s['id']}.wav"), 80, 0, 3); a = np.abs(x); act = a > .05 * a.max(); x = x / np.sqrt((x[act] ** 2).mean()) * .16        # same loudness for every line
    x *= env(len(x), .004, .012); i = int(round(s["start"] * SR)); k = min(len(x), N - i); vm[i:i + k] += x[:k]
vm = eq(eq(eq(vm, 260, -1.5, .7), 3200, 2.2, .9), 11000, 1.5, .8)
lv = np.sqrt(smooth(vm ** 2, 25) + 1e-9); g = np.minimum(1, (.13 / lv) ** .45); vm = vm * smooth(g, 12) * 1.25             # 1.8 : 1 compression
ss = filt(vm, 5500, 0); sl = np.sqrt(smooth(ss ** 2, 8) + 1e-12); vm -= ss * (1 - np.minimum(1, .035 / sl) ** .6)              # de-esser
voice = np.stack([vm, vm], 1); voice += reverb(voice, .35, 5000, .012, 11) * .045
talk = np.clip(np.sqrt(smooth(vm ** 2, 60)) / .035, 0, 1); talk = np.maximum(smooth(talk, 220), 0)                              # 0..1 speech activity, rises a little early

# ------------------------------------------------------------ music: a slow horror bed. Drones, high strings that slide, a music box, heartbeat
pads, low, plk, drums = bus(), bus(), bus(), bus(); beats = []; tt = np.arange(N) / SR
c_ = {n: SHOT[n][0] for n in NAMES}; wob = lambda f, d, r, p=0: TAU * f * tt + d * np.sin(TAU * r * tt + p)
dr = sum(a * np.sin(wob(f, 2.2, .11 + .03 * i, i)) for i, (f, a) in enumerate(((36.7, 1), (55., .8), (73.4, .55), (77.8, .28), (110.3, .22), (116.5, .12)))); air = filt(noise(N), 90, 420) * .5
low += np.stack([dr + air, np.roll(dr, 900) + np.roll(air, 7000)], 1) * .075
def strings(d, ms, slide=0., trem=7.):
    t = T(d); u = t / d; L = np.zeros((len(t), 2)); r = np.random.RandomState(int(ms[0] * 7))
    for i, m0 in enumerate(ms):
        for q in range(3):
            f = midi(m0 + slide * u ** 2 + .12 * r.randn()) * (1 + .003 * np.sin(TAU * (4.5 + r.rand()) * t + q)); ph = TAU * np.cumsum(f) / SR + r.rand() * 6; x = sum(np.sin(h * ph) / h ** 1.1 for h in range(1, 7)); p = r.rand(); L += x[:, None] * [1 - p, p]
    return filt(L * (.75 + .25 * np.sin(TAU * trem * t))[:, None], 250, 4200, 2) / len(ms) / 3
def swell(t0, t1, ms, g, slide=0., trem=7., pk=.85):
    x = strings(t1 - t0, ms, slide, trem); u = np.arange(len(x)) / len(x); put(pads, x * np.where(u < pk, (u / pk) ** 2, ((1 - u) / (1 - pk)) ** .7)[:, None], t0, g)
def box(m, t0, g=.06): t = T(2.4); f = midi(m); put(plk, sum(a * np.sin(TAU * f * k * t) * np.exp(-t * (2.2 + k)) for k, a in ((1, 1), (2.01, .35), (3.98, .25), (6.1, .08))) * np.minimum(1, t / .002), t0, g, .4 * np.sin(m))
def beat(t0, g=.5):
    for o, a in ((0, 1), (.19, .7)): t = T(.3); put(drums, np.sin(TAU * (43 * t + 1.1 * (1 - np.exp(-35 * t)))) * np.exp(-t * 15) * a, t0 + o, g)
w = lambda s, x, n=0: [q[1] for q in segs[s]["words"] if q[0].startswith(x)][n]
MEL = [76, 72, 71, 68, 69, 64, 68, 65]
for i, m0 in enumerate(MEL[:4]): box(m0, .35 + i * .62, .05)
swell(w("s1", "फिर"), w("s1", "कोई") + .1, (62, 63, 69), .20, 1.5, 9); swell(w("s1", "कोई"), c_["case"] - .05, (74, 75, 80), .15, 0, 11, .1)
for i in range(4): box(MEL[i + 4] - 12, c_["case"] + .7 + i * .6, .045)
t0, g = c_["shape"] + .1, .30
while t0 < w("s3", "साया"): beat(t0, g); g = min(.62, g + .05); t0 += max(.52, .95 - (t0 - c_["shape"]) * .085)
swell(c_["shape"] + 1.4, w("s3", "grey") + .05, (57, 58, 63, 69), .30, 4., 8); swell(w("s3", "grey"), c_["empty"] + .5, (81, 82, 87), .17, -.5, 12, .06)
box(76, w("s4", "था") + .15, .04); box(75, w("s4", "था") + .6, .035)
swell(c_["blade"] + 1.6, w("s5", "अपने"), (64, 65, 70), .18, 2., 9); swell(w("s5", "अपने") - .05, c_["fan"], (70, 71, 76), .24, 3., 14, .9)
t0 = c_["fan"] + .1
while t0 < w("s6", "नहीं") - .2: beat(t0, .6); t0 += .62
def pad(ch, t0, t1, g): t = T(t1 - t0); put(pads, filt(sum((np.sin(TAU * midi(m) * t + i) + .4 * np.sin(2 * TAU * midi(m) * t) + .2 * np.sin(3 * TAU * midi(m) * t))[:, None] * [1 - .3 * (i % 2), .7 + .3 * (i % 2)] for i, m in enumerate(ch)), 100, 1500, 2) * env(len(t), .5, .8)[:, None], t0, g)
a, b = c_["fan"] + (w("s6", "असली") - c_["fan"]), c_["test"]; n_ = 5; q_ = (b - a) / n_
for i, ch in enumerate(([50, 57, 62, 65], [46, 53, 58, 65], [43, 55, 58, 62], [48, 55, 60, 64], [50, 57, 62, 69])): pad(ch, a + i * q_, a + (i + 1) * q_ + .5, .030)
for i in range(int((b - a) / .36)): ch = ([62, 65, 69], [58, 62, 65], [55, 58, 62], [60, 64, 67], [62, 65, 69])[min(4, int(i * .36 / q_))]; box(ch[i % 3] + 12, a + i * .36, .020)
pad([45, 52, 57, 60], c_["test"], c_["end"] + .3, .032); pad([43, 50, 58, 62], w("s8", "पर"), c_["end"] + .3, .025)
pad([50, 57, 62, 65], c_["end"], w("s9", "और", 1) + .3, .032)
for i, m0 in enumerate(MEL[:6]): box(m0, c_["end"] + .3 + i * .6, .035)
for i, m0 in enumerate((76, 72, 71, 68)): box(m0, w("s9", "डर") + i * .74, .045 * (1 - .12 * i))
T_ = w("s9", "तो?"); swell(w("s9", "पर"), T_ - .34, (57, 58, 64, 70), .34, 6., 10, .97)
music = pads + low + drums + plk; music += reverb(pads + plk, 3.2, 3600, .03, 6) * .45
vol = curve([(0, .9), (w("s4", "कोई") - .02, 1), (w("s4", "कोई") + .03, .22), (c_["blade"], .5), (c_["blade"] + .6, 1), (w("s6", "नहीं") - .3, 1), (w("s6", "नहीं") - .22, .05), (w("s6", "नहीं"), .2), (w("s6", "असली"), 1), (w("s7", "गायब") - .1, 1), (w("s7", "गायब"), .5), (c_["test"], 1), (T_ - .36, 1), (T_ - .33, 0.), (T_ - .03, 0.), (T_, 1), (DUR - .36, 1), (DUR - .33, 0), (DUR, 0)]); music *= vol[:, None]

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

# ------------------------------------------------------------ this film: one sound per action, timed by motion/accents.json
ACC = json.load(open("../motion/accents.json", encoding="utf-8")); r = np.random.RandomState(4)
# room: mains hum, and the fan, which dies near the end
fo = w("s9", "बंद") - .1; sp = np.interp(tt, [0, c_["fan"], c_["fan"] + 2.2, c_["wave"], fo, fo + 1.5, DUR], [1, 1, 1.25, 1.1, 1, .12, .0]); fl = np.interp(tt, [0, c_["case"], c_["case"] + .01, c_["shape"], c_["shape"] + .01, c_["fan"], w("s6", "नहीं"), w("s6", "असली"), c_["wave"], c_["wave"] + .01, c_["test"], c_["test"] + .01, c_["end"], c_["end"] + .01, fo, fo + 1.5, DUR], [.7, .7, .15, .15, .8, .6, 2., 1.5, 1.4, .8, .6, .25, .25, .7, .8, 0, 0])
ph = TAU * np.cumsum(5.2 * sp) / SR; hum = (np.sin(ph * 9) + .6 * np.sin(ph * 18 + .4) + .3 * np.sin(ph * 27)) * .35; wash = filt(noise(N), 120, 900) * (.55 + .45 * np.sin(ph)) * .55; f1 = (hum + wash) * fl
el_ = (np.sin(TAU * 100 * tt) + .5 * np.sin(TAU * 200 * tt) + .25 * np.sin(TAU * 300 * tt)) * .10 * np.interp(tt, [0, T_ - .35, T_ - .34, T_, T_ + .01, DUR - .35, DUR - .34, DUR], [1, 1, 0, 0, 1.6, 1.6, 0, 0])
beds += np.stack([f1 + el_, np.roll(f1, 400) + el_], 1) * .045
def crackle(d=.35): n = int(d * SR); x = np.zeros(n); i = r.randint(0, n, int(d * 90)); x[i] = r.randn(len(i)); return norm(filt(x, 1200, 9000)) * env(n, .002, .05)
def scrape(d=1.1, f0=700): n = int(d * SR); u = np.arange(n) / n; f = f0 * (1 + .5 * u + .08 * np.sin(TAU * 5 * u * d)); ph = np.cumsum(f) / SR; return norm(filt((ph % 1 - .5) * (.4 + .6 * np.abs(noise(n))) , 400, 5200)) * np.sin(np.pi * u) ** .8
def creak(d=1.3): n = int(d * SR); u = np.arange(n) / n; rate = 24 + 50 * np.sin(np.pi * u) ** 2; p = np.cumsum(rate) / SR; x = np.zeros(n); x[np.flatnonzero(np.diff(np.floor(p)) > 0)] = 1; t = T(.05); k = sum(np.sin(TAU * f * t) * np.exp(-t * q) * a for f, q, a in ((410, 60, 1), (980, 90, .7), (1730, 140, .4))); return norm(np.convolve(x, k)[:n]) * np.sin(np.pi * u) ** .6
def sting(hi=1.): t = T(1.9); return norm(sum(np.sin(TAU * midi(m) * t * (1 + .004 * np.sin(TAU * 6 * t + i)) + i) * np.exp(-t * (1.6 + .2 * i)) for i, m in enumerate((50, 56, 61, 67, 73, 74, 80))) + .35 * filt(noise(len(t)), 1500, 7000) * np.exp(-t * 9)) * hi
def jolt(t0, g): fx(boom(34, 2.2, 2.2), t0, .62 * g, 0, .5); fx(sting(), t0, .30 * g, -.3, .8); fx(sting()[int(.006 * SR):], t0, .24 * g, .35, .8); fx(metal([233, 311, 466, 659, 987], 2.4, 2.2, 31), t0, .14 * g, 0, .8)
def breath(d=.9): n = int(d * SR); u = np.arange(n) / n; return norm(sweep(n, 700 + 900 * u, .8)) * np.sin(np.pi * u) ** 1.5
fx(boom(38, 1.8, 3), 0., .34)
for c in CUT[1:-1]: fx(boom(40, 1.2, 4.5), c, .20, 0, .3)
fx(breath(1.2)[::-1], c_["hook"] + 2.0, .07, -.7, .6)
for x in ACC:
    t0, k = float(x["t"]), x["type"]
    if k == "scare": fx(whoosh(.5, 300, 4200, .92), t0 - .48, .16, 0, .4); jolt(t0, .62)
    elif k == "glitch": fx(crackle(.22), t0, .13, .2, .2); fx(norm(np.sign(tone(np.full(int(.1 * SR), 190.)))) * .5, t0, .035)
    elif k == "lockon": [fx(pop(88), t0 + .18 * q, .050, .2, .2) for q in range(3)]
    elif k == "stamp": t0 = c_["case"] + .70; fx(boom(75, .5, 12), t0, .55, 0, .3); fx(norm(filt(noise(int(.12 * SR)), 200, 2600)) * np.exp(-T(.12) * 40), t0, .24, 0, .3)
    elif k == "cold": fx(shimmer(1.5, 84, 3), t0, .035, 0, .9); fx(breath(1.1), t0 + .3, .09, .5, .6)
    elif k == "dread": fx(boom(36, 2., 2.5), t0, .34, 0, .5); fx(scrape(1.3, 300), t0, .035, -.5, .9)
    elif k == "whip": fx(whoosh(.55, 250, 3200, .45), t0 - .18, .30, -.4, .3)
    elif k == "creak": fx(creak(1.5), t0 - .45, .055, -.55, .8)
    elif k == "shake": n = int(1.5 * SR); u = np.arange(n) / SR; am = np.minimum(1, u / .7) * env(n, .01, .25); fx(metal([612, 1390, 2480, 3900], 1.5, .4, 7)[:n] * (.5 + .5 * np.sin(TAU * 19 * u)) * am, t0, .11, .1, .5); fx(norm(np.sin(TAU * 38 * u) * (.5 + .5 * np.sin(TAU * 19 * u))) * am, t0, .22, 0, .2)
    elif k == "reveal2": fx(boom(60, .8, 7), t0, .45, 0, .3); fx(clack_ := norm(filt(noise(int(.05 * SR)), 1500, 8000)) * np.exp(-T(.05) * 90), t0, .30, 0, .4)
    elif k == "pulse": n = int(1.6 * SR); u = np.arange(n) / SR; fx(np.sin(TAU * 47 * u) * (.5 - .5 * np.cos(TAU * 3.1 * u)) * env(n, .1, .4), t0, .36, 0, .2)
    elif k == "reveal": fx(whoosh(.35, 900, 3600, .4, .5), t0 - .06, .05, .3, .4)
    elif k == "pop": fx(pop(76), t0, .09, .2, .4)
    elif k == "fix": fx(metal([420, 930, 1510, 2300], .9, 6, 12), t0, .11, .3, .4); fx(boom(110, .25, 20), t0, .30)
    elif k == "vanish": fx(breath(1.1), t0 - .1, .15, -.3, .9); fx(shimmer(1.1, 79, 5), t0, .05, 0, .9)
    elif k == "tap": fx(pop(84), t0, .10, .1, .3)
    elif k == "fanstop": fx(metal([180, 290, 415], .8, 6, 9), t0, .10, .4, .5)
    elif k == "dark": fx(boom(70, .5, 10), t0, .40, 0, .2); fx(crackle(.25), t0, .16, .3, .2)
    elif k == "jump": jolt(t0, 1.15); fx(scrape(1.3, 900), t0, .12, 0, .6); fx(crackle(.9), t0, .09, -.4, .2)
# version 2: the things that now move
def paper(d=.9, seed=1):
    q = np.random.RandomState(seed); n = int(d * SR); x = np.zeros(n); i = 0
    while i < n - 2400: k = q.randint(1100, 2400); x[i:i + k] += filt(q.randn(k), 1400, 7500) * np.hanning(k) * q.uniform(.3, 1); i += int(k * q.uniform(.7, 2.2))
    return norm(x) * np.sin(np.pi * np.arange(n) / n) ** .5
def clank(m, seed): return norm(metal([m, m * 2.32, m * 3.9, m * 5.7], .55, 9, seed) + .6 * norm(filt(noise(int(.55 * SR)), 900, 6000)) * np.exp(-T(.55) * 70))
def slap(seed): q = np.random.RandomState(seed); return norm(filt(q.randn(int(.14 * SR)), 250, 4200)) * np.exp(-T(.14) * 38)
C1, CE, CW, CT, SP = c_["case"], c_["end"], c_["wave"], c_["test"], w("s6", "नया") - .12
for t0, p in ((.3, -.2), (w("s3", "ठंडा"), .2), (w("s4", "मुड़कर") - .4, -.4), (w("s6", "नहीं"), 0), (CE + .5, -.2), (w("s9", "डर") + .1, .2)): fx(paper(1.3, int(t0 * 7)), t0, .055, p, .3)
for a_, b_ in ((0, C1), (c_["shape"], c_["empty"]), (CE, w("s9", "बंद"))):                                            # the lamp's hook, once a swing
    t0 = a_ + .5
    while t0 < b_ - .4: fx(creak(.5), t0, .016, .2, .7); t0 += 1.34
for i, t0 in enumerate((0, .30, .42, .56, .68)): fx(slap(40 + i), C1 + t0, .17, (-.3, -.3, .5, -.5, .5)[i], .25)
for t0 in (.62, .78, .92, 1.1): fx(whoosh(.28, 1400, 5200, .6, .5), C1 + t0, .035, .1, .3)
for t0 in (w("s1", "देख") - .02, w("s1", "देख") + .36, w("s3", "साया") - .25, w("s3", "साया") + .18, w("s9", "बंद") + .36, w("s9", "बंद") + .52): fx(crackle(.16), t0 - .07, .15, .3, .2); fx(boom(46, .7, 7), t0, .34, 0, .4)        # the light drops, and it is nearer
v_ = w("s6", "आवाज़"); fx(whoosh(.5, 200, 2600, .6), SP - .25, .22, 0, .4); fx(boom(52, 1., 5), SP + .22, .36, 0, .4)
for i in range(6): fx(clank((520, 690, 430, 880, 610, 360)[i], 60 + i), SP + .24 + i * .055, .050, (-.5, .5, -.2, .3, 0, .6)[i], .7)
for i in range(5): fx(clank((360, 430, 520, 610, 300)[i], 70 + i), v_ - .34 + i * .062, .085, (.4, -.4, .2, -.2, 0)[i], .4)
fx(boom(58, .8, 7), v_ - .06, .50, 0, .3); n = int(2.3 * SR); u = np.arange(n) / SR; fx(np.sin(TAU * 41 * u) * (.5 - .5 * np.cos(TAU * 1.9 * 2 * u)) * env(n, .1, .5), v_, .34, 0, .2)
fx(pop(70), v_ + 1.1, .09, -.4, .3); fx(buzz(), w("s6", "नहीं", 1), .035, 0, .2)
for i in range(6): fx(boom(85 - 6 * i, .35, 16), CW + .02 + i * .07, .30, (-.5, .5, -.3, .3, 0, 0)[i], .3); fx(slap(80 + i), CW + .03 + i * .07, .08, 0, .3)
q = np.random.RandomState(9)
for i in range(36): fx(pop(74 + q.randint(0, 9)) * np.exp(-T(.5) * 18), CT + .18 + .018 * ((i % 6) + (i // 6) * 2) + q.uniform(0, .05), .030, (i % 6 - 2.5) / 3.5, .3)
fx(slap(99), w("s4", "कोई") + .33, .30, -.5, .7); fx(boom(64, .7, 8), w("s4", "कोई") + .33, .42, -.4, .6)                    # the door shuts
fx(pop(96), w("s9", "करो") + .14, .05, .1, .2)
sfx += reverb(wetb, 2.6, 5200, .02, 21) * .9

# ------------------------------------------------------------ mix: voice first
dM, dS = 1 - (1 - LV["duck_music"]) * talk, 1 - (1 - LV["duck_sfx"]) * talk
mid = lambda x: filt(filt(x, 900, 0, 2), 0, 4500, 2)
music = (music - mid(music) * (.45 * talk)[:, None]) * dM[:, None]; sfx = (sfx - mid(sfx) * (.35 * talk)[:, None]) * dS[:, None]; beds = beds * (1 - .35 * talk)[:, None]
V, M, X, Z = voice * LV["voice"], music * LV["music"] * .92, sfx * LV["sfx"] * .80, beds * LV["beds"]
edge = (env(N, .004, .012) * np.interp(np.arange(N) / SR, [0, DUR - .36, DUR - .33, DUR], [1, 1, 0, 0]))[:, None]; mix = filt((V + M + X + Z) * edge, 28, 0, 2)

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
if "--stems" in sys.argv: [save(f"audio/mix_{n}.wav", np.clip(x * gain, -1, 1)) for n, x in (("voice", V), ("music", M), ("sfx", X + Z))]
