# Bright daylight rooms of Design 11: patio with fireplace, fireplace lounge, sofa wall, long hall, two bathrooms, cafe, garden room, courtyard. Our own designs.
import math, random
from mathutils import Matrix
from home import start, room, view, photo, prism, rod, ribbon, again, at, chair, mull, down, sofa, STONES
from kitchen import stool

def ball(C, n, x, y, z, r, mat, q=1.0): return C.loft(n, [(x, y, z - r * q * math.cos(math.pi * j / 16), max(.003, r * math.sin(math.pi * j / 16)), max(.003, r * math.sin(math.pi * j / 16))) for j in range(17)], mat, 48, 2)

def soft(C, loc, d, w, h, power, col):
    """light of the sky that fills the room: seen neither by the camera nor in the polished stone"""
    import bpy
    old = set(bpy.data.objects); C.area(loc, d, w, h, power, col=col)
    for o in set(bpy.data.objects) - old: o.visible_glossy = False; o.visible_camera = False

def fire(C, a, b, y, z, h=.42, d=.34):
    """a long gas fire in a dark opening; the front of the opening is y, towards -y"""
    C.box('FiB', a, b, y + d - .02, y + d, z, z + h, 'black', 0); C.box('FiF', a, b, y, y + d, z - .02, z, 'black', 0); C.box('FiT', a, b, y, y + d, z + h, z + h + .02, 'black', 0); [C.box('FiS', u, u + .02, y, y + d, z, z + h, 'black', 0) for u in (a - .02, b)]
    for n, q in dict(a=(a - .035, b + .035, z - .035, z), b=(a - .035, b + .035, z + h, z + h + .035), c=(a - .035, a, z, z + h), d=(b, b + .035, z, z + h)).items(): C.box('FiR' + n, q[0], q[1], y - .012, y + .01, q[2], q[3], 'black', .002)
    R = random.Random(3); C.box('FiL', a + .08, b - .08, y + d / 2 - .05, y + d / 2 + .05, z, z + .035, 'black', .004); C.plain('fire', (1, .42, .08), emit=9)
    for i in range(int((b - a) / .045)):
        x = a + .12 + (b - a - .24) * R.random(); t = h * (.25 + .45 * R.random()); yy = y + d / 2 + R.uniform(-.03, .03); w = R.uniform(.010, .022); s = R.uniform(-.02, .02)
        C.loft('Fl%d' % i, [(x + s * k * k, yy, z + .03 + t * k, max(.0008, w * r), max(.0008, w * r * .6)) for k, r in ((0, .4), (.12, .95), (.3, 1), (.5, .7), (.72, .35), (1, .02))], 'fire', 16, 2)
    C.area(((a + b) / 2, y + d / 2, z + h * .5), (0, -1, -.3), b - a - .3, .2, 26, col=(1, .5, .18))

def outside(C, clear, hedge=11.0, fence=True):
    """garden all round an open terrace. clear = x0, x1, y0, y1 of the terrace"""
    x0, x1, y0, y1 = clear; C.box('Earth', -70, 70, -60, 70, -.35, -.09, 'lawnbed', 0)
    C.lawn([(x0 - 6, x0 - .1, y0, y1 + 6), (x0 - .1, x1 + 6, y1 + .1, y1 + 6)]); C.lawn([(x0 - 20, x0 - 6, -14, y1 + 26), (x0 - 6, x1 + 18, y1 + 6, y1 + 26)], step=.9, big=2.5)
    if fence:
        for i in range(46): u = x0 - 7 + i * .5; C.box('Fe%d' % i, u, u + .47, y1 + 7, y1 + 7.03, -.1, 1.75 + .02 * (i % 3), 'woodv', .004)
        for i in range(34): v = y0 - 3 + i * .5; C.box('Fg%d' % i, x0 - 7.03, x0 - 7, v, v + .47, -.1, 1.75 + .02 * (i % 3), 'woodv', .004)
    for i in range(34): C.place('shrub_02' if i % 3 else 'shrub_04', (x0 - 6 + i * .62, y1 + 6.1 + .35 * (i % 2), 0), i * 67, .95 + .18 * (i % 4), part=i)
    for i in range(20): C.place('shrub_02' if i % 4 else 'shrub_04', (x0 - 6.1 + .35 * (i % 2), y0 - 1 + i * .7, 0), i * 41, .95 + .16 * (i % 4), part=i)
    for k, x, y, h in (('island_tree_01', x0 - 3.6, y1 + 3.6, 6.5), ('tree_small_02', x0 + 2.6, y1 + 4.4, 4.8), ('jacaranda_tree', x0 - 12, y1 + 13, 13), ('island_tree_02', x0 + 4, y1 + 13, 10), ('jacaranda_tree', x1 + 4, y1 + 16, 14), ('island_tree_02', x0 - 13, y1 + 2, 9), ('tree_small_02', x1 + 1.5, y1 + 5, 5)): C.place(k, (x, y, 0), 40 * x, height=h)
    C.horizon(0, 6, 44, 36)
    if C.dusk: C.sky('belfast_sunset_puresky', 200, .5); C.spot((x0 - 3, y1 + 3, .1), (0, .25, 1), 260, 75)
    else: C.sky('kloofendal_48d_partly_cloudy_puresky', 60, .9); C.sun((.55, .5, -.62), 4.6)

