# things every indoor scene shares: metals, lamps, garden outside the window, the sky
import math
from villa import slab

def mats(C, stone, floor='Marble019'):
    slab(C, stone); C.pbr('floor', floor, 2.6, polish=.05); C.pbr('dark', 'Marble016', 2.4, polish=.05); C.pbr('wood', 'Wood049', 1.0, tint=(1, .86, .72), normal=.45); C.pbr('woodv', 'Wood049', 1.0, tint=(1, .86, .72), normal=.45, turn=90); C.pbr('lawnbed', 'leafy_grass', 2.0, val=.7, tint=(.50, .85, .32)); C.pbr('towel', 'terry_cloth', .4, sat=.3, val=1.25)
    C.plain('plaster', (.80, .785, .75), .85, bump=.3, bump_scale=90); C.plain('ceil', (.88, .87, .85), .85); C.plain('black', (.018, .017, .016), .3, .9); C.plain('brass', (.80, .56, .25), .18, 1); C.plain('ceramic', (.87, .86, .84), .06, coat=.6); C.plain('mirror', (.93, .93, .93), .0, 1)
    C.plain('led', (1, .66, .34), emit=16); C.plain('lamp', (1, .76, .48), emit=45); C.plain('opal', (1, .80, .56), emit=2.6); C.plain('lac', (.74, .72, .68), .28, coat=.3); C.plain('hob', (.008, .008, .01), .04); C.glass(); C.water(); C.sheer()

def garden(C, x0, y0, y1, H=3.3, world=True):
    C.box('WinHead', x0 - .3, x0 + .06, y0 - .3, y1 + .3, H - .12, H + .36, 'plaster', 0)          # closes the wall above the window
    C.box('Earth', -60, x0 - 1.6, -40, 40, -.3, -.08 if world else -.086, 'lawnbed', 0); C.slabs('Terr', 'xy', x0 - 1.6, x0 - .05, y0 - 2, y1 + 2, -.05, 'floor', 1.1, 1.2, match='random'); C.lawn([(x0 - 7, x0 - 1.65, y0 - 3, y1 + 4)]); C.lawn([(x0 - 34, x0 - 7, -22, 26), (x0 - 7, x0 - 1.65, -22, y0 - 3), (x0 - 7, x0 - 1.65, y1 + 4, 26)], step=.9, big=2.5)
    for i in range(26): C.place('shrub_02', (x0 - 7.2 - .5 * (i % 3), y0 - 5 + i * .7, 0), i * 50, .75 + .1 * (i % 3), part=i)
    C.place('island_tree_01', (x0 - 7, y1 + 1.5, 0), 30, height=8); C.place('tree_small_02', (x0 - 4.6, (y0 + y1) / 2 + .6, 0), 0, height=4.4); C.place('jacaranda_tree', (x0 - 19, 4, 0), 0, height=15); C.place('island_tree_02', (x0 - 12, y0 - 4, 0), 0, height=8)
    if not world: return
    C.horizon(0, 0)
    if C.dusk: C.sky('belfast_sunset_puresky', 200, .5); C.spot((x0 - 4, (y0 + y1) / 2, .05), (-.1, .1, 1), 180, 80)
    else: C.sky('kloofendal_48d_partly_cloudy_puresky', 60, .9); C.sun((.80, .25, -.55), 5)


DOOR = (.25, 2.29)          # the front door turns on this pivot (villa coordinates)

def lining(C, n, axis, d0, d1, a, b, z, h, mat='entdark'):
    """a doorway lined with dark marble, a slim brass edge on both faces. axis = the way you walk through"""
    B = lambda k, u0, u1, v0, v1, c0, c1, m, r=.002: C.box('Li%s%s' % (n, k), *((u0, u1, v0, v1) if axis == 'x' else (v0, v1, u0, u1)), z + c0, z + c1, m, r)
    for q, (u0, u1, m, t, r) in enumerate(((d0 + .004, d1 - .004, mat, .02, .001), (d0 - .008, d0 + .006, 'brass', .024, .002), (d1 - .006, d1 + .008, 'brass', .024, .002))):
        B('a%d' % q, u0, u1, a, a + t, 0, h, m, r); B('b%d' % q, u0, u1, b - t, b, 0, h, m, r); B('c%d' % q, u0, u1, a, b, h - t, h, m, r)
    B('t', d0 - .008, d1 + .008, a + .02, b - .02, -.03, .001, mat, 0)


