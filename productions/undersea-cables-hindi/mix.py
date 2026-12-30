"""Voice + synthesized ambient bed + SFX -> audio/mix.wav (48 kHz stereo). No third-party music, so no credit is needed."""
import json, wave, numpy as np, subprocess
SR = 48000
tl = json.load(open("timeline.json", encoding="utf-8")); DUR = tl["dur"]; N = int(DUR * SR)
t = np.arange(N) / SR
segs = {s["id"]: s for s in tl["segs"]}
def word(seg, w, nth=0): return [x for x in segs[seg]["words"] if x[0].startswith(w)][nth][1]
S = [s["start"] for s in tl["segs"]]
B = [S[1] - .17, S[2] - .17, word("s3", "और") - .18, S[3] - .17, S[4] - .17, S[5] - .17, S[6] - .17]
rs = np.random.RandomState(7)

def load(p):
    raw = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-f", "f32le", "-ac", "1", "-ar", str(SR), "-"], capture_output=True, check=True).stdout
    return np.frombuffer(raw, dtype=np.float32).astype(np.float64)
def place(buf, x, at, gain=1.0, pan=0.0):
    i = int(at * SR); x = x[: max(0, N - i)]
    if i < 0 or not len(x): return
    buf[i:i + len(x), 0] += x * gain * (1 - max(0, pan)); buf[i:i + len(x), 1] += x * gain * (1 + min(0, pan))
def lp(x, fc):  # one-pole low-pass (applied twice)
    a = np.exp(-2 * np.pi * fc / SR); y = np.empty_like(x); z = 0.0
    for k in range(2):
        z = 0.0; src = x if k == 0 else y.copy()
        for i in range(len(src)): z = (1 - a) * src[i] + a * z; y[i] = z
    return y
