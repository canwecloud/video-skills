"""Shot list + per-frame pose solver. apply(t) puts the whole scene in its state at time t (seconds)."""
import bpy, math, json, os
import numpy as np
from mathutils import Vector, Matrix
import build as B
from build import O, D, X, EYE, LP_V, LP_N, UP_V, UP_N

HERE = os.path.dirname(os.path.abspath(__file__))
TIMING = json.load(open(os.path.join(HERE, '..', 'audio', 'timing.json')))
LS = [x['start'] for x in TIMING]          # line start times
END = TIMING[-1]['end'] + 0.9


def V(*a):
    return Vector(a)


def ss(u, a, b):
    if b <= a:
        return 1.0 if u >= b else 0.0
    x = min(max((u - a) / (b - a), 0.0), 1.0)
    return x * x * (3 - 2 * x)


def K(u, keys):
    """Smooth piecewise interpolation through (time, value) keys."""
    if u <= keys[0][0]:
        return keys[0][1]
    for (a, va), (b, vb) in zip(keys, keys[1:]):
        if u <= b:
            f = ss(u, a, b)
            return va + (vb - va) * f
    return keys[-1][1]


def rz(deg):
    return Matrix.Rotation(math.radians(deg), 4, 'Z')


# ----------------------------------------------------------------------------- sea height
class Sea:
    def __init__(self):
        self.idx = None

    def update(self, t):
        O['ocean_mod'].time = 1.0 + t * 0.55
        O['water_noise'].inputs['W'].default_value = t * 0.35
        dg = bpy.context.evaluated_depsgraph_get()
        dg.update()
        ob = O['ocean'].evaluated_get(dg)
        me = ob.data
        n = len(me.vertices)
        co = np.empty(n * 3, dtype=np.float32)
        me.vertices.foreach_get('co', co)
        co = co.reshape(-1, 3)
        if self.idx is None:
            xs = np.unique(np.round(co[:, 0], 3))
            ys = np.unique(np.round(co[:, 1], 3))
            self.x0, self.y0 = xs[0], ys[0]
            self.ox, self.oy = O['ocean'].location.x, O['ocean'].location.y
            self.dx = (xs[-1] - xs[0]) / (len(xs) - 1)
            self.dy = (ys[-1] - ys[0]) / (len(ys) - 1)
            self.nx, self.ny = len(xs), len(ys)
            ix = np.rint((co[:, 0] - self.x0) / self.dx).astype(int)
            iy = np.rint((co[:, 1] - self.y0) / self.dy).astype(int)
            self.ix, self.iy = ix, iy
        self.z = np.zeros((self.nx, self.ny), dtype=np.float32)
        self.z[self.ix, self.iy] = co[:, 2]

    def h(self, x, y):
        x, y = x - self.ox, y - self.oy
        fx = min(max((x - self.x0) / self.dx, 0), self.nx - 1.001)
        fy = min(max((y - self.y0) / self.dy, 0), self.ny - 1.001)
        i, j = int(fx), int(fy)
        a, b = fx - i, fy - j
        z = self.z
        return float(z[i, j] * (1 - a) * (1 - b) + z[i + 1, j] * a * (1 - b) + z[i, j + 1] * (1 - a) * b + z[i + 1, j + 1] * a * b)

    def harr(self, xs, ys):
        xs, ys = xs - self.ox, ys - self.oy
        fx = np.clip((xs - self.x0) / self.dx, 0, self.nx - 1.001)
        fy = np.clip((ys - self.y0) / self.dy, 0, self.ny - 1.001)
        i, j = fx.astype(int), fy.astype(int)
        a, b = fx - i, fy - j
        z = self.z
        return z[i, j] * (1 - a) * (1 - b) + z[i + 1, j] * a * (1 - b) + z[i, j + 1] * (1 - a) * b + z[i + 1, j + 1] * a * b


SEA = Sea()


# ----------------------------------------------------------------------------- anchors (boat-local hand targets)
def frame(fwd, up):
    y = Vector(fwd).normalized()
    z = Vector(up).normalized()
    x = y.cross(z).normalized()
    z = x.cross(y)
    return Matrix((x, y, z)).transposed()


def wheel_anchor(st, clock):
    a = math.radians(clock + st['wheel'])
    r = LP_V * math.cos(a) + X * math.sin(a)
    pos = B.WHEEL_HUB + r * B.WHEEL_R
    return pos, (-LP_N * 0.8 + r * 0.6), (r * 0.8 + LP_N * 0.6), 'grip'


def knob_pos(st):
    th = math.radians(st['thr'])
    return B.THR_PIVOT + V(0, -math.sin(th), math.cos(th)) * B.THR_LEN


def flap_lip(st):
    th = math.radians(st['flap'])
    # flap local: lip at (0,-0.07,0.004) rotated about X by th, in the upper-panel frame
    ly, lz = -0.072 * math.cos(th) - 0.004 * math.sin(th), -0.072 * math.sin(th) + 0.004 * math.cos(th)
    return B.UP_O + X * (-0.30 + 0.055) + UP_V * (0.022 + ly) + UP_N * (0.036 + lz)


def anchor(name, st):
    """-> (contact position, fingers direction, back-of-hand direction, default pose)"""
    if name == 'wheelL':
        return wheel_anchor(st, -52)
    if name == 'wheelR':
        return wheel_anchor(st, 52)
    if name == 'knob':
        return knob_pos(st) + V(0, 0.0, 0.03), V(0, 1, -0.25), V(0, 0.25, 1), 'grip'
    if name in ('mob', 'mob_hover'):
        p = B.UP_O + X * 0.235 + UP_V * -0.012 + UP_N * (0.033 - 0.008 * st['mob'])
        if name == 'mob_hover':
            p = p + UP_N * 0.07 + V(0, 0, 0.02)
        return p, (-UP_N + V(-0.15, 0, -0.25)), (UP_V + UP_N * 0.3), 'point'
    if name in ('distress', 'distress_hover'):
        p = B.UP_O + X * (-0.30 + 0.055) + UP_V * -0.012 + UP_N * (0.046 - 0.006 * st['distress'])
        if name == 'distress_hover':
            p = p + UP_N * 0.06 + V(0, 0, -0.01)
        return p, (-UP_N + V(0.2, 0, 0.15)), (UP_V * 0.6 + UP_N * 0.5 + V(-0.4, 0, 0)), 'point'
    if name == 'flap':
        return flap_lip(st) + UP_N * -0.004, (-UP_N * 0.6 + UP_V * 0.8 + V(0.15, 0, 0)), (UP_N + UP_V * -0.3 + V(-0.3, 0, 0)), 'point'
    if name == 'key':
        a = math.radians(st['key'])
        up = -X * math.cos(a) - LP_V * math.sin(a)
        return B.KEY_POS + LP_N * 0.035, (-LP_N + V(0.2, 0, 0)), up + LP_N * 0.25, 'pinch'
    if name == 'mic_clip':
        return B.MIC_POS + LP_N * 0.02, (-LP_N + V(0.3, 0, 0)), (LP_V + V(-0.5, 0, 0)), 'grip'
    if name == 'mic_face':
        return st['eye'] + st['camR'] @ V(-0.02, -0.045, -0.30), st['camR'] @ V(1, 0.12, 0.1), st['camR'] @ V(0.1, 0.25, -1), 'grip'
    if name == 'ring_m':
        return B.RING_POS + V(0.0, 0, 0.20), V(-1, 0, -0.5), V(-0.5, 0, 1), 'grip'
    if name == 'ring_up':
        return V(-0.72, 0.38, D + 1.12), V(-0.6, 0.5, 0.2), V(0.3, -0.3, 1), 'grip'
    if name == 'ring_back':
        return V(-0.50, 0.52, D + 1.20), V(0.2, 1, 0.3), V(0.6, -0.2, 0.8), 'grip'
    if name == 'ring_rel':
        return V(-0.82, -0.25, D + 1.22), V(-0.7, -0.75, 0.25), V(0.2, 0.3, 1), 'open'
    if name in ('kneeL', 'kneeR'):
        s = -1 if name[-1] == 'L' else 1
        return V(0.15 * s, 0.20, D + 0.72), V(0.08 * -s, 1, -0.12), V(0, 0.12, 1), 'flat'
    if name == 'reach_back':
        return st['eye'] + st['camR'] @ V(-0.19, -0.31, -0.50), st['camR'] @ V(0.10, 0.30, -1), st['camR'] @ V(0.3, 1, 0.2), 'open'
    if name in ('ladL', 'ladR'):
        s = -1 if name[-1] == 'L' else 1
        th = math.radians(st['ladder'])
        d = V(0, -math.sin(th), math.cos(th))
        p = B.LADDER_HINGE + d * 0.93 + X * 0.17 * s
        return p, V(0, -1, -0.5) , V(0.25 * s, -0.4, 1), 'grip'
    if name in ('ladL_off', 'ladR_off'):
        s = -1 if name[-1] == 'L' else 1
        return B.LADDER_HINGE + V(0.22 * s, 0.25, 0.70), V(0, -1, -0.4), V(0, -0.4, 1), 'open'
    if name == 'help':      # hand held out to the captain
        return V(-0.55, -2.80, D + 0.95), V(-0.2, -1, -0.3), V(-0.9, 0.1, 0.3), 'open'
    raise KeyError(name)


