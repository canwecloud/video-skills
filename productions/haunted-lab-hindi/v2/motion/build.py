"""HyperFrames composition for the haunted lab film: writes index.html (transparent 1080x1920 layer, 60 fps).
Words come from ../timeline.json, tracked points from ../anchors/*.json (scene.py all --dry). Render: see ../README.md"""
import json, os, re, math
D = os.path.dirname(os.path.abspath(__file__)); TL = json.load(open(D + "/../timeline.json")); SEG = {s["id"]: s for s in TL["segs"]}; E = TL["dur"]
AN = {}
for f in os.listdir(D + "/../anchors"): AN[f[:-5]] = {int(k): v for k, v in json.load(open(f"{D}/../anchors/{f}")).items()}
W = lambda s, w, n=0: [x for x in SEG[f"s{s}"]["words"] if x[0].startswith(w)][n][1]
ST = [s["start"] for s in TL["segs"]]; CUT = [0] + [x - .12 for x in ST[1:]] + [E]; PARTS = W(6, "नया") - .12
H, J, n_ = [], [], [0]
Y, C, R, G = "#FFC93C", "#6FE7FF", "#FF4B38", "#63F29A"
def px(shot, key, t):
    a = AN[shot]; i = min(max(int(t * 30), min(a)), max(a)); p = a[i].get(key); q = a.get(i + 1, a[i]).get(key, p); u = t * 30 - int(t * 30); return None if not p else ((p[0] + (q[0] - p[0]) * u) * 1080, (1 - p[1] - (q[1] - p[1]) * u) * 1920)
def clip(inner, a, b, style="", cls="", track=1):
    n_[0] += 1; i = f"e{n_[0]}"; b = min(b, E); H.append(f'<div id="{i}" class="clip {cls}" data-start="{a:.3f}" data-duration="{b - a:.3f}" data-track-index="{track}" style="{style}">{inner}</div>'); return "#" + i
js = lambda s: J.append(s)
def spans(s):
    o, on = [], False
    for p in re.split(r"(\*)", s):
        if p == "*": on = not on; continue
        o += [f'<span class="w{" k" if on else ""}">{w}</span>' for w in p.split(" ") if w]
    return " ".join(o)
def hero(lines, a, b, top=300, col=R, way="flip", hold=False):
    """big condensed title standing in real perspective. ways: flip (turns up), slam (falls from the camera), rise, drop"""
    i = clip("".join(f'<div class="hl" style="font-size:{z}px">{spans(s)}</div>' for s, z in lines), a, b, f"top:{top}px;--k:{col}", "hero", 2); T = f'"{i} .w"'
    fr = {"flip": "rotationX:-95,y:70,z:-180,opacity:0", "slam": "z:620,rotationZ:-5,opacity:0", "rise": "y:130,rotationY:-38,opacity:0", "drop": "y:-150,rotationX:80,opacity:0"}[way]
    d, e = {"flip": (.62, "expo.out"), "slam": (.30, "power4.in"), "rise": (.60, "expo.out"), "drop": (.50, "back.out(1.5)")}[way]
    if not hold: js(f'tl.fromTo({T},{{{fr}}},{{rotationX:0,rotationY:0,rotationZ:0,y:0,z:0,opacity:1,duration:{d},ease:"{e}",stagger:{.0 if way == "slam" else .075}}},{a:.3f});')
    if way == "slam": js(f'tl.fromTo("{i} .hl",{{x:0}},{{keyframes:[{{x:-16,y:9,duration:.033}},{{x:13,y:-8,duration:.033}},{{x:-7,y:4,duration:.033}},{{x:0,y:0,duration:.05}}],ease:"none"}},{a + .30:.3f});')
    if b < E - .5: js(f'tl.to({T},{{rotationX:80,y:-60,z:-120,opacity:0,duration:.24,ease:"power3.in",stagger:.02}},{b - .29:.3f});')
    return i
