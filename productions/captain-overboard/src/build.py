"""Builds the single scene (boat + sea) used by both views: first-person and outside.

Boat-local axes: +Y bow, +X starboard, +Z up, origin on the waterline amidships.
"""
import bpy, bmesh, math
from mathutils import Vector, Matrix

D = 0.30                      # deck height above waterline
EYE = Vector((0.0, 0.0, D + 1.32))
S2 = math.sqrt(0.5)
# lower dash panel (wheel) frame: 45 deg
LP_O = Vector((0.0, 0.4766, D + 0.803))
LP_V = Vector((0.0, S2, S2))
LP_N = Vector((0.0, -S2, S2))
# upper panel (screen / radio) frame: 70 deg
UP_A = math.radians(70)
UP_B = Vector((0.0, 0.618, D + 0.945))            # bottom edge
UP_V = Vector((0.0, math.cos(UP_A), math.sin(UP_A)))
UP_N = Vector((0.0, -math.sin(UP_A), math.cos(UP_A)))
UP_O = UP_B + UP_V * 0.10                          # centre line
X = Vector((1, 0, 0))

WHEEL_HUB = LP_O + LP_N * 0.08
WHEEL_R = 0.16
THR_PIVOT = Vector((0.32, 0.50, D + 0.86))
THR_LEN = 0.17
MOB_POS = UP_O + X * 0.235 + UP_N * 0.022
RADIO_POS = UP_O + X * -0.30
FLAP_HINGE = RADIO_POS + X * 0.055 + UP_V * -0.012 + UP_N * 0.034
DISTRESS_POS = RADIO_POS + X * 0.055 + UP_V * -0.036 + UP_N * 0.030
KEY_POS = LP_O + X * -0.25 + LP_V * 0.03 + LP_N * 0.012
MIC_POS = LP_O + X * -0.375 + LP_V * 0.13 + LP_N * 0.03
RING_POS = Vector((-0.93, 0.30, D + 0.66))
LADDER_HINGE = Vector((-0.62, -2.98, D + 0.50))

M = {}   # materials
O = {}   # named objects


def mat(name, color, rough=0.5, metal=0.0, emit=0.0, alpha=1.0, spec=0.5):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*color, 1)
    b.inputs['Roughness'].default_value = rough
    b.inputs['Metallic'].default_value = metal
    b.inputs['Specular IOR Level'].default_value = spec
    if emit:
        b.inputs['Emission Color'].default_value = (*color, 1)
        b.inputs['Emission Strength'].default_value = emit
    if alpha < 1:
        b.inputs['Alpha'].default_value = alpha
    M[name] = m
    return m


def link(o, parent=None, m=None, smooth=True):
    if o.name not in bpy.context.scene.collection.objects:
        bpy.context.scene.collection.objects.link(o)
    if parent is not None:
        o.parent = parent
    if m is not None and o.type in ('MESH', 'FONT', 'CURVE'):
        o.data.materials.clear()
        o.data.materials.append(m)
    if smooth and o.type == 'MESH':
        for p in o.data.polygons:
            p.use_smooth = True
    return o


def from_bm(name, bm, parent=None, m=None, smooth=True):
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    return link(bpy.data.objects.new(name, me), parent, m, smooth)


def box(name, size, loc, parent=None, m=None, bevel=0.0, rot=None):
    bm = bmesh.new()
    bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=Vector(size), verts=bm.verts)
    if bevel:
        bmesh.ops.bevel(bm, geom=bm.edges[:], offset=bevel, segments=3, affect='EDGES', profile=0.5)
    o = from_bm(name, bm, parent, m, smooth=bool(bevel))
    o.location = loc
    if rot is not None:
        o.rotation_euler = rot
    return o


def cyl(name, r, depth, loc, parent=None, m=None, axis=None, seg=24, r2=None):
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=depth)
    o = from_bm(name, bm, parent, m)
    o.location = loc
    if axis is not None:
        o.rotation_euler = Vector(axis).to_track_quat('Z', 'Y').to_euler()
    _autosmooth(o)
    return o


def _autosmooth(o, angle=50):
    try:
        mod = o.modifiers.new('es', 'EDGE_SPLIT')
        mod.split_angle = math.radians(angle)
    except Exception:
        pass


def sphere(name, r, loc, parent=None, m=None, scale=(1, 1, 1), seg=20):
    bm = bmesh.new()
    bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
    o = from_bm(name, bm, parent, m)
    o.location = loc
    o.scale = scale
    return o


def torus(name, R, r, loc, parent=None, m=None, axis=None, seg=40, rseg=12):
    bm = bmesh.new()
    for i in range(seg):
        a = 2 * math.pi * i / seg
        for j in range(rseg):
            b = 2 * math.pi * j / rseg
            bm.verts.new(((R + r * math.cos(b)) * math.cos(a), (R + r * math.cos(b)) * math.sin(a), r * math.sin(b)))
    bm.verts.ensure_lookup_table()
    for i in range(seg):
        for j in range(rseg):
            a, b = i * rseg + j, i * rseg + (j + 1) % rseg
            c, d = ((i + 1) % seg) * rseg + (j + 1) % rseg, ((i + 1) % seg) * rseg + j
            bm.faces.new((bm.verts[a], bm.verts[d], bm.verts[c], bm.verts[b]))
    o = from_bm(name, bm, parent, m)
    o.location = loc
    if axis is not None:
        o.rotation_euler = Vector(axis).to_track_quat('Z', 'Y').to_euler()
    return o


def empty(name, loc, parent=None, rot=None):
    o = bpy.data.objects.new(name, None)
    link(o, parent)
    o.location = loc
    if rot is not None:
        o.rotation_euler = rot
    return o


FONT = None


