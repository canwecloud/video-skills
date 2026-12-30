"""Match the broad brightness of separately rendered frames/h%05d.jpg to the two regular frames around them.
Long Cycles runs drift about 1-2 % on the sand, which would flicker at 60 fps. Originals go to frames/half_raw/ and are the input on a re-run."""
import cv2, glob, os, shutil, numpy as np
D = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../frames/"); os.makedirs(D + "half_raw", exist_ok=True)
for f in glob.glob(D + "h[0-9]*.jpg"):
    r = D + "half_raw/" + os.path.basename(f)
    if not os.path.exists(r): shutil.copy2(f, r)
rd = lambda p: cv2.imread(p).astype(np.float32); lo = lambda x: cv2.GaussianBlur(cv2.resize(x, (72, 128), interpolation=cv2.INTER_AREA), (0, 0), 9)
n = 0
for r in sorted(glob.glob(D + "half_raw/h*.jpg")):
    j = int(os.path.basename(r)[1:6]); a, b = (f"{D}{i:05d}.jpg" for i in (j // 2, j // 2 + 1))
    if not (os.path.exists(a) and os.path.exists(b)): continue
    out = D + os.path.basename(r)
    if os.path.getmtime(out) > os.path.getmtime(r) + 1: continue        # already matched
    h = rd(r); g = np.clip((lo(rd(a)) + lo(rd(b)) + 2) / (2 * lo(h) + 2), .96, 1.04); g = cv2.resize(g, (h.shape[1], h.shape[0]), interpolation=cv2.INTER_CUBIC)
    cv2.imwrite(out, np.clip(h * g + .5, 0, 255).astype(np.uint8), [cv2.IMWRITE_JPEG_QUALITY, 98]); n += 1
print("matched", n)