# ---------------------------------------------------------------- captions: one short group at a time, spoken word lit
REP = [(("उन्नीस", "hertz."), "19 Hz"), (("दो", "हज़ार", "छब्बीस"), "2026"), (("CanWe", "dot", "space."), "@canwe.space")]
def captions():
    L = []
    for s in TL["segs"]:
        ws, i, q = [], 0, s["words"]
        while i < len(q):
            h = next((r for r in REP if tuple(x[0] for x in q[i:i + len(r[0])]) == r[0]), None)
            if h: k = len(h[0]); ws.append([h[1], q[i][1], q[i + k - 1][2]]); i += k
            else: ws.append(list(q[i])); i += 1
        ph, cur = [], []
        for w in ws:
            cur.append(w)
            if re.search(r"[,.।!?…]$", w[0]): ph.append(cur); cur = []
        if cur: ph.append(cur)
        m = []
        for g in ph:                                            # a lone word joins its neighbour when they are spoken together
            if m and (len(g) == 1 or len(m[-1]) == 1) and g[0][1] - m[-1][-1][2] < .5 and len(m[-1]) + len(g) <= 4: m[-1] = m[-1] + g
            else: m.append(g)
        for g in m:
            n = max(1, math.ceil(len(g) / 4), math.ceil(len(" ".join(x[0] for x in g)) / 23)); z = len(g) / n; L += [g[round(z * j):round(z * (j + 1))] for j in range(n)]
    M = L
    for k, g in enumerate(M):
        a = max(0, g[0][1] - .10); b = min(M[k + 1][0][1] - .10 if k + 1 < len(M) else E - .40, g[-1][2] + .55)
        if MUTE and any(x <= g[0][1] < y for x, y in MUTE): continue
        i = clip("".join(f'<span class="cw">{re.sub(r"^(.*?)[,।]$", r"\1", w[0])}</span>' for w in g), a, b, "top:1475px" if CUT[1] <= g[0][1] < CUT[2] else "", "cap", 5)
        js(f'tl.fromTo("{i}",{{opacity:0,y:22,scale:.94}},{{opacity:1,y:0,scale:1,duration:.16,ease:"power3.out"}},{a:.3f});')
        for j, w in enumerate(g): js(f'tl.to("{i} .cw:nth-child({j + 1})",{{color:"{Y}",scale:1.05,duration:.07,ease:"power2.out"}},{max(a, w[1] - .03):.3f});tl.to("{i} .cw:nth-child({j + 1})",{{color:"#fff",scale:1,duration:.16,ease:"power1.out"}},{w[2] + .02:.3f});')
MUTE = [(W(6, "भूत") - .05, W(6, "नहीं") + .3), (W(9, "तो?") - .05, E)]
# ---------------------------------------------------------------- security camera look
def cctv(a, b, s0, cam="CAM 01"):
    i = clip(f'<div class="br tl"></div><div class="br tr"></div><div class="br bl"></div><div class="br brr"></div><div class="rec"><i></i>REC</div><div class="cam">{cam}</div>', a, b, "", "cctv", 3); t = a; k = 0
    while t < b - .01: js(f'tl.set("{i} .rec i",{{opacity:1}},{t:.3f});tl.set("{i} .rec i",{{opacity:.1}},{t + .55:.3f});'); u = min(b, t + 1); q = s0 + k; clip(f"02:{47 + q // 60:02d}:{q % 60:02d}", t, u, "", "clock", 4); t += 1; k += 1
def lock(shot, a, b, label):
    """brackets that find the figure and stay on it, jump by jump"""
    p = [(t, px(shot, "gt", t), px(shot, "gb", t)) for t in [a + k / 30 for k in range(int((b - a) * 30) + 1)]]; i = clip('<div class="bx"><b></b><b></b><b></b><b></b></div>', a, b, "left:0;top:0", "lock", 4); last = None
    for t, u, v in p:
        h = v[1] - u[1] + 90; w = h * .50; x, y = (u[0] + v[0]) / 2 - w / 2, u[1] - 50; q = (round(x), round(y), round(w), round(h))
        if last is None: js(f'tl.set("{i} .bx",{{x:{q[0]},y:{q[1]},width:{q[2]},height:{q[3]}}},{t:.3f});tl.fromTo("{i} .bx",{{scale:1.9,opacity:0}},{{scale:1,opacity:1,duration:.22,ease:"expo.out"}},{t:.3f});')
        elif q != last: js(f'tl.set("{i} .bx",{{x:{q[0]},y:{q[1]},width:{q[2]},height:{q[3]}}},{t:.3f});')
        last = q
    for k in range(4): js(f'tl.set("{i} b",{{borderColor:"#fff"}},{a + .25 + k * .14:.3f});tl.set("{i} b",{{borderColor:"{R}"}},{a + .32 + k * .14:.3f});')
