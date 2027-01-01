#!/usr/bin/env python3
"""comp.py FRAMES BEAT.json MIX.wav OUT.mp4 [scale 1] [from s] [to s]
Puts the clear scene frames together: fourteen different transitions with real motion blur, a dot background that plays the music
(24 loudness bands light up as an equaliser, every kick sends a ring through it), camera shake on the hits, captions, sound."""
import os, sys, json, math, subprocess, numpy as np, cv2; from multiprocessing import Pool; from PIL import Image
cv2.setNumThreads(1); H_ = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ["KIT"] + "/scripts"); import captions as cap
F, BJ, MIX, OUT = sys.argv[1:5]; Z = float(sys.argv[5]) if len(sys.argv) > 5 else 1.; T0 = float(sys.argv[6]) if len(sys.argv) > 6 else 0; T1 = float(sys.argv[7]) if len(sys.argv) > 7 else 26.7
W, H, FPS, N = int(1080 * Z), int(1920 * Z), 60, 1602; wd = json.load(open(H_ + "/words.json")); P = cap.load(H_ + "/words.json", H_ + "/pages.txt"); BT = json.load(open(BJ)); BANDS = np.array(BT["bands"]); KICK = np.array(BT["kicks"])
w = lambda s, n=1: [q["start"] for q in wd if "".join(c for c in q["text"].lower() if c.isalnum()) == s][n - 1]
NM = "bills desk dive till logo down shop ptr asks sys local gpt extra phone".split()
C = [0] + [round((c - .05) * 60) / 60 for c in (w("you"), w("openai"), w("it", 2), w("its"), w("say"), w("ask"), w("it", 4), w("before"), w("windows"), w("run"), w("or", 2), w("one", 2), w("comment"))] + [27]; CUT = dict(zip(NM, C)); hitT = w("free")
ACC = dict(bills="e5342b", desk="2f7bff", dive="ff9f1c", till="ff9f1c", logo="2f9bff", down="2f7bff", shop="ffd400", ptr="2f7bff", asks="5b7cff", sys="ffc928", local="2f9bff", gpt="2fd08a", extra="ffd400", phone="2f7bff"); rgb = lambda h: np.array([int(h[i:i + 2], 16) for i in (0, 2, 4)], float)
cl = lambda x: max(0., min(1., x)); inn = lambda x, p=3: cl(x) ** p; out = lambda x, p=4: 1 - (1 - cl(x)) ** p; back = lambda x, k=1.5: 1 + (k + 1) * (cl(x) - 1) ** 3 + k * (cl(x) - 1) ** 2; io = lambda x: cl(x) ** 2 * (3 - 2 * cl(x))
# ------------------------------------------------------------------ geometry in 1080 x 1920
def M(cx=540, cy=960, s=1., r=0., dx=0., dy=0.): a = math.radians(r); c, n = s * math.cos(a), s * math.sin(a); return np.array([[c, -n, cx - c * cx + n * cy + dx], [n, c, cy - n * cx - c * cy + dy], [0, 0, 1.]])
def flip(a, d=2600):                                                      # turn the whole picture like a card
    a = math.radians(a); c, n = math.cos(a), math.sin(a); h = np.array([[c, 0, 0], [0, 1, 0], [n / d, 0, 1.]]); t = np.array([[1, 0, 540], [0, 1, 960], [0, 0, 1.]]); return t @ h @ np.linalg.inv(t)
def src(i, live={}):
    i = max(0, min(N - 1, i)); k = i
    if k not in live:
        if len(live) > 6: live.pop(next(iter(live)))
        st = int(os.environ.get("STEP", "1")); j = i // st * st; s = scene(i / FPS)
        while j / FPS < CUT[s] - 1e-6: j += st
        a = cv2.cvtColor(cv2.imread("%s/%04d.png" % (F, j), cv2.IMREAD_UNCHANGED), cv2.COLOR_BGRA2RGBA).astype(np.float32); a[..., :3] *= a[..., 3:] / 255; live[k] = a
    return live[k]
