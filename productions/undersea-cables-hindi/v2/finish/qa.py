#!/usr/bin/env python3
"""python finish/qa.py [file.mp4] : technical check of the final film + finish/qa_sheet.jpg. Exit code 1 when a hard check fails."""
import sys, os, json, re, subprocess, numpy as np, cv2
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import finish as F
f = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else F.ROOT + "/undersea-cables-v2.mp4"; bad = []
def ck(n, ok, v, hard=True):
    print(("ok   " if ok else "FAIL " if hard else "note ") + f"{n}: {v}"); bad.append(n) if hard and not ok else None
J = json.loads(subprocess.run(["ffprobe", "-v", "error", "-count_packets", "-show_streams", "-show_format", "-of", "json", f], capture_output=True, check=True).stdout); v = next(s for s in J["streams"] if s["codec_type"] == "video"); a = next((s for s in J["streams"] if s["codec_type"] == "audio"), None)
pl, NF = F.plan(); part = "--part" in sys.argv; d = float(J["format"]["duration"]); n = int(v["nb_read_packets"])
ck("resolution", (v["width"], v["height"]) == (1080, 1920), f"{v['width']}x{v['height']}"); ck("fps", v["r_frame_rate"] == "60/1" and v["avg_frame_rate"] == "60/1", v["r_frame_rate"] + " avg " + v["avg_frame_rate"])
ck("frames", part or n == NF, f"{n} (want {NF})"); ck("duration", part or abs(d - 56.47) < .03, f"{d:.3f} s")
ck("codec", v["codec_name"] == "h264" and v["profile"] == "High" and v["pix_fmt"] == "yuv420p", f"{v['codec_name']} {v['profile']} {v['pix_fmt']} level {v['level']}"); ck("colour tags", all(v.get(k) == "bt709" for k in ("color_space", "color_transfer", "color_primaries")), f"{v.get('color_space')}/{v.get('color_transfer')}/{v.get('color_primaries')} {v.get('color_range')}")
ck("size", True, f"{os.path.getsize(f) / 1e6:.1f} MB, video {int(v['bit_rate']) / 1e6:.1f} Mb/s"); h = open(f, "rb").read(200000); ck("faststart", b"moov" in h, "moov in front" if b"moov" in h else "moov at end")
ck("audio stream", bool(a) and a["codec_name"] == "aac" and a["sample_rate"] == "48000" and a["channels"] == 2, a and f"{a['codec_name']} {a['sample_rate']} {a['channels']}ch {int(a['bit_rate']) // 1000} kb/s")
if a:
    r = subprocess.run(["ffmpeg", "-hide_banner", "-nostats", "-i", f, "-map", "0:a", "-af", "ebur128=peak=true", "-f", "null", "-"], capture_output=True).stderr.decode(); r = r[r.rindex("Summary"):]; g = lambda k: float(re.search(k + r":\s+(-?[\d.]+)", r).group(1))
    ck("loudness", part or abs(g("I") + 14) <= .7, f"{g('I')} LUFS, range {g('LRA')} LU"); ck("true peak", g("Peak") < -1, f"{g('Peak')} dBTP"); ck("a/v length", part or abs(float(a["duration"]) - float(v["duration"])) < .05, f"audio {float(a['duration']):.3f} video {float(v['duration']):.3f}")
# picture: small grey copies for the frame statistics, bigger colour ones for the sheet
w, h = 216, 384; p = subprocess.Popen(["ffmpeg", "-v", "error", "-i", f, "-vf", f"scale={w}:{h}:flags=area", "-f", "rawvideo", "-pix_fmt", "bgr24", "-"], stdout=subprocess.PIPE); prev = None; D, Y, Lo, Hi = [0.], [], [], []
name = lambda j: next((k for k, q in pl.items() if q["o"][0] <= j < q["o"][1]), "?"); sheet = {}; want = {q["o"][0] + int((q["o"][1] - q["o"][0]) * x): k for k, q in pl.items() for x in (.03, .35, .65, .97)}; j = 0
if part: want = {int(n * i / 20): "part" for i in range(20)}
while True:
    b = p.stdout.read(w * h * 3)
    if len(b) < w * h * 3: break
    im = np.frombuffer(b, np.uint8).reshape(h, w, 3); g = im.mean(2).astype(np.float32); Y.append(g.mean()); Lo.append((g < 3).mean()); Hi.append((g > 252).mean())
    if prev is not None: D.append(float(np.abs(g - prev).mean()))
    prev = g
    if j in want: sheet[j] = cv2.putText(im.copy(), f"{want[j]} {j / 60:.2f}s", (5, 14), 0, .4, (0, 230, 255), 1, cv2.LINE_AA)
    j += 1
D, Y = np.array(D), np.array(Y); runs = lambda m: [(s, e) for s, e in zip(np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0]) == 1), np.flatnonzero(np.diff(np.r_[0, m.astype(int), 0]) == -1))]; tm = lambda L: ", ".join(f"{s / 60:.2f}-{e / 60:.2f}s ({name(s)})" for s, e in L[:8]) or "none"
ck("decoded frames", j == n, j); ck("black frames", not (Y < 3).any(), tm(runs(Y < 3))); dup = D < .02; dup[0] = False; fr = [q for q in runs(dup) if q[1] - q[0] >= 6]; ck("frozen (6+ equal frames)", not fr, tm(fr)); ck("single duplicates", dup.sum() == 0, f"{int(dup.sum())} at {tm(runs(dup))}", False)
cuts = {q["o"][0] for q in pl.values()}; med = np.array([np.median(D[max(0, i - 12):i + 13]) for i in range(len(D))]); sp = [i for i in range(1, len(D)) if D[i] > max(6 * med[i], 4) and not part and all(abs(i - c) > 1 for c in cuts)]; ck("jumps outside the cuts", not sp, ", ".join(f"{i / 60:.2f}s ({name(i)})" for i in sp[:10]) or "none", False)
if not part and j == NF:
    miss = [name(c) for c in cuts if c and D[c] < 2]; ck("cuts on the planned frame", not miss, miss or "all", False); q = D[2:]; ev, od = q[::2].mean(), q[1::2].mean(); ck("60 fps cadence", .5 < ev / max(od, 1e-6) < 2, f"mean change even/odd frames {ev:.2f}/{od:.2f}", False)
ck("clipped white", max(Hi) < .35, f"max {100 * max(Hi):.0f}% at {np.argmax(Hi) / 60:.2f}s", False); ck("near black area", True, f"max {100 * max(Lo):.0f}% at {np.argmax(Lo) / 60:.2f}s ({name(int(np.argmax(Lo)))})", False)
L = [sheet[k] for k in sorted(sheet)]; c = 10; L += [np.zeros((h, w, 3), np.uint8)] * (-len(L) % c); o = f"{HERE}/qa_sheet.jpg"; cv2.imwrite(o, np.vstack([np.hstack(L[i:i + c]) for i in range(0, len(L), c)]), [cv2.IMWRITE_JPEG_QUALITY, 90]); print("sheet:", o); print("RESULT:", "FAILED " + ", ".join(bad) if bad else "all hard checks passed"); sys.exit(bool(bad))
