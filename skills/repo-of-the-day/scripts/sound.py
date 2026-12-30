#!/usr/bin/env python3
"""Background music and sound effects made from scratch with numpy, mixed under a voice.
No samples or downloads, so there is nothing to license or credit.

  sound.py --cues cues.json --out DIR [--voice voice.wav] [--ui-sounds DIR]

cues.json: {"duration": s, "bpm": n, "drums": [[from, to], ...], "music_db": -10, "sfx_db": -7,
            "sfx": [[time, name, gain], ...]}
"ui:tick" and the other names in DIR play Bencho's interface sounds (video-studio/scripts/setup.sh ui-sounds).
"mood": "dark" is a slow, tense bed for true stories ("drums" adds a heartbeat). "stop": [[from, to], ...] mutes the music.
"clear": true keeps every word easy to hear: effects and music step back under the voice, and nothing is distorted.
"drums": [] and "music_db": -90 give effects only.
Writes music.wav, sfx.wav, mix.wav and prints the measured levels.
"""
import argparse, json, os, subprocess, wave
import numpy as np
SR = 48000
rng = np.random.default_rng(7)
T = lambda s: np.arange(int(s * SR)) / SR
noise = lambda s: rng.standard_normal(int(s * SR))
norm = lambda x: x / (np.abs(x).max() + 1e-9)
def lp(x, c):
    f = np.fft.rfftfreq(len(x), 1 / SR); return np.fft.irfft(np.fft.rfft(x) / (1 + (f / c) ** 4), len(x))
def hp(x, c): return x - lp(x, c)
def env(x, a=.003, d=8.): n = np.arange(len(x)) / SR; return x * np.minimum(1, n / a) * np.exp(-n * d)
def sweep(f0, f1, s, k=1.): n = np.linspace(0, 1, int(s * SR)) ** k; return np.sin(2 * np.pi * np.cumsum(f0 + (f1 - f0) * n) / SR)
def bell(fs, s=.9, d=7): n = T(s); return env(sum(a * np.sin(2 * np.pi * f * n) for f, a in fs), .001, d)
def seqd(parts):
    n = max(int(t * SR) + len(x) for t, x in parts); o = np.zeros(n)
    for t, x in parts: i = int(t * SR); o[i:i + len(x)] += x
    return o
# ---- effects
def whoosh(s=.36, up=True):
    x = noise(s); n = np.linspace(0, 1, len(x)); n = n if up else n[::-1]; o = np.zeros(len(x))
    for c, k in ((450, .25), (1300, .5), (3200, .72)): o += lp(hp(x, c * .6), c * 1.6) * np.exp(-((n - k) ** 2) / .03)
    return o * np.sin(np.pi * np.linspace(0, 1, len(x))) ** 1.4
def boom(): return env(sweep(120, 34, 1.3, .35), .003, 3.2) + .25 * env(lp(noise(1.3), 700), .001, 22)
def thud(): return env(sweep(150, 45, .35, .5), .002, 12) + .4 * env(lp(noise(.35), 1200), .001, 45)
def pop(): return env(sweep(340, 1050, .1, .7), .002, 30)
def tick(): return env(hp(noise(.03), 2500), .0005, 190)
def key(): return env(hp(noise(.05), 1500), .0005, 110) + .5 * env(sweep(260, 170, .05), .001, 90)
def slash(): return env(hp(noise(.2), 2600), .004, 22) * 1. + .5 * np.pad(env(sweep(900, 180, .16), .002, 24), (0, int(.2 * SR) - int(.16 * SR)))
def ding(): return seqd([(0, bell([(1318, 1), (2637, .4), (3955, .2)], .8, 8)), (.075, bell([(1976, 1), (3951, .35)], .9, 7))])
def sparkle(): return seqd([(i * .05, bell([(f, 1), (f * 2.01, .3)], .7, 8) * (.6 + .1 * i)) for i, f in enumerate((1568, 1976, 2349, 3136, 3951))])
def riser(s=.9): n = np.linspace(0, 1, int(s * SR)); return (hp(noise(s), 900) * .7 + .5 * sweep(180, 900, s, 1.6)) * n ** 2.2
def counter(): return seqd([(i * .062, bell([(880 * 2 ** (i / 14), 1), (1760 * 2 ** (i / 14), .3)], .09, 34)) for i in range(16)])
def warn(): return seqd([(0, bell([(466, 1), (932, .4)], .3, 11)), (.17, bell([(370, 1), (740, .4)], .5, 8))])
def send(): return seqd([(0, whoosh(.42) * .8), (.3, bell([(1175, 1), (2350, .3)], .5, 9) * .6)])
def splash():
    x = noise(1.5); n = T(1.5); return env(lp(hp(x, 500), 5200), .02, 4.2) + .5 * env(lp(noise(1.5), 420), .03, 5) + .12 * env(hp(x, 5000), .15, 3.2) * (1 + np.sin(2 * np.pi * 17 * n + 3 * np.sin(2 * np.pi * 3.1 * n)))
