"""Builds the full soundtrack: voice + engine + wind/sea + clicks + one alarm + quiet music -> audio/mix.wav"""
import os, sys, json, math, subprocess
import numpy as np, soundfile as sf
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim
SR = 44100
A = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'audio')
N = int((anim.END + 0.05) * SR)
t = np.arange(N) / SR
rng = np.random.RandomState(7)
LS = anim.LS


def lp(x, fc):
    a = math.exp(-2 * math.pi * fc / SR)
    y = np.empty_like(x)
    acc = 0.0
    b = 1 - a
    for i in range(len(x)):          # simple one-pole
        acc = b * x[i] + a * acc
        y[i] = acc
    return y


def lp_fast(x, fc):
    from numpy.fft import rfft, irfft, rfftfreq
    X = rfft(x)
    f = rfftfreq(len(x), 1 / SR)
    return irfft(X / np.sqrt(1 + (f / fc) ** 4), len(x))


def hp_fast(x, fc):
    return x - lp_fast(x, fc)


def env_at(times, vals):
    return np.interp(t, times, vals)


def place(buf, sig, at, gain=1.0):
    i = int(at * SR)
    if i >= len(buf):
        return
    n = min(len(sig), len(buf) - i)
    buf[i:i + n] += sig[:n] * gain


def click(freq=2600, dur=0.05, thump=0.5):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    c = np.sin(2 * np.pi * freq * tt) * np.exp(-tt * 140) + 0.6 * rng.randn(n) * np.exp(-tt * 260)
    c += thump * np.sin(2 * np.pi * 150 * tt) * np.exp(-tt * 60)
    return c * 0.5


def splash(dur=1.0, bright=2500):
    n = int(dur * SR)
    tt = np.arange(n) / SR
    x = hp_fast(lp_fast(rng.randn(n), bright), 250)
    return x * (1 - np.exp(-tt * 90)) * np.exp(-tt * 4.5) * 2.2


# ---- state sampled from the animation (engine rpm, in-gear, first-person or outside)
ts = np.arange(0, anim.END + 0.1, 1 / 24)
rpm, on, fpv = [], [], []
for x in ts:
    st = anim.state_at(min(x, anim.END - 0.01))
    thr = abs(st['thr']) / 32.0
    rpm.append(0.18 + 0.82 * thr)
    on.append(1.0 if st['engine'] else 0.0)
    fpv.append(1.0 if st['view'] == 'FP' else 0.0)
rpm = lp_fast(np.interp(t, ts, rpm), 1.5)
on = np.clip(lp_fast(np.interp(t, ts, on), 3.0), 0, 1)
fpv = np.interp(t, ts, fpv)

# ---- engine: outboard = pulse train + harmonics + exhaust burble
f0 = 26 + 62 * np.clip(rpm, 0, 1)
ph = 2 * np.pi * np.cumsum(f0) / SR
eng = sum(np.sin(ph * k + k) / k for k in range(1, 9))
eng += 0.6 * np.sin(ph * 0.5)
burble = lp_fast(rng.randn(N), 900) * (0.6 + 0.4 * np.sin(ph))
eng = lp_fast(eng + 1.6 * burble, 1400)
eng *= (0.020 + 0.032 * np.clip(rpm, 0, 1)) * on * (0.75 + 0.25 * fpv)

# ---- wind + water wash
wind = lp_fast(rng.randn(N), 500) * (0.5 + 0.3 * np.sin(2 * np.pi * 0.13 * t) + 0.2 * np.sin(2 * np.pi * 0.31 * t + 1))
wash = hp_fast(lp_fast(rng.randn(N), 3500), 600) * (0.4 + 0.6 * np.clip(rpm, 0, 1) * on) * (0.6 + 0.4 * np.sin(2 * np.pi * 0.4 * t) ** 2)
amb = 0.55 * wind + 0.10 * wash
amb *= 0.33

# ---- events
sfx = np.zeros(N)
L = lambda i: LS[i]
place(sfx, splash(1.3), 0.40, 0.55)                                   # he hits the water
place(sfx, click(1800, 0.07, 1.0), L(4) + 1.50, 0.9)                  # throttle into neutral detent
place(sfx, click(900, 0.05, 0.6), L(7) + 0.28, 0.5)                   # ring off its hook
place(sfx, splash(0.8, 1800), L(8) - 0.02, 0.35)                      # ring lands
place(sfx, click(3000, 0.04, 0.7), L(16) + 1.01, 1.0)                 # MOB button
for k in range(2):
    n = int(0.09 * SR); tt = np.arange(n) / SR
    place(sfx, np.sin(2 * np.pi * 1760 * tt) * np.exp(-tt * 18) * 0.25, L(16) + 1.14 + 0.13 * k, 0.6)   # plotter beep-beep
