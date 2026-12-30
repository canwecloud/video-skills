"""Build render/timeline.js from segments.json + audio/*.words.json + wav durations."""
import json, wave
segs = json.load(open("segments.json", encoding="utf-8"))
LEAD, GAP, TAIL = 0.25, 0.35, 1.5
t = LEAD; out = []
for s in segs:
    w = wave.open(f"audio/{s['id']}.wav"); dur = w.getnframes() / w.getframerate()
    words = json.load(open(f"audio/{s['id']}.words.json", encoding="utf-8"))
    out.append({"id": s["id"], "start": round(t, 3), "end": round(t + dur, 3), "en": s["en"],
                "words": [[x[0], round(t + x[1], 3), round(t + x[2], 3)] for x in words]})
    t += dur + GAP
tl = {"fps": 30, "dur": round(t - GAP + TAIL, 3), "segs": out}
open("render/timeline.js", "w", encoding="utf-8").write("window.TL=" + json.dumps(tl, ensure_ascii=False) + ";")
json.dump(tl, open("timeline.json", "w", encoding="utf-8"), ensure_ascii=False, indent=1)
print(tl["dur"], [(s["id"], s["start"], s["end"]) for s in out])