def text(name, body, size, loc, normal, up, parent=None, m=None, extrude=0.0):
    global FONT
    cu = bpy.data.curves.new(name, 'FONT')
    cu.body = body
    cu.size = size
    cu.align_x = 'CENTER'
    cu.align_y = 'CENTER'
    cu.extrude = extrude
    if FONT is None:
        FONT = bpy.data.fonts.load('/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf')
    cu.font = FONT
    o = bpy.data.objects.new(name, cu)
    link(o, parent, m)
    z = Vector(normal).normalized()
    y = Vector(up).normalized()
    x = y.cross(z).normalized()
    y = z.cross(x)
    o.matrix_basis = Matrix.Translation(loc) @ Matrix((x, y, z)).transposed().to_4x4()
    return o


def frame_empty(name, origin, xdir, ydir, parent):
    """Empty whose local X/Y/Z = xdir / ydir / xdir×ydir."""
    x = Vector(xdir).normalized()
    y = Vector(ydir).normalized()
    z = x.cross(y).normalized()
    y = z.cross(x)
    e = empty(name, (0, 0, 0), parent)
    e.matrix_basis = Matrix.Translation(origin) @ Matrix((x, y, z)).transposed().to_4x4()
    return e


# ----------------------------------------------------------------------------- materials
def make_materials():
    mat('hull', (1.0, 0.50, 0.0), rough=0.25, emit=0.22)                 # the one loud colour
    mat('white', (0.86, 0.87, 0.86), rough=0.35)
    mat('deck', (0.62, 0.66, 0.68), rough=0.7)
    mat('panel', (0.07, 0.09, 0.11), rough=0.45)
    mat('dark', (0.035, 0.04, 0.045), rough=0.4)
    mat('rubber', (0.02, 0.02, 0.022), rough=0.6)
    mat('steel', (0.75, 0.77, 0.8), rough=0.22, metal=1.0)
    mat('cushion', (0.80, 0.83, 0.85), rough=0.8)
    mat('ring', (1.0, 0.22, 0.02), rough=0.5)
    mat('ringband', (0.92, 0.92, 0.9), rough=0.6)
    mat('red', (0.85, 0.03, 0.03), rough=0.35)
    mat('redglow', (1.0, 0.05, 0.03), rough=0.35, emit=0.0)
    mat('label', (0.95, 0.95, 0.95), rough=0.6, emit=0.35)
    mat('labeldark', (0.03, 0.04, 0.05), rough=0.6)
    mat('button', (0.90, 0.92, 0.94), rough=0.4)
    mat('screen', (0.02, 0.20, 0.36), rough=0.2, emit=1.3)
    mat('screenline', (0.25, 0.60, 0.80), rough=0.3, emit=1.6)
    mat('screenwhite', (1, 1, 1), rough=0.3, emit=2.0)
    mat('screenmob', (1.0, 0.25, 0.05), rough=0.3, emit=3.0)
    mat('lcd', (0.55, 0.85, 0.6), rough=0.3, emit=1.2)
    mat('sleeve', (0.16, 0.27, 0.36), rough=0.85)
    mat('glove', (0.82, 0.70, 0.50), rough=0.6)
    mat('cuff', (0.50, 0.38, 0.24), rough=0.7)
    mat('jeans', (0.10, 0.14, 0.24), rough=0.9)
    mat('shoe', (0.85, 0.85, 0.82), rough=0.6)
    mat('skin', (0.80, 0.52, 0.38), rough=0.6)
    mat('hair', (0.12, 0.07, 0.04), rough=0.7)
    mat('navy', (0.03, 0.06, 0.16), rough=0.7)
    mat('capwhite', (0.93, 0.93, 0.9), rough=0.5)
    mat('beard', (0.88, 0.88, 0.86), rough=0.9)
    mat('eye', (0.01, 0.01, 0.01), rough=0.3)
    mat('foam', (0.95, 0.97, 0.98), rough=0.9)
    mat('otherboat', (0.75, 0.80, 0.84), rough=0.5)
    for i in range(3):
        mat('sig%d' % i, (0.75, 0.95, 1.0), rough=0.5, emit=4.0, alpha=0.9)


# ----------------------------------------------------------------------------- hull
def hull_profile(y):
    B = 1.15
    if y <= 0.3:
        s = 0.0
        b = B * (0.93 + 0.07 * (y + 3.0) / 3.3)
    else:
        s = (y - 0.3) / 2.9
        b = max(B * (1 - s ** 2.2), 0.04)
    zg = D + 0.55 + 0.30 * s * s
    zk = -0.38 + 0.95 * s ** 3
    zc = -0.04 + 0.5 * s * s
    return b, zg, zk, zc, s


def build_hull(boat):
    N = 26
    ys = [-3.0 + 6.2 * i / (N - 1) for i in range(N)]
    bm = bmesh.new()
    rows = []
    for y in ys:
        b, zg, zk, zc, s = hull_profile(y)
        bi = max(b - 0.13, 0.0)
        pts = [(-bi, D), (-bi, zg - 0.01), (-b, zg), (-b * 0.96, zg - 0.25), (-0.80 * b, zc), (0, zk),
               (0.80 * b, zc), (b * 0.96, zg - 0.25), (b, zg), (bi, zg - 0.01), (bi, D)]
        rows.append([bm.verts.new((x, y, z)) for x, z in pts])
    hullm, whitem, deckm = 0, 1, 2
    cock_end = 20        # station index where the open cockpit ends (foredeck after)
    for i in range(N - 1):
        a, b_ = rows[i], rows[i + 1]
        for j in range(10):
            if j in (0, 9) and i >= cock_end:
                continue
            f = bm.faces.new((a[j], a[j + 1], b_[j + 1], b_[j]))
            f.material_index = whitem if j in (0, 1, 8, 9) else hullm
        if i < cock_end:
            f = bm.faces.new((a[10], a[0], b_[0], b_[10]))
            f.material_index = deckm
        else:
            f = bm.faces.new((a[9], a[1], b_[1], b_[9]))
            f.material_index = whitem
    # bulkhead at the front of the cockpit, transom
    r = rows[cock_end]
    bm.faces.new((r[0], r[1], r[9], r[10])).material_index = whitem
    bm.faces.new(tuple(rows[0][2:9])).material_index = hullm
    bm.faces.new((rows[0][0], rows[0][10], rows[0][9], rows[0][1])).material_index = whitem
    bm.faces.new((rows[0][1], rows[0][9], rows[0][8], rows[0][2])).material_index = whitem
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = from_bm('Hull', bm, boat, None, smooth=True)
    for k in ('hull', 'white', 'deck'):
        o.data.materials.append(M[k])
    _autosmooth(o, 35)
    return o


