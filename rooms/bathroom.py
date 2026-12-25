# Bathroom. Sizes: S 2.4 x 2.0, M 3.0 x 2.4, L 3.6 x 3.0 (metres), false ceiling 2.7 m
# Back wall: wall-hung WC (left) + walk-in shower behind glass (right). Left wall: vanity + mirror.
import math
from d8lib import Room

SIZES = {'S': (2.4, 2.0), 'M': (3.0, 2.4), 'L': (3.6, 3.0)}


def build(a):
    W, D = SIZES[a['size']]; H = 2.7
    R = Room('bathroom', a['size'], W, D, H, a, 'Bathroom')
    X, Y = W / 2, D / 2
    R.shell({'b': [dict(kind='window', u0=0.25, u1=0.95, z0=1.85, z1=2.4, panes=1, depth=0.18)],
             'f': [dict(kind='door', u0=0.2, u1=0.95, z0=0, z1=2.15)]}, skirting=False)
    sx = X - min(1.0, W * 0.34)            # shower glass line
    vl = min(1.2, D - 1.25)                 # vanity length
    vy0 = -Y + 0.3; vy1 = vy0 + vl; vc = (vy0 + vy1) / 2
    R.ceiling(band=0, spots=[(-X + 0.55, vc, (-0.15, 0), 25, 40), ((sx + X) / 2, Y - 0.5, (0, 0), 30, 50),
                             (0.0, -0.1 * Y, (0, 0), 25, 50), (-X + 0.55, Y - 0.4, (0, 0), 18, 45)])
    # ---- WC (wall hung) + concealed flush plate
    wx = -X + 0.5 if sx + X > 1.0 else -X + 0.45
    R.box('WC_bowl', wx - 0.18, wx + 0.18, Y - 0.55, Y - 0.02, 0.28, 0.40, 'ceramic', 0.07, 5)
    R.box('WC_seat', wx - 0.185, wx + 0.185, Y - 0.56, Y - 0.06, 0.40, 0.43, 'ceramic', 0.012, 3)
    R.box('WC_plate', wx - 0.12, wx + 0.12, Y - 0.012, Y, 1.0, 1.16, 'steel', 0.003)
    R.box('WC_btn', wx - 0.1, wx + 0.1, Y - 0.016, Y - 0.012, 1.03, 1.13, 'black', 0.002)
    # ---- shower: glass panel, rain head, mixer, niche shelf, drain
    R.box('ShowerGlass', sx - 0.005, sx + 0.005, Y - min(1.0, D * 0.45), Y, 0.0, 2.05, 'glass', group='none')
    R.box('ShowerProfile', sx - 0.012, sx + 0.012, Y - 0.03, Y, 0.0, 2.05, 'steel', 0.002)
    R.box('ShowerBar', sx - 0.01, sx + 0.01, Y - min(1.0, D * 0.45), Y, 2.05, 2.07, 'steel', 0.004)
    hx, hy = (sx + X) / 2, Y - 0.42
    R.cyl('RainArm', hx, hy, 2.25, H, 0.012, 'steel', 12)
    R.cyl('RainHead', hx, hy, 2.23, 2.25, 0.15, 'steel', 40, 0.004)
    m = R.at('r', D / 2 - (Y - 0.6) , 1.1, 0.0)
    R.box('Mixer', m.x - 0.05, m.x, m.y - 0.09, m.y + 0.09, 1.05, 1.17, 'steel', 0.01)
    R.box('ShowerShelf', X - 0.2, X, Y - 0.62, Y - 0.32, 1.35, 1.37, 'steel', 0.003)
    R.box('Drain', hx - 0.3, hx + 0.3, Y - 0.62, Y - 0.56, 0.0, 0.003, 'steel', group='none')
    # ---- vanity on the left wall: wall-hung cabinet, stone counter, vessel basin, tap, mirror with backlight
    R.box('VanityBody', -X, -X + 0.48, vy0, vy1, 0.42, 0.80, 'walnut', 0.006, faces=lambda n: n.x > -0.5)
    R.box('VanityGroove', -X + 0.48, -X + 0.482, vy0 + 0.02, vy1 - 0.02, 0.6, 0.605, 'metal')
    R.stone('vanity', 'Vanity top', 'slab')
    vt = R.box('VanityTop', -X, -X + 0.52, vy0 - 0.02, vy1 + 0.02, 0.80, 0.83, 's_vanity', 0.003, faces=lambda n: n.x > -0.5)
    R.register(vt, 'vanity', 'Vanity top', 'slab', (-X + 0.4, vy0 + 0.12, 0.832), 'floor', size=[0.52, vl + 0.04])
    R.box('VanityLED', -X + 0.05, -X + 0.42, vy0 + 0.05, vy1 - 0.05, 0.415, 0.42, 'emit_led', group='none')
    R.basin('Basin', -X + 0.1, -X + 0.44, vc - 0.22, vc + 0.22, 0.97, 0.14, 0.012, 'ceramic')
    R.cyl('Tap', -X + 0.05, vc, 0.83, 1.12, 0.014, 'steel', 16)
    R.box('Spout', -X + 0.05, -X + 0.2, vc - 0.012, vc + 0.012, 1.10, 1.12, 'steel', 0.004)
    mz0, mz1 = 1.05, 1.85
    R.box('MirrorGlow', -X, -X + 0.02, vc - 0.36, vc + 0.36, mz0 + 0.04, mz1 - 0.04, 'emit_led', group='none')
    R.box('Mirror', -X + 0.025, -X + 0.035, vc - 0.38, vc + 0.38, mz0, mz1, 'mirror', 0.004, group='none')
    # ---- towels + rail on the wall behind you, plant, soap
    tr = R.at('f', W - 0.35 - 0.6, 1.35, 0.06)
    R.cyl('RailL', tr.x + 0.3, tr.y - 0.03, 1.33, 1.37, 0.01, 'steel', 10)
    R.box('Rail', tr.x - 0.3, tr.x + 0.3, tr.y - 0.01, tr.y + 0.01, 1.34, 1.36, 'steel', 0.008)
    R.box('Towel', tr.x - 0.26, tr.x + 0.26, tr.y - 0.012, tr.y + 0.035, 0.85, 1.36, 'fabric_white', 0.02, 3)
    R.box('Towel2', -X + 0.06, -X + 0.36, vy1 - 0.3, vy1 - 0.05, 0.83, 0.88, 'fabric_white', 0.018, 3)
    R.place('ceramic_vase_01.glb', (-X + 0.3, vy0 + 0.12, 0.83), 0, 0.55)
    R.place('potted_plant_04.glb', (-X + 0.22, vy1 - 0.16, 0.88), 0, 0.9, lm=False)
    R.box('Mat', -X + 0.55, -X + 1.15, vc - 0.3, vc + 0.3, 0.0, 0.01, 'rug', 0.003, faces=lambda n: n.z > -0.5)
    # ---- everyday things: bottles in the shower, soap + toothbrush cup, towel shelf over the WC, roll holder
    for i, (dy, h, m) in enumerate(((-0.05, 0.2, 'ceramic'), (0.03, 0.16, 'book1'), (0.1, 0.13, 'steel'))):
        R.cyl('Bottle%d' % i, X - 0.1, Y - 0.47 + dy, 1.37, 1.37 + h, 0.028, m, 16, 0.006)
        R.cyl('BottleCap%d' % i, X - 0.1, Y - 0.47 + dy, 1.37 + h, 1.39 + h, 0.012, 'black', 12)
    R.cyl('Soap', -X + 0.42, vy1 - 0.08, 0.83, 1.0, 0.035, 'ceramic', 20, 0.006)
    R.cyl('SoapPump', -X + 0.42, vy1 - 0.08, 1.0, 1.04, 0.01, 'steel', 10)
    R.cyl('Tumbler', -X + 0.42, vy0 + 0.1, 0.83, 0.93, 0.035, 'glass', 20)
    for i in range(2):
        R.cyl('Brush%d' % i, -X + 0.42 + (i - 0.5) * 0.02, vy0 + 0.1, 0.84, 1.03, 0.005, 'book%d' % (i * 3), 8)
    R.box('TowelShelf', wx - 0.34, wx + 0.34, Y - 0.2, Y, 1.45, 1.48, 'walnut', 0.004)
    for i in range(3):
        tx = wx - 0.22 + i * 0.13
        R.box('Roll%d' % i, tx - 0.055, tx + 0.055, Y - 0.19, Y - 0.02, 1.48, 1.59, 'fabric_white' if i != 1 else 'pillow2', 0.05, 4)
    R.place('ceramic_vase_03.glb', (wx + 0.25, Y - 0.1, 1.48), 0, 0.55)
    rx = wx + 0.34
    R.box('RollArm', rx - 0.06, rx + 0.06, Y - 0.1, Y, 0.68, 0.7, 'steel', 0.004)
    R.box('ToiletRoll', rx - 0.055, rx + 0.055, Y - 0.16, Y - 0.04, 0.58, 0.69, 'fabric_white', 0.05, 4)
    R.sky('b', turn=30)
    R.spots_on_by_day()
    R.view('overview', 'Overview', (X - 0.3, -Y + 0.25, 1.55), (-X * 0.45, Y * 0.55, 0.95))
    R.view('wall', 'Shower wall', (-X * 0.3, -Y + 0.25, 1.45), (X * 0.4, Y, 1.25))
    R.view('vanity', 'Vanity', (X * 0.45, vc + 0.05, 1.45), (-X, vc, 0.9))
    R.view('floor', 'Floor close-up', (X * 0.5, -Y * 0.5, 1.1), (-X * 0.3, Y * 0.35, 0.0))
    R.finish(a['mode'], a['samples'], a['arch_res'], a['furn_res'])