def track(u, keys):
    """keys: [(time, anchor, [pose])] -> (anchorA, anchorB, blend, pose)."""
    if u <= keys[0][0]:
        k = keys[0]
        return (k[1], k[1], 0.0, k[2] if len(k) > 2 else None)
    for a, b in zip(keys, keys[1:]):
        if u <= b[0]:
            f = ss(u, a[0], b[0])
            pa = a[2] if len(a) > 2 else None
            pb = b[2] if len(b) > 2 else None
            return (a[1], b[1], f, (pa, pb))
    k = keys[-1]
    return (k[1], k[1], 0.0, k[2] if len(k) > 2 else None)


def resolve_hand(tr, st):
    a, b, f, pose = tr
    pa, fa, ua, da = anchor(a, st)
    if a == b:
        return pa, fa.normalized(), ua.normalized(), (pose if isinstance(pose, str) else da)
    pb, fb, ub, db = anchor(b, st)
    posea = (pose[0] if pose and pose[0] else da)
    poseb = (pose[1] if pose and pose[1] else db)
    p = pa.lerp(pb, f)
    # lift the hand a little mid-move so it travels in an arc, not through the dash
    p = p + (V(0, -0.5, 0.6) * 0.07) * math.sin(math.pi * f) * min((pb - pa).length / 0.3, 1.0)
    fw = fa.normalized().lerp(fb.normalized(), f).normalized()
    up = ua.normalized().lerp(ub.normalized(), f).normalized()
    if f < 0.25:
        ps = posea
    elif f < 0.8:
        ps = 'open' if poseb in ('grip', 'pinch') else poseb
    else:
        ps = poseb
    return p, fw, up, ps


# ----------------------------------------------------------------------------- figure poses (local, facing +Y)
def ik(S, W, a, b, pole):
    d = W - S
    L = d.length
    if L > (a + b) * 0.999:
        W = S + d * ((a + b) * 0.999 / L)
        d = W - S
        L = d.length
    dn = d / L
    x = (a * a - b * b + L * L) / (2 * L)
    h = math.sqrt(max(a * a - x * x, 0.0))
    pv = pole - dn * pole.dot(dn)
    if pv.length < 1e-5:
        pv = V(0, 0, -1)
    return S + dn * x + pv.normalized() * h, W


def pose_swim(t, wave=1.0, ring=False):
    j = {}
    j['pelvis'] = V(0, -0.08, -0.72)
    j['neck'] = V(0, 0, -0.03 if not ring else 0.10)
    j['head'] = j['neck'] + V(0, 0.02, 0.20)
    lift = 0.13 if ring else 0.0
    for s, sx in (('L', -1), ('R', 1)):
        j['sh' + s] = V(0.19 * sx, 0, -0.07 + lift)
        j['hip' + s] = V(0.09 * sx, -0.08, -0.74)
        j['knee' + s] = V(0.12 * sx, 0.05, -1.12)
        j['foot' + s] = V(0.12 * sx, -0.1, -1.5)
    w = math.sin(t * 9.0)
    if wave > 0:
        j['elL'] = V(-0.36, 0.02, 0.14 + lift)
        j['haL'] = V(-0.36 + 0.17 * w * wave, 0.04, 0.50 + lift)
    else:
        j['elL'] = V(-0.36, 0.16, 0.02 + lift)
        j['haL'] = V(-0.22, 0.36, 0.06 + lift)
    if ring:
        j['elR'] = V(0.36, 0.16, 0.02 + lift)
        j['haR'] = V(0.22, 0.36, 0.06 + lift)
    else:
        j['elR'] = V(0.40, 0.10, -0.10)
        j['haR'] = V(0.52 + 0.06 * math.cos(t * 6), 0.26, 0.0)
    return j


def pose_stand(thumb=0.0, reach=None):
    j = {'pelvis': V(0, 0, 0.94), 'neck': V(0, 0, 1.46)}
    j['head'] = V(0, 0.01, 1.66)
    for s, sx in (('L', -1), ('R', 1)):
        j['sh' + s] = V(0.20 * sx, 0, 1.40)
        j['hip' + s] = V(0.09 * sx, 0, 0.92)
        j['knee' + s] = V(0.10 * sx, 0.03, 0.50)
        j['foot' + s] = V(0.10 * sx, 0.04, 0.04)
        j['el' + s] = V(0.27 * sx, -0.02, 1.12)
        j['ha' + s] = V(0.27 * sx, 0.06, 0.86)
    if thumb:
        j['elR'] = V(0.27, 0.0, 1.12).lerp(V(0.30, 0.14, 1.16), thumb)
        j['haR'] = V(0.27, 0.06, 0.86).lerp(V(0.27, 0.36, 1.34), thumb)
        j['thumbR'] = j['haR'] + V(0, 0, 0.075)
    if reach is not None:
        j['elR'], j['haR'] = ik(j['shR'], reach, 0.30, 0.28, V(0.5, 0, -1))
    return j


def pose_climb(k):
    """k 0..1: from hanging on the ladder in the water to standing on the top rung. Local origin = ladder hinge,
    facing +Y (towards the boat)."""
    up = -0.95 + 0.95 * k
    j = {'pelvis': V(0, -0.20, up + 0.15), 'neck': V(0, -0.10 + 0.04 * k, up + 0.66)}
    j['head'] = j['neck'] + V(0, 0.03, 0.20)
    for s, sx in (('L', -1), ('R', 1)):
        j['sh' + s] = j['neck'] + V(0.20 * sx, 0, -0.06)
        j['hip' + s] = j['pelvis'] + V(0.09 * sx, 0, -0.02)
        j['foot' + s] = V(0.10 * sx, -0.06, up - 0.62 + (0.22 if s == 'R' else 0.0))
        j['knee' + s], _ = ik(j['hip' + s], j['foot' + s] + V(0, 0, 0.05), 0.42, 0.42, V(0, 1, 0.2))
        grab = V(0.17 * sx, 0.02, min(up + 0.95, 0.42) if s == 'L' else min(up + 1.15, 0.50))
        j['el' + s], j['ha' + s] = ik(j['sh' + s], grab, 0.30, 0.28, V(sx, -0.4, -0.6))
    return j


