"""python finish/fx.py [--stills j,j] : graded.mkv -> fx.mkv. Shutter blur along the real motion, camera hits, whip and zoom cuts, tape tears, scan lines.
Everything is a function of time, timed by the words in timeline.json."""
import os, sys, json, math, subprocess, time
os.environ.setdefault("OMP_NUM_THREADS", "1"); import numpy as np, cv2; cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); import finish as F
W, H, f32 = 1080, 1920, np.float32; TL = json.load(open(HERE + "/../timeline.json")); SEG = {s["id"]: s for s in TL["segs"]}; w = lambda s, x, n=0: [q[1] for q in SEG[f"s{s}"]["words"] if q[0].startswith(x)][n]
PL, NF = F.plan(); cut = {n: p["o"][0] / 60 for n, p in PL.items()}; order = list(PL); E = NF / 60; TO = w(9, "तो?")
# (time, strength, decay, zoom kick)
HIT = [(w(1, "कोई") - .02 + .28, 15, 9, .035), (w(1, "देख"), 9, 10, .02), (w(1, "देख") + .36, 12, 10, .03), (cut["case"] + .70, 22, 9, .03), (w(3, "साया") - .25, 11, 10, .03), (w(3, "साया") + .18, 15, 9, .04), (w(4, "कोई") + .32, 15, 8, .02), (w(6, "नहीं") - .0, 17, 7, .045), (w(6, "आवाज़") - .06, 13, 8, .03), (cut["wave"] + .30, 8, 9, .0), (w(7, "बदली") + .1, 6, 9, .0), (w(8, "stress") + .22, 10, 8, .03), (w(9, "बंद") + .36, 9, 10, .02), (w(9, "बंद") + .52, 11, 10, .03), (TO - .02, 34, 3.6, .09)]
TEAR = [(w(1, "कोई") - .12, .22), (w(1, "देख") - .06, .09), (w(1, "देख") + .30, .09), (cut["end"] + .01, .20), (w(9, "बंद") + .30, .09), (w(9, "बंद") + .46, .09), (TO - .03, .16), (TO + .55, .07), (TO + 1.1, .09)]
FLASH = [(cut["case"] + .70, .35, (.6, .85, 1.)), (w(6, "नहीं"), .8, (1., .85, .65)), (w(6, "आवाज़") - .06, .30, (1., .9, .7)), (TO - .02, .55, (1., .95, .9))]
WHIP = {"case": ("y", 1), "shape": ("z", 1), "empty": ("x", 1), "blade": ("x", -1), "parts": ("z", 1), "wave": ("z", -1), "test": ("x", 1)}
G = np.stack(np.meshgrid(np.arange(W, dtype=f32), np.arange(H, dtype=f32)), -1); dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_FAST); R2 = ((G[..., 0] / W - .5) ** 2 * 1.1 + (G[..., 1] / H - .5) ** 2)
SCAN = (1 + .035 * np.sin(np.arange(H) * 2 * math.pi / 4)).astype(f32)[:, None, None]
small = lambda im: cv2.resize(cv2.cvtColor(im, cv2.COLOR_BGR2GRAY), (270, 480), interpolation=cv2.INTER_AREA)
h_ = lambda a, b: (math.sin(a * 91.7 + b * 47.3) * 43758.5453) % 1
def box(im, L, ax):
    L = int(L) | 1; k = (L, 1) if ax == "x" else (1, L); return im if L < 3 else cv2.blur(cv2.blur(im, k, borderType=cv2.BORDER_REFLECT), k, borderType=cv2.BORDER_REFLECT)
