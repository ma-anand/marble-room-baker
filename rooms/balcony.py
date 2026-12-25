# Balcony: open to the garden over a stone railing. The railing pillars (balusters) are built in the
# viewer by the railing designer (shape, gap); here they are stand-in cylinders that catch the light.
# Sizes: S 3.0 x 1.5, M 4.2 x 1.8, L 5.4 x 2.4 m, 3.0 m high. The open side is the main side (+y).
from d8lib import Room

SIZES = {'S': (3.0, 1.5), 'M': (4.2, 1.8), 'L': (5.4, 2.4)}


def railing(R, x0, x1, y, zf=0.0, gap=0.238, r=0.045, cop='s_coping', name='Rail'):
    """stone base + top coping along x at y (standing on level zf), and stand-in railing pillars between them"""
    bw = x1 - x0; zb, zt = zf + 0.15, zf + 0.95
    parts = [R.box(name + '_base', x0, x1, y - 0.115, y + 0.115, zf, zb, cop, 0.004),
             R.box(name + '_top', x0 - 0.02, x1 + 0.02, y - 0.14, y + 0.14, zt, zt + 0.09, cop, 0.006)]
    n = max(4, int(bw / gap)); sp = bw / n
    for i in range(n): R.live_proxy('rail', x0 + sp * (i + 0.5), y, zb, zt, r)
    R.extra.setdefault('rails', []).append({'x0': round(x0, 4), 'x1': round(x1, 4), 'y': round(y, 4), 'z0': zb, 'z1': zt, 'gap': round(sp, 4)})
    return parts, n


