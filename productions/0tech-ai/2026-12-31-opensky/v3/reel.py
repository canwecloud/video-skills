"""Opensky reel, version 3: real PBR objects (Poly Haven, CC0), Roboto; every scene alone on a clear background, 60 fps. comp.py adds transitions, background, captions.
KIT = folder of the dan-video-designer skill (not in this repository)."""
import os, sys, json; H = os.path.dirname(os.path.abspath(__file__)); K = os.environ["KIT"] + "/scripts"; sys.path.insert(0, K); import types
_s = open(K + "/kit.py").read(); _s = _s.replace("q.film_transparent = False", "q.film_transparent = True; q.image_settings.color_mode = 'RGBA'; q.use_persistent_data = True").replace("y.max_bounces = 5;", "y.max_bounces = 5; y.denoising_prefilter = 'NONE'; y.denoising_quality = 'FAST'; y.denoising_input_passes = 'RGB_ALBEDO';"); assert "film_transparent = True" in _s
kit = types.ModuleType("kit"); kit.__file__ = K + "/kit.py"; sys.modules["kit"] = kit; exec(compile(_s, kit.__file__, "exec"), kit.__dict__); kit.FPS = 60
from kit import *; from kit import _mesh
class _P(str):
    def __add__(s, n): p = H + "/tex/" + n; return p if os.path.exists(p) or os.path.exists(p + ".png") else H + "/../dan/tex/" + n
T = _P()
W = json.load(open(H + "/words.json")); END = 26.7
w = lambda s, n=1: [q["start"] for q in W if "".join(c for c in q["text"].lower() if c.isalnum()) == s][n - 1]
arr = lambda t, a, d=.3, e=back: ris(t, a - d - .06, d, e)            # finished just before the word
grow = lambda p, k: 0 if p <= 1e-6 else k + (1 - k) * p                    # a cut-out lifts off at its own size, never from a dot
sin, pi = math.sin, math.pi; bmp = lambda t, a, d=.2: sin(pi * cl((t - a) / d)); on = lambda t, a, b=99: 1 if a <= t < b else 0
talk, uses, sky, needs, pro, this, free, name = w("you"), w("uses"), w("openai"), w("it", 2), w("pro"), w("this", 2), w("free"), w("its", 1)
say, dl, done, ask, prod, finds, rev, tells, own, before = w("say"), w("downloads"), w("done"), w("ask"), w("product"), w("finds"), w("reviews"), w("tells"), w("it", 4), w("before")
sends, buys, dels, asks, first, win, mac, lin, runi, orr, one, paid, cost, com, word, send, real = (w(*q) for q in (("sends",), ("buys",), ("deletes",), ("asks",), ("first",), ("windows",), ("mac",), ("linux",), ("run",), ("or", 2), ("one", 2), ("paid",), ("cost",), ("comment",), ("sky",), ("send",), ("real",)))
CUT = [0, talk, sky, needs, name, say, ask, own, before, win, runi, orr, one, com, END + 1]; CUT = [0] + [round((c - .05) * 60) / 60 for c in CUT[1:]]
def bar(png, wd, loc, tilt=(0, 0, 0), par=None): i = image(T + png + ".png"); return screen(T + png + ".png", wd, loc, tilt, r=wd * i.size[1] / i.size[0] / 2, thick=.06, sh=.6, par=par)
def ink(S, u, v, a, b, off=(3, 0, -4)):                       # a cursor that comes, presses at b
    C = photo(T + "cur.png", .95, S.p(u, v, -1.0), par=S.g); A(C, lambda t: dict(loc=tuple(o * (1 - ris(t, a, b - a - .05, sm)) for o in off), s=(1 - .18 * bmp(t, b, .16)) if t > a else 0)); return C