def pose_seat(st):
    j = {'pelvis': V(0, -0.10, D + 0.70), 'neck': V(0, -0.04, D + 1.14), 'head': V(0, 0.0, D + 1.31)}
    for s, sx in (('L', -1), ('R', 1)):
        j['sh' + s] = V(0.19 * sx, -0.03, D + 1.08)
        j['hip' + s] = V(0.10 * sx, -0.06, D + 0.66)
        j['knee' + s] = V(0.15 * sx, 0.37, D + 0.60)
        j['foot' + s] = V(0.15 * sx, 0.40, D + 0.05)
    return j


def set_figure(name, j, M4, parts=None):
    f = O[name]
    f['root'].matrix_world = M4
    L = f['limbs']
    P = B.place_limb
    P(L['torso'], j['pelvis'] + (j['neck'] - j['pelvis']) * 0.25, j['neck'] - (j['neck'] - j['pelvis']) * 0.12)
    P(L['hips'], j['pelvis'] + V(0, 0, -0.02), j['pelvis'] + (j['neck'] - j['pelvis']) * 0.2)
    for s in ('L', 'R'):
        P(L['uarm' + s], j['sh' + s], j['el' + s])
        P(L['farm' + s], j['el' + s], j['ha' + s])
        P(L['thigh' + s], j['hip' + s], j['knee' + s])
        P(L['shin' + s], j['knee' + s], j['foot' + s] + V(0, -0.03, 0.05))
        f['hand' + s].matrix_basis = Matrix.Translation(j['ha' + s])
        d = (j['knee' + s] - j['foot' + s])
        f['foot' + s].matrix_basis = Matrix.Translation(j['foot' + s] + V(0, 0.05, 0))
        th = j.get('thumb' + s)
        f['thumb' + s].matrix_basis = Matrix.Translation(th) if th is not None else Matrix.Translation(j['ha' + s]) @ Matrix.Scale(0.3, 4)
    hy = j.get('headyaw', 0.0)
    f['head'].matrix_basis = Matrix.Translation(j['head']) @ rz(hy) @ Matrix.Rotation(math.radians(j.get('headpitch', 0)), 4, 'X')


def show(o, vis):
    o.hide_render = not vis
    for c in o.children_recursive:
        c.hide_render = not vis


def show_figure(name, mode):
    """mode: 'all' | 'none' | 'legs' (first-person: only what you'd see looking down)"""
    f = O[name]
    for k, lm in f['limbs'].items():
        v = mode == 'all' or (mode == 'legs' and k[:5] in ('thigh', 'shin'))
        for o in lm:
            if o is not None:
                o.hide_render = not v
    for k in ('handL', 'handR', 'thumbL', 'thumbR'):
        f[k].hide_render = mode != 'all'
    for k in ('footL', 'footR'):
        f[k].hide_render = mode == 'none'
    show(f['head'], mode == 'all')


# ----------------------------------------------------------------------------- shots
def default_state():
    return dict(
        boat=(0.0, 0.0, 0.0), speed=0.0, roll=0.0, pitch=0.0, steer=0.0, engine=True,
        thr=0.0, wheel=0.0, flap=0.0, distress=0.0, glow=0.0, mob=0.0, saved=0.0, key=0.0, ladder=6.0,
        mic='clip', ring=('mount',), sent=False,
        cam=('fp', 0, -25, 0, V(0, 0, 0), 15.5),
        L=track(0, [(0, 'wheelL')]), R=track(0, [(0, 'wheelR')]),
        hero='seat', hero_pos=None, heroreach=None,
        cap=dict(mode='swim', pos=(-2.2, -2.0), yaw=0.0, wave=1.0),
        foam=[], sig=None, other=None, lean=0.0, fpstand=False,
    )


CAP0 = (-2.4, -2.0)          # where he went in
RINGW = (-4.0, 9.0)          # where the ring ends up
BOAT_SLOW = (0.0, 26.0)      # roughly where the boat has slowed down


def fpcam(u, yaw, pitch, lens=15.5, off=None, roll=0.0):
    return ('fp', yaw, pitch, roll, off if off is not None else V(0, 0, 0), lens)


def s_fall(u, d, st):                                   # 0  OUT  "If the captain falls overboard, you're driving now."
    by = -2.0 + 11.0 * u
    st.update(boat=(0, by, 0), speed=11, thr=-32)
    f = ss(u, -0.30, 0.42)
    start = V(-1.25, -3.4, 1.15)
    p = start.lerp(V(CAP0[0], CAP0[1], 0.0), f)
    p.z = 1.15 + 0.5 * math.sin(f * math.pi) * 0.6 - 1.15 * f * f
    st['cap'] = dict(mode='fall' if u < 0.42 else 'swim', pos=(p.x, p.y), z=p.z if u < 0.42 else None,
                     yaw=20, wave=1.0 if u > 1.0 else 0.0, tumble=f, dunk=0.25 * (1 - ss(u, 0.42, 1.0)) if u >= 0.42 else 0)
    if 0.36 < u < 1.5:
        st['foam'].append(('splash', CAP0, 1.0 - ss(u, 0.5, 1.5), u - 0.36))
    tgt = V(-1.3, CAP0[1] + 1.0 + min(11 * u, 9.0) * 0.42, 0.9)
    st['cam'] = ('out', V(-5.4, -8.0 + 0.25 * u, 1.7), tgt, 22, 0)


def s_lookback(u, d, st):                               # 1  FP   "You might think: jump in after him."
    by = 2.0 + 7.0 * u
    st.update(boat=(2.6, by, 0), speed=11, thr=-32)
    st['cam'] = fpcam(u, K(u, [(0, 146), (0.5, 160)]), -9, 20, V(-0.10, -0.02, 0.05))
    st['L'] = track(u, [(0.0, 'wheelL'), (0.55, 'reach_back', 'open')])
    st['cap'] = dict(mode='swim', pos=CAP0, yaw=0, wave=1.0)


def s_nobody(u, d, st):                                 # 2  OUT  "But it won't, because nobody's driving."
    by = 7.0 + 11.0 * u
    st.update(boat=(0.6, by, -4), speed=11, thr=-32, hero='swim', hero_pos=(-0.7, -2.6))
    st['cap'] = dict(mode='swim', pos=CAP0, yaw=-6, wave=0.6)
    st['foam'].append(('splash', (-0.7, -2.6), 0.6, 0.6 + u))
    st['cam'] = ('out', V(-1.9, -7.2, 1.55), V(-0.6, 4 + 3.5 * u, 0.9), 24, 0)


def s_racing(u, d, st):                                 # 3  OUT  "You're still racing away."
    by = 30.0 + 11.0 * u
    st.update(boat=(0, by, 0), speed=11, thr=-32)
    st['cam'] = ('out', V(7.5, by + 7.5 - 1.5 * u, 1.9), V(0, by + 0.2, 0.9), 26, 0)
    st['cap'] = dict(mode='swim', pos=CAP0, yaw=0, wave=1.0)


