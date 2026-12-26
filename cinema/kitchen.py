# Island kitchen: waterfall stone island, stone splashback, wood tall units, three pendants, garden window.
import math
from cine import Cine
from common import mats, garden
from villa import down, mull

def build(light, stone='white', C=None):
    house = C is not None; C = C or Cine(light)
    if not house: mats(C, stone)
    W, D, H = 7.6, 6.2, 3.2; x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2
    C.slabs('Floor', 'xy', x0, x1, y0, y1, -.03, 'floor', 1.2, 1.2, thick=.03, gap=.0015, match='random'); C.box('Back', x0 - .3, x1 + .3, y1, y1 + .3, 0, H + .3, 'plaster', 0); C.box('Right', x1, x1 + .3, y0, y1, 0, H, 'plaster', 0); None if house else C.box('Front', x0 - .3, x1 + .3, y0 - .3, y0, 0, H, 'plaster', 0)
    mull(C, 'Win', y0, y1, x0, 0, H - .1, 4, 'y'); C.curtain('C1', y0 + .05, y0 + 1.1, x0 + .22, .02, H - .05, 'sheer', 'y')
    C.box('Ceil', x0 - .3, x1 + .3, y0 - .3, y1 + .3, H + .16, H + .3, 'ceil', 0); C.box('Drop', x0 + .5, x1 - .5, y0 + .5, y1 - 1.0, H, H + .08, 'ceil', .004); C.box('CeilW', x0, x1, y1 - .98, y1, H, H + .08, 'wood', 0)
    for n, a in dict(a=(x0 + .52, x1 - .52, y0 + .49, y0 + .5), b=(x0 + .49, x0 + .5, y0 + .5, y1 - 1), c=(x1 - .5, x1 - .49, y0 + .5, y1 - 1)).items(): C.box('Cv' + n, *a, H + .085, H + .11, 'led', 0)
    for x in (-3.2, -1.9, -.6, .7, 2, 3.2): down(C, x, y1 - .75, H, 40)
    for x in (-2, 2): down(C, x, -2, H, 40)
    # back run
    b0, b1 = x0 + .15, 1.75; d = .64
    C.box('Plinth', b0 + .02, b1, y1 - d + .07, y1, 0, .1, 'black', 0); n = 6; w = (b1 - b0) / n
    for i in range(n):
        for a, b in ((.11, .37), (.375, .62), (.625, .845)): C.box('Dr%d%g' % (i, a), b0 + i * w + .0015, b0 + (i + 1) * w - .0015, y1 - d + .02, y1 - d + .04, a, b - .018, 'lac', .002)
    C.box('Car', b0, b1, y1 - d + .04, y1, .1, .85, 'black', 0); C.box('Top', b0 - .01, b1, y1 - d, y1, .86, .90, 'stone', .003, 3)
    C.slabs('Splash', 'xz', b0 - .15, b1, .90, 1.62, y1, 'stone', (b1 - b0) / 3, .72, face=-1, thick=.02, gap=.001); C.box('Shelf', b0 - .15, b1, y1 - .28, y1, 1.62, 1.66, 'wood', .003); C.box('ShL', b0, b1 - .05, y1 - .06, y1 - .045, 1.606, 1.619, 'led', 0); C.box('UpS', b0 - .15, b1, y1 - .02, y1, 1.66, H, 'plaster', 0)
    C.box('Hood', -1.35, -.35, y1 - .40, y1, 1.95, H, 'lac', .004); C.box('HoodB', -1.38, -.32, y1 - .43, y1, 1.91, 1.95, 'brass', .003); C.box('Hob', -1.3, -.4, y1 - .56, y1 - .08, .90, .906, 'hob', .002); [C.torus('Hr%d' % i, (-1.07 + i * .44, y1 - .32, .9065), .10, .0012, 'lac', 64) for i in (0, 1)]
    C.place('brass_pot_01', (-1.07, y1 - .32, .908), 30, height=.16)
    sx = -2.75; C.box('Sink', sx - .36, sx + .36, y1 - .53, y1 - .13, .9005, .9035, 'black', .001); C.box('SinkIn', sx - .34, sx + .34, y1 - .51, y1 - .15, .9036, .904, 'hob', 0)
    C.cyl('Tp', (sx, y1 - .09, 1.09), .014, .38, 'brass'); C.cyl('TpA', (sx, y1 - .19, 1.28), .012, .22, 'brass', 32, 'y'); C.cyl('TpB', (sx, y1 - .30, 1.24), .013, .08, 'brass')
    for i, (k, x, h) in enumerate((('ceramic_vase_02', -3.3, .3), ('jug_01', -2.2, .22), ('wooden_bowl_01', .3, None), ('ceramic_vase_04', .8, .26), ('brass_goblets', 1.35, None))): C.place(k, (x, y1 - .14, 1.66), i * 40, height=h)
    C.place('potted_plant_04', (.95, y1 - .22, .90), 0, 1.1); C.place('wooden_bowl_02', (.4, y1 - .3, .90), 0)
    # tall units with an oven, wood
    for i in range(3): a = 1.78 + i * .655; C.box('Tall%d' % i, a, a + .65, y1 - .66, y1, .1, 2.62, 'woodv', .003); C.box('TallH%d' % i, a + (.60 if i < 2 else .035), a + (.612 if i < 2 else .047), y1 - .69, y1 - .665, .9, 2.0, 'brass', .003)
    C.box('Oven', 2.465, 3.055, y1 - .672, y1 - .655, 1.0, 1.58, 'hob', .004); C.box('OvenH', 2.52, 3.0, y1 - .71, y1 - .695, 1.50, 1.515, 'brass', .004); C.box('TallT', 1.78, x1, y1 - .64, y1, 2.62, H, 'plaster', 0); C.box('TallP', 1.78, x1, y1 - .6, y1, 0, .1, 'black', 0)
    # island: 60 mm mitred top that runs down both ends
    a, b, c, e = -1.75, 1.55, -.75, .4; C.box('IsTop', a, b, c, e, .86, .92, 'stone', .004, 3); [C.box('IsEnd%d' % i, q, q + .06, c, e, 0, .861, 'stone', .004, 3) for i, q in enumerate((a, b - .06))]
    C.box('IsBody', a + .06, b - .06, c + .32, e - .03, .08, .86, 'woodv', .002); [C.box('IsG%d' % i, a + .06 + (b - a - .12) * i / 12, a + .066 + (b - a - .12) * i / 12, c + .313, c + .321, .08, .86, 'black', 0) for i in range(1, 12)]; C.box('IsL', a + .08, b - .08, c + .30, c + .312, .845, .858, 'led', 0); C.box('IsP', a + .1, b - .1, c + .36, e - .07, 0, .08, 'black', 0)
    for i in range(3): stool(C, -1.0 + i * .9, c - .16)
    for i in range(3):
        x = -1.0 + i * .9; C.loft('Pen%d' % i, [(x, -.18, 1.945 - .15 * math.cos(math.pi * q / 24), max(.004, .15 * math.sin(math.pi * q / 24)), max(.004, .15 * math.sin(math.pi * q / 24))) for q in range(25)], 'opal', p=2); C.cyl('PenC%d' % i, (x, -.18, 2.10), .034, .06, 'brass'); C.cyl('PenW%d' % i, (x, -.18, (2.12 + H) / 2), .003, H - 2.12, 'black', 12)
    C.place('wooden_bowl_01', (.75, -.1, .92), 20, 1.2); C.place('ceramic_vase_01', (-1.2, .05, .92), 0, height=.3); C.place('decorative_book_set_01', (-.4, .1, .92), 80); C.plant(x0 + .5, y0 + 1.5, 0, 2.0)
    if not house: garden(C, x0, y0, y1, H)
    else: C.box('WinHead', x0 - .3, x0 + .06, y0 - .3, y1 + .3, H - .12, H + .36, 'plaster', 0)
    ex = .7 if C.dusk else .8
    C.view('hero', (1.9, y0 + .3, 1.45), (-.55, y1, 1.35), 21, 8, exposure=ex); C.view('front', (-.1, y0 + .25, 1.4), (-.1, y1, 1.4), 20, 8, exposure=ex); C.view('stone', (2.5, -1.7, 1.45), (.1, .1, .95), 32, 2.8, exposure=ex); C.view('pano', (1.9, -1.5, 1.5), (-.3, y1, 1.5), pano=True, exposure=ex)
    return C