P0 = [(0, 0), (0, -76), (18, -59), (30, -86), (43, -80), (31, -54), (56, -54)]
def lens():                                                    # clear glass with a small shine, the text stays sharp behind it
    m, N, L, o = kit._new("lens"); a = N.new("ShaderNodeBsdfTransparent"); a.inputs[0].default_value = (.93, .97, 1, 1); b = N.new("ShaderNodeBsdfGlossy"); b.inputs["Roughness"].default_value = .03; f = N.new("ShaderNodeFresnel"); f.inputs[0].default_value = 1.25; x = N.new("ShaderNodeMixShader"); L.new(f.outputs[0], x.inputs[0]); L.new(a.outputs[0], x.inputs[1]); L.new(b.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0]); return m
def arrow(col, k, par, edge="#ffffff"):                        # a solid pointer; own simple model
    def pr(pts, y0, y1, m, bv): n = len(pts); o = _mesh([(x * k, y0, z * k) for x, z in pts] + [(x * k, y1, z * k) for x, z in pts], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, par); b = o.modifiers.new("b", "BEVEL"); b.width = bv; b.segments = 3; return o
    big = [(-5, 12), (-5, -88), (15.5, -68), (27, -94.5), (51.5, -83), (39, -57.5), (70, -57.5)]; pr(big, .25, .75, matte(edge, .5), .05); pr(P0, 0, .4, matte(col, .4), .06)

# the one real laptop of the film: a screen picture fits exactly on its own screen (measured on the scan, in parts of its size)
def laptop(par, size, png, crop=(0, 0, 1, 1)):
    P = obj("classic_laptop", size, (0, 0, 0), par=par); i = image(T + png + ".png"); a = (crop[3] - crop[1]) * i.size[1] / ((crop[2] - crop[0]) * i.size[0]); h = min(.545, .675 * a); y = .3165 * size
    face(.692 * size, .556 * size, .02, flat("#0b0d12"), P.g, 0.).location = (0, y, .511 * size); S = screen(T + png + ".png", h / a * size, (0, y - .012, .511 * size), (0, 0, 0), r=.04, thick=0, sh=0, crop=crop, par=P.g); S.lap = P; return S
LAP0 = at(540, 1530); DT = lambda t: (13, 0, 9 - 5 * (t - talk))               # how the laptop stands on the desk at the time t
@st(CUT[0] - 1e-4, CUT[1] - 1e-4)
def bills():                                                   # one bill, then the next, then the next: and all go in the bin
    bin_ = 1.29; f = at(540, 2010); c = empty(f); obj("metal_trash_can", 7.0, (0, 0, 0), (34, 0, 0), par=c, drop=("rust", "lid")); hits = [bin_ + .30 + .06 * i for i in range(3)]
    A(c, lambda t: dict(loc=(0, 0, -11 * (1 - ris(t, bin_ - .14, .34, back))), rot=(0, sum(2.4 * sin(34 * (t - h)) * math.exp(-11 * (t - h)) for h in hits if t > h), 0)))
    ax = Vector((0, -sin(rad(34)), math.cos(rad(34)))); top = Vector(f) + ax * 7.6; deep = Vector(f) + ax * 1.2      # the open mouth of the bin, and a place deep inside it
    for i, (n, a) in enumerate((("b1", -1), (("b2"), w("hundred") + .06), ("b3", w("month") + .02))):
        p0 = at(500 + 40 * i, 850 + 175 * i, -i * .5); S = screen(T + n + ".png", 7.7, p0, (0, (-3, 2.5, -1.5)[i], -4), r=.1, sh=.6); k = 2 - i
        def mv(t, i=i, a=a, k=k, p0=Vector(p0)):
            g = cl((t - bin_ - .06 * k) / .34); u, v = sm(cl(g / .62)), cl((g - .55) / .45) ** 1.6; q = p0.lerp(top, u) + Vector((0, 0, 1.3 * sin(pi * u))) + (deep - top) * v - p0
            return dict(loc=(q.x, q.y, q.z - 15 * (1 - arr(t, a, .26)) + .9 * ris(t, bin_ - .14, .24, sm) * (1 - u) - (.12 * bmp(t, w("month") - .03, .2) if i < 2 else 0)), rot=(34 * u, (-10, 8, -6)[i] * sin(pi * u) + (3, -2.5, 1.5)[i] * u + .8 * t * (1 if i == 0 else 0) * (1 - u), 4 * u), s=(1 + (.24 * (1 - ris(t, 0, .2, ei)) if i == 0 else 0)) * (1 - .62 * u) if t >= a - .34 and g < 1 else 0)
        A(S.g, mv)