def patio(light):
    C = start(light, 'travertine', 'cream', 'black'); x0, x1, y0, y1 = -4.6, 4.4, -4, 3.6; H = 3.3; C.box('Floor', x0, x1, y0, y1, -.06, 0, 'm2', .004)
    a, b, y = -2.3, -.35, 1.6; f0, f1, fz, fh = -1.95, -.7, .82, .44          # the column is built round the opening of the fire
    for n, q in dict(l=(a, f0, 0, H), r=(f1, b, 0, H), b=(f0, f1, 0, fz), t=(f0, f1, fz + fh, H)).items(): C.box('Co' + n, q[0], q[1], y, y + .85, q[2], q[3], 'm1', 0)
    fire(C, f0 + .02, f1 - .02, y, fz + .02, fh - .04)
    C.box('Roof', x0 + .6, x1 + .6, y0 - .4, y1 + .1, H, H + .05, 'wood', 0); C.box('RoofT', x0 + .5, x1 + .7, y0 - .5, y1 + .2, H + .051, H + .4, 'black', .006)
    for i in range(7): yy = y0 + .4 + i * 1.12; C.box('Bm%d' % i, x0 + .62, x1 + .6, yy - .06, yy + .06, H - .18, H, 'wood', .006)
    for x, yy in ((1.35, y1 - .2), (x1 - .1, y1 - .2), (x0 + .8, y1 - .2)): C.box('Po', x - .08, x + .08, yy - .08, yy + .08, 0, H - .18, 'black', .006)
    [down(C, x, yy, H, 12) for x in (-3, 0, 3) for yy in (-2.2, .4)]
    sofa(C, 2.0, 1.95, 2.9, 180, z=0); sofa(C, 3.55, -.2, 2.4, 90, z=0); C.box('Tb', 1.1, 2.3, -.45, .35, .30, .36, 'm3', .008, 3); C.box('TbB', 1.2, 2.2, -.35, .25, 0, .30, 'wood', .006); C.place('potted_plant_04', (1.5, -.05, .36), 0, .9); C.place('wooden_bowl_01', (1.95, .0, .36), 0, 1.1)
    C.place('potted_plant_01', (-3.2, 2.6, 0), 30, 1.5); C.plant(-.05, 2.6, 0, 1.6, .22); C.place('potted_plant_01', (.1, 2.0, 0), 80, 1.0); outside(C, (x0, x1, y0, y1)); soft(C, (0, -1.5, H - .25), (0, .3, -1), 6, 4, 170, col=(1, .97, .93)); view(C, (.35, y0 + .3, 1.6), (.0, y1, 1.2), 20, .8); return C

def fire_lounge(light):
    C = start(light, 'black', 'cream', 'travertine'); H = 3.4; x0, x1, y0, y1 = room(C, 8.0, 6.2, H, 'm2', back=None, lights=((-2.4, -1), (2.4, -1), (0, -1.8))); y = y1 - .03; a, b, z, h = -1.55, -.05, .62, .42
    C.box('Bk', x0 - .3, x1 + .3, y1 + .4, y1 + .6, 0, H + .3, 'plaster', 0)
    for n, q in dict(l=(-2.2, a, 0, H + .18), r=(b, x1, 0, H + .18), b=(a, b, 0, z), t=(a, b, z + h, H + .18)).items(): C.box('W' + n, q[0], q[1], y, y1 + .39, q[2], q[3], 'm1', 0)
    fire(C, a + .02, b - .02, y, z + .02, h - .04); C.box('WdB', x0, -2.2, y, y1 + .39, 0, H + .18, 'black', 0); [C.box('Wd%d' % i, x0 + i * .3 + .003, min(-2.2, x0 + (i + 1) * .3 - .003), y - .02, y, 0, H + .18, 'woodv', .002) for i in range(6)]; C.box('WdL', -2.212, -2.2, y - .03, y - .018, 0, H + .18, 'led', 0)
    C.box('Hearth', -2.2, 3.1, y - .52, y, .30, .38, 'm3', .006, 3); C.box('HeB', -2.1, 3.0, y - .46, y, .06, .30, 'wood', .004); C.box('HeL', -2.0, 2.9, y - .4, y - .38, .045, .058, 'led', 0)
    C.box('ArF', 1.0, 2.3, y - .045, y, 1.25, 2.55, 'brass', .003); C.box('Ar', 1.02, 2.28, y - .052, y - .044, 1.27, 2.53, 'linen', .002); R = random.Random(9)
    for i in range(5): cx, cz, r = 1.4 + R.random() * .5, 1.6 + R.random() * .6, .10 + R.random() * .22; C.cyl('ArC%d' % i, (cx, y - .053 - i * .0006, cz), r, .001, ('cloth', 'brass', 'wood', 'dark', 'plaster')[i], 96, 'y')
    for k, x, hh in (('ceramic_vase_01', .4, .28), ('brass_vase_01', 2.7, .34), ('ceramic_vase_02', .7, .24)): C.place(k, (x, y - .26, .38), 0, height=hh)
    C.place('decorative_book_set_01', (2.2, y - .26, .38), 12); C.plant(3.55, y - .5, 0, 2.2, .24); C.box('Rug', -2.4, 2.2, -1.5, 1.5, 0, .022, 'rug', .01); sofa(C, -2.5, .1, 2.7, -90); C.place('modern_arm_chair_01', (2.3, .7, .02), -100); C.place('modern_arm_chair_01', (2.2, -.7, .02), -75)
    C.box('Tb', -.75, .75, -.45, .45, .26, .34, 'm3', .008, 3); C.box('TbB', -.6, .6, -.3, .3, .02, .26, 'wood', .006); C.place('wooden_bowl_01', (-.3, 0, .34), 0, 1.1); C.place('decorative_book_set_01', (.35, .1, .34), 40); [C.spot((x, y1 - .8, H - .05), (0, .4, -1), 40, 50) for x in (-1.4, .6, 1.8, 3)]; soft(C, (0, -1, H - .05), (0, .2, -1), 5, 3, 100, col=(1, .96, .91)); view(C, (.55, y0 + .25, 1.4), (-.15, y1, 1.35), 20, .95); return C

