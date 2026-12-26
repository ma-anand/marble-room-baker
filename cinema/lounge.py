# Double-height marble living hall: book-matched feature wall, polished marble floor, brass ring chandelier.
import math
from cine import Cine
from villa import slab, down, mull


def build(light, stone='goldonyx', C=None):
    house = C is not None; C = C or Cine(light); dusk = C.dusk; W, D, H = 9.6, 8.0, 5.6; x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2
    if not house: slab(C, stone)
    C.pbr('floor', 'Marble019', 2.6, polish=.045); C.pbr('dark', 'Marble016', 2.4, polish=.05)
    C.pbr('wood', 'Wood049', 1.0, tint=(1, .86, .72), normal=.45); C.pbr('woodv', 'Wood049', 1.0, tint=(1, .86, .72), normal=.45, turn=90); C.pbr('rug', 'curly_teddy_natural', .7, normal=1.6); C.pbr('lawnbed', 'leafy_grass', 2.0, val=.7, tint=(.50, .85, .32)); C.pbr('sofaf', 'curly_teddy_natural', .5, sat=.55, val=1.15, normal=.7)
    C.plain('black', (.018, .017, .016), .3, .9); C.plain('brass', (.80, .56, .25), .18, 1); C.plain('ceil', (.88, .87, .85), .85); C.plain('plaster', (.80, .785, .75), .85, bump=.3, bump_scale=90); C.plain('screen', (.006, .006, .008), .08)
    C.plain('led', (1, .66, .34), emit=16); C.plain('lamp', (1, .76, .48), emit=45); C.plain('ring', (1, .78, .52), emit=26); C.glass(); C.sheer()
    C.slabs('Floor', 'xy', x0, x1, y0, y1, -.03, 'floor', 1.2, 2.0, thick=.03, gap=.0015, match='random')
    # back wall: book-matched slabs from floor to ceiling, brass inlays, dark marble sides with wood fins
    C.box('Back', x0 - .3, x1 + .3, y1 + .1, y1 + .4, -.1, H + .4, 'plaster', 0)
    C.slabs('Feature', 'xz', -2.4, 2.4, 0, H, y1 - .02, 'stone', 1.2, 2.8, face=-1, thick=.04, gap=.0012)
    for i in (-1, 1):
        C.box('Brass%d' % i, i * 2.42 - .012, i * 2.42 + .012, y1 - .08, y1, 0, H, 'brass', .002); C.box('Cove%d' % i, i * 2.5 - .02, i * 2.5 + .02, y1 - .03, y1 - .01, 0, H, 'led', 0)
        a, b = sorted((i * 2.56, i * 4.8)); C.slabs('Side%d' % i, 'xz', a, b, 0, H, y1 + .08, 'dark', 1.12, 2.8, face=-1, thick=.03, gap=.0015)
        n = 15
        for k in range(n): u = i * (2.66 + k * .145); C.box('Fin%d_%d' % (i, k), u - .025, u + .025, y1 - .06, y1 + .04, 0, H, 'woodv', .004)
    C.box('TV', -1.05, 1.05, y1 - .11, y1 - .075, 1.05, 2.23, 'screen', .004)
    C.box('ConsoleTop', -2.1, 2.1, y1 - .62, y1 - .07, .46, .50, 'dark', .004); C.box('ConsoleB', -2.0, 2.0, y1 - .58, y1 - .07, .24, .46, 'wood', .004); C.box('ConsoleL', -1.9, 1.9, y1 - .5, y1 - .48, .225, .238, 'led', 0)
    C.place('ceramic_vase_02', (-1.7, y1 - .34, .50), 0); C.place('brass_vase_01', (1.55, y1 - .34, .50), 0); C.place('decorative_book_set_01', (1.15, y1 - .34, .50), 10); C.place('ceramic_vase_04', (-1.42, y1 - .3, .50), 0)
    # left: two-storey windows to the garden; right: wall with art and a mezzanine
    mull(C, 'Win', y0, y1, x0, 0, H - .25, 5, 'y'); C.box('WinHead', x0 - .15, x0 + .1, y0, y1, H - .25, H, 'plaster', .004)
    for yy in (2.7,): C.box('Transom%g' % yy, x0 - .05, x0 + .05, y0, y1, yy, yy + .06, 'black', .003)
    C.curtain('C1', y0 + .05, y0 + 1.7, x0 + .3, .02, H - .1, 'sheer', 'y'); C.curtain('C2', y1 - 1.35, y1 - .1, x0 + .3, .02, H - .1, 'sheer', 'y')
    if not house: C.box('Right', x1, x1 + .25, y0, y1, 0, H, 'plaster', 0); C.box('Front', x0 - .3, x1 + .3, y0 - .3, y0, 0, H, 'plaster', 0)
    else:
        # openings: to the entrance (y -3.7 to -2.4), to the bathroom (y 1.0 to 2.1), to the kitchen (x .6 to 1.8)
        for n, a, b, c, d in (('a', y0, -3.7, 0, H), ('b', -2.4, 1.0, 0, H), ('c', 2.1, y1, 0, H), ('d', -3.71, -2.39, 2.6, H), ('e', .99, 2.11, 2.4, H)): C.box('Right' + n, x1, x1 + .25, a, b, c, d, 'plaster', 0)
        for n, a, b, c, d in (('a', x0 - .3, .6, 0, H), ('b', 1.8, x1 + .3, 0, H), ('c', .59, 1.81, 2.4, H)): C.box('Front' + n, a, b, y0 - .3, y0, c, d, 'plaster', 0)
        for n, a, b, h in (('E', -3.7, -2.4, 2.6), ('S', 1.0, 2.1, 2.4)):       # brass linings and stone thresholds
            C.box('Li%sa' % n, x1 - .012, x1 + .262, a, a + .02, 0, h, 'brass', .002); C.box('Li%sb' % n, x1 - .012, x1 + .262, b - .02, b, 0, h, 'brass', .002); C.box('Li%sc' % n, x1 - .012, x1 + .262, a, b, h - .02, h, 'brass', .002); C.box('Th%s' % n, x1 - .01, x1 + .6, a + .02, b - .02, -.03, .001, 'dark', 0)
        for n, a, b in (('a', .6, .62), ('b', 1.78, 1.8)): C.box('LiK' + n, a, b, y0 - .312, y0 + .012, 0, 2.4, 'brass', .002)
        C.box('LiKc', .6, 1.8, y0 - .312, y0 + .012, 2.38, 2.4, 'brass', .002); C.box('ThK', .62, 1.78, y0 - .33, y0 + .01, -.03, .001, 'dark', 0)
    if not house: C.slabs('Skirt', 'yz', y0, y1, 0, .12, x1, 'dark', 1.6, .12, face=-1, thick=.015)
    for k, yy in enumerate((-.6, 1.5)[:1 if house else 2]): C.box('ArtF%d' % k, x1 - .045, x1 - .005, yy - .72, yy + .72, 1.2, 3.1, 'brass', .004); C.slabs('Art%d' % k, 'yz', yy - .68, yy + .68, 1.24, 3.06, x1 - .045, 'stone' if k else 'dark', 1.36, 1.82, face=-1, thick=.006); C.spot((x1 - .9, yy, H - .3), (.42, 0, -1), 60, 40)
    # ceiling with a stepped cove
    C.box('Ceil', x0 - .3, x1 + .3, y0 - .3, y1 + .4, H + .22, H + .4, 'ceil', 0)
    for n, a in dict(a=(x0, x1, y0, y0 + 1.0), b=(x0, x1, y1 - 1.0, y1 + .1), c=(x0, x0 + 1.0, y0 + 1, y1 - 1), d=(x1 - 1.0, x1, y0 + 1, y1 - 1)).items(): C.box('Drop' + n, *a, H - .02, H + .1, 'ceil', .004)
    for n, a in dict(a=(x0 + .9, x1 - .9, y0 + .88, y0 + .9), b=(x0 + .9, x1 - .9, y1 - .9, y1 - .88), c=(x0 + .88, x0 + .9, y0 + .9, y1 - .9), d=(x1 - .9, x1 - .88, y0 + .9, y1 - .9)).items(): C.box('CoveL' + n, *a, H + .11, H + .13, 'led', 0)
    for x in (-3.9, -2, 0, 2, 3.9): down(C, x, y1 - .5, H - .02, 70); down(C, x, y0 + .5, H - .02, 40)
    # chandelier: three brass rings
    for R, z, dx in ((.95, 3.75, 0), (.68, 3.35, .1), (.42, 3.0, -.05)):
        C.torus('Ring%g' % R, (dx, .1, z), R, .022, 'brass', sq=.03); C.torus('RingL%g' % R, (dx, .1, z - .026), R, .013, 'ring')
        for k in range(3): a = k * 2.094 + R; C.cyl('Wire%g%d' % (R, k), (dx + R * math.cos(a), .1 + R * math.sin(a), (z + H + .2) / 2), .0025, H + .2 - z, 'black', 8)
    # seating
    C.box('Rug', -2.5, 2.5, -1.9, 1.7, 0, .022, 'rug', .01)
    sofa(C, 0, -1.75, 3.1, 0); sofa(C, -2.65, .15, 2.1, -90); C.place('modern_arm_chair_01', (2.35, .75, .02), -62); C.place('modern_arm_chair_01', (2.4, -.55, .02), -105)
    C.box('CT', -.95, .75, -.45, .5, .30, .345, 'stone', .012, 4); [C.box('CTl%d' % i, a, a + .05, -.32, .37, .022, .30, 'brass', .004) for i, a in enumerate((-.7, .45))]; C.cyl('CT2', (.95, .55, .24), .34, .035, 'dark', 96); C.cyl('CT2l', (.95, .55, .12), .03, .22, 'brass')
    C.place('decorative_book_set_01', (-.5, .05, .345), 25); C.place('brass_goblets', (.95, .55, .26), 0); C.place('ceramic_vase_01', (.35, .15, .345), 0, height=.24)
    C.plain('ceramic', (.80, .78, .74), .35); C.plant(-4.0, 3.0, 0, 2.6, .24); C.plant(4.25, 3.4, 0, 1.9, .2); C.place('side_table_tall_01', (3.15, .1, 0) if house else (3.4, -1.6, 0), 0)
    # outside
    C.box('Earth', -60, x0 - 2.2, -40, 40, -.3, -.08, 'lawnbed', 0); C.slabs('Terr', 'xy', x0 - 2.2, x0 - .05, y0 - (8 if house else 2), y1 + 2, -.05, 'floor', 1.1, 1.2, match='random')
    C.lawn([(-14, x0 - 2.25, -13 if house else -7, 9)]); C.lawn([(-38, -14, -22, 26), (-14, x0 - 2.25, -22, -13 if house else -7), (-14, x0 - 2.25, 9, 26)], step=.9, big=2.5)
    C.place('island_tree_01', (-11.5, 3.5, 0), 30, height=8); C.place('tree_small_02', (-9.6, -1.4, 0), 0, height=4.8); C.place('jacaranda_tree', (-24, 6, 0), 0, height=15); C.place('island_tree_02', (-17, -5, 0), 0, height=8)
    for i in range(18 if house else 12): C.place('shrub_02', (-9.3 - .3 * (i % 3), (-11 if house else -5) + i * 1.0, 0), i * 50, .4, part=i)
    C.horizon(0, 0)
    if dusk: C.sky('belfast_sunset_puresky', 200, .5)
    else: C.sky('kloofendal_48d_partly_cloudy_puresky', 60, .8); C.sun((.80, .25, -.55), 5);
    ex = .6 if dusk else .85
    C.view('hero', (1.2, y0 + .35, 1.45), (-.25, y1, 2.15), 20, 8, exposure=ex); C.view('wide', (4.3, -3.6, 1.55), (-1.6, 2.6, 2.0), 19, 8, exposure=ex); C.view('stone', (1.9, .9, 1.35), (-.6, y1, 1.75), 32, 2.8, exposure=ex)
    C.view('floor', (3.2, -3.3, .55), (-.8, 1.6, .7), 24, 3.5, exposure=ex); C.view('pano', (1.6, -1.0 + .3, 1.55), (0, y1, 1.55), pano=True, exposure=ex)
    return C


