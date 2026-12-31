"""Opensky in the DAN look: real screens and scanned things on near-black. KIT = folder of the dan-video-designer skill (not in this repository)."""
import os, sys, json; H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.environ["KIT"] + "/scripts"); from kit import *
import kit; from kit import _mesh
T = H + "/tex/"; W = json.load(open(H + "/words.json")); END = 26.7
w = lambda s, n=1: [q["start"] for q in W if "".join(c for c in q["text"].lower() if c.isalnum()) == s][n - 1]
arr = lambda t, a, d=.3, e=back: ris(t, a - d - .06, d, e)            # finished just before the word
sin, pi = math.sin, math.pi; bmp = lambda t, a, d=.2: sin(pi * cl((t - a) / d)); on = lambda t, a, b=99: 1 if a <= t < b else 0
talk, uses, sky, needs, pro, this, free, name = w("you"), w("uses"), w("openai"), w("it", 2), w("pro"), w("this", 2), w("free"), w("its", 1)
say, dl, done, ask, prod, finds, rev, tells, own, before = w("say"), w("downloads"), w("done"), w("ask"), w("product"), w("finds"), w("reviews"), w("tells"), w("it", 4), w("before")
sends, buys, dels, asks, first, win, mac, lin, runi, orr, one, paid, cost, com, word, send, real = (w(*q) for q in (("sends",), ("buys",), ("deletes",), ("asks",), ("first",), ("windows",), ("mac",), ("linux",), ("run",), ("or", 2), ("one", 2), ("paid",), ("cost",), ("comment",), ("sky",), ("send",), ("real",)))
def bar(png, wd, loc, tilt=(0, 0, 0), par=None): i = image(T + png + ".png"); return screen(T + png + ".png", wd, loc, tilt, r=wd * i.size[1] / i.size[0] / 2, thick=.06, sh=.6, par=par)
def ink(S, u, v, a, b, off=(3, 0, -4)):                       # a cursor that comes, presses at b
    C = photo(T + "cur.png", .95, S.p(u, v, -1.0), par=S.g); A(C, lambda t: dict(loc=tuple(o * (1 - ris(t, a, b - a - .05, sm)) for o in off), s=(1 - .18 * bmp(t, b, .16)) if t > a else 0)); return C
P0 = [(0, 0), (0, -76), (18, -59), (30, -86), (43, -80), (31, -54), (56, -54)]
def arrow(col, k, par, edge="#ffffff"):                        # a solid pointer; own simple model
    def pr(pts, y0, y1, m, bv): n = len(pts); o = _mesh([(x * k, y0, z * k) for x, z in pts] + [(x * k, y1, z * k) for x, z in pts], [tuple(range(n))[::-1], tuple(range(n, 2 * n))] + [(i, (i + 1) % n, (i + 1) % n + n, i + n) for i in range(n)], m, par); b = o.modifiers.new("b", "BEVEL"); b.width = bv; b.segments = 3; return o
    big = [(-5, 12), (-5, -88), (15.5, -68), (27, -94.5), (51.5, -83), (39, -57.5), (70, -57.5)]; pr(big, .25, .75, matte(edge, .5), .05); pr(P0, 0, .4, matte(col, .4), .06)

@st(0, talk + .12)
def bills():                                                   # one bill, then the next, then the next
    out = lambda t: ris(t, talk - .2, .26, ei)
    for i, (n, a) in enumerate((("b1", -1), (("b2"), w("hundred") + .06), ("b3", w("month") + .02))):
        S = screen(T + n + ".png", 7.7, at(500 + 40 * i, 850 + 175 * i, -i * .5), (0, (-3, 2.5, -1.5)[i], -4), r=.1, sh=.6)
        A(S.g, lambda t, i=i, a=a: dict(loc=((-14, 15, -13)[i] * out(t), 0, -15 * (1 - arr(t, a, .26)) - (.12 * bmp(t, w("month") - .03, .2) if i < 2 else 0)), rot=(0, (-25, 30, -20)[i] * out(t) + .8 * t * (1 if i == 0 else 0), 0), s=(1 + (.45 * (1 - ris(t, 0, .2, ei)) if i == 0 else 0)) if t >= a - .34 else 0))