def s_throttle(u, d, st):                               # 4  FP   "Pull the throttle lever back to the middle."
    pull = ss(u, 0.95, 1.55)
    v = 11 - 8.5 * ss(u, 1.0, 2.1)
    st.update(boat=(0, 40 + 11 * u - 4.2 * ss(u, 1.0, 2.1) * (u - 1.0), 0), speed=v, thr=-32 + 32 * pull)
    st['cam'] = fpcam(u, K(u, [(0, -6), (0.5, -17)]), K(u, [(0, -24), (0.5, -31)]), 15.5, V(0.03, 0.0, 0))
    st['R'] = track(u, [(0.0, 'wheelR'), (0.50, 'knob', 'grip')])
    st['pitch'] = -1.5 * math.sin(math.pi * ss(u, 1.0, 1.8))


def s_slows(u, d, st):                                  # 5-6 OUT "It slows. But he's already hard to see."
    by = 22.0 + 3.0 * u - 1.0 * ss(u, 0, 2.5) * u
    st.update(boat=(0, by, 0), speed=2.5 - 1.3 * ss(u, 0, 2), thr=0)
    st['cap'] = dict(mode='swim', pos=CAP0, yaw=0, wave=1.0)
    cy = by + 8.5
    st['cam'] = ('out', V(3.4 - 0.5 * u, cy, 2.3 + 0.25 * u), V(-0.9, by - 6, 0.6), K(u, [(0.6, 24), (2.2, 30)]), 0)


def s_throw(u, d, st):                                  # 7  FP   "Throw him the orange ring."
    st.update(boat=(0, 26, 0), speed=1.0, thr=0, lean=0.26)
    st['cam'] = fpcam(u, K(u, [(0, 62), (0.55, 74), (1.0, 118), (1.5, 126)]), K(u, [(0, -20), (0.6, -12), (1.2, -9)]), 15.5,
                      V(-0.24, 0.02, -0.02))
    st['L'] = track(u, [(0.0, 'ring_up'), (0.22, 'ring_m', 'grip'), (0.42, 'ring_m', 'grip'), (0.72, 'ring_back', 'grip'),
                        (1.0, 'ring_rel', 'open'), (1.5, 'ring_rel', 'open')])
    if u < 0.30:
        st['ring'] = ('mount',)
    elif u < 0.96:
        st['ring'] = ('hand', 'L')
    else:
        f = (u - 0.96) / 0.75
        p0 = V(-0.95, -0.35, D + 1.25)
        p1 = V(-5.5, -9.5, 0.0)
        p = p0.lerp(p1, f)
        p.z = p0.z + 2.6 * f - 4.1 * f * f
        st['ring'] = ('boat', p, f * 300)
    st['cap'] = dict(mode='swim', pos=(-5.0, 13.5), yaw=0, wave=1.0)


def s_floats(u, d, st):                                 # 8  OUT  "It floats and marks the spot."
    st.update(boat=(0, 26, 0), speed=0.8, thr=0)
    st['ring'] = ('world', RINGW, 8 * math.sin(u * 5))
    cx = K(u, [(0, RINGW[0] - 1.9), (1.5, RINGW[0] - 0.75)])
    cyy = K(u, [(0, RINGW[1] - 2.6), (1.5, RINGW[1] - 0.85)])
    st['cap'] = dict(mode='swim', pos=(cx, cyy), yaw=-35, wave=0.0, paddle=True, look=150)
    if u < 0.9:
        st['foam'].append(('splash', RINGW, 0.7 * (1 - ss(u, 0.1, 0.9)), u + 0.3))
    st['cam'] = ('out', V(RINGW[0] - 3.3, RINGW[1] - 4.6, 1.35), V(RINGW[0] + 0.5, RINGW[1] + 2.5, 0.45), 26, 0)


CAPR = dict(mode='ring', pos=RINGW, yaw=0, wave=1.0)


def s_turnback(u, d, st):                               # 9  OUT  "But you have to turn back."
    by = 27 + 1.2 * u
    st.update(boat=(0, by, 0), speed=1.2, thr=-8)
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR, yaw=0)
    st['cam'] = ('out', V(-9.5 + 0.4 * u, 1.5, 4.6), V(-1.2, 19, 0.4), 22, 0)


def s_wrong_wheel(u, d, st):                            # 10 FP   "So you spin the wheel away from him."
    w = 85 * ss(u, 0.45, 1.35)
    hd = -14 * ss(u, 0.6, 2.0)
    st.update(boat=(0.5 * ss(u, 0.6, 2) * u, 29 + 3 * u, hd), speed=3.5, thr=-14, wheel=w, steer=w * 0.3,
              roll=5 * ss(u, 0.6, 1.6))
    st['cam'] = fpcam(u, K(u, [(0, 0), (1.2, -5)]), -37, 15.5)
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR)


def demo(u, st, sign):
    """Top view at the moment of the fall: which way does the stern go?"""
    hd = sign * 30 * ss(u, 0.1, 2.2)
    # pivot roughly a third back from the bow: the stern skids outwards
    piv = V(0, 1.6 + 0.45 * u, 0)
    c = piv + (rz(hd) @ V(0, -1.6, 0))
    st.update(boat=(c.x, c.y, hd), speed=3.2, thr=-14, wheel=-sign * 85, steer=-sign * 28, roll=-sign * 4)
    st['cap'] = dict(mode='swim', pos=(-3.3, -2.5), yaw=30, wave=1.0)
    st['ring'] = ('mount',)
    st['cam'] = ('out', V(-7.2, -7.4, 7.6 - 0.2 * u), V(-0.9, 0.2, 0.2), 22, 0)


def s_wrong(u, d, st):                                  # 11-12 OUT "Wrong. That swings the propeller at him."
    demo(u, st, -1)
    st['foam'].append(('splash', (-3.3, -2.5), 0.5 * ss(u, 1.2, 2.2), u))


def s_right_wheel(u, d, st):                            # 13 FP   "Turn the wheel toward his side."
    w = 85 - 170 * ss(u, 0.35, 1.25)
    hd = -14 + 30 * ss(u, 0.7, 2.2)
    st.update(boat=(0, 32 + 3 * u, hd), speed=3.5, thr=-14, wheel=w, steer=w * 0.3, roll=5 - 10 * ss(u, 0.5, 1.5))
    st['cam'] = fpcam(u, K(u, [(0, -5), (1.2, 6)]), -37, 15.5)
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR)


def s_clear(u, d, st):                                  # 14 OUT  "The stern swings clear."
    demo(u, st, +1)


def s_waves(u, d, st):                                  # 15 OUT  "But the waves keep hiding him."
    st.update(boat=(1.5, 30, 150), speed=2.0, thr=-10, wheel=-40)
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR, yaw=180, wave=1.0, sink=0.22 + 0.16 * math.sin(u * 4.0))
    st['cam'] = ('out', V(RINGW[0] + 3.5 + 0.3 * u, RINGW[1] + 17.0, 0.55), V(RINGW[0], RINGW[1], 0.35), 55, 0)


def s_mob(u, d, st):                                    # 16 FP   "Press the button marked M O B."
    press = ss(u, 1.02, 1.12) - ss(u, 1.35, 1.5)
    st.update(boat=(2, 31, 170), speed=1.5, thr=-8, mob=press, saved=1.0 if u > 1.1 else 0.0)
    st['cam'] = fpcam(u, K(u, [(0, 0), (0.6, -8)]), K(u, [(0, -28), (0.6, -21)]), 15.5, V(0.02, 0.05, 0))
    st['R'] = track(u, [(0.0, 'wheelR'), (0.62, 'mob_hover', 'point'), (0.98, 'mob_hover', 'point'), (1.10, 'mob', 'point'),
                        (1.40, 'mob', 'point'), (1.65, 'mob_hover', 'point')])
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR)