# ---------------------------------------------------------------- labels tied to 3D points
def tag(shot, key, txt, a, b, lx, ly, col=C, side="r"):
    i = clip(f'<svg width="1080" height="1920"><line class="s" stroke="#000a" stroke-width="9"/><line class="m" stroke="{col}" stroke-width="4"/><circle r="10" fill="{col}"/><circle class="o" r="20" fill="none" stroke="{col}" stroke-width="3"/></svg><div class="tg" style="left:{lx}px;top:{ly}px;--c:{col};{"" if side == "r" else "transform-origin:100% 50%"}">{txt}</div>', a, b, "left:0;top:0", "tag", 3); N = int((b - a) * 30) + 1; ex = lx - 6 if side == "r" else lx + 250
    for k in range(N):
        t = a + k / 30; p = px(shot, key, t); g = 1 - (1 - min(1, k / 9)) ** 3; x2, y2 = p[0] + (ex - p[0]) * g, p[1] + (ly + 38 - p[1]) * g
        js(f'tl.set("{i} line",{{attr:{{x1:{p[0]:.1f},y1:{p[1]:.1f},x2:{x2:.1f},y2:{y2:.1f}}}}},{t:.3f});tl.set("{i} circle",{{attr:{{cx:{p[0]:.1f},cy:{p[1]:.1f}}}}},{t:.3f});')
    js(f'tl.fromTo("{i} .tg",{{opacity:0,rotationY:{-80 if side == "r" else 80},x:{-40 if side == "r" else 40}}},{{opacity:1,rotationY:0,x:0,duration:.42,ease:"expo.out"}},{a + .16:.3f});tl.to("{i}",{{opacity:0,duration:.14,ease:"power2.in"}},{b - .15:.3f});')
def sine(a, b, top, col, amp=70, period=150, k0=.15, t1=None, w=840, speed=900):
    """a sound wave running through a window; its height follows the story"""
    n = int((w + speed * (b - a)) / period) + 3; d = "M0 0" + "".join(f"q{period / 4} {-amp * 2 * (1 if m % 2 == 0 else -1)} {period / 2} 0" for m in range(n * 2))
    i = clip(f'<div class="win" style="width:{w}px;height:{amp * 2 + 60}px"><svg width="{n * period}" height="{amp * 2 + 60}"><g transform="translate(0 {amp + 30})"><path class="gl" d="{d}" stroke="{col}"/><path d="{d}" stroke="#fff"/></g></svg></div>', a, b, f"top:{top}px;left:{(1080 - w) // 2}px", "sine", 3)
    js(f'tl.fromTo("{i} svg",{{x:{-speed * (b - a):.0f}}},{{x:0,duration:{b - a:.3f},ease:"none"}},{a:.3f});tl.fromTo("{i}",{{scaleY:{k0},opacity:0}},{{scaleY:{k0},opacity:1,duration:.2}},{a:.3f});' + (f'tl.to("{i}",{{scaleY:1,duration:.7,ease:"power2.inOut"}},{t1:.3f});' if t1 else "") + f'tl.to("{i}",{{opacity:0,duration:.2}},{b - .21:.3f});'); return i