@st(talk - .15, sky + .1)
def desk():                                                    # the real app: it listens, then works in the sheet by itself
    g = empty(); A(g, lambda t: dict(loc=(0, 0, -21 * (1 - ris(t, talk - .14, .3, back))), rot=(0, 0, 3 - 2.2 * (t - talk)))); up = ris
    S = screen(T + "desk2.png", 9.7, at(540, 1040), (0, 0, 0), par=g); q = uses - .1
    B = bar("listen", 8.2, S.p(.5, .16, -1.2), par=S.g); A(B.g, lambda t: dict(loc=(0, 0, .06 * sin(t * 22)), s=ris(t, talk + .12, .25, back) * on(t, 0, q) + 0))
    C = bar("reading", 7.6, S.p(.5, .06, -1.2), par=S.g); A(C.g, lambda t: dict(s=on(t, q) * (1 + .12 * bmp(t, q, .2))))
    R = piece(S, (.075, .466, .915, .551), up=.6, k=1.08); A(R.g, lambda t: dict(s=ris(t, uses + .42, .2, back)))
    p = empty(S.p(.70, .53, -1.5), par=S.g); arrow("#2f7bff", .028, p); A(p, lambda t: dict(loc=(6 * (1 - ris(t, q, .5, sm)), 0, -6 * (1 - ris(t, q, .5, sm))), s=(1 - .15 * bmp(t, uses + .4, .2)) * on(t, q)))
@st(sky - .1, needs + .1)
def dive():                                                    # a computer under a parachute
    g = empty(at(540, 1000)); sw = lambda t: 7 * sin(3.4 * (t - sky)); A(g, lambda t: dict(loc=(.5 * sin(3.4 * (t - sky)), 0, 0 - 20 * (1 - ris(t, sky - .1, .42, back)) - 1.3 * (t - sky) + 1 - 22 * ris(t, needs - .16, .24, ei)), rot=(0, sw(t), 0)))
    col = [matte(c, .7) for c in ("#e5342b", "#f4f1ea", "#ff9f1c", "#f4f1ea")]; n = 12; R = 4.1
    for i in range(n):
        V, F = [], []
        for a in range(9):
            for b in range(5): ph = rad(82) * a / 8; th = 2 * pi * (i + b / 4) / n; r = R * sin(ph) * (1 + .035 * sin(pi * b / 4) * a / 8); V.append((r * math.cos(th), r * sin(th), R * .78 * math.cos(ph) + .9))
        F = [(a * 5 + b, a * 5 + b + 1, a * 5 + b + 6, a * 5 + b + 5) for a in range(8) for b in range(4)]; o = _mesh(V, F, col[i % 4], g, smooth=True); o.rotation_euler = (rad(-14), 0, 0); o.modifiers.new("t", "SOLIDIFY").thickness = .05
        e0 = Matrix.Rotation(rad(-14), 4, "X") @ Vector((R * .99 * math.cos(2 * pi * i / n), R * .99 * sin(2 * pi * i / n), R * .78 * math.cos(rad(82)) + .9)); e1 = Vector((.9 * math.cos(2 * pi * i / n), .5, -4.0)); d = e1 - e0; c = _mesh([(x * .022, y * .022, z) for z in (0, d.length) for x, y in ((1, 0), (0, 1), (-1, 0), (0, -1))], [(j, (j + 1) % 4, (j + 1) % 4 + 4, j + 4) for j in range(4)], matte("#d9d6cf"), g); c.location = e0; c.rotation_mode = "QUATERNION"; c.rotation_quaternion = d.to_track_quat("Z", "Y")
    obj("classic_laptop", 4.6, (0, 0, -6.3), (14, 0, 24), par=g)
