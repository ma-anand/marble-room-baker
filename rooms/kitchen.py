# Kitchen: L-shaped platform (back wall + left wall), sink under the window, hob + chimney,
# wall cabinets, tall fridge. M/L add a breakfast table. Sizes: S 3.0 x 2.7, M 4.2 x 3.6, L 5.0 x 4.2, 3.0 m high
from d8lib import Room

SIZES = {'S': (3.0, 2.7), 'M': (4.2, 3.6), 'L': (5.0, 4.2)}
CT, CD, SPL = 0.90, 0.60, 1.50       # counter top, depth, splash top / wall cabinet bottom


def build(a):
    W, D = SIZES[a['size']]; H = 3.0
    R = Room('kitchen', a['size'], W, D, H, a, 'Kitchen')
    X, Y = W / 2, D / 2
    xB1 = X - 0.92                     # back run ends here, fridge after it
    yL0 = -Y + 0.45                    # left run starts here
    ys = (yL0 + (Y - CD)) / 2          # sink centre (left run)
    wu0, wu1 = ys + D / 2 - 0.6, ys + D / 2 + 0.6
    R.shell({'l': [dict(kind='window', u0=wu0, u1=wu1, z0=1.05, z1=2.15, panes=2, depth=0.2)],
             'f': [dict(kind='door', u0=0.3, u1=1.2, z0=0, z1=2.2)]})
    xh = -X + CD + (xB1 - (-X + CD)) * 0.55        # hob centre (back run)
    R.ceiling(band=0, spots=[(-X + 0.85, Y - 0.85, (0, .2), 35, 50), (xh, Y - 0.85, (0, .2), 35, 50), (-X + 0.85, ys, (-.2, 0), 35, 50),
                             (X - 0.9, Y - 0.9, (0, 0), 25, 50), (0.2, -0.2, (0, 0), 30, 55)])
    # ---- base cabinets (shutter finish is a changeable surface)
    R.mat('s_shutter', (0.62, 0.60, 0.56), 0.4)
    bodies = [R.box('BaseB', -X, xB1, Y - CD + 0.04, Y, 0.1, CT - 0.04, 's_shutter', 0.003, faces=lambda n: n.y < 0.5),
              R.box('BaseL', -X, -X + CD - 0.04, yL0, Y - CD + 0.04, 0.1, CT - 0.04, 's_shutter', 0.003, faces=lambda n: n.x > -0.5)]
    R.box('PlinthB', -X, xB1, Y - CD + 0.08, Y, 0, 0.1, 'black', faces=lambda n: n.y < 0.5)
    R.box('PlinthL', -X, -X + CD - 0.08, yL0, Y - CD + 0.08, 0, 0.1, 'black', faces=lambda n: n.x > -0.5)
    x = -X + CD
    k = 0
    while x + 0.3 < xB1:                                 # shutter joints on the back run
        R.box('GrB%d' % k, x - 0.002, x + 0.002, Y - CD + 0.036, Y - CD + 0.042, 0.12, CT - 0.06, 'black'); x += 0.6; k += 1
    R.box('DrawerLineB', -X + CD, xB1, Y - CD + 0.036, Y - CD + 0.042, CT - 0.2, CT - 0.196, 'black')
    y = Y - CD; k = 0
    while y - 0.3 > yL0:
        R.box('GrL%d' % k, -X + CD - 0.042, -X + CD - 0.036, y - 0.002, y + 0.002, 0.12, CT - 0.06, 'black'); y -= 0.6; k += 1
    # ---- counter (stone) with a sink cut-out on the left run
    R.stone('counter', 'Kitchen platform', 'slab')
    sx0, sx1, sy0, sy1 = -X + 0.09, -X + 0.53, ys - 0.38, ys + 0.38
    tops = [R.box('TopB', -X, xB1, Y - CD - 0.02, Y, CT - 0.04, CT, 's_counter', 0.003, faces=lambda n: n.y < 0.5),
            R.box('TopL1', -X, -X + CD + 0.02, yL0 - 0.02, sy0, CT - 0.04, CT, 's_counter', 0.003, faces=lambda n: n.x > -0.5),
            R.box('TopL2', -X, -X + CD + 0.02, sy1, Y - CD - 0.02, CT - 0.04, CT, 's_counter', 0, faces=lambda n: n.x > -0.5),
            R.box('TopL3', -X, sx0, sy0, sy1, CT - 0.04, CT, 's_counter', 0, faces=lambda n: n.z > 0.5),
            R.box('TopL4', sx1, -X + CD + 0.02, sy0, sy1, CT - 0.04, CT, 's_counter', 0, faces=lambda n: n.z > 0.5 or n.x > 0.5)]
    R.register(tops[0], 'counter', 'Kitchen platform', 'slab', (xh - 0.55, Y - 0.3, CT + 0.002), 'floor', size=[xB1 + X, CD])
    for t in tops[1:]: R.add_to_surface(t, 'counter')
    sk = R.basin('Sink', sx0, sx1, sy0, sy1, CT + 0.003, 0.2, 0.012, 'steel')
    R.cyl('Tap', -X + 0.045, ys, CT, CT + 0.38, 0.016, 'steel', 16)
    R.box('Spout', -X + 0.045, -X + 0.27, ys - 0.013, ys + 0.013, CT + 0.35, CT + 0.38, 'steel', 0.005)
    # ---- splash (dado tiles) on the back and left walls
    R.stone('splash', 'Kitchen dado', 'wall')
    spl = [R.box('SplashB', -X, xB1, Y - 0.012, Y, CT, SPL, 's_splash', 0, faces=lambda n: n.y < -0.5)]
    yw0, yw1 = wu0 - D / 2, wu1 - D / 2
    for nm, (a0, a1, z1) in (('L1', (yL0, yw0, SPL)), ('L2', (yw1, Y - 0.012, SPL)), ('L3', (yw0, yw1, 1.05))):
        if a1 - a0 > 0.01:
            spl.append(R.box('Splash' + nm, -X, -X + 0.012, a0, a1, CT, z1, 's_splash', 0, faces=lambda n: n.x > 0.5))
    R.register(spl[0], 'splash', 'Kitchen dado', 'wall', (-X + CD + 0.3, Y - 0.013, 1.2), 'box', size=[xB1 + X, SPL - CT])
    for t in spl[1:]: R.add_to_surface(t, 'splash')
    # ---- hob + chimney
    R.box('Hob', xh - 0.38, xh + 0.38, Y - 0.52, Y - 0.08, CT, CT + 0.006, 'tv', 0.003)
    for k, (dx, dy, r) in enumerate(((-0.2, 0.1, 0.1), (0.2, 0.1, 0.085), (-0.2, -0.1, 0.075), (0.2, -0.1, 0.095))):
        R.cyl('Burner%d' % k, xh + dx, Y - 0.3 + dy, CT + 0.006, CT + 0.009, r, 'metal', 32)
    R.box('Hood', xh - 0.45, xh + 0.45, Y - 0.5, Y, 1.62, 1.72, 'steel', 0.008)
    R.box('HoodGlass', xh - 0.45, xh + 0.45, Y - 0.52, Y - 0.32, 1.72, 1.9, 'black', 0.006, rot=(0.6, 0, 0), pivot=(xh, Y - 0.5, 1.72))
    R.box('Duct', xh - 0.15, xh + 0.15, Y - 0.26, Y, 1.72, H, 'steel', 0.004)
    # ---- wall cabinets either side of the hood, LED strip under them
    wcs = [(-X, xh - 0.47), (xh + 0.47, xB1)]
    for k, (a0, a1) in enumerate(wcs):
        if a1 - a0 < 0.35: continue
        R.box('WallCab%d' % k, a0, a1, Y - 0.35, Y, SPL, 2.25, 's_shutter', 0.003, faces=lambda n: n.y < 0.5)
        R.box('WallLED%d' % k, a0 + 0.03, a1 - 0.03, Y - 0.06, Y - 0.04, SPL - 0.004, SPL, 'emit_led', group='none')
        bodies.append(bpy_last('WallCab%d' % k))
        x = a0 + 0.6
        while x < a1 - 0.25:
            R.box('WCg%d_%d' % (k, int(x * 100)), x - 0.002, x + 0.002, Y - 0.356, Y - 0.35, SPL + 0.02, 2.23, 'black'); x += 0.6
    R.register(bodies[0], 'shutter', 'Cabinet shutters', 'paint', (-X + CD + 0.3, Y - CD + 0.035, 0.5), 'box', size=[xB1 + X, CT])
    for t in bodies[1:]: R.add_to_surface(t, 'shutter')
    # ---- fridge (tall unit)
    R.box('Fridge', X - 0.86, X - 0.06, Y - 0.72, Y - 0.04, 0.0, 2.0, 'steel', 0.012)
    R.box('FridgeLine', X - 0.86, X - 0.06, Y - 0.725, Y - 0.72, 1.3, 1.305, 'black')
    R.box('FridgeHandle', X - 0.82, X - 0.8, Y - 0.76, Y - 0.73, 0.9, 1.7, 'metal', 0.006)
    R.box('LoftAbove', X - 0.9, X, Y - 0.72, Y, 2.02, 2.5, 's_shutter', 0.003, faces=lambda n: n.y < 0.5)
    R.add_to_surface(bpy_last('LoftAbove'), 'shutter')
    # ---- props
    R.place('ceramic_vase_03.glb', (-X + 0.3, Y - 0.3, CT), 0, 0.8)
    R.place('wicker_basket_01.glb', (xh + 0.75, Y - 0.32, CT), 0, 0.8)
    R.place('potted_plant_04.glb', (-X + 0.3, sy1 + 0.25, CT), 0, 1.0, lm=False)
    R.box('Board', -X + 0.12, -X + 0.42, ys - 0.75, ys - 0.45, CT, CT + 0.02, 'oak', 0.006)
    if a['size'] != 'S':
        tx, ty = -0.1 if a['size'] == 'M' else 0.1, -Y * 0.25
        R.box('TableTop', tx - 0.6, tx + 0.6, ty - 0.38, ty + 0.38, 0.72, 0.75, 'oak', 0.006)
        for i, (dx, dy) in enumerate(((-0.52, -0.3), (0.52, -0.3), (-0.52, 0.3), (0.52, 0.3))):
            R.box('TableLeg%d' % i, tx + dx - 0.02, tx + dx + 0.02, ty + dy - 0.02, ty + dy + 0.02, 0, 0.72, 'metal', 0.004)
        R.place('dining_chair_02.glb', (tx - 0.3, ty + 0.62, 0.0), 0)
        R.place('dining_chair_02.glb', (tx + 0.3, ty + 0.62, 0.0), 0)
        R.place('dining_chair_02.glb', (tx - 0.3, ty - 0.62, 0.0), 180)
        R.place('dining_chair_02.glb', (tx + 0.3, ty - 0.62, 0.0), 180)
        R.place('ceramic_vase_02.glb', (tx, ty, 0.75), 0, 0.8)
        R.cyl('PendantCord', tx, ty, 1.78, H, 0.003, 'metal', 6)
        R.cyl('Pendant', tx, ty, 1.58, 1.78, 0.2, 'metal', 40, r2=0.05)
        R.cyl('PendantGlow', tx, ty, 1.579, 1.582, 0.19, 'emit_lamp', 40, group='none')
        R.lamp('L_pendant', 'POINT', (tx, ty, 1.53), 30, (1.0, 0.75, 0.48), size=0.08)
    R.sky('l')
    R.spots_on_by_day()
    R.view('overview', 'Overview', (X - 0.4, -Y + 0.3, 1.6), (-X * 0.45, Y * 0.5, 0.95))
    R.view('platform', 'Platform', (X * 0.1, -Y * 0.25, 1.55), (-X * 0.4, Y, 1.0))
    R.view('sink', 'Sink & window', (X * 0.45, ys, 1.5), (-X, ys, 1.1))
    R.view('floor', 'Floor close-up', (X * 0.55, -Y * 0.55, 1.05), (-X * 0.3, Y * 0.3, 0.0))
    R.finish(a['mode'], a['samples'], a['arch_res'], a['furn_res'])


def bpy_last(name):
    import bpy
    return bpy.data.objects[name]