def s_screen(u, d, st):                                 # 17 FP   "The screen saves his exact position."
    st.update(boat=(2, 30, 172), speed=1.5, thr=-8, saved=1.0)
    st['cam'] = fpcam(u, K(u, [(0, 1), (2, -1)]), -23, 27, V(0.0, K(u, [(0, 0.20), (2.0, 0.26)]), -0.07))
    st['R'] = track(u, [(0.0, 'mob_hover', 'point'), (0.9, 'wheelR', 'grip')])
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR)


def s_alone(u, d, st):                                  # 18 OUT  "But nobody knows you need help."
    st.update(boat=(2, 24, 180), speed=0.6, thr=0)
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR, yaw=0)
    st['cam'] = ('out', V(24 - 1.0 * u, -22, 17 + 1.2 * u), V(0, 22, 0), 20, 0)


def s_flap(u, d, st):                                   # 19 FP   "On the radio, lift the red flap."
    fl = -112 * ss(u, 1.12, 1.55)
    st.update(boat=(2, 24, 180), speed=0.4, thr=0, flap=fl)
    st['cam'] = fpcam(u, K(u, [(0, 4), (0.5, 19)]), K(u, [(0, -26), (0.5, -21)]), 15.5, V(-0.04, 0.06, 0))
    st['L'] = track(u, [(0.0, 'wheelL'), (0.55, 'flap', 'point'), (1.6, 'flap', 'point'), (1.95, 'distress_hover', 'point')])
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR)


def s_hold(u, d, st):                                   # 20 FP   "Hold the button for five seconds."
    pr = ss(u, 0.22, 0.34)
    st.update(boat=(2, 24, 180), speed=0.3, thr=0, flap=-112, distress=pr,
              glow=(1.0 if (u > 0.34 and int((u - 0.34) * 5) % 2 == 0) else 0.0), sent=u > 1.5)
    st['cam'] = fpcam(u, 16, -27, 26, V(-0.10, K(u, [(0, 0.20), (1.9, 0.25)]), -0.06))
    st['L'] = track(u, [(0.0, 'distress_hover', 'point'), (0.34, 'distress', 'point')])
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR)


def s_signal(u, d, st):                                 # 21 OUT  "It sends your position to every boat."
    st.update(boat=(2, 24, 180), speed=0.3, thr=0, flap=-112, sent=True)
    st['sig'] = [max(0.0, (u + 0.15 - 0.55 * i)) * 34 for i in range(3)]
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR)
    st['cam'] = ('out', V(30, -18 - 2 * u, 20 + 1.5 * u), V(0, 26, 0), 19, 0)
    st['other'] = (V(62, 108, 0), 200)


def s_noword(u, d, st):                                 # 22 OUT  "Without a single word."
    st.update(boat=(2, 24, 180), speed=0.3, thr=0, flap=-112, sent=True)
    st['sig'] = [max(0.0, (u + 2.2 - 0.55 * i)) * 34 for i in range(3)]
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR)
    hd = 200 + 22 * ss(u, 0.2, 1.4)
    st['other'] = (V(62, 108 - 3 * u, 0), hd)
    st['cam'] = ('out', V(71.5, 124 - 0.8 * u, 4.2), V(40, 74, 0.5), 30, 0)


def s_mayday(u, d, st):                                 # 23 FP   "Then say Mayday on channel sixteen."
    st.update(boat=(2, 24, 180), speed=0.3, thr=0, flap=-112, sent=True)
    st['cam'] = fpcam(u, K(u, [(0, 16), (0.45, 12), (1.1, 3)]), K(u, [(0, -27), (0.45, -24), (1.1, -16)]), 15.5, V(-0.02, 0.04, 0))
    st['L'] = track(u, [(0.0, 'distress_hover', 'point'), (0.42, 'mic_clip', 'grip'), (0.55, 'mic_clip', 'grip'), (1.10, 'mic_face', 'grip')])
    st['mic'] = 'clip' if u < 0.5 else 'L'
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR)


APP = (-2.6, -22.0)       # approach start, downwind (south) of him; wind blows from +Y


def s_approach(u, d, st):                               # 24 OUT  "Now steer back, nose into the wind."
    by = RINGW[1] - 17.0 + 3.0 * u
    st.update(boat=(RINGW[0] + 1.55, by, K(u, [(0, -9), (1.6, 0)])), speed=3.0, thr=-12, wheel=K(u, [(0, 30), (1.6, 0)]), sent=True, flap=-112)
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR, yaw=180)
    st['cam'] = ('out', V(RINGW[0] + 5.5, by - 9.5, 5.6 - 0.2 * u), V(RINGW[0] + 0.6, by + 8.0, 0.2), 23, 0)


def s_neutral(u, d, st):                                # 25 FP   "Click the throttle into neutral."
    th = -14 + 14 * ss(u, 1.05, 1.22)
    st.update(boat=(RINGW[0] + 1.55, RINGW[1] - 8.0 + 2.6 * u - 0.5 * ss(u, 1.1, 1.9) * (u - 1.1), 0), speed=2.6 - 1.6 * ss(u, 1.1, 1.9), thr=th,
              sent=True, flap=-112)
    st['cam'] = fpcam(u, K(u, [(0, -4), (0.5, -17)]), K(u, [(0, -22), (0.5, -31)]), 15.5, V(0.03, 0, 0))
    st['R'] = track(u, [(0.0, 'wheelR'), (0.50, 'knob', 'grip')])
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR, yaw=180)


def s_coast(u, d, st):                                  # 26 OUT  "The boat coasts up to him."
    by = RINGW[1] - 4.2 + 2.1 * u - 0.55 * u * u
    st.update(boat=(RINGW[0] + 1.55, by, 0), speed=1.2 - 0.6 * u, thr=0, sent=True, flap=-112)
    st['ring'] = ('cap',)
    st['cap'] = dict(CAPR, yaw=-60, wave=0.0)
    st['cam'] = ('out', V(RINGW[0] - 5.2, RINGW[1] - 3.2 + 0.3 * u, 1.25), V(RINGW[0] + 1.0, RINGW[1] - 1.0 + 0.5 * u, 0.6), 24, 0)


BOAT_END = (RINGW[0] + 1.55, RINGW[1] - 2.3)


def s_prop(u, d, st):                                   # 27 OUT  "But the propeller is still dangerous."
    st.update(boat=(BOAT_END[0], BOAT_END[1], 0), speed=0.0, thr=0, sent=True, flap=-112, churn=1.0)
    cp = (BOAT_END[0] - 1.35, BOAT_END[1] - 3.5)
    st['ring'] = ('cap',)
    st['cap'] = dict(mode='ring', pos=cp, yaw=-80, wave=0.0)
    ob = V(BOAT_END[0], BOAT_END[1] - 3.4, 0.5)
    st['cam'] = ('out', V(BOAT_END[0] - 2.6 + 0.15 * u, BOAT_END[1] - 6.6, 0.85), ob + V(-0.45, 0, -0.05), 30, 0)


