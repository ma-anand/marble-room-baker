# Rooms of Design 11: many designs per room, up to four stones each (m1 .. m4). blender code; every surface is one piece, the page draws the joints.
import math, bmesh, bpy
from mathutils import Matrix, Vector
from cine import Cine
from common import mats, garden
from villa import down, mull, STONES
from lounge import sofa
from kitchen import stool
R2 = math.radians

# ------------------------------------------------------------ helpers
def start(light, *stones):
    C = Cine(light); mats(C, 'white'); C.quads = {}; C.n = len(stones)
    for i, k in enumerate(stones): surf(C, 'm%d' % (i + 1), k)
    C.pbr('sofaf', 'curly_teddy_natural', .5, sat=.55, val=1.15, normal=.7); C.pbr('rug', 'curly_teddy_natural', .7, normal=1.6); C.plain('screen', (.006, .006, .008), .08); C.plain('steel', (.62, .62, .62), .22, 1); C.plain('flame', (1, .55, .16), emit=60); C.plain('linen', (.82, .79, .73), .9, bump=.5, bump_scale=300); C.plain('cab', (.20, .22, .20), .32, coat=.25); C.plain('cloth', (.42, .30, .20), .9, bump=.5, bump_scale=300)
    return C

def surf(C, n, k): a, size, pol, *vs = STONES[k]; C.pbr(n, a, size, polish=pol, **(dict(val=vs[0], sat=vs[1]) if vs else {}))

def off(o, u, v):
    """another part of the slab for this piece"""
    L = o.data.uv_layers['uv'].data
    for l in L: l.uv = (l.uv[0] + u, l.uv[1] + v)
    return o

def prism(C, n, pts, a, b, mat, plane='xz', bev=0):
    """flat outline (u, v) pulled from a to b along the third axis"""
    f = {'xz': lambda u, v, w: (u, w, v), 'yz': lambda u, v, w: (w, u, v), 'xy': lambda u, v, w: (u, v, w)}[plane]; bm = bmesh.new()
    A = [bm.verts.new(f(u, v, a)) for u, v in pts]; B = [bm.verts.new(f(u, v, b)) for u, v in pts]; bm.faces.new(A); bm.faces.new(B[::-1])
    for i in range(len(pts)): j = (i + 1) % len(pts); bm.faces.new((A[i], A[j], B[j], B[i]))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
    if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bev, segments=2, profile=.5, affect='EDGES')
    return C._obj(n, bm, mat)

def rod(C, n, a, b, r, mat, seg=24):
    a, b = Vector(a), Vector(b); d = b - a; o = C.cyl(n, (0, 0, 0), r, d.length, mat, seg); o.matrix_world = Matrix.Translation((a + b) / 2) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4(); return o

def sector(C, n, cx, cy, r0, r1, a0, a1, z0, z1, mat, k=8):
    """a piece of a ring, for curved steps"""
    P = [(cx + r1 * math.cos(a0 + (a1 - a0) * i / k), cy + r1 * math.sin(a0 + (a1 - a0) * i / k)) for i in range(k + 1)] + [(cx + r0 * math.cos(a1 - (a1 - a0) * i / k), cy + r0 * math.sin(a1 - (a1 - a0) * i / k)) for i in range(k + 1)]
    return prism(C, n, P, z0, z1, mat, 'xy')

def ribbon(C, n, A, B, mat, thick=0, smooth=True):
    """a surface between two lines of points"""
    bm = bmesh.new(); a = [bm.verts.new(p) for p in A]; b = [bm.verts.new(p) for p in B]
    for i in range(len(A) - 1): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
    o = C._obj(n, bm, mat, smooth)
    if thick: m = o.modifiers.new('t', 'SOLIDIFY'); m.thickness = thick; m.offset = 0
    return o

