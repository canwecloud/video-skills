"""Upscale rendered frames to 1080x1920, burn captions, add the soundtrack.
  python3 compose.py --frames DIR --out final.mp4          (12 rendered fps -> 24 fps video, each frame held twice)
  python3 compose.py --stills DIR --out DIR2                (t###.##.png stills -> captioned 1080x1920 stills)"""
import os, sys, glob, argparse, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from PIL import Image, ImageFilter
import captions
ap = argparse.ArgumentParser()
ap.add_argument('--frames'); ap.add_argument('--stills'); ap.add_argument('--out', required=True)
ap.add_argument('--fps', type=float, default=12); ap.add_argument('--audio', default=os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'audio', 'mix.wav'))
ap.add_argument('--end', type=float, default=0)
a = ap.parse_args()
W, H = 1080, 1920


def up(path):
    im = Image.open(path).convert('RGB').resize((W, H), Image.LANCZOS)
    return im.filter(ImageFilter.UnsharpMask(radius=2.2, percent=55, threshold=2))


if a.stills:
    os.makedirs(a.out, exist_ok=True)
    for f in sorted(glob.glob(os.path.join(a.stills, 't*.png'))):
        t = float(os.path.basename(f)[1:-4])
        captions.draw(up(f), t).save(os.path.join(a.out, os.path.basename(f)[:-4] + '.jpg'), quality=92)
else:
    fs = sorted(glob.glob(os.path.join(a.frames, 'f*.png')))
    if a.end:
        fs = fs[:int(a.end * a.fps)]
    ofps = a.fps * 2
    cmd = ['ffmpeg', '-y', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-s', '%dx%d' % (W, H), '-r', str(ofps), '-i', '-',
           '-i', a.audio, '-c:v', 'libx264', '-preset', 'medium', '-crf', '17', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k',
           '-shortest', '-movflags', '+faststart', a.out]
    p = subprocess.Popen(cmd, stdin=subprocess.PIPE)
    for i, f in enumerate(fs):
        base = up(f)
        for k in range(2):
            t = (i + k * 0.5) / a.fps
            p.stdin.write(captions.draw(base, t).tobytes())
    p.stdin.close()
    p.wait()
    print('wrote', a.out, len(fs), 'frames')