def console_mesh(boat):
    prof = [(0.50, D), (0.50, D + 0.70), (0.406, D + 0.733), (0.618, D + 0.945),
            (UP_B.y + UP_V.y * 0.20, UP_B.z + UP_V.z * 0.20), (1.05, UP_B.z + UP_V.z * 0.20), (1.05, D)]
    bm = bmesh.new()
    L = [bm.verts.new((-0.47, y, z)) for y, z in prof]
    R = [bm.verts.new((0.47, y, z)) for y, z in prof]
    n = len(prof)
    for i in range(n):
        bm.faces.new((L[i], L[(i + 1) % n], R[(i + 1) % n], R[i]))
    bm.faces.new(L)
    bm.faces.new(R[::-1])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    o = from_bm('Console', bm, boat, M['white'], smooth=False)
    return o


def build_boat():
    boat = empty('Boat', (0, 0, 0))
    O['boat'] = boat
    build_hull(boat)
    console_mesh(boat)
    # dark inset plates on both dash panels
    lp = frame_empty('LP', LP_O, X, LP_V, boat)
    up = frame_empty('UP', UP_O, X, UP_V, boat)
    O['lp'], O['up'] = lp, up
    box('LPplate', (0.90, 0.27, 0.008), (0, 0.045, 0.003), lp, M['panel'], bevel=0.003)
    box('UPplate', (0.90, 0.185, 0.008), (0, 0.0, 0.003), up, M['panel'], bevel=0.003)

    # ---- steering wheel
    wh = frame_empty('Wheel', WHEEL_HUB, X, LP_V, boat)
    O['wheel'] = wh
    torus('WheelRim', WHEEL_R, 0.017, (0, 0, 0), wh, M['rubber'])
    cyl('WheelHub', 0.035, 0.03, (0, 0, 0), wh, M['steel'])
    for k in range(3):
        a = math.radians(90 + 120 * k)
        s = cyl('Spoke%d' % k, 0.009, WHEEL_R, (math.cos(a) * WHEEL_R / 2, math.sin(a) * WHEEL_R / 2, 0), wh,
                M['steel'], axis=(math.cos(a), math.sin(a), 0), seg=10)
    # white tape mark at 12 o'clock so the turn reads
    mk = cyl('WheelTape', 0.0195, 0.05, (0, WHEEL_R, 0), wh, M['label'], axis=(1, 0, 0), seg=14)
    cyl('WheelShaft', 0.02, 0.09, (0, 0, -0.045), wh, M['steel'])

    # ---- throttle
    box('ThrBase', (0.085, 0.12, 0.10), THR_PIVOT + Vector((0, 0.005, -0.03)), boat, M['dark'], bevel=0.012)
    th = empty('Throttle', THR_PIVOT, boat)
    O['throttle'] = th
    cyl('ThrLever', 0.011, THR_LEN, (0.0, 0, THR_LEN / 2), th, M['steel'], seg=12)
    sphere('ThrKnob', 0.03, (0, 0, THR_LEN), th, M['dark'])
    cyl('ThrPivot', 0.028, 0.10, (0, 0, 0), th, M['steel'], axis=(1, 0, 0))

    # ---- chartplotter screen (upper panel centre)
    box('ScreenBezel', (0.30, 0.165, 0.02), (0, 0.0, 0.012), up, M['dark'], bevel=0.006)
    scr = empty('Screen', (0, 0.0, 0.0235), up)
    O['screen'] = scr
    box('ScreenBg', (0.275, 0.14, 0.001), (0, 0, 0), scr, M['screen'])
    for k in range(-2, 3):
        box('SGv%d' % k, (0.0012, 0.14, 0.0012), (k * 0.055, 0, 0.0006), scr, M['screenline'])
    for k in range(-1, 2):
        box('SGh%d' % k, (0.275, 0.0012, 0.0012), (0, k * 0.045, 0.0006), scr, M['screenline'])
    # own-boat arrow
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in ((0, 0.014, 0), (-0.008, -0.010, 0), (0, -0.005, 0), (0.008, -0.010, 0))]
    bm.faces.new(vs)
    O['scr_boat'] = from_bm('ScrBoat', bm, scr, M['screenwhite'], smooth=False)
    O['scr_boat'].location = (0.03, 0.02, 0.0015)
    # MOB marker group (hidden until pressed)
    mg = empty('ScrMOB', (-0.045, -0.02, 0.0016), scr)
    O['scr_mob'] = mg
    torus('ScrMobRing', 0.012, 0.0022, (0, 0, 0), mg, M['screenmob'], seg=24, rseg=6)
    cyl('ScrMobDot', 0.004, 0.001, (0, 0, 0), mg, M['screenmob'], seg=12)
    text('ScrMobTxt', 'MOB', 0.016, (0.0, 0.026, 0.0), (0, 0, 1), (0, 1, 0), mg, M['screenmob'])
    text('ScrPosTxt', "48°12.417'N  003°51.706'W", 0.0095, (0.045, -0.04, 0.0), (0, 0, 1), (0, 1, 0), mg, M['screenwhite'])
    box('ScrLine', (0.085, 0.0016, 0.0005), (0.0375, 0.02, 0.0), mg, M['screenmob'],
        rot=(0, 0, math.atan2(0.04, 0.075)))

    # ---- MOB button
    box('MobPlate', (0.10, 0.165, 0.012), (0.235, 0.0, 0.008), up, M['dark'], bevel=0.005)
    mb = empty('MobBtn', (0.235, -0.012, 0.014), up)
    O['mob'] = mb
    cyl('MobCap', 0.034, 0.018, (0, 0, 0.009), mb, M['button'])
    text('MobTxt', 'MOB', 0.024, (0.235, 0.052, 0.0145), (0, 0, 1), (0, 1, 0), up, M['label'])

    # ---- VHF radio
    rd = empty('Radio', (-0.30, 0, 0), up)
    box('RadioBody', (0.22, 0.15, 0.03), (0, 0, 0.015), rd, M['dark'], bevel=0.006)
    box('RadioLcd', (0.085, 0.045, 0.002), (-0.045, 0.035, 0.031), rd, M['lcd'])
    text('RadioCh', '16', 0.034, (-0.045, 0.035, 0.0325), (0, 0, 1), (0, 1, 0), rd, M['labeldark'])
    cyl('RadioKnob', 0.017, 0.02, (-0.075, -0.035, 0.04), rd, M['steel'])
    cyl('RadioKnob2', 0.012, 0.016, (-0.03, -0.035, 0.038), rd, M['steel'])
    text('RadioDistress', 'DISTRESS', 0.0125, (0.055, 0.052, 0.031), (0, 0, 1), (0, 1, 0), rd, M['label'])
    box('DistressWell', (0.066, 0.066, 0.004), (0.055, -0.012, 0.031), rd, M['panel'])
    db = empty('DistressBtn', (0.055, -0.012, 0.033), rd)
    O['distress'] = db
    cyl('DistressCap', 0.02, 0.012, (0, 0, 0.004), db, M['redglow'])
    fl = empty('Flap', (0.055, 0.022, 0.036), rd)     # hinge along X at the top edge
    O['flap'] = fl
    box('FlapLid', (0.064, 0.066, 0.016), (0, -0.033, 0.008), fl, M['red'], bevel=0.004)
    box('FlapLip', (0.03, 0.008, 0.012), (0, -0.068, 0.006), fl, M['red'], bevel=0.002)
    # antenna
    cyl('Antenna', 0.006, 1.5, (-0.40, 1.0, UP_B.z + 0.19 + 0.75), boat, M['white'], seg=8)

    # ---- microphone on a clip
    mc = empty('Mic', MIC_POS, boat)
    O['mic'] = mc
    mcb = frame_empty('MicBody', (0, 0, 0), X, LP_V, mc)
    box('MicB', (0.055, 0.085, 0.032), (0, 0, 0), mcb, M['dark'], bevel=0.008)
    box('MicGrill', (0.035, 0.03, 0.004), (0, 0.018, 0.017), mcb, M['steel'])
    box('MicPtt', (0.008, 0.035, 0.014), (-0.03, 0.0, 0.0), mcb, M['red'], bevel=0.002)

    # ---- ignition key
    ke = frame_empty('KeyBase', KEY_POS, X, LP_V, boat)
    cyl('KeyBezel', 0.024, 0.012, (0, 0, 0), ke, M['steel'])
    ky = empty('Key', (0, 0, 0.008), ke)
    O['key'] = ky
    box('KeyHead', (0.012, 0.05, 0.035), (0, 0, 0.022), ky, M['dark'], bevel=0.004)
    sphere('KeyFloat', 0.024, (0.0, -0.065, 0.012), ky, M['label'])
    text('KeyOff', 'OFF', 0.013, KEY_POS + X * -0.045 + LP_V * 0.03, LP_N, LP_V, boat, M['label'])
    text('KeyOn', 'ON', 0.013, KEY_POS + X * 0.0 + LP_V * 0.05, LP_N, LP_V, boat, M['label'])

    # ---- seat (leaning post), stern bench
    box('Seat', (0.95, 0.42, 0.10), (0, -0.10, D + 0.53), boat, M['cushion'], bevel=0.03)
    for sx in (-0.38, 0.38):
        cyl('SeatLeg', 0.025, 0.5, (sx, -0.10, D + 0.25), boat, M['steel'], seg=12)
    box('Bench', (1.5, 0.40, 0.36), (0, -2.62, D + 0.18), boat, M['white'], bevel=0.02)
    box('BenchCush', (1.46, 0.38, 0.07), (0, -2.62, D + 0.39), boat, M['cushion'], bevel=0.025)
    box('BowCush', (1.0, 0.7, 0.08), (0, 2.05, D + 0.30), boat, M['cushion'], bevel=0.03)
    box('BowBox', (1.0, 0.7, 0.28), (0, 2.05, D + 0.14), boat, M['white'], bevel=0.02)
    # low dark windscreen lip
    box('Visor', (0.94, 0.015, 0.09), (0, 1.03, UP_B.z + 0.19 + 0.04), boat, M['panel'], bevel=0.004)
    # bow cleat + pennant staff
    cyl('Staff', 0.008, 0.7, (0, 3.02, D + 0.85 + 0.35), boat, M['steel'], seg=8)
    bm = bmesh.new()
    nseg = 8
    top, bot = [], []
    for i in range(nseg + 1):
        f = i / nseg
        top.append(bm.verts.new((0, -0.45 * f, 0.14 * (1 - f) / 2 + 0.07)))
        bot.append(bm.verts.new((0, -0.45 * f, -0.14 * (1 - f) / 2 + 0.07)))
    for i in range(nseg):
        bm.faces.new((top[i], top[i + 1], bot[i + 1], bot[i]))
    pn = from_bm('Pennant', bm, boat, M['red'])
    pn.location = (0, 3.02, D + 0.85 + 0.56)
    O['pennant'] = pn

    # ---- outboard engine (steers about Z)
    ob = empty('Outboard', (0, -3.05, D + 0.45), boat)
    O['outboard'] = ob
    box('ObCowl', (0.36, 0.55, 0.40), (0, -0.28, 0.30), ob, M['dark'], bevel=0.07)
    box('ObBand', (0.365, 0.56, 0.05), (0, -0.28, 0.22), ob, M['white'], bevel=0.01)
    box('ObLeg', (0.12, 0.22, 1.0), (0, -0.24, -0.38), ob, M['dark'], bevel=0.03)
    box('ObBracket', (0.30, 0.14, 0.30), (0, -0.02, 0.0), ob, M['steel'], bevel=0.02)

    # ---- life ring on the port rail
    rg = empty('Ring', RING_POS, boat)
    O['ring'] = rg
    torus('RingBody', 0.20, 0.055, (0, 0, 0), rg, M['ring'], seg=36, rseg=12)
    for k in range(4):
        a = math.radians(45 + 90 * k)
        t = torus('RingBand%d' % k, 0.057, 0.008, (0.20 * math.cos(a), 0.20 * math.sin(a), 0), rg, M['ringband'],
                  axis=(-math.sin(a), math.cos(a), 0), seg=16, rseg=6)
    box('RingHook', (0.03, 0.10, 0.26), RING_POS + Vector((-0.075, 0, 0.0)), boat, M['steel'], bevel=0.008)

    # ---- boarding ladder on the transom (port side), hinged
    ld = empty('Ladder', LADDER_HINGE, boat)
    O['ladder'] = ld
    for sx in (-0.17, 0.17):
        cyl('LadRail', 0.014, 0.95, (sx, 0, 0.475), ld, M['steel'], seg=10)
    for k in range(4):
        cyl('LadStep%d' % k, 0.014, 0.34, (0, 0, 0.14 + 0.25 * k), ld, M['steel'], axis=(1, 0, 0), seg=10)
    box('LadMount', (0.44, 0.05, 0.06), LADDER_HINGE + Vector((0, 0.01, -0.02)), boat, M['steel'], bevel=0.01)
    return boat


