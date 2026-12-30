#!/usr/bin/env python3
"""Make a voice-over clear on a phone speaker: remove noise and mud, even out the level, lift the consonants.

  clean_voice.py IN.wav|mp3 OUT.wav [--like REF.wav] [--tempo 1.0]

Measures the voice first and corrects only what is off, within limits (+7/-6 dB), so it cannot turn harsh or thin.
Timing stays the same unless --tempo is given (then divide the word times by it).
"""
import argparse, os, subprocess, numpy as np
SR = 44100
BANDS = [(80, 250), (250, 500), (500, 1000), (1000, 2000), (2000, 4000), (4000, 8000), (8000, 14000)]
GOAL = np.array([-3., -2., -3., -8., -11., -17., -23.])   # clear male speech, dB in each band, only the shape matters
def load(f): return np.frombuffer(subprocess.run(["ffmpeg", "-v", "error", "-i", f, "-ac", "1", "-ar", str(SR), "-f", "s16le", "-"], capture_output=True, check=True).stdout, "<i2") / 32768
def shape(x):
    n = 2048; f = np.fft.rfftfreq(n, 1 / SR); X = np.array([np.abs(np.fft.rfft(x[i:i + n] * np.hanning(n))) ** 2 for i in range(0, len(x) - n, n // 2)]); e = X.sum(1); X = X[e > np.percentile(e, 40)].mean(0)
    s = 10 * np.log10([X[(f >= a) & (f < b)].sum() + 1e-12 for a, b in BANDS]); return s - s[:5].mean()
if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("src"); a.add_argument("out"); a.add_argument("--like"); a.add_argument("--tempo", type=float, default=1.0); a = a.parse_args()
    goal = shape(load(a.like)) if a.like else GOAL - GOAL[:5].mean(); gain = np.clip(goal - shape(load(a.src)), -6, 7)
    def eq(gain, low=True):
        pts = ([(20, -24), (60, -12)] if low else [(20, 0)]) + [(int((x * y) ** .5), g) for (x, y), g in zip(BANDS, gain)] + [(18000, min(gain[-1], 0))]
        return "firequalizer=gain='cubic_interpolate(f)':gain_entry='" + ";".join(f"entry({f},{g:.1f})" for f, g in pts) + "'"
    def run(src, out, *f): subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", src, "-af", ",".join(f), "-ar", str(SR), "-ac", "1", "-c:a", "pcm_s16le", out], check=True)
    tmp = a.out + ".tmp.wav"; tempo = [f"rubberband=tempo={a.tempo}:formant=preserved:pitchq=quality"] if a.tempo != 1 else []
    run(a.src, tmp, "highpass=f=75", "afftdn=nr=14:nf=-42:tn=1", eq(gain), "deesser=i=0.35:m=0.5:f=0.5", "acompressor=threshold=-20dB:ratio=2.2:attack=8:release=110:makeup=2dB", *tempo)
    run(tmp, a.out, eq(np.clip(goal - shape(load(tmp)), -6, 4), False), "loudnorm=I=-16:TP=-2:LRA=9"); os.remove(tmp)   # second pass: what the first one left over
    after = shape(load(a.out)) - goal
    for (x, y), g, r in zip(BANDS, gain, after): print(f"{x:>5}-{y:<5} Hz  changed {g:+5.1f} dB   now {r:+5.1f} dB from the goal")