# ================================================================ the film
# 1 hook
c = CUT; k = W(1, "कोई"); cctv(0, c[1] - .02, 0); hero([("देर रात 2:47", 190)], 0, W(1, "फिर") - .08, top=345, col=Y, hold=True); hero([("*कोई* देख रहा था!", 190)], k - .02, c[1] - .02, top=345, way="slam"); lock("hook", W(1, "देख") - .06, c[1] - .02, "")
# 2 case
hero([("*सच्ची* कहानी", 200)], c[1] + .08, c[2] - .02, top=222, col=Y, way="drop"); i = clip("नाट्य रूपांतरण", c[1] + .45, c[2] - .02, "top:1085px", "note", 3); js(f'tl.fromTo("{i}",{{opacity:0,scale:.8}},{{opacity:1,scale:1,duration:.3,ease:"back.out(1.8)"}},{c[1] + .45:.3f});')
# 3 shape
hero([("एक *grey साया*", 200)], W(3, "grey") - .10, c[3] - .02, top=300, way="slam")
# 4 empty
hero([("कोई *नहीं!*", 250)], W(4, "कोई") - .06, c[4] - .02, top=300, way="flip")
# 5 blade
t = W(5, "अपने"); hero([("अपने आप *काँपी!*", 185)], t - .08, c[5] - .02, top=300, way="rise"); sine(W(5, "कसी") - .1, c[5] - .02, 1010, R, amp=60, period=110, k0=.06, t1=t - .1, w=760, speed=700)
# 6 fan
g, n, w = W(6, "भूत"), W(6, "नहीं"), W(6, "नया"); hero([("*भूत?*", 420)], g - .06, n - .10, top=280, way="flip"); hero([("*नहीं!*", 400)], n - .30, W(6, "lab") - .05, top=290, col=G, way="slam")
v, kn = W(6, "आवाज़"), W(6, "कान"); hero([("नया *पंखा*", 230)], w - .02, v - .62, top=296, col=Y, way="drop"); T0 = PARTS + .42; T1 = v - .52
tag("parts", "motor", "Motor", T0, T1, 760, 560); tag("parts", "rot", "पंखुड़ियाँ", T0 + .09, T1, 750, 880); tag("parts", "guard", "जाली", T0 + .18, T1, 130, 1040, side="l"); tag("parts", "coil", "Coil", T0 + .27, T1, 150, 640, col=Y, side="l")
# hearing scale: where the ear starts, and where this sound sits
a, b = v - .12, c[6] - .02; X = lambda f: 90 + 860 * math.log10(f / 5) / math.log10(20000 / 5)
tk = "".join(f'<div class="tk" style="left:{X(f) - 1:.0f}px;height:{h}px"></div>' for f, h in [(5, 22), (10, 22), (20, 44), (50, 22), (100, 22), (200, 22), (500, 22), (1000, 22), (2000, 22), (5000, 22), (10000, 22), (20000, 44)])
i = clip(f'<div class="bar"></div><div class="ear" style="left:{X(20):.0f}px;width:{X(20000) - X(20):.0f}px"></div>{tk}<div class="lb" style="left:{X(20):.0f}px;top:96px">20 Hz</div><div class="lb" style="left:{X(20000) - 190:.0f}px;top:96px;text-align:right;width:190px">20,000 Hz</div><div class="et" style="left:{X(20) + 90:.0f}px">कान यहाँ सुनते हैं</div><div class="mk"><div class="mt">19 Hz</div><div class="mp"></div></div>', a, b, "top:1000px;left:0", "ruler", 3)
js(f'tl.fromTo("{i}",{{opacity:0,rotationX:60,y:80}},{{opacity:1,rotationX:0,y:0,duration:.5,ease:"expo.out"}},{a:.3f});tl.fromTo("{i} .bar",{{scaleX:0}},{{scaleX:1,duration:.5,ease:"power3.inOut"}},{a:.3f});tl.fromTo("{i} .ear",{{scaleX:0}},{{scaleX:1,duration:.55,ease:"power3.inOut"}},{a + .25:.3f});tl.fromTo("{i} .mk",{{x:{X(2000):.0f},opacity:0}},{{x:{X(19) - 12:.0f},opacity:1,duration:.85,ease:"power4.inOut"}},{a + .45:.3f});tl.to("{i} .ear",{{opacity:.35,duration:.2}},{kn:.3f});tl.fromTo("{i} .mk",{{scale:1}},{{keyframes:[{{scale:1.25,duration:.12}},{{scale:1,duration:.25}}]}},{kn + .1:.3f});')
hero([("कान *नहीं* सुनते", 205)], kn - .08, b, top=300, way="flip")
# 7 wave
a, i0, f = W(7, "करीब"), W(7, "इसे"), W(7, "पंखे"); q = hero([("करीब *19 Hz*", 225)], a - .08, i0 - .06, top=296, col=Y, way="drop"); hero([("*INFRASOUND*", 236)], W(7, "infrasound") - .28, f - .08, top=296, col=C, way="flip")
sine(a - .05, f - .05, 1075, R, amp=46, period=230, k0=.35, t1=a + .2, w=760, speed=330); hero([("साया *गायब!*", 225)], W(7, "साया") - .10, c[7] - .02, top=296, col=G, way="rise")
p = px("wave", "peak", i0 + .2); tag("wave", "peak", "सबसे तेज़: desk पर", a + .75, f - .1, 590, 560, col=R)
# 8 test
p_, z = W(8, "पर"), W(8, "अभी"); hero([("2026 experiment", 180), ("सिर्फ़ *36 लोग*", 180)], W(8, "दो") - .08, W(8, "ऐसी") - .12, top=290, col=Y, way="rise"); hero([("Stress *बढ़ा*", 230)], W(8, "stress") - .08, p_ - .05, top=296, way="slam")
hero([("साया दिखता है?", 180)], W(8, "साया") - .05, z - .12, top=300, way="flip"); hero([("अभी *साबित नहीं*", 200)], z - .06, c[8] - .02, top=300, col=Y, way="drop")
# 9 end
fo, h, d = W(9, "follow"), W(9, "हाँ"), W(9, "डर"); cctv(c[8] + .02, W(9, "तो?") - .36, 13); cctv(W(9, "तो?") - .02, E - .34, 23); a, b = fo - .20, h - .22; pr = W(9, "करो") + .14
i = clip(f'<div class="fc"><div class="av">C</div><div class="nm">@canwe.space</div><div class="fb"><span class="f1">Follow</span><span class="f2">Following ✓</span></div></div><svg class="cu" width="90" height="110" viewBox="0 0 45 55"><path d="M4 3 L4 42 L14 33 L21 50 L29 47 L22 30 L36 29 Z" fill="#fff" stroke="#111" stroke-width="3" stroke-linejoin="round"/></svg>', a, b, "top:345px;left:110px", "foll", 3)
js(f'tl.fromTo("{i} .fc",{{rotationX:-75,y:140,z:-300,opacity:0}},{{rotationX:0,y:0,z:0,opacity:1,duration:.62,ease:"expo.out"}},{a:.3f});tl.fromTo("{i} .cu",{{x:760,y:420,opacity:0}},{{x:632,y:120,opacity:1,duration:{pr - a - .22:.3f},ease:"power3.out"}},{a + .15:.3f});tl.to("{i} .cu",{{scale:.82,duration:.07}},{pr - .04:.3f});tl.to("{i} .cu",{{scale:1,duration:.2}},{pr + .05:.3f});tl.to("{i} .fb",{{scale:.90,duration:.07}},{pr - .03:.3f});tl.to("{i} .fb",{{scale:1,backgroundColor:"{Y}",duration:.35,ease:"back.out(2.4)"}},{pr + .05:.3f});tl.set("{i} .f1",{{opacity:0}},{pr + .05:.3f});tl.set("{i} .f2",{{opacity:1}},{pr + .05:.3f});tl.to("{i}",{{opacity:0,y:-60,duration:.2,ease:"power2.in"}},{b - .21:.3f});')
hero([("पंखा *check* करना", 200)], W(9, "पंखा") - .08, W(9, "पर") - .06, top=345, col=Y, way="drop"); hero([("पंखा *बंद* हो…", 220)], W(9, "पंखा", 1) - .06, W(9, "तो?") - .36, top=345, way="flip"); hero([("*तो?*", 620)], W(9, "तो?") - .30, E - .34, top=330, way="slam")
captions()
CSS = """@font-face{font-family:Tk;font-weight:700;src:url(assets/fonts/teko-devanagari-700-normal.woff2);unicode-range:U+0900-097F,U+200C-200D,U+20B9,U+25CC}@font-face{font-family:Tk;font-weight:700;src:url(assets/fonts/teko-latin-700-normal.woff2);unicode-range:U+0000-00FF,U+2000-206F}
@font-face{font-family:Mk;font-weight:800;src:url(assets/fonts/mukta-devanagari-800-normal.woff2)}@font-face{font-family:Pp;font-weight:700;src:url(assets/fonts/poppins-latin-700-normal.woff2)}@font-face{font-family:Pp;font-weight:800;src:url(assets/fonts/poppins-latin-800-normal.woff2)}
*{margin:0;padding:0;box-sizing:border-box}html,body{width:1080px;height:1920px;overflow:hidden;background:transparent}#root{position:relative;width:1080px;height:1920px;color:#fff;font:800 72px/1.25 Pp,Mk,sans-serif}.clip{position:absolute}
.hero{left:0;width:1080px;text-align:center;perspective:900px;font-family:Tk,sans-serif;font-weight:700}.hl{line-height:.98;white-space:nowrap;transform-style:preserve-3d;padding:0 40px}.hl .w{display:inline-block;padding:.34em .09em .22em;margin:-.34em 0 -.22em;transform-origin:50% 100%;text-shadow:0 3px 0 #00000070,0 8px 30px #000c,0 0 70px #000a}.hl .k{color:var(--k)}
.cap{left:90px;width:900px;top:1235px;text-align:center;font-size:70px;line-height:1.22;text-shadow:0 0 4px #000,0 3px 8px #000d,0 6px 30px #000c}.cw{display:inline-block;margin:0 .19em;color:#fff}
.cctv{left:0;top:0;width:1080px;height:1920px;font:700 32px "Space Mono",monospace;text-shadow:0 2px 6px #000}.br{position:absolute;width:64px;height:64px;border:5px solid #e9fff2b8}.tl{left:56px;top:226px;border-right:0;border-bottom:0}.tr{right:56px;top:226px;border-left:0;border-bottom:0}.bl{left:56px;top:1420px;border-right:0;border-top:0}.brr{right:56px;top:1420px;border-left:0;border-top:0}.rec{position:absolute;left:84px;top:246px}.rec i{display:inline-block;width:24px;height:24px;border-radius:50%;background:#ff3b30;margin-right:14px;vertical-align:-2px}.cam{position:absolute;right:84px;top:246px}.clock{left:84px;top:1424px;font:700 34px "Space Mono",monospace;text-shadow:0 2px 6px #000}
.bx{position:absolute;left:0;top:0;transform-origin:50% 50%}.bx b{position:absolute;width:34%;height:16%;border:7px solid #FF4B38;filter:drop-shadow(0 0 10px #ff3b30aa)}.bx b:nth-child(1){left:0;top:0;border-right:0;border-bottom:0}.bx b:nth-child(2){right:0;top:0;border-left:0;border-bottom:0}.bx b:nth-child(3){left:0;bottom:0;border-right:0;border-top:0}.bx b:nth-child(4){right:0;bottom:0;border-left:0;border-top:0}
.note{left:390px;width:300px;text-align:center;background:#14100ae8;border-radius:34px;padding:8px 0;font-size:38px;line-height:1.4}.tag{width:1080px;height:1920px;perspective:800px}.tag svg{position:absolute;left:0;top:0;overflow:visible}.tg{position:absolute;min-width:250px;text-align:center;background:#04121bdd;border:3px solid var(--c);border-radius:12px;padding:6px 20px;font-size:44px;line-height:1.3;white-space:nowrap;transform-origin:0 50%}
.sine{transform-origin:50% 50%}.win{overflow:hidden;-webkit-mask:linear-gradient(90deg,#0000,#000 18%,#000 82%,#0000)}.sine path{fill:none;stroke-width:7;stroke-linejoin:round}.sine .gl{stroke-width:22;opacity:.42}
.ruler{width:1080px;height:200px;perspective:900px}.ruler::before{content:"";position:absolute;left:46px;right:46px;top:-96px;height:258px;border-radius:30px;background:#050b10d9;border:2px solid #ffffff22}.bar{position:absolute;left:90px;width:860px;top:60px;height:10px;border-radius:5px;background:#ffffff66;transform-origin:0 50%}.ear{position:absolute;top:50px;height:30px;border-radius:8px;background:#63F29A;transform-origin:0 50%;box-shadow:0 0 30px #63f29a80}.tk{position:absolute;top:44px;width:4px;background:#fffc}.lb{position:absolute;font-size:34px;text-shadow:0 2px 8px #000}.et{position:absolute;top:-16px;font-size:42px;color:#63F29A;text-shadow:0 2px 8px #000}.mk{position:absolute;left:0;top:-42px;width:0;transform-origin:0 100%}.mt{position:absolute;left:-85px;width:170px;text-align:center;top:-30px;background:#FF4B38;border-radius:14px;font-size:46px;line-height:1.35}.mp{position:absolute;left:-16px;top:38px;border:16px solid transparent;border-top:44px solid #FF4B38}
.foll{width:860px;height:420px;perspective:1000px}.fc{position:absolute;left:0;top:0;width:860px;height:210px;border-radius:40px;background:#0b1116ee;border:3px solid #ffffff30;box-shadow:0 30px 80px #000b}.av{position:absolute;left:34px;top:42px;width:124px;height:124px;border-radius:50%;background:linear-gradient(140deg,#6FE7FF,#2a6bff);text-align:center;font-size:76px;line-height:124px;color:#04121b}.nm{position:absolute;left:184px;top:22px;font-size:50px}.fb{position:absolute;left:184px;top:104px;width:360px;height:80px;border-radius:40px;background:#fff;color:#0b0b0b;font-size:40px;line-height:80px;text-align:center}.fb span{position:absolute;inset:0}.f2{opacity:0}.cu{position:absolute;left:0;top:0;filter:drop-shadow(0 8px 14px #000a)}
"""
def page(H): return f'<!doctype html>\n<html lang="hi"><head><meta charset="UTF-8"><meta name="viewport" content="width=1080,height=1920"><title>The haunted lab: motion layer</title><script src="assets/gsap.min.js"></script><style>{CSS}</style></head>\n<body><div id="root" data-composition-id="main" data-start="0" data-duration="{E:.3f}" data-width="1080" data-height="1920" data-motion-blur="on" data-motion-blur-shutter="200">\n' + "\n".join(H) + '\n</div><script>\nwindow.__timelines=window.__timelines||{};const tl=gsap.timeline({paused:true});\n' + "\n".join(J) + '\nwindow.__timelines["main"]=tl;\n</script></body></html>\n'
import subprocess
open(D + "/index.html", "w", encoding="utf-8").write(page(H)); m = json.loads(subprocess.run(["node", "-e", """const{chromium}=require("playwright");(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:1080,height:1920}});await p.goto("file://"+process.argv[1]);await p.evaluate(()=>Promise.all([...document.fonts].map(f=>f.load())));console.log(JSON.stringify(await p.evaluate(()=>[...document.querySelectorAll(".hl")].map(h=>{const s=document.createElement("span");s.className="hl";s.style.cssText="padding:0;position:absolute;visibility:hidden;white-space:nowrap;font-family:Tk;font-weight:700;font-size:"+h.style.fontSize;s.innerHTML=h.innerHTML;h.parentNode.append(s);const w=s.offsetWidth;s.remove();return[parseFloat(h.style.fontSize),w]}))));await b.close()})()""", D + "/index.html"], capture_output=True, text=True, check=True).stdout); k = 0
for j, h in enumerate(H):
    def f(x):
        global k
        z, w = m[k]; k += 1; return f'class="hl" style="font-size:{z * min(1, 930 / w):.0f}px"'
    H[j] = re.sub(r'class="hl" style="font-size:\d+px"', f, h)
open(D + "/index.html", "w", encoding="utf-8").write(page(H))
json.dump({"$schema": "https://hyperframes.heygen.com/schema/hyperframes.json"}, open(D + "/hyperframes.json", "w")); json.dump({"id": "haunted-lab", "name": "haunted-lab"}, open(D + "/meta.json", "w")); print(len(H), "clips", len(J), "timeline lines")
