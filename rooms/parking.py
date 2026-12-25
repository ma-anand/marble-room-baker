# Parking & pillars: stilt parking under the house, open at the front and on the right, with a row of
# pillars down the middle. The pillars are built in the viewer by the pillar designer (shape, size,
# design, base); here they are stand-in cylinders. Outside: paving, lawn and a compound wall.
# Sizes: S 5.0 x 5.5, M 6.1 x 6.7, L 7.5 x 7.5 m, 3.3 m high.
from d8lib import Room

SIZES = {'S': (5.0, 5.5), 'M': (6.1, 6.7), 'L': (7.5, 7.5)}


def car(R, x, y, ang=0):
    """a sedan under a fitted grey cover: its side outline pulled across its width, edges rounded; length along y"""
    import math, bmesh
    from mathutils import Matrix
    prof = [(-2.15, 0.30), (-2.2, 0.55), (-2.1, 0.78), (-1.75, 0.92), (-1.2, 0.98), (-0.75, 1.38), (0.45, 1.42), (1.0, 1.0),
            (1.95, 0.86), (2.18, 0.63), (2.15, 0.32), (1.9, 0.2), (-1.9, 0.2)]
    w = 1.76
    bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((-w / 2, u, z)) for u, z in prof])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(w, 0, 0), verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.1, segments=4, profile=0.5, affect='EDGES', clamp_overlap=True)
    bmesh.ops.transform(bm, matrix=Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.radians(ang), 4, 'Z'), verts=bm.verts)
    ob = R.obj('CarCover', bm, 'cover'); R.smooth_sharp(ob, 55)
    for sx in (-1, 1):
        for su in (-1, 1):
            wx, wy = x + sx * 0.74, y + su * 1.38
            R.box('Wheel%d%d' % (sx, su), wx - 0.1, wx + 0.1, wy - 0.31, wy + 0.31, 0.0, 0.36, 'black', 0.1, 4)



def scooter(R, x, y):
    """a scooter under a fitted cover (length along y, front towards +y): tall front shield, low footboard, seat hump at the back"""
    import bmesh
    prof = [(-0.84, 0.34), (-0.9, 0.56), (-0.76, 0.8), (-0.18, 0.83), (-0.02, 0.62), (0.04, 0.42), (0.42, 0.42), (0.52, 0.7), (0.62, 1.02), (0.76, 1.06), (0.84, 0.62), (0.8, 0.34)]
    w = 0.46; bm = bmesh.new()
    f = bm.faces.new([bm.verts.new((x - w / 2, y + u, z)) for u, z in prof])
    r = bmesh.ops.extrude_face_region(bm, geom=[f])
    bmesh.ops.translate(bm, vec=(w, 0, 0), verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)])
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    bmesh.ops.bevel(bm, geom=list(bm.edges), offset=0.045, segments=3, profile=0.5, affect='EDGES', clamp_overlap=True)
    ob = R.obj('ScooterCover', bm, 'cover'); R.smooth_sharp(ob, 55)
    R.box('SHandle', x - 0.36, x + 0.36, y + 0.66, y + 0.7, 1.04, 1.075, 'black', 0.012)
    for sx in (-1, 1): R.box('SMirror%d' % sx, x + sx * 0.3 - 0.04, x + sx * 0.3 + 0.04, y + 0.66, y + 0.69, 1.2, 1.26, 'black', 0.01)
    for sx in (-1, 1): R.box('SMirrorStem%d' % sx, x + sx * 0.3 - 0.006, x + sx * 0.3 + 0.006, y + 0.67, y + 0.68, 1.07, 1.2, 'black')
    for su in (-1, 1):
        R.box('SWheel%d' % su, x - 0.06, x + 0.06, y + su * 0.62 - 0.2, y + su * 0.62 + 0.2, 0.0, 0.4, 'black', 0.07, 5)
    R.box('SStand', x - 0.2, x + 0.2, y - 0.1, y + 0.1, 0.0, 0.34, 'metal', 0.01)

