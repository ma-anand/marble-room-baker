# Bedroom. Sizes: S 3.8 x 3.6, M 4.8 x 4.3, L 5.8 x 5.0 (metres), slab 3.05 m
import math
from d8lib import Room

SIZES = {'S': (3.8, 3.6), 'M': (4.8, 4.3), 'L': (5.8, 5.0)}


def build(a):
    W, D = SIZES[a['size']]; H = 3.05
    R = Room('bedroom', a['size'], W, D, H, a, 'Bedroom')
    X, Y = W / 2, D / 2
    ww = min(2.2, D - 1.4); wu0 = D * 0.45 - ww / 2
    R.shell({'l': [dict(kind='window', u0=wu0, u1=wu0 + ww, z0=0.5, z1=2.55)],
             'f': [dict(kind='door', u0=0.35, u1=1.25, z0=0, z1=2.3)]})
    hw = min(3.2, W - 1.0)
    R.ceiling(band=0.55, band_z=2.8, spots=[(-hw * 0.32, Y - 0.3, (0, .3), 45), (hw * 0.32, Y - 0.3, (0, .3), 45),
                                            (X - 0.95, -0.2, (0.2, 0)), (-0.6, -Y + 0.32)])
    bz = R.band_z
    # headboard feature wall (stone/tile panel) behind the bed
    R.stone('headboard', 'Headboard wall', 'wall')
    hb = R.box('HeadWall', -hw / 2, hw / 2, Y - 0.03, Y, 0.0, bz, 's_headboard', 0.0, faces=lambda n: n.y < -0.5 or abs(n.x) > 0.5)
    R.register(hb, 'headboard', 'Headboard wall', 'wall', (-hw * 0.38, Y - 0.031, 2.15), 'box', size=[hw, bz])
    R.box('HTrim_l', -hw / 2 - 0.012, -hw / 2, Y - 0.034, Y, 0, bz, 'metal'); R.box('HTrim_r', hw / 2, hw / 2 + 0.012, Y - 0.034, Y, 0, bz, 'metal')
    R.box('HeadLED', -hw / 2 + 0.05, hw / 2 - 0.05, Y - 0.06, Y - 0.04, 1.26, 1.265, 'emit_led', group='none')
    # bed
    bw = 1.95 if W >= 4.5 else 1.6; bl = 2.1
    by1 = Y - 0.03; by0 = by1 - bl
    R.box('BedBase', -bw / 2, bw / 2, by0, by1 - 0.08, 0.06, 0.32, 'walnut', 0.01, 2)
    R.box('BedPlinth', -bw / 2 + 0.08, bw / 2 - 0.08, by0 + 0.08, by1 - 0.16, 0.0, 0.06, 'black')
    R.box('Headboard', -bw / 2 - 0.05, bw / 2 + 0.05, by1 - 0.1, by1 - 0.02, 0.06, 1.15, 'fabric', 0.03, 3)
    R.box('Mattress', -bw / 2 + 0.02, bw / 2 - 0.02, by0 + 0.02, by1 - 0.12, 0.32, 0.56, 'fabric_white', 0.05, 4)
    R.box('Duvet', -bw / 2 - 0.01, bw / 2 + 0.01, by0 - 0.01, by0 + bl * 0.62, 0.50, 0.60, 'fabric_white', 0.045, 4)
    R.box('Throw', -bw / 2 - 0.02, bw / 2 + 0.02, by0 + 0.12, by0 + 0.55, 0.59, 0.625, 'pillow', 0.02, 3)
    n = 2 if bw < 1.8 else 3
    for i in range(n):
        x = -bw / 2 + (i + 0.5) * bw / n
        R.box('Pillow%d' % i, x - bw / n / 2 + 0.03, x + bw / n / 2 - 0.03, by1 - 0.45, by1 - 0.2, 0.56, 0.78, 'fabric_white', 0.08, 5,
              rot=(math.radians(-18), 0, 0), pivot=(x, by1 - 0.32, 0.56))
    R.box('Cushion', -0.25, 0.25, by1 - 0.55, by1 - 0.42, 0.58, 0.86, 'pillow2', 0.07, 5, rot=(math.radians(-12), 0, 0), pivot=(0, by1 - 0.5, 0.58))
    # bedside tables + lamps (lit in the evening)
    for sd in (-1, 1):
        cx = sd * (bw / 2 + 0.33)
        R.box('Night%d' % sd, cx - 0.24, cx + 0.24, Y - 0.45, Y - 0.04, 0.0, 0.52, 'walnut', 0.008, 2)
        R.box('NightDr%d' % sd, cx - 0.22, cx + 0.22, Y - 0.452, Y - 0.44, 0.30, 0.303, 'metal')
        R.cyl('LampBase%d' % sd, cx, Y - 0.25, 0.52, 0.86, 0.025, 'steel', 16)
        R.cyl('LampFoot%d' % sd, cx, Y - 0.25, 0.52, 0.54, 0.08, 'steel', 24)
        R.cyl('LampShade%d' % sd, cx, Y - 0.25, 0.78, 1.0, 0.16, 'emit_lamp', 32, r2=0.12, group='none')
        R.lamp('L_lamp%d' % sd, 'POINT', (cx, Y - 0.25, 0.9), 22, (1.0, 0.72, 0.45), size=0.08)
    # wardrobe on the right wall
    wl = min(2.6, D - 1.4); wu = 0.25
    a0, a1 = R.at('r', wu, 0), R.at('r', wu + wl, 2.45, 0.6)
    R.box('Wardrobe', min(a0.x, a1.x), max(a0.x, a1.x), min(a0.y, a1.y), max(a0.y, a1.y), 0.0, 2.45, 'white_lam', 0.004)
    nd = max(2, round(wl / 0.6))
    for i in range(1, nd):
        p = R.at('r', wu + wl * i / nd, 0, 0.601)
        R.box('WGroove%d' % i, p.x - 0.004, p.x + 0.002, p.y - 0.003, p.y + 0.003, 0.08, 2.4, 'black')
    for i in range(nd):
        p = R.at('r', wu + wl * (i + 0.5) / nd + (0.22 if i % 2 == 0 else -0.22) * wl / nd, 0, 0.61)
        R.box('WHandle%d' % i, p.x - 0.012, p.x + 0.004, p.y - 0.008, p.y + 0.008, 0.9, 1.5, 'steel', 0.002)
    # rug, curtains, plant, chair
    R.box('Rug', -bw / 2 - 0.55, bw / 2 + 0.55, by0 - 0.7, by0 + 1.1, 0, 0.012, 'rug', 0.004, faces=lambda n: n.z > -0.5)
    R.curtain('l', wu0 - 0.45, wu0 + 0.2); R.curtain('l', wu0 + ww - 0.2, wu0 + ww + 0.45)
    R.rod('l', 0.25, D - 0.25, bz - 0.015, 0.1)
    if W >= 4.5:
        R.place('modern_arm_chair_01.glb', (-X + 0.75, -Y + 0.9, 0.0), 35)
    R.place('potted_plant_02.glb', (-X + 0.45, Y - 0.4, 0.0), 120, 1.1, lm=False)
    R.place('ceramic_vase_01.glb', (bw / 2 + 0.43, Y - 0.2, 0.52), 0, 0.6)
    # ---- the wall behind you: TV on the wall facing the bed, floating unit under it
    lo, hi = -X + 0.4, X - 1.45                                # clear of the door
    half = min(0.9, (hi - lo) / 2); cx = min(max(0.0, lo + half), hi - half)
    R.boxes('TVUnit', [(cx - half, cx + half, -Y, -Y + 0.38, 0.32, 0.58, 'walnut')])
    R.box('TVUnitTop', cx - half - 0.01, cx + half + 0.01, -Y, -Y + 0.39, 0.58, 0.6, 'white_lam', 0.003)
    for i in range(1, 3):
        x = cx - half + i * 2 * half / 3
        R.box('TVUGroove%d' % i, x - 0.002, x + 0.002, -Y + 0.38, -Y + 0.383, 0.34, 0.56, 'metal')
    R.box('TVUnitLED', cx - half + 0.05, cx + half - 0.05, -Y + 0.26, -Y + 0.29, 0.315, 0.32, 'emit_led', group='none')
    tw = min(1.1, 2 * half - 0.2)
    R.tv_wall('TV', cx, -Y, -1, tw, 1.0, 1.0 + tw * 0.5625, power=20, day_power=7)
    R.place('ceramic_vase_03.glb', (cx - half + 0.2, -Y + 0.2, 0.6), 0, 0.8)
    R.place('potted_plant_04.glb', (cx + half - 0.22, -Y + 0.2, 0.6), 0, 1.1, lm=False)
    R.sky('l')
    R.view('overview', 'Overview', (X - 0.55, -Y + 0.35, 1.5), (-X * 0.35, Y * 0.6, 0.9))
    R.view('headboard', 'Headboard wall', (0.0, -Y + 0.4, 1.45), (0.0, Y, 1.25))
    R.view('wardrobe', 'Wardrobe', (-X + 0.6, -Y * 0.2, 1.4), (X, 0.3, 1.2))
    R.view('window', 'By the window', (X * 0.4, Y * 0.2, 1.35), (-X, -Y * 0.3, 1.0))
    R.view('back', 'TV wall', (0.4, min(Y - 1.2, 0.4), 1.5), (0.0, -Y, 1.15))
    R.view('floor', 'Floor close-up', (X * 0.6, -Y * 0.5, 0.95), (-X * 0.3, Y * 0.3, 0.0))
    R.finish(a['mode'], a['samples'], a['arch_res'], a['furn_res'])
