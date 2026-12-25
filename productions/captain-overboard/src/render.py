"""Render frames. Usage: python3 render.py --out DIR [--times 1.0,2.5 | --fps 12 --start 0 --end N] [--samples 8] [--res 540x960]
Every frame is saved as its own PNG; existing files are skipped, so a stopped render resumes."""
import sys, os, time, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
import build, anim
ap = argparse.ArgumentParser()
ap.add_argument('--out', required=True); ap.add_argument('--times'); ap.add_argument('--fps', type=float, default=12)
ap.add_argument('--start', type=int, default=0); ap.add_argument('--end', type=int, default=-1); ap.add_argument('--step', type=int, default=1)
ap.add_argument('--samples', type=int, default=8); ap.add_argument('--res', default='540x960'); ap.add_argument('--threads', type=int, default=0)
a = ap.parse_args()
os.makedirs(a.out, exist_ok=True)
res = tuple(int(x) for x in a.res.split('x'))
scene = build.build_all(res, a.samples)
if a.threads:
    scene.render.threads_mode = 'FIXED'; scene.render.threads = a.threads
if a.times:
    jobs = [(float(x), os.path.join(a.out, 't%06.2f.png' % float(x))) for x in a.times.split(',')]
else:
    n = int(anim.END * a.fps) + 1
    end = n if a.end < 0 else min(a.end, n)
    jobs = [(i / a.fps, os.path.join(a.out, 'f%05d.png' % i)) for i in range(a.start, end, a.step)]
for t, path in jobs:
    if os.path.exists(path) and os.path.getsize(path) > 1000:
        continue
    t0 = time.time()
    anim.apply(t)
    t1 = time.time()
    scene.render.filepath = path + '.tmp.png'
    bpy.ops.render.render(write_still=True)
    os.replace(path + '.tmp.png', path)
    print('FRAME %s t=%.2f pose=%.2fs render=%.2fs' % (os.path.basename(path), t, t1 - t0, time.time() - t1), flush=True)
