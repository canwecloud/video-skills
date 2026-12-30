#!/usr/bin/env python3
"""30 fps renders -> 1080x1920 60 fps graded picture.

  python finish/finish.py                      all shots that are fully rendered -> finish/cache/*.mkv -> finish/graded.mkv
  python finish/finish.py globe,layers         only these shots (no joined file unless everything is ready)
  python finish/finish.py --stills 12,700      before/after stills of 30 fps frame numbers -> finish/stills/
  python finish/finish.py --stills all         one still from the middle of every shot
  python finish/finish.py --test DIR --shot hookA [--out DIR2]   treat DIR/*.jpg as one shot (consecutive frames)
  python finish/finish.py --image a.jpg:globe,b.jpg:fibre --out DIR2     grade loose stills
Options: --frames DIR  --jobs 4  --allow-missing  --force  --no-grade
Fast moments: a file frames/h%05d.jpg (odd index = round(t*60), rendered at t = index/60) replaces that interpolated frame.
Resumable: a chunk is redone only when its frames, its grade or this file changed.
"""
import sys, os, json, math, re, glob, time, subprocess, hashlib
os.environ.setdefault("OMP_NUM_THREADS", "1"); os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import numpy as np, cv2
cv2.setNumThreads(1)
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
W, H, FO, FI = 1080, 1920, 60, 30
CHUNK = 60                      # output frames per resumable chunk
arg = lambda k, d=None: sys.argv[sys.argv.index(k) + 1] if k in sys.argv else d
f32 = np.float32

# ------------------------------------------------------------------ timing
def ranges():
    """Same shot ranges as RNG in scene.py (which cannot be imported without Blender)."""
    tl = json.load(open(f"{ROOT}/timeline.json", encoding="utf-8")); st = [s["start"] for s in tl["segs"]]
    cut = [0] + [x - .12 for x in st[1:]] + [tl["dur"]]
    m = re.search(r"hookA=\(h\[0\],h\[0\]\+([\d.]+)\)", open(f"{ROOT}/scene.py", encoding="utf-8").read()); sp = float(m.group(1)) if m else 1.62
    r = {"hookA": (0, sp), "hookB": (sp, cut[1])}
    for i, n in enumerate(["globe", "hose", "layers", "fibre", "repeater", "anchor", "repair", "end"]): r[n] = (cut[i + 1], cut[i + 2])
    return r, tl["dur"]
ce = lambda x: math.ceil(x - 1e-6)
def plan():
    """per shot: source frames [s0,s1) at 30 fps and output frames [o0,o1) at 60 fps"""
    r, dur = ranges(); ns = ce(dur * FI); no = min(round(dur * FO), 2 * ns)
    return {n: dict(t0=a, t1=b, s=(ce(a * FI), min(ce(b * FI), ns)), o=(ce(a * FO), min(ce(b * FO), no))) for n, (a, b) in r.items()}, no

# ------------------------------------------------------------------ optical flow
_grid = {}
def grid(h, w):
    if (h, w) not in _grid:
        y, x = np.mgrid[0:h, 0:w].astype(f32); _grid[h, w] = np.dstack([x, y])
    return _grid[h, w]
_dis = None
def flow(a, b):
    global _dis
    if _dis is None:
        _dis = cv2.DISOpticalFlow_create(cv2.DISOPTICAL_FLOW_PRESET_MEDIUM); _dis.setFinestScale(1); _dis.setUseSpatialPropagation(True); _dis.setVariationalRefinementIterations(5)
    return _dis.calc(a, b, None)
def warp(im, fl, k=1., interp=cv2.INTER_CUBIC):
    return cv2.remap(im, grid(*im.shape[:2]) + fl * f32(k), None, interp, borderMode=cv2.BORDER_REPLICATE)
def gray8(im):
    g = cv2.cvtColor(im, cv2.COLOR_BGR2GRAY)            # lift the dark end so that flow sees detail in black studio shots
    return (np.sqrt(np.clip(g, 0, 1)) * 255).astype(np.uint8)
def err(a, b, r=5):
    d = np.abs(a - b).max(axis=2); return cv2.blur(d, (r, r))