def lamp(C, x, y, z):
    C.loft('LpB', [(x, y, z + q, r, r) for q, r in ((0, .09), (.015, .09), (.03, .035), (.10, .06), (.22, .085), (.34, .055), (.42, .02), (.50, .015))], 'steel', 64, 2); ribbon(C, 'LpS', [(x + .17 * math.cos(k * math.pi / 24), y + .17 * math.sin(k * math.pi / 24), z + .48) for k in range(49)], [(x + .145 * math.cos(k * math.pi / 24), y + .145 * math.sin(k * math.pi / 24), z + .78) for k in range(49)], 'linen', .004); ball(C, 'LpO', x, y, z + .6, .05, 'opal'); C.spot((x, y, z + .62), (0, 0, 1), 14, 120); C.spot((x, y, z + .58), (0, 0, -1), 14, 120)

def sofa_wall(light):
    C = start(light, 'brown' if 'brown' in STONES else 'golden', 'cream', 'black'); H = 3.0; x0, x1, y0, y1 = room(C, 6.6, 5.2, H, 'm2', back='m1', lights=((-1.8, 0), (1.8, 0)), win=3); sofa(C, 0, y1 - .62, 2.8, 180, z=0)
    for s in (-1, 1):
        x = s * 1.95; C.box('Sd%d' % s, x - .30, x + .30, y1 - .85, y1 - .25, .53, .56, 'm3', .004); [C.box('SdL', x + i * .28 - .01, x + i * .28 + .01, y1 - .55 + j * .28 - .01, y1 - .55 + j * .28 + .01, 0, .53, 'black', 0) for i in (-1, 1) for j in (-1, 1)]; lamp(C, x, y1 - .55, .56)
    for s in (-1, 1): o = C.loft('Pw%d' % s, [(0, 0, k * .13 - .065, .23 * math.cos(k * 1.2 - .6) ** .5, .22 * math.cos(k * 1.2 - .6) ** .5) for k in (0, .15, .35, .5, .65, .85, 1)], 'cloth', 64, 3.4); o.matrix_world = Matrix.Translation((s * .85, y1 - .62, .66)) @ Matrix.Rotation(math.radians(68), 4, 'X')
    C.box('Rug', -1.9, 1.9, -1.1, 1.3, 0, .02, 'rug', .01); C.cyl('Tg', (0, .15, .42), .62, .012, 'glass', 128); C.torus('TgR', (0, .15, .42), .625, .012, 'black'); C.torus('TgB', (0, .15, .035), .5, .010, 'black'); [rod(C, 'TgL', (.5 * math.cos(k * 2.094), .15 + .5 * math.sin(k * 2.094), .03), (.6 * math.cos(k * 2.094), .15 + .6 * math.sin(k * 2.094), .42), .010, 'black') for k in range(3)]
    C.place('decorative_book_set_01', (-.2, .1, .427), 15); C.place('potted_plant_04', (.22, .2, .427), 0, .75); C.plant(x1 - .45, y1 - .5, 0, 1.9, .2); C.box('Sk', x0, x1, y1 - .012, y1, 0, .07, 'black', 0); [C.spot((x, y1 - .8, H - .05), (0, .4, -1), 45, 50) for x in (-2.2, -.75, .75, 2.2)]; view(C, (.1, y0 + .25, 1.35), (0, y1, 1.2), 22, .7); return C