def scene(t): return [n for n in NM if CUT[n] <= t + 1e-6][-1]
def warp(im, m): k = im.shape[1] / 1080; A = np.diag([Z, Z, 1]) @ m @ np.diag([1 / k, 1 / k, 1]); return cv2.warpPerspective(im, A, (W, H), flags=cv2.INTER_AREA if abs(A[0, 0]) < .5 else cv2.INTER_CUBIC if Z == 1 and abs(A[0, 0]) > 1.02 else cv2.INTER_LINEAR)
def poly(pts, col, m=None):
    p = np.array(pts, float); p = (m @ np.c_[p, np.ones(len(p))].T).T if m is not None else np.c_[p, np.ones(len(p))]; im = np.zeros((H, W, 4), np.float32); cv2.fillPoly(im, [np.round(np.clip(p[:, :2] / p[:, 2:] * Z, -9000, 9000) * 16).astype(np.int32)], (*map(float, col), 255.), cv2.LINE_AA, 4); return im
# ------------------------------------------------------------------ transitions: layers(t, frame) -> [(picture, matrix, mask or None)]
HOLE, ICON, BAR, LAP, PTR, CLICK, APPLE = (662, 886), (540, 862, 540), (121, 638, 86), (521, 1235), (440, 950), (868, 1380), (319.8, 1034.45)
def d(t, n): return t - CUT[n]
def hole(im, _c={}):                                                       # the picture with the inside of the 0 cut out
    k = im.shape[1] / 1080; x, y = int(HOLE[0] * k), int(HOLE[1] * k); g = (im[..., 2] < 150).astype(np.uint8); _, lab = cv2.connectedComponents(g, connectivity=4)    # the white ring of the 0 is the border
    q = (lab == lab[y, x]).astype(np.uint8) * 255; assert 0 < lab[y, x] and q.mean() < 12, q.mean(); q = cv2.GaussianBlur(cv2.dilate(q, np.ones((3, 3))), (0, 0), .8).astype(np.float32) / 255; return im * (1 - q[..., None])
def part(im, y0, y1): k = im.shape[1] / 1080; o = np.zeros_like(im); a, b = int(y0 * k), int(y1 * k); o[a:b] = im[a:b]; return o
def pick(t, f):
    """which pictures, before motion: fixed for one output frame"""
    s = scene(f / FPS); L = [(s, src(f))]; fz = lambda n, k=0: src(int(round(CUT[n] * FPS)) + k)
    for n, lead in (("dive", .36), ("logo", .40), ("sys", .12), ("local", .30), ("extra", .22)):
        if -lead <= d(t, n) < 0: L.append((n, fz(n)))
    if s == "logo" and d(t, "down") > -.30: im = L[0][1]; L = [("icon", part(im, 0, 1150)), ("name", part(im, 1150, 1920))]
    if s == "till" and d(t, "logo") > -.40: L[0] = ("tag", hole(L[0][1]))
    for n, tail in (("sys", .24), ("extra", .24), ("down", .05)):
        if 0 <= d(t, n) < tail: L.append(("old:" + n, fz(n, -1)))
    return L