# ----------------------------------------------------------------------------- limbs / figures
def limb(name, r, m, parent, joint=True, r_tip=None):
    """A cylinder plus an end ball; placed each frame between two points."""
    bm = bmesh.new()
    bmesh.ops.create_cone(bm, cap_ends=False, segments=14, radius1=1.0, radius2=1.0 if r_tip is None else r_tip / r, depth=1.0)
    bmesh.ops.translate(bm, vec=(0, 0, 0.5), verts=bm.verts)
    c = from_bm(name, bm, parent, m)
    c['r'] = r
    s = sphere(name + 'J', (r_tip or r) * 1.0, (0, 0, 0), parent, m, seg=14) if joint else None
    return (c, s)


def place_limb(lm, p0, p1):
    c, s = lm
    p0, p1 = Vector(p0), Vector(p1)
    d = p1 - p0
    L = max(d.length, 1e-5)
    q = d.to_track_quat('Z', 'Y')
    r = c['r']
    c.matrix_basis = Matrix.Translation(p0) @ q.to_matrix().to_4x4() @ Matrix.Diagonal((r, r, L, 1))
    if s is not None:
        s.matrix_basis = Matrix.Translation(p1)


def glove_mesh(name, side, pose, parent):
    """side: +1 right hand, -1 left. Local: +Y fingers, +Z back of hand, origin = wrist."""
    bm = bmesh.new()
    cuffs = []

    def caps(p0, p1, r):
        p0, p1 = Vector(p0), Vector(p1)
        d = p1 - p0
        rot = d.to_track_quat('Z', 'Y').to_matrix().to_4x4()
        g = bmesh.ops.create_cone(bm, cap_ends=False, segments=10, radius1=r, radius2=r, depth=d.length,
                                  matrix=Matrix.Translation((p0 + p1) / 2) @ rot)
        for p in (p0, p1):
            bmesh.ops.create_uvsphere(bm, u_segments=10, v_segments=6, radius=r, matrix=Matrix.Translation(p))

    # palm
    g = bmesh.ops.create_cube(bm, size=1.0)
    bmesh.ops.scale(bm, vec=(0.092, 0.095, 0.036), verts=g['verts'])
    bmesh.ops.translate(bm, vec=(0, 0.055, 0), verts=g['verts'])
    eds = list({e for v in g['verts'] for e in v.link_edges})
    bmesh.ops.bevel(bm, geom=eds, offset=0.014, segments=3, affect='EDGES')
    curls = {'open': [(12, 10, 8)] * 4, 'grip': [(62, 70, 45)] * 4,
             'point': [(4, 4, 3)] + [(80, 90, 60)] * 3, 'flat': [(3, 3, 3)] * 4,
             'pinch': [(40, 45, 30)] * 4, 'thumb': [(85, 95, 70)] * 4}[pose]
    xs = [-0.033, -0.011, 0.011, 0.033]
    if side < 0:
        xs = xs[::-1]           # index finger sits on the thumb side
    lens = [(0.034, 0.026, 0.02), (0.037, 0.028, 0.021), (0.035, 0.027, 0.02), (0.029, 0.022, 0.018)]
    tips = []
    for fi in range(4):
        p = Vector((xs[fi] if side > 0 else xs[fi], 0.10, 0.0))
        ang = 0.0
        for seg in range(3):
            ang += math.radians(curls[fi][seg])
            d = Vector((0, math.cos(ang), -math.sin(ang))) * lens[fi][seg]
            caps(p, p + d, 0.0115 - 0.0008 * seg)
            p = p + d
        tips.append(p.copy())
    # thumb (on -X for the right hand)
    tx = -side
    base = Vector((tx * 0.042, 0.035, -0.006))
    if pose in ('grip', 'pinch'):
        d1, d2 = Vector((tx * 0.5, 0.6, -0.62)), Vector((-tx * 0.5, 0.45, -0.74))
    elif pose == 'thumb':
        d1, d2 = Vector((tx * 0.9, 0.25, 0.35)), Vector((tx * 0.95, 0.1, 0.3))
    elif pose == 'point':
        d1, d2 = Vector((tx * 0.45, 0.6, -0.66)), Vector((-tx * 0.6, 0.5, -0.62))
    else:
        d1, d2 = Vector((tx * 0.75, 0.62, -0.2)), Vector((tx * 0.5, 0.85, -0.15))
    m1 = base + d1.normalized() * 0.04
    caps(base, m1, 0.014)
    caps(m1, m1 + d2.normalized() * 0.032, 0.0125)
    o = from_bm(name, bm, parent, M['glove'])
    # cuff
    c = cyl(name + 'Cuff', 0.046, 0.06, (0, -0.012, 0), o, M['cuff'], axis=(0, 1, 0), seg=16, r2=0.04)
    o['tip'] = tips[0 if True else 3][:]      # index fingertip (thumb side)
    return o