def tube(C, n, P, r, mat):
    c = bpy.data.curves.new(n, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 6; c.use_fill_caps = True; s = c.splines.new('POLY'); s.points.add(len(P) - 1)
    for q, p in zip(s.points, P): q.co = (*p, 1)
    s.use_smooth = True; c.materials.append(C.M[mat]); o = bpy.data.objects.new(n, c); C.scn.collection.objects.link(o); return o

def again(C, o, loc, turn=0, scale=1):
    q = bpy.data.objects.new(o.name, o.data); q.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(turn, 4, 'Z') @ Matrix.Scale(scale, 4); C.scn.collection.objects.link(q); return q

def baluster(C, mat, h=.78):
    shape = getattr(C, 'balshape', 'round')
    """turned marble pillar: square blocks, round shaft with rings"""
    if 'bal' not in C.__dict__:
        S = [(0, .055), (.10, .055), (.105, .038), (.12, .046), (.14, .046), (.155, .032), (.20, .036), (.30, .060), (.38, .066), (.46, .058), (.58, .036), (.68, .029), (.76, .031), (.80, .045), (.83, .045), (.85, .034), (.87, .052), (.90, .055), (1, .055)]
        if shape == 'slim': S = [(0, .05), (.10, .05), (.105, .03), (.13, .036), (.15, .024), (.5, .034), (.85, .024), (.87, .036), (.895, .03), (.90, .05), (1, .05)]
        if shape == 'square': o = C.box('Bal', -.038, .038, -.038, .038, .05, h - .05, mat, .006, 3)
        elif shape == 'oct':
            o = C.loft('Bal', [(0, 0, z * h, r, r) for z, r in ((.08, .040), (.14, .040), (.18, .052), (.5, .060), (.82, .052), (.86, .040), (.92, .040))], mat, 8, 2)
            for f in o.data.polygons: f.use_smooth = False
        else: o = C.loft('Bal', [(0, 0, z * h, r, r) for z, r in S], mat, 32, 2)
        C.scn.collection.objects.unlink(o); C.bal = o
        a = C.box('BalB', -.062, .062, -.062, .062, 0, .085, mat, .004); C.scn.collection.objects.unlink(a); C.balb = a
    return C.bal
def pillar(C, x, y, z, mat, h=.78): baluster(C, mat, h); again(C, C.bal, (x, y, z)); again(C, C.balb, (x, y, z)); again(C, C.balb, (x, y, z + h - .085))
def newel(C, n, x, y, z, h, mat, r=.11):
    C.box(n, x - r, x + r, y - r, y + r, z, z + h, mat, .006); C.box(n + 'c', x - r - .03, x + r + .03, y - r - .03, y + r + .03, z + h, z + h + .05, mat, .008); C.loft(n + 'b', [(x, y, z + h + .05 + .11 - .11 * math.cos(math.pi * q / 16), max(.004, .11 * math.sin(math.pi * q / 16)), max(.004, .11 * math.sin(math.pi * q / 16))) for q in range(17)], mat, 48, 2)

def room(C, W, D, H, floor='m4', back='plaster', cove=True, win=4, lights=((-1.6, 0), (1.6, 0)), power=45):
    """floor, walls, garden window on the left, ceiling with a hidden light"""
    x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2
    C.dims = (x0, x1, y0, y1, H)
    C.box('Floor', x0, x1, y0, y1, -.04, 0, floor, 0); C.box('Right', x1, x1 + .3, y0, y1, 0, H + .3, 'plaster', 0); C.box('Front', x0 - .3, x1 + .3, y0 - .3, y0, 0, H + .3, 'plaster', 0)
    if back: C.box('Back', x0 - .3, x1 + .3, y1, y1 + .3, 0, H + .3, back, 0)
    mull(C, 'Win', y0, y1, x0, 0, H - .1, win, 'y'); C.curtain('C1', y0 + .05, y0 + 1.2, x0 + .24, .02, H - .05, 'sheer', 'y'); C.curtain('C2', y1 - .75, y1 - .06, x0 + .24, .02, H - .05, 'sheer', 'y')
    C.box('Ceil', x0 - .3, x1 + .3, y0 - .3, y1 + .3, H + .18, H + .32, 'ceil', 0)
    if cove:
        m = .55; C.box('Drop', x0 + m, x1 - m, y0 + m, y1 - m, H, H + .08, 'ceil', .004)
        for n, a in dict(a=(x0 + m, x1 - m, y0 + m - .02, y0 + m - .01), b=(x0 + m, x1 - m, y1 - m + .01, y1 - m + .02), c=(x0 + m - .02, x0 + m - .01, y0 + m, y1 - m), d=(x1 - m + .01, x1 - m + .02, y0 + m, y1 - m)).items(): C.box('Cv' + n, *a, H + .085, H + .11, 'led', 0)
    for x, y in lights: down(C, x, y, H if cove else H + .18, power)
    garden(C, x0, y0, y1, H); return x0, x1, y0, y1

def view(C, p, t, lens=20, ex=.7): C.view('main', p, t, lens, 8, exposure=ex)
def photo(C, name, x0, x1, z0, z1, y): C.quads[name] = [(x0, y, z1), (x1, y, z1), (x1, y, z0), (x0, y, z0)]
def art(C, x, y, z, w, h, mat='dark'): C.box('ArF', x - w / 2 - .02, x + w / 2 + .02, y - .035, y, z - .02, z + h + .02, 'brass', .003); C.box('Ar', x - w / 2, x + w / 2, y - .042, y - .034, z, z + h, mat, .002); C.spot((x, y - .9, z + h + 1.1), (0, .45, -1), 45, 42)
def diya(C, x, y, z, s=1.0):
    C.loft('Diya', [(x, y, z, .018 * s, .018 * s), (x, y, z + .008 * s, .02 * s, .02 * s), (x, y, z + .02 * s, .045 * s, .045 * s), (x, y, z + .034 * s, .055 * s, .055 * s), (x, y, z + .034 * s, .05 * s, .05 * s), (x, y, z + .02 * s, .035 * s, .035 * s)], 'brass', 48, 2)
    C.loft('Flame', [(x, y, z + (.03 + q[0]) * s, q[1] * s, q[1] * s) for q in ((0, .003), (.008, .0075), (.018, .0085), (.03, .005), (.044, .0008))], 'flame', 24, 2)
    l = bpy.data.lights.new('fl', 'POINT'); l.energy = 1.6 * s; l.color = (1, .55, .2); l.shadow_soft_size = .01; o = bpy.data.objects.new('fl', l); o.location = (x, y - .02, z + .1 * s); C.scn.collection.objects.link(o)
def bell(C, x, y, z, top):
    C.loft('Bell', [(x, y, z + a, r, r) for a, r in ((0, .075), (.008, .078), (.02, .066), (.06, .05), (.10, .045), (.125, .032), (.135, .012), (.16, .01))], 'brass', 48, 2); C.cyl('BellC', (x, y, z - .012), .013, .03, 'brass'); C.cyl('BellR', (x, y, (z + .15 + top) / 2), .004, top - z - .15, 'brass', 12)
def halo(C, x, y, z, r0, r1, n=48):
    for i in range(n): a = 2 * math.pi * i / n; k = r1 if i % 2 else r1 * .86; rod(C, 'Ray', (x + r0 * math.cos(a), y, z + r0 * math.sin(a)), (x + k * math.cos(a), y, z + k * math.sin(a)), .005, 'brass', 8)
def godframe(C, x, z, y, w=.62, h=.82):
    C.box('GdF', x - w / 2 - .03, x + w / 2 + .03, y - .05, y, z - .03, z + h + .03, 'brass', .006); C.box('Gd', x - w / 2, x + w / 2, y - .056, y - .045, z, z + h, 'linen', .001); photo(C, 'god', x - w / 2, x + w / 2, z, z + h, y - .057)

# ------------------------------------------------------------ staircases
def stairs_float(light):
    C = start(light, 'white', 'goldonyx', 'ivory_'); x0, x1, y0, y1 = room(C, 8.4, 6.6, 5.4, 'm3', cove=True, lights=((-2, -1.6), (2, -1.6)))
    C.box('Feature', x0, x1, y1 - .03, y1, 0, 5.4, 'm2', 0); n = 17; r = .171; g = .27; sx = -2.55; w = 1.2; y = y1 - .03; top = n * r
    for i in range(n - 1):
        a = sx + i * g; off(C.box('St%d' % i, a - .02, a + g + .03, y - w, y, (i + 1) * r - .07, (i + 1) * r, 'm1', .005, 3), i * .37, i * .61); C.box('StL%d' % i, a + .02, a + .035, y - w + .06, y - .06, (i + 1) * r - .082, (i + 1) * r - .071, 'led', 0)
    e = sx + (n - 1) * g; off(C.box('Land', e - .02, x1, y - w - .5, y, top - .07, top, 'm1', .005, 3), 1.1, 2.3); C.box('LandB', e, x1, y - w - .48, y, top - .26, top - .071, 'plaster', .004)
    q = y - w - .02; f = lambda x: (x - sx) / g * r + r
    prism(C, 'Gl', [(sx, .12), (e, f(e) - r + .02), (e, f(e) + .86), (sx, f(sx) + .82)], q - .006, q + .006, 'glass'); rod(C, 'Hr', (sx - .02, q, f(sx) + .84), (e, q, f(e) + .88), .022, 'brass'); C.box('Gl2', e, e + .012, q - .48, q, top + .02, top + 1.02, 'glass', 0); C.box('Gl3', e, x1, q - .49, q - .478, top + .02, top + 1.02, 'glass', 0); rod(C, 'Hr2', (e, q - .484, top + 1.03), (x1, q - .484, top + 1.03), .022, 'brass'); rod(C, 'Hr3', (e, q, f(e) + .88), (e, q - .484, top + 1.03), .022, 'brass')
    for k in range(6): u = sx + .15 + k * (e - sx - .3) / 5; [C.cyl('Pin', (u, q + .0, f(u) - r + d), .02, .05, 'brass', 24, 'y') for d in (.10,)]
    C.plant(-3.45, y1 - .6, 0, 2.3, .22); C.plant(2.9, y1 - .75, 0, 1.5, .2); C.box('Ben', .55, 2.1, y1 - 1.0, y1 - .55, .38, .44, 'wood', .006); [C.box('BenL', a, a + .05, y1 - .95, y1 - .6, 0, .38, 'brass', .003) for a in (.7, 1.9)]
    for k, (dx, dy, z) in enumerate(((0, 0, 3.1), (.28, .2, 3.6), (-.25, .22, 2.7), (.1, -.25, 4.05), (-.2, -.15, 3.4))): X, Y = -1.7 + dx, -.2 + dy; C.loft('Pn%d' % k, [(X, Y, z - .11 * math.cos(math.pi * j / 16), max(.003, .11 * math.sin(math.pi * j / 16)), max(.003, .11 * math.sin(math.pi * j / 16))) for j in range(17)], 'opal', 48, 2); C.cyl('PnW%d' % k, (X, Y, (z + 5.5) / 2 + .05), .003, 5.4 - z, 'brass', 8)
    for x in (-3, -1.4, .2, 1.8, 3.4): C.spot((x, y1 - .7, 5.35), (0, .35, -1), 70, 50)
    view(C, (-1.3, y0 + .3, 1.5), (.1, y1, 2.25), 19); return C

def stairs_royal(light):
    C = start(light, 'cream', 'golden', 'white', 'cream'); x0, x1, y0, y1 = room(C, 9.2, 9.0, 6.0, 'm4', cove=True, lights=((-2.6, -2), (2.6, -2), (-3.6, .2), (3.6, .2)), power=60); n = 16; r = .165; g = .30; hw = 1.45; ys = -1.55; top = n * r
    for i in range(n - 1):
        a = ys + i * g; z = (i + 1) * r; off(C.box('St%d' % i, -hw - .05, hw + .05, a - .035, a + g + .01, z - .035, z, 'm1', .008, 3), .43 * i, .7 * i); off(C.box('Ri%d' % i, -hw, hw, a, a + .02, z - r, z - .035, 'm2', 0), .31 * i, 0)
    e = ys + (n - 1) * g; C.box('RiT', -hw, hw, e, e + .02, top - r, top - .035, 'm2', 0)
    for s in (-1, 1): prism(C, 'Str%d' % s, [(ys, 0), (e, 0), (e, top - .036), (e - .02, top - .036), (ys + g, r * 1 + .0), (ys, r - .04)], s * hw - .02 * s - .06, s * hw - .02 * s + .06, 'm3', 'yz')
    off(C.box('Land', x0, x1, e - .03, y1, top - .035, top, 'm1', .006, 3), 2, 3); C.box('LandB', x0, x1, e + .03, y1, top - .3, top - .036, 'plaster', 0)
    C.box('UwL', x0, -hw, e + .5, e + .62, 0, top - .3, 'plaster', 0); C.box('UwR', hw, x1, e + .5, e + .62, 0, top - .3, 'plaster', 0); C.box('UwM', -hw, hw, e + .02, e + .1, 0, top - .3, 'plaster', 0)
    C.box('Feat', -2.2, 2.2, y1 - .04, y1, top, 6.0, 'm2', 0)
    for s in (-1, 1): C.box('FeB%d' % s, s * 2.22 - .012, s * 2.22 + .012, y1 - .07, y1, top, 6, 'brass', .002); C.box('FeL%d' % s, s * 2.3 - .015, s * 2.3 + .015, y1 - .03, y1 - .01, top, 6, 'led', 0)
    f = lambda y: (y - ys) / g * r + r
    for s in (-1, 1):
        X = s * (hw - .09)
        for i in range(n - 1):
            y = ys + (i + .5) * g; pillar(C, X, y, (i + 1) * r, 'm3', .74)
        prism(C, 'Rail%d' % s, [(ys + .06, f(ys + .06) + .66), (e, f(e) + .66), (e, f(e) + .76), (ys + .06, f(ys + .06) + .76)], X - .085, X + .085, 'm3', 'yz', .012); newel(C, 'Nw%d' % s, X, ys - .10, 0, 1.12, 'm3', .13); newel(C, 'Nt%d' % s, X, e + .12, top, 1.0, 'm3', .12)
        a, b = sorted((s * (hw + .12), s * 4.6)); k = int((b - a) / .22)
        for i in range(k): pillar(C, a + (i + .5) * (b - a) / k, e + .1, top, 'm3', .78)
        C.box('RailL%d' % s, a, b, e + .015, e + .185, top + .78, top + .88, 'm3', .012)
        C.box('Con%d' % s, s * 3.05 - .7, s * 3.05 + .7, e + .12, e + .5, .80, .85, 'm1', .005); [C.box('ConL', s * 3.05 + q - .02, s * 3.05 + q + .02, e + .2, e + .46, 0, .80, 'brass', .003) for q in (-.62, .62)]; C.place('brass_vase_01', (s * 3.05 - .4, e + .32, .85), 0, height=.4); C.place('ceramic_vase_02', (s * 3.05 + .35, e + .32, .85), 0); art(C, s * 3.05, e + .5, 1.2, 1.0, 1.0)
    C.place('Chandelier_03', (0, .5, 3.75), 0, height=1.6); old = set(bpy.data.objects); C.area((0, .5, 5.6), (0, 0, -1), 2, 2, 120); [setattr(o, 'visible_glossy', False) for o in set(bpy.data.objects) - old]
    for x in (-1.6, 0, 1.6): C.spot((x, y1 - .8, 5.9), (0, .35, -1), 90, 50)
    C.plant(-2.3, -1.1, 0, 1.5, .22); C.plant(2.3, -1.1, 0, 1.5, .22); view(C, (.0, y0 + .3, 1.6), (0, y1, 2.35), 19, .75); return C

def bars(C, P, h, mat='black', top='woodv', step=.11):
    """steel bars with a wood handrail along a line of floor points"""
    for a, b in zip(P, P[1:]):
        a, b = Vector(a), Vector(b); n = max(1, round((b - a).to_2d().length / step))
        for i in range(n + 1): p = a + (b - a) * i / n; C.box('Bar', p.x - .007, p.x + .007, p.y - .007, p.y + .007, p.z, p.z + h, mat, 0)
        rod(C, 'Hand', a + Vector((0, 0, h + .02)), b + Vector((0, 0, h + .02)), .03, top)

def stairs_l(light):
    C = start(light, 'black', 'white', 'travertine', 'white'); x0, x1, y0, y1 = room(C, 7.8, 7.4, 5.6, 'm4', lights=((-1.8, -1.8), (1.0, -1.8), (-1.8, .8))); r, g, w = .17, .28, 1.25
    C.box('RW', x1 - .03, x1, y0, y1, 0, 5.6, 'm3', 0); n1 = 7; ya = y1 - w - n1 * g; X = x1 - .03 - w
    def step(i, a, b, c, d, z, riser): off(C.box('St%d' % i, a, b, c, d, z - .035, z, 'm1', .006, 3), .47 * i, .31 * i); off(C.box('Ri%d' % i, *riser, z - r, z - .035, 'm2', 0), .3 * i, 0)
    for i in range(n1): a = ya + i * g; z = (i + 1) * r; step(i, X - .03, x1 - .03, a - .03, a + g + .01, z, (X, x1 - .03, a, a + .02)); C.box('Und%d' % i, X, x1 - .03, a + .02, a + g + .02, 0, z - .036, 'plaster', 0)
    zl = (n1 + 1) * r; step(20, X - .03, x1 - .03, y1 - w - .03, y1, zl, (X, x1 - .03, y1 - w, y1 - w + .02)); C.box('UndL', X, x1 - .03, y1 - w + .02, y1, 0, zl - .036, 'plaster', 0); n2 = 9
    for i in range(n2): a = X - i * g; z = zl + (i + 1) * r; step(21 + i, a - g - .01, a + .03, y1 - w, y1, z, (a - .02, a, y1 - w, y1)); prism(C, 'Un%d' % i, [(a, z - .036), (a - g, z - .036), (a - g, z - .30), (a, z - .30 - r)], y1 - w + .02, y1, 'plaster')
    e = X - n2 * g; zt = zl + (n2 + 1) * r; off(C.box('RiT', e - .02, e, y1 - w, y1, zt - r, zt - .035, 'm2', 0), 1, 0); off(C.box('Up', x0, e + .03, y1 - w - .6, y1, zt - .035, zt, 'm1', .006, 3), 3, 1); C.box('UpB', x0, e - .02, y1 - w - .58, y1, zt - .3, zt - .036, 'plaster', 0)
    q = X + .05; bars(C, [(q, ya + .1, r), (q, y1 - w - .0, r * (n1 + .9))], .9); bars(C, [(q, y1 - w + .05, zl), (X - .05, y1 - w + .05, zl)], .95); bars(C, [(X - .1, y1 - w + .05, zl + r), (e, y1 - w + .05, zt - .02)], .9); bars(C, [(e, y1 - w + .05, zt), (e, y1 - w - .55, zt), (x0 + .1, y1 - w - .55, zt)], .95)
    for y in (-2, 0, 2): C.spot((x1 - .8, y, 5.5), (.4, 0, -1), 80, 50)
    for x in (-1, 1): C.spot((x, y1 - .8, 5.5), (0, .4, -1), 60, 50)
    for i in (1, 3, 5): C.box('SL%d' % i, x1 - .04, x1 - .028, ya + i * g + .05, ya + i * g + .2, (i + 1) * r + .18, (i + 1) * r + .22, 'led', 0)
    art(C, .3, y1, .9, .9, 1.0, 'dark'); C.plant(-1.6, y1 - .6, 0, 1.9, .22); C.place('modern_arm_chair_01', (-1.9, .6, 0), 60); C.place('side_table_tall_01', (-1.15, 1.2, 0), 0, height=.5); C.box('Rug', -3, -.5, -.6, 1.7, 0, .02, 'rug', .008)
    view(C, (-1.7, y0 + .3, 1.55), (.9, y1, 2.15), 19); return C

def stairs_curve(light):
    C = start(light, 'white', 'white', 'goldonyx', 'white'); x0, x1, y0, y1 = room(C, 9.0, 8.4, 6.0, 'm4', lights=((-2.8, -2), (2.9, -2.4), (-2.6, 1))); cx, cy, r0, r1 = .55, .55, 1.05, 2.45; n = 17; r = .172; A0, A1 = R2(-118), R2(90); da = (A1 - A0) / (n - 1); top = n * r
    C.box('Feature', -1.2, x1, y1 - .03, y1, 0, 6, 'm3', 0); C.box('FeB', -1.225, -1.2, y1 - .06, y1, 0, 6, 'brass', .002)
    P = lambda R, a, z: (cx + R * math.cos(a), cy + R * math.sin(a), z)
    for i in range(n - 1):
        a = A0 + i * da; z = (i + 1) * r; off(sector(C, 'St%d' % i, cx, cy, r0 - .02, r1 + .02, a - .018, a + da + .004, z - .04, z, 'm1'), .5 * i, .3 * i); o = sector(C, 'Ri%d' % i, cx, cy, r0, r1, a, a + .012, z - r, z - .04, 'm2', 2); off(o, .3 * i, 0)
    o = sector(C, 'RiT', cx, cy, r0, r1, A1, A1 + .012, top - r, top - .04, 'm2', 2); m = 96; S = lambda t: (t * (n - 1)) * r
    lo = lambda R: [P(R, A0 + (A1 - A0) * i / m, max(-.02, S(i / m) - .20)) for i in range(m + 1)]; hi = lambda R: [P(R, A0 + (A1 - A0) * i / m, S(i / m) + r * .55) for i in range(m + 1)]
    ribbon(C, 'Sof', lo(r0), lo(r1), 'plaster'); ribbon(C, 'StI', lo(r0 - .012), [P(r0 - .012, A0 + (A1 - A0) * i / m, S(i / m) + r + .05) for i in range(m + 1)], 'm2', .03); ribbon(C, 'StO', lo(r1 + .012), [P(r1 + .012, A0 + (A1 - A0) * i / m, S(i / m) + r + .05) for i in range(m + 1)], 'm2', .03)
    for R in (r0 - .012, r1 + .012):
        g0 = [P(R, A0 + (A1 - A0) * i / m, S(i / m) + r + .05) for i in range(m + 1)]; g1 = [(x, y, z + .86) for x, y, z in g0]; ribbon(C, 'GlC', g0, g1, 'glass', .01); tube(C, 'HrC', g1, .024, 'brass'); tube(C, 'HrB', g0, .012, 'brass')
    off(C.box('Up', x0, cx, cy + r0 - .1, y1, top - .04, top, 'm1', .006, 3), 2, 1); C.box('UpB', x0, cx - .01, cy + r0 - .08, y1, top - .3, top - .041, 'plaster', 0); yy = cy + r0 - .09
    C.box('GlU', x0 + .1, cx, yy - .005, yy + .005, top + .02, top + 1.0, 'glass', 0); rod(C, 'HrU', (x0 + .1, yy, top + 1.02), (cx, yy, top + 1.02), .024, 'brass')
    for R, z in ((.75, 4.3), (.52, 3.9), (.32, 3.5)):
        C.torus('Rg%g' % R, (cx, cy, z), R, .02, 'brass'); C.torus('RgL%g' % R, (cx, cy, z - .024), R, .012, 'ring' if 'ring' in C.M else 'led'); [C.cyl('Wr', (cx + R * math.cos(k * 2.094 + R), cy + R * math.sin(k * 2.094 + R), (z + 6.05) / 2), .0025, 6.05 - z, 'black', 8) for k in range(3)]
    C.plant(cx, cy, 0, 2.0, .3); C.plant(3.7, 3.2, 0, 1.8, .22); C.place('modern_arm_chair_01', (-2.9, 1.2, 0), 70); C.place('side_table_tall_01', (-2.3, 1.9, 0), 0, height=.5)
    for x in (0, 1.5, 3.1): C.spot((x, y1 - .8, 5.9), (0, .35, -1), 90, 50)
    view(C, (-1.5, y0 + .3, 1.55), (.45, 1.5, 2.1), 19); return C

# ------------------------------------------------------------ pooja rooms
def arch(cx, w, z0, zs, k=32, pt=1.18):
    """points of a slightly pointed arch, left foot to right foot"""
    q = [(cx - w * math.cos(math.pi * i / k), zs + w * pt * math.sin(math.pi * i / k)) for i in range(k + 1)]; return [(cx - w, z0)] + q + [(cx + w, z0)]

def pooja_arch(light):
    C = start(light, 'white', 'goldonyx', 'cream', 'white'); H = 3.3; x0, x1, y0, y1 = room(C, 5.0, 5.0, H, 'm4', back=None, lights=((-1.3, -.8), (1.3, -.8)), win=3); w = .92; z0, zs = .5, 1.75; A = arch(0, w, z0, zs)
    prism(C, 'WallB', [(x0, 0), (x0, H + .2), (x1, H + .2), (x1, 0), (w, 0)] + [(p[0], p[1]) for p in A[::-1]][1:-1] + [(-w, 0)], y1, y1 + .4, 'm2')
    B = arch(0, w + .20, z0, zs, pt=1.16); prism(C, 'Frame', [(-w - .2, z0)] + B[1:-1] + [(w + .2, z0)] + [(w, z0)] + A[1:-1][::-1] + [(-w, z0)], y1 - .10, y1 + .02, 'm1')
    B2 = arch(0, w + .23, z0, zs, pt=1.16); ribbon(C, 'FrL', [(p[0], y1 - .004, p[1]) for p in B2], [(p[0], y1 - .03, p[1]) for p in B2], 'led', .012)
    C.box('NBack', -w - .1, w + .1, y1 + .4, y1 + .5, 0, H, 'm1', 0); prism(C, 'NLed', [(p[0] * .97, p[1] - .02) for p in A], y1 + .30, y1 + .31, 'led') if False else None
    ribbon(C, 'NL', [(p[0] * .985, y1 + .36, p[1] - .02) for p in A[1:-1]], [(p[0] * .985, y1 + .385, p[1] - .02) for p in A[1:-1]], 'led', .008)
    for i, (d, z) in enumerate(((.75, .17), (.42, .34), (.12, .5))): C.box('Pl%d' % i, -1.75 + i * .22, 1.75 - i * .22, y1 - d, y1 + .4 if i == 2 else y1, z - .17, z, 'm3', .006, 3); C.box('PlL%d' % i, -1.65 + i * .22, 1.65 - i * .22, y1 - d + .02, y1 - d + .03, z - .175, z - .168, 'led', 0) if i else None
    C.box('PlI', -w, w, y1 - .12, y1 + .4, .33, .5, 'm3', .004); halo(C, 0, y1 + .385, 1.72, .56, .86); godframe(C, 0, 1.28, y1 + .39, .62, .84); C.box('Ast', -.5, .5, y1 + .06, y1 + .36, .5, .72, 'm3', .005, 3)
    for x in (-.4, -.2, 0, .2, .4): diya(C, x, y1 + .14, .72, 1.1)
    for s in (-1, 1): bell(C, s * .60, y1 + .1, 2.12, 2.55); diya(C, s * 1.35, y1 - .30, .34, 1.6); C.place('brass_vase_01', (s * 1.1, y1 - .58, .17), 0, height=.42); C.place('anthurium_botany_01', (s * 1.1, y1 - .58, .52), s * 40, .9, part=1 + s); C.box('Wd%d' % s, s * 2.16 - .3, s * 2.16 + .3, y1 - .06, y1, 0, H, 'wood', 0); [C.box('WdF', s * 2.16 - .3 + k * .1, s * 2.16 - .26 + k * .1, y1 - .10, y1 - .05, 0, H, 'woodv', .003) for k in range(6)]
    C.place('brass_pot_01', (-.62, y1 - .28, .34), 20, height=.17); C.place('brass_goblets', (.62, y1 - .28, .34), 0); C.box('Mat', -.75, .75, .2, 1.1, 0, .018, 'cloth', .006); C.spot((0, y1 - 1.2, H - .05), (0, .6, -1), 90, 46); [C.spot((s * 1.5, y1 - .7, H - .05), (0, .3, -1), 45, 46) for s in (-1, 1)]
    view(C, (.25, y0 + .25, 1.4), (-.02, y1, 1.62), 21); return C

def pooja_temple(light):
    C = start(light, 'white', 'goldonyx', 'cream', 'cream'); H = 3.7; x0, x1, y0, y1 = room(C, 5.6, 5.4, H, 'm4', back='plaster', lights=((-1.7, -.6), (1.7, -.6)), win=3); yb = y1 - .12; d = 1.05; hw = 1.05
    for i in range(27): u = x0 + .5 + i * .18; C.box('Sl%d' % i, u, u + .05, y1 - .05, y1, 0, H, 'woodv', .004) if abs(u) > .2 else None
    for i, (a, z) in enumerate(((.42, .16), (.21, .32), (0, .48))): C.box('Pl%d' % i, -hw - .18 - a, hw + .18 + a, yb - d - .16 - a, yb, z - .16, z, 'm3', .007, 3); C.box('PlL%d' % i, -hw - .1 - a, hw + .1 + a, yb - d - .13 - a, yb - d - .12 - a, z - .168, z - .161, 'led', 0) if i else None
    C.box('Bk', -hw, hw, yb - .05, yb, .48, 2.1, 'm2', 0); S = [(0, .10), (.05, .10), (.06, .085), (.09, .095), (.11, .075), (.13, .07), (.5, .064), (.86, .06), (.88, .075), (.90, .068), (.93, .10), (1, .105)]
    for x in (-hw + .06, hw - .06):
        for y in (yb - d + .06, yb - .12): C.loft('Pil', [(x, y, .48 + q * 1.5, r, r) for q, r in S], 'm1', 48, 2); C.box('PilB', x - .12, x + .12, y - .12, y + .12, .48, .56, 'm1', .005); C.box('PilT', x - .13, x + .13, y - .13, y + .13, 1.96, 2.06, 'm1', .005)
    A = arch(0, hw - .18, 1.62, 1.62, pt=.42); prism(C, 'Ar', [(-hw + .12, 1.62)] + [(-hw + .12, 2.06), (hw - .12, 2.06), (hw - .12, 1.62)] + A[1:-1][::-1], yb - d + .01, yb - d + .10, 'm1')
    for i, (a, z, h) in enumerate(((.16, 2.06, .07), (.10, 2.13, .05), (.20, 2.18, .06), (.04, 2.24, .10))): C.box('Co%d' % i, -hw - a, hw + a, yb - d - a, yb, z, z + h, 'm1', .008, 3)
    def tower(x, y, z, w, h):
        K = 14; rings = []
        for q in range(K + 1): t = q / K; rad = w * (1 - t ** 2.1 * .78); rings += [(x, y, z + h * t, rad, rad), (x, y, z + h * (t + .035), rad * .985, rad * .985), (x, y, z + h * (t + .042), rad * .94, rad * .94)] if q < K else [(x, y, z + h, rad, rad)]
        C.loft('Tw', rings, 'm1', 64, 4.5); r = w * .22; zz = z + h; C.loft('Am', [(x, y, zz, r, r), (x, y, zz + r * .25, r * 1.5, r * 1.5), (x, y, zz + r * .7, r * 1.5, r * 1.5), (x, y, zz + r, r * .7, r * .7)], 'm1', 48, 2)
        k = w * .30; C.loft('Ka', [(x, y, zz + r + q * k, max(.002, a * k), max(.002, a * k)) for q, a in ((0, .5), (.15, .3), (.3, .75), (.6, .95), (.9, .75), (1.1, .35), (1.2, .5), (1.3, .3), (1.8, .1), (2.3, .01))], 'brass', 48, 2)
    tower(0, yb - d / 2, 2.34, .46, .80); [tower(s * .80, yb - d / 2, 2.34, .22, .42) for s in (-1, 1)]
    halo(C, 0, yb - .06, 1.42, .42, .60, 40); godframe(C, 0, 1.06, yb - .055, .52, .70); C.box('Ast', -.42, .42, yb - .48, yb - .06, .48, .74, 'm3', .006, 3)
    for x in (-.3, -.1, .1, .3): diya(C, x, yb - .38, .74, 1.0)
    for s in (-1, 1): bell(C, s * .5, yb - d + .22, 1.62, 2.06); diya(C, s * .8, yb - d - .05, .48, 1.5); C.place('brass_vase_01', (s * 1.75, yb - .45, 0), 0, height=.6); C.place('anthurium_botany_01', (s * 1.75, yb - .45, .5), s * 40, 1.0, part=1 + s)
    C.spot((0, yb - .5, 2.03), (0, .25, -1), 35, 110); C.box('Mat', -.7, .7, .1, 1.0, 0, .018, 'cloth', .006); [C.spot((x, y1 - 1.6, H - .05), (0, .5, -1), 80, 44) for x in (-1.1, 1.1)]
    view(C, (.6, y0 + .25, 1.45), (-.05, y1, 1.75), 21); return C

# ------------------------------------------------------------ balconies
def balcony(light, kind, bal='round'):
    C = start(light, 'white' if kind == 'pillar' else 'black', 'travertine', 'cream'); C.balshape = bal; W, D, H = 3.4, 7.6, 3.0; x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2; Z = -3.7
    C.box('Floor', x0, x1, y0, y1, -.04, 0, 'm3', 0); C.box('Slab', x0 - .02, x1, y0, y1 + .02, -.3, -.041, 'plaster', .004); C.box('Wall', x1, x1 + .3, y0, -1.7, 0, H, 'm2', 0); C.box('Wall2', x1, x1 + .3, 1.5, y1 + .2, 0, H, 'm2', 0); C.box('WallT', x1, x1 + .3, -1.7, 1.5, 2.5, H, 'm2', 0); C.box('Front', x0, x1 + .3, y0 - .3, y0, 0, H, 'plaster', 0)
    mull(C, 'Dr', -1.7, 1.5, x1 + .12, 0, 2.5, 3, 'y'); C.curtain('Cu', -1.6, -.5, x1 + .45, .02, 2.45, 'sheer', 'y'); C.box('InF', x1 + .3, x1 + 4, -4, 4, -.04, 0, 'wood', 0); C.box('InB', x1 + 4, x1 + 4.2, -4, 4, 0, H, 'plaster', 0); C.box('InC', x1 + .3, x1 + 4, -4, 4, H, H + .1, 'ceil', 0); C.box('InS', x1 + .3, x1 + 4, 4, 4.2, 0, H, 'plaster', 0); C.area((x1 + 2.2, 0, H - .1), (0, 0, -1), 2, 3, 110)
    C.box('Soff', x0 - .1, x1 + .3, y0 - .3, y1 + .2, H, H + .04, 'wood', 0); C.box('Roof', x0 - .12, x1 + .3, y0 - .3, y1 + .22, H + .041, H + .34, 'plaster', .004); [down(C, 0, y, H, 45) for y in (-2.6, -.8, 1.0, 2.8)]; C.box('SofL', x1 - .03, x1 - .015, y0, y1, H - .02, H - .008, 'led', 0)
    X, Y = x0 + .12, y1 - .12
    if kind == 'glass':
        C.box('K1', x0, x0 + .2, y0, y1, 0, .14, 'm1', .005); C.box('K2', x0 + .2, x1, y1 - .2, y1, 0, .14, 'm1', .005); k = 5
        for i in range(k): a = y0 + (y1 - .1 - y0) * i / k; C.box('G%d' % i, x0 + .094, x0 + .106, a + .01, a + (y1 - .1 - y0) / k - .01, .14, 1.05, 'glass', 0)
        for i in range(2): a = x0 + .1 + (W - .1) * i / 2; C.box('H%d' % i, a + .01, a + (W - .1) / 2 - .01, y1 - .106, y1 - .094, .14, 1.05, 'glass', 0)
        rod(C, 'R1', (x0 + .1, y0, 1.07), (x0 + .1, y1 - .1, 1.07), .025, 'brass'); rod(C, 'R2', (x0 + .1, y1 - .1, 1.07), (x1, y1 - .1, 1.07), .025, 'brass')
    else:
        C.box('K1', x0, x0 + .24, y0, y1, 0, .12, 'm1', .006); C.box('K2', x0 + .24, x1, y1 - .24, y1, 0, .12, 'm1', .006); C.box('T1', x0, x0 + .24, y0, y1, .90, 1.0, 'm1', .014, 4); C.box('T2', x0 + .24, x1, y1 - .24, y1, .90, 1.0, 'm1', .014, 4)
        n = 30; [pillar(C, X, y0 + .1 + i * .235, .12, 'm1', .78) for i in range(n) if y0 + .1 + i * .235 < y1 - .3 and i % 10 != 9]; [pillar(C, x0 + .42 + i * .235, Y, .12, 'm1', .78) for i in range(12)]
        for y in (y0 + .1 + 9 * .235, y0 + .1 + 19 * .235, y1 - .12): C.box('Po', x0 - .008, x0 + .248, y - .125, y + .125, .0, 1.06, 'm1', .008); C.box('Pc', x0 - .03, x0 + .27, y - .15, y + .15, 1.06, 1.11, 'm1', .01)
    C.place('outdoor_table_chair_set_01', (.45, 1.2, 0), 25); C.plant(1.25, 3.2, 0, 1.9, .24); C.place('potted_plant_01', (1.2, -2.5, 0), 40, 1.2); C.place('potted_plant_01', (-1.1, 3.1, 0), 10, 1.0)
    for y in (2.3, 3.2): C.box('WlB', x1 - .07, x1, y - .05, y + .05, 1.75, 2.05, 'brass', .004); C.spot((x1 - .1, y, 2.06), (-.12, 0, 1), 18, 80); C.spot((x1 - .1, y, 1.74), (-.12, 0, -1), 18, 80)
    def ground():
        C.box('Earth', -70, 70, -50, 70, -.3, -.08, 'lawnbed', 0); C.lawn([(-13, -1.8, -4, 16), (-1.8, 9, 5, 16)]); C.lawn([(-34, -13, -14, 34), (-13, 20, 16, 34)], step=.9, big=2.5)
        for k, x, y, h in (('island_tree_01', -9, 6, 8), ('jacaranda_tree', -15, 15, 13), ('tree_small_02', -4.5, 10, 5.5), ('island_tree_02', 4, 15, 8), ('jacaranda_tree', 9, 22, 14), ('island_tree_02', -17, 0, 9)): C.place(k, (x, y, 0), 40 * x, height=h)
        for i in range(24): C.place('shrub_02', (-12 + i * .9, 16.4 + .4 * (i % 2), 0), i * 50, .8, part=i)
        C.slabs('Path', 'xy', -3.4, -2.2, -4, 14, -.05, 'floor', 1.2, 1.0, thick=.06, gap=.12, match='random'); C.horizon(0, 6, 40, 34)
        for x, y in ((-9, 5, ), (-4.5, 9.2), (4, 14)): C.spot((x, y, .1), (0, .25, 1), 260, 75)
        for i in range(6): C.cyl('Bol', (-1.95, -2 + i * 2.6, .25), .035, .5, 'black', 24); C.cyl('BolL', (-1.95, -2 + i * 2.6, .46), .036, .03, 'lamp', 24)
    C.moved(Matrix.Translation((0, 0, Z)), ground); C.sky('belfast_sunset_puresky', 200, .5) if C.dusk else (C.sky('kloofendal_48d_partly_cloudy_puresky', 60, .9), C.sun((.6, .4, -.6), 4))
    view(C, (.35, y0 + .25, 1.55), (-.62, y1, 1.15), 20, .75); return C

# ------------------------------------------------------------ kitchens
def run(C, L, sink=None, hob=None, upper=(), splash=.62, face='cab', open_=(), top='m1', d=.64, tall=None):
    """a line of units, 0 to L along x, its back on the wall y = 0, doors towards -y"""
    n = max(1, round(L / .6)); w = L / n; C.box('Plin', .02, L - .02, -d + .07, -.01, 0, .1, 'black', 0); C.box('Carc', .005, L - .005, -d + .045, -.01, .1, .85, 'black', 0)
    for i in range(n):
        a, b = i * w + .002, (i + 1) * w - .002
        for p, q in (((.105, .84),) if i % 3 == 1 else ((.105, .47), (.475, .84))): C.box('Dr', a, b, -d + .02, -d + .042, p, q, face, .002); C.box('DrH', a + .08, b - .08, -d + .004, -d + .02, q - .035, q - .025, 'brass', .002)
    C.box('Top', 0, L, -d, 0, .86, .90, top, .004, 3)
    if splash: C.box('Spl', 0, L, -.015, 0, .90, .90 + splash, 'm2', 0)
    for a, b in upper:
        k = max(1, round((b - a) / .6)); z0 = .90 + splash; C.box('UpC', a, b, -.33, -.0, z0, z0 + .85, 'black', 0); C.box('UpL', a + .03, b - .03, -.30, -.285, z0 - .012, z0 - .001, 'led', 0)
        for i in range(k): u = a + (b - a) * i / k; C.box('UpD', u + .002, u + (b - a) / k - .002, -.352, -.331, z0 - .015, z0 + .85, face, .002)
        C.area(((a + b) / 2, -.2, z0 - .03), (0, .2, -1), b - a - .1, .03, 9 * (b - a))
    if hob is not None:
        C.box('Hob', hob - .38, hob + .38, -.56, -.10, .90, .907, 'hob', .002); [C.torus('Hr', (hob + q * .19, -.33, .9075), .09, .0015, 'steel', 48) for q in (-1, 1)]; C.place('brass_pot_01', (hob - .19, -.33, .908), 30, height=.16); C.box('Hd', hob - .45, hob + .45, -.42, -.005, 1.75, 1.80, 'brass', .004); C.box('HdC', hob - .16, hob + .16, -.30, -.005, 1.80, 3.0, face, .003); C.spot((hob, -.25, 1.74), (0, 0, -1), 14, 110)
    if sink is not None: C.box('Sk', sink - .36, sink + .36, -.55, -.13, .9005, .904, 'steel', .001); C.box('SkI', sink - .34, sink + .34, -.53, -.15, .9041, .9045, 'hob', 0); C.cyl('Tp', (sink, -.09, 1.08), .014, .36, 'brass'); C.cyl('TpA', (sink, -.19, 1.26), .012, .22, 'brass', 32, 'y'); C.cyl('TpB', (sink, -.30, 1.22), .013, .08, 'brass')

def at(x, y, deg): return Matrix.Translation((x, y, 0)) @ Matrix.Rotation(R2(deg), 4, 'Z')
def fridge(C, x, y1, face): [C.box('Tl%d' % i, x + i * .62, x + i * .62 + .614, y1 - .68, y1 - .001, .1, 2.37, face, .003) for i in (0, 1)]; [C.box('TlH%d' % i, x + .585 + i * .06, x + .597 + i * .06, y1 - .705, y1 - .685, .9, 1.9, 'brass', .003) for i in (0, 1)]; C.box('TlP', x + .02, x + 1.22, y1 - .6, y1, 0, .1, 'black', 0)

def kitchen_l(light):
    C = start(light, 'white', 'white', 'black', 'travertine'); H = 3.1; x0, x1, y0, y1 = room(C, 6.4, 5.8, H, 'm4', lights=((-1.8, -.6), (1.2, -.6), (-1.6, 1.9), (0, 1.9), (1.6, 1.9))); L = x1 - x0 - .55 - 1.26
    fridge(C, x0 + .5, y1, 'cab'); C.moved(at(x0 + .55 + 1.22, y1, 0), lambda: run(C, L + .04, hob=1.5, upper=((0, 1.0), (2.0, L - .3)))); C.moved(at(x1, y1 - .63, -90), lambda: run(C, 3.4, sink=1.3, upper=((2.1, 3.4),))); C.box('Win2', x1 - .02, x1 + .0, y1 - 2.55, y1 - 1.05, 1.55, 2.35, 'plaster', 0)
    C.box('Shf', x1 - .26, x1, y1 - 2.6, y1 - .85, 1.62, 1.66, 'wood', .003); [C.place(k, (x1 - .13, y1 - 1.05 - i * .36, 1.66), i * 40, height=h) for i, (k, h) in enumerate((('ceramic_vase_02', .28), ('jug_01', .22), ('ceramic_vase_04', .24), ('wooden_bowl_02', None)))]
    a, b, c, e = -1.75, .55, -.95, -.05; C.box('IsTop', a, b, c, e, .84, .90, 'm3', .005, 3); [C.box('IsE%d' % i, q, q + .06, c, e, 0, .841, 'm3', .004) for i, q in enumerate((a, b - .06))]; C.box('IsB', a + .06, b - .06, c + .32, e - .04, .06, .84, 'woodv', .003); C.box('IsL', a + .1, b - .1, c + .30, c + .312, .825, .838, 'led', 0); [stool(C, -1.3 + i * .72, c - .16) for i in range(3)]
    for i in range(3): x = -1.3 + i * .72; C.cyl('Pn%d' % i, (x, -.5, 1.98), .05, .34, 'brass'); C.cyl('PnL%d' % i, (x, -.5, 1.806), .042, .006, 'lamp'); C.cyl('PnW%d' % i, (x, -.5, 2.65), .003, 1.0, 'black', 8); C.spot((x, -.5, 1.79), (0, 0, -1), 16, 70)
    C.place('wooden_bowl_01', (.0, -.45, .90), 20, 1.2); C.place('ceramic_vase_01', (-1.45, -.4, .90), 0, height=.28); C.place('potted_plant_04', (1.05, y1 - .25, .90), 0, 1.0); C.plant(x0 + .5, .9, 0, 1.8); view(C, (-1.5, y0 + .25, 1.5), (.75, y1, 1.2), 20); return C

def kitchen_u(light):
    C = start(light, 'cream', 'cream', 'golden', 'cream'); C.plain('cab', (.80, .77, .70), .3, coat=.25); H = 3.0; C.M['cab'] = C.M['lac']; x0, x1, y0, y1 = room(C, 5.4, 5.4, H, 'm4', lights=((-1.1, -.9), (1.1, -.9), (-1.1, .9), (1.1, .9)), win=3); W = x1 - x0
    C.moved(at(x0 + .30, y1, 0), lambda: run(C, W - .30, hob=2.4, upper=((.05, 1.75), (3.05, W - .45)))); C.moved(at(x1, y1 - .63, -90), lambda: run(C, 2.9, upper=((.0, 2.9),), face='m3'))
    C.moved(at(x0 + .30, y1 - .63 - 2.9, 90), lambda: run(C, 2.9, sink=1.4, splash=0, face='m3')); C.box('Low', x0 + .06, x0 + .30, y1 - .63 - 2.9, y1, 0, .90, 'm1', .003)
    C.place('potted_plant_04', (x0 + .5, .2, .90), 0, 1.0); C.place('jug_01', (x0 + .55, y1 - .4, .90), 30, height=.24); C.place('wooden_bowl_01', (x1 - .35, .7, .90), 0, 1.1); C.place('ceramic_vase_02', (x1 - .3, 1.5, .90), 0, height=.3); C.place('ceramic_vase_04', (1.2, y1 - .25, .90), 0, height=.22); C.box('RugK', -.65, .65, -1.4, .9, 0, .012, 'cloth', .004)
    x = 0; C.torus('Rg', (x, .2, 2.35), .45, .018, 'brass'); C.torus('RgL', (x, .2, 2.33), .45, .011, 'led'); [C.cyl('Wr', (x + .45 * math.cos(k * 2.094), .2 + .45 * math.sin(k * 2.094), 2.72), .0025, .72, 'black', 8) for k in range(3)]
    view(C, (.15, y0 + .22, 1.55), (-.02, y1, 1.2), 19, .75); return C

def kitchen_parallel(light):
    C = start(light, 'black', 'white', 'white', 'white'); H = 3.0; x0, x1, y0, y1 = room(C, 4.2, 6.6, H, 'm4', cove=False, lights=((0, -1.6), (0, .2), (0, 2.0))); D = y1 - y0
    C.moved(at(x1, y1 - .35, -90), lambda: run(C, 5.0, hob=2.2, upper=((0, 1.6), (2.8, 5.0)))); C.moved(at(x0 + .30, y1 - .35 - 5.0, 90), lambda: run(C, 5.0, sink=2.6, splash=0)); C.box('Low', x0 + .06, x0 + .30, y1 - 5.35, y1, 0, .90, 'm1', .003)
    C.box('Fe', x0, x1, y1 - .03, y1, 0, H, 'm3', 0); C.box('Ns', -.75, .75, y1 - .34, y1 - .03, .42, .47, 'm1', .004); C.box('NsL', -.7, .7, y1 - .06, y1 - .045, .405, .418, 'led', 0); C.plant(0, y1 - .2, .47, 1.1, .13); [C.box('Sh%d' % i, -.7, .7, y1 - .22, y1 - .03, z, z + .035, 'wood', .003) for i, z in enumerate((1.75, 2.15))]; [C.place(k, (-.5 + i * .33, y1 - .13, 1.785), 0, height=h) for i, (k, h) in enumerate((('ceramic_vase_02', .26), ('jug_01', .2), ('brass_vase_01', .28), ('ceramic_vase_04', .22)))]
    C.box('LedC', -.012, .012, y0 + .6, y1 - .5, H + .165, H + .18, 'led', 0); C.place('wooden_bowl_01', (x1 - .35, -.9, .90), 0, 1.1); C.place('potted_plant_04', (x0 + .55, .1, .90), 0, 1.0); C.place('jug_01', (x0 + .5, 2.2, .90), 40, height=.24); C.spot((0, y1 - .8, H), (0, .4, -1), 60, 60)
    view(C, (.12, y0 + .22, 1.5), (0, y1, 1.2), 20, .75); return C

def kitchen_platform(light):
    C = start(light, 'black', 'cream', 'golden', 'cream'); H = 3.0; x0, x1, y0, y1 = room(C, 5.8, 5.0, H, 'm4', lights=((-1.6, -.6), (0, -.6), (1.6, -.6), (-1.6, 1.6), (1.6, 1.6)), win=3); d = .68; a0, a1 = x0 + .45, x1
    C.box('Top', a0 - .02, a1, y1 - d - .03, y1, .84, .88, 'm1', .008, 4); C.box('TopE', a0 - .02, a1, y1 - d - .03, y1 - d + .02, .80, .841, 'm1', .008, 4); n = 5; w = (a1 - a0) / n
    for i in range(n + 1): u = a0 + i * w; C.box('Sup%d' % i, max(a0, u - .05), min(a1, u + .05) if i < n else a1, y1 - d, y1, .10, .80, 'm3', .003)
    C.box('Bse', a0, a1, y1 - d + .02, y1, 0, .10, 'm1', .003); C.box('Mid', a0, a1, y1 - d + .03, y1, .44, .47, 'm3', .003); C.box('In', a0, a1, y1 - .02, y1 - .01, .1, .84, 'plaster', 0); C.box('Pat', a0, a1, y1 - d - .004, y1 - d + .001, .775, .79, 'brass', 0)
    for i in (0, 2, 4):          # doors of stone with a brass frame between open shelves
        u = a0 + i * w + .05; v = u + w - .1; C.box('Dor%d' % i, u + .01, v - .01, y1 - d + .01, y1 - d + .03, .12, .76, 'm3', .003); C.box('DoF%d' % i, u + .06, v - .06, y1 - d + .004, y1 - d + .011, .18, .70, 'brass', .001); C.box('DoI%d' % i, u + .068, v - .068, y1 - d + .001, y1 - d + .012, .188, .692, 'm2', 0); C.cyl('Kn', ((u + v) / 2, y1 - d - .012, .73), .014, .03, 'brass', 32, 'y')
    for i, k in ((1, 'brass_pot_01'), (3, 'jug_01')):
        u = a0 + (i + .5) * w; C.place(k, (u - .2, y1 - .35, .47), 0, height=.22); C.place('wooden_bowl_01', (u + .22, y1 - .35, .47), 0, 1.0); C.place('ceramic_vase_04', (u - .15, y1 - .35, .10), 0, height=.26); C.place('brass_vase_01', (u + .2, y1 - .35, .10), 0, height=.28); C.box('LsL', u - .4, u + .4, y1 - .05, y1 - .04, .74, .75, 'led', 0)
    C.box('Spl', x0, x1, y1 - .02, y1, .88, 2.1, 'm2', 0); hx = .35; B = arch(hx, .86, .88, 1.55, pt=.62); A = arch(hx, .78, .88, 1.55, pt=.62); prism(C, 'ArB', [(hx - .86, .88)] + B[1:-1] + [(hx + .86, .88), (hx + .78, .88)] + A[1:-1][::-1] + [(hx - .78, .88)], y1 - .06, y1 - .018, 'm3'); prism(C, 'ArI', A, y1 - .026, y1 - .019, 'm1'); C.box('Bdr', x0, x1, y1 - .028, y1 - .018, 2.1, 2.16, 'm3', .003); C.box('BdL', x0, x1, y1 - .02, y1 - .005, 2.17, 2.18, 'led', 0)
    C.box('Hob', hx - .42, hx + .42, y1 - .58, y1 - .14, .88, .90, 'hob', .004); [(C.torus('Br', (hx + q * .21, y1 - .36, .915), .085, .008, 'black', 48), C.cyl('Bc', (hx + q * .21, y1 - .36, .908), .035, .016, 'brass')) for q in (-1, 1)]; [C.cyl('Kb', (hx - .1 + k * .2, y1 - .60, .888), .016, .03, 'steel', 32, 'y') for k in (0, 1)]; C.place('brass_pot_01', (hx - .21, y1 - .36, .925), 30, height=.18)
    sx = -1.55; C.box('Sk', sx - .38, sx + .38, y1 - .56, y1 - .14, .8805, .884, 'steel', .001); C.box('SkI', sx - .36, sx + .36, y1 - .54, y1 - .16, .8841, .8845, 'hob', 0); C.cyl('Tp', (sx, y1 - .09, 1.06), .014, .36, 'brass'); C.cyl('TpA', (sx, y1 - .19, 1.24), .012, .22, 'brass', 32, 'y'); C.cyl('TpB', (sx, y1 - .30, 1.20), .013, .08, 'brass')
    C.box('Sh', x0 + .5, -.75, y1 - .24, y1 - .02, 1.62, 1.655, 'wood', .003); [C.place(k, (x0 + .75 + i * .36, y1 - .13, 1.655), 0, height=h) for i, (k, h) in enumerate((('ceramic_vase_02', .26), ('jug_01', .22), ('brass_goblets', None), ('wooden_bowl_02', None)))]; C.place('potted_plant_04', (2.2, y1 - .28, .88), 0, 1.1); C.place('wooden_bowl_01', (1.65, y1 - .35, .88), 0, 1.1); C.plant(x0 + .5, .3, 0, 1.7)
    for x in (-1.9, -.6, hx, 1.9): C.spot((x, y1 - .75, H), (0, .35, -1), 40, 60)
    view(C, (.35, y0 + .25, 1.45), (.0, y1, 1.15), 21, .75); return C

def sink(light, kind):
    apron = kind == 'apron'; C = start(light, *(('black', 'white', 'cream') if apron else ('black', 'white'))); C.plain('cab', (.20, .22, .20), .32, coat=.25); x0, x1, y0, y1 = -2.2, 2.2, -2.4, 0; H = 3.0; d = .64
    C.box('FloorS', x0, x1, y0, y1, -.04, 0, 'wood', 0); C.box('Back', x0 - .3, x1 + .3, y1, y1 + .3, 0, H, 'm2', 0); C.box('Right', x1, x1 + .3, y0, y1, 0, H, 'plaster', 0); C.box('Front', x0 - .3, x1 + .3, y0 - .3, y0, 0, H, 'plaster', 0); C.box('Ceil', x0 - .3, x1 + .3, y0 - .3, y1 + .3, H, H + .2, 'ceil', 0); mull(C, 'Win', y0, y1, x0, 0, H, 2, 'y'); garden(C, x0, y0, y1, H)
    top = C.box('Top', x0 + .1, x1, -d, 0, .86, .90, 'm1', .004, 3); top.name = 'Top'
    def hole(x, y, a, b, p, z0=.80):
        k = C.loft('Hole', [(x, y, z, a, b) for z in (z0, .95)], 'm1', 128, p); m = top.modifiers.new('h', 'BOOLEAN'); m.object = k; m.operation = 'DIFFERENCE'; m.solver = 'EXACT'; bpy.context.view_layer.update(); me = bpy.data.meshes.new_from_object(top.evaluated_get(bpy.context.evaluated_depsgraph_get())); top.modifiers.clear(); top.data = me; bpy.data.objects.remove(k)
    def bowl(n, x, y, a, b, p, mat, z=.858, deep=.20):
        C.loft(n, [(x, y, z - deep - .012, a * .8, b * .8), (x, y, z - deep, a * .95, b * .95), (x, y, z - .01, a + .02, b + .02), (x, y, z, a + .02, b + .02), (x, y, z, a + .002, b + .002), (x, y, z - .012, a, b), (x, y, z - deep + .04, a * .965, b * .95), (x, y, z - deep + .012, a * .92, b * .88), (x, y, z - deep + .004, a * .78, b * .7), (x, y, z - deep, .05, .05)], mat, 128, p); C.cyl('Dr', (x, y, z - deep + .003), .042, .006, 'steel', 64); C.cyl('Dq', (x, y, z - deep + .007), .028, .004, 'black', 64)
    y = -.33
    if kind == 'single': hole(0, y, .38, .21, 7); bowl('Bw', 0, y, .38, .21, 7, 'steel')
    if kind == 'double': [(hole(s * .235, y, .215, .21, 7), bowl('Bw', s * .235, y, .215, .21, 7, 'steel')) for s in (-1, 1)]
    if kind == 'round': hole(0, y, .235, .235, 2); bowl('Bw', 0, y, .235, .235, 2, 'brass', .866, .19)
    if apron:
        hole(0, y - .09, .40, .305, 9, .5); a, b, f, g = -.43, .43, -d - .035, -.075; k = .035
        for n, q in dict(f=(a, b, f, f + k, .64, .905), g=(a, b, g - k, g, .64, .88), l=(a, a + k, f + k, g - k, .64, .905), r=(b - k, b, f + k, g - k, .64, .905), b=(a, b, f, g, .60, .64)).items(): C.box('Ap' + n, *q, 'm3', .004 if n == 'f' else 0)
        C.cyl('Dr', (0, y, .643), .045, .006, 'brass', 64)
        for i, (u, v) in enumerate(((-.665, -.434), (.434, .765))): C.box('Fil%d' % i, u, v, -d + .02, -d + .042, .594, .85, 'cab', .002)
    n = 6; w = (x1 - x0 - .1) / n; C.box('Carc', x0 + .12, x1, -d + .045, -.01, .1, .58 if apron else .62, 'black', 0)
    for i in range(n):
        u = x0 + .1 + i * w; mid = u < .43 and u + w > -.43; C.box('Dr%d' % i, u + .002, u + w - .002, -d + .02, -d + .042, .105, .59 if apron and mid else .85, 'cab', .002); C.box('DrH%d' % i, u + .1, u + w - .1, -d + .004, -d + .02, .545 if apron and mid else .805, .555 if apron and mid else .815, 'brass', .002)
    C.cyl('Tb', (0, -.065, .905), .03, .012, 'brass', 64); tube(C, 'Tp', [(0, -.065, .90 + z) for z in (0, .15, .28)] + [(0, -.065 - .10 + .10 * math.cos(t * math.pi / 16), 1.18 + .10 * math.sin(t * math.pi / 16)) for t in range(1, 17)] + [(0, -.265, 1.12)], .013, 'brass'); C.cyl('Tq', (0, -.265, 1.105), .018, .05, 'brass', 48); rod(C, 'Tl', (.02, -.065, .98), (.11, -.065, 1.02), .008, 'brass')
    C.box('Shf', -1.5, 1.6, -.2, 0, 1.52, 1.555, 'wood', .003); C.box('ShL', -1.45, 1.55, -.03, -.018, 1.505, 1.518, 'led', 0); C.area((0, -.12, 1.5), (0, -.1, -1), 2.9, .05, 26); [C.place(k, (x, -.1, 1.555), x * 90, height=h) for k, x, h in (('ceramic_vase_02', -1.1, .28), ('jug_01', -.7, .22), ('brass_vase_01', .75, .3), ('ceramic_vase_04', 1.1, .24))]
    C.place('wooden_bowl_01', (.95, -.32, .90), 20, 1.1); C.place('potted_plant_04', (-1.0, -.2, .90), 0, 1.0); C.box('Tw', .55, .75, -.42, -.12, .90, .93, 'towel', .012, 4); [down(C, x, -1.0, H, 30) for x in (-1.1, 0, 1.1)]; C.spot((0, -.9, 2.9), (0, .3, -1), 40, 50)
    view(C, (.42, -1.75, 1.72), (-.02, 0, .82), 27, .75); return C

# ------------------------------------------------------------ bathroom, bedroom, dining, TV walls, parking
def bath_royal(light):
    C = start(light, 'black', 'white', 'goldonyx', 'white'); H = 3.2; x0, x1, y0, y1 = room(C, 6.0, 5.2, H, 'm4', lights=((-1.4, -.8), (1.4, -.8)), win=3); C.box('Fe', x0, x1, y1 - .03, y1, 0, H, 'm2', 0); a, b = -.75, 2.65; y = y1 - .03
    C.box('Ct', a, b, y - .60, y, .78, .90, 'm1', .005, 3); C.box('CtB', a + .06, b - .06, y - .55, y, .38, .77, 'wood', .004); [C.box('CtG%d' % i, a + .06 + (b - a - .12) * i / 4 - .002, a + .06 + (b - a - .12) * i / 4 + .002, y - .553, y - .54, .38, .77, 'black', 0) for i in (1, 2, 3)]; C.box('CtL', a + .1, b - .1, y - .48, y - .46, .365, .378, 'led', 0)
    for k, x in enumerate((.1, 1.8)):
        C.loft('Bs%d' % k, [(x, y - .30, .90, .17, .13), (x, y - .30, .915, .20, .155), (x, y - .30, 1.0, .255, .19), (x, y - .30, 1.025, .262, .196), (x, y - .30, 1.022, .25, .184), (x, y - .30, .94, .20, .15), (x, y - .30, .925, .1, .08)], 'ceramic', p=2.5); C.cyl('T%d' % k, (x, y - .05, 1.17), .012, .10, 'brass', 32, 'y'); C.cyl('U%d' % k, (x, y - .14, 1.17), .011, .16, 'brass', 32, 'y'); C.cyl('Tk%d' % k, (x + .12, y - .03, 1.17), .02, .05, 'brass', 32, 'y')
        A = arch(x, .38, 1.32, 2.0, pt=1.0); prism(C, 'Mr%d' % k, A, y - .04, y - .028, 'mirror'); ribbon(C, 'MrF%d' % k, [(p[0], y - .045, p[1]) for p in A + A[:1]], [(p[0], y - .0, p[1]) for p in A + A[:1]], 'brass', .012, False); B = arch(x, .40, 1.30, 2.0, pt=1.0); ribbon(C, 'MrL%d' % k, [(p[0], y - .012, p[1]) for p in B], [(p[0], y - .004, p[1]) for p in B], 'led', .01)
    for x in (.95,): C.box('Wl', x - .035, x + .035, y - .06, y, 1.55, 2.05, 'opal', .01); C.box('WlB', x - .045, x + .045, y - .065, y - .001, 1.50, 1.55, 'brass', .004)
    C.box('Led', x0 + .25, -1.05, y - 1.15, y, 0, .46, 'm3', .006, 3); C.box('LedS', x0 + .25, -1.05, y - .16, y, .46, .9, 'm3', .005); tx, ty = -1.95, y - .66
    C.loft('Tb', [(tx, ty, .455, .74, .40), (tx, ty, .50, .76, .42), (tx, ty, .515, .75, .41), (tx, ty, .50, .70, .36), (tx, ty, .30, .62, .30), (tx, ty, .24, .4, .2)], 'ceramic', p=3); C.loft('TbW', [(tx, ty, .30, .60, .29), (tx, ty, .44, .672, .338)], 'water', p=3); C.cyl('Tt', (-1.25, y - .22, .98), .013, .16, 'brass'); C.cyl('Tu', (-1.33, y - .30, 1.05), .012, .2, 'brass', 32, 'x')
    C.place('potted_plant_04', (-2.55, y - .08, .90), 0, .9); C.place('ceramic_vase_04', (-1.2, y - .08, .90), 0, height=.24); [C.box('Tw%d' % i, .78 + i * .0, 1.12, y - .45, y - .15, .90 + i * .05, .945 + i * .05, 'towel', .018, 4) for i in range(3)]; C.place('brass_vase_01', (2.4, y - .25, .90), 0, height=.34); C.plant(2.55, .6, 0, 1.5)
    C.box('Wc', 0, .001, 0, .001, -.2, -.19, 'black', 0); [C.spot((x, y1 - .8, H - .05), (0, .4, -1), 55, 50) for x in (-1.9, .1, 1.8)]; view(C, (-.1, y0 + .25, 1.45), (.0, y1, 1.3), 21); return C

def bedroom(light):
    C = start(light, 'black', 'cream', 'cream'); H = 3.2; x0, x1, y0, y1 = room(C, 6.6, 5.8, H, 'm3', lights=((-2.2, -.4), (2.2, -.4))); y = y1 - .03; C.box('Fe', -1.9, 1.9, y, y1, 0, H, 'm2', 0)
    for s in (-1, 1): C.box('Bt%d' % s, s * 1.92 - .012, s * 1.92 + .012, y - .04, y1, 0, H, 'brass', .002); C.box('Bl%d' % s, s * 1.99 - .012, s * 1.99 + .012, y1 - .02, y1 - .008, 0, H, 'led', 0); [C.box('Fn', s * (2.08 + k * .11) - .02, s * (2.08 + k * .11) + .02, y1 - .06, y1, 0, H, 'woodv', .003) for k in range(12) if 2.08 + k * .11 < 3.25]
    def bed():
        T = []; C.box('Bf', -1.0, 1.0, -2.15, 0, .10, .32, 'wood', .01); C.box('Bp', -.9, .9, -2.0, 0, 0, .1, 'black', 0)
        for n, a in dict(Mt=(-.93, .93, -2.08, -.08, .32, .56, .06, 'linen'), Dv=(-.99, .99, -2.12, -.62, .40, .63, .07, 'linen'), Th=(-1.0, 1.0, -2.135, -1.55, .42, .655, .06, 'cloth')).items():
            o = C.box(n, *a[:6], a[7], a[6], 5); m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 3; m.subdivision_type = 'SIMPLE'; t = bpy.data.textures.new(n, 'CLOUDS'); t.noise_scale = .45; q = o.modifiers.new('d', 'DISPLACE'); q.texture = t; q.strength = .045
            for p in o.data.polygons: p.use_smooth = True
        for i, (x, yy, z, m) in enumerate(((-.47, -.30, .56, 'linen'), (.47, -.30, .56, 'linen'), (-.42, -.48, .58, 'cloth'), (.42, -.48, .58, 'cloth'))):
            w, h = (.36, .24) if i < 2 else (.25, .2); o = C.loft('Pw%d' % i, [(0, 0, k * .12 - .06, w * math.cos(k * 1.2 - .6) ** .5, h * math.cos(k * 1.2 - .6) ** .5) for k in (0, .15, .35, .5, .65, .85, 1)], m, 64, 3.4); o.matrix_world = Matrix.Translation((x, yy, z + .19)) @ Matrix.Rotation(R2(62), 4, 'X')
        for i in range(6): C.box('Hb%d' % i, -1.15 + i * .3833 + .004, -1.15 + (i + 1) * .3833 - .004, -.06, .02, .3, 1.25, 'sofaf', .035, 4)
    C.moved(Matrix.Translation((0, y - .03, 0)), bed)
    for s in (-1, 1): C.box('Ns%d' % s, s * 1.52 - .30, s * 1.52 + .30, y - .45, y, .46, .50, 'm1', .005, 3); C.box('Nb%d' % s, s * 1.52 - .28, s * 1.52 + .28, y - .43, y, .24, .46, 'wood', .004); C.box('Nl%d' % s, s * 1.52 - .2, s * 1.52 + .2, y - .3, y - .28, .225, .238, 'led', 0); C.loft('Pn%d' % s, [(s * 1.52, y - .24, 1.25 - .10 * math.cos(math.pi * j / 16), max(.003, .10 * math.sin(math.pi * j / 16)), max(.003, .10 * math.sin(math.pi * j / 16))) for j in range(17)], 'opal', 48, 2); C.cyl('Pw', (s * 1.52, y - .24, 2.27), .003, 1.85, 'brass', 8)
    C.place('ceramic_vase_04', (-1.65, y - .2, .50), 0, height=.2); C.place('decorative_book_set_01', (1.6, y - .2, .50), 20); C.box('Rug', -1.9, 1.9, -.9, 1.2, 0, .022, 'rug', .01); C.box('Bn', -.75, .75, -.05, .38, .36, .47, 'sofaf', .04, 5); [C.box('BnL', q, q + .04, .05, .3, .02, .36, 'brass', .003) for q in (-.65, .61)]; C.place('modern_arm_chair_01', (-2.3, .1, 0), 60); C.plant(-2.75, 2.0, 0, 2.0)
    [C.spot((x, y1 - .8, H - .05), (0, .4, -1), 55, 50) for x in (-1.3, 0, 1.3)]; view(C, (.75, y0 + .25, 1.4), (-.1, y1, 1.35), 20); return C

def dining(light):
    C = start(light, 'white', 'goldonyx', 'black', 'cream'); H = 3.3; x0, x1, y0, y1 = room(C, 7.0, 5.8, H, 'm4', lights=((-2.4, -1), (2.4, -1), (-2.4, 1.2), (2.4, 1.2))); y = y1 - .03; C.box('Fe', -1.0, x1, y, y1, 0, H, 'm2', 0); C.box('FeB', -1.024, -1.0, y - .03, y1, 0, H, 'brass', .002); [C.box('Fn%d' % k, -1.12 - k * .12, -1.08 - k * .12, y1 - .06, y1, 0, H, 'woodv', .003) for k in range(19)]
    P = lambda n, z, h, a, b, m, q=2.6: C.loft(n, [(-.5, -.1, z, a - .02, b - .02), (-.5, -.1, z + .012, a, b), (-.5, -.1, z + h - .008, a, b), (-.5, -.1, z + h, a - .008, b - .008)], m, 128, q)
    P('Tt', .72, .035, 1.15, .55, 'm1'); C.loft('Tl', [(-.5, -.1, z, a, a * .55) for z, a in ((0, .55), (.02, .55), (.05, .42), (.35, .24), (.6, .36), (.72, .5))], 'm1', 96, 2.4)
    for i in range(3):
        for s in (-1, 1): X, Y = -1.2 + i * .7, -.1 + s * .82; q = C.moved(Matrix.Translation((X, Y, 0)) @ Matrix.Rotation(0 if s < 0 else math.pi, 4, 'Z') @ Matrix.Scale(1, 4), lambda: chair(C))
    C.place('brass_goblets', (-.95, -.05, .755), 0); C.place('ceramic_vase_02', (-.45, -.1, .755), 0, height=.3); C.place('wooden_bowl_01', (.1, -.1, .755), 0, 1.1); C.box('Rg', -1.95, .95, -1.35, 1.15, 0, .014, 'rug', .006)
    for i in range(5): x = -1.2 + i * .35; z = 1.75 + (.16 if i % 2 else 0); C.loft('Pn%d' % i, [(x, -.1, z - .085 * math.cos(math.pi * j / 16), max(.003, .085 * math.sin(math.pi * j / 16)), max(.003, .085 * math.sin(math.pi * j / 16))) for j in range(17)], 'opal', 48, 2); C.cyl('Pw%d' % i, (x, -.1, (z + H) / 2 + .04), .003, H - z - .08, 'brass', 8)
    a, b = 1.15, 3.1; C.box('Ct', a, b, y - .5, y, .80, .88, 'm3', .005, 3); C.box('CtB', a + .05, b - .05, y - .46, y, .42, .79, 'wood', .004); C.box('CtL', a + .1, b - .1, y - .4, y - .38, .405, .418, 'led', 0); bx = 2.1; C.loft('Bs', [(bx, y - .26, .88, .16, .13), (bx, y - .26, .90, .20, .16), (bx, y - .26, .99, .245, .185), (bx, y - .26, 1.005, .248, .188), (bx, y - .26, 1.0, .235, .175), (bx, y - .26, .92, .19, .14), (bx, y - .26, .905, .1, .07)], 'ceramic', p=2)
    C.cyl('T', (bx, y - .10, 1.13), .012, .14, 'brass', 32, 'y'); C.cyl('Md', (bx, y - .022, 1.75), .43, .03, 'led', 128, 'y'); C.cyl('Mm', (bx, y - .03, 1.75), .415, .045, 'mirror', 128, 'y'); C.place('potted_plant_04', (2.85, y - .2, .88), 0, .9); C.box('Tw', 1.3, 1.55, y - .4, y - .12, .88, .93, 'towel', .018, 4)
    C.plant(-2.95, 2.2, 0, 2.1); [C.spot((x, y1 - .8, H - .05), (0, .4, -1), 55, 50) for x in (0, 1.4, 2.8)]; view(C, (-.1, y0 + .25, 1.45), (.25, y1, 1.3), 20); return C

def chair(C):
    """dining chair, looks towards +y"""
    o = C.box('Cs', -.23, .23, -.24, .22, .42, .50, 'sofaf', .035, 5); C.box('Cb', -.23, .23, -.27, -.20, .52, .88, 'sofaf', .035, 5)
    for x in (-.2, .2): C.cyl('Cl', (x, .18, .21), .011, .42, 'brass', 20); C.cyl('Cm', (x, -.235, .42), .011, .84, 'brass', 20)

def tvwall(light, kind):
    C = start(light, *(('black', 'white', 'golden', 'cream') if kind == 'panel' else ('white', 'blackonyx', 'travertine', 'white'))); H = 3.4; x0, x1, y0, y1 = room(C, 7.4, 6.0, H, 'm4', lights=((-2.4, -1), (2.4, -1), (0, -1.6))); y = y1 - .03
    if kind == 'panel':
        C.box('Fe', -1.6, 1.6, y - .05, y1, 0, H, 'm2', 0)
        for s in (-1, 1):
            C.box('L%d' % s, s * 1.64 - .012, s * 1.64 + .012, y1 - .03, y1 - .012, 0, H, 'led', 0); a, b = sorted((s * 1.70, s * 2.45)); C.box('Sd%d' % s, a, b, y, y1, 0, H, 'm3', 0); [C.box('Gp', a, b, y - .006, y + .001, z, z + .012, 'brass', 0) for z in (.85, 1.7, 2.55)]; [C.box('Fn', s * (2.52 + k * .11) - .02, s * (2.52 + k * .11) + .02, y1 - .06, y1, 0, H, 'woodv', .003) for k in range(11)]
        ty = y - .05; C.box('Cn', -2.3, 2.3, ty - .46, ty, .42, .47, 'm1', .005, 3); C.box('Cb', -2.2, 2.2, ty - .42, ty, .20, .42, 'wood', .004); C.box('Cl', -2.1, 2.1, ty - .35, ty - .33, .185, .198, 'led', 0)
    else:
        C.box('Bk', x0, x1, y, y1, 0, H, 'm3', 0); F = .16; ty = y - .02; C.box('In', -1.7, 1.7, y - .02, y, .62, 2.62, 'm2', 0)
        for n, a in dict(a=(-1.7 - F, 1.7 + F, .62 - F, .62), b=(-1.7 - F, 1.7 + F, 2.62, 2.62 + F), c=(-1.7 - F, -1.7, .62, 2.62), d=(1.7, 1.7 + F, .62, 2.62)).items(): C.box('Fr' + n, a[0], a[1], y - .16, y, a[2], a[3], 'm1', .005, 3)
        for n, a in dict(a=(-1.68, 1.68, .625, .637), b=(-1.68, 1.68, 2.603, 2.615)).items(): C.box('Fl' + n, a[0], a[1], y - .05, y - .035, a[2], a[3], 'led', 0)
        C.box('Cn', -2.6, 2.6, y - .5, y, .22, .28, 'm1', .005, 3); C.box('Cl', -2.4, 2.4, y - .35, y - .33, .205, .218, 'led', 0); [C.box('Sh%d%d' % (s, k), *sorted((s * 2.2, s * 3.0)), y - .24, y, z, z + .035, 'wood', .003) for s in (-1, 1) for k, z in enumerate((1.1, 1.7, 2.3))]; [C.place(k, (s * 2.6, y - .12, z), 0, height=h) for s, z, k, h in ((-1, 1.135, 'ceramic_vase_02', .3), (-1, 1.735, 'brass_vase_01', .3), (1, 1.135, 'decorative_book_set_01', None), (1, 1.735, 'ceramic_vase_04', .26), (1, 2.335, 'jug_01', .22), (-1, 2.335, 'wooden_bowl_02', None))]
    zc = 1.62 if kind != 'panel' else 1.45; C.box('TV', -.92, .92, ty - .045, ty - .012, zc - .53, zc + .51, 'screen', .004); photo(C, 'tv', -.905, .905, zc - .515, zc + .50, ty - .0455); C.box('TVg', -.8, .8, ty - .011, ty - .004, zc - .43, zc + .43, 'led', 0)
    zt = .47 if kind == 'panel' else .28; C.place('ceramic_vase_01', (-1.6, y - .28, zt), 0, height=.28); C.place('decorative_book_set_01', (1.35, y - .28, zt), 15); C.place('brass_goblets', (1.8, y - .28, zt), 0)
    C.box('Rug', -2.1, 2.1, -1.6, 1.3, 0, .022, 'rug', .01); sofa(C, -2.2, -.2, 2.1, -90); C.place('modern_arm_chair_01', (2.05, .1, .02), -80); C.cyl('T1', (-.2, -.1, .36), .48, .04, 'm1', 128); C.cyl('T1l', (-.2, -.1, .18), .05, .34, 'brass'); C.cyl('T2', (.5, .25, .26), .32, .035, 'm1', 128); C.cyl('T2l', (.5, .25, .13), .03, .24, 'brass'); C.place('wooden_bowl_01', (-.25, -.1, .38), 0, 1.1); C.plant(3.2, 2.2, 0, 2.0); C.plant(-3.1, 2.1, 0, 2.2)
    [C.spot((x, y1 - .8, H - .05), (0, .4, -1), 55, 50) for x in (-2.1, -.8, .8, 2.1)]; view(C, (.7, y0 + .25, 1.45), (-.05, y1, 1.45), 21); return C

def shaft(C, n, x, y, r, z0, z1, mat, shape='round'):
    """a round, 8 side, 6 side or fluted column; the slab is laid round it without a break"""
    k = dict(oct=8, six=6, flute=480).get(shape, 128); cut = lambda a: r - (.022 * math.sqrt(max(0, math.sin(20 * a))) if shape == 'flute' else 0); turn = math.pi / k if k < 10 else 0; bm = bmesh.new(); L = bm.loops.layers.uv.new('uv')
    P = [(x + cut(2 * math.pi * i / k) * math.cos(2 * math.pi * i / k + turn), y + cut(2 * math.pi * i / k) * math.sin(2 * math.pi * i / k + turn)) for i in range(k)]; S = [0]
    for i in range(k): S.append(S[-1] + math.dist(P[i], P[(i + 1) % k]))
    A = [bm.verts.new((*p, z0)) for p in P]; B = [bm.verts.new((*p, z1)) for p in P]; bm.faces.new(A[::-1]); bm.faces.new(B)
    U = []
    for i in range(k): j = (i + 1) % k; bm.faces.new((A[i], A[j], B[j], B[i])); U.append([(S[i], z0), (S[i + 1], z0), (S[i + 1], z1), (S[i], z1)])
    o = C._obj(n, bm, mat); D = o.data.uv_layers['uv'].data
    for f in o.data.polygons:
        if f.index < 2: continue
        f.use_smooth = k > 10
        for l, q in zip(f.loop_indices, U[f.index - 2]): D[l].uv = (q[0] + x * .37, q[1])
    return o

def column(C, x, y, z0, z1, shape):
    if shape == 'square': return C.box('Pc', x - .24, x + .24, y - .24, y + .24, z0, z1, 'm1', .008, 3)
    return shaft(C, 'Pc', x, y, .25 if shape != 'six' else .26, z0, z1, 'm1', shape)

def parking(light, shape='square'):
    C = start(light, 'white', 'travertine', 'granite'); H = 3.1; W, D = 9.0, 8.0; x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2; C.box('Floor', x0, x1, y0, y1, -.05, 0, 'm3', 0); C.box('Back', x0, x1 + .3, y1, y1 + .3, 0, H + .3, 'm2', 0); C.box('Right', x1, x1 + .3, y0, y1, 0, H + .3, 'plaster', 0); C.box('Ceil', x0 - .4, x1 + .3, y0 - .3, y1 + .3, H, H + .3, 'wood', 0); C.box('Front', x0, x1 + .3, y0 - .3, y0, 0, H, 'plaster', 0)
    for x, y in ((-3.9, 2.6), (-3.9, -1.2), (.55, 2.6), (.55, -1.2)): column(C, x, y, .12, H - .14, shape); C.box('Pb', x - .30, x + .30, y - .30, y + .30, 0, .12, 'm1', .01, 3); C.box('Pt', x - .30, x + .30, y - .30, y + .30, H - .14, H, 'm1', .01, 3); [C.box('Pr', x - .246, x + .246, y - .246, y + .246, z, z + .015, 'brass', .001) if shape == 'square' else shaft(C, 'Pr', x, y, .262 if shape != 'six' else .272, z, z + .015, 'brass', shape if shape in ('oct', 'six') else 'round') for z in (.30, H - .33)]
    C.place('covered_car', (-1.7, 1.0, 0), 0); C.box('Wd', 2.0, 3.2, y1 - .05, y1, 0, 2.4, 'woodv', .004); C.box('WdF', 1.93, 3.27, y1 - .03, y1, 0, 2.47, 'black', .004); C.cyl('WdH', (3.05, y1 - .09, 1.1), .014, .7, 'brass'); [C.box('StP%d' % i, 1.8, 3.4, y1 - .9 + i * .3, y1, i * .1, (i + 1) * .1, 'm3', .006) for i in (0,)]
    for x in (1.45, 3.75): C.box('Wl', x - .06, x + .06, y1 - .09, y1, 1.7, 2.05, 'brass', .005); C.spot((x, y1 - .12, 2.06), (0, -.1, 1), 22, 80); C.spot((x, y1 - .12, 1.69), (0, -.1, -1), 22, 80)
    for y in (-2.6, .2, 2.6): [down(C, x, y, H, 60) for x in (-2.6, -.8, 2.4)]
    C.box('Led', x0 + .1, x1 - .1, y1 - .04, y1 - .02, H - .03, H - .01, 'led', 0); C.plant(3.9, 3.2, 0, 1.8, .25); C.plant(1.0, 3.55, 0, 1.4, .2); garden(C, x0, y0, y1, H); view(C, (2.6, y0 + .25, 1.5), (-.7, y1, 1.35), 20); return C

STONES['ivory_'] = ('Marble019', 2.6, .05)
# scene -> (builder, room, design name, names of the stones m1 .. m4)
SCENES = {
 'stairs_float': (stairs_float, 'Staircase', 'Floating steps, glass', ('Steps', 'Wall', 'Floor')), 'stairs_royal': (stairs_royal, 'Staircase', 'Royal, marble pillars', ('Steps', 'Riser', 'Pillars and railing', 'Floor')),
 'stairs_l': (stairs_l, 'Staircase', 'L turn, steel bars', ('Steps', 'Riser', 'Wall', 'Floor')), 'stairs_curve': (stairs_curve, 'Staircase', 'Curved, glass', ('Steps', 'Riser and side', 'Wall', 'Floor')),
 'pooja_arch': (pooja_arch, 'Pooja room', 'Lit arch', ('Arch', 'Wall', 'Platform', 'Floor')), 'pooja_temple': (pooja_temple, 'Pooja room', 'Marble temple', ('Temple', 'Back panel', 'Platform', 'Floor')),
 'balcony_glass': (lambda l: balcony(l, 'glass'), 'Balcony', 'Glass railing', ('Railing base', 'Wall', 'Floor')), 'balcony_pillar': (lambda l: balcony(l, 'pillar'), 'Balcony', 'Marble pillars', ('Railing', 'Wall', 'Floor')),
 'kitchen_l': (kitchen_l, 'Kitchen', 'L shape, breakfast table', ('Counter', 'Splashback', 'Breakfast table', 'Floor')), 'kitchen_u': (kitchen_u, 'Kitchen', 'U shape', ('Counter', 'Splashback', 'Lower cabinets', 'Floor')),
 'kitchen_parallel': (kitchen_parallel, 'Kitchen', 'Parallel', ('Counter', 'Splashback', 'End wall', 'Floor')), 'kitchen_platform': (kitchen_platform, 'Kitchen', 'Stone platform, arch', ('Platform top', 'Splashback', 'Body and arch', 'Floor')),
 'bath_royal': (bath_royal, 'Bathroom', 'Royal vanity', ('Counter', 'Wall', 'Bathtub ledge', 'Floor')), 'bedroom': (bedroom, 'Bedroom', 'Stone headboard', ('Side tables', 'Wall', 'Floor')), 'dining': (dining, 'Dining', 'Oval table, wash basin', ('Table', 'Wall', 'Wash counter', 'Floor')),
 'tv_panel': (lambda l: tvwall(l, 'panel'), 'TV wall', 'Tall panels', ('Console and table', 'Middle panel', 'Side panels', 'Floor')), 'tv_frame': (lambda l: tvwall(l, 'frame'), 'TV wall', 'Stone frame', ('Frame and table', 'Inside panel', 'Wall', 'Floor')),
 'parking': (parking, 'Parking', 'Covered, stone pillars', ('Pillars', 'Wall', 'Floor')),
}

import sys; sys.modules.setdefault("home", sys.modules[__name__])
from bright import BRIGHT          # the daylight rooms
SCENES.update(BRIGHT)

# the same room with another shape: <room>__<shape>
SHAPES = {}
for k, n in dict(round='Round', oct='8 side', six='6 side', flute='Fluted').items(): SHAPES['parking__' + k] = ((lambda l, k=k: parking(l, k)), 'Parking', 'Pillar: ' + n, SCENES['parking'][3])
for k, n in dict(square='4 side', oct='8 side', slim='Slim').items(): SHAPES['balcony_pillar__' + k] = ((lambda l, k=k: balcony(l, 'pillar', k)), 'Balcony', 'Railing: ' + n, SCENES['balcony_pillar'][3])
for k, n in dict(single='Single steel', double='Double steel', round='Round brass', apron='Stone, front showing').items(): SHAPES['sink__' + k] = ((lambda l, k=k: sink(l, k)), 'Kitchen', 'Sink: ' + n, ('Counter', 'Splashback', 'Sink stone') if k == 'apron' else ('Counter', 'Splashback'))
SCENES.update(SHAPES)