def sofa(C, x, y, L, rot, z=.02):
    """a low modern sofa with soft, slightly uneven cushions"""
    import bpy, bmesh
    from mathutils import Matrix, Vector
    T = Matrix.Translation((x, y, z)) @ Matrix.Rotation(math.radians(rot), 4, 'Z'); D = .98; parts = []
    def cush(n, a, b, c, d, e, f, r=.07, puff=.035):
        o = C.box(n, a, b, c, d, e, f, 'sofaf', r, 5); me = o.data; cx, cy, cz = (a + b) / 2, (c + d) / 2, (e + f) / 2
        o.modifiers.new('s', 'SUBSURF').levels = 2; o.modifiers['s'].render_levels = 2; o.modifiers['s'].subdivision_type = 'SIMPLE'
        tx = bpy.data.textures.new(n, 'CLOUDS'); tx.noise_scale = .35; q = o.modifiers.new('d', 'DISPLACE'); q.texture = tx; q.strength = puff; q.mid_level = .5
        for p in me.polygons: p.use_smooth = True
        parts.append(o)
    k = max(2, round(L / 1.0)); w = (L - .44) / k
    cush('SBase', -L / 2, L / 2, -D / 2, D / 2, .10, .27, .04, .01)
    for i in (-1, 1): cush('SArm', min(i * L / 2, i * (L / 2 - .22)), max(i * L / 2, i * (L / 2 - .22)), -D / 2, D / 2, .12, .60, .07)
    cush('SBack', -L / 2 + .1, L / 2 - .1, -D / 2, -D / 2 + .24, .2, .74, .08)
    for i in range(k): a = -L / 2 + .22 + i * w; cush('SSeat', a + .005, a + w - .005, -D / 2 + .2, D / 2 + .02, .26, .45); cush('SBk', a + .01, a + w - .01, -D / 2 + .2, -D / 2 + .42, .44, .84, .09, .05)
    parts.append(C.box('SLeg', -L / 2 + .1, L / 2 - .1, -D / 2 + .1, D / 2 - .1, 0, .1, 'black', .005))
    for o in parts: o.matrix_world = T @ o.matrix_world