@st(needs - .1, name + .02)
def till():                                                    # it rings up $100; then the hammer comes down
    f = at(540, 1500); g = empty(f); obj("CashRegister_01", 6.5, (0, 0, 0), (12, 0, 24), par=g); hit = free
    A(g, lambda t: dict(loc=(0, 0, -16 * (1 - ris(t, needs - .1, .32, back)) - 17 * ris(t, hit + .1, .24, ei)), rot=(0, -9 * ris(t, hit, .1), 0), s=(1 + .16 * ris(t, hit, .06), 1, 1 - .42 * ris(t, hit, .06))))
    R = screen(T + "r1.png", 3.9, at(540, 690, 1.2), (0, 3, 0), r=.03, thick=.02, sh=.4); A(R.g, lambda t: dict(loc=(13 * ris(t, hit, .22), 0, -4.5 * (1 - ris(t, pro - .28, .34)) - 3 * ris(t, hit, .22)), rot=(0, 60 * ris(t, hit, .3), 0), s=on(t, pro - .28)))
    h = empty(at(1130, 1010, -4)); obj("sledgehammer_01", 9.5, (0, 0, 0), (0, 0, 0), par=h, base=True); A(h, lambda t: dict(rot=(0, 55 * (1 - ris(t, hit - .3, .12, sm)) + 25 - 105 * ris(t, hit - .13, .13, ei) + 20 * ris(t, hit + .05, .2), 0), loc=(9 * (1 - ris(t, hit - .5, .25)) + 16 * ris(t, hit + .06, .2, ei), 0, -5 * ris(t, hit + .06, .2, ei)), s=on(t, hit - .5)))
    G = photo(T + "tag.png", 8.6, at(540, 960, -2.2), (0, -5, -6)); A(G, lambda t: dict(loc=(0, 0, 0), rot=(0, 5 * sin(9 * (t - hit)) * math.exp(-4 * max(0, t - hit)), 0), s=ris(t, hit + .12, .28, back) * (1 - ris(t, name - .1, .11, ei))))
@st(name - .08, say + .1)
def logo():                                                    # the real icon, big and alone
    g = empty(); A(g, lambda t: dict(loc=(0, 0, 18 * ris(t, say - .16, .24, ei)), rot=(0, 0, 0))); I = photo(T + "icon.png", 5.4, at(540, 860), (0, 0, 0), par=g); A(I, lambda t: dict(rot=(0, 0, 90 * (1 - ris(t, name - .06, .4, back))), s=ris(t, name - .08, .3, back)))
    N = photo(T + "name.png", 8.2, at(540, 1330), par=g); A(N, lambda t: dict(loc=(0, 0, -9 * (1 - arr(t, w("opensky"), .3))), s=on(t, w("opensky") - .36)))
@st(say - .12, ask + .1)
def downloads():                                               # the sentence is written, the folder opens
    out = lambda t: ris(t, ask - .16, .24, ei); g = empty(); A(g, lambda t: dict(loc=(-16 * out(t), 0, 0), rot=(0, -8 * out(t), 0))); T1 = (w("open"), w("my") + .2)
    for n, a, b in (("say0", 0, T1[0]), ("say1", T1[0], T1[1]), ("say2", T1[1], done - .03), ("done", done - .03, 99)): B = bar(n, 9.4 if n != "done" else 7.6, at(540, 640, -.8), (0, 0, 4), par=g); A(B.g, lambda t, a=a, b=b: dict(loc=(0, 0, -16 * (1 - ris(t, say - .1, .3, back))), s=on(t, a, b) * (1 + .07 * bmp(t, a, .16))))
    S = screen(T + "win.png", 9.0, at(540, 1130), (0, 0, -5), par=g); A(S.g, lambda t: dict(loc=(0, 0, -17 * (1 - ris(t, dl + .06, .34, back))), rot=(0, 0, 3 * (t - dl)), s=on(t, dl)))
    Q = piece(S, (.03, .19, .335, .56), up=.7, k=1.12); A(Q.g, lambda t: dict(s=ris(t, done, .2, back)))