def place(name, t):
    """matrix of a picture at the exact time t, and a clip (kind, ...)"""
    s = name; nx = NM[NM.index(s) + 1] if s in NM and s != "phone" else None; m = np.eye(3); clip = None; x = d(t, nx) if nx else -9; y = d(t, s) if s in NM else 9
    # --- leaving
    if s == "bills" and x > -.2: e = inn(x / .2 + 1); m = M(540, 960, 1, -16 * e, -1500 * e, 260 * e)
    if s == "desk" and x > -.36: e = io((x + .36) / .30); k = (1 - .655 * e) * (1 - .97 * inn((x + .09) / .09, 2)); m = M(540, 1040, k, 5 * e, (LAP[0] - 540) * e, (LAP[1] - 1040) * e)
    if s == "dive" and x > -.2: e = inn(x / .2 + 1); m = M(540, 960, 1 + .25 * e, -7 * e, 0, -1900 * e)
    if s == "down" and x > -.2: e = inn(x / .2 + 1); m = M(540, 960, 1, 0, -1500 * e)
    if s == "ptr" and x > -.22: e = inn(x / .22 + 1); m = M(540, 1000, 1 + 2.2 * e, 130 * e)
    if s == "local" and x > -.16: m = flip(90 * inn(x / .16 + 1, 2))
    if s == "extra" and x > -.2: e = inn(x / .2 + 1); m = M(540, 960, 1 - .3 * e, 20 * e, 1500 * e, -200 * e)
    if s == "tag": e = cl((d(t, "logo") + .36) / .38); k = math.exp(3.75 * e ** 2.2); q = io(e * 1.4); m = M(*HOLE, k, -8 * e, (540 - HOLE[0]) * q, (880 - HOLE[1]) * q)
    if s == "icon": e = io((d(t, "down") + .27) / .27); k = 1 + (BAR[2] / ICON[2] - 1) * e; m = M(ICON[0], ICON[1], k, -360 * e, (BAR[0] - ICON[0]) * e, (BAR[1] - ICON[1]) * e - 260 * math.sin(math.pi * e) * .5)
    if s == "name": m = M(540, 1300, 1, 0, 0, 1000 * inn((d(t, "down") + .30) / .22))
    if s == "sys" and x > -.30: e = cl((x + .30) / .30); k = math.exp(4.1 * e ** 2); q = io(e * 1.3); m = M(*APPLE, k, 0, (540 - APPLE[0]) * q, (900 - APPLE[1]) * q)
    # --- arriving
    if s == "desk" and y < .4: e = 1 - back(y / .4, 1.2); m = M(540, 960, 1, 14 * e, 1250 * e, 200 * e)
    if s == "dive" and y < .5: e = 1 - out((y + .36) / .52, 3); m = M(540, 960, 1, 0, 0, -1700 * e)
    if s == "till" and y < .32: e = (1 - cl(y / .15)) ** 1.6; m = M(540, 1500, 1, 0, 0, 1700 * e)
    if s == "logo" and y < .45: e = back((y + .30) / .62, 1.4); m = M(540, 880, .30 + .70 * e, -40 * (1 - e))
    if s == "down" and y < .26: clip = ("wipe", 190 + 1000 * out(y / .26, 3))
    if s == "shop" and y < .4: e = 1 - back(y / .4, 1.1); m = M(540, 960, 1, 0, 1500 * e)
    if s == "ptr" and y < .4: m = M(*PTR, 1 + 15 * (1 - out(y / .4, 5)), 40 * (1 - out(y / .4, 3)))
    if s == "asks" and y < .36: e = 1 - out(y / .36); m = M(540, 1000, 1 - .75 * e, -120 * e)
    if s == "sys" and y < .24: clip = ("iris", 1500 * inn((y + .12) / .36, 1.6)); m = M(540, 960, 1.12 - .12 * out((y + .12) / .4))
    if s == "local" and y < .4: e = back((y + .30) / .62, 1.1); m = M(540, 1000, .12 + .88 * e)
    if s == "gpt" and y < .36: m = flip(-90 * (1 - back(y / .36, 1.3)))
    if s == "extra" and y < .24: clip = ("band", -700 + 2500 * io((y + .22) / .46))
    if s == "phone" and y < .44: e = 1 - back(y / .44, 1.2); m = M(540, 1200, 1, 24 * e, -1250 * e, 300 * e)
    return m, clip
HAZ = None
def draw(name, im, t):
    if name.startswith("old:"):
        n = name[4:]
        if n == "down" or d(t, n) >= .235: return None                     # never longer than its mask
        m, c = np.eye(3), None
    elif name == "local" and d(t, name) < -.08: return None                # hidden until the logo fills the screen
    else: m, c = place(name, t)
    return m, c
def over(dst, s): a = s[..., 3:] / 255; dst *= 1 - a; dst += s[..., :3]; return dst
yy, xx = np.mgrid[0:H, 0:W].astype(np.float32) / Z
def clipmask(c):
    if c[0] == "wipe": return np.clip(np.minimum(c[1] - xx, 66 - np.hypot(np.maximum(0, xx - c[1] + 66), yy - 640)) + 9999 * (xx < c[1] - 66), 0, 1)
    if c[0] == "iris": return np.clip(c[1] - np.hypot(xx - CLICK[0], yy - CLICK[1]), 0, 1)
    if c[0] == "band": return np.clip(c[1] - (xx + .35 * (yy - 960)) - 150, 0, 1)
def extras(t):                                                             # solid shapes that carry a transition
    o = []; x = d(t, "sys")
    if -.12 < x < .24: r = 1500 * inn((x + .12) / .36, 1.6); q = np.hypot(xx - CLICK[0], yy - CLICK[1]); o.append((np.clip(17 - abs(q - r), 0, 1) * 255, (255, 255, 255))); o.append((np.clip(6 - abs(q - r + 52), 0, 1) * 255, rgb("2f7bff")))
    x = d(t, "extra")
    if -.22 < x < .24: u = xx + .35 * (yy - 960) - (-700 + 2500 * io((x + .22) / .46)); b = np.clip(150 - abs(u), 0, 1); v = ((xx * .6 + yy * .8) % 150); k = np.clip(np.minimum(v, 75 - v) + .5, 0, 1); o += [(b * 255, rgb("ffd21f")), (b * k * 255, rgb("141414"))]
    return o
