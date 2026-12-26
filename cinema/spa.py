# Spa bathroom: free-standing tub by the garden window, a full-height stone wall, rain shower, floating stone vanity.
import math
from cine import Cine
from common import mats, garden
from villa import down, mull

def build(light, stone='white'):
    C = Cine(light); mats(C, stone); W, D, H = 6.2, 5.4, 3.3; x0, x1, y0, y1 = -W / 2, W / 2, -D / 2, D / 2
    C.slabs('Floor', 'xy', x0, x1, y0, y1, -.03, 'stone' if stone in ('travertine', 'cream') else 'floor', 1.2, 1.2, thick=.03, gap=.0015, match='random')
    C.box('Back', x0 - .3, x1 + .3, y1 + .03, y1 + .4, -.1, H + .3, 'plaster', 0); C.slabs('Feature', 'xz', x0, x1, 0, H, y1 + .03, 'stone', 1.24, 3.3, face=-1, thick=.03, gap=.0012)
    C.slabs('Right', 'yz', y0, y1, 0, H, x1 + .03, 'stone', 1.35, 3.3, face=-1, thick=.03, gap=.0012); C.box('RightB', x1 + .03, x1 + .3, y0, y1, 0, H, 'plaster', 0); C.box('Front', x0 - .3, x1 + .3, y0 - .3, y0, 0, H, 'plaster', 0)
    mull(C, 'Win', y0, y1, x0, 0, H - .1, 3, 'y'); C.curtain('C1', y0 + .05, y0 + 1.2, x0 + .22, .02, H - .05, 'sheer', 'y')
    C.box('Ceil', x0 - .3, x1 + .3, y0 - .3, y1 + .4, H + .2, H + .36, 'ceil', 0); C.box('Drop', x0, x1, y0, y1 - .35, H, H + .1, 'ceil', .004); C.box('Cove', x0 + .05, x1 - .05, y1 - .345, y1 - .33, H + .02, H + .06, 'led', 0)
    for x in (-2, -.4, 1.2, 2.5): down(C, x, y1 - .75, H, 45)
    for x in (-1.6, .8): down(C, x, -.8, H, 35)
    # niche with a glowing back
    C.box('Niche', -2.35, -.35, y1 - .012, y1 + .004, 1.18, 1.62, 'dark', .002); C.box('NicheS', -2.37, -.33, y1 - .13, y1 + .004, 1.15, 1.18, 'brass', .002); C.box('NicheT', -2.37, -.33, y1 - .13, y1 + .004, 1.62, 1.65, 'brass', .002); C.box('NicheL', -2.33, -.37, y1 - .03, y1 - .015, 1.605, 1.618, 'led', 0)
    C.place('ceramic_vase_01', (-2.1, y1 - .075, 1.18), 0, height=.2); C.place('ceramic_vase_04', (-.65, y1 - .075, 1.18), 0, height=.24); C.place('brass_vase_01', (-1.3, y1 - .075, 1.18), 0, height=.26)
    # tub: one continuous shell, outside and inside
    tx, ty = -1.35, .75; C.loft('Tub', [(tx, ty, .0, .70, .30), (tx, ty, .02, .74, .33), (tx, ty, .3, .84, .40), (tx, ty, .55, .90, .44), (tx, ty, .575, .905, .443), (tx, ty, .58, .895, .433), (tx, ty, .572, .868, .408), (tx, ty, .5, .84, .39), (tx, ty, .25, .74, .32), (tx, ty, .13, .62, .24), (tx, ty, .11, .45, .15)], 'ceramic', p=2.7)
    C.loft('TubW', [(tx, ty, .30, .757, .333), (tx, ty, .43, .806, .368)], 'water', p=2.7)
    fx, fy = tx + .35, ty + .62; C.cyl('Tap', (fx, fy, .5), .016, 1.0, 'brass'); C.cyl('TapA', (fx, fy - .14, .99), .013, .30, 'brass', 32, 'y'); C.cyl('TapB', (fx, fy - .28, .965), .015, .05, 'brass'); C.cyl('TapF', (fx, fy, .008), .05, .016, 'brass'); C.cyl('TapH', (fx + .05, fy, .8), .012, .09, 'brass', 32, 'x')
    C.box('Towel', tx - .93, tx - .55, ty - .455, ty - .435, .2, .60, 'towel', .008, 3); C.box('TowelT', tx - .93, tx - .55, ty - .455, ty - .36, .582, .60, 'towel', .008, 3)
    C.place('side_table_tall_01', (tx - 1.15, ty + .55, 0), 0, height=.5); C.place('pachira_aquatica_01', (x0 + .55, y1 - .55, 0), 40, height=1.9)
    # shower behind clear glass
    C.box('ShG', 1.05, 1.062, y1 - 1.75, y1 - .02, .01, 2.35, 'glass', .002); C.box('ShGt', 1.045, 1.067, y1 - 1.75, y1 - .02, 2.35, 2.375, 'brass', .002)
    C.box('Rain', 1.85, 2.2, y1 - 1.0, y1 - .65, 2.46, 2.472, 'brass', .004); C.cyl('RainP', (2.025, y1 - .825, 2.9), .011, .86, 'brass'); C.box('Mix', 1.88, 2.16, y1 - .022, y1 - .0, 1.05, 1.17, 'brass', .006); [C.cyl('Kn%d' % i, (1.95 + i * .14, y1 - .045, 1.11), .024, .05, 'brass', 48, 'y') for i in (0, 1)]
    # vanity on the right wall
    v0, v1 = -2.1, .35; C.box('Van', x1 - .56, x1, v0, v1, .74, .86, 'stone', .004); C.box('VanD', x1 - .52, x1, v0 + .04, v1 - .04, .42, .73, 'wood', .004); C.box('VanL', x1 - .45, x1 - .43, v0 + .1, v1 - .1, .405, .418, 'led', 0)
    for k, yy in enumerate((-1.5, -.25)):
        bx = x1 - .29; C.loft('Bas%d' % k, [(bx, yy, .86, .14, .19), (bx, yy, .88, .17, .22), (bx, yy, .985, .205, .265), (bx, yy, .99, .202, .262), (bx, yy, .985, .193, .253), (bx, yy, .90, .16, .21), (bx, yy, .885, .09, .12)], 'ceramic', p=2.4)
        C.cyl('BT%d' % k, (x1 - .06, yy, 1.10), .012, .13, 'brass', 32, 'x'); C.cyl('BT2%d' % k, (x1 - .115, yy, 1.10), .011, .13, 'brass', 32, 'x')
        for q, (r, m, d) in enumerate(((.42, 'led', .03), (.405, 'mirror', .045))): C.cyl('Mir%d%d' % (k, q), (x1 - d / 2, yy, 1.72), r, d, m, 128, 'x')
    C.place('potted_plant_04', (x1 - .28, -.88, .86), 0); C.box('Tw2', x1 - .5, x1 - .15, v0 + .1, v0 + .38, .86, .92, 'towel', .02, 4)
    garden(C, x0, y0, y1); ex = .9 if C.dusk else 1.0
    C.view('hero', (.55, y0 + .3, 1.4), (-.35, y1, 1.5), 20, 8, exposure=ex); C.view('wide', (-2.6, y0 + .3, 1.45), (1.0, y1 - .5, 1.45), 20, 8, exposure=ex); C.view('vanity', (.6, .75, 1.45), (x1, -.75, 1.25), 24, 5, exposure=ex); C.view('pano', (.15, -.75, 1.5), (-.2, y1, 1.5), pano=True, exposure=ex)
    return C
