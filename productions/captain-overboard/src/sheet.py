import sys, glob, os
from PIL import Image, ImageDraw
d = sys.argv[1]; out = sys.argv[2]; w = int(sys.argv[3]) if len(sys.argv) > 3 else 300
fs = sorted(glob.glob(os.path.join(d, '*.png')))
ims = [Image.open(f).convert('RGB') for f in fs]
h = int(w * ims[0].height / ims[0].width)
cols = min(len(ims), int(sys.argv[4]) if len(sys.argv) > 4 else 5); rows = (len(ims) + cols - 1) // cols
S = Image.new('RGB', (cols * w, rows * h), 'black')
for i, (im, f) in enumerate(zip(ims, fs)):
    im = im.resize((w, h), Image.LANCZOS); dr = ImageDraw.Draw(im); dr.text((4, 4), os.path.basename(f)[:-4], fill=(255, 0, 255))
    S.paste(im, ((i % cols) * w, (i // cols) * h))
S.save(out, quality=88)