def outside(R, X, Y, reach=5.0, pave=1.5, front=True, right=True):
    """paving, lawn and a compound wall around the open sides"""
    if front:
        R.box('PaveF', -X, X + (pave if right else 0), -Y - pave, -Y, -0.02, 0, 'kerb', 0, faces=lambda nn: nn.z > 0.5)
        R.box('GrassF', -X - 1, X + reach, -Y - reach, -Y - pave, -0.03, -0.01, 'grass', 0, faces=lambda nn: nn.z > 0.5)
        R.box('CompF', -X - 1, X + reach + 0.23, -Y - reach - 0.23, -Y - reach, -0.03, 1.5, 'paint', 0.004)
    if right:
        R.box('PaveR', X, X + pave, -Y, Y, -0.02, 0, 'kerb', 0, faces=lambda nn: nn.z > 0.5)
        R.box('GrassR', X + pave, X + reach, -Y - pave, Y + 1, -0.03, -0.01, 'grass', 0, faces=lambda nn: nn.z > 0.5)
        R.box('CompR', X + reach, X + reach + 0.23, -Y - reach - 0.23, Y + 1, -0.03, 1.5, 'paint', 0.004)


def build(a):
    W, D = SIZES[a['size']]; H = 3.3
    R = Room('parking', a['size'], W, D, H, a, 'Parking & pillars')
    X, Y = W / 2, D / 2
    R.stone('floor', 'Floor', 'floor', 0.74)
    fl = R.quad('Floor', [(-X, -Y, 0), (X, -Y, 0), (X, Y, 0), (-X, Y, 0)], 's_floor')
    R.register(fl, 'floor', 'Floor', 'floor', (X * 0.5, -Y * 0.55, 0.002), 'floor', size=[W, D])
    door = dict(kind='door', u0=W * 0.66, u1=W * 0.66 + 1.0, z0=0, z1=2.2, mat='walnut')
    R.wall('b', [door]); R.wall('l')
    R.skirting({'b': [door]}, sides='bl')
    R.quad('Ceiling', [(-X, -Y, H), (-X, Y, H), (X, Y, H), (X, -Y, H)], 'ceiling')
    beam = 0.38
    ys = [-D * 0.25, D * 0.25] if a['size'] != 'L' else [-D * 0.3, 0.0, D * 0.3]
    R.box('BeamY', -0.13, 0.13, -Y, Y, H - beam, H, 'ceiling', 0.004, faces=lambda nn: nn.z < 0.5)
    for i, y in enumerate(ys):
        R.box('BeamX%d' % i, -X, X, y - 0.12, y + 0.12, H - beam, H, 'ceiling', 0.004, faces=lambda nn: nn.z < 0.5)
    R.box('FasciaF', -X, X + 0.02, -Y - 0.02, -Y + 0.2, H - 0.45, H + 0.15, 'paint', 0.004)
    R.box('FasciaR', X - 0.2, X + 0.02, -Y, Y, H - 0.45, H + 0.15, 'paint', 0.004)
    for i, y in enumerate(ys): R.live_proxy('pil', 0.0, y, 0.0, H - beam, 0.23)
    R.extra['pillars'] = {'z0': 0.0, 'z1': H - beam, 'cap': 'beam'}
    per = 4 * 0.457
    R.virtual('pillar', 'Pillar stone', 'slab', (0.13, ys[0] - 0.26, 2.1), per * (H - beam) * len(ys))
    R.virtual('pildes', 'Pillar design', 'slab', (0.0, ys[0] - 0.27, 1.3), per * (H - beam) * len(ys) * 0.3)
    R.virtual('pilbase', 'Pillar base and top', 'slab', (0.1, ys[0] - 0.33, 0.14), 0.6 * len(ys))
    # spots between the beams
    sp = [(sx * W * 0.25, y, (0, 0), 45, 60) for sx in (-1, 1) for y in ([-D * 0.37, 0.0, D * 0.37] if len(ys) == 2 else [-D * 0.15, D * 0.15])]
    for i, s_ in enumerate(sp): R.spot(i, *s_[:2], s_[2], s_[3], s_[4], z=H)
    car(R, -W * 0.26, -D * 0.02)
    R.place('potted_plant_02.glb', (W * 0.66 - X - 0.45, Y - 0.4, 0), 30, 1.2, lm=False)
    R.place('potted_plant_04.glb', (W * 0.66 - X + 1.45, Y - 0.35, 0), 0, 1.1, lm=False)
    outside(R, X, Y)
    # ---- scooter, storage cabinet, tap + hose reel, wall lights, hedge and bollard lights outside
    scooter(R, X * 0.52, Y * 0.42)
    c0, c1 = -X + 0.25, -X + 1.45
    R.box('StoreCab', c0, c1, Y - 0.42, Y, 0.1, 1.0, 'white_lam', 0.004)
    R.box('StorePlinth', c0 + 0.03, c1 - 0.03, Y - 0.38, Y, 0, 0.1, 'black')
    for i in range(1, 3):
        gx = c0 + i * (c1 - c0) / 3; R.box('StoreGr%d' % i, gx - 0.002, gx + 0.002, Y - 0.426, Y - 0.42, 0.12, 0.98, 'black')
    R.place('potted_plant_04.glb', (c0 + 0.25, Y - 0.2, 1.0), 0, 0.9, lm=False)
    R.place('ceramic_vase_02.glb', (c1 - 0.25, Y - 0.2, 1.0), 0, 0.9)
    t = R.at('l', 0.62, 0.75, 0.0)                              # front corner, clear of the car
    R.box('TapPlate', t.x, t.x + 0.02, t.y - 0.05, t.y + 0.05, 0.7, 0.8, 'steel', 0.003)
    R.box('TapSpout', t.x, t.x + 0.12, t.y - 0.012, t.y + 0.012, 0.73, 0.76, 'steel', 0.004)
    R.cyl('HoseReel', t.x + 0.24, t.y - 0.3, 0.0, 0.42, 0.18, 'pillow2', 32, 0.02)
    R.cyl('HoseCore', t.x + 0.24, t.y - 0.3, 0.42, 0.45, 0.06, 'black', 16)
    dx0 = W * 0.66 - X
    for k, lx in enumerate((dx0 - 0.25, dx0 + 1.25)):
        R.box('WLight%d' % k, lx - 0.07, lx + 0.07, Y - 0.08, Y, 2.3, 2.46, 'emit_lamp', 0.01, group='none')
        R.lamp('L_wlight%d' % k, 'POINT', (lx, Y - 0.15, 2.38), 22, (1.0, 0.74, 0.46), size=0.05)
    import random
    rnd = random.Random(5); hed = []
    x = -X - 0.6
    while x < X + 4.8:
        for _ in range(3): hed.append((x + rnd.uniform(-0.1, 0.1), -Y - 4.75 + rnd.uniform(0, 0.25), rnd.uniform(0.25, 0.75), rnd.uniform(0.22, 0.32), 'leafg'))
        x += 0.35
    y = -Y - 4.6
    while y < Y + 0.8:
        for _ in range(3): hed.append((X + 4.75 - rnd.uniform(0, 0.25), y + rnd.uniform(-0.1, 0.1), rnd.uniform(0.25, 0.75), rnd.uniform(0.22, 0.32), 'leafg'))
        y += 0.35
    R.balls('Hedge', hed, seg=10)
    for k, (bx, by) in enumerate(((-X + 0.6, -Y - 1.6), (0.6, -Y - 1.6), (X + 0.6, -Y - 1.6), (X + 1.6, -Y - 0.2), (X + 1.6, Y * 0.5))):
        R.cyl('Bollard%d' % k, bx, by, 0.0, 0.55, 0.06, 'metal', 16)
        R.cyl('BollardGlow%d' % k, bx, by, 0.45, 0.53, 0.062, 'emit_lamp', 16, group='none')
        R.lamp('L_boll%d' % k, 'POINT', (bx, by, 0.49), 22, (1.0, 0.74, 0.46), size=0.03)
    R.sky('f', turn=35)
    R.extra['bounds'] = [-X + 0.25, -Y - 4.6, X + 4.6, Y - 0.25]
    y0 = ys[0]
    R.view('room', 'Parking view', (X - 0.45, -Y + 0.35, 1.6), (-X * 0.4, Y * 0.55, 1.1))
    R.view('pil', 'Pillars', (X * 0.55, y0 - 2.0, 1.5), (0, y0 + 0.6, 1.4))
    R.view('pildes', 'Pillar design', (0.55, y0 - 1.0, 1.35), (0, y0, 1.25))
    R.view('base', 'Pillar base', (0.45, y0 - 0.85, 0.55), (0, y0, 0.25))
    R.view('wall', 'Main wall', (W * 0.15, -Y + 0.5, 1.6), (W * 0.15, Y, 1.35))
    R.view('drive', 'From the drive', (X + 1.2, -Y - 3.2, 1.65), (-X * 0.2, Y * 0.2, 1.3))
    R.view('floor', 'Floor', (X * 0.5, -Y + 0.4, 1.6), (X * 0.1, Y * 0.2, 0))
    R.finish(a['mode'], a['samples'], a['arch_res'], a['furn_res'])
