"""Captions of version 3: Roboto Black (OFL, in fonts/), bigger, each word lands with a short hop, one keyword in the blue box.
Same words.json and pages.txt as the kit; only the drawing is new."""
import os
from PIL import Image, ImageDraw, ImageFont
F = os.path.join(os.path.dirname(os.path.abspath(__file__)), "fonts/Roboto.ttf"); W, Y = 1080, 384; BOX, FILL = (77, 144, 254), (20, 32, 51); _f = {}
def font(size, wt):
    if (size, wt) not in _f:
        f = ImageFont.truetype(F, size); v = {"weight": wt, "width": 100, "grade": 0}
        f.set_variation_by_axes([v[(a["name"].decode() if isinstance(a["name"], bytes) else a["name"]).lower()] for a in f.get_variation_axes()]); _f[size, wt] = f
    return _f[size, wt]
def layout(p, size=104):
    while True:
        f = font(size, 900); g = size * .25; x = [f.getlength(q["text"]) for q in p]; tot = sum(x) + g * (len(p) - 1)
        if tot <= W - 130 or size < 50: return size, x, g, tot
        size -= 2
out = lambda x: 1 - (1 - min(1, max(0, x))) ** 3
def draw(im, P, t):
    n = next((i for i, p in enumerate(P) if p[0]["start"] - .05 <= t < (P[i + 1][0]["start"] - .05 if i + 1 < len(P) else p[-1]["end"] + .6)), None)
    if n is None: return im
    p = P[n]; size, w, g, tot = layout(p); d = ImageDraw.Draw(im, "RGBA"); x = (W - tot) / 2; X = []; base = Y + font(size, 900).getbbox("x", anchor="ls")[1] * -.66
    for q in w: X.append(x); x += q + g
    K = [i for i, q in enumerate(p) if q["key"] and t >= q["start"] - .04]
    if K:
        e = out((t - p[K[0]]["start"] + .04) / .12); r = [X[K[0]] - 18, Y - size * .66, X[K[-1]] + w[K[-1]] + 18, Y + size * .66]; r[1] += size * .5 * (1 - e); r[3] -= size * .5 * (1 - e)
        d.rectangle(r, fill=(*FILL, 255), outline=BOX, width=4)
        for a, b in ((r[0], r[1]), (r[2], r[3])): d.ellipse((a - 10, b - 10, a + 10, b + 10), fill=BOX, outline="white", width=3)
    for i, q in enumerate(p):
        a = t - q["start"] + .04
        if a < 0: continue
        now = q["key"] or i == len(p) - 1 or t < p[i + 1]["start"]; f = font(size, 900 if now else 500); d.text((X[i] + w[i] / 2, base + 22 * (1 - out(a / .12))), q["text"], font=f, fill="white" if now else (150, 154, 162), anchor="ms")
    return im