CONTACT = {   # contact point in glove-local coords for each pose
    'grip': Vector((0, 0.098, -0.034)), 'open': Vector((0, 0.10, -0.03)), 'flat': Vector((0, 0.07, -0.02)),
    'pinch': Vector((0, 0.115, -0.03)), 'thumb': Vector((0, 0.07, -0.02)),
}


def build_fp_arms(boat):
    arms = {}
    for side, nm in ((1, 'R'), (-1, 'L')):
        a = {'upper': limb('FPup' + nm, 0.058, M['sleeve'], boat), 'fore': limb('FPfo' + nm, 0.05, M['sleeve'], boat, r_tip=0.043),
             'gloves': {}}
        for pose in ('open', 'grip', 'point', 'flat', 'pinch', 'thumb'):
            a['gloves'][pose] = glove_mesh('Glove%s_%s' % (nm, pose), side, pose, boat)
        arms[nm] = a
    O['arms'] = arms
    return arms


def build_figure(name, parent, cols, captain=False):
    """Stylised mannequin driven by joint positions (see anim.pose_figure)."""
    root = empty(name, (0, 0, 0), parent)
    f = {'root': root, 'limbs': {}}
    L = f['limbs']
    L['torso'] = limb(name + 'torso', 0.15, M[cols['top']], root)
    L['hips'] = limb(name + 'hips', 0.14, M[cols['legs']], root)
    for s in ('L', 'R'):
        L['uarm' + s] = limb(name + 'ua' + s, 0.055, M[cols['top']], root)
        L['farm' + s] = limb(name + 'fa' + s, 0.048, M[cols['top']], root, joint=False)
        L['thigh' + s] = limb(name + 'th' + s, 0.082, M[cols['legs']], root)
        L['shin' + s] = limb(name + 'sh' + s, 0.062, M[cols['legs']], root)
        f['hand' + s] = sphere(name + 'hand' + s, 0.055, (0, 0, 0), root, M[cols['hand']], seg=14)
        f['foot' + s] = box(name + 'foot' + s, (0.10, 0.24, 0.08), (0, 0, 0), root, M['shoe'], bevel=0.025)
        f['thumb' + s] = sphere(name + 'thumb' + s, 0.024, (0, 0, 0), root, M[cols['hand']], seg=10, scale=(1, 1, 2.2))
    hd = empty(name + 'head', (0, 0, 0), root)
    f['head'] = hd
    sphere(name + 'skull', 0.125, (0, 0, 0), hd, M['skin'], scale=(1, 1.02, 1.08), seg=24)
    for sx in (-0.045, 0.045):
        sphere(name + 'eye', 0.016, (sx, 0.113, 0.02), hd, M['eye'], seg=10)
    if captain:
        sphere(name + 'beard', 0.10, (0, 0.045, -0.07), hd, M['beard'], scale=(1.05, 0.95, 0.85))
        sphere(name + 'stache', 0.03, (0, 0.118, -0.03), hd, M['beard'], scale=(2.0, 0.6, 0.6), seg=10)
        cyl(name + 'cap', 0.135, 0.075, (0, -0.005, 0.115), hd, M['capwhite'], r2=0.15)
        cyl(name + 'capband', 0.137, 0.03, (0, -0.005, 0.085), hd, M['navy'])
        box(name + 'brim', (0.20, 0.13, 0.014), (0, 0.13, 0.075), hd, M['navy'], bevel=0.006, rot=(math.radians(-12), 0, 0))
    else:
        sphere(name + 'hair', 0.13, (0, -0.015, 0.03), hd, M['hair'], scale=(1.0, 1.0, 1.0))
        sphere(name + 'nose', 0.02, (0, 0.125, -0.015), hd, M['skin'], seg=8)
    O[name] = f
    return f


