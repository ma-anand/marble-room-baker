# Pooja room: a mandir against the main wall, god picture tiles above it (the viewer lays the
# pictures on the main wall), a red mat, diyas and bells. Two mandir styles:
#   pooja  = built-in arch (stone base, two side pillars, arched top with a gold dome)
#   poojat = marble temple (two-step base, four turned pillars, arched front, dome + corner domes)
# Sizes: S 1.8 x 1.8, M 2.4 x 2.4, L 3.0 x 3.0 m, 2.9 m high.
import math
from d8lib import Room

SIZES = {'S': (1.8, 1.8), 'M': (2.4, 2.4), 'L': (3.0, 3.0)}
FT = 0.3048
# railing-pillar profile from the shop photo (Design 7 BALP), feet: [radius, height]
BALP = lambda L: [(0, 0), (.15, 0), (.15, .03), (.12, .07), (.112, .12), (.108, L - .52), (.14, L - .49), (.14, L - .45), (.112, L - .42), (.14, L - .39),
                  (.14, L - .35), (.112, L - .32), (.13, L - .27), (.13, L - .23), (.108, L - .19), (.108, L - .1), (.13, L - .06), (.15, L - .03), (.15, L), (0, L)]
ft = lambda P, k=1.0: [(r * FT * k, z * FT) for r, z in P]


def diya(R, n, x, y, z):
    R.lathe(n, ft([(0, 0), (.05, 0), (.12, .05), (.16, .09), (.14, .1), (0, .06)]), x, y, z, 'brass', 20)
    R.ball(n + '_flame', x + 0.02, y, z + 0.045, 0.011, 'emit_lamp', 10, group='none')
    R.lamp('L_' + n, 'POINT', (x + 0.02, y, z + 0.06), 1.2, (1.0, 0.62, 0.28), size=0.01)


def bell(R, n, x, y, z, top):
    R.cyl(n + '_chain', x, y, z, top, 0.003, 'brass', 6)
    R.lathe(n, ft([(0, 0), (.2, 0), (.18, .05), (.14, .2), (.1, .32), (.05, .38), (0, .4)], 0.6), x, y, z - 0.075, 'brass', 24)


def niche(R, W, D, H):
    X, Y = W / 2, D / 2
    mw = min(1.65, W - 0.43); md = min(0.61, D * 0.3); bh = 0.335; ah = min(1.58, H - 1.28); fw, fd = 0.17, 0.12; iw = mw - 2 * fw
    m = 's_mandir'; R.stone('mandir', 'Mandir stone', 'slab')
    parts = [R.box('M_base', -mw / 2, mw / 2, Y - md, Y, 0, bh, m, 0.004),
             R.box('M_step', -(mw - 0.4) / 2, (mw - 0.4) / 2, Y - 0.29, Y, bh, bh + 0.15, m, 0.004)]
    yf = Y - md + 0.015
    for sx in (-1, 1):
        parts.append(R.box('M_pil%d' % sx, sx * (mw / 2 - fw) if sx > 0 else -mw / 2, mw / 2 if sx > 0 else -mw / 2 + fw, yf, yf + fd, bh, bh + ah, m, 0.004))
    y1, ar = 0.23, iw / 2
    arc = [(ar * math.cos(math.pi - i * math.pi / 24), y1 + ar * 0.62 * math.sin(math.pi - i * math.pi / 24)) for i in range(25)]
    zt = bh + ah - 0.015; top = y1 + ar * 0.62 + 0.17
    pts = [(-mw / 2, 0), (-iw / 2, 0)] + arc + [(iw / 2, 0), (mw / 2, 0), (mw / 2, top), (-mw / 2, top)]
    parts.append(R.extrude_xz('M_arch', [(x, zt + z) for x, z in pts], yf, yf + fd, m))
    atop = zt + top
    R.lathe('M_dome', [(math.sin(a) * 0.17, math.cos(a) * 0.17) for a in [math.pi / 2 - i * math.pi / 24 for i in range(13)]], 0, yf + fd / 2, atop, 'gold', 32)
    R.lathe('M_kalash', ft([(0, 0), (.04, 0), (.12, .14), (.1, .26), (.05, .3), (.07, .34), (0, .42)]), 0, yf + fd / 2, atop + 0.16, 'gold', 20)
    R.box('M_goldline', -iw / 2, iw / 2, yf - 0.006, yf, zt - 0.03, zt - 0.012, 'gold', 0.002)
    R.register(parts[0], 'mandir', 'Mandir stone', 'slab', (-mw / 2 + 0.12, Y - md - 0.002, bh * 0.6), 'box', size=[mw, md]); R.surf[-1]['allfaces'] = 1
    for p in parts[1:]: R.add_to_surface(p, 'mandir')
    for i, x in enumerate((-mw / 2 + 0.18, 0, mw / 2 - 0.18)): diya(R, 'Diya%d' % i, x, Y - md + 0.1, bh)
    R.cyl('Thali', 0, Y - md + 0.25, bh, bh + 0.012, 0.13, 'brass', 40)
    for sx in (-1, 1): bell(R, 'Bell%d' % sx, sx * (iw / 2 - 0.14), yf + 0.08, bh + ah - 0.18, H)
    # pictures go on the main wall between the pillars, standing on the upper step
    R.extra['pooja'] = {'style': 'niche', 'cx': 0.0, 'z0': bh + 0.2, 'zmax': zt - 0.05, 'maxw': iw - 0.06, 'mw': mw, 'md': md, 'front': Y - md}
    return md, bh, mw