@st(CUT[1] - 1e-4, CUT[2] - 1e-4)
def desk():                                                    # a real laptop runs the real app: it listens, then works in the sheet by itself
    g = empty(LAP0); A(g, lambda t: dict(rot=DT(t))); S = laptop(g, 9.3, "desk2"); q = uses - .1
    B = bar("listen", 8.4, S.p(.5, .02, -2.2), par=S.g); A(B.g, lambda t: dict(loc=(0, 0, .05 * sin(t * 16)), s=ris(t, talk + .1, .3, back) * on(t, 0, q)))
    C = bar("reading", 7.8, S.p(.5, -.02, -2.2), par=S.g); A(C.g, lambda t: dict(s=on(t, q) * (1 + .08 * bmp(t, q, .24)) * (1 - ris(t, sky - .2, .14, ei))))
    R = piece(S, (.075, .466, .915, .551), up=.9, k=1.3, r=.1); A(R.g, lambda t: dict(s=grow(ris(t, uses + .36, .26, back), .77) * (1 - ris(t, sky - .2, .14, ei))))
    p = empty(S.p(.74, .53, -2.0), par=S.g); arrow("#2f7bff", .026, p); A(p, lambda t: dict(loc=(6 * (1 - ris(t, q, .55, sm)), 0, -6 * (1 - ris(t, q, .55, sm)) - 1.2 * ris(t, sky - .2, .16, ei)), s=(1 - .15 * bmp(t, uses + .4, .2)) * on(t, q) * (1 - ris(t, sky - .2, .16, ei))))
@st(CUT[2] - 1e-4, CUT[3] - 1e-4)
def dive():                                                    # the same laptop gets a parachute
    G0 = at(540, 1000); g = empty(G0); sw = lambda t: 7 * sin(3.4 * (t - sky)); gp = lambda t: (.5 * sin(3.4 * (t - sky)), 0, 1 - 1.3 * (t - sky)); u = lambda t: ris(t, CUT[2], .34, sm); ch = lambda t: ris(t, CUT[2] + .02, .42, back)
    A(g, lambda t: dict(loc=(gp(t)[0], 1.2 * (1 - ch(t)), gp(t)[2] - 5.2 * (1 - ch(t))), rot=(0, sw(t), 0), s=max(.001, ch(t))))
    L = empty(LAP0); laptop(L, 9.3, "desk2")
    def fly(t):                                                # from the desk to its place under the ropes, without a jump
        a = rad(sw(t)); x = G0[0] + gp(t)[0] - 6.3 * sin(a); z = G0[2] + gp(t)[2] - 6.3 * math.cos(a); v = u(t); r0 = DT(min(t, CUT[2] + .2)); return dict(loc=((x - LAP0[0]) * v, 0, (z - LAP0[2]) * v), rot=(r0[0] + (14 - r0[0]) * v, sw(t) * v, r0[2] + (24 - r0[2]) * v), s=1 + (4.6 / 9.3 - 1) * v)
    A(L, fly)
    col = [matte(c, .7) for c in ("#e5342b", "#f4f1ea", "#ff9f1c", "#f4f1ea")]; n = 12; R = 4.1
    for i in range(n):
        V, F = [], []
        for a in range(9):
            for b in range(5): ph = rad(82) * a / 8; th = 2 * pi * (i + b / 4) / n; r = R * sin(ph) * (1 + .035 * sin(pi * b / 4) * a / 8); V.append((r * math.cos(th), r * sin(th), R * .78 * math.cos(ph) + .9))
        F = [(a * 5 + b, a * 5 + b + 1, a * 5 + b + 6, a * 5 + b + 5) for a in range(8) for b in range(4)]; o = _mesh(V, F, col[i % 4], g, smooth=True); o.rotation_euler = (rad(-14), 0, 0); o.modifiers.new("t", "SOLIDIFY").thickness = .05
        e0 = Matrix.Rotation(rad(-14), 4, "X") @ Vector((R * .99 * math.cos(2 * pi * i / n), R * .99 * sin(2 * pi * i / n), R * .78 * math.cos(rad(82)) + .9)); e1 = Vector((.9 * math.cos(2 * pi * i / n), .5, -4.0)); d = e1 - e0; c = _mesh([(x * .022, y * .022, z) for z in (0, d.length) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))], [(j, (j + 1) % 4, (j + 1) % 4 + 4, j + 4) for j in range(4)], matte("#d9d6cf"), g); c.location = e0; c.rotation_mode = "QUATERNION"; c.rotation_quaternion = d.to_track_quat("Z", "Y")