def long_hall(light):
    C = start(light, 'white', 'white', 'cream', 'black'); W, D, H = 5.0, 7.6, 3.0; x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2; C.box('Floor', x0, x1, y0, y1, -.04, 0, 'm3', 0); C.box('Left', x0 - .3, x0, y0, y1, 0, H + .3, 'm1', 0); C.box('Right', x1, x1 + .3, y0, y1, 0, H + .3, 'm2', 0); C.box('Front', x0 - .3, x1 + .3, y0 - .3, y0, 0, H + .3, 'plaster', 0)
    mull(C, 'Win', x0 + .5, x1 - .5, y1 + .05, 0, 2.7, 4, 'x'); C.box('WhT', x0, x1, y1, y1 + .3, 2.7, H + .3, 'plaster', 0); [C.box('Wh%d' % s, *sorted((s * W / 2, s * (W / 2 - .5))), y1, y1 + .3, 0, 2.7, 'plaster', 0) for s in (-1, 1)]; C.curtain('C1', x0 + .55, x1 - .55, y1 - .10, .02, H - .05, 'sheer', 'x'); C.curtain('C2', x0 + .05, x0 + .75, y1 - .2, .02, H - .05, 'cloth', 'x'); C.curtain('C3', x1 - .75, x1 - .05, y1 - .2, .02, H - .05, 'cloth', 'x')
    C.box('Ceil', x0 - .3, x1 + .3, y0 - .3, y1 + .3, H + .14, H + .3, 'ceil', 0); C.box('Drop', x0 + .6, x1 - .6, y0 + .3, y1 - .6, H, H + .06, 'ceil', .004); [C.box('Cv%d' % s, *sorted((s * (W / 2 - .59), s * (W / 2 - .58))), y0 + .3, y1 - .6, H + .065, H + .09, 'led', 0) for s in (-1, 1)]
    for s in (-1, 1): C.box('Tr%d' % s, s * .9 - .03, s * .9 + .03, y0 + .8, y1 - 1.0, H - .004, H + .001, 'black', 0); [C.spot((s * .9, y, H - .01), (s * .5, 0, -1), 40, 60) for y in (-2.2, -.4, 1.4)]
    sofa(C, x0 + .55, .5, 2.9, -90, z=0); C.box('Rug', x0 + .5, 1.2, -1.2, 2.2, 0, .018, 'rug', .01); C.box('Tb', -.55, .35, .0, 1.0, .28, .34, 'm4', .006, 3); C.box('TbB', -.4, .2, .15, .85, .018, .28, 'black', .004); C.place('potted_plant_04', (-.2, .6, .34), 0, 1.0); C.place('wooden_bowl_02', (.05, .25, .34), 0, 1.0)
    y, z = .5, 1.4; C.box('TV', x1 - .045, x1 - .012, y - .85, y + .85, z - .48, z + .48, 'screen', .004); C.quads['tv'] = [(x1 - .0455, y + .835, z + .47), (x1 - .0455, y - .835, z + .47), (x1 - .0455, y - .835, z - .47), (x1 - .0455, y + .835, z - .47)]; C.box('Cn', x1 - .42, x1, y - 1.5, y + 1.5, .36, .42, 'm4', .005, 3); C.box('CnB', x1 - .38, x1, y - 1.4, y + 1.4, .16, .36, 'wood', .004); C.box('CnL', x1 - .3, x1 - .28, y - 1.3, y + 1.3, .145, .158, 'led', 0); C.place('ceramic_vase_01', (x1 - .2, y + 1.25, .42), 0, height=.28); C.place('decorative_book_set_01', (x1 - .2, y - 1.15, .42), 90)
    C.plant(x0 + .5, y1 - .8, 0, 2.0, .22); C.plant(x1 - .5, y1 - .8, 0, 1.6, .2); C.cyl('Lb', (x0 + .45, -1.45, .012), .14, .024, 'black'); C.cyl('Lp', (x0 + .45, -1.45, .8), .012, 1.6, 'black'); ball(C, 'Lo', x0 + .45, -1.45, 1.68, .11, 'opal')
    C.box('Earth', -60, 60, y1 + .3, 60, -.3, -.08, 'lawnbed', 0); C.lawn([(-7, 7, y1 + .5, y1 + 7)]); [C.place('shrub_02', (-7 + i * .7, y1 + 7 + .3 * (i % 2), 0), i * 50, 1.0 + .1 * (i % 3), part=i) for i in range(21)]; C.place('island_tree_01', (-2.5, y1 + 5, 0), 30, height=7); C.place('tree_small_02', (2.4, y1 + 4.4, 0), 0, height=4.6); C.horizon(0, 6)
    if C.dusk: C.sky('belfast_sunset_puresky', 20, .5)
    else: C.sky('kloofendal_48d_partly_cloudy_puresky', 60, 1.1); C.sun((.22, -.8, -.6), 4.5)
    soft(C, (0, -1, H - .05), (0, .1, -1), 3, 5, 130, col=(1, .96, .91)); view(C, (.15, y0 + .25, 1.45), (-.05, y1, 1.2), 20, .95); return C

def basin(C, n, x, y, z, r=.21): C.loft(n, [(x, y, z, r * .72, r * .6), (x, y, z + .02, r * .85, r * .7), (x, y, z + .11, r * 1.08, r * .85), (x, y, z + .125, r * 1.1, r * .87), (x, y, z + .122, r * 1.04, r * .82), (x, y, z + .04, r * .8, r * .62), (x, y, z + .025, r * .4, r * .3)], 'ceramic', p=2.4)
def tap(C, x, y, z): C.cyl('T', (x, y - .05, z), .012, .10, 'brass', 32, 'y'); C.cyl('U', (x, y - .14, z), .011, .16, 'brass', 32, 'y'); C.cyl('V', (x, y - .215, z - .02), .012, .04, 'brass'); C.cyl('Tk', (x + .12, y - .03, z), .02, .05, 'brass', 32, 'y')
def wc(C, x, y):
    C.loft('Wc', [(x, y - .27, z, a, b) for z, a, b in ((.12, .11, .17), (.16, .14, .22), (.30, .175, .26), (.385, .185, .275), (.40, .18, .27))], 'ceramic', 96, 2.6); C.loft('WcS', [(x, y - .27, z, a, b) for z, a, b in ((.402, .18, .27), (.408, .188, .278), (.428, .188, .278), (.436, .17, .26))], 'ceramic', 96, 2.6); C.box('WcP', x - .12, x + .12, y - .012, y, 1.02, 1.18, 'brass', .003); [C.cyl('WcB', (x + s * .05, y - .015, 1.10), .035, .008, 'brass', 48, 'y') for s in (-1, 1)]
