#!/usr/bin/env python3
"""Shorten the pauses in a voice-over and move the word timings with it.

  tighten.py voice.pcm|voice.wav words.json OUT_DIR [--gap 0.14] [--sentence 0.24] [--start 0.04]

words.json: [["word", start, end], ...]. Longest pause kept: --gap inside a sentence, --sentence after . ? !
Raw .pcm must be 16-bit mono 44.1 kHz. Writes voice.wav and words.json to OUT_DIR. Speech itself is not touched.
"""
import argparse, json, os, wave
import numpy as np
SR = 44100
ap = argparse.ArgumentParser(); ap.add_argument("voice"); ap.add_argument("words"); ap.add_argument("out")
for k, v in (("gap", .14), ("sentence", .24), ("start", .04)): ap.add_argument("--" + k, type=float, default=v)
a = ap.parse_args(); words = json.load(open(a.words))
if a.voice.endswith(".wav"):
    w = wave.open(a.voice); assert (w.getnchannels(), w.getsampwidth(), w.getframerate()) == (1, 2, SR), "need 16-bit mono 44.1 kHz"; raw = w.readframes(w.getnframes())
else: raw = open(a.voice, "rb").read()
x = np.frombuffer(raw, "<i2").astype(np.float32) / 32768
k = SR // 100; r = np.sqrt(np.mean(x[:len(x) // k * k].reshape(-1, k) ** 2, 1)); quiet = r < max(.004, np.percentile(r, 90) * .035)
# cut only in the middle of measured silence between two words, never on the timestamps alone
cuts, i = [], 0
while i < len(quiet):
    if not quiet[i]: i += 1; continue
    j = i
    while j < len(quiet) and quiet[j]: j += 1
    s, e = i / 100, j / 100; before = [w for w in words if w[1] < (s + e) / 2]
    keep = a.start if not before else a.sentence if before[-1][0][-1] in ".?!" else a.gap
    if j < len(quiet) and e - s > keep: cuts.append((s + keep / 2, e - keep / 2) if before else (0, e - keep))
    i = j
move = lambda t: t - sum(min(max(t - s, 0), e - s) for s, e in cuts)
parts, p, f = [], 0, int(.004 * SR)
for s, e in cuts:
    seg = x[p:int(s * SR)].copy(); p = int(e * SR)
    if len(seg) > 2 * f: seg[-f:] *= np.linspace(1, 0, f); parts.append(seg)
parts.append(x[p:]); y = np.concatenate(parts); os.makedirs(a.out, exist_ok=True)
o = wave.open(os.path.join(a.out, "voice.wav"), "wb"); o.setnchannels(1); o.setsampwidth(2); o.setframerate(SR); o.writeframes((y * 32767).astype("<i2").tobytes()); o.close()
json.dump([[w, round(move(s), 3), round(move(e), 3)] for w, s, e in words], open(os.path.join(a.out, "words.json"), "w"))
print(f"{len(x)/SR:.2f} s -> {len(y)/SR:.2f} s, {len(cuts)} pauses shortened")
