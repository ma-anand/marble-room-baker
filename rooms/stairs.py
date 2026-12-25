# Staircase & lobby: double-height entrance lobby with an L-shaped stair (right wall, then back wall)
# up to a gallery landing. Sizes: S 5.0 x 4.4, M 6.0 x 5.0, L 7.0 x 6.0 (metres), 6.1 m high.
import math
from d8lib import Room

SIZES = {'S': (5.0, 4.4), 'M': (6.0, 5.0), 'L': (7.0, 6.0)}
TREAD = 0.28


def build(a):
    W, D = SIZES[a['size']]; H = 6.1
    R = Room('stairs', a['size'], W, D, H, a, 'Staircase & lobby')
    X, Y = W / 2, D / 2
    sw = {'S': 1.0, 'M': 1.1, 'L': 1.2}[a['size']]
    zm = 3.05; n = 18; rise = zm / n
    xm = X - sw - 8 * TREAD                 # where the gallery starts (top of flight 2)
    md = sw                                 # gallery depth
    wu1 = min(0.6 + 2.2, D - md - 0.35)
    R.shell({'l': [dict(kind='window', u0=0.6, u1=wu1, z0=0.6, z1=5.3, transom=2.95, panes=2)],
             'f': [dict(kind='door', u0=W / 2 - 0.6, u1=W / 2 + 0.6, z0=0, z1=2.45, mat='walnut')],
             'b': [dict(kind='hole', u0=0.45, u1=1.4, z0=zm, z1=zm + 2.2, depth=0.2)]})
    R.ceiling(band=0.5, band_z=H - 0.3, spots=[(-X + 0.9, -Y + 0.9, (0, 0), 140, 40), (X - 0.9, -Y + 0.9, (0, 0), 140, 40),
                                               (-X + 0.9, Y - 0.8, (0, 0), 120, 40), (X - sw / 2, 0.0, (0, 0), 140, 36)])
    R.stone('tread', 'Steps & landing', 'floor')
    R.stone('riser', 'Step risers', 'wall')
    treads, risers = [], []
    def step(name, x0, x1, y0, y1, top, nose, riser_side, base=0.0):
        """tread slab (stone) over a painted mass, plus a riser quad on its front face"""
        R.box(name + '_mass', x0, x1, y0, y1, base, top - 0.03, 'paint', 0, faces=lambda nn: nn.z > -0.5)
        nx0, nx1, ny0, ny1 = x0, x1, y0, y1
        if riser_side == '-y': ny0 -= nose
        else: nx1 += nose
        treads.append(R.box(name + '_tread', nx0, nx1, ny0, ny1, top - 0.03, top, 's_tread', 0.003))
        zb = top - rise
        if riser_side == '-y':
            risers.append(R.quad(name + '_riser', [(x0, y0 - 0.002, zb), (x1, y0 - 0.002, zb), (x1, y0 - 0.002, top - 0.03), (x0, y0 - 0.002, top - 0.03)], 's_riser'))
        else:
            risers.append(R.quad(name + '_riser', [(x1 + 0.002, y0, zb), (x1 + 0.002, y1, zb), (x1 + 0.002, y1, top - 0.03), (x1 + 0.002, y0, top - 0.03)], 's_riser'))
    # flight 1 along the right wall, going towards the back
    for i in range(1, 9):
        y0 = Y - sw - (9 - i) * TREAD
        step('S1_%d' % i, X - sw, X, y0, y0 + TREAD, i * rise, 0.02, '-y')
    step('Landing', X - sw, X, Y - sw, Y, 9 * rise, 0.02, '-y')
    # flight 2 along the back wall, going left
    for j in range(1, 9):
        x1 = X - sw - (j - 1) * TREAD
        step('S2_%d' % j, x1 - TREAD, x1, Y - sw, Y, (9 + j) * rise, 0.02, '+x')
    # gallery slab across the back wall
    R.box('Gallery_slab', -X, xm, Y - md, Y, zm - 0.22, zm - 0.03, 'ceiling', 0.0)
    gt = R.box('Gallery_top', -X, xm + 0.02, Y - md - 0.02, Y, zm - 0.03, zm, 's_tread', 0.003)
    treads.append(gt)
    risers.append(R.quad('Gallery_riser', [(xm + 0.002, Y - md, zm - rise), (xm + 0.002, Y, zm - rise), (xm + 0.002, Y, zm - 0.03), (xm + 0.002, Y - md, zm - 0.03)], 's_riser'))
    R.register(treads[0], 'tread', 'Steps & landing', 'floor', (X - sw / 2, Y - sw - 4.5 * TREAD, 5 * rise + 0.002), 'floor', size=[sw, TREAD])
    for t in treads[1:]: R.add_to_surface(t, 'tread')
    R.register(risers[0], 'riser', 'Step risers', 'wall', (X - sw / 2, Y - sw - 5 * TREAD - 0.003, 3.5 * rise), 'box', size=[sw, rise])
    for t in risers[1:]: R.add_to_surface(t, 'riser')
    # glass balustrades with a steel handrail
    ang = math.atan2(rise, TREAD)
    y_a, y_b = Y - sw - 8 * TREAD, Y - sw
    xg = X - sw + 0.03
    R.quad('Glass1', [(xg, y_a, rise), (xg, y_b, 9 * rise), (xg, y_b, 9 * rise + 0.95), (xg, y_a, rise + 0.95)], 'glass', group='none')
    L1 = math.hypot(y_b - y_a, 8 * rise)
    yc, zc = (y_a + y_b) / 2, 5 * rise + 0.97
    R.box('Rail1', xg - 0.02, xg + 0.02, yc - L1 / 2, yc + L1 / 2, zc - 0.02, zc + 0.02, 'steel', 0.006, rot=(ang, 0, 0))
    yg = Y - sw + 0.03
    R.quad('Glass2', [(X - sw, yg, 9 * rise), (xm, yg, 17 * rise), (xm, yg, 17 * rise + 0.95), (X - sw, yg, 9 * rise + 0.95)], 'glass', group='none')
    L2 = math.hypot(8 * TREAD, 8 * rise)
    xc, zc2 = (X - sw + xm) / 2, 13 * rise + 0.97
    R.box('Rail2', xc - L2 / 2, xc + L2 / 2, yg - 0.02, yg + 0.02, zc2 - 0.02, zc2 + 0.02, 'steel', 0.006, rot=(0, ang, 0))
    yg3 = Y - md + 0.03
    R.quad('Glass3', [(xm, yg3, zm), (-X, yg3, zm), (-X, yg3, zm + 1.0), (xm, yg3, zm + 1.0)], 'glass', group='none')
    R.box('Rail3', -X, xm, yg3 - 0.025, yg3 + 0.025, zm + 1.0, zm + 1.04, 'steel', 0.006)
    for k in range(4):
        R.box('Post%d' % k, xg - 0.02, xg + 0.02, y_a + k * (y_b - y_a) / 3 - 0.02, y_a + k * (y_b - y_a) / 3 + 0.02,
              rise + k * 8 * rise / 3, rise + k * 8 * rise / 3 + 0.08, 'steel', 0.004)
    # cluster pendant hanging in the double-height void
    px, py = (-X + xm) / 2 + 0.3, -0.2
    for k, (dx, dy, dz) in enumerate(((0, 0, 0), (0.28, 0.1, 0.35), (-0.22, 0.24, 0.55), (0.05, -0.3, 0.8), (-0.3, -0.18, 0.25))):
        zb = 3.8 + dz
        R.cyl('PRod%d' % k, px + dx, py + dy, zb + 0.12, H, 0.003, 'metal', 6)
        R.ball('Globe%d' % k, px + dx, py + dy, zb, 0.12, 'emit_lamp', group='none')
        R.lamp('L_globe%d' % k, 'POINT', (px + dx, py + dy, zb), 30, (1.0, 0.75, 0.48), size=0.1)
    R.cyl('Canopy', px, py, H - 0.03, H, 0.25, 'metal', 32)
    # under the gallery: console with stone top, round mirror, vases, plant
    cx0, cx1 = -X + 0.35, min(xm - 0.3, -X + 2.1)
    if cx1 - cx0 > 0.7:
        R.box('ConsoleBody', cx0, cx1, Y - 0.42, Y - 0.02, 0.15, 0.80, 'walnut', 0.006, faces=lambda nn: nn.y < 0.5)
        R.stone('console', 'Console top', 'slab')
        ct = R.box('ConsoleTop', cx0 - 0.02, cx1 + 0.02, Y - 0.44, Y - 0.02, 0.80, 0.83, 's_console', 0.003, faces=lambda nn: nn.y < 0.5)
        R.register(ct, 'console', 'Console top', 'slab', ((cx0 + cx1) / 2 + 0.2, Y - 0.22, 0.832), 'floor', size=[cx1 - cx0 + 0.04, 0.42])
        mc = (cx0 + cx1) / 2
        R.disc('MirrorRim', (mc, Y - 0.012, 1.62), (0, -1, 0), 0.44, 'metal', 0.012)
        R.disc('Mirror', (mc, Y - 0.026, 1.62), (0, -1, 0), 0.42, 'mirror', 0.004, group='none')
        R.place('ceramic_vase_03.glb', (cx0 + 0.25, Y - 0.25, 0.83), 0)
        R.place('ceramic_vase_02.glb', (cx1 - 0.3, Y - 0.22, 0.83), 0, 0.9)
    R.place('potted_plant_02.glb', (-X + 0.5, -Y + 0.55, 0.0), 30, 1.35, lm=False)
    R.place('side_table_tall_01.glb', (X - sw - 0.45, -Y + 0.55, 0.0), 0)
    R.place('ceramic_vase_04.glb', (X - sw - 0.45, -Y + 0.55, 0.761), 0, 0.8)
    R.place('mid_century_lounge_chair.glb', (-X + 0.95, -0.35, 0.0), 60)
    R.box('Rug', -0.9, 0.9, -Y + 0.4, -Y + 1.6, 0, 0.012, 'rug', 0.004, faces=lambda nn: nn.z > -0.5)
    # ---- three pictures stepping up the stair wall, small step lights in the wall
    for k, i in enumerate((2, 5, 8)):
        yc = Y - sw - (9 - i) * TREAD + TREAD / 2; z0 = i * rise + 1.2
        R.box('StairPicF%d' % k, X - 0.03, X, yc - 0.28, yc + 0.28, z0, z0 + 0.72, 'metal', 0.002, faces=lambda nn: nn.x < 0.5)
        R.box('StairPic%d' % k, X - 0.032, X - 0.03, yc - 0.245, yc + 0.245, z0 + 0.035, z0 + 0.685, 'art2' if k % 2 else 'art', 0, faces=lambda nn: nn.x < -0.5)
    for i in range(1, 9, 2):
        yc = Y - sw - (9 - i) * TREAD + TREAD / 2; z = i * rise + 0.22
        R.box('StepLight%d' % i, X - 0.006, X, yc - 0.06, yc + 0.06, z, z + 0.035, 'emit_led', group='none')
        R.lamp('L_step%d' % i, 'POINT', (X - 0.07, yc, z + 0.01), 3, (1.0, 0.75, 0.48), size=0.02)
    # ---- by the door: shoe cabinet with a key bowl and a picture over it
    s0, s1 = -X + 1.0, -0.8
    if s1 - s0 > 0.6:
        R.box('ShoeCab', s0, s1, -Y, -Y + 0.36, 0.12, 0.92, 'white_lam', 0.004)
        R.box('ShoePlinth', s0 + 0.03, s1 - 0.03, -Y, -Y + 0.32, 0.0, 0.12, 'black')
        R.box('ShoeTop', s0 - 0.01, s1 + 0.01, -Y, -Y + 0.38, 0.92, 0.95, 'walnut', 0.003)
        sm = (s0 + s1) / 2
        R.box('ShoeGroove', sm - 0.002, sm + 0.002, -Y + 0.36, -Y + 0.366, 0.14, 0.9, 'black')
        for sx in (-1, 1): R.box('ShoeKnob%d' % sx, sm + sx * 0.05 - 0.008, sm + sx * 0.05 + 0.008, -Y + 0.36, -Y + 0.38, 0.6, 0.75, 'brass', 0.003)
        R.cyl('KeyBowl', s0 + 0.2, -Y + 0.2, 0.95, 0.99, 0.09, 'brass', 32, r2=0.06)
        R.place('ceramic_vase_01.glb', (s1 - 0.18, -Y + 0.2, 0.95), 0, 0.8)
        R.box('DoorPicF', sm - 0.4, sm + 0.4, -Y, -Y + 0.03, 1.35, 1.95, 'metal', 0.002, faces=lambda nn: nn.y > -0.5)
        R.box('DoorPic', sm - 0.365, sm + 0.365, -Y + 0.03, -Y + 0.032, 1.385, 1.915, 'art', 0, faces=lambda nn: nn.y > 0.5)
    R.sky('l')
    R.view('overview', 'Overview', (-X + 0.45, -Y + 0.4, 1.65), (X * 0.5, Y * 0.3, 1.75))
    R.view('stairs', 'Staircase', (-X * 0.3, -Y * 0.25, 1.5), (X - sw / 2, Y * 0.2, 1.4))
    R.view('gallery', 'From the gallery', (-X + 0.5, Y - md / 2, zm + 1.6), (X * 0.4, -Y * 0.6, 1.0))
    R.view('window', 'Tall window', (X * 0.25, -Y * 0.35, 1.6), (-X, 0.1, 2.4))
    R.view('floor', 'Floor close-up', (X * 0.2, -Y * 0.65, 1.1), (-X * 0.25, Y * 0.3, 0.0))
    R.finish(a['mode'], a['samples'], a['arch_res'], a['furn_res'])