# ----------------------------------------------------------------------------- sea, sky, extras
def build_sea():
    me = bpy.data.meshes.new('Ocean')
    bm = bmesh.new()
    bmesh.ops.create_grid(bm, x_segments=1, y_segments=1, size=1)
    bm.to_mesh(me)
    bm.free()
    oc = link(bpy.data.objects.new('Ocean', me))
    md = oc.modifiers.new('Ocean', 'OCEAN')
    md.geometry_mode = 'GENERATE'
    md.spatial_size = 80
    md.repeat_x = 3
    md.repeat_y = 3
    md.resolution = 16
    oc.location = (-80, -80, 0)
    md.wave_scale = 1.1
    md.choppiness = 0.0
    md.wind_velocity = 9
    md.wave_alignment = 0.6
    md.wave_direction = math.radians(90)
    md.wave_scale_min = 0.6
    md.use_normals = False
    md.random_seed = 3
    O['ocean'] = oc
    O['ocean_mod'] = md
    m = bpy.data.materials.new('water')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Roughness'].default_value = 0.10
    b.inputs['Specular IOR Level'].default_value = 0.6
    geo = nt.nodes.new('ShaderNodeNewGeometry')
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(geo.outputs['Position'], sep.inputs[0])
    ramp = nt.nodes.new('ShaderNodeMapRange')
    ramp.inputs['From Min'].default_value = -0.45
    ramp.inputs['From Max'].default_value = 0.55
    nt.links.new(sep.outputs['Z'], ramp.inputs['Value'])
    mix = nt.nodes.new('ShaderNodeMix')
    mix.data_type = 'RGBA'
    mix.inputs['A'].default_value = (0.0, 0.10, 0.22, 1)
    mix.inputs['B'].default_value = (0.02, 0.42, 0.50, 1)
    nt.links.new(ramp.outputs['Result'], mix.inputs['Factor'])
    nt.links.new(mix.outputs['Result'], b.inputs['Base Color'])
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 2.2
    noise.inputs['Detail'].default_value = 3.0
    noise.noise_dimensions = '4D'
    O['water_noise'] = noise
    nt.links.new(geo.outputs['Position'], noise.inputs['Vector'])
    bump = nt.nodes.new('ShaderNodeBump')
    bump.inputs['Strength'].default_value = 0.25
    bump.inputs['Distance'].default_value = 0.25
    nt.links.new(noise.outputs['Fac'], bump.inputs['Height'])
    nt.links.new(bump.outputs['Normal'], b.inputs['Normal'])
    oc.data.materials.append(m)
    M['water'] = m
    # far sea out to the horizon
    bm = bmesh.new()
    h, Rr = 119.0, 6000.0
    inner = [bm.verts.new(p) for p in ((-h, -h, 0), (h, -h, 0), (h, h, 0), (-h, h, 0))]
    outer = [bm.verts.new(p) for p in ((-Rr, -Rr, 0), (Rr, -Rr, 0), (Rr, Rr, 0), (-Rr, Rr, 0))]
    for i in range(4):
        bm.faces.new((outer[i], outer[(i + 1) % 4], inner[(i + 1) % 4], inner[i]))
    m2 = mat('water_far', (0.01, 0.27, 0.37), rough=0.12, spec=0.6)
    far = from_bm('FarSea', bm, None, m2, smooth=False)
    far.location = (0, 0, -0.02)
    O['far'] = far