@st(CUT[3] - 1e-4, CUT[4] - 1e-4)
def till():                                                    # it rings up $100; then the hammer comes down
    f = at(540, 1500); g = empty(f); obj("CashRegister_01", 6.5, (0, 0, 0), (12, 0, 24), par=g); hit = free
    A(g, lambda t: dict(loc=(0, 0, -17 * ris(t, hit + .1, .24, ei)), rot=(0, -9 * ris(t, hit, .1), 0), s=(1 + .16 * ris(t, hit, .06), 1, 1 - .42 * ris(t, hit, .06))))
    R = screen(T + "r1.png", 3.9, at(540, 690, 1.2), (0, 3, 0), r=.12, thick=.05, sh=.4); A(R.g, lambda t: dict(loc=(13 * ris(t, hit, .22), 0, -4.5 * (1 - ris(t, pro - .28, .34)) - 3 * ris(t, hit, .22)), rot=(0, 60 * ris(t, hit, .3), 0), s=on(t, pro - .28)))
    h = empty(at(1130, 1010, -4)); obj("sledgehammer_01", 9.5, (0, 0, 0), (0, 0, 0), par=h, base=True); A(h, lambda t: dict(rot=(0, 55 * (1 - ris(t, hit - .3, .12, sm)) + 25 - 105 * ris(t, hit - .13, .13, ei) + 20 * ris(t, hit + .05, .2), 0), loc=(9 * (1 - ris(t, hit - .5, .25)) + 16 * ris(t, hit + .06, .2, ei), 0, -5 * ris(t, hit + .06, .2, ei)), s=on(t, hit - .5)))
    G = photo(T + "tag.png", 8.6, at(540, 960, -2.2), (0, -5, -6)); A(G, lambda t: dict(loc=(0, 0, 0), rot=(0, 5 * sin(9 * (t - hit)) * math.exp(-4 * max(0, t - hit)), 0), s=ris(t, hit + .12, .28, back)))
@st(CUT[4] - 1e-4, CUT[5] - 1e-4)
def logo():                                                    # the real icon, big and alone
    g = empty(); A(g, lambda t: dict(rot=(0, 0, 0))); I = photo(T + "icon.png", 5.4, at(540, 860), (0, 0, 0), par=g); A(I, lambda t: dict(rot=(0, 0, -14 * (1 - ris(t, name - .06, .7, sm))), s=1))
    N = photo(T + "name.png", 8.2, at(540, 1330), par=g); A(N, lambda t: dict(loc=(0, 0, -9 * (1 - arr(t, w("opensky"), .3))), s=on(t, w("opensky") - .36)))