def entrance(C, dx=0, dy=0, dz=0):
    """the front door and the marble passage behind it. The villa and the inside of the house both use it, in exactly the same way,
    so the walk can go from one to the other without a visible cut. Villa coordinates, moved by dx dy dz. Returns the parts of the door leaf"""
    import random
    from villa import down
    C.pbr('entstone', 'Onyx003', 2.4, polish=.045); C.pbr('entdark', 'Marble016', 2.4, polish=.05); C.pbr('entfloor', 'Marble019', 2.6, polish=.05)      # its own stones, so both scenes show the same passage
    keep, C.rnd = C.rnd, random.Random(5); z, H = .45 + dz, 3.18; X = lambda v: v + dx; Y = lambda v: v + dy
    B = lambda n, a, b, c, d, e, f, m, r=.004: C.box(n, X(a), X(b), Y(c), Y(d), z + e, z + f, m, r)
    # jambs and the wood wall round the opening
    B('JaL', -.4, -.11, 2.42, 2.6, 0, 3.3, 'woodv', 0); B('JaR', 2.01, 2.4, 2.42, 2.6, 0, 3.3, 'woodv', 0); B('JaT', -.11, 2.01, 2.42, 2.6, 2.95, 3.3, 'woodv', 0)
    B('FrL', -.11, -.05, 2.31, 2.61, 0, 2.95, 'black'); B('FrR', 1.95, 2.01, 2.31, 2.61, 0, 2.95, 'black'); B('FrT', -.11, 2.01, 2.31, 2.61, 2.89, 2.95, 'black')
    leaf = []; w = .2
    for i in range(10): leaf.append(B('Leaf%d' % i, -.045 + i * w * .995 + .003, -.045 + (i + 1) * w * .995 - .003, 2.27, 2.315, .012, 2.88, 'woodv')); leaf.append(B('LeafB%d' % i, -.045 + i * w * .995 + .003, -.045 + (i + 1) * w * .995 - .003, 2.33, 2.37, .012, 2.88, 'woodv'))
    leaf.append(B('LeafC', -.045, 1.945, 2.314, 2.331, .012, 2.88, 'black', 0))
    for q in (2.2, 2.44):
        leaf.append(C.cyl('Handle', (X(1.73), Y(q), z + 1.4), .017, 1.9, 'brass')); leaf += [C.cyl('HandleP%d' % k, (X(1.73), Y((q + 2.32) / 2), z + 1.4 + k * .8), .01, .12, 'brass', 24, 'y') for k in (-1, 1)]
    # the passage: polished floor, a stone wall at the end with a lit console, dark marble with wood strips on the right
    C.slabs('EnF', 'xy', X(-.4), X(2.4), Y(2.4), Y(7.8), z - .045, 'entfloor', 1.4, 1.35, thick=.045, gap=.0015, match='random')
    C.box('EnEndB', X(-.4), X(2.4), Y(7.83), Y(7.98), z, z + 3.3, 'plaster', 0); C.slabs('EnEnd', 'xz', X(-.4), X(2.4), z, z + H, Y(7.83), 'entstone', 1.4, 3.2, face=-1, thick=.03, gap=.0012)
    C.box('EnRb', X(2.4), X(2.55), Y(2.6), Y(7.9), z, z + 3.3, 'plaster', 0); C.slabs('EnR', 'yz', Y(2.6), Y(7.8), z, z + H, X(2.4), 'entdark', 1.3, 3.2, face=-1, thick=.02, gap=.0015)
    for k in range(12): C.box('EnFin%d' % k, X(2.33), X(2.38), Y(3.0 + k * .13), Y(3.045 + k * .13), z, z + H, 'woodv', .004)
    C.box('EnC', X(-.4), X(2.4), Y(2.6), Y(7.8), z + H, z + H + .1, 'ceil', 0); C.box('EnLed', X(-.36), X(2.36), Y(7.72), Y(7.74), z + H - .02, z + H - .005, 'led', 0); C.box('EnLed2', X(2.31), X(2.33), Y(4.65), Y(7.7), z + .02, z + .032, 'led', 0)
    C.box('EnCon', X(.45), X(2.05), Y(7.42), Y(7.79), z + .74, z + .80, 'entdark', .004); C.box('EnConL', X(.5), X(2.0), Y(7.74), Y(7.76), z + .715, z + .735, 'led', 0)
    C.place('brass_vase_01', (X(1.7), Y(7.6), z + .80), 0, height=.42); C.place('ceramic_vase_02', (X(.8), Y(7.6), z + .80), 0)
    for q in (3.4, 5.0, 6.6): down(C, X(1.0), Y(q), z + H, 55)
    lining(C, 'E', 'x', X(-.65), X(-.4), Y(6.2), Y(7.5), z, 2.6)
    C.rnd = keep; return leaf


def turn(C, parts, px, py, deg):
    """swings a door: every part of the leaf turns round the pivot"""
    from mathutils import Matrix
    M = Matrix.Translation((px, py, 0)) @ Matrix.Rotation(math.radians(deg), 4, 'Z') @ Matrix.Translation((-px, -py, 0))
    for o in parts:
        if '_b' not in C.__dict__: C._b = {}
        o.matrix_world = M @ C._b.setdefault(o.name, o.matrix_basis.copy())