def zoomblur(im, a, n=9):
    o = np.zeros_like(im)
    for i in range(n): z = 1 + a * i / (n - 1); o += cv2.warpAffine(im, np.array([[z, 0, W / 2 * (1 - z)], [0, z, H * .45 * (1 - z)]], f32), (W, H), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return o / n
def shutter(im, fl, sh=.60):
    v = cv2.GaussianBlur(fl, (0, 0), 2.5); m = np.hypot(v[..., 0], v[..., 1]); p = float(np.percentile(m, 98.5)) * 4
    if p * sh < 1.2: return im
    v = v * np.minimum(1, 22 / np.maximum(m, 1e-3))[..., None]; v = cv2.resize(v, (W, H), interpolation=cv2.INTER_LINEAR) * 4 * sh; n = int(min(13, max(3, math.ceil(p * sh / 3)))) | 1; o = np.zeros_like(im)
    for i in range(n): q = G + v * (i / (n - 1) - .5); o += cv2.remap(im, q[..., 0], q[..., 1], cv2.INTER_LINEAR, borderMode=cv2.BORDER_REFLECT)
    return o / n
def effect(im, fl, j, shot):
    t = j / 60; a, b = PL[shot]["o"][0] / 60, PL[shot]["o"][1] / 60; out = shutter(im, fl) if fl is not None else im.copy()
    # seams: the outgoing shot leaves on the move the next one arrives with
    nx = order[order.index(shot) + 1] if shot != "end" else None
    for kind, k in ((WHIP.get(nx), max(0, 1 - (b - t) / .12) if nx else 0), (WHIP.get(shot), -max(0, 1 - (t - a) / .17))):
        if not kind or not k: continue
        ax, d = kind; e = abs(k) ** 1.8
        if ax == "z": out = zoomblur(out, (.55 if d * k > 0 else .35) * e)
        else: s = d * (-1 if k > 0 else 1) * e * 260; M = np.array([[1, 0, s if ax == "x" else 0], [0, 1, s if ax == "y" else 0]], f32); out = box(cv2.warpAffine(out, M, (W, H), borderMode=cv2.BORDER_REFLECT), 250 * e, ax)
    # camera hits
    dx = dy = r = 0.; z = 1.
    for T, A, D, Z in HIT:
        u = t - T
        if 0 <= u < 1.6 and a <= T < b: q = A * math.exp(-D * u); dx += q * math.sin(u * 83 + T); dy += q * math.sin(u * 71 + 2 * T + 1); r += q * .035 * math.sin(u * 59 + T); z += Z * math.exp(-D * .6 * u) + q * .0022
    if z > 1.0005 or abs(dx) + abs(dy) > .3: M = cv2.getRotationMatrix2D((W / 2, H * .45), r, z); M[:, 2] += (dx, dy); out = cv2.warpAffine(out, M, (W, H), flags=cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    k = max([math.exp(-14 * (t - T)) * A / 20 for T, A, _, _ in HIT if 0 <= t - T < .25 and a <= T < b] + [0.])
    if k > .12: out = zoomblur(out, .05 * k, 5)
    # security tape
    cam = shot in ("hook", "end")
    for T, L in TEAR:
        if T <= t < T + L and a <= t < b:
            s = j // 2; q = out.copy()
            for i in range(7): y = int(h_(s, i) * H); hh = int(20 + h_(s, i + 9) * 190); q[y:y + hh] = np.roll(out[y:y + hh], int((h_(s, i + 19) - .5) * 300), 1)
            c = int(8 + 22 * h_(s, 3)); q[..., 2] = np.roll(q[..., 2], c, 1); q[..., 0] = np.roll(q[..., 0], -c, 1); out = q * (1.12 if s % 3 else .7)
    if cam: bar = np.exp(-(((np.arange(H) / H - (t * .23) % 1.3) / .05) ** 2)).astype(f32)[:, None, None]; out = out * SCAN * (1 + .10 * bar) + .008 * bar
    # fear closes in, in time with the heart
    if shot == "shape": p = (t - a) * 1.25 % 1; q = .35 + .5 * math.exp(-7 * p) + .3 * math.exp(-9 * abs(p - .24)); out = out * (1 - np.clip(R2 * 1.5 * q * min(1, (t - a) / 2), 0, .75))[..., None]
    for T, A, C in FLASH:
        if 0 <= t - T < .5 and a <= t < b: out = out + (A * math.exp(-13 * (t - T)) * (.35 + .65 * out.max(2, keepdims=True))) * np.array(C, f32)
    return np.clip(out, 0, 1).astype(f32)
def frames(a, b):
    p = subprocess.Popen(["ffmpeg", "-v", "error", "-ss", f"{max(0, a - .5) / 60:.6f}", "-i", HERE + "/graded.mkv", "-frames:v", str(b - a), "-vf", "scale=in_color_matrix=bt709:in_range=tv:flags=accurate_rnd+full_chroma_int", "-f", "rawvideo", "-pix_fmt", "bgr48le", "-"], stdout=subprocess.PIPE)
    for _ in range(b - a):
        d = p.stdout.read(W * H * 6)
        if len(d) < W * H * 6: break
        yield np.frombuffer(d, np.uint16).reshape(H, W, 3).astype(f32) / 65535
    p.stdout.close(); p.wait()
def job(q):
    shot, a, b, out = q; o1 = PL[shot]["o"][1]; end = min(b + 1, o1); enc = F.encoder(out + ".part"); prev = None; n = 0
    def emit(im, fl, j):
        x = effect(im, fl, j, shot); enc.stdin.write((x[..., ::-1] * 65535 + .5).astype(np.uint16).tobytes())
    fl = None
    for j, im in zip(range(a, end), frames(a, end)):
        g = small((im * 255).astype(np.uint8)); g = cv2.convertScaleAbs(g, alpha=1.6, beta=6)
        if prev is not None: fl = dis.calc(prev[1], g, None); emit(prev[0], fl, j - 1); n += 1
        prev = (im, g)
    if end == b: emit(prev[0], fl, b - 1); n += 1
    enc.stdin.close(); enc.wait(); assert n == b - a, (shot, a, n, b - a); os.replace(out + ".part", out); return n
if __name__ == "__main__":
    from multiprocessing import Pool
    if "--stills" in sys.argv:
        os.makedirs(HERE + "/stills", exist_ok=True)
        for j in map(int, sys.argv[sys.argv.index("--stills") + 1].split(",")): s = next(n for n, p in PL.items() if p["o"][0] <= j < p["o"][1]); L = list(frames(j, j + 2)); g = [cv2.convertScaleAbs(small((x * 255).astype(np.uint8)), alpha=1.6, beta=6) for x in L]; cv2.imwrite(f"{HERE}/stills/fx_{j:05d}.jpg", effect(L[0], dis.calc(g[0], g[1], None), j, s) * 255)
        sys.exit()
    os.makedirs(HERE + "/cache", exist_ok=True); J = []
    for n, p in PL.items():
        a, b = p["o"]; k = max(1, round((b - a) / 90)); J += [(n, a + (b - a) * i // k, a + (b - a) * (i + 1) // k, f"{HERE}/cache/fx_{n}_{i:02d}.mkv") for i in range(k)]
    t = time.time()
    with Pool(4) as P: d = sum(P.imap_unordered(job, sorted(J, key=lambda q: q[1] - q[2])))
    open(HERE + "/cache/fx.txt", "w").write("".join(f"file '{q[3]}'\n" for q in J)); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", HERE + "/cache/fx.txt", "-c", "copy", HERE + "/fx.mkv"], check=True); print("fx.mkv", d, "frames", f"{time.time() - t:.0f} s")