@st(CUT[5] - 1e-4, CUT[6] - 1e-4)
def downloads():                                               # the sentence is written, the folder opens
    out = lambda t: ris(t, ask - .16, .24, ei); g = empty(); T1 = (w("open"), w("my") + .2)
    for n, a, b in (("say0", 0, T1[0]), ("say1", T1[0], T1[1]), ("say2", T1[1], done - .03), ("done", done - .03, 99)): B = bar(n, 9.4 if n != "done" else 7.6, at(540, 640, -.8), (0, 0, 4), par=g); A(B.g, lambda t, a=a, b=b: dict(s=on(t, a, b) * (1 + .07 * bmp(t, a, .16))))
    D = obj("vintage_wooden_drawer_01", 8.9, at(540, 1545, 1.5), (13, 0, 0), par=g); A(D.g, lambda t: dict(rot=(0, 0, 14 - 10 * (t - say)), s=max(.001, ris(t, CUT[5] + .02, .4, back)))); inv = lambda o: sum((o.matrix_world @ v.co for v in o.data.vertices), Vector()) / len(o.data.vertices); bpy.context.view_layer.update()
    dr = [o for k, o in D.parts.items() if "_drawer0" in k[22:] and o.type == "MESH"]; cs = {o: inv(o) for o in dr}; up = max(c.z for c in cs.values()); pick = min((o for o in dr if cs[o].z > up - 1), key=lambda o: abs(cs[o].x - cs[dr[0]].x * 0)); A(pick, lambda t: dict(loc=(0, -3.0 * (ris(t, dl - .16, .22, sm) - ris(t, dl + .16, .26, sm)), 0)))
    S = screen(T + "win.png", 9.0, at(540, 1110, -5), (0, 0, -5), par=g); A(S.g, lambda t: dict(loc=(0, 2.1 * (1 - ris(t, dl + .09, .12, sm)), -1.5 * (1 - ris(t, dl - .02, .14, eo)) + .7 * bmp(t, dl + .02, .26)), rot=(-40 * (1 - ris(t, dl + .04, .34, sm)), 0, 3 * (t - dl)), s=on(t, dl - .02) * (.16 + .74 * ris(t, dl + .13, .32, back))))
    Q = piece(S, (.03, .19, .335, .56), up=.7, k=1.12, r=.3); A(Q.g, lambda t: dict(s=grow(ris(t, done, .2, back), .89)))
@st(CUT[6] - 1e-4, CUT[7] - 1e-4)
def shop():                                                    # real demo by the project: the page, the review, the answer
    a2 = finds + .04; g = empty()
    S = screen(T + "shop1.png", 9.8, at(540, 960), (0, 0, 5), par=g, crop=(0, .125, .995, .955), r=.3); A(S.g, lambda t: dict(loc=(0, 0, 20 * ris(t, a2 - .1, .26, ei)), rot=(0, 0, -5 * (t - ask))))
    C = screen(T + "shop1.png", 5.4, S.p(.40, .66, -.7), (0, 0, 0), r=.3, crop=(.215, .50, .525, .955), par=S.g); A(C.g, lambda t: dict(s=grow(arr(t, prod, .22), .56)))
    R = screen(T + "shop2.png", 9.8, at(540, 1130), (0, 0, -4), r=.3, par=g); A(R.g, lambda t: dict(loc=(0, 0, -18 * (1 - ris(t, a2 - .08, .34, back))), rot=(0, 0, 3 * (t - rev)), s=on(t, a2 - .1)))
    Q = screen(T + 'shop2.png', 9.7, R.p(.5, .66, -.8), (0, 0, 0), r=.3, crop=(.025, .435, .625, .70), par=R.g); A(Q.g, lambda t: dict(s=grow(arr(t, rev, .2), .6)))
    M = empty(at(0, 1180, -3.2), (6, 0, 0), par=g); L = obj("magnifying_glass_01", 7.4, (0, 0, -5.55), (0, 0, 0), par=M); ms = [x for x in L.parts.values() if x.type == "MESH"]; brass = matte("#b98a3c", .26, .95)
    for x in ms:
        for sl in x.material_slots: sl.material = lens() if "lense" in sl.material.name else brass
    A(M, lambda t: dict(loc=(3.2 + 4.6 * ris(t, rev - .12, tells - rev + .1, sm), 0, -14 * (1 - arr(t, rev - .02, .34)) - 16 * ris(t, tells - .06, .26, ei) + .35 * sin(9 * (t - rev))), rot=(0, 24 - 12 * ris(t, rev - .12, .7, sm), 0), s=on(t, rev - .45, tells + .25)))
    B = screen(T + "answer.png", 9.6, at(540, 740, -1.6), (0, 0, 3), r=.56, thick=.08, par=g); A(B.g, lambda t: dict(loc=(0, 0, 0), s=arr(t, tells + .1, .26)))