def consist(F, G):
    """1 where going along F and back along G returns home"""
    d = F + cv2.remap(G, grid(*F.shape[:2]) + F, None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    m = np.sqrt((d ** 2).sum(2)); tol = .7 + .06 * np.sqrt((F ** 2).sum(2)); return np.clip(2 - m / tol, 0, 1)
def inside(F, k):
    p = grid(*F.shape[:2]) + F * f32(k); h, w = F.shape[:2]
    return ((p[..., 0] > -1) & (p[..., 0] < w) & (p[..., 1] > -1) & (p[..., 1] < h)).astype(f32)

def middle(I0, I1, F, G):
    """Frame half way between I0 and I1. F: 0->1, G: 1->0."""
    gr = grid(*F.shape[:2]); rm = lambda m, v, k: cv2.remap(m, gr + v * f32(k), None, cv2.INTER_LINEAR, borderMode=cv2.BORDER_REPLICATE)
    # Two estimates of the motion through each middle pixel: a comes from I0's flow, b from I1's.
    # Pixels of I0 that F cannot bring back are about to be covered: only I0 shows them. The mirror case is for b and I1.
    C = []
    for M, vis, k in ((F, consist(F, G), -.5), (-G, consist(G, F), .5)):
        v = rm(M, M, k)
        for _ in range(3): v = .5 * v + .5 * rm(M, v, k)
        res = np.abs(rm(M, v, k) - v).max(axis=2); C.append((v, rm(vis, v, k), np.clip(res / 3, 0, 1)))
    (a, va, ra), (b, vb, rb) = C; xa0, xa1, xb0, xb1 = warp(I0, a, -.5), warp(I1, a, .5), warp(I0, b, -.5), warp(I1, b, .5)
    ea, eb = err(xa0, xa1), err(xb0, xb1); ca = ea * va + .07 * (1 - va) + .3 * ra; cb = eb * vb + .07 * (1 - vb) + .3 * rb       # cost: colour mismatch, or a fixed price for "covered"
    s = 1 / (1 + np.exp(np.clip((cv2.blur(ca, (5, 5)) - cv2.blur(cb, (5, 5))) * 90, -30, 30)))
    a1 = (.5 * va * inside(a, .5))[..., None]; a0 = np.where(inside(a, -.5)[..., None] > 0, 1 - a1, 0); a1 = 1 - a0
    b0 = (.5 * vb * inside(b, -.5))[..., None]; b1 = np.where(inside(b, .5)[..., None] > 0, 1 - b0, 0); b0 = 1 - b1; s = s[..., None]
    mid = (xa0 * a0 + xa1 * a1) * s + (xb0 * b0 + xb1 * b1) * (1 - s)
    bad = cv2.GaussianBlur(np.clip((np.minimum(ca, cb) - .12) / .12, 0, 1), (0, 0), 2)[..., None]                 # nothing trustworthy: plain blend
    return mid * (1 - bad) + .5 * (I0 + I1) * bad

def steady(I, P, FP, N, FN, amt):
    """Motion compensated clean-up of a rendered frame (removes denoiser boil, matches the softness of the in-betweens)."""
    if amt <= 0: return I
    acc = I.copy(); wt = np.ones(I.shape[:2], f32); g = I.max(axis=2); k3 = np.ones((3, 3), np.uint8)
    tol = .035 + .30 * cv2.blur(cv2.dilate(g, k3) - cv2.erode(g, k3), (3, 3))       # edges may differ more: their noise is aliasing, which averaging cures
    for J, F in ((P, FP), (N, FN)):
        if J is None: continue
        x = warp(J, F); w = amt * np.clip(1 - err(x, I, 3) / tol, 0, 1) * inside(F, 1); acc += x * w[..., None]; wt += w
    return acc / wt[..., None]
def crisp(m, a, b):
    """give an in-between the same fine detail energy as the rendered frames next to it"""
    q = lambda x: x - cv2.GaussianBlur(x, (0, 0), 1.); dm = q(m); e = lambda d: float(np.sqrt((d ** 2).mean())); k = (e(q(a)) + e(q(b))) / 2 / max(e(dm), 1e-5) - 1
    return m + dm * f32(np.clip(k * 1.1, 0, .6))
def beyond(I, FN, JN):
    """Half a frame past the end of a shot: carry on with the last motion, hold where the motion is not certain."""
    v = -FN; x = warp(I, v, -.5); c = cv2.blur(np.clip(1 - err(warp(JN, FN), I) / .06, 0, 1), (9, 9))[..., None]; return x * c + I * (1 - c)

# ------------------------------------------------------------------ grade
GR = None
def grades():
    global GR
    if GR is None: GR = json.load(open(arg("--grade", f"{HERE}/grade.json")))
    return GR
def params(shot, t=None, pl=None):
    """defaults + shot values; around a cut the look eases over 'cut_ease' s so that tone never jumps between related shots"""
    g = grades()
    def full(n):
        p = dict(g["default"]); p.update(g["shots"].get(n, {})); return {k: np.array(v, f32) if not isinstance(v, str) else v for k, v in p.items()}
    p = full(shot)
    if t is None or pl is None: return p
    names = list(pl); i = names.index(shot); e = g.get("cut_ease", .2); a, b = pl[shot]["t0"], pl[shot]["t1"]
    for other, d in ((names[i - 1], t - a), (names[(i + 1) % len(names)], b - t)):      # wraps: the reel loops
        if d < e and [shot, other] in g["related"] or d < e and [other, shot] in g["related"]:
            q = full(other); k = .5 * (1 - d / e) ** 2
            p = {n: v if isinstance(v, str) else v * (1 - k) + q[n] * k for n, v in p.items()}
    return p
luma = lambda x: (x @ np.array([.0722, .7152, .2126], f32))[..., None]     # BGR
def lin(x): return np.where(x <= .04045, x / 12.92, ((np.maximum(x, .04045) + .055) / 1.055) ** f32(2.4)).astype(f32)
def srgb(x): x = np.maximum(x, 0); return np.where(x <= .0031308, x * 12.92, 1.055 * np.power(np.maximum(x, .0031308), f32(1 / 2.4)) - .055).astype(f32)
rgb = lambda v: np.array(v[::-1], f32)
def sstep(x, a, b): x = np.clip((x - a) / (b - a), 0, 1); return x * x * (3 - 2 * x)

def deband(x, amt):
    """8 bit steps in smooth gradients: replace by the local mean only where the difference is about one code value"""
    if amt <= 0: return x
    for r in (9, 21):
        m = cv2.blur(x, (r, r)); d = m - x; k = np.clip(2 - np.abs(d).max(axis=2, keepdims=True) * 255 / amt, 0, 1); k = cv2.blur(k, (5, 5))[..., None] ** 2; x = x + d * k
    return x
def glow(L, p, scale):
    """bloom (wide, neutral to cool) and halation (tight, warm) from linear light above a knee"""
    y = L.max(axis=2, keepdims=True); k = float(p["bloom_knee"]); m = np.clip((y - k) / (1 - k), 0, 1); src = L * m * m * (1 + 1.5 * sstep(y, .9, 1.))
    h, w = L.shape[:2]; s1 = cv2.resize(src, (w // 2, h // 2), interpolation=cv2.INTER_AREA); s2 = cv2.resize(s1, (w // 8, h // 8), interpolation=cv2.INTER_AREA)
    up = lambda q: cv2.resize(q, (w, h), interpolation=cv2.INTER_CUBIC if q.shape[0] < h // 4 else cv2.INTER_LINEAR)
    near = up(cv2.GaussianBlur(s1, (0, 0), 1.6 * scale)); mid = up(cv2.GaussianBlur(s2, (0, 0), 1.7 * scale)); far = up(cv2.GaussianBlur(s2, (0, 0), 6. * scale))
    bl = (.30 * near + .40 * mid + .30 * far) * rgb(p["bloom_tint"]) * p["bloom"]
    ha = np.maximum(up(cv2.GaussianBlur(s1, (0, 0), 3.2 * scale)) - .55 * src, 0).max(axis=2, keepdims=True) * rgb(p["halation_tint"]) * p["halation"]
    return bl + ha
def grade(x, p):
    """x: display BGR 0..1 float. Returns display BGR float."""
    x = deband(x, float(p["deband"])); L = lin(np.clip(x, 0, 1)); L = L * (2 ** p["exposure"]) * rgb(p["wb"])
    L = np.maximum(L, 0); G = glow(L, p, x.shape[1] / 576); L = L + G - L * G * .8 * (L < 1)            # screen-like: light adds, whites do not blow out
    y = luma(L); L = np.maximum(y + (L - y) * p["sat_lin"], 0)
    v = srgb(L); y = np.clip(luma(v), 0, 1)
    # tone: contrast around a pivot on luma only, filmic toe and shoulder
    pv = p["pivot"]; c = p["contrast"]; q = np.where(y < pv, pv * np.power(np.maximum(y, 1e-5) / pv, c), 1 - (1 - pv) * np.power(np.maximum(1 - y, 0) / (1 - pv), c))
    q = np.where(y > pv, y + (q - y) * p["shoulder"], q); q = p["black"] + (1 - p["black"]) * q
    q = np.maximum(q - p["crush"] * (1 - sstep(q, 0, .12)), 0) if p["crush"] > 0 else q
    r = q / np.maximum(y, 1e-3); r = np.minimum(r, 3); v = v * r * .75 + (v + q - y) * .25
    # split tone, weaker on already saturated colour so that data pulses and coloured parts keep their hue
    mx, mn = v.max(axis=2, keepdims=True), v.min(axis=2, keepdims=True); sat = (mx - mn) / np.maximum(mx, .05); keep = 1 - .65 * sstep(sat, .45, .85) * sstep(mx, .25, .6)
    sh = (1 - sstep(q, .02, .50)) * sstep(q, -.01, .10); hi = sstep(q, .42, .95)
    v = v + sh * keep * (rgb(p["shadow_tint"]) * p["shadow_amt"]) * (.35 + q) + hi * keep * (rgb(p["high_tint"]) * p["high_amt"])
    # vibrance: lifts quiet colour more than loud colour; extra for the cyan of the data light
    y = luma(v); cy = sstep(np.minimum(v[..., :1], v[..., 1:2]) - v[..., 2:3], .06, .30); v = y + (v - y) * (1 + p["vibrance"] * (1 - np.clip(sat, 0, 1)) + p["cyan"] * cy)
    # soft gamut and highlight roll-off
    k = f32(.90); over = v > k; v = np.where(over, k + (1 - k) * (1 - np.exp(-(v - k) / (1 - k))) / f32(1 - math.exp(-1.35)), v)
    return np.clip(v, 0, 1).astype(f32)

# ------------------------------------------------------------------ full size finish
_maps = {}
def lens_maps(h, w, ca):
    """upscale maps; R grows and B shrinks with the cube of the radius, so only the edges split"""
    key = (h, w, round(ca, 4))
    if key not in _maps:
        y, x = np.mgrid[0:H, 0:W].astype(f32); X, Y = (x - (W - 1) / 2), (y - (H - 1) / 2); r = np.sqrt(X * X + Y * Y) / math.hypot(W / 2, H / 2); o = []
        for s in (-1, 0, 1):                               # B, G, R ; ca = shift in output pixels at the corner
            k = 1 - s * ca / math.hypot(W / 2, H / 2) * r ** 2; o.append(((X * k + W / 2) * w / W - .5, (Y * k + H / 2) * h / H - .5))
        _maps[key] = [cv2.convertMaps(a.astype(f32), b.astype(f32), cv2.CV_16SC2) for a, b in o]
    return _maps[key]
def upscale(x, ca):
    h, w = x.shape[:2]; return [cv2.remap(np.ascontiguousarray(x[..., c]), a, b, cv2.INTER_LANCZOS4, borderMode=cv2.BORDER_REFLECT_101) for c, (a, b) in enumerate(lens_maps(h, w, ca))]
_vig = _gr = None
def vignette():
    global _vig
    if _vig is None: y, x = np.mgrid[0:H, 0:W].astype(f32); r = np.sqrt(((x - W / 2) / (W * .78)) ** 2 + ((y - H * .47) / (H * .66)) ** 2); _vig = sstep(r, .35, 1.12).astype(f32)
    return _vig
def grain(n):
    """two sizes of soft monochrome grain from a big tile, random offset per frame"""
    global _gr
    if _gr is None:
        rs = np.random.RandomState(5); a = rs.randn(H + 512, W + 512).astype(f32); b = cv2.GaussianBlur(rs.randn(H + 512, W + 512).astype(f32), (0, 0), 1.1); a = cv2.GaussianBlur(a, (0, 0), .55)
        _gr = (.65 * a / a.std() + .5 * b / b.std()); _gr /= _gr.std()
    r = np.random.RandomState(1000 + n); y, x = r.randint(0, 512, 2); g = _gr[y:y + H, x:x + W]; return g[:, ::-1] if n & 1 else g
def finish(v, p, n):
    """graded float at render size -> 1080x1920 uint16 RGB"""
    ch = upscale(v, float(p["ca"])); y = .0722 * ch[0] + .7152 * ch[1] + .2126 * ch[2]
    # sharpen luma: fine + medium radius, coring against noise, clamped to the local range so that no halo appears
    a = float(p["sharpen"])
    if a > 0:
        d1 = y - cv2.GaussianBlur(y, (0, 0), 1.3); d2 = y - cv2.GaussianBlur(y, (0, 0), 3.2); d = 1.1 * d1 + .45 * d2; d = np.sign(d) * np.maximum(np.abs(d) - .0025, 0) * a
        k = np.ones((5, 5), np.uint8); hi, lo = cv2.dilate(y, k), cv2.erode(y, k); m = .012 + .10 * (hi - lo); d = np.clip(y + d, lo - m, hi + m) - y
    else: d = 0
    vg = vignette() * float(p["vignette"]); mul = 1 - vg * (1 - .45 * np.clip(y, 0, 1)); g = grain(n // 2) * float(p["grain"]) / 255
    y2 = np.clip(y + d, 0, 1); g = g * (.35 + 2.2 * np.sqrt(y2) * (1 - y2)) * np.minimum(1, y2 * 12 + .12)           # little in black, most in mid tones
    out = np.empty((H, W, 3), np.uint16)
    for c in range(3): out[..., 2 - c] = (np.clip((ch[c] + d) * mul + g, 0, 1) * 65535 + .5).astype(np.uint16)
    return out

# ------------------------------------------------------------------ per chunk worker
def read(p):
    im = cv2.imread(p, cv2.IMREAD_COLOR)
    if im is None: raise IOError("unreadable frame " + p)
    return im.astype(f32) / 255
def encoder(path):
    return subprocess.Popen(["ffmpeg", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb48le", "-s", f"{W}x{H}", "-r", str(FO), "-i", "-", "-vf", "scale=out_color_matrix=bt709:out_range=tv:flags=accurate_rnd+full_chroma_int,format=yuv420p10le",
        "-c:v", "libx264", "-preset", "ultrafast", "-crf", "8", "-bf", "0", "-threads", "1", "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709", "-color_range", "tv", "-f", "matroska", path], stdin=subprocess.PIPE)
class Src:
    """frames of one shot with cached flow; never looks outside the shot"""
    def __init__(s, path, a, b): s.path, s.a, s.b, s.I, s.g, s.F, s.C = path, a, b, {}, {}, {}, {}
    def im(s, i):
        if i not in s.I: s.I[i] = read(s.path(i)); s.g[i] = gray8(s.I[i])
        return s.I[i]
    def fl(s, i, j):
        if (i, j) not in s.F: s.im(i); s.im(j); s.F[i, j] = flow(s.g[i], s.g[j])
        return s.F[i, j]
    def drop(s, lo):
        for d in (s.I, s.g, s.C):
            for k in [k for k in d if k < lo]: del d[k]
        for k in [k for k in s.F if min(k) < lo]: del s.F[k]
    def clean(s, i, amt):
        if i in s.C: return s.C[i]
        P, N = i - 1 >= s.a, i + 1 < s.b
        s.C[i] = steady(s.im(i), s.im(i - 1) if P else None, s.fl(i, i - 1) if P else None, s.im(i + 1) if N else None, s.fl(i, i + 1) if N else None, amt); return s.C[i]
    def at(s, j, amt):
        """output frame j (60 fps) before grading"""
        i = j // 2; one = s.b - s.a < 2
        if j % 2 == 0 and s.a <= i < s.b: return s.clean(i, amt)
        if i < s.a: return s.im(s.a) if one else beyond(s.im(s.a), s.fl(s.a, s.a + 1), s.im(s.a + 1))
        if i + 1 >= s.b: return s.im(s.b - 1) if one else beyond(s.im(s.b - 1), s.fl(s.b - 1, s.b - 2), s.im(s.b - 2))
        nat = s.path(i)[:-9] + f"h{j:05d}.jpg"             # a frame really rendered at j/60 s beats any interpolation
        if os.path.exists(nat): return read(nat)
        return crisp(middle(s.im(i), s.im(i + 1), s.fl(i, i + 1), s.fl(i + 1, i)), s.clean(i, amt), s.clean(i + 1, amt))
def work(job):
    shot, o0, o1, a, b, out, frames, pl, dogr = job; t = time.time(); src = Src(lambda i: f"{frames}/{i:05d}.jpg", a, b); tmp = out + ".part"; enc = encoder(tmp)
    for j in range(o0, o1):
        p = params(shot, j / FO, pl) if pl else params(shot); v = src.at(j, float(p["steady"])); src.drop(j // 2 - 1); v = grade(v, p) if dogr else np.clip(v, 0, 1)
        enc.stdin.write(finish(v, p, j).tobytes())
    enc.stdin.close()
    if enc.wait(): raise RuntimeError("encoder failed for " + out)
    os.replace(tmp, out); return shot, o1 - o0, time.time() - t

def key(job, code):
    shot, o0, o1, a, b, _, frames, _, dg = job; h = hashlib.sha1(code + repr((o0, o1, a, b, dg)).encode())
    for i in range(max(a, o0 // 2 - 1), min(b, o1 // 2 + 2)):
        s = os.stat(f"{frames}/{i:05d}.jpg"); h.update(f"{i}:{s.st_size}:{int(s.st_mtime)}".encode())
    for j in range(o0 | 1, o1, 2):
        q = f"{frames}/h{j:05d}.jpg"
        if os.path.exists(q): h.update(f"h{j}:{os.stat(q).st_size}:{int(os.stat(q).st_mtime)}".encode())
    return h.hexdigest()
def label(im, s): im = im.copy(); cv2.putText(im, s, (24, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (0, 0, 0), 8, cv2.LINE_AA); cv2.putText(im, s, (24, 60), cv2.FONT_HERSHEY_SIMPLEX, 1.3, (255, 255, 255), 2, cv2.LINE_AA); return im
def still(path, shot, out, n=0):
    x = read(path); p = params(shot); b = (finish(grade(x, p), p, n)[..., ::-1] >> 8).astype(np.uint8); a = (np.clip(cv2.resize(x, (W, H), interpolation=cv2.INTER_CUBIC), 0, 1) * 255).astype(np.uint8)
    os.makedirs(os.path.dirname(out), exist_ok=True); cv2.imwrite(out + "_after.png", b); cv2.imwrite(out + "_ba.jpg", np.hstack([label(a, "before"), label(b, "after " + shot)]), [cv2.IMWRITE_JPEG_QUALITY, 93]); print(out + "_ba.jpg")

def main():
    frames = arg("--frames", f"{ROOT}/frames"); jobs = int(arg("--jobs", "4")); pl, no = plan(); cache = f"{HERE}/cache"; dogr = "--no-grade" not in sys.argv
    if "--image" in sys.argv:
        for s in arg("--image").split(","): f, n = s.rsplit(":", 1); still(f, n, f"{arg('--out', HERE + '/stills')}/{os.path.splitext(os.path.basename(f))[0]}")
        return
    if "--stills" in sys.argv:
        q = arg("--stills"); L = [(p["s"][0] + p["s"][1]) // 2 for p in pl.values()] if q == "all" else [int(x) for x in q.split(",")]
        for i in L:
            n = next(n for n, p in pl.items() if p["s"][0] <= i < p["s"][1]); f = f"{frames}/{i:05d}.jpg"
            if os.path.exists(f): still(f, n, f"{arg('--out', HERE + '/stills')}/{n}_{i:05d}", i)
            else: print("not rendered yet:", n, i)
        return
    from multiprocessing import Pool
    if "--test" in sys.argv:                               # any folder of consecutive jpgs as one shot
        d, shot, o = arg("--test"), arg("--shot", "hookA"), arg("--out", HERE + "/test"); os.makedirs(o + "/in", exist_ok=True); fs = sorted(glob.glob(d + "/*.jpg")) if "*" not in d else sorted(glob.glob(d)); n = len(fs)
        for i, f in enumerate(fs):
            q = f"{o}/in/{i:05d}.jpg"
            if os.path.lexists(q): os.remove(q)
            os.symlink(os.path.abspath(f), q)
        c = max(8, math.ceil(2 * n / jobs / 2) * 2); J = [(shot, a, min(a + c, 2 * n), 0, n, f"{o}/{a:05d}.mkv", o + "/in", None, dogr) for a in range(0, 2 * n, c)]; t = time.time()
        with Pool(jobs) as P: P.map(work, J, 1)
        open(o + "/list.txt", "w").write("".join(f"file '{os.path.abspath(j[5])}'\n" for j in J)); subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", o + "/list.txt", "-c", "copy", o + "/test.mkv"], check=True)
        dt = time.time() - t; print(f"{2 * n} output frames in {dt:.1f} s = {dt / 2 / n:.3f} s/frame -> {o}/test.mkv"); return
    os.makedirs(cache, exist_ok=True); want = [a for a in sys.argv[1:2] if not a.startswith("--") and a != "all"]; want = want[0].split(",") if want else list(pl)
    code = open(__file__, "rb").read(); g = grades(); todo, allj, wait = [], [], 0
    for n, p in pl.items():
        gk = json.dumps([g["default"], g["shots"], g["related"], g.get("cut_ease")] if any(n in r for r in g["related"]) else [g["default"], g["shots"].get(n)], sort_keys=True).encode()
        (a, b), (o0, o1) = p["s"], p["o"]
        for k, c0 in enumerate(range(o0, o1, CHUNK)):
            c1 = min(c0 + CHUNK, o1); job = (n, c0, c1, a, b, f"{cache}/{n}_{k:02d}.mkv", frames, pl, dogr); allj.append(job)
            need = [i for i in range(max(a, c0 // 2 - 1), min(b, c1 // 2 + 2)) if not os.path.exists(f"{frames}/{i:05d}.jpg")]
            if need: wait += 1; print(f"waiting: {n} chunk {k} misses {len(need)} frames (first {need[0]})") if n in want else None; continue
            h = key(job, code + gk); kf = job[5] + ".key"; ok = os.path.exists(job[5]) and os.path.exists(kf) and open(kf).read() == h
            if n in want and (not ok or "--force" in sys.argv): todo.append((job, h))
            elif not ok: wait += 1
    t = time.time(); tot = sum(j[2] - j[1] for j, _ in todo); done = 0; print(f"{len(todo)} chunks, {tot} frames to do", flush=True); hs = {j[5]: h for j, h in todo}
    if todo:
        with Pool(jobs) as P:
            rs = [(j, P.apply_async(work, (j,))) for j, _ in todo]
            for j, r in rs: s, m, dt = r.get(); open(j[5] + ".key", "w").write(hs[j[5]]); done += m; print(f"{os.path.basename(j[5])} {m} frames  {done}/{tot}  {(time.time() - t) / done:.3f} s/frame", flush=True)
    if wait: print(f"{wait} chunks still open: graded.mkv not written"); sys.exit(3)
    open(f"{cache}/list.txt", "w").write("".join(f"file '{j[5]}'\n" for j in allj))
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", f"{cache}/list.txt", "-c", "copy", f"{HERE}/graded.mkv"], check=True); print("graded.mkv", no, "frames")
if __name__ == "__main__": main()
