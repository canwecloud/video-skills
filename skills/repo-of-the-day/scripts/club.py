#!/usr/bin/env python3
"""A bigger, stereo soundtrack made from scratch: four-on-the-floor house with pumping chords, plucks, sub bass, risers and room.
Nothing is sampled or downloaded, so there is nothing to license.

  club.py --cues cues.json --voice voice.wav --out DIR

cues.json: {"duration", "bpm", "offset": s of the first beat, "music_db": -14, "sfx_db": -9,
  "parts": [[from, to, "intro|full|break|lift"], ...], "drops": [s, ...], "stop": [[from, to], ...], "sfx": [[time, name, gain, pan], ...]}
Effects: every name in sound.py, plus hit, zip, suck, glass, land. Writes music.wav, sfx.wav, mix.wav and beat.json
(kick times and 24 loudness bands at 60 a second, so the picture can move with the music).
"""
import argparse, json, os, subprocess, sys, wave
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); import sound as S
from sound import SR, T, env, lp, hp, noise, sweep, bell, norm, hz, level, load
rng = np.random.default_rng(11)
def room(s, d, c):                                                   # impulse response of a room, two different ears
    n = T(s); return np.stack([lp(hp(rng.standard_normal(len(n)), 250), c) * np.exp(-n * d) for _ in '12'])
def conv(x, ir):
    n = x.shape[-1] + ir.shape[-1]; f = 2 ** int(np.ceil(np.log2(n))); y = np.fft.irfft(np.fft.rfft(x, f) * np.fft.rfft(ir, f), f)[..., :x.shape[-1]]; return y / np.sqrt((ir ** 2).sum(-1, keepdims=True))
def pan(x, p): a = (p + 1) * np.pi / 4; return np.stack([x * np.cos(a), x * np.sin(a)]) * 2 ** .5
def saw(f, n, ph=0.): k = np.arange(1, max(2, int(9000 / f)))[:40]; return sum(np.sin(2 * np.pi * f * j * n + ph * j) / j for j in k)
# ---- instruments
def kick(): n = T(.34); return env(np.sin(2 * np.pi * (47 * n + 5.2 * (1 - np.exp(-n * 34)))), .0008, 9) + .22 * env(hp(noise(.34), 2500), .0004, 260)
def clap(): x = hp(lp(noise(.3), 7500), 900); n = T(.3); return x * (sum(np.exp(-np.maximum(0, n - d) * 120) * (n >= d) for d in (0, .011, .022)) * .6 + np.exp(-np.maximum(0, n - .03) * 20) * (n >= .03))
def hat(o=False): return env(hp(noise(.22 if o else .06), 7200), .0006, 17 if o else 80)
def shaker(): x = hp(lp(noise(.09), 11000), 5200); return x * np.sin(np.pi * np.linspace(0, 1, len(x))) ** 2
def tom(m): return env(sweep(hz(m) * 1.7, hz(m), .3, .4), .001, 12)
def sub(m, s): n = T(s); x = np.sin(2 * np.pi * hz(m) * n); return (np.tanh(1.5 * x) + .22 * lp(saw(hz(m + 12), n), 620)) * np.minimum(1, n / .006) * np.minimum(1, (s - n) / .02)
def chord(ms, s, bright):                                            # wide detuned saws
    n = T(s); o = np.zeros((2, len(n)))
    for m in ms:
        for d, p in ((-.11, -.9), (-.05, .5), (0, 0), (.06, -.5), (.12, .9)): o += pan(saw(hz(m + d), n, rng.uniform(0, 6.28)), p)
    return np.stack([lp(c, bright) for c in o]) * np.minimum(1, n / .01) * np.minimum(1, (s - n) / .03) / len(ms) / 5
