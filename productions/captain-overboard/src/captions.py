"""Caption chunks (2-4 words, Title Case) timed inside each narrated sentence, and the Pillow drawing."""
import json, os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
HERE = os.path.dirname(os.path.abspath(__file__))
TIMING = json.load(open(os.path.join(HERE, '..', 'audio', 'timing.json')))
FONT = os.path.join(HERE, '..', 'assets', 'BarlowCondensed-ExtraBold.ttf')
SPLIT = {1: [1], 2: [2], 3: [3], 4: [4], 5: [3, 2], 6: [3, 3], 7: [4, 3], 8: [4, 4], 9: [3, 3, 3]}


def title(w):
    w = w.strip('.,:')
    if w.upper() == 'MOB':
        return 'MOB'
    return w[:1].upper() + w[1:]


def chunks():
    out = []
    for i, ln in enumerate(TIMING):
        import re
        clauses = [c.split() for c in re.split(r'[,:]', ln['text'].replace('M O B', 'MOB')) if c.strip()]
        words = [w for c in clauses for w in c]
        total = sum(len(w) + 1 for w in words)
        t = ln['start']
        dur = ln['end'] - ln['start']
        for cl in clauses:
            k = 0
            for n in SPLIT[len(cl)]:
                ws = cl[k:k + n]
                d = dur * sum(len(w) + 1 for w in ws) / total
                out.append([t, t + d, ' '.join(title(w) for w in ws)])
                t += d
                k += n
    # hold each caption until the next one starts (max 0.35 s of linger)
    for a, b in zip(out, out[1:]):
        a[1] = min(b[0], a[1] + 0.35)
    out[-1][1] += 0.9
    return out


CH = chunks()
_cache = {}


def layer(text, W=1080, H=1920, size=112, cy=0.74):
    if text in _cache:
        return _cache[text]
    f = ImageFont.truetype(FONT, size)
    im = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    w = d.textlength(text, font=f)
    while w > W * 0.88:
        size -= 4
        f = ImageFont.truetype(FONT, size)
        w = d.textlength(text, font=f)
    x, y = (W - w) / 2, H * cy - size * 0.6
    sh = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    ImageDraw.Draw(sh).text((x, y + 7), text, font=f, fill=(0, 10, 25, 215), stroke_width=5, stroke_fill=(0, 10, 25, 215))
    sh = sh.filter(ImageFilter.GaussianBlur(11))
    im = Image.alpha_composite(im, sh)
    ImageDraw.Draw(im).text((x, y), text, font=f, fill=(255, 255, 255, 255))
    _cache[text] = im
    return im


def at(t):
    for a, b, txt in CH:
        if a - 0.04 <= t < b:
            return txt
    return None


def draw(frame, t):
    """frame: PIL RGB 1080x1920 -> with caption."""
    txt = at(t)
    if not txt:
        return frame
    out = frame.convert('RGBA')
    out.alpha_composite(layer(txt))
    return out.convert('RGB')


if __name__ == '__main__':
    for c in CH:
        print('%6.2f %6.2f  %s' % tuple(c))
