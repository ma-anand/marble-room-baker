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
    R.sky('b', turn=50)
    R.view('room', 'Balcony view', (-X * 0.35, -Y + 0.25, 1.55), (X * 0.15, Y + 3.0, 0.9))
    R.view('rail', 'Railing: front', (0, max(-Y + 0.25, Y - 1.4), 0.9), (0, Y, 0.55))
    R.view('railclose', 'Railing pillars close up', (X * 0.3, Y - 0.75, 0.8), (X * 0.05, Y - 0.1, 0.5))
    R.view('side', 'Side wall', (X - 0.3, -Y + 0.25, 1.5), (-X, Y * 0.1, 1.25))
    R.view('floor', 'Floor', (X * 0.45, -Y + 0.25, 1.55), (-X * 0.2, Y * 0.3, 0))
    R.finish(a['mode'], a['samples'], a['arch_res'], a['furn_res'])
