# Living room. Sizes: S 4.8 x 4.2, M 6.0 x 5.0, L 7.4 x 6.0 (metres), slab 3.05 m
import math
import random
from d8lib import Room

SIZES = {'S': (4.8, 4.2), 'M': (6.0, 5.0), 'L': (7.4, 6.0)}


def build(a):
    W, D = SIZES[a['size']]; H = 3.05
    R = Room('living', a['size'], W, D, H, a, 'Living room')
    X, Y = W / 2, D / 2
    win_w = min(2.8, D - 1.6)
    wu0 = D / 2 - win_w / 2
    door_u = W - 1.5          # door on the wall behind you, near the right
    R.shell({'l': [dict(kind='window', u0=wu0, u1=wu0 + win_w, z0=0.45, z1=2.6)],
             'f': [dict(kind='door', u0=door_u - 0.9, u1=door_u, z0=0, z1=2.3)]})
    R.ceiling(band=0.6, band_z=2.8,
              spots=[(-1.2 * W / 6, Y - 0.28, (0, .28)), (-0.4 * W / 6, Y - 0.28, (0, .28)), (0.4 * W / 6, Y - 0.28, (0, .28)), (1.2 * W / 6, Y - 0.28, (0, .28)),
                     (-0.9, -Y + 0.3), (0.9, -Y + 0.3), (X - 0.28, -0.4, (.28, 0)), (X - 0.28, 1.0, (.28, 0))])
    bz = R.band_z
    # feature wall (stone panel) with dark trims
    FX = min(1.6, W * 0.27)
    R.stone('feature', 'Feature wall', 'wall')
    fw = R.box('FeatureWall', -FX, FX, Y - 0.03, Y, 0.0, bz, 's_feature', 0.0, faces=lambda n: n.y < -0.5 or abs(n.x) > 0.5)
    R.register(fw, 'feature', 'Feature wall', 'wall', (-FX * 0.7, Y - 0.031, 2.1), 'box', size=[2 * FX, bz])
    fw['uvdone'] = 0
    R.box('Trim_l', -FX - 0.014, -FX, Y - 0.035, Y, 0.0, bz, 'metal')
    R.box('Trim_r', FX, FX + 0.014, Y - 0.035, Y, 0.0, bz, 'metal')
    # console + TV
    CW = min(1.3, FX - 0.25)
    R.box('ConsoleBody', -CW, CW, Y - 0.42, Y - 0.03, 0.24, 0.52, 'walnut', .006, faces=lambda n: n.y < 0.5)
    R.stone('console', 'Console top', 'slab')
    ct = R.box('ConsoleTop', -CW - .02, CW + .02, Y - 0.44, Y - 0.03, 0.52, 0.55, 's_console', .003, faces=lambda n: n.y < 0.5)
    R.register(ct, 'console', 'Console top', 'slab', (CW * 0.3, Y - 0.23, 0.552), 'floor', size=[2 * CW + .04, 0.41])
    R.box('ConsoleLED', -CW + .05, CW - .05, Y - 0.30, Y - 0.27, 0.235, 0.24, 'emit_led', group='none')
    for i in range(3):
        x = -CW + (i + 1) * 2 * CW / 4
        R.box('Groove_%d' % i, x - .002, x + .002, Y - 0.425, Y - 0.41, 0.25, 0.51, 'metal')
    R.tv_wall('TV', 0.0, Y - 0.03, 1, 1.46, 0.98, 1.80)          # LED strip behind: a warm glow on the stone
    # sofa facing the TV
    sw = 2.4 if W >= 5.5 else 2.0
    SX0, SX1 = -sw / 2, sw / 2
    SY0 = -Y + max(0.7, D * 0.15); SY1 = SY0 + 0.9
    R.box('Sofa_base', SX0, SX1, SY0, SY1, 0.08, 0.32, 'fabric', .03, 3)
    R.box('Sofa_back', SX0, SX1, SY0, SY0 + 0.2, 0.32, 0.80, 'fabric', .05, 4)
    for nm, a0 in (('L', SX0), ('R', SX1 - 0.18)):   # flat-bottom arms (no dark bevel under them)
        R.box('Sofa_arm' + nm, a0, a0 + 0.18, SY0, SY1, 0.08, 0.62, 'fabric', .04, 3)
    cw = (SX1 - SX0 - 0.36) / 3
    for i in range(3):
        x0 = SX0 + 0.18 + i * cw + .004
        R.box('Sofa_seat%d' % i, x0, x0 + cw - .008, SY0 + 0.2, SY1 + 0.02, 0.32, 0.47, 'fabric', .06, 5)
        R.box('Sofa_cush%d' % i, x0 + .01, x0 + cw - .018, SY0 + 0.2, SY0 + 0.42, 0.47, 0.88, 'fabric', .07, 5,
              rot=(math.radians(-9), 0, 0), pivot=(x0 + cw / 2, SY0 + 0.31, 0.47))
    for i, (x, m, rz) in enumerate(((SX0 + .42, 'pillow', 12), (SX1 - .42, 'pillow2', -10))):
        R.box('Pillow%d' % i, x - .22, x + .22, SY0 + .42, SY0 + .56, 0.50, 0.92, m, .09, 6,
              rot=(math.radians(-14), 0, math.radians(rz)), pivot=(x, SY0 + .49, 0.5))
    for i, (lx, ly) in enumerate(((SX0 + .08, SY0 + .08), (SX1 - .08, SY0 + .08), (SX0 + .08, SY1 - .08), (SX1 - .08, SY1 - .08))):
        R.box('SofaLeg%d' % i, lx - .025, lx + .025, ly - .025, ly + .025, 0.0, 0.08, 'metal', .004)
    rug_y0, rug_y1 = SY1 - 0.45, min(Y - 0.75, SY1 + 1.9)
    R.box('Rug', -sw / 2 - 0.25, sw / 2 + 0.25, rug_y0, rug_y1, 0.0, 0.012, 'rug', .004, faces=lambda n: n.z > -0.5)
    tcy = (SY1 + Y - 0.44) / 2
    # curtains + rod
    R.curtain('l', wu0 - 0.45, wu0 + 0.2); R.curtain('l', wu0 + win_w - 0.2, wu0 + win_w + 0.45)
    R.rod('l', 0.3, D - 0.3, bz - 0.015, 0.1)
    # art on the right wall
    au = D / 2 - 0.75
    a0, a1 = R.at('r', au, 1.05), R.at('r', au + 1.5, 2.05, 0.045)
    R.box('ArtFrame', min(a0.x, a1.x), max(a0.x, a1.x), min(a0.y, a1.y), max(a0.y, a1.y), 1.05, 2.05, 'metal', .002, faces=lambda n: n.x < 0.5)
    c0, c1 = R.at('r', au + .035, 1.085, 0.045), R.at('r', au + 1.465, 2.015, 0.05)
    R.box('ArtCanvas', min(c0.x, c1.x), max(c0.x, c1.x), min(c0.y, c1.y), max(c0.y, c1.y), 1.085, 2.015, 'art', 0, faces=lambda n: n.x < -0.5)
    # furniture
    ts = 0.82
    R.place('coffee_table_round_01.glb', (0.0, tcy, 0.0), 0, ts)
    R.place('modern_arm_chair_01.glb', (-X + 1.05, tcy + 0.2, 0.0), 70)
    R.place('mid_century_lounge_chair.glb', (X - 0.9, tcy + 0.7, 0.0), -110)
    R.place('side_table_tall_01.glb', (SX0 - 0.28, SY0 + 0.45, 0.0), 0)
    R.place('ceramic_vase_02.glb', (SX0 - 0.28, SY0 + 0.45, 0.761), 0)
    R.place('ceramic_vase_03.glb', (-CW + 0.3, Y - 0.24, 0.55), 0)
    R.place('ceramic_vase_01.glb', (-CW + 0.56, Y - 0.22, 0.55), 0, 0.8)
    R.place('wicker_basket_01.glb', (0.18, tcy + 0.08, 0.491 * ts), 25)
    R.place('ceramic_vase_04.glb', (-0.2, tcy - 0.12, 0.491 * ts), 0, 0.8)
    R.place('potted_plant_02.glb', (X - 0.55, Y - 0.45, 0.0), 200, 1.25, lm=False)
    R.place('potted_plant_04.glb', (CW - 0.3, Y - 0.24, 0.55), 0, 1.3, lm=False)
    # ---- the wall behind you: bookshelf, three pictures over the sofa, a floor lamp
    rnd = random.Random(7)
    bx1 = X - 0.12; bx0 = bx1 - 0.95; by0, by1 = -Y, -Y + 0.34; bh = 2.1
    sh = [(bx0, bx0 + 0.025, by0, by1, 0, bh, 'walnut'), (bx1 - 0.025, bx1, by0, by1, 0, bh, 'walnut'),
          (bx0, bx1, by0, by1, bh - 0.03, bh, 'walnut'), (bx0 + 0.025, bx1 - 0.025, by0 + 0.02, by1, 0, 0.08, 'black'),
          (bx0 + 0.025, bx1 - 0.025, by0, by0 + 0.012, 0.08, bh - 0.03, 'oak')]
    levels = [0.08, 0.5, 0.92, 1.34, 1.72]
    for z in levels[1:]: sh.append((bx0 + 0.025, bx1 - 0.025, by0 + 0.012, by1, z - 0.025, z, 'walnut'))
    R.boxes('Bookshelf', sh)
    books = []
    for li, z in enumerate(levels[:-1]):
        if li == 2: continue                                   # one shelf for vases
        x = bx0 + 0.05; stop = bx1 - 0.05 - (0.3 if li % 2 else 0.0)
        if li % 2 == 0: x += 0.28
        while x < stop - 0.03:
            t = rnd.uniform(0.022, 0.045); h = rnd.uniform(0.2, 0.3) if li else rnd.uniform(0.26, 0.34)
            books.append((x, x + t, by0 + 0.04, by0 + 0.04 + rnd.uniform(0.18, 0.24), z + 0.001, z + h, 'book%d' % rnd.randrange(5)))
            x += t + 0.003
    R.boxes('Books', books)
    R.place('ceramic_vase_02.glb', (bx0 + 0.25, by0 + 0.17, levels[2]), 0, 0.8)
    R.place('ceramic_vase_04.glb', (bx1 - 0.3, by0 + 0.17, levels[2]), 0, 0.9)
    R.place('ceramic_vase_03.glb', (bx0 + 0.16, by0 + 0.17, levels[0]), 0, 0.9)
    R.place('ceramic_vase_01.glb', (bx1 - 0.18, by0 + 0.17, levels[1]), 0, 0.7)
    R.place('potted_plant_04.glb', (bx1 - 0.25, by0 + 0.17, levels[3]), 0, 1.0, lm=False)
    lo, hi = -X + 2.4 + 0.15, bx0 - 0.18                       # between the door and the bookshelf
    pg = 0.08; n = 3 if (hi - lo - 2 * pg) / 3 >= 0.4 else 2
    pw = min(0.52, (hi - lo - (n - 1) * pg) / n); px0 = (lo + hi) / 2 - (n * pw + (n - 1) * pg) / 2
    for i in range(n):
        x0 = px0 + i * (pw + pg)
        R.box('PicFrame%d' % i, x0, x0 + pw, -Y, -Y + 0.03, 1.3, 2.02, 'metal', .002, faces=lambda n: n.y > -0.5)
        R.box('Pic%d' % i, x0 + 0.04, x0 + pw - 0.04, -Y + 0.03, -Y + 0.032, 1.34, 1.98, 'art2', 0, faces=lambda n: n.y > 0.5)
    lx, ly = -X + 0.4, -Y + 0.34                               # floor lamp, lit in the evening
    R.cyl('FLampFoot', lx, ly, 0.0, 0.025, 0.16, 'metal', 32)
    R.cyl('FLampPole', lx, ly, 0.025, 1.42, 0.012, 'brass', 12)
    R.cyl('FLampShade', lx, ly, 1.36, 1.62, 0.21, 'emit_lamp', 40, r2=0.16, group='none')
    R.lamp('L_flamp', 'POINT', (lx, ly, 1.5), 30, (1.0, 0.72, 0.45), size=0.1)
    R.sky('l')
    # camera views (blender coords)
    R.view('overview', 'Overview', (X - 0.65, -Y + 0.25, 1.45), (-X * 0.3, Y * 0.56, 1.05))
    R.view('wall', 'Feature wall', (0.0, -Y + 0.45, 1.42), (0.0, Y, 1.3))
    R.view('window', 'By the window', (X * 0.52, Y * 0.7, 1.35), (-X, -Y * 0.36, 0.95))
    R.view('floor', 'Floor close-up', (X * 0.65, -Y * 0.46, 0.95), (-X * 0.33, Y * 0.6, 0.0))
    R.view('console', 'Console', (0.85, Y - 1.75, 1.05), (0.0, Y - 0.1, 0.62))
    R.view('back', 'Wall behind you', (0.6, Y - 1.0, 1.5), (-0.3, -Y, 1.25))
    R.view('tv', 'TV close-up', (0.55, Y - 1.45, 1.35), (0.0, Y, 1.35))
    R.finish(a['mode'], a['samples'], a['arch_res'], a['furn_res'])