FX = {k: globals()[k] for k in 'whoosh boom thud pop tick key slash ding sparkle riser counter warn send splash'.split()}
# ---- music: an original loop, Am F C G with an answering figure every other pass
CH = [(45, (57, 60, 64, 67), (76, 72, 69, 72, 76, 79, 76, 72)), (41, (57, 60, 65, 69), (77, 72, 69, 72, 77, 81, 77, 72)),
      (48, (55, 60, 64, 67), (76, 72, 67, 72, 76, 79, 84, 79)), (43, (55, 59, 62, 67), (74, 71, 67, 71, 74, 79, 83, 79))]
def hz(m): return 440 * 2 ** ((m - 69) / 12)
def marimba(m, s=.4): n = T(s); f = hz(m); return env(np.sin(2 * np.pi * f * n) + .28 * np.sin(2 * np.pi * 4 * f * n) * np.exp(-n * 26), .002, 10)
def bass(m, s=.4): n = T(s); f = hz(m); return env(np.tanh(1.6 * (np.sin(2 * np.pi * f * n) + .35 * np.sin(4 * np.pi * f * n))), .004, 5.5)
def pad(ms, s): n = T(s); x = sum(np.sin(2 * np.pi * hz(m) * r * n) for m in ms for r in (.997, 1.003)); return x * np.sin(np.pi * np.linspace(0, 1, len(n))) ** .5
def kick(): return env(sweep(130, 44, .26, .4), .001, 13)
def clap(): return env(lp(hp(noise(.16), 900), 5000), .001, 26)
def hat(): return env(hp(noise(.05), 6500), .0005, 85)
def music(dur, bpm, drums):
    N = int(dur * SR); o = np.zeros(N + 3 * SR); b = 60 / bpm
    def add(x, t, g): i = int(t * SR); e = min(len(o), i + len(x)); o[i:e] += x[:e - i] * g if i < N else 0
    on = lambda t: any(a - .01 <= t < z - .01 for a, z in drums)
    bar = 0
    while bar * 4 * b < dur:
        t0 = bar * 4 * b; root, ch, tune = CH[bar % 4]
        add(pad(ch, 4 * b), t0, .035)
        for i, m in enumerate(tune):
            t = t0 + i * b / 2
            if bar % 8 < 4 and i in (3, 6): continue
            add(marimba(m), t, .30 if i % 2 == 0 else .2)
        for i in (0, 1.5, 2, 3): add(bass(root - 12 if i != 1.5 else root, .42), t0 + i * b, .34 if on(t0 + i * b) else .16)
        for i in range(8):
            t = t0 + i * b / 2
            if not on(t): continue
            if i in (0, 4): add(kick(), t, .75)
            if i in (2, 6): add(clap(), t, .3)
            add(hat(), t, .14 if i % 2 else .07)
        bar += 1
    return o[:N]
