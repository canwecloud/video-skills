"""Four test pictures for the look. KIT = folder of dan-video-designer (not in this repository)."""
import os, sys; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ["KIT"] + "/scripts"); from kit import *
T = H + "/tex/"
def tv(png, w, loc, tilt=(0, 0, 0)):
    S = screen(T + png, w, loc, tilt, r=.03, thick=0, sh=0); slab(w + .28, S.h + .28, .08, .16, matte("#17181b", .35), S.g, .02, .03); slab(1.1, .16, .03, .1, matte("#17181b", .35), S.g, 0).location = (0, -.03, -S.h / 2 - .1)
    for s in (-1, 1): slab(.2, .75, .04, .5, matte("#22242a", .4), S.g, .05).location = (s * w * .34, .1, -S.h / 2 - .42)
    return S
AD = (.045, .115, .965, .56)
@st(0, 1)
def hook(): S = tv("before.png", 9.6, at(540, 1050), (0, 0, -6)); P = piece(S, AD, up=1.5, k=1.1); shadow(at(540, 1385), 8)
@st(1, 2)
def bin_():
    f = at(560, 1500); obj("metal_trash_can", 6.6, f, (10, 0, 20)); shadow(f, 8); S = screen(T + "before.png", 6.4, at(500, 730, -1), (-14, 17, 8), crop=AD, sh=.3)
@st(2, 3)
def after(): tv("after.png", 9.6, at(540, 1050), (0, 0, 5)); shadow(at(540, 1385), 8)
@st(3, 4)
def broom():
    f = at(540, 1480); obj("plastic_broom", 9.6, f, (9, 0, 25)); shadow(f, 8)
if __name__ == "__main__": run()
