#!/usr/bin/env python3
"""Get a finished vertical video ready for an honest review (references/review.md has the score sheet).

  review.py video.mp4 [--out DIR] [--words words.json] [--sheet-every 1]

Writes hook.jpg (0 to 1.5 s, what stops the scroll), sheet.jpg (one frame a second), ending.jpg (last 3 s)
and metrics.json: size, fps, loudness, cuts, longest still stretch, silent gaps, words a minute.
Prints every number that is outside the target. Needs numpy and ffmpeg.
"""
import argparse, json, os, re, subprocess
import numpy as np
def ff(*a, raw=False):
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *map(str, a)], capture_output=True)
    return r.stdout if raw else r.stderr.decode("utf-8", "replace")
def tiles(v, out, start, every, n, width, cols):
    ff("-y", "-ss", max(0, start), "-i", v, "-vf", f"fps=1/{every}:start_time=0:round=down,scale={width}:-2,tile={cols}x{-(-n // cols)}:padding=6:color=white", "-frames:v", 1, "-q:v", 3, out)
ap = argparse.ArgumentParser(); ap.add_argument("video"); ap.add_argument("--out"); ap.add_argument("--words"); ap.add_argument("--sheet-every", type=float, default=1); a = ap.parse_args()
v = a.video; out = a.out or os.path.splitext(v)[0] + "-review"; os.makedirs(out, exist_ok=True)
pr = json.loads(subprocess.check_output(["ffprobe", "-v", "error", "-show_streams", "-show_format", "-of", "json", v])); st = pr["streams"]
vid = next(s for s in st if s["codec_type"] == "video"); snd = any(s["codec_type"] == "audio" for s in st); dur = float(pr["format"]["duration"])
num, den = map(int, vid["avg_frame_rate"].split("/")); m = {"seconds": round(dur, 2), "size": f"{vid['width']}x{vid['height']}", "fps": round(num / den, 2), "megabytes": round(int(pr["format"]["size"]) / 1e6, 1)}
f = os.path.join
tiles(v, f(out, "hook.jpg"), 0, .25, 6, 420, 6); tiles(v, f(out, "sheet.jpg"), 0, a.sheet_every, int(np.ceil(dur / a.sheet_every)), 216, 10); tiles(v, f(out, "ending.jpg"), dur - 3, .5, 6, 420, 6)
# picture change, 10 times a second, on a small grey copy
g = np.frombuffer(ff("-i", v, "-vf", "fps=10,scale=54:96,format=gray", "-f", "rawvideo", "-", raw=True), np.uint8).reshape(-1, 96, 54).astype(np.float32)
d = np.abs(np.diff(g, axis=0)).mean((1, 2)); cuts = [round((i + 1) / 10, 1) for i, x in enumerate(d) if x > 14 and x > 3 * np.median(d[max(0, i - 5):i + 6])]
run = best = 0
for x in d: run = run + 1 if x < .25 else 0; best = max(best, run)
m.update(cuts=cuts, longest_still_s=best / 10, first_frame_brightness=round(float(g[0].mean()), 1), first_second_change=round(float(d[:10].mean()), 2))
marks = [0, *cuts, dur]; m["longest_shot_s"] = round(max(b - q for q, b in zip(marks, marks[1:])), 1)
if snd:
    e = ff("-i", v, "-af", "ebur128=peak=true,silencedetect=noise=-42dB:d=0.6", "-f", "null", "-"); tail = e[e.rindex("Summary:"):]
    m["lufs"] = float(re.search(r"I:\s+(-?[\d.]+)", tail)[1]); m["true_peak_db"] = float(re.search(r"Peak:\s+(-?[\d.]+)", tail)[1]); m["silent_gaps"] = len(re.findall("silence_start", e))
if a.words:
    w = [(x["text"], x["start"], x["end"]) if isinstance(x, dict) else x for x in json.load(open(a.words))]; m["words_a_minute"] = round(len(w) / (w[-1][2] - w[0][1]) * 60); m["voice_starts_s"] = round(w[0][1], 2)
json.dump(m, open(f(out, "metrics.json"), "w"), indent=1); print(json.dumps(m, indent=1))
bad = [msg for ok, msg in [
    (m["size"] == "1080x1920", "not 1080x1920"), (m["fps"] >= 30, "under 30 fps"), (snd, "no sound"),
    (not snd or -16 <= m["lufs"] <= -13, f"loudness {m.get('lufs')} LUFS, want -16 to -13"), (not snd or m["true_peak_db"] <= -1, f"peak {m.get('true_peak_db')} dB, want -1 or lower"),
    (not m.get("silent_gaps"), "a silent gap over 0.6 s"), (m["longest_still_s"] <= 1, f"picture stands still for {m['longest_still_s']} s"), (m["longest_shot_s"] <= 5, f"one shot lasts {m['longest_shot_s']} s"),
    (m["first_frame_brightness"] > 12, "the first frame is almost black"), (m["first_second_change"] > .6, "hardly anything moves in the first second"), (m.get("voice_starts_s", 0) <= .3, "the voice starts late"),
    (150 <= m.get("words_a_minute", 200) <= 280, f"{m.get('words_a_minute')} words a minute")] if not ok]
print("CHECK:", *(bad or ["all numbers are in range"]), sep="\n  "); print("Now look at", out, "and score it with references/review.md")