def build_world(scene):
    w = bpy.data.worlds.new('Sky')
    w.use_nodes = True
    scene.world = w
    nt = w.node_tree
    sky = nt.nodes.new('ShaderNodeTexSky')
    sky.sky_type = 'MULTIPLE_SCATTERING'
    sky.sun_elevation = math.radians(48)
    sky.sun_rotation = math.radians(-125)
    sky.sun_intensity = 1.0
    sky.sun_size = math.radians(2.5)
    bg = nt.nodes['Background']
    bg.inputs['Strength'].default_value = 0.05
    nt.links.new(sky.outputs[0], bg.inputs['Color'])
    O['sky'] = sky
    O['bg'] = bg


def build_foam():
    """Wake sheet + bow spray; vertices are dropped onto the sea surface each frame."""
    def sheet(name, nx, ny):
        bm = bmesh.new()
        bmesh.ops.create_grid(bm, x_segments=nx, y_segments=ny, size=0.5)
        uv = bm.loops.layers.uv.new('UVMap')
        for f in bm.faces:
            for l in f.loops:
                l[uv].uv = (l.vert.co.x + 0.5, l.vert.co.y + 0.5)
        o = from_bm(name, bm, None, None)
        return o
    m = bpy.data.materials.new('wake')
    m.use_nodes = True
    nt = m.node_tree
    b = nt.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (0.96, 0.98, 1, 1)
    b.inputs['Roughness'].default_value = 0.9
    tc = nt.nodes.new('ShaderNodeUVMap')
    tc.uv_map = 'UVMap'
    mp = nt.nodes.new('ShaderNodeMapping')
    nt.links.new(tc.outputs['UV'], mp.inputs['Vector'])
    noise = nt.nodes.new('ShaderNodeTexNoise')
    noise.inputs['Scale'].default_value = 13
    noise.inputs['Detail'].default_value = 4
    nt.links.new(mp.outputs[0], noise.inputs['Vector'])
    sep = nt.nodes.new('ShaderNodeSeparateXYZ')
    nt.links.new(tc.outputs['UV'], sep.inputs[0])
    # fade: strongest near the boat (Generated Y=1) and along the centre line
    mth = nt.nodes.new('ShaderNodeMath')
    mth.operation = 'MULTIPLY_ADD'
    nt.links.new(sep.outputs['Y'], mth.inputs[0])
    mth.inputs[1].default_value = 0.62
    mth.inputs[2].default_value = -0.40
    add = nt.nodes.new('ShaderNodeMath')
    add.operation = 'ADD'
    nt.links.new(noise.outputs['Fac'], add.inputs[0])
    nt.links.new(mth.outputs[0], add.inputs[1])
    edge = nt.nodes.new('ShaderNodeMath')      # fade at the lateral edges
    edge.operation = 'PINGPONG'
    nt.links.new(sep.outputs['X'], edge.inputs[0])
    edge.inputs[1].default_value = 0.5
    em = nt.nodes.new('ShaderNodeMath')
    em.operation = 'MULTIPLY_ADD'
    nt.links.new(edge.outputs[0], em.inputs[0])
    em.inputs[1].default_value = 1.2
    em.inputs[2].default_value = -0.35
    add2 = nt.nodes.new('ShaderNodeMath')
    add2.operation = 'ADD'
    nt.links.new(add.outputs[0], add2.inputs[0])
    nt.links.new(em.outputs[0], add2.inputs[1])
    gain = nt.nodes.new('ShaderNodeMath')
    gain.operation = 'ADD'
    nt.links.new(add2.outputs[0], gain.inputs[0])
    gain.inputs[1].default_value = 0.0
    O['wake_gain'] = gain
    st = nt.nodes.new('ShaderNodeMath')
    st.operation = 'GREATER_THAN'
    nt.links.new(gain.outputs[0], st.inputs[0])
    st.inputs[1].default_value = 0.62
    nt.links.new(st.outputs[0], b.inputs['Alpha'])
    O['wake_map'] = mp
    M['wake'] = m
    wk = sheet('Wake', 14, 30)
    wk.data.materials.append(m)
    O['wake'] = wk
    # foam blobs: churn at the stern, splash around swimmers
    blobs = []
    for i in range(64):
        s = sphere('Foam%d' % i, 1.0, (0, 0, -5), None, M['foam'], seg=8)
        blobs.append(s)
    O['blobs'] = blobs