def pluck(m, s=.5): n = T(s); f = hz(m); x = saw(f, n); return env(lp(x, 1400) + .7 * hp(lp(x, 5200), 1400) * np.exp(-n * 22), .002, 8)
# ---- extra effects
def hit(): x = env(sweep(95, 29, 1.6, .3), .002, 2.6); return x * 1.1 + .5 * env(lp(noise(1.6), 2600), .0008, 15) + .16 * env(hp(noise(1.6), 3500), .001, 6)
def zip_(): n = np.linspace(0, 1, int(.3 * SR)); x = noise(.3); return (hp(lp(x, 9000), 2500) * n ** 1.5 + .35 * sweep(300, 2600, .3, 1.5) * n) * np.minimum(1, (1 - n) / .06)
def suck(): n = np.linspace(0, 1, int(.42 * SR)); return (lp(hp(noise(.42), 300), 4000) * .8 + .5 * sweep(90, 420, .42, 2)) * n ** 3 * np.minimum(1, (1 - n) / .03)
def glass(): return S.seqd([(i * .018, bell([(f, 1), (f * 2.7, .4)], .5, 11) * (1 - i * .09)) for i, f in enumerate((3520, 2794, 4186, 3136, 4699, 3951))])
def land(): return env(sweep(110, 42, .5, .45), .001, 9) + .5 * env(lp(noise(.5), 1800), .0006, 34)
FX = {**S.FX, 'hit': hit, 'zip': zip_, 'suck': suck, 'glass': glass, 'land': land}
# ---- F minor: Fm9, Dbmaj7, Ab, Eb
PROG = [(29, (53, 56, 60, 63, 67)), (25, (53, 56, 60, 61, 65)), (32, (51, 56, 60, 63, 68)), (27, (51, 55, 58, 63, 67))]
RIFF = [(0, 3, .9), (.75, 4, .7), (1.5, 2, .8), (2.25, 3, .6), (2.5, 4, .9), (3.25, 1, .7), (3.5, 3, .6)]
def music(c):
    D, b, off = c['duration'], 60 / c['bpm'], c.get('offset', 0); N = int(D * SR); L = N + 4 * SR; mk = lambda: np.zeros((2, L))
    dr, ba, ch, pl, fx = mk(), mk(), mk(), mk(), mk(); kicks = []
    part = lambda t: next((p for a, z, p in c['parts'] if a - .02 <= t < z - .02), None); stop = lambda t: any(a - .01 <= t < z - .01 for a, z in c.get('stop', []))
    def add(bus, x, t, g):
        i = int(round(t * SR))
        if i < 0: x = x[..., -i:]; i = 0
        if i < N: e = min(L, i + x.shape[-1]); bus[:, i:e] += (x if x.ndim == 2 else np.stack([x, x]))[:, :e - i] * g
    beat = int(np.ceil(-off / b)) ; beat = -4
    while off + beat * b < D:
        t, k = off + beat * b, beat % 4; root, v = PROG[(beat // 4) % 4]; p = part(max(t, 0)); full, lift, brk = p == 'full', p == 'lift', p == 'break'
        if p and not stop(t):
            if full or lift or (p == 'intro'): add(dr, kick(), t, .9); kicks.append(t) if t >= 0 else 0
            if (full or lift) and k % 2: add(dr, pan(clap(), .05), t, .42); add(dr, pan(clap(), -.3), t + .012, .12)
            if full or lift: add(dr, pan(hat(True), .25), t + b / 2, .2)
            if full or lift:
                for q in range(4): add(dr, pan(shaker(), (-.6, .6)[q % 2]), t + q * b / 4, (.1, .05, .13, .07)[q])
            if (beat % 16) == 15 and (full or lift): [add(dr, pan(tom(53 - 4 * q), -.5 + .33 * q), t + q * b / 4, .4) for q in range(4)]
            if full or lift:
                for q, g in ((.25, .8), (.5, 1), (.75, .85)): add(ba, sub(root + (12 if q == .75 and k == 3 else 0), b * .23), t + q * b, .42 * g)
            elif p == 'intro': add(ba, sub(root, b * .45), t + b / 2, .3)
            add(ch, chord(v, b, 4200 if full else 6000 if lift else 1100 if p == 'intro' else 800), t, .9 if full or lift else .7)
            if brk and k % 2 == 0: add(dr, pan(clap(), 0), t, .1)
        if k == 0:
            for q, n_, g in RIFF:
                u = t + q * b
                if part(max(u, 0)) and not stop(u): hi = 12 if part(max(u, 0)) in ('full', 'lift') else 0; add(pl, pan(pluck(v[n_] + hi), .5 if n_ % 2 else -.5), u, .34 * g)
        beat += 1
    n = np.arange(L) / SR; pump = np.ones(L)
    for t in kicks: i = int(t * SR); w = int(.30 * SR); z = np.minimum(1, np.linspace(0, 1, w) ** .8 * 1.05); e = min(L, i + w); pump[i:e] = np.minimum(pump[i:e], .12 + .88 * z[:e - i])
    dly = mk(); d3 = int(.75 * b * SR)
    for r in range(1, 5): dly[r % 2, r * d3:] += pl[:, :-r * d3].sum(0) * .5 * .52 ** r                                     # ping-pong echo
    for t in c.get('drops', []):
        s = 1.1; n_ = np.linspace(0, 1, int(s * SR)); up = (hp(rng.standard_normal(len(n_)), 1200) * .5 + .4 * sweep(160, 1300, s, 1.8)) * n_ ** 2.6; add(fx, pan(up, 0), t - s, .3); cr = env(hp(noise(1.8), 3800), .001, 2.4); add(fx, np.stack([cr, np.roll(cr, 400)]), t, .16)
    hall = room(1.6, 4.2, 6500); o = dr + ba * pump + (ch * .62 + conv(ch, hall) * .012 * 20) * pump + (pl + dly) * (.35 + .65 * pump) + conv(pl + dly, hall) * .25 * pump + conv(dr, room(.35, 16, 7000)) * .09 + fx
    o = np.stack([hp(x, 28) for x in o]); m = o.mean(0); sd = (o[0] - o[1]) / 2; sd = hp(sd, 160); o = np.stack([m + sd, m - sd]); o = np.tanh(o / np.percentile(np.abs(o), 99.7) * 1.05)[:, :N]   # mono low end, soft glue
    for a, z in c.get('stop', []): t = np.arange(N) / SR; o = o * (1 - np.clip((t - a) / .03, 0, 1) * np.clip((z - t) / .01, 0, 1))
    return o, kicks
def save(p, x): w = wave.open(p, 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(x.T, -1, 1) * 32767).astype('<i2').tobytes()); w.close()
if __name__ == '__main__':
    a = argparse.ArgumentParser(); [a.add_argument('--' + k, required=True) for k in ('cues', 'voice', 'out')]; a = a.parse_args(); c = json.load(open(a.cues)); N = int(c['duration'] * SR); os.makedirs(a.out, exist_ok=True)
    v = load(a.voice)[:N]; v = np.pad(v, (0, N - len(v))); m, kicks = music(c); raw = m.copy(); s = np.zeros((2, N + 3 * SR))
    for t, name, g, p in c['sfx']: x = pan(norm(FX[name]()) * g, p); i = max(0, int(t * SR)); e = min(s.shape[1], i + x.shape[1]); s[:, i:e] += x[:, :e - i]
    s = (s + conv(s, room(.9, 7, 6000)) * .12)[:, :N]; vl = level(v); m *= 10 ** ((vl + c.get('music_db', -14) - level(m.mean(0))) / 20); s *= 10 ** ((vl + c.get('sfx_db', -9) - level(s.mean(0))) / 20)
    f = lp(np.abs(v), 6); d = np.clip(f / (np.percentile(f, 75) + 1e-9) * 1.3, 0, 1)                    # where the voice speaks
    band = lambda x: np.stack([lp(hp(q, 700), 5000) for q in x]); m = m * (1.3 - .5 * d) - .5 * d * band(m); s = s * (1 - .3 * d) - .5 * d * band(s)   # music opens up between words, leaves the speech band free
    fade = np.minimum(1, (N - np.arange(N)) / (.35 * SR)); x = (m + s + v) * fade; save(a.out + '/music.wav', m * fade); save(a.out + '/sfx.wav', s * fade); save(a.out + '/pre.wav', x * .85 / np.abs(x).max())
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-i', a.out + '/pre.wav', '-af', 'acompressor=threshold=-16dB:ratio=2:attack=12:release=140,loudnorm=I=-14:TP=-1.5:LRA=9', '-ar', str(SR), a.out + '/mix.wav'], check=True); os.remove(a.out + '/pre.wav')
    r = raw.mean(0); W = 2048; E = np.geomspace(40, 12000, 25); F = np.fft.rfftfreq(W, 1 / SR); B = []
    for i in range(int(c['duration'] * 60)):
        q = int(i / 60 * SR) - W // 2; z = np.pad(r, (W, W))[q + W:q + 2 * W] * np.hanning(W); P = np.abs(np.fft.rfft(z)); B.append([float(np.sqrt(np.mean(P[(F >= lo) & (F < max(hi, lo + 24))] ** 2))) for lo, hi in zip(E, E[1:])])
    B = np.array(B); B = np.clip(B / (np.percentile(B, 97, 0) + 1e-9), 0, 1.15); json.dump({'kicks': [round(k, 3) for k in kicks], 'bands': B.round(3).tolist()}, open(a.out + '/beat.json', 'w'))
    print(f"music {level(m.mean(0))-vl:+.1f} dB, effects {level(s.mean(0))-vl:+.1f} dB relative to voice; {len(c['sfx'])/c['duration']*10:.1f} effects per 10 s; {len(kicks)} kicks; width {np.std(m[0]-m[1])/np.std(m[0]+m[1]):.2f}")