def temple(R, W, D, H):
    X, Y = W / 2, D / 2
    tw, td = 1.04, 0.70; yc = Y - td / 2 - 0.09; fy = 0.21; L = 0.58; m = 's_mandir'; R.stone('mandir', 'Mandir stone', 'slab')
    parts = [R.box('T_base1', -(tw + 0.18) / 2, (tw + 0.18) / 2, yc - (td + 0.15) / 2, yc + (td + 0.15) / 2, 0, 0.12, m, 0.004),
             R.box('T_base2', -(tw + 0.06) / 2, (tw + 0.06) / 2, yc - (td + 0.06) / 2, yc + (td + 0.06) / 2, 0.12, fy, m, 0.004),
             R.box('T_back', -(tw - 0.06) / 2, (tw - 0.06) / 2, yc + td / 2 - 0.05, yc + td / 2 - 0.01, fy, fy + 0.64, m, 0.003)]
    prof = [(r * 0.95, z) for r, z in ft(BALP(L / FT))]
    for sx in (-1, 1):
        for sy in (-1, 1):
            x, y = sx * (tw / 2 - 0.085), yc + sy * (td / 2 - 0.085)
            parts.append(R.box('T_pb%d%d' % (sx, sy), x - 0.064, x + 0.064, y - 0.064, y + 0.064, fy, fy + 0.046, m, 0.003))
            parts.append(R.lathe('T_pil%d%d' % (sx, sy), prof, x, y, fy + 0.046, m, 24))
            parts.append(R.box('T_pt%d%d' % (sx, sy), x - 0.064, x + 0.064, y - 0.064, y + 0.064, fy + 0.046 + L, fy + 0.092 + L, m, 0.003))
    ry = fy + 0.092 + L
    parts.append(R.box('T_roof', -(tw + 0.12) / 2, (tw + 0.12) / 2, yc - (td + 0.12) / 2, yc + (td + 0.12) / 2, ry, ry + 0.09, m, 0.005))
    R.box('T_gold', -(tw + 0.135) / 2, (tw + 0.135) / 2, yc - (td + 0.135) / 2, yc + (td + 0.135) / 2, ry + 0.03, ry + 0.045, 'gold', 0.002)
    iw = tw - 0.29; ar = iw / 2; ah2 = 0.23
    arc = [(ar * math.cos(math.pi - i * math.pi / 24), -ah2 + ar * 0.5 * math.sin(math.pi - i * math.pi / 24)) for i in range(25)]
    pts = [(-tw / 2 + 0.025, 0), (-tw / 2 + 0.025, -ah2), (-iw / 2, -ah2)] + arc[1:-1] + [(iw / 2, -ah2), (tw / 2 - 0.025, -ah2), (tw / 2 - 0.025, 0)]
    yf = yc - td / 2 + 0.03
    parts.append(R.extrude_xz('T_arch', [(x, ry + z) for x, z in pts], yf, yf + 0.037, m))
    top = ry + 0.09
    parts.append(R.lathe('T_dome', ft([(0, 0), (.95, 0), (.95, .08), (.82, .15), (.88, .36), (.78, .75), (.56, 1.1), (.31, 1.38), (.13, 1.55), (.18, 1.6), (.08, 1.68), (0, 1.7)]), 0, yc, top, m, 40))
    for sx in (-1, 1):
        for sy in (-1, 1):
            parts.append(R.lathe('T_ch%d%d' % (sx, sy), ft([(0, 0), (.3, 0), (.3, .05), (.26, .09), (.28, .22), (.18, .4), (.07, .52), (0, .55)]), sx * (tw / 2 - 0.015), yc + sy * (td / 2 - 0.015), top, m, 20))
            R.ball('T_chk%d%d' % (sx, sy), sx * (tw / 2 - 0.015), yc + sy * (td / 2 - 0.015), top + 0.183, 0.015, 'gold', 12)
    R.lathe('T_kalash', ft([(0, 0), (.04, 0), (.12, .14), (.1, .26), (.05, .3), (.07, .34), (0, .42)]), 0, yc, top + 0.518, 'gold', 20)
    R.register(parts[0], 'mandir', 'Mandir stone', 'slab', (tw / 2 - 0.1, yc - td / 2 - 0.08, 0.1), 'box', size=[tw, td]); R.surf[-1]['allfaces'] = 1
    for p in parts[1:]: R.add_to_surface(p, 'mandir')
    for i, x in enumerate((-0.27, 0.27)): diya(R, 'Diya%d' % i, x, yc - td / 2 + 0.17, fy)
    R.cyl('Thali', 0, yc - 0.05, fy, fy + 0.012, 0.12, 'brass', 40)
    R.lamp('L_temple', 'POINT', (0, yc, ry - 0.08), 6, (1.0, 0.72, 0.42), size=0.04)
    R.extra['pooja'] = {'style': 'temple', 'cx': 0.0, 'z0': top + 0.62, 'zmax': H - 0.35, 'maxw': W - 0.5, 'mw': tw + 0.18, 'md': td + 0.24, 'front': yc - td / 2 - 0.08}
    return td + 0.24, fy, tw + 0.18