def s_key(u, d, st):                                    # 28 FP   "Turn the key off."
    k = 56 * ss(u, 0.52, 0.72)
    st.update(boat=(BOAT_END[0], BOAT_END[1], 0), speed=0.0, thr=0, key=k, engine=u < 0.7, sent=True, flap=-112)
    st['cam'] = fpcam(u, K(u, [(0, 10), (0.4, 20)]), K(u, [(0, -34), (0.4, -41)]), 17, V(-0.05, 0.05, 0))
    st['L'] = track(u, [(-0.45, 'wheelL'), (0.36, 'key', 'pinch')])
    st['ring'] = ('cap',)
    st['cap'] = dict(mode='ring', pos=(BOAT_END[0] - 1.75, BOAT_END[1] - 3.0), yaw=-80, wave=0.0)


LADW = V(B.LADDER_HINGE.x, B.LADDER_HINGE.y, 0)


def s_ladder(u, d, st):                                 # 29 FP   "Drop the ladder."
    a = 10 + 168 * ss(u, 0.05, 0.72) ** 1.3
    st.update(boat=(BOAT_END[0], BOAT_END[1], 0), speed=0.0, thr=0, key=56, engine=False, ladder=a, fpstand=True, hero='stern', sent=True, flap=-112)
    st['cam'] = ('fps', V(-0.52, -2.58, D + 1.50), K(u, [(0, 178), (1, 181)]), K(u, [(0, -44), (0.7, -52)]), 16)
    st['L'] = track(u, [(0.0, 'ladR', 'grip'), (0.44, 'ladR', 'grip'), (0.75, 'ladR_off', 'open')])
    st['R'] = track(u, [(0.0, 'ladL', 'grip'), (0.44, 'ladL', 'grip'), (0.75, 'ladL_off', 'open')])
    st['ring'] = ('cap',)
    st['cap'] = dict(mode='ring', pos=(BOAT_END[0] - 0.75, BOAT_END[1] - 4.35), yaw=5, wave=0.0, look=25)
    if u > 0.62:
        st['foam'].append(('splash', (BOAT_END[0] - 0.62, BOAT_END[1] - 3.75), 0.55 * (1 - ss(u, 0.7, 1.1)), u))


def s_climb(u, d, st):                                  # 30 OUT  "He climbs aboard."
    st.update(boat=(BOAT_END[0], BOAT_END[1], 0), speed=0.0, thr=0, key=56, engine=False, ladder=178, hero='stern', sent=True, flap=-112)
    st['heroreach'] = True
    st['ring'] = ('world', (BOAT_END[0] - 1.9, BOAT_END[1] - 4.4), 0)
    st['cap'] = dict(mode='climb', k=K(u, [(0, 0.30), (1.3, 0.86)]))
    st['cam'] = ('out', V(BOAT_END[0] - 3.9, BOAT_END[1] - 7.4 + 0.2 * u, 1.7), V(BOAT_END[0] - 0.35, BOAT_END[1] - 2.6, 1.0), 27, 0)


def s_done(u, d, st):                                   # 31 FP   "Now you have rescued the captain."
    st.update(boat=(BOAT_END[0], BOAT_END[1], 0), speed=0.0, thr=0, key=56, engine=False, ladder=178, sent=True, flap=-112)
    st['cam'] = fpcam(u, K(u, [(0, 28), (1.2, 34)]), K(u, [(0, -27), (1.2, -24)]), 14.5, V(0, 0, 0))
    st['L'] = track(u, [(0, 'kneeL')])
    st['R'] = track(u, [(0, 'kneeR')])
    st['ring'] = ('deck',)
    st['cap'] = dict(mode='stand', local=V(-0.74, 0.84, D), yaw=-140, thumb=ss(u, 0.25, 0.7))


SHOTS = [  # (first line index, function, view)
    (0, s_fall, 'OUT'), (1, s_lookback, 'FP'), (2, s_nobody, 'OUT'), (3, s_racing, 'OUT'), (4, s_throttle, 'FP'),
    (5, s_slows, 'OUT'), (7, s_throw, 'FP'), (8, s_floats, 'OUT'), (9, s_turnback, 'OUT'), (10, s_wrong_wheel, 'FP'),
    (11, s_wrong, 'OUT'), (13, s_right_wheel, 'FP'), (14, s_clear, 'OUT'), (15, s_waves, 'OUT'), (16, s_mob, 'FP'),
    (17, s_screen, 'FP'), (18, s_alone, 'OUT'), (19, s_flap, 'FP'), (20, s_hold, 'FP'), (21, s_signal, 'OUT'),
    (22, s_noword, 'OUT'), (23, s_mayday, 'FP'), (24, s_approach, 'OUT'), (25, s_neutral, 'FP'), (26, s_coast, 'OUT'),
    (27, s_prop, 'OUT'), (28, s_key, 'FP'), (29, s_ladder, 'FP'), (30, s_climb, 'OUT'), (31, s_done, 'FP'),
]
CUT_LEAD = 0.06     # cut a hair before the sentence starts


def shot_times():
    out = []
    for i, (li, fn, view) in enumerate(SHOTS):
        a = 0.0 if i == 0 else LS[li] - CUT_LEAD
        b = END if i == len(SHOTS) - 1 else LS[SHOTS[i + 1][0]] - CUT_LEAD
        out.append((a, b, fn, view, li))
    return out


ST = shot_times()


def state_at(t):
    for a, b, fn, view, li in ST:
        if a <= t < b or (b == END and t >= a):
            st = default_state()
            st['t'] = t
            st['view'] = view
            fn(t - a, b - a, st)
            return st
    raise ValueError(t)


# ----------------------------------------------------------------------------- apply
def boat_matrix(st, t):
    x, y, hd = st['boat']
    R = rz(hd)
    pts = [R @ V(0, 2.2, 0), R @ V(0, -2.4, 0), R @ V(-0.9, 0, 0), R @ V(0.9, 0, 0)]
    hs = [SEA.h(x + p.x, y + p.y) for p in pts]
    z = sum(hs) / 4 * 0.75
    v = st['speed']
    pitch = math.degrees(math.atan2(hs[0] - hs[1], 4.6)) * 0.55 + 3.6 * min(v / 11.0, 1) + st['pitch'] + 0.5 * math.sin(t * 2.1)
    roll = math.degrees(math.atan2(hs[3] - hs[2], 1.8)) * 0.4 + st['roll'] + 0.6 * math.sin(t * 1.7 + 1)
    z += 0.10 * min(v / 11.0, 1)
    return Matrix.Translation((x, y, z)) @ R @ Matrix.Rotation(math.radians(pitch), 4, 'X') @ Matrix.Rotation(math.radians(-roll), 4, 'Y')


def place_arm(side, st, S, hand, visible=True):
    arm = O['arms'][side]
    p, fw, up, pose = hand
    R = frame(fw, up)
    if pose == 'point':
        tip = Vector(arm['gloves']['point']['tip'])
        contact = tip + V(0, 0.011, -0.004)
    else:
        contact = B.CONTACT[pose]
    wrist = p - R @ contact
    sx = -1 if side == 'L' else 1
    elbow, wr2 = ik(S, wrist - R @ V(0, 0.03, 0), 0.30, 0.29, V(0.75 * sx, -0.25, -0.75))
    B.place_limb(arm['upper'], S, elbow)
    B.place_limb(arm['fore'], elbow, wrist - R @ V(0, 0.02, 0))
    for k, g in arm['gloves'].items():
        g.hide_render = (k != pose) or not visible
        for c in g.children:
            c.hide_render = g.hide_render
        if k == pose:
            g.matrix_basis = Matrix.Translation(wrist) @ R.to_4x4()
    for lm in (arm['upper'], arm['fore']):
        for o in lm:
            if o is not None:
                o.hide_render = not visible
    return wrist, R, elbow