def tub(C, x, y, a=.85, b=.42): C.loft('Tub', [(x, y, 0, a * .78, b * .75), (x, y, .02, a * .8, b * .78), (x, y, .35, a * .9, b * .9), (x, y, .57, a, b), (x, y, .585, a * .99, b * .985), (x, y, .575, a * .96, b * .93), (x, y, .30, a * .83, b * .78), (x, y, .16, a * .6, b * .55)], 'ceramic', 128, 2.5); C.loft('TubW', [(x, y, .30, a * .82, b * .77), (x, y, .43, a * .885, b * .84)], 'water', 128, 2.5)

def bath_shower(light):
    C = start(light, 'cream', 'white', 'cream'); H = 3.0; x0, x1, y0, y1 = room(C, 5.4, 4.8, H, 'm3', back='m2', lights=((-1.5, 0), (.3, 0), (1.9, .8)), win=3); y = y1; a, b = x0 + .35, .75
    C.box('RwM', x1 - .02, x1, y0, y1, 0, H + .18, 'm2', 0); C.box('Ct', a, b, y - .58, y, .80, .87, 'm1', .005, 3); C.box('CtB', a + .02, b - .02, y - .54, y, .34, .80, 'lac', .004); [C.box('CtG', u - .002, u + .002, y - .5425, y - .53, .34, .79, 'black', 0) for u in [a + (b - a) * i / 4 for i in (1, 2, 3)]]; C.box('CtR', a + .02, b - .02, y - .546, y - .54, .765, .775, 'brass', 0); C.box('CtL', a + .1, b - .1, y - .45, y - .43, .325, .338, 'led', 0)
    for i, x in enumerate((a + .72, b - .72)):
        basin(C, 'Bs%d' % i, x, y - .29, .87); tap(C, x, y, 1.14); C.box('MrF%d' % i, x - .40, x + .40, y - .03, y - .004, 1.18, 2.55, 'brass', .004); C.box('Mr%d' % i, x - .385, x + .385, y - .034, y - .029, 1.195, 2.535, 'mirror', 0); C.box('MrL%d' % i, x - .42, x + .42, y - .016, y - .006, 1.16, 2.57, 'led', 0)
    for x in (a + .1, (a + b) / 2, b - .1): C.box('ScB', x - .025, x + .025, y - .03, y, 1.55, 1.75, 'brass', .003); C.cyl('ScA', (x, y - .07, 1.66), .008, .10, 'brass', 24, 'y'); ball(C, 'ScO', x, y - .13, 1.74, .065, 'opal')
    C.place('potted_plant_04', ((a + b) / 2, y - .28, .87), 0, 1.0); C.place('ceramic_vase_04', (a + .2, y - .2, .87), 0, height=.2); g = .98          # the glass room of the shower
    C.box('G1', g - .005, g + .005, y - 1.75, y - .01, .02, 2.45, 'glass', 0); C.box('G2', g + .02, g + .68, y - 1.755, y - 1.745, .02, 2.45, 'glass', 0); C.box('G3', g + .72, x1 - .05, y - 1.755, y - 1.745, .02, 2.45, 'glass', 0)
    for q in ((g - .012, g + .012, y - 1.76, y, 2.45, 2.475), (g, x1 - .02, y - 1.762, y - 1.738, 2.45, 2.475), (g - .012, g + .012, y - 1.762, y - 1.738, 0, 2.475), (g + .69, g + .712, y - 1.762, y - 1.738, 0, 2.475), (g, x1 - .02, y - 1.762, y - 1.738, 0, .02), (g - .012, g + .012, y - 1.76, y, 0, .02)): C.box('Gf', *q, 'brass', .002)
    C.cyl('Gh', (g + .62, y - 1.79, 1.1), .012, .5, 'brass'); xs = 1.85; C.cyl('SrP', (xs, y - .04, 1.65), .011, 1.3, 'brass'); C.cyl('SrA', (xs, y - .22, 2.3), .011, .38, 'brass', 32, 'y'); C.cyl('SrH', (xs, y - .42, 2.265), .13, .012, 'brass', 96); C.box('SrM', xs - .13, xs + .13, y - .05, y - .01, 1.0, 1.05, 'brass', .006); C.cyl('SrW', (xs + .02, y - .09, 1.35), .018, .22, 'brass')
    C.box('Ni', xs - .72, xs - .32, y - .012, y - .002, 1.2, 1.55, 'black', 0); C.box('NiF', xs - .74, xs - .30, y - .008, y - .001, 1.18, 1.57, 'brass', .002); C.box('NiS', xs - .72, xs - .32, y - .07, y - .01, 1.2, 1.215, 'm1', .001); C.place('ceramic_vase_04', (xs - .6, y - .045, 1.215), 0, height=.13); C.box('Mat', -1.5, -.2, .9, 1.5, 0, .02, 'towel', .01)
    [C.box('Tw%d' % i, b - .42, b - .08, y - .45, y - .15, .87 + i * .05, .915 + i * .05, 'towel', .018, 4) for i in range(2)]; [C.spot((x, y1 - .7, H - .05), (0, .4, -1), 40, 55) for x in (-1.6, -.2, 1.85)]; view(C, (-.25, y0 + .25, 1.45), (.1, y1, 1.25), 21, .75); return C