def lpf(x, fc):  # fast FFT brick-ish low-pass
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= 1 / (1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
def hpf(x, fc):
    X = np.fft.rfft(x); f = np.fft.rfftfreq(len(x), 1 / SR); X *= (f / fc) ** 4 / (1 + (f / fc) ** 4); return np.fft.irfft(X, len(x))
def env(n, a, r):
    e = np.ones(n); na, nr = int(a * SR), int(r * SR); e[:na] = np.linspace(0, 1, na); e[-nr:] = np.linspace(1, 0, nr); return e
midi = lambda m: 440 * 2 ** ((m - 69) / 12)

# ---------- voice ----------
voice = np.zeros((N, 2)); vmono = np.zeros(N)
for s in tl["segs"]:
    x = load(f"audio/{s['id']}.wav"); x = hpf(x, 70); place(voice, x, s["start"]); i = int(s["start"] * SR); vmono[i:i + len(x)] += x[: N - i]
voice /= np.max(np.abs(voice)) / 0.9

# ---------- music: A minor ambient pulse, 96 BPM ----------
BPM = 96; beat = 60 / BPM; bar = 4 * beat
CH = [[57, 60, 64, 69], [53, 57, 60, 65], [48, 55, 60, 64], [55, 59, 62, 67]]  # Am F C G
music = np.zeros((N, 2)); nb = int(np.ceil(DUR / (2 * bar)))
for b in range(nb):
    ch = CH[b % 4]; t0 = b * 2 * bar; n = int((2 * bar + 0.6) * SR); tt = np.arange(n) / SR
    pad = np.zeros(n)
    for m in ch:
        f = midi(m)
        for det in (-0.006, 0, 0.006):
            ph = 2 * np.pi * f * (1 + det) * tt; pad += np.sin(ph) + 0.35 * np.sin(2 * ph) + 0.15 * np.sin(3 * ph)
    pad = lpf(pad, 900) * env(n, 0.5, 0.6) * 0.035
    place(music, pad, t0, 1, -0.15); place(music, np.roll(pad, 300), t0, 1, 0.15)
    sub = np.sin(2 * np.pi * midi(ch[0] - 24) * tt) * env(n, 0.05, 0.5) * 0.16; place(music, sub, t0)
    # arpeggio plucks on eighth notes
    for k in range(16):
        m = ch[[0, 2, 1, 3, 2, 3, 1, 2][k % 8]] + 12; nn = int(0.5 * SR); t2 = np.arange(nn) / SR
        pl = (np.sin(2 * np.pi * midi(m) * t2) + 0.3 * np.sin(4 * np.pi * midi(m) * t2)) * np.exp(-t2 * 9) * 0.07
        place(music, pl, t0 + k * beat / 2, 1, 0.5 * np.sin(k * 1.3))
    # soft kick + hat from the second phrase on
    if t0 >= B[0] - 0.5:
        for k in range(8):
            nn = int(0.3 * SR); t2 = np.arange(nn) / SR; kick = np.sin(2 * np.pi * (48 * t2 + 55 * (1 - np.exp(-t2 * 28)) / 28 * 4)) * np.exp(-t2 * 13) * 0.42
            place(music, kick, t0 + k * beat)
            hat = hpf(rs.randn(int(0.06 * SR)), 7000) * np.exp(-np.arange(int(0.06 * SR)) / SR * 70) * 0.035; place(music, hat, t0 + k * beat + beat / 2, 1, 0.3)
music *= np.minimum(1, t / 0.6)[:, None] * np.minimum(1, (DUR - t) / 1.4)[:, None]
# duck under the voice
e = np.abs(vmono); win = int(0.12 * SR); e = np.convolve(e, np.ones(win) / win, "same"); e = np.convolve(e, np.ones(win * 2) / (win * 2), "same")
duck = 1 - 0.62 * np.clip(e / 0.03, 0, 1)
music *= duck[:, None]

# ---------- SFX ----------
sfx = np.zeros((N, 2))
def whoosh(d=0.5, f0=400, f1=4000):
    n = int(d * SR); x = rs.randn(n); X = np.fft.rfft(x); f = np.fft.rfftfreq(n, 1 / SR); out = np.zeros(n); k = 8
    for j in range(k):  # crude swept band-pass
        fc = f0 * (f1 / f0) ** (j / (k - 1)); band = np.fft.irfft(X * np.exp(-((np.log(f + 1) - np.log(fc)) ** 2) / 0.08), n); w = np.exp(-((np.arange(n) / n - (j + 0.5) / k) ** 2) / 0.02); out += band * w
    return out / np.max(np.abs(out)) * np.sin(np.pi * np.arange(n) / n) ** 1.5
for i, b in enumerate(B): place(sfx, whoosh(), b - 0.28, 0.2, 0.4 * (-1) ** i)
# dive: splash + bubbling descent
td = word("s1", "समंदर") - 0.25
n = int(1.6 * SR); t2 = np.arange(n) / SR
splash = lpf(rs.randn(n), 2500) * np.exp(-t2 * 3.2) * 0.5 + np.sin(2 * np.pi * (220 * np.exp(-t2 * 1.6)) * t2) * np.exp(-t2 * 2.5) * 0.18
place(sfx, splash, td + 0.25, 0.55)
for k in range(14):  # bubbles
    nn = int(0.09 * SR); tb = np.arange(nn) / SR; f = 500 + rs.rand() * 900; bub = np.sin(2 * np.pi * (f + 900 * tb) * tb) * np.sin(np.pi * tb / 0.09) * 0.07
    place(sfx, bub, td + 0.5 + rs.rand() * 1.6, 1, rs.rand() - 0.5)
# satellite "no" buzz
tn = word("s1", "नहीं"); nn = int(0.22 * SR); tb = np.arange(nn) / SR; place(sfx, np.sign(np.sin(2 * np.pi * 150 * tb)) * np.exp(-tb * 9) * 0.09, tn)
# stat pops
def pop(f=880): nn = int(0.35 * SR); tb = np.arange(nn) / SR; return (np.sin(2 * np.pi * f * tb) + 0.5 * np.sin(2 * np.pi * f * 1.5 * tb)) * np.exp(-tb * 12) * 0.12
place(sfx, pop(880), word("s2", "percent")); place(sfx, pop(990), word("s3", "ज़्यादा")); place(sfx, pop(660), word("s3", "garden")); place(sfx, pop(1175), word("s5", "Mumbai") - 0.1)
for i in range(4): place(sfx, pop(520 + i * 90) * 0.6, B[3] + 0.25 + i * 0.5 + 0.35)
# light shimmer in the fibre
tlg = word("s4", "light") - 0.4; nn = int(1.4 * SR); tb = np.arange(nn) / SR
place(sfx, sum(np.sin(2 * np.pi * f * tb) for f in (1320, 1760, 2640)) * np.sin(np.pi * tb / 1.4) ** 2 * 0.03, tlg)
# cable break: snap + electric zap + low thud
tb_ = word("s6", "टूटती") + 0.05; nn = int(0.7 * SR); tb = np.arange(nn) / SR
zap = np.sign(np.sin(2 * np.pi * (900 * np.exp(-tb * 5) + 60) * tb)) * np.exp(-tb * 6) * 0.13 + hpf(rs.randn(nn), 3000) * np.exp(-tb * 30) * 0.3 + np.sin(2 * np.pi * 55 * tb) * np.exp(-tb * 7) * 0.4
place(sfx, zap, tb_, 0.9)
# anchor chain rattle
for k in range(10): nn = int(0.05 * SR); place(sfx, hpf(rs.randn(nn), 2500) * np.exp(-np.arange(nn) / SR * 80) * 0.06, S[5] + 0.4 + k * 0.13, 1, -0.4)
# repair ding
tj = word("s6", "जोड़ती") + 0.1; nn = int(1.2 * SR); tb = np.arange(nn) / SR
place(sfx, (np.sin(2 * np.pi * 1046 * tb) + 0.6 * np.sin(2 * np.pi * 1568 * tb) + 0.3 * np.sin(2 * np.pi * 2093 * tb)) * np.exp(-tb * 4) * 0.12, tj)
# CTA rise + final chime
tf = word("s7", "follow") - 0.5; nn = int(0.5 * SR); tb = np.arange(nn) / SR; place(sfx, np.sin(2 * np.pi * (300 + 900 * tb / 0.5) * tb) * np.sin(np.pi * tb / 0.5) * 0.08, tf)
nn = int(1.5 * SR); tb = np.arange(nn) / SR; place(sfx, sum(np.sin(2 * np.pi * midi(m) * tb) for m in (69, 76, 81)) * np.exp(-tb * 3) * 0.07, word("s7", "CanWe"))

mix = voice * 1.0 + music * 0.85 + sfx * 0.8
mix = np.tanh(mix * 1.1) / np.tanh(1.1); mix /= max(1.0, np.max(np.abs(mix)) / 0.97)
w = wave.open("audio/mix_raw.wav", "wb"); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((mix * 32767).astype(np.int16).tobytes()); w.close()
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", "audio/mix_raw.wav", "-af", "loudnorm=I=-14:TP=-1.2:LRA=9", "-ar", "48000", "audio/mix.wav"], check=True)
print("mix ok", DUR)