def stool(C, x, y):
    """counter stool: soft round seat, low curved back, slim brass legs"""
    C.pbr('sofaf', 'curly_teddy_natural', .5, sat=.55, val=1.15, normal=.7)
    C.loft('Seat', [(x, y, .60, .17, .17), (x, y, .605, .19, .19), (x, y, .635, .205, .205), (x, y, .67, .20, .20), (x, y, .685, .17, .17), (x, y, .69, .10, .10)], 'sofaf', p=2)
    import bmesh
    from mathutils import Vector
    bm = bmesh.new(); R = []
    for i in range(41):
        t = math.pi * (1.08 + .84 * i / 40); e = max(.12, (1 - (abs(i - 20) / 20) ** 4) ** .5); q = []
        for k in range(12): a = 2 * math.pi * k / 12; r = .222 + .024 * e * math.cos(a); q.append(bm.verts.new((x + r * math.cos(t), y + r * math.sin(t), .80 + .085 * e * math.sin(a))))
        R.append(q)
    for u, v in zip(R, R[1:]):
        for k in range(12): bm.faces.new((u[k], u[(k + 1) % 12], v[(k + 1) % 12], v[k]))
    for Q in (R[0], R[-1]):
        c = bm.verts.new(sum((v.co for v in Q), Vector()) / 12)
        for k in range(12): bm.faces.new((Q[k], Q[(k + 1) % 12], c))
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces); C._obj('SBk', bm, 'sofaf', smooth=True)
    for sx in (-1, 1):
        for sy in (-1, 1): C.cyl('Lg', (x + sx * .15, y + sy * .15, .31 if sy > 0 else .36), .009, .62 if sy > 0 else .72, 'brass', 24)
    for sx in (-1, 1): C.cyl('Lr', (x + sx * .15, y, .22), .007, .30, 'brass', 20, 'y'); C.cyl('Lq', (x, y + sx * .15, .22), .007, .30, 'brass', 20, 'x')