place(sfx, click(2200, 0.05, 0.4), L(19) + 1.12, 0.9)                 # flap snaps up
place(sfx, click(3000, 0.04, 0.7), L(20) + 0.24, 1.0)                 # distress button
place(sfx, click(1500, 0.06, 0.8), L(23) + 0.48, 0.7)                 # mic off its clip
place(sfx, click(1800, 0.07, 1.0), L(25) + 1.16, 0.9)                 # neutral click
place(sfx, click(2400, 0.05, 0.9), L(28) + 0.64, 1.0)                 # key
place(sfx, click(700, 0.12, 1.4), L(29) + 0.62, 0.9)                  # ladder clunk
place(sfx, splash(0.7, 2200), L(29) + 0.66, 0.30)
place(sfx, splash(0.9, 2000), L(30) + 0.2, 0.22)                      # he hauls himself out
# radio squelch under the Mayday
n = int(0.35 * SR)
place(sfx, hp_fast(rng.randn(n), 1500) * np.hanning(n) * 0.12, L(23) + 1.05, 1.0)

# ---- the one alarm: DSC two-tone, from the button press until the cut after "every boat"
a0, a1 = L(20) + 0.36, L(22) - 0.05
al = np.where((np.floor((t - a0) / 0.25) % 2) == 0, np.sin(2 * np.pi * 2200 * t), np.sin(2 * np.pi * 1300 * t))
gate = ((t >= a0) & (t < a1)).astype(float)
gate = lp_fast(gate, 30)
alarm = al * gate * (0.035 + 0.05 * fpv)

# ---- quiet music: soft pad + plucked arpeggio, A minor -> resolves to C at the end
bpm = 96
beat = 60 / bpm
chords = [[57, 60, 64], [53, 57, 60], [48, 55, 64], [55, 59, 62]]      # Am F C G
mus = np.zeros(N)
bar = beat * 4
nb = int(anim.END / bar) + 1
for b in range(nb):
    ch = chords[b % 4] if b * bar < LS[31] - 1.0 else [48, 55, 64]
    s0 = b * bar
    n = int(bar * SR * 1.15)
    tt = np.arange(n) / SR
    e = np.minimum(tt / 0.5, 1) * np.minimum((n / SR - tt) / 0.6, 1)
    pad = sum(np.sin(2 * np.pi * 440 * 2 ** ((m - 69) / 12) * tt) + 0.3 * np.sin(2 * np.pi * 880 * 2 ** ((m - 69) / 12) * tt) for m in ch)
    place(mus, pad * e, s0, 0.045)
    place(mus, np.sin(2 * np.pi * 440 * 2 ** ((ch[0] - 24 - 69) / 12) * tt) * e, s0, 0.10)
    for k in range(8):
        m = (ch + [ch[0] + 12])[[0, 1, 2, 3, 2, 1, 2, 1][k]] + 12
        nn = int(0.5 * SR); t2 = np.arange(nn) / SR
        fq = 440 * 2 ** ((m - 69) / 12)
        pl = (np.sin(2 * np.pi * fq * t2) + 0.4 * np.sin(4 * np.pi * fq * t2)) * np.exp(-t2 * 7)
        place(mus, pl, s0 + k * beat / 2, 0.07)
mus = lp_fast(mus, 3000)
mus *= np.minimum(t / 1.5, 1) * np.clip((anim.END - t) / 1.2, 0, 1)

# ---- voice
subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', os.path.join(A, 'voice.wav'), '-ar', str(SR), '-ac', '1', os.path.join(A, 'voice44.wav')], check=True)
v, _ = sf.read(os.path.join(A, 'voice44.wav'))
voice = np.zeros(N)
voice[:min(N, len(v))] = v[:N]
voice = voice / np.abs(voice).max() * 0.85
# duck the bed a little whenever he speaks
lvl = lp_fast(np.abs(voice), 6)
duck = 1 - 0.45 * np.clip(lvl / 0.08, 0, 1)

bed = (eng + amb) * duck * 0.9 + mus * (0.55 + 0.45 * duck) * 0.30 + alarm * (0.7 + 0.3 * duck)
mix = voice + bed + sfx * 0.33
mix = np.tanh(mix * 1.05) / 1.05
mix[:int(0.03 * SR)] *= np.linspace(0, 1, int(0.03 * SR))
mix[-int(0.5 * SR):] *= np.linspace(1, 0, int(0.5 * SR))
st2 = np.stack([mix, mix], axis=1)
sf.write(os.path.join(A, 'mix.wav'), st2, SR)
for nm, x in (('voice', voice), ('engine', eng), ('amb', amb), ('sfx', sfx * 0.33), ('alarm', alarm), ('music', mus * 0.55)):
    print('%-7s rms %.4f peak %.3f' % (nm, np.sqrt(np.mean(x ** 2)), np.abs(x).max()))
print('mix peak %.3f  dur %.2f' % (np.abs(mix).max(), N / SR))