@st(CUT[7] - 1e-4, CUT[8] - 1e-4)
def pointers():                                                # two pointers, each goes its own way
    out = lambda t: 0; k = lambda t: t - own
    a = empty(at(330, 800, -1), (4, 0, 12)); arrow("#2f7bff", .062, a); A(a, lambda t: dict(loc=(1.1 * sin(3.2 * k(t)) - 13 * out(t), 0, .9 * math.cos(3.2 * k(t)) - .5), rot=(0, 4 * sin(5 * k(t)), 10 * sin(2.5 * k(t))), s=1 + .1 * bmp(t, w("blue"), .25)))
    b = empty(at(610, 1210, 0), (4, 0, -14)); arrow("#f3f4f6", .05, b, "#22252c"); A(b, lambda t: dict(loc=(12 * (1 - arr(t, w("keep"), .34)) - .9 * sin(2.6 * k(t)) + 13 * out(t), 0, .8 * sin(4 * k(t))), s=1 + .1 * bmp(t, w("yours"), .25)))
@st(CUT[8] - 1e-4, CUT[9] - 1e-4)
def asks_():                                                   # its real questions: send, pay, delete
    out = lambda t: 0; hold = lambda t: ris(t, asks - .1, .25, sm)
    for i, (n, a, x, z, r) in enumerate((("ask-send", sends, 540, 830, -4), ("ask-pay", buys, 560, 1050, 3), ("ask-delete", dels, 530, 1270, -2))):
        S = screen(T + n + ".png", 8.6, at(x, z, -i * .7), (0, r, 0), r=.62, thick=.08, sh=.65)
        A(S.g, lambda t, i=i, a=a: dict(loc=((-15, 15, 0)[i] * out(t), 0, -17 * ((1 - arr(t, a, .28)) if i else 0) - (18 * out(t) if i == 2 else 0) - (.4 * hold(t) if i == 2 else 0)), rot=(0, (2 * hold(t) if i == 2 else 0), 0), s=(1 + .1 * hold(t) if i == 2 else 1 - .12 * hold(t)) if i == 0 or t > a - .45 else 0))
        if i == 2: Q = piece(S, (.505, .50, .955, .73), up=.5, r=.5, k=1.12); A(Q.g, lambda t: dict(loc=(0, .3 * bmp(t, first + .06, .18), 0), s=grow(arr(t, asks + .06, .2), .89))); ink(S, .80, .64, asks, first + .06)
@st(CUT[9] - 1e-4, CUT[10] - 1e-4)
def systems():
    for i, (n, a, x, z, r) in enumerate((("oswin", win, 470, 690, -2), ("osmac", mac, 610, 1030, 3), ("oslin", lin, 480, 1372, -2))):
        S = screen(T + n + ".png", 8.2, at(x, z, -.5), (0, r, 0), r=.55, thick=.55, sh=.65)
        A(S.g, lambda t, i=i, a=a: dict(loc=((0, 15, -15)[i] * (1 - arr(t, a + .05, .3)), 0, 0), rot=(0, 0, 7 - 4 * ris(t, a - .1, 1.2, eo)), s=on(t, a - .34) if i else 1))
