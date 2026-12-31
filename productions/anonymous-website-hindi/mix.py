"""python mix.py : voice + synthesised music + synthesised sound effects -> audio/mix.wav (48 kHz stereo, -14 LUFS, true peak < -1 dB).
Every sound is made here from sines and noise: no samples, no licences. Event times come from motion/accents.json.
Stems for checking: --stems writes audio/mix_music.wav, mix_sfx.wav, mix_voice.wav."""
import json, wave, subprocess, re, sys, os
import numpy as np
os.chdir(os.path.dirname(os.path.abspath(__file__)))
SR = 48000; TARGET, CEIL = -14.0, -1.6                         # AAC adds a little peak, so the wav stays lower than -1
tl = json.load(open("timeline.json", encoding="utf-8")); DUR = tl["dur"]; N = int(round(DUR * SR))
segs = {s["id"]: s for s in tl["segs"]}; ST = [s["start"] for s in tl["segs"]]
NAMES = ["hook", "four", "domain", "server", "track", "photo", "onion", "truth", "end"]
CUT = [0.0] + [x - .12 for x in ST[1:]] + [DUR]; SHOT = {n: (CUT[i], CUT[i + 1]) for i, n in enumerate(NAMES)}
LV = {k: 10 ** (v / 20) for k, v in dict(voice=0, music=-.5, sfx=0, beds=0, ui=0, duck_music=-9, duck_sfx=-3.5).items()}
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
ARR = dict(hook=([Am, F, E7, E7], .5, .3, .9, .3, 800), four=([Am, F], 1, .7, 1, .7, 1500), domain=([Dm, F, C, G], .7, .5, .9, .7, 1200),
           server=([Am, F, C, G], .8, .7, 1, .8, 1400), track=([Dm, Am, E7, E7], .7, .5, 1, .4, 850), photo=([Dm, F, Am, G], .7, .5, .9, .7, 1200),
           onion=([F, G, Am, C], 1, .8, 1, 1.1, 2000), truth=([Am, Dm, F, G], .4, .3, .8, .3, 900), end=([F, G, C, Am], 1, .8, 1, .9, 1900))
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
            if n == "hook" and h % 2: continue
            put(low, np.tanh(1.6 * np.sin(TAU * f * t) + .5 * np.sin(2 * TAU * f * t)) * env(len(t), .006, .12) * np.exp(-t * 2.5), t0, .20 * bb * (1 if h % 2 == 0 else .7))
    for q in range(nb):
        t0 = a + q * bt; last = q >= nb - 1
        if kk and not (n == "end" and t0 > DUR - 1.7):
            put(drums, K, t0, .50 * kk); i = int(t0 * SR); m = min(N - i, int(.3 * SR)); side[i:i + m] = np.minimum(side[i:i + m], 1 - .45 * kk * np.exp(-np.arange(m) / SR * 11))
            if kk >= .7 and q % 2: put(drums, CL, t0, .8 * kk, .08)
        if hh and not (n == "end" and t0 > DUR - 1.7):
            for h in range(4 if hh > .6 else 2): put(drums, HT, t0 + h * bt / (4 if hh > .6 else 2), hh * (.9 if h % 2 else .45) * (.8 + .2 * rs.rand()), .35 * (-1) ** h)
    pat = [0, 2, 1, 3, 2, 1, 3, 2]
    for h in range(nb * 2 if ar < 1 else nb * 4):                                                                                 # arpeggio: "data"
        st = bt / (2 if ar < 1 else 4); t0 = a + h * st; ch = chs[int(h * st / bt / 4 + 1e-6) % len(chs)]
        if not ar or (n == "end" and t0 > DUR - 1.8): continue
        gain = .085 * ar * 1 * (1 if h % 4 == 0 else .7)
        put(plk, pluck(ch[pat[h % 8]] + 12 + (12 if h % 8 == 7 else 0), .5 + .6 * ar), t0, gain, .55 * np.sin(h * 1.9))
pads *= side[:, None]; low *= (side ** 1.3)[:, None]; plk += reverb(plk, 1.6, 5200, .03, 5) * .35; pads += reverb(pads, 2.4, 3000, .04, 6) * .3
music = pads + low + drums + plk
vol = curve([(0, .8), (CUT[1] - .4, .85), (CUT[1], 1), (CUT[6] - .3, .9), (CUT[6], 1.08), (CUT[7] - .1, .9), (CUT[7], .7), (CUT[8] - .3, .8), (CUT[8], 1.05), (DUR - 1., 1.), (DUR, .15)])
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