@st(ask - .12, own + .1)
def shop():                                                    # real demo by the project: the page, the review, the answer
    a2 = finds + .04; g = empty(); A(g, lambda t: dict(loc=(0, 0, 21 * ris(t, own - .18, .26, ei))))
    S = screen(T + "shop1.png", 9.8, at(540, 960), (0, 0, 5), par=g, crop=(0, .125, .995, .955)); A(S.g, lambda t: dict(loc=(16 * (1 - ris(t, ask - .12, .3, back)), 0, 20 * ris(t, a2 - .1, .26, ei)), rot=(0, 0, -5 * (t - ask))))
    C = screen(T + "shop1.png", 5.4, S.p(.40, .66, -.7), (0, 0, 0), crop=(.215, .50, .525, .955), par=S.g); A(C.g, lambda t: dict(s=arr(t, prod, .22)))
    R = screen(T + "shop2.png", 9.8, at(540, 1130), (0, 0, -4), par=g); A(R.g, lambda t: dict(loc=(0, 0, -18 * (1 - ris(t, a2 - .08, .34, back))), rot=(0, 0, 3 * (t - rev)), s=on(t, a2 - .1)))
    Q = screen(T + 'shop2.png', 9.7, R.p(.5, .66, -.8), (0, 0, 0), crop=(.025, .435, .625, .70), par=R.g); A(Q.g, lambda t: dict(s=arr(t, rev, .2)))
    B = screen(T + "answer.png", 9.6, at(540, 740, -1.6), (0, 0, 3), r=.56, thick=.08, par=g); A(B.g, lambda t: dict(loc=(0, 0, 0), s=arr(t, tells + .1, .26)))
@st(own - .1, before + .08)
def pointers():                                                # two pointers, each goes its own way
    out = lambda t: ris(t, before - .16, .22, ei); k = lambda t: t - own
    a = empty(at(330, 800, -1), (4, 0, 12)); arrow("#2f7bff", .062, a); A(a, lambda t: dict(loc=(-11 * (1 - ris(t, own - .1, .34, back)) + 1.1 * sin(3.2 * k(t)) - 13 * out(t), 0, .9 * math.cos(3.2 * k(t)) - .5), rot=(0, 4 * sin(5 * k(t)), 10 * sin(2.5 * k(t))), s=1 + .1 * bmp(t, w("blue"), .25)))
    b = empty(at(610, 1210, 0), (4, 0, -14)); arrow("#f3f4f6", .05, b, "#22252c"); A(b, lambda t: dict(loc=(12 * (1 - arr(t, w("keep"), .34)) - .9 * sin(2.6 * k(t)) + 13 * out(t), 0, .8 * sin(4 * k(t))), s=1 + .1 * bmp(t, w("yours"), .25)))
@st(before - .1, win + .08)
def asks_():                                                   # its real questions: send, pay, delete
    out = lambda t: ris(t, win - .16, .24, ei); hold = lambda t: ris(t, asks - .1, .25, sm)
    for i, (n, a, x, z, r) in enumerate((("ask-send", sends, 540, 830, -4), ("ask-pay", buys, 560, 1050, 3), ("ask-delete", dels, 530, 1270, -2))):
        S = screen(T + n + ".png", 8.6, at(x, z, -i * .7), (0, r, 0), r=.62, thick=.08, sh=.65)
        A(S.g, lambda t, i=i, a=a: dict(loc=((-15, 15, 0)[i] * out(t), 0, -17 * (1 - arr(t, a if i else a - .1, .28)) - (18 * out(t) if i == 2 else 0) - (.4 * hold(t) if i == 2 else 0)), rot=(0, (2 * hold(t) if i == 2 else 0), 0), s=(1 + .1 * hold(t) if i == 2 else 1 - .12 * hold(t)) if t > a - .45 else 0))
        if i == 2: Q = piece(S, (.505, .50, .955, .73), up=.5, r=.5, k=1.12); A(Q.g, lambda t: dict(loc=(0, .3 * bmp(t, first + .06, .18), 0), s=arr(t, asks + .06, .2))); ink(S, .80, .64, asks, first + .06)
@st(win - .1, runi + .1)
def systems():
    out = lambda t: ris(t, runi - .18, .24, ei)
    for i, (n, l, a, x, z) in enumerate((("win", "lw", win, 320, 740), ("mac", "lm", mac, 760, 1050), ("linux", "ll", lin, 320, 1360))):
        S = screen(T + {"win": "winpc"}.get(n, n) + ".png", 5.6, at(x, z, -i * .8), (0, (-4, 3, -2)[i], 0), crop=(0, .38, 1, 1) if i == 0 else (0, 0, 1, .62)); A(S.g, lambda t, i=i, a=a: dict(loc=((-14, 14, -14)[i] * out(t), 0, -17 * (1 - arr(t, a + .05, .28))), s=on(t, a - .4)))
        L = photo(T + l + ".png", 3.3, S.p(1.33 if i != 1 else -.30, .5, -.6), par=S.g); A(L, lambda t, a=a: dict(s=arr(t, a + .12, .18)))