def bath_tub(light):
    C = start(light, 'black', 'white', 'white', 'blue'); H = 3.0; x0, x1, y0, y1 = room(C, 5.6, 4.6, H, 'm3', back='m2', lights=((-1.4, 0), (1.2, 0)), win=3); y = y1; a, b = -.35, 1.35; tub(C, -1.75, y - .95)
    C.cyl('Ft', (-.72, y - .5, .48), .014, .96, 'brass'); C.cyl('Fu', (-.84, y - .5, .95), .013, .26, 'brass', 32, 'x'); C.cyl('Fv', (-.96, y - .5, .92), .014, .06, 'brass'); C.box('Hw', x0, x1, y - .10, y, 0, 1.12, 'm4', .004); C.box('HwT', x0, x1, y - .12, y, 1.12, 1.15, 'm1', .004, 3); y -= .10
    C.box('Ct', a, b, y - .52, y, .80, .86, 'm1', .005, 3); C.box('CtB', a + .03, b - .03, y - .48, y, .42, .80, 'wood', .004); C.box('CtG', .498, .502, y - .483, y - .47, .42, .79, 'black', 0); [C.box('Leg', u - .012, u + .012, y - .5, y - .476, 0, .8, 'black', .002) for u in (a + .02, b - .02)]; basin(C, 'Bs', .5, y - .27, .86, .24); tap(C, .5, y, 1.09)
    C.cyl('Md', (.5, y1 - .016, 1.88), .565, .02, 'led', 160, 'y'); C.cyl('Mf', (.5, y1 - .024, 1.88), .55, .03, 'brass', 160, 'y'); C.cyl('Mm', (.5, y1 - .032, 1.88), .535, .025, 'mirror', 160, 'y'); wc(C, 2.05, y); C.box('Shf', 1.7, 2.5, y1 - .16, y1, 1.75, 1.785, 'wood', .003); C.place('potted_plant_04', (1.9, y1 - .08, 1.785), 0, .7); C.place('ceramic_vase_02', (2.3, y1 - .08, 1.785), 0, height=.22)
    C.place('ceramic_vase_04', (-.15, y - .2, .86), 0, height=.2); [C.box('Tw%d' % i, 1.0, 1.28, y - .4, y - .12, .86 + i * .05, .905 + i * .05, 'towel', .018, 4) for i in range(2)]; C.plant(-2.45, y - .25, 0, 1.7, .18); C.box('St', -1.0, -.68, -.0, .32, .42, .45, 'wood', .004); [C.box('StL', -1.0 + i * .29, -.97 + i * .29, .0 + j * .29, .03 + j * .29, 0, .42, 'wood', .002) for i in (0, 1) for j in (0, 1)]; C.box('StT', -.98, -.7, .02, .3, .45, .51, 'towel', .018, 4)
    for x in (-1.9, -1.55): ball(C, 'Pn', x, y1 - .5, 2.0 + (x + 1.9) * .6, .085, 'opal'); C.cyl('Pw', (x, y1 - .5, 2.6), .003, 1.0, 'brass', 8)
    [C.spot((x, y1 - .7, H - .05), (0, .4, -1), 40, 55) for x in (-1.75, .5, 2.05)]; view(C, (.2, y0 + .25, 1.45), (.02, y1, 1.15), 21, .75); return C

