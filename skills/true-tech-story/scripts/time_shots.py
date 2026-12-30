#!/usr/bin/env python3
"""Cut every shot to the voice, using the real time of every word.

  time_shots.py shotlist.json words.json [--tail 0.9]

words.json: [["March", 0.0, 0.33], ...] = word, start, end (Cartesia and ElevenLabs both give this).
The "vo" lines of the shots, joined, must be the spoken text. "X Z" in the voice may be "XZ" in the shot.
Writes "dur" and "words" into the shotlist and prints where each shot starts.
"""
import argparse, json, re, sys
norm = lambda s: re.sub(r"[^a-z0-9]", "", s.lower())
def align(tokens, words):
    out, k = [], 0
    for tok in tokens:
        need, got, start = norm(tok), "", None
        while need and got != need:
            if k >= len(words): sys.exit(f"the voice ends before {tok!r}")
            w, a, b = words[k]; k += 1
            if start is None: start = a
            got += norm(w)
            if not need.startswith(got): sys.exit(f"shot text {tok!r} does not match spoken {got!r} at {a:.2f} s")
        out.append((tok, start if start is not None else out[-1][1], words[k - 1][2]))
    if k < len(words): sys.exit(f"spoken words missing from the shots, from {words[k][0]!r} at {words[k][1]:.2f} s")
    return out
if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("shotlist"); ap.add_argument("words"); ap.add_argument("--tail", type=float, default=.9); a = ap.parse_args()
    d = json.load(open(a.shotlist)); words = json.load(open(a.words)); fps = d.get("fps", 30)
    toks = [s.get("vo", "").split() for s in d["shots"]]
    if not all(toks): sys.exit("every shot needs a vo line")
    timed = align([t for ts in toks for t in ts], words); i, starts = 0, []
    groups = []
    for ts in toks: groups.append(timed[i:i + len(ts)]); i += len(ts)
    # the cut sits just before the first word of the next shot, on a whole frame
    starts = [0.] + [round(max(groups[k - 1][-1][1] + .1, g[0][1] - .08) * fps) / fps for k, g in enumerate(groups) if k]
    end = round((words[-1][2] + a.tail) * fps) / fps
    for k, s in enumerate(d["shots"]):
        s["dur"] = round((starts[k + 1] if k + 1 < len(starts) else end) - starts[k], 4)
        s["words"] = [[w, round(max(0, t - starts[k]), 3)] for w, t, _ in groups[k]]
        print(f"{k:2d}  {starts[k]:6.2f}  {s['dur']:5.2f} s  {s['scene']:9s} {s['vo']}")
    json.dump(d, open(a.shotlist, "w"), indent=1, ensure_ascii=False); print("total", end, "s")
