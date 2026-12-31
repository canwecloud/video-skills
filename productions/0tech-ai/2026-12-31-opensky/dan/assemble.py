"""assemble.py FRAMES MIX.wav OUT.mp4 : full-size frames + captions + sound, 1080x1920, 30 fps. KIT = dan-video-designer folder."""
import sys, os, subprocess; from multiprocessing import Pool
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ["KIT"] + "/scripts"); import captions as c; from PIL import Image
F, M, O = sys.argv[1:4]; N = 801; P = c.load(H + "/words.json", H + "/pages.txt")
def one(i): return c.draw(Image.open(f"{F}/{i:04d}.png").convert("RGB"), P, i / 30).tobytes()
if __name__ == "__main__":
    miss = [i for i in range(N) if not os.path.exists(f"{F}/{i:04d}.png")]
    if miss: sys.exit(f"{len(miss)} frames missing, first {miss[0]}")
    f = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", "1080x1920", "-r", "30", "-i", "-", "-i", M, "-c:v", "libx264", "-preset", "slow", "-crf", "15", "-pix_fmt", "yuv420p", "-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-vf", "scale=out_color_matrix=bt709:out_range=tv", "-c:a", "aac", "-b:a", "256k", "-t", "26.7", "-movflags", "+faststart", O], stdin=subprocess.PIPE)
    with Pool(4) as p:
        for b in p.imap(one, range(N), chunksize=4): f.stdin.write(b)
    f.stdin.close(); sys.exit(f.wait())