def cafe(light):
    C = start(light, 'travertine', 'cream', 'black', 'white'); H = 3.4; x0, x1, y0, y1 = room(C, 8.4, 6.2, H, 'm2', back='m1', lights=((-2.4, -1), (2.4, -1), (0, -1)), cove=False); y = y1; C.box('BnS', -1.6, x1, y - .55, y, .40, .50, 'cloth', .04, 5); C.box('BnB', -1.6, x1, y - .50, y, 0, .40, 'wood', .004); [C.box('BnK%d' % i, -1.6 + i * .58 + .005, -1.6 + (i + 1) * .58 - .005, y - .14, y - .01, .52, 1.0, 'cloth', .035, 5) for i in range(10)]
    for i in range(4):
        x = -.95 + i * 1.32; C.loft('Tt%d' % i, [(x, y - .92, z, r, r) for z, r in ((.71, .34), (.715, .355), (.74, .355), (.745, .345))], 'm4', 96, 2); C.cyl('Tp%d' % i, (x, y - .92, .36), .022, .70, 'brass'); C.cyl('Tq%d' % i, (x, y - .92, .012), .20, .024, 'brass', 96); C.moved(Matrix.Translation((x, y - 1.55, 0)), lambda: chair(C)); C.place('brass_goblets' if i % 2 else 'ceramic_vase_04', (x, y - .92, .745), i * 40, **({} if i % 2 else dict(height=.2)))
        ball(C, 'Wo%d' % i, x, y - .16, 1.95, .09, 'opal'); C.cyl('Wa%d' % i, (x, y - .08, 1.95), .008, .15, 'brass', 24, 'y'); C.cyl('Wb%d' % i, (x, y - .01, 1.75), .012, .7, 'brass')
    a, b = x0 + .7, -1.95; C.box('Br', a, b, .2, y - .9, 1.02, 1.07, 'm3', .006, 3); C.box('BrF', a + .08, b - .12, .3, y - .92, 0, 1.02, 'm3', 0); [C.box('BrN%d' % i, b - .12, b - .095, .32 + i * .1, .37 + i * .1, .06, 1.0, 'woodv', .003) for i in range(18)]; C.box('BrL', b - .118, b - .1, .3, y - .95, 1.0, 1.012, 'led', 0); [stool(C, b + .32, .75 + i * .75) for i in range(2)]
    [C.box('Sh%d' % i, a, b, y - .26, y, z, z + .035, 'wood', .003) for i, z in enumerate((1.55, 2.05, 2.55))]; [C.place(k, (a + .2 + j * .33, y - .13, z + .035), j * 50, height=h) for z in (1.55, 2.05) for j, (k, h) in enumerate((('jug_01', .24), ('ceramic_vase_02', .28), ('brass_vase_01', .3), ('ceramic_vase_04', .22)))]; C.box('ShL', a, b, y - .02, y - .01, 1.52, 1.53, 'led', 0)
    for i in range(3): yy = .6 + i * .75; C.cyl('Pd%d' % i, ((a + b) / 2, yy, 2.1), .13, .16, 'brass', 64, r2=.05); C.cyl('PdW%d' % i, ((a + b) / 2, yy, 2.85), .003, 1.4, 'black', 8); C.spot(((a + b) / 2, yy, 2.0), (0, 0, -1), 20, 80)
    C.plant(x1 - .5, y - 2.4, 0, 2.1, .24); C.plant(x0 + .5, -.6, 0, 1.8, .2); [C.spot((x, y1 - .9, H + .1), (0, .4, -1), 45, 50) for x in (-.9, .5, 1.8, 3.1)]; soft(C, (0, -1, H), (0, .2, -1), 5, 3, 130, col=(1, .96, .91)); view(C, (.7, y0 + .25, 1.5), (.15, y1, 1.15), 20, 1.0); return C

def garden_room(light):
    C = start(light, 'cream', 'travertine', 'white'); W, D, H = 6.4, 6.0, 3.2; x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2; C.box('Floor', x0, x1, y0, y1, -.04, 0, 'm1', 0); C.box('Right', x1, x1 + .3, y0, y1 + .3, 0, H + .4, 'plaster', 0); C.box('Front', x0 - .3, x1 + .3, y0 - .3, y0, 0, H + .4, 'plaster', 0); k = .55
    C.box('LwB', x0 - .12, x1, y1, y1 + .24, 0, k, 'm2', 0); C.box('LwL', x0 - .24, x0, y0, y1 + .24, 0, k, 'm2', 0); C.box('SlB', x0 - .02, x1, y1 - .05, y1 + .26, k, k + .035, 'm3', .005, 3); C.box('SlL', x0 - .26, x0 + .05, y0, y1 + .26, k, k + .035, 'm3', .005, 3); M = C.M['black']; C.M['black'] = C.M['lac']; mull(C, 'Wb', x0, x1, y1 + .12, k + .035, H, 6, 'x'); mull(C, 'Wl', y0, y1 + .1, x0 - .12, k + .035, H, 6, 'y')
    [C.box('WbH%d' % i, x0, x1, y1 + .10, y1 + .14, z - .012, z + .012, 'lac', 0) for i, z in enumerate((1.45, 2.3))]; [C.box('WlH%d' % i, x0 - .14, x0 - .10, y0, y1, z - .012, z + .012, 'lac', 0) for i, z in enumerate((1.45, 2.3))]
    for i in range(7): u = x0 + W * i / 6; C.box('Rf%d' % i, u - .035, u + .035, y0, y1 + .2, H, H + .14, 'lac', .003)
    C.M['black'] = M; C.box('RfG', x0 - .2, x1, y0, y1 + .2, H + .145, H + .155, 'glass', 0); C.box('RfE', x0 - .2, x1, y1 + .02, y1 + .22, H, H + .16, 'lac', .003); C.box('RfF', x0 - .24, x0 - .02, y0, y1 + .2, H, H + .16, 'lac', .003)
    C.place('outdoor_table_chair_set_01', (-.6, .5, 0), 20); C.place('modern_arm_chair_01', (1.75, 1.3, 0), -130); C.cyl('St', (1.0, 1.75, .44), .25, .03, 'm3', 96); C.cyl('StP', (1.0, 1.75, .22), .02, .43, 'brass'); C.cyl('StQ', (1.0, 1.75, .01), .16, .02, 'brass', 64); C.place('potted_plant_04', (1.0, 1.75, .455), 0, .8)
    for x, y, h in ((-2.6, 2.4, 2.3), (.3, 2.5, 1.7), (2.7, 2.4, 2.4), (-2.7, -.3, 1.5)): C.plant(x, y, 0, h, .23)
    C.place('potted_plant_01', (-1.7, 2.5, 0), 20, 1.3); C.place('potted_plant_01', (1.9, 2.5, 0), 70, 1.1); [C.place(q, (x, y1 + .1, k + .035), 0, height=.24) for q, x in (('ceramic_vase_02', -.8), ('jug_01', -.4))]; [(ball(C, 'Lo', x, y, z, .16, 'opal'), C.cyl('Lw', (x, y, (z + H) / 2 + .08), .003, H - z - .16, 'brass', 8)) for x, y, z in ((-.6, .5, 2.15), (.1, 1.0, 2.45))]
    outside(C, (x0 - .3, x1, y0, y1 + .3)); view(C, (.9, y0 + .3, 1.95), (-.25, y1, .75), 20, .3); return C