def build(a):
    W, D = SIZES[a['size']]; H = 3.0
    R = Room('balcony', a['size'], W, D, H, a, 'Balcony')
    X, Y = W / 2, D / 2
    R.stone('floor', 'Floor', 'floor', 0.74)
    fl = R.quad('Floor', [(-X, -Y, 0), (X, -Y, 0), (X, Y, 0), (-X, Y, 0)], 's_floor')
    R.register(fl, 'floor', 'Floor', 'floor', (X * 0.4, -Y * 0.3, 0.002), 'floor', size=[W, D])
    R.wall('l'); R.wall('r')
    gw = min(2.4, W - 1.0)
    R.wall('f', [dict(kind='window', u0=W / 2 - gw / 2, u1=W / 2 + gw / 2, z0=0.02, z1=2.4, panes=3, transom=2.1)])
    R.skirting({'f': [dict(kind='door', u0=W / 2 - gw / 2, u1=W / 2 + gw / 2, z0=0.0, z1=2.4)]})
    # the floor slab edge and the wall ends at the open side, a sunshade over it
    R.box('SlabEdge', -X, X, Y, Y + 0.02, -0.18, 0, 'paint', 0.0)
    for sx in (-1, 1):
        R.box('WallEnd%d' % sx, min(sx * X, sx * (X + 0.23)), max(sx * X, sx * (X + 0.23)), Y - 0.005, Y, -0.18, H + 0.12, 'paint', 0.0, faces=lambda nn: nn.y > 0.5)
    R.box('Chajja', -X - 0.23, X + 0.23, Y - 0.005, Y + 0.45, H, H + 0.12, 'paint', 0.006)
    R.ceiling(band=0, spots=[(-W * 0.25, 0.0, (0, 0), 30, 50), (W * 0.25, 0.0, (0, 0), 30, 50)])
    R.stone('coping', 'Railing top and base', 'slab')
    parts, n = railing(R, -X, X, Y - 0.115)
    R.register(parts[0], 'coping', 'Railing top and base', 'slab', (-X * 0.55, Y - 0.25, 1.045), 'box', size=[W, 0.28]); R.surf[-1]['allfaces'] = 1
    for p in parts[1:]: R.add_to_surface(p, 'coping')
    R.virtual('rail', 'Railing pillars', 'slab', (X * 0.3, Y - 0.17, 0.55), n * 0.26 * 0.8)
    for sx in (-1, 1):
        R.place('modern_arm_chair_01.glb', (sx * (X - 0.55), -Y * 0.1, 0), -sx * 90, 0.95)
    R.place('coffee_table_round_01.glb', (0, -Y * 0.1, 0), 0, 0.8)
    R.place('potted_plant_02.glb', (X - 0.32, Y - 0.42, 0), 10, 1.0, lm=False)
    R.place('potted_plant_04.glb', (-X + 0.3, -Y + 0.3, 0), 40, 1.0, lm=False)
    R.box('WallLamp', -X, -X + 0.08, -Y * 0.2 - 0.07, -Y * 0.2 + 0.07, 1.95, 2.13, 'emit_lamp', 0.01, group='none')
    R.lamp('L_wall', 'POINT', (-X + 0.15, -Y * 0.2, 2.04), 25, (1.0, 0.72, 0.45), size=0.05)
    # ---- green wall on the right wall, hanging planters, flower pots on the railing, rug, second wall lamp
    import random, math
    rnd = random.Random(3); gy0, gy1 = -Y + 0.15, Y - 0.75
    if gy1 - gy0 > 0.4:
        R.box('GreenWallFrame', X - 0.05, X, gy0 - 0.03, gy1 + 0.03, 0.45, 1.82, 'walnut', 0.004, faces=lambda nn: nn.x < 0.5)
        lv = []
        for i in range(int((gy1 - gy0) / 0.07)):
            for j in range(int(1.3 / 0.07)):
                yy = gy0 + 0.035 + i * 0.07 + rnd.uniform(-0.015, 0.015); zz = 0.5 + j * 0.07 + rnd.uniform(-0.015, 0.015)
                lv.append((X - 0.06 - rnd.uniform(0, 0.03), yy, zz, rnd.uniform(0.035, 0.05), 'leafg' if rnd.random() > 0.08 else ('marigold' if rnd.random() > 0.5 else 'rangoli_r')))
        R.balls('GreenWall', lv, seg=8)
    for k, sx in enumerate((-1, 1)):
        hx, hy = sx * X * 0.55, Y - 0.5
        if abs(hx) > X - 0.25: continue
        for a_ in range(3):
            ang = a_ * 2.094; R.cyl('HangRope%d_%d' % (k, a_), hx + 0.09 * math.cos(ang), hy + 0.09 * math.sin(ang), 2.05, H, 0.003, 'oak', 6)
        R.cyl('HangPot%d' % k, hx, hy, 1.85, 2.05, 0.13, 'terracotta', 24, 0.01, r2=0.1)
        R.place('potted_plant_04.glb', (hx, hy, 1.9), 30 * k, 0.8, lm=False)
    for k, fx in enumerate((-0.6, 0.0, 0.6)):
        px = fx * (X - 0.4); zt = 1.04
        R.cyl('RailPot%d' % k, px, Y - 0.115, zt, zt + 0.14, 0.08, 'terracotta', 20, 0.006, r2=0.065)
        R.balls('RailFlowers%d' % k, [(px + 0.045 * math.cos(t), Y - 0.115 + 0.045 * math.sin(t), zt + 0.16 + 0.02 * (i % 2), 0.028, 'leafg' if i % 3 == 0 else ('rangoli_r' if k % 2 else 'marigold')) for i, t in enumerate([j * 0.9 for j in range(7)])] + [(px, Y - 0.115, zt + 0.19, 0.03, 'marigold2')], seg=8)
    R.box('OutRug', -0.75, 0.75, -Y * 0.1 - 0.55, -Y * 0.1 + 0.55, 0, 0.01, 'rug', 0.003, faces=lambda nn: nn.z > -0.5)
    R.box('WallLamp2', X - 0.08, X, -Y * 0.2 - 0.07, -Y * 0.2 + 0.07, 1.95, 2.13, 'emit_lamp', 0.01, group='none')
    R.lamp('L_wall2', 'POINT', (X - 0.15, -Y * 0.2, 2.04), 25, (1.0, 0.72, 0.45), size=0.05)
    R.sky('b', turn=50)
    R.view('room', 'Balcony view', (-X * 0.35, -Y + 0.25, 1.55), (X * 0.15, Y + 3.0, 0.9))
    R.view('rail', 'Railing: front', (0, max(-Y + 0.25, Y - 1.4), 0.9), (0, Y, 0.55))
    R.view('railclose', 'Railing pillars close up', (X * 0.3, Y - 0.75, 0.8), (X * 0.05, Y - 0.1, 0.5))
    R.view('green', 'Green wall', (-X + 0.4, -Y * 0.2, 1.45), (X, 0.0, 1.2))
    R.view('side', 'Side wall', (X - 0.3, -Y + 0.25, 1.5), (-X, Y * 0.1, 1.25))
    R.view('floor', 'Floor', (X * 0.45, -Y + 0.25, 1.55), (-X * 0.2, Y * 0.3, 0))
    R.finish(a['mode'], a['samples'], a['arch_res'], a['furn_res'])