ARW = [(-5, 12), (-5, -88), (15.5, -68), (27, -94.5), (51.5, -83), (39, -57.5), (70, -57.5)]
# ------------------------------------------------------------------ background: dots that play the music
GX = np.arange(-1, 21) * 54 + 27; GY = np.arange(-1, 37) * 54 + 15
def bgcol(t):
    i = NM.index(scene(t)); a = rgb(ACC[NM[i]]); q = io((t - C[i]) / .25); p = rgb('2fd08a' if NM[i] == 'logo' else ACC[NM[max(0, i - 1)]]); a = p + (a - p) * q
    return a + (rgb("2fd08a") - a) * io((t - hitT) / .1) if NM[i] == "till" else a
def travel(t):                                                             # the field drifts and is swept along by the transitions
    x = 10 * t; y = -14 * t
    for n, a, b in (("desk", -1, 0), ("dive", 0, 1.3), ("till", 0, -1.6), ("shop", -1.2, 0), ("phone", 1.2, .2)): q = io((d(t, n) + .2) / .5); x += a * 620 * q; y += b * 620 * q
    return x, y
def back_(t):
    im = np.full((H, W, 3), 13., np.float32); im[..., 2] += 2; ox, oy = travel(t); ox %= 54; oy %= 54; i = min(len(BANDS) - 1, int(t * 60)); lo = max(0, i - 7); lv = max(0, 1); b = np.max([BANDS[max(0, i - j)] * (1 - j * .11) for j in range(8)], 0); col = bgcol(t)
    k = KICK[KICK <= t]; age = t - k[-1] if len(k) else 9; u8 = im.astype(np.uint8).copy()
    for ix in range(22):
        x = (ix - 1) * 54 + 27 + ox; u = abs(x - 540) / 560; v = b[int(min(23, u * 23))] * 9.5
        for iy in range(37):
            y = (iy - 1) * 54 + 27 + oy; r = math.hypot(x - 540, (y - 960) * .8); ring = math.exp(-((r - age * 2300) / 150) ** 2) * math.exp(-age * 3.2); g = 30 + 52 * ring; rad = 2.6 + 3.6 * ring; cc = np.array([g, g, g + 4])
            row = (1860 - y) / 54; on = cl(v - row + .5) if row > -.6 else 0
            if on > 0: cc = cc + (col * (.34 + .30 * cl(row / 8)) - cc) * on; rad += 9.5 * on
            p = (int(round(x * Z * 16)), int(round(y * Z * 16)))
            if on > .3: cv2.circle(u8, p, int(rad * Z * 16), cc.tolist(), -1, cv2.LINE_AA, 4)
            else: cv2.circle(u8, p, int(rad * Z * 16), cc.tolist(), -1, cv2.LINE_AA, 4)
    return u8.astype(np.float32)
# ------------------------------------------------------------------ shake, beat zoom, colour split on the hits
HITS = [(.2, 16), (w("hundred") + .0, 12), (w("month") - .0, 14), (CUT["till"] + .15, 20), (hitT, 34), (CUT["sys"] + .1, 10), (w("mac") + .02, 16), (w("linux") + .02, 20), (CUT["extra"] + .05, 12), (w("cost"), 8), (w("buys"), 8), (w("deletes"), 10)]
def shake(t):
    x = y = r = 0
    for a, g in HITS:
        q = t - a
        if 0 <= q < .5: e = g * math.exp(-q * 11); x += e * math.sin(q * 88 + a); y += e * math.cos(q * 73 + 2 * a); r += e * .035 * math.sin(q * 61)
    k = KICK[KICK <= t]; z = 1 + .011 * math.exp(-(t - k[-1]) * 10) if len(k) else 1; return M(540, 960, z, r, x, y)