def garland(R, n, x0, x1, y, z, sag=0.08):
    """a marigold string hanging between two points (orange and yellow flowers)"""
    k = max(8, int((x1 - x0) / 0.04)); it = []
    for i in range(k + 1):
        t = i / k; x = x0 + (x1 - x0) * t
        it.append((x, y, z - sag * 4 * t * (1 - t), 0.022, 'marigold' if i % 3 else 'marigold2'))
    R.balls(n, it)


def rangoli(R, n, x, y, r):
    """concentric coloured powder rings on the floor, with petals"""
    for i, (rr, m) in enumerate(((1.0, 'rangoli_w'), (0.82, 'rangoli_r'), (0.62, 'marigold2'), (0.42, 'leafg'), (0.24, 'rangoli_r'), (0.1, 'marigold'))):
        R.cyl('%s%d' % (n, i), x, y, 0.0, 0.002 + i * 0.0008, r * rr, m, 48)
    R.balls(n + 'Dots', [(x + r * 0.91 * math.cos(a), y + r * 0.91 * math.sin(a), 0.004, 0.014, 'marigold') for a in [i * math.pi / 8 for i in range(16)]], seg=8)


def wall_diya(R, n, side, u, z, W, D):
    p = R.at(side, u, z, 0.0); q = R.at(side, u, z, 0.16)
    x0, x1, y0, y1 = min(p.x, q.x), max(p.x, q.x), min(p.y, q.y), max(p.y, q.y)
    if x1 - x0 < 0.05: x0, x1 = x0 - 0.09, x1 + 0.09
    else: y0, y1 = y0 - 0.09, y1 + 0.09
    R.box(n + '_shelf', x0, x1, y0, y1, z - 0.025, z, 'brass', 0.004)
    m = R.at(side, u, z, 0.09); diya(R, n, m.x - 0.02, m.y, z)