# ------------------------------------------------------------ this film: one sound per action, timed by motion/accents.json
ACC = json.load(open("motion/accents.json", encoding="utf-8")); A_ = lambda k: [float(x["t"]) for x in ACC if x["type"] == k]
t = T(DUR); put(beds, np.stack([(np.sin(TAU * 55 * t + c) + .4 * np.sin(TAU * 82.4 * t + np.sin(TAU * .3 * t))) for c in (0, .6)], 1) * env(len(t), .3, .5)[:, None], 0, .035)
for i, c in enumerate(CUT[1:-1]): d = .55; fx(whoosh(d, 350, 3800 if i % 2 else 2600, .72), c - d * .72, .16, .45 * (-1) ** i, .2); fx(boom(44, .9, 6), c, .20, 0, .1)
fx(riser(1.2, 300, 5200), CUT[1] - 1.2, .10); fx(riser(1.2, 300, 5200), CUT[7] - 1.2, .09); fx(boom(40, 1.4, 4), 0., .30)
swish = lambda d, f0, f1: whoosh(d, f0, f1, .4, .5)
def tick(f=3200, k=120): t = T(.05); return np.sin(TAU * f * t) * np.exp(-t * k) + norm(filt(noise(len(t)), 2500, 9000)) * np.exp(-t * 260) * .5
def clack(): return boom(120, .25, 24) * .8 + np.pad(metal([1900, 3100, 4700], .2, 30, 5), (0, int(.05 * SR)))[:int(.25 * SR)] * .5
seen = {}
for x in ACC:
    t0, k = float(x["t"]), x["type"]; i = seen[k] = seen.get(k, -1) + 1; p = .35 * (-1) ** i
    if k == "reveal": fx(swish(.35, 900, 3800), t0 - .06, .055, p, .4)
    elif k == "strike": fx(swish(.24, 3800, 700), t0 - .02, .11, p, .2)
    elif k == "success": fx(bell([midi(84), midi(91), midi(96)], 1.4, 4.2), t0 + .06, .075, p * .5, .7)
    elif k == "step": fx(pop(72 + 2 * (i % 6)), t0, .11, p, .4); fx(boom(70, .4, 12), t0, .14)
    elif k == "pop": fx(pop(74 + 3 * (i % 5)), t0, .10, p, .4)
    elif k == "tap": fx(clack(), t0, .20, .05, .2); fx(pop(84), t0, .07, .1, .3)
    elif k == "flip": fx(whoosh(.8, 250, 1900, .45), t0, .26, .2, .25)
    elif k == "card": fx(swish(.22, 700, 2600), t0 - .05, .14, p, .3); fx(boom(95, .3, 16), t0 + .12, .26); fx(buzz(), t0 + .10, .030, 0, .1)
    elif k == "warn": fx(boom(50, 1.1, 5), t0, .36, 0, .3); fx(metal([210, 437, 690], 1., 6, 31), t0, .07, 0, .5)
    elif k == "bar": fx(boom(88, .3, 18), t0 + .08, .28, p); fx(swish(.18, 2600, 500), t0, .12, p, .2)
    elif k == "shield": fx(whoosh(.7, 180, 1500, .6), t0, .24, 0, .3); fx(metal([180, 362, 545, 910], 1.6, 3.5, 8), t0 + .38, .12, 0, .6); fx(shimmer(1.4, 79, 6), t0 + .4, .07, 0, .8)
    elif k == "zap": u = T(.3); fx(filt(np.sign(tone(90 + 700 * np.exp(-u * 12))) * np.exp(-u * 12), 90, 4500), t0, .055, p, .4); fx(pop(64 + i), t0 + .2, .10, p, .4)
    elif k == "cut": fx(norm(filt(noise(int(.3 * SR)), 1400, 9000, 2)) * np.exp(-T(.3) * 40), t0, .20, 0, .4); fx(boom(48, .9, 6), t0, .32, 0, .3)
    elif k == "pin": fx(swish(.25, 2600, 600), t0 - .1, .14, .1, .2); fx(boom(80, .45, 11), t0 + .16, .34, .1, .3); [fx(pop(86), t0 + .3 + .55 * q, .055, .1, .6) for q in range(3)]
    elif k == "scan": n = int(.75 * SR); u = np.arange(n) / n; fx(tone(520 + 900 * u) * np.sin(np.pi * u) * .4 + norm(sweep(n, 2500 + 2500 * u, .4)) * np.sin(np.pi * u) * .6, t0, .085, 0, .5)
    elif k == "open": [fx(whoosh(.55, 260 + 90 * q, 900 + 260 * q, .4), t0 + .05 + .30 * q, .17, .4 * (-1) ** q, .4) for q in range(4)]; fx(shimmer(2., 76, 2), t0 + .95, .10, 0, .9)
    elif k == "unlock": fx(clack(), t0, .34, 0, .3); fx(metal([330, 742, 1210], 1.2, 5, 9), t0, .10, 0, .5); fx(buzz(), t0 + .12, .045, 0, .1)
    elif k == "lock": fx(clack(), t0 + .05, .42, 0, .3); fx(metal([420, 930, 1510, 2300], 1.4, 4.5, 12), t0 + .05, .12, 0, .6)
a, b = SHOT["server"]; r = np.random.RandomState(4)
for q in range(14): n = int(.3 * SR); u = np.arange(n) / n; fx(norm(sweep(n, 3200 * (.5 ** u), .4)) * np.sin(np.pi * u) ** 2, a + .2 + (b - a - .5) * (q + .5 * r.rand()) / 14, .035, (-1) ** q * .6, .3)
f_ = A_("tap")[-1]
for i, m in enumerate((81, 84, 88, 93)): fx(bell([midi(m), midi(m + 12), midi(m + 19)], 1.8, 2.8, .4), f_ + i * .085, .07, -.3 + .2 * i, .9)
sfx += reverb(wetb, 1.9, 6000, .02, 21) * .9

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
if "--stems" in sys.argv: [save(f"audio/mix_{n}.wav", np.clip(x * gain, -1, 1)) for n, x in (("voice", V), ("music", M), ("sfx", X + Z))]