@st(CUT[10] - 1e-4, CUT[11] - 1e-4)
def local():                                                   # the same laptop again: the real setup page runs on it, the three checks come out
    B = lambda x0, y0, x1, y1: (x0 / 872, y0 / 782, x1 / 872, y1 / 782); g = empty(LAP0); A(g, lambda t: dict(rot=(13, 0, -6 + 7 * (t - runi)))); S = laptop(g, 9.3, "local", B(43, 99, 829, 749)); f = w("fully")
    C = screen(T + "local.png", 9.0, S.p((453.5 - 43) / 786, (444.5 - 99) / 650, -2.4), (0, 0, 0), r=.28, thick=.1, crop=B(121, 292, 786, 597), par=S.g); A(C.g, lambda t: dict(loc=(0, 2.0 * (1 - arr(t, f + .1, .3)), 0), s=grow(arr(t, f + .1, .3), .62) * (1 + .03 * bmp(t, w("own", 2) - .05, .25))))
@st(CUT[11] - 1e-4, CUT[12] - 1e-4)
def gpt():
    S = screen(T + "chatgpt.png", 9.2, at(540, 1010), (0, 0, -4), r=.34, thick=.16, crop=(201.5 / 872, 200.5 / 782, 669.5 / 872, 581 / 782)); A(S.g, lambda t: dict(rot=(0, 0, 4 * (t - orr))))
    Q = screen(T + 'chatgpt.png', 8.1, S.p((436 - 201.5) / 468, (464.5 - 200.5) / 380.5, -.5), (0, 0, 0), r=.49, crop=(244.5 / 872, 441.5 / 782, 627.5 / 872, 487.5 / 782), par=S.g); c = w("chatgpt"); A(Q.g, lambda t: dict(loc=(0, .3 * bmp(t, c + .3, .16), 0), s=grow(arr(t, c, .2), .93))); ink(S, .7, .68, c - .1, c + .3)
@st(CUT[12] - 1e-4, CUT[13] - 1e-4)
def extra():                                                   # caution sign, then the bill for the paid model
    out = lambda t: 0; f = at(330, 1400, .5); g = empty(f); obj("WetFloorSign_01", 8.0, (0, 0, 0), (8, 0, 24), par=g);
    A(g, lambda t: dict(loc=(2.0 * (1 - ris(t, paid - .25, .25, sm)), 0, 0), rot=(0, 5 * sin(26 * (t - one)) * math.exp(-7 * max(0, t - one)), 0)))
    R = screen(T + "r2.png", 4.9, at(745, 1010, -4.2), (0, 4, -6), r=.12, thick=.05, crop=(0, 0, 1, 1)); A(R.g, lambda t: dict(loc=(12 * (1 - arr(t, paid + .05, .3)) + 14 * out(t), 0, 0), rot=(0, 0, 4 * (t - paid)), s=1 + .1 * bmp(t, cost, .25)))
def ph(n, a, b):
    @st(a, b)
    def f():
        S = phone(T + n + ".png", 12.4, at(540, 1130), (0, 0, -7)); A(S.g, lambda t: dict(loc=(0, 0, 0), rot=(0, 1.5 * sin(1.6 * (t - com)), 7 * (t - com) / 2.8 * 1.6), s=1))
        if n == "p2": Q = screen(T + n + ".png", 7.0, S.p(.55, .27, -.8), (0, 0, 0), r=.4, crop=(.02, .205, .60, .325), par=S.g); A(Q.g, lambda t: dict(s=arr(t, word + .2, .2)))
        if n == "p3": Q = screen(T + n + ".png", 8.2, S.p(.5, .375, -1.), (0, 0, 0), r=.58, thick=.1, crop=(52 / 1179, 702 / 2557, 1008 / 1179, 1207 / 2557), par=S.g); A(Q.g, lambda t: dict(s=ris(t, send, .28, back) * (1 + .06 * bmp(t, real, .25))))
q = lambda x: round(x * 60) / 60 - 1e-4; ph("p1", CUT[13] - 1e-4, q(word - .04)); ph("p2", q(word - .04), q(send - .02)); ph("p3", q(send - .02), END + 1)
if __name__ == "__main__": run()