def courtyard(light):
    C = start(light, 'cream', 'travertine', 'granite', 'white'); x0, x1, y0, y1 = -4.8, 4.4, -4.2, 4.0; C.box('Floor', x0, x1, y0, y1, -.06, 0, 'm1', .004); [C.box('Sp%d' % i, .4, x1, y1 - 1.05 + i * .35, y1 + .6, i * .15, (i + 1) * .15, 'm3', .008, 3) for i in range(3)]; H = 3.4
    C.box('Bw', .2, x1 + .6, y1 + .6, y1 + .9, 0, H, 'm2', 0); C.box('Rw', x1, x1 + .3, y0, y1 + .9, 0, H, 'm2', 0); C.box('Cap', .16, x1 + .64, y1 + .56, y1 + .94, H, H + .06, 'm3', .006); C.box('CapR', x1 - .04, x1 + .34, y0, y1 + .56, H, H + .06, 'm3', .006); C.box('Dr', 1.4, 3.4, y1 + .56, y1 + .60, .45, 2.75, 'woodv', .004); C.box('DrF', 1.3, 3.5, y1 + .57, y1 + .60, .45, 2.85, 'black', .004); C.cyl('DrH', (2.3, y1 + .52, 1.5), .014, .8, 'brass'); C.cyl('DrI', (2.5, y1 + .52, 1.5), .014, .8, 'brass'); C.box('DrG', 2.396, 2.404, y1 + .555, y1 + .57, .45, 2.75, 'black', 0)
    for n, q in dict(a=(x0 + .1, .15, y1 - .5, y1 + .1), b=(x0 + .1, x0 + .7, .4, y1 - .5)).items(): C.box('Pl' + n, *q, 0, .46, 'm4', .008, 3); C.box('Ps' + n, q[0] + .1, q[1] - .1, q[2] + .1, q[3] - .1, .44, .465, 'lawnbed', 0)
    for i in range(9): C.place('shrub_04' if i % 2 else 'shrub_02', (x0 + .5 + i * .52, y1 - .2, .45), i * 60, .5 + .06 * (i % 3), part=i)
    for i in range(6): C.place('shrub_02' if i % 2 else 'fern_02', (x0 + .4, .7 + i * .48, .45), i * 60, .5 + .05 * (i % 3), part=i)
    sofa(C, -2.2, 2.6, 2.3, 180, z=0); C.place('modern_arm_chair_01', (-3.5, .8, 0), 80); C.box('Tb', -2.75, -1.75, .7, 1.4, .30, .36, 'm4', .008, 3); C.box('TbB', -2.6, -1.9, .85, 1.25, 0, .30, 'wood', .006); C.place('wooden_bowl_01', (-2.4, 1.05, .36), 0, 1.1); C.place('jug_01', (-2.0, 1.1, .36), 0, height=.24)
    for x, y, z, s in ((.75, y1 + .3, .45, 1.3), (4.0, y1 + .3, .45, 1.3), (3.9, -.2, 0, 1.6)): C.place('potted_plant_01', (x, y, z), 50 * x, s)
    C.plant(3.8, 1.7, 0, 2.2, .26); [(C.box('Wl', x - .05, x + .05, y1 + .5, y1 + .6, 1.9, 2.25, 'brass', .004), C.spot((x, y1 + .48, 2.26), (0, -.1, 1), 16, 80), C.spot((x, y1 + .48, 1.88), (0, -.1, -1), 16, 80)) for x in (1.05, 3.75)]
    outside(C, (x0, .2, y0, y1 + .2)); view(C, (.4, y0 + .3, 1.85), (-.15, y1, .85), 20, -.35); return C

BRIGHT = {
 'patio': (patio, 'Patio', 'Garden patio with fire', ('Fireplace', 'Floor', 'Coffee table')), 'courtyard': (courtyard, 'Patio', 'Courtyard with steps', ('Floor', 'Wall', 'Steps', 'Planters and table')), 'garden_room': (garden_room, 'Patio', 'Glass garden room', ('Floor', 'Low wall', 'Sill and table')),
 'fire_lounge': (fire_lounge, 'Living hall', 'Fireplace lounge', ('Wall', 'Floor', 'Hearth and table')), 'sofa_wall': (sofa_wall, 'Living hall', 'Sofa wall with lamps', ('Wall', 'Floor', 'Side tables')), 'long_hall': (long_hall, 'Living hall', 'Bright hall, garden window', ('Left wall', 'TV wall', 'Floor', 'Console and table')),
 'bath_shower': (bath_shower, 'Bathroom', 'Gold glass shower', ('Counter', 'Wall', 'Floor')), 'bath_tub': (bath_tub, 'Bathroom', 'Free tub, round mirror', ('Counter', 'Wall', 'Floor', 'Half wall')), 'cafe': (cafe, 'Cafe', 'Cafe with long bench', ('Wall', 'Floor', 'Bar', 'Tables')),
}