def build(a, style='niche', key='pooja'):
    W, D = SIZES[a['size']]; H = 2.9
    R = Room(key, a['size'], W, D, H, a, 'Pooja room')
    X, Y = W / 2, D / 2
    R.shell({'f': [dict(kind='door', u0=W / 2 - 0.45, u1=W / 2 + 0.45, z0=0, z1=2.15, mat='walnut')],
             'l': [dict(kind='window', u0=D * 0.3, u1=D * 0.3 + 0.55, z0=1.75, z1=2.3, panes=1)]})
    md, bh, mw = (niche if style == 'niche' else temple)(R, W, D, H)
    R.ceiling(band=0.3, band_z=H - 0.2, spots=[(-W * 0.22, Y - md - 0.35, (0, 0.5), 30, 40), (W * 0.22, Y - md - 0.35, (0, 0.5), 30, 40)])
    R.box('Mat', -0.34, 0.34, Y - md - 0.65, Y - md - 0.2, 0, 0.012, 'red_cloth', 0.004, faces=lambda nn: nn.z > -0.5)
    if W >= 2.3: R.place('potted_plant_04.glb', (X - 0.32, -Y + 0.35, 0), 20, 0.9, lm=False)
    # ---- decoration: garland on the mandir, rangoli, urli with flowers, wall diyas, incense
    P0 = R.extra['pooja']
    if style == 'niche':
        garland(R, 'Garland', -P0['maxw'] / 2 - 0.02, P0['maxw'] / 2 + 0.02, P0['front'] - 0.012, P0['zmax'] + 0.02, 0.12)
        for i, sx in enumerate((-1, 1)):
            x = sx * (mw / 2 - 0.27)
            R.cyl('Incense%d' % i, x, Y - md + 0.035, bh, bh + 0.2, 0.0015, 'walnut', 6)
            R.ball('IncTip%d' % i, x, Y - md + 0.035, bh + 0.2, 0.003, 'emit_lamp', 6, group='none')
    else:
        garland(R, 'Garland', -P0['mw'] / 2 + 0.06, P0['mw'] / 2 - 0.06, P0['front'] - 0.005, P0['z0'] - 0.68, 0.1)
        bx = P0['mw'] / 2 + 0.16
        if bx < X - 0.12:
            for sx in (-1, 1): bell(R, 'Bell%d' % sx, sx * bx, Y - 0.45, 1.55, H)
        if W >= 2.3:
            R.box('Chowki', -X + 0.12, -X + 0.52, Y - md - 0.2, Y - md + 0.1, 0.0, 0.26, 'walnut', 0.01)
            R.cyl('ChowkiLota', -X + 0.32, Y - md - 0.05, 0.26, 0.42, 0.06, 'brass', 24, 0.01, r2=0.035)
    mat_front = Y - md - 0.65; rr = min(0.3, W * 0.13)
    if mat_front - 0.08 - 2 * rr > -Y + 0.05:
        rangoli(R, 'Rangoli', 0, mat_front - 0.06 - rr, rr)
    ux, uy = -X + 0.3, -Y + 0.32                              # brass urli with floating flowers in the front corner
    R.lathe('Urli', [(0, 0), (0.1, 0), (0.17, 0.05), (0.2, 0.09), (0.19, 0.1), (0, 0.06)], ux, uy, 0.0, 'brass', 32)
    R.balls('UrliFlowers', [(ux + 0.1 * math.cos(a), uy + 0.1 * math.sin(a), 0.085, 0.03, 'marigold' if i % 2 else 'rangoli_r') for i, a in enumerate([j * 1.2566 for j in range(5)])] + [(ux, uy, 0.09, 0.034, 'marigold2')])
    for i, side in enumerate(('l', 'r')):                       # brass wall diyas either side, just in front of the mandir
        u = (D / 2 - (Y - md - 0.25)) if side == 'r' else (Y - md - 0.25 + D / 2)
        wall_diya(R, 'WDiya%d' % i, side, u, 1.45, W, D)
    R.sky('l', turn=20)
    R.spots_on_by_day()
    P = R.extra['pooja']; zp = (P['z0'] + min(P['zmax'], P['z0'] + 0.9)) / 2
    R.view('front', 'Mandir: front', (0, -Y + 0.3, 1.45), (0, Y, 1.15))
    R.view('room', 'Room view', (-X + 0.28, -Y + 0.28, 1.6), (X * 0.35, Y, 1.0))
    R.view('close', 'Mandir close up', (0.22, Y - md - 0.85, 1.1), (0, Y - md / 2, bh + 0.2))
    R.view('pics', 'God pictures', (0, max(-Y + 0.3, Y - 1.5), zp), (0, Y, zp))
    R.view('floor', 'Floor', (X * 0.5, -Y + 0.3, 1.55), (-X * 0.2, Y * 0.1, 0))
    R.finish(a['mode'], a['samples'], a['arch_res'], a['furn_res'])