def moving(t): return any(-.42 < d(t, n) < .5 for n in NM[1:])
def frame(f):
    t = f / FPS; bg = back_(t); L = pick(t, f); n = 1
    corners = np.array([[200, 500, 1], [880, 500, 1], [200, 1500, 1], [880, 1500, 1.]]).T; h = .5 / FPS
    if moving(t):
        g = 0
        for nm, im in L:
            q = [draw(nm, im, u) for u in (t - h, t + h)]
            if None in q: continue
            a, b = (m @ corners for m, _ in q); a, b = a[:2] / a[2], b[:2] / b[2]; vis = (abs(a[1] - 960) < 2200).any(); g = max(g, np.hypot(*(a - b)).max() if vis else 0)
        ex = any(-.13 < d(t, k) < .25 for k in ("sys", "extra")); n = int(np.clip(g * Z / 8, 1, 48)) if g > 2 else 1; n = max(n, 16 if ex else 1, 16 if -.22 < d(t, "ptr") < .4 else 1, 32 if -.16 < d(t, "logo") < .05 or -.16 < d(t, "local") < .02 else 1)
    acc = np.zeros((H, W, 3), np.float32)
    for j in range(n):
        u = t + ((j + .5) / n - .5) * 2 * h if n > 1 else t; fr = bg.copy(); S = shake(u); Q = []
        for nm, im in L:
            q = draw(nm, im, u)
            if q is None: continue
            Q.append((nm, im, *q))
        order = sorted(Q, key=lambda q: 0 if q[0].startswith("old:") or (q[0] == "logo" and any(z[0] == "tag" for z in Q)) or (q[0] == "local" and any(z[0] == "sys" for z in Q)) else 2 if (q[0] in ("sys", "extra") and q[3]) else 1)
        if any(z[0] == "dive" for z in Q) and any(z[0] == "desk" for z in Q): order.sort(key=lambda q: q[0] == "desk")
        for nm, im, m, c in order:
            a = warp(im, S @ m)
            if nm in ("sys",) and d(u, "local") > -.30: e = cl((d(u, "local") + .10) / .10); a *= 1 if e < .5 else 1
            if c: a = a * clipmask(c)[..., None]
            if c and c[0] in ("iris", "band"): fr = fr * (1 - clipmask(c)[..., None]) + bg * clipmask(c)[..., None]    # the new scene brings its own floor
            over(fr, a)
        for a, col in extras(u): a = a[..., None] / 255; fr = fr * (1 - a) + np.array(col, np.float32) * a
        x = d(u, "ptr")
        if -.20 < x < 0: e = inn((x + .20) / .20, 2.2); over(fr, poly(ARW, rgb("2f7bff"), M(0, 0, .5 + 75 * e, 40 * (1 - e), *(PTR[0] - 20 * 75 * e, PTR[1] + 45 * 75 * e))))
        acc += fr
    o = acc / n
    q = min([t - a for a, g in HITS if g >= 16 and t >= a] + [9])
    if q < .1: k = int(round(7 * Z * (1 - q / .1))); o[..., 0] = np.roll(o[..., 0], k, 1); o[..., 2] = np.roll(o[..., 2], -k, 1)
    im = Image.fromarray(np.clip(o + .5, 0, 255).astype(np.uint8))
    if Z == 1: return cap.draw(im, P, t).convert("RGB").tobytes()
    return cap.draw(im.resize((1080, 1920), Image.BILINEAR), P, t).convert("RGB").resize((W, H), Image.LANCZOS).tobytes()
if __name__ == "__main__":
    R = range(int(round(T0 * FPS)), min(N, int(round(T1 * FPS))))
    if OUT.endswith(".png"):                                                # a sheet of single frames: times in FR
        S = [Image.frombytes("RGB", (W, H), b) for b in Pool(4).map(frame, [round(float(x) * 60) for x in os.environ["FR"].split()])]; n = int(os.environ.get("COLS", "10")); A = Image.new("RGB", (n * W, -(-len(S) // n) * H)); [A.paste(s, (i % n * W, i // n * H)) for i, s in enumerate(S)]; A.save(OUT); sys.exit()
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", "60", "-i", "-", "-ss", str(T0), "-i", MIX, "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-maxrate", "24M", "-bufsize", "32M", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-c:a", "aac", "-b:a", "320k", "-t", str(len(R) / FPS), "-movflags", "+faststart", OUT], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(frame, R, chunksize=3): ff.stdin.write(b)
    ff.stdin.close(); sys.exit(ff.wait())