@st(runi - .1, orr + .1)
def local():                                                   # the real setup page: private, one download
    S = screen(T + "local.png", 9.9, at(540, 1010), (0, 0, 5), crop=(.04, .1, .96, .97)); A(S.g, lambda t: dict(loc=(0, 0, -20 * (1 - ris(t, runi - .1, .32, back)) + 22 * ris(t, orr - .14, .24, ei)), rot=(0, 0, -5 * (t - runi))))
    Q = screen(T + "local.png", 8.6, S.p(.42, .15, -.7), (0, 0, 0), crop=(.1, .185, .74, .35), par=S.g); A(Q.g, lambda t: dict(s=arr(t, w("own", 2), .22)))
    R = screen(T + "local.png", 9.6, S.p(.5, .66, -.9), (0, 0, 0), crop=(.12, .575, .93, .735), par=S.g); A(R.g, lambda t: dict(s=arr(t, w("fully") + .08, .22)))
@st(orr - .1, one + .1)
def gpt():
    S = screen(T + "chatgpt.png", 9.2, at(540, 1010), (0, 0, -4), r=.4, crop=(.232, .262, .768, .738)); A(S.g, lambda t: dict(loc=(0, 0, -20 * (1 - ris(t, orr - .08, .32, back)) - 22 * ris(t, one - .16, .24, ei)), rot=(0, 0, 4 * (t - orr))))
    Q = screen(T + 'chatgpt.png', 8.0, S.p(.5, .695, -.5), (0, 0, 0), r=.45, crop=(.28, .564, .72, .624), par=S.g); c = w("chatgpt"); A(Q.g, lambda t: dict(loc=(0, .3 * bmp(t, c + .3, .16), 0), s=arr(t, c, .2))); ink(S, .7, .68, c - .1, c + .3)
@st(one - .1, com + .1)
def extra():                                                   # caution sign, then the bill for the paid model
    out = lambda t: ris(t, com - .16, .24, ei); f = at(330, 1400, .5); g = empty(f); obj("WetFloorSign_01", 8.0, (0, 0, 0), (8, 0, 24), par=g); shadow((0, 0, -.45), 5, par=g)
    A(g, lambda t: dict(loc=(2.0 * (1 - ris(t, paid - .25, .25, sm)), 0, -17 * (1 - ris(t, one - .1, .32, back)) - 18 * out(t)), rot=(0, 5 * sin(26 * (t - one)) * math.exp(-7 * max(0, t - one)), 0)))
    R = screen(T + "r2.png", 5.6, at(730, 1010, -1.2), (0, 4, -6), r=.03, thick=.02, crop=(0, 0, 1, 1)); A(R.g, lambda t: dict(loc=(12 * (1 - arr(t, paid + .05, .3)) + 14 * out(t), 0, 0), rot=(0, 0, 4 * (t - paid)), s=1 + .1 * bmp(t, cost, .25)))
def ph(n, a, b):
    @st(a, b)
    def f():
        S = phone(T + n + ".png", 12.4, at(540, 1130), (0, 0, -7)); A(S.g, lambda t: dict(loc=(0, 0, -20 * (1 - ris(t, com - .1, .36, back))), rot=(0, 1.5 * sin(1.6 * (t - com)), 7 * (t - com) / 2.8 * 1.6), s=1))
        if n == "p2": Q = screen(T + n + ".png", 7.0, S.p(.55, .27, -.8), (0, 0, 0), r=.35, crop=(.02, .205, .60, .325), par=S.g); A(Q.g, lambda t: dict(s=arr(t, word + .2, .2)))
        if n == "p3": Q = screen(T + n + ".png", 8.2, S.p(.5, .375, -1.), (0, 0, 0), r=.5, crop=(.03, .265, .87, .47), par=S.g); A(Q.g, lambda t: dict(s=ris(t, send, .28, back) * (1 + .06 * bmp(t, real, .25))))
ph("p1", com - .12, word - .04); ph("p2", word - .04, send - .02); ph("p3", send - .02, END + 1)
if __name__ == "__main__": run()