def apply(t):
    SEA.update(t)
    st = state_at(t)
    view = st['view']
    BM = boat_matrix(st, t)
    O['boat'].matrix_world = BM

    # ---- controls
    wb = getattr(apply, 'wheel_base', None)
    if wb is None:
        wb = apply.wheel_base = O['wheel'].matrix_basis.copy()
        apply.flap_base = O['flap'].matrix_basis.copy()
        apply.key_base = O['key'].matrix_basis.copy()
        apply.mob_base = O['mob'].matrix_basis.copy()
        apply.dis_base = O['distress'].matrix_basis.copy()
        apply.ob_base = O['outboard'].matrix_basis.copy()
        apply.mic_base = O['mic'].matrix_basis.copy()
        apply.pen = [v.co.copy() for v in O['pennant'].data.vertices]
    O['wheel'].matrix_basis = wb @ rz(-st['wheel'])
    O['throttle'].rotation_euler = (math.radians(st['thr']), 0, 0)
    O['flap'].matrix_basis = apply.flap_base @ Matrix.Rotation(math.radians(st['flap']), 4, 'X')
    O['key'].matrix_basis = apply.key_base @ rz(st['key'])
    O['mob'].matrix_basis = apply.mob_base @ Matrix.Translation((0, 0, -0.008 * st['mob']))
    O['distress'].matrix_basis = apply.dis_base @ Matrix.Translation((0, 0, -0.006 * st['distress']))
    B.M['redglow'].node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = 6.0 * st['glow']
    O['ladder'].rotation_euler = (math.radians(st['ladder']), 0, 0)
    O['outboard'].matrix_basis = apply.ob_base @ rz(st['steer'])
    show(O['scr_mob'], st['saved'] > 0)
    # pennant streams with the apparent wind (true wind from +Y world, 6 m/s)
    hd = math.radians(st['boat'][2])
    app = V(0, -6, 0) - V(-math.sin(hd), math.cos(hd), 0) * st['speed']
    loc = rz(-st['boat'][2]) @ app
    ang = math.atan2(loc.x, -loc.y)
    for v, c in zip(O['pennant'].data.vertices, apply.pen):
        f = -c.y / 0.45
        w = 0.05 * f * math.sin(t * 14 - f * 5)
        yy = c.y
        v.co = (math.sin(ang) * -yy + w * math.cos(ang), math.cos(ang) * yy + w * math.sin(ang), c.z - 0.05 * f * f)
    O['pennant'].data.update()

    # ---- camera
    cam = O['cam']
    c = st['cam']
    sway_y = 0.8 * math.sin(2 * math.pi * 0.31 * t + 1) + 0.35 * math.sin(2 * math.pi * 0.83 * t)
    sway_p = 0.6 * math.sin(2 * math.pi * 0.42 * t + 2) + 0.25 * math.sin(2 * math.pi * 1.1 * t)
    if c[0] in ('fp', 'fps'):
        if c[0] == 'fp':
            _, yaw, pitch, roll, off, lens = c
            eye = EYE + off + V(0, 0, 0.004 * math.sin(t * 3.1))
        else:
            _, eye, yaw, pitch, lens = c
            roll = 0
        yaw += sway_y
        pitch += sway_p
        Rc = rz(yaw) @ Matrix.Rotation(math.radians(90 + pitch), 4, 'X') @ rz(roll + 0.5 * math.sin(t * 1.3))
        cam.matrix_world = BM @ Matrix.Translation(eye) @ Rc
        cam.data.lens = lens
        st['eye'] = eye
        st['camR'] = Rc.to_3x3()
        tw = rz(yaw * 0.6 if abs(yaw) < 170 else yaw)
        base = eye + V(0, -0.02, -0.25 - 0.10 * min(abs(yaw) / 150.0, 1.0))
        SH = {'L': base + tw @ V(-0.20, 0, 0), 'R': base + tw @ V(0.20, 0, 0)}
    else:
        _, pos, tgt, lens, roll = c
        pos = pos + V(0.03 * math.sin(t * 1.9), 0.03 * math.sin(t * 1.3 + 1), 0.02 * math.sin(t * 2.3))
        pos.z = max(pos.z, SEA.h(pos.x, pos.y) + 0.38)
        q = (tgt - pos).to_track_quat('-Z', 'Y')
        cam.matrix_world = Matrix.Translation(pos) @ q.to_matrix().to_4x4() @ rz(roll)
        cam.data.lens = lens
        st['eye'] = EYE.copy()
        st['camR'] = (rz(0) @ Matrix.Rotation(math.radians(90 - 20), 4, 'X')).to_3x3()
        SH = {'L': V(-0.19, -0.03, D + 1.08), 'R': V(0.19, -0.03, D + 1.08)}

    # ---- hero: first-person arms or outside body
    hands = {s: resolve_hand(st[s], st) for s in ('L', 'R')}
    fp = view == 'FP'
    res = {}
    for s in ('L', 'R'):
        res[s] = place_arm(s, st, SH[s], hands[s], visible=fp)
    hero = st['hero']
    if hero == 'seat':
        j = pose_seat(st)
        for s in ('L', 'R'):
            j['el' + s], j['ha' + s] = res[s][2], res[s][0] + res[s][1] @ V(0, 0.05, 0)
        set_figure('hero', j, BM)
        show_figure('hero', 'legs' if fp else 'all')
    elif hero == 'swim':
        hx, hy = st['hero_pos']
        j = pose_swim(t + 1.3, wave=0.0)
        j['haL'] = V(-0.45, 0.25, 0.02)
        set_figure('hero', j, Matrix.Translation((hx, hy, SEA.h(hx, hy) + 0.02 * math.sin(t * 5))) @ rz(12))
        show_figure('hero', 'all')
    elif hero == 'stern':
        j = pose_stand(reach=V(-0.02, 0.42, 1.02) if st.get('heroreach') else None)
        set_figure('hero', j, BM @ Matrix.Translation((-0.42, -2.30, D)) @ rz(168))
        show_figure('hero', 'none' if fp else 'all')

    # ---- ring
    rg = O['ring']
    rmode = st['ring'][0]
    cap = st['cap']
    if rmode == 'mount':
        rg.matrix_world = BM @ Matrix.Translation(B.RING_POS) @ Matrix.Rotation(math.radians(90), 4, 'Y')
    elif rmode == 'hand':
        w, R, _ = res[st['ring'][1]]
        grip = w + R @ B.CONTACT['grip']
        rg.matrix_world = BM @ Matrix.Translation(grip) @ R.to_4x4() @ Matrix.Rotation(math.radians(90), 4, 'Y') @ Matrix.Translation((0.20, 0, 0))
    elif rmode == 'boat':
        rg.matrix_world = BM @ Matrix.Translation(st['ring'][1]) @ Matrix.Rotation(math.radians(st['ring'][2]), 4, 'X') @ Matrix.Rotation(math.radians(70), 4, 'Y')
        wp = rg.matrix_world.translation
        if wp.z < SEA.h(wp.x, wp.y) + 0.03:
            rg.matrix_world = Matrix.Translation((wp.x, wp.y, SEA.h(wp.x, wp.y) + 0.03))
    elif rmode == 'world':
        x, y = st['ring'][1]
        rg.matrix_world = Matrix.Translation((x, y, SEA.h(x, y) + 0.035)) @ Matrix.Rotation(math.radians(st['ring'][2]), 4, 'X')
    elif rmode == 'deck':
        rg.matrix_world = BM @ Matrix.Translation((-0.62, 1.42, D + 0.36)) @ Matrix.Rotation(math.radians(74), 4, 'X') @ rz(20)

    # ---- captain
    mode = cap['mode']
    show_figure('cap', 'all')
    if mode in ('swim', 'ring', 'fall'):
        x, y = cap['pos']
        z = SEA.h(x, y) + 0.03 * math.sin(t * 4.2) - cap.get('sink', 0.0) - cap.get('dunk', 0.0)
        j = pose_swim(t, wave=cap.get('wave', 1.0), ring=(mode == 'ring'))
        Mx = Matrix.Translation((x, y, z)) @ rz(cap.get('yaw', 0))
        if mode == 'fall':
            z = cap['z']
            j['haR'] = V(0.5, 0.1, 0.45)
            j['elR'] = V(0.4, 0.05, 0.15)
            j['haL'] = V(-0.5, 0.1, 0.5)
            Mx = Matrix.Translation((x, y, z + 0.4)) @ rz(cap.get('yaw', 0)) @ Matrix.Rotation(math.radians(-95 * cap['tumble'] - 20), 4, 'Y')
        j['headyaw'] = cap.get('look', 0)
        if cap.get('paddle'):
            j['haL'] = V(-0.25, 0.48 + 0.12 * math.sin(t * 8), 0.05)
            j['elL'] = V(-0.38, 0.2, 0.0)
            j['haR'] = V(0.25, 0.48 - 0.12 * math.sin(t * 8), 0.05)
            j['elR'] = V(0.38, 0.2, 0.0)
        set_figure('cap', j, Mx)
        if rmode == 'cap':
            rg.matrix_world = Matrix.Translation((x, y, SEA.h(x, y) + 0.06)) @ rz(cap.get('yaw', 0)) @ Matrix.Translation((0, 0.03, 0)) @ Matrix.Rotation(math.radians(-8), 4, 'X')
    elif mode == 'climb':
        j = pose_climb(cap['k'])
        set_figure('cap', j, BM @ Matrix.Translation(B.LADDER_HINGE + V(0, -0.10, 0)))
    elif mode == 'stand':
        j = pose_stand(thumb=cap.get('thumb', 0))
        j['headyaw'] = 0
        set_figure('cap', j, BM @ Matrix.Translation(cap['local']) @ rz(cap['yaw']))

    # ---- mic
    if st['mic'] == 'clip':
        O['mic'].matrix_basis = apply.mic_base
    else:
        w, R, _ = res['L']
        Fm = Matrix((X, LP_V, LP_N)).transposed().to_4x4()
        Mr = Matrix(((0, 1, 0), (1, 0, 0), (0, 0, -1))).to_4x4()
        O['mic'].matrix_basis = Matrix.Translation(w + R @ V(0.03, 0.078, -0.036)) @ R.to_4x4() @ Mr @ Fm.inverted()

    # ---- wake sheet
    wk = O['wake']
    v = st['speed']
    me = wk.data
    n = len(me.vertices)
    if not hasattr(apply, 'wk_uv'):
        co = np.empty(n * 3, dtype=np.float32)
        me.vertices.foreach_get('co', co)
        apply.wk_uv = co.reshape(-1, 3)[:, :2].copy() + 0.5      # u across 0..1, v: 0 far .. 1 near boat
    uv = apply.wk_uv
    dist = (1 - uv[:, 1])
    length = 4 + 34 * min(v / 11.0, 1)
    width = 1.5 + dist * (2.0 + 9.0 * min(v / 11, 1))
    lx = (uv[:, 0] - 0.5) * width
    ly = -2.4 - dist * length
    hdg = math.radians(st['boat'][2])
    ch, sh = math.cos(hdg), math.sin(hdg)
    wx = st['boat'][0] + lx * ch - ly * sh
    wy = st['boat'][1] + lx * sh + ly * ch
    wz = SEA.harr(wx, wy) + 0.035
    me.vertices.foreach_set('co', np.stack([wx, wy, wz], axis=1).astype(np.float32).reshape(-1))
    me.update()
    gain = -1.3 + 1.2 * min(v / 9.0, 1) ** 0.6
    O['wake_gain'].inputs[1].default_value = gain if st['engine'] or v > 0.5 else -2
    O['wake_map'].inputs['Location'].default_value = (0, t * (0.2 + 0.1 * v), 0)

    # ---- foam blobs
    blobs = O['blobs']
    bi = 0
    rnd = np.random.RandomState(int(t * 12) * 7 + 3)

    def blob(x, y, r, lift=0.0):
        nonlocal bi
        if bi < len(blobs):
            b = blobs[bi]
            b.matrix_world = Matrix.Translation((x, y, SEA.h(x, y) + lift)) @ Matrix.Diagonal((r, r, r * 0.38, 1))
            b.hide_render = False
            bi += 1
    if st['engine']:
        k = min(v / 11.0, 1)
        prop = BM @ V(0, -3.35, 0)
        back = BM.to_3x3() @ (rz(st['steer']) @ V(0, -1, 0))
        nb = 5 + int(7 * k) + int(4 * st.get('churn', 0))
        for i in range(nb):
            dd = rnd.uniform(0.0, 0.8 + 2.5 * k)
            sp = rnd.uniform(-1, 1) * (0.16 + 0.25 * dd)
            x = prop.x + back.x * dd - back.y * sp
            y = prop.y + back.y * dd + back.x * sp
            blob(x, y, rnd.uniform(0.10, 0.20) * (1 + 0.8 * k), -0.02)
        if k > 0.5:      # bow spray
            for sgn in (-1, 1):
                for i in range(7):
                    f = i / 6
                    p = BM @ V(sgn * (0.35 + 0.75 * f + rnd.uniform(0, 0.12)), 1.9 - 2.6 * f + rnd.uniform(-0.2, 0.2), 0)
                    blob(p.x, p.y, rnd.uniform(0.26, 0.40), -0.10)
    for kind, pos, amt, age in st['foam']:
        if amt <= 0.02:
            continue
        for i in range(int(8 * amt) + 1):
            a = rnd.uniform(0, 6.283)
            rr = rnd.uniform(0.15, 0.4 + 0.6 * min(age, 1.0))
            blob(pos[0] + rr * math.cos(a), pos[1] + rr * math.sin(a), rnd.uniform(0.09, 0.2) * (0.6 + amt),
                 0.25 * amt * max(0.0, 1 - age * 1.3) * rnd.uniform(0, 1.5))
    for b in blobs[bi:]:
        b.hide_render = True

    # ---- signal rings, other boat
    for i, r in enumerate(O['sig']):
        rad = st['sig'][i] if st['sig'] else 0
        if rad > 0.5:
            ant = BM @ V(-0.40, 1.0, 2.9)
            r.matrix_world = Matrix.Translation((ant.x, ant.y, 1.6)) @ Matrix.Diagonal((rad, rad, rad * 0.5 + 6, 1))
            r.hide_render = False
            B.M['sig%d' % i].node_tree.nodes['Principled BSDF'].inputs['Alpha'].default_value = max(0.0, min(1.0, 1.25 - rad / 240))
        else:
            r.hide_render = True
    if st['other']:
        p, hdo = st['other']
        O['other'].matrix_world = Matrix.Translation((p.x, p.y, SEA.h(0, 0) * 0.3 - 0.2)) @ rz(hdo)
        show(O['other'], True)
    else:
        show(O['other'], False)
    return st