def build_extras():
    rings = []
    for i in range(3):
        r = torus('Sig%d' % i, 1.0, 0.012, (0, 0, -10), None, M['sig%d' % i], seg=64, rseg=6)
        rings.append(r)
    O['sig'] = rings
    ob = empty('OtherBoat', (0, 0, -50))
    box('OBhull', (2.6, 8.0, 1.6), (0, 0, 0.5), ob, M['navy'], bevel=0.3)
    box('OBdeck', (2.5, 7.9, 0.2), (0, 0, 1.25), ob, M['white'], bevel=0.05)
    box('OBcab', (2.0, 3.0, 1.4), (0, -0.8, 1.9), ob, M['white'], bevel=0.2)
    box('OBwin', (2.02, 2.2, 0.5), (0, -0.6, 2.1), ob, M['panel'], bevel=0.05)
    cyl('OBmast', 0.05, 2.5, (0, -1.2, 3.6), ob, M['white'], seg=8)
    O['other'] = ob
    # a few soft clouds far away
    import random
    rnd = random.Random(4)
    cm = mat('cloud', (1, 1, 1), rough=1.0, emit=0.55)
    for i in range(9):
        a = rnd.uniform(0, 2 * math.pi)
        d = rnd.uniform(2500, 4200)
        base = Vector((math.cos(a) * d, math.sin(a) * d, rnd.uniform(420, 900)))
        for k in range(4):
            sphere('Cloud', 1.0, base + Vector((rnd.uniform(-260, 260), rnd.uniform(-260, 260), rnd.uniform(-20, 40))),
                   None, cm, scale=(rnd.uniform(160, 300), rnd.uniform(160, 300), rnd.uniform(50, 85)), seg=12)


def setup_render(scene, res=(540, 960), samples=8):
    scene.render.engine = 'CYCLES'
    c = scene.cycles
    c.device = 'CPU'
    c.samples = samples
    c.use_adaptive_sampling = False
    c.max_bounces = 3
    c.diffuse_bounces = 1
    c.glossy_bounces = 2
    c.transmission_bounces = 0
    c.transparent_max_bounces = 4
    c.caustics_reflective = False
    c.caustics_refractive = False
    c.sample_clamp_indirect = 3.0
    c.sample_clamp_direct = 0.0
    try:
        c.use_denoising = True
        c.denoiser = 'OPENIMAGEDENOISE'
        c.denoising_input_passes = 'RGB_ALBEDO_NORMAL'
    except Exception as e:
        print('denoise setup:', e)
    scene.render.resolution_x, scene.render.resolution_y = res
    scene.render.resolution_percentage = 100
    scene.render.image_settings.file_format = 'PNG'
    scene.render.image_settings.color_mode = 'RGB'
    scene.render.image_settings.compression = 30
    scene.view_settings.view_transform = 'Standard'
    scene.view_settings.look = 'None'
    scene.view_settings.exposure = 0.0
    scene.render.threads_mode = 'AUTO'
    scene.render.use_persistent_data = False
    scene.frame_set(1)


def build_all(res=(540, 960), samples=8):
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene = bpy.context.scene
    make_materials()
    boat = build_boat()
    build_fp_arms(boat)
    build_figure('hero', boat, {'top': 'sleeve', 'legs': 'jeans', 'hand': 'glove'})
    build_figure('cap', None, {'top': 'navy', 'legs': 'capwhite', 'hand': 'skin'}, captain=True)
    build_sea()
    build_world(scene)
    build_foam()
    build_extras()
    cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('Cam'))
    link(cam)
    cam.data.sensor_fit = 'VERTICAL'
    cam.data.sensor_height = 36
    cam.data.clip_start = 0.03
    cam.data.clip_end = 20000
    scene.camera = cam
    O['cam'] = cam
    setup_render(scene, res, samples)
    return scene