def dark(dur, bpm, drums):   # low drone, a clock-like pulse and a few bell notes in A minor
    N = int(dur * SR); o = np.zeros(N + 6 * SR); b = 60 / bpm; n = T(dur + .01)[:N]
    def add(x, t, g): i = int(t * SR); e = min(len(o), i + len(x)); o[i:e] += x[:e - i] * g if i < N else 0
    for i, t0 in enumerate(np.arange(0, dur, 8 * b)): add(pad(((33, 45, 52, 60), (29, 41, 48, 57), (31, 43, 50, 58), (28, 40, 47, 56))[i % 4], 8 * b + .6), t0, .05)
    for i, t in enumerate(np.arange(0, dur, b / 2)):
        add(env(lp(hp(noise(.05), 1800), 6000), .001, 95), t, .1 if i % 2 else .17); add(bass((33, 33, 33, 36, 33, 33, 32, 33)[i % 8], .3), t, .2)
        if i % 8 in (0, 5): add(bell([(hz(m := (69, 72, 76, 71)[i // 8 % 4]), 1), (hz(m) * 2.76, .25)], 2.2, 2.2), t, .1)
        if i % 4 == 0 and any(p - .01 <= t < q - .01 for p, q in drums): add(kick(), t, .7); add(kick(), t + b * .36, .42)
    return o[:N]
def load(p):
    r = subprocess.run(['ffmpeg', '-v', 'error', '-i', p, '-f', 'f32le', '-ac', '1', '-ar', str(SR), '-'], capture_output=True, check=True)
    return np.frombuffer(r.stdout, np.float32).astype(float)
def save(p, x):
    w = wave.open(p, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes((np.clip(np.stack([x, x], 1), -1, 1) * 32767).astype('<i2').tobytes()); w.close()
def level(x, gate=-40):   # RMS of the parts that are actually sounding
    k = SR // 20; r = np.sqrt(np.mean(x[:len(x) // k * k].reshape(-1, k) ** 2, 1)); r = r[r > r.max() * 10 ** (gate / 20)]
    return 20 * np.log10(np.sqrt(np.mean(r ** 2)))
if __name__ == '__main__':
    a = argparse.ArgumentParser(); [a.add_argument('--' + k, required=k != 'voice') for k in ('voice', 'cues', 'out')]; a.add_argument('--ui-sounds', default=os.path.expanduser('~/.cache/video-studio/ui-sounds/wav')); a = a.parse_args()
    c = json.load(open(a.cues)); N = int(c['duration'] * SR); os.makedirs(a.out, exist_ok=True)
    v = load(a.voice)[:N] if a.voice else np.zeros(N); v = np.pad(v, (0, N - len(v)))
    m = (dark if c.get('mood') == 'dark' else music)(c['duration'], c['bpm'], c['drums']); s = np.zeros(N)
    for t, name, g in c['sfx']:
        x = norm(load(f'{a.ui_sounds}/{name[3:]}.wav') if name.startswith('ui:') else FX[name]()) * g; i = max(0, int(t * SR)); e = min(N, i + len(x)); s[i:e] += x[:e - i]
    vl = level(v) if a.voice else -20; m *= 10 ** ((vl + c.get('music_db', -10) - level(m)) / 20)
    s *= 10 ** ((vl + c.get('sfx_db', -7) - level(s)) / 20)
    f = lp(np.abs(v), 5); d = np.clip(f / (np.percentile(f, 75) + 1e-9), 0, 1)
    m *= 1.25 - .5 * d; m -= .45 * d * lp(hp(m, 1200), 4500)      # duck, and clear the speech band while the voice speaks
    clear = c.get('clear')
    if clear:                                                     # voice first: effects and music step back while words are spoken
        g = np.convolve(d, np.ones(int(.06 * SR)) / int(.06 * SR), 'same'); g = np.clip(g * 1.6, 0, 1)
        s = s * (1 - .45 * g); s -= .6 * g * lp(hp(s, 900), 6000); m *= 1 - .3 * g
    for x, y in c.get('stop', []): t = np.arange(N) / SR; m *= 1 - np.clip((t - x) / .04, 0, 1) * np.clip((y - t) / .12, 0, 1)
    fade = np.minimum(1, (N - np.arange(N)) / (.5 * SR))
    save(a.out + '/music.wav', m * fade); save(a.out + '/sfx.wav', s * fade); save(a.out + '/pre.wav', ((v + m + s) * .9 / max(1, np.abs(v + m + s).max()) if clear else np.tanh((v + m + s) * .8)) * fade)
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', a.out + '/pre.wav', '-af', 'loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', str(SR), a.out + '/mix.wav'], check=True); os.remove(a.out + '/pre.wav')
    print(f"music {level(m)-vl:+.1f} dB, effects {level(s)-vl:+.1f} dB relative to voice; {len(c['sfx'])/c['duration']*10:.1f} effects per 10 s")
