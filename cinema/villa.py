# Marble villa: a modern two-storey Indian luxury house, seen from its garden. Front faces -y.
import math
from cine import Cine

STONES = {   # stone -> scanned material, size of one picture in metres, polish (roughness; None = as scanned)
    'white': ('Marble012', 2.6, .055, 1.45, .75), 'cream': ('Marble014', 2.6, .055, 1.1, 1), 'black': ('Marble016', 2.4, .05), 'blue': ('Marble023', 2.4, .05), 'golden': ('Marble008', 2.6, .055), 'brown': ('Marble022', 2.4, .06),
    'travertine': ('Travertine009', 2.0, None), 'goldonyx': ('Onyx003', 2.4, .045), 'whiteonyx': ('Onyx015', 2.4, .045), 'blackonyx': ('Onyx013', 2.4, .045), 'redonyx': ('Onyx010', 2.4, .045),
    'granite': ('Granite002A', 1.2, .09), 'browngranite': ('Granite004A', 1.2, .09),
}


def build(light, stone='travertine'):
    from lounge import sofa
    from common import entrance
    C = Cine(light); dusk = C.dusk
    # ---- materials
    slab(C, stone); C.pbr('floor', 'Marble019', 2.6, polish=.06); C.pbr('dark', 'Granite002A', 1.2, polish=.16)
    C.pbr('tv', 'Marble016', 2.4, polish=.05)
    C.plain('plaster', (.80, .785, .75), .82, bump=.35, bump_scale=90); C.pbr('wood', 'Wood049', 1.0, tint=(1, .86, .72), normal=.45); C.pbr('woodv', 'Wood049', 1.0, tint=(1, .86, .72), normal=.45, turn=90); C.pbr('pave', 'granite_tile_04', 2.0)
    C.pbr('road', 'asphalt_02', 3.0); C.pbr('lawnbed', 'leafy_grass', 2.0, val=.7, tint=(.50, .85, .32)); C.pbr('sofaf', 'curly_teddy_natural', .5, sat=.55, val=1.15, normal=.7)
    C.plain('black', (.018, .017, .016), .32, .9); C.plain('brass', (.78, .55, .25), .22, 1); C.plain('ceil', (.86, .85, .83), .8); C.plain('conc', (.42, .41, .39), .75, bump=.25)
    C.plain('led', (1, .66, .34), emit=22 if dusk else 6); C.plain('lamp', (1, .74, .45), emit=60 if dusk else 14); C.plain('opal', (1, .80, .56), emit=5 if dusk else 1.5); C.plain('pool', (.02, .10, .12), .12)
    C.glass(); C.water(); C.sheer()
    z0, z1, z2, z3, zr = .45, 3.75, 4.15, 7.45, 7.85            # plinth, ground ceiling, first floor, its ceiling, roof

    # ---- ground
    C.box('Earth', -60, 60, -60, 60, -.6, -.06, 'lawnbed', 0); C.box('Road', -60, 60, -19, -12.5, -.1, -.03, 'road', 0)
    C.box('Kerb', -60, 60, -12.5, -12.3, -.1, .1, 'conc', .02)
    C.slabs('Drive', 'xy', 4.6, 10.4, -12.3, 9, -.02, 'dark', .6, .9, thick=.05, gap=.006, match='random')
    # ---- plinth, terrace and floating steps
    C.box('Plinth', -9.2, 4.4, -1.6, 10, -.1, z0 - .07, 'conc', .01); C.slabs('Terrace', 'xy', -9.3, 4.5, -1.7, 1.2, z0 - .045, 'floor', 1.15, 1.45, thick=.045, match='random')
    C.slabs('Lobby', 'xy', -.6, 2.6, 1.2, 2.4, z0 - .045, 'floor', 1.07, 1.3, thick=.045, match='random')
    for i in range(3):
        a = -1.75 - .48 * (2 - i) - .42; zt = .15 * (i + 1) - .02
        C.box('StepMass%d' % i, -.55, 2.55, a + .12, a + .42, -.05, zt - .07, 'conc', .004); C.box('Step%d' % i, -.75, 2.75, a, a + .5, zt - .07, zt, 'floor', .008)
        C.box('StepLED%d' % i, -.6, 2.6, a + .05, a + .065, zt - .085, zt - .072, 'led', 0)
    for i in range(7): C.box('Stone%d' % i, .1, 1.9, -4.1 - i * 1.18, -3.12 - i * 1.18, -.04, .05, 'floor', .01)      # stepping slabs from the road

    # ---- reflecting pool
    px0, px1, py0, py1 = -9, -1.6, -6.6, -3.3
    C.box('PoolBed', px0, px1, py0, py1, -.55, -.35, 'pool', 0)
    for n, a in dict(PoolA=(px0 - .3, px1 + .3, py0 - .3, py0), PoolB=(px0 - .3, px1 + .3, py1, py1 + .3), PoolC=(px0 - .3, px0, py0, py1), PoolD=(px1, px1 + .3, py0, py1)).items(): C.box(n, *a, -.5, .06, 'dark', .012)
    C.box('Water', px0 - .01, px1 + .01, py0 - .01, py1 + .01, -.36, .015, 'water', 0)

    # ---- ground floor: glass living room on the left, marble portal in the middle, open garage on the right
    lx0, lx1, ly0, ly1 = -8.8, -.6, .6, 8.6
    C.slabs('LivFloor', 'xy', lx0, lx1, .5, ly1, z0 - .045, 'floor', 1.17, 1.35, thick=.046, match='random')
    C.box('LivBack', lx0 - .25, lx1 + .2, ly1, ly1 + .25, z0, z1, 'plaster'); C.box('LivSide', lx0 - .25, lx0, ly0 + 4, ly1, z0, z1, 'plaster'); C.box('LivSide2', lx1, lx1 + .2, ly0, 6.2, z0, z1, 'plaster'); C.box('LivSide3', lx1, lx1 + .2, 7.5, ly1, z0, z1, 'plaster'); C.box('LivSide4', lx1, lx1 + .2, 6.19, 7.51, z0 + 2.6, z1, 'plaster', 0)
    C.box('LivCeil', lx0, lx1, ly0, ly1, z1 - .12, z1, 'ceil')
    C.slabs('TVwall', 'xz', -6.9, -2.7, z0, z1 - .12, ly1 - .02, 'tv', 1.05, 3.2, face=-1, thick=.03)
    for x in (-6.97, -2.63): C.box('TVled%g' % x, x - .01, x + .01, ly1 - .05, ly1 - .02, z0, z1 - .12, 'led', 0)
    C.box('Console', -6.2, -3.4, ly1 - .5, ly1 - .05, z0 + .3, z0 + .55, 'wood')
    mull(C, 'LG', lx0, lx1, ly0, z0, z1 - .1, 5); mull(C, 'LS', ly0, ly0 + 4, lx0 - .1, z0, z1 - .1, 2, 'y')
    C.curtain('CurL', lx0 + .15, lx0 + 1.5, ly0 + .35, z0 + .02, z1 - .14, 'sheer'); C.curtain('CurR', lx1 - 1.3, lx1 - .1, ly0 + .35, z0 + .02, z1 - .14, 'sheer')
    sofa(C, -4.8, 3.2, 3.0, 0, z0); C.place('modern_arm_chair_01', (-7.3, 5.2, z0), 80); C.place('modern_arm_chair_01', (-2.3, 5.2, z0), -80); C.place('modern_coffee_table_01', (-4.8, 5.2, z0), 0)
    C.place('Chandelier_03', (-4.8, 4.6, z1 - 1.3), 0, height=1.15); C.plant(-8.1, 7.6, z0, 2.2, mat='dark'); C.place('ceramic_vase_02', (-3.9, ly1 - .28, z0 + .55), 0)
    for x in (-7.6, -5.7, -3.8, -1.7):
        for y in (1.9, 7.4): down(C, x, y, z1 - .12, 55 if dusk else 30)
    C.area((-4.8, 4.6, z1 - .16), (0, 0, -1), 5, 4, 150 if dusk else 60)
    # portal: a deep frame of book-matched stone round the door
    ex0, ex1, ey = -.4, 2.4, 2.4
    C.box('PortalCore', 2.4, 4.45, -.2, 9, -.05, 8.75, 'conc', 0)
    C.slabs('TowerF', 'xz', 2.38, 4.47, 0, 8.8, -.2, 'stone', 1.045, 2.2, face=-1, thick=.03); C.slabs('TowerL', 'yz', -.23, 3, z0, 8.8, 2.4, 'stone', 1.07, 2.1, face=-1, thick=.03); C.slabs('TowerR', 'yz', -.23, 9, 0, 8.8, 4.45, 'stone', 1.15, 2.2, thick=.03)
    C.box('TowerCap', 2.34, 4.51, -.27, 9, 8.8, 8.86, 'dark', .005)
    C.leaf = entrance(C)
    for x in (0, 1.9): down(C, x, 1.2, z1 - .01, 60 if dusk else 25)
    C.box('PorchSoffit', -.6, 2.4, -1.5, ey, z1, z1 + .04, 'wood', 0)
    C.place('potted_plant_01', (-.25, 1.75, z0), 40, 1.1)
    # garage
    C.box('GarBack', 4.45, 10.6, 8.6, 8.85, 0, z1, 'plaster'); C.box('GarSide', 10.4, 10.65, 1, 8.85, 0, z1, 'plaster'); C.slabs('GarFloor', 'xy', 4.48, 10.4, .8, 8.6, -.01, 'pave', .6, .6, thick=.045, match='random')
    C.box('GarCol', 10.3, 10.65, -1.1, -.75, 0, z1, 'conc', .01)
    for y in (2.2, 5.6):
        for x in (5.8, 7.5, 9.2): down(C, x, y, z1 - .02, 45 if dusk else 25)
    C.box('GarCeil', 4.45, 10.65, -.9, 8.85, z1 - .02, z1, 'wood', 0); C.place('covered_car', (7.5, 4.2, .035), 0)

    # ---- first floor: a white frame that floats over the garden, a slatted box on the right
    fx0, fx1, fy = -9.6, 2.36, -1.9
    C.box('Slab1', fx0, fx1, fy, 9, z1 + .04, z2, 'plaster', .012); C.box('Roof1', fx0, fx1, fy, 9, z3, zr, 'plaster', .012)
    C.box('FrameL', fx0, fx0 + .38, fy, 9, z2 - .01, z3 + .01, 'plaster', .01); C.box('FrameR', fx1 - .3, fx1, fy, 9, z2 - .01, z3 + .01, 'plaster', .01)
    C.box('Soffit1', fx0 + .4, fx1 - .32, fy + .06, 9, z3 - .05, z3, 'wood', 0); C.box('Soffit0', fx0 + .1, -.6, fy + .1, ly0, z1 - .01, z1 + .04, 'wood', 0)
    C.box('BackWall1', fx0, fx1, 8.7, 9, z2, z3, 'plaster', 0)
    C.slabs('BalFloor', 'xy', fx0 + .38, fx1 - .3, fy + .1, 1.2, z2 - .02, 'floor', 1.1, 1.05, thick=.04, match='random'); C.box('RoomFloor1', fx0 + .38, fx1 - .3, 1.2, 8.7, z2, z2 + .02, 'wood', 0)
    mull(C, 'UG', fx0 + .38, -2.4, 1.2, z2, z3 - .05, 4); C.slabs('UpStone', 'xz', -2.4, fx1 - .3, z2, z3 - .05, 1.22, 'stone', 1.1, 1.65, face=-1, thick=.03)
    C.box('Part1', -2.4, -2.2, 1.25, 8.7, z2, z3, 'plaster', 0)
    C.curtain('CurU1', fx0 + .5, fx0 + 2.4, 1.6, z2 + .02, z3 - .08, 'sheer'); C.curtain('CurU2', -4.4, -2.5, 1.6, z2 + .02, z3 - .08, 'sheer')
    C.box('BedHead', -7.6, -4.4, 8.2, 8.68, z2, z2 + 1.5, 'wood'); C.area((-6, 4.8, z3 - .1), (0, 0, -1), 5, 4, 110 if dusk else 40); C.place('modern_ceiling_lamp_01', (-6, 4.4, z3 - 1.0), 0)
    glassrail(C, 'Rail', fx0 + .4, fx1 - .32, fy + .12, z2)
    for x in (-8.4, -6.2, -4, -1.8, .4): down(C, x, -.4, z3 - .055, 40 if dusk else 20); down(C, x, -.9, z1 - .012, 45 if dusk else 20)
    C.box('LEDu', fx0 + .4, fx1 - .32, fy + .075, fy + .09, z3 - .062, z3 - .052, 'led', 0)
    C.place('outdoor_table_chair_set_01', (-.6, -.3, z2 + .02), 30); C.place('potted_plant_01', (1.5, .6, z2 + .02), 0, 1.2)
    # right box with vertical wood fins
    rx0, rx1, ry = 4.5, 10.9, -1.2
    C.box('SlabR', rx0, rx1, ry, 9, z1, z2 - .05, 'plaster', .012); C.box('RoofR', rx0, rx1, ry, 9, z3 - .4, z3, 'plaster', .012); C.box('SideR', rx1 - .3, rx1, ry, 9, z2 - .06, z3 - .39, 'plaster', .01); C.box('BackR', rx0, rx1, 8.7, 9, z2 - .06, z3 - .39, 'plaster', 0)
    mull(C, 'RG', rx0, rx1 - .3, ry + .9, z2 - .05, z3 - .4, 4); C.curtain('CurRR', rx0 + .1, rx1 - .4, ry + 1.4, z2, z3 - .42, 'sheer'); C.area((7.6, 3.6, z3 - .5), (0, 0, -1), 4, 3, 130 if dusk else 40)
    n = 34
    for i in range(n): x = rx0 + .08 + i * (rx1 - .42 - rx0) / (n - 1); C.box('Fin%d' % i, x - .022, x + .022, ry + .05, ry + .25, z2 - .05, z3 - .4, 'woodv', .004)
    # roof: parapet glass, pergola
    glassrail(C, 'RoofRail', fx0 + .2, fx1 - .1, fy + .5, zr, h=.95)
    for i in range(9): C.box('Perg%d' % i, -8.6 + i * .75, -8.5 + i * .75, 2, 7, zr + 2.5, zr + 2.68, 'wood', .006)
    for x in (-8.7, -2.4):
        for y in (2.1, 6.9): C.box('PergP%g%g' % (x, y), x - .06, x + .06, y - .06, y + .06, zr, zr + 2.5, 'black', .004)

    # ---- garden
    for x in (-15.5, 14.5): C.box('SideWall%g' % x, x - .1, x + .1, -12.2, 14, -.1, 1.9, 'plaster', .01)
    C.box('BackWall', -15.5, 14.5, 14, 14.2, -.1, 2.4, 'plaster', .01)
    for a, b in ((-15.4, -1.2), (3.0, 4.4), (10.7, 14.4)):
        C.box('FrontWall%g' % a, a, b, -12.2, -12.0, -.1, .45, 'conc', .012); C.slabs('FrontStone%g' % a, 'xz', a, b, 0, .44, -12.2, 'stone', 1.2, .44, face=-1, thick=.03, match='random'); C.box('FrontCap%g' % a, a - .03, b + .03, -12.26, -11.96, .45, .5, 'dark', .008)
    # the gate: stone posts with lamps, two leaves of upright wood strips in a black frame, brass handles
    C.gate = ([], [])
    for k, (px, hx) in enumerate(((-1.4, -.98), (2.78, 2.78))):
        C.box('PostC%d' % k, px, px + .42, -12.32, -11.9, -.1, 2.25, 'conc', 0)
        C.slabs('PostF%d' % k, 'xz', px - .03, px + .45, 0, 2.25, -12.32, 'stone', .48, 1.13, face=-1, thick=.03); C.slabs('PostB%d' % k, 'xz', px - .03, px + .45, 0, 2.25, -11.9, 'stone', .48, 1.13, thick=.03)
        C.slabs('PostL%d' % k, 'yz', -12.32, -11.9, 0, 2.25, px, 'stone', .42, 1.13, face=-1, thick=.03); C.slabs('PostR%d' % k, 'yz', -12.32, -11.9, 0, 2.25, px + .42, 'stone', .42, 1.13, thick=.03)
        C.box('PostT%d' % k, px - .07, px + .49, -12.39, -11.83, 2.25, 2.31, 'dark', .006); C.box('PostG%d' % k, px + .09, px + .33, -12.23, -11.99, 2.31, 2.55, 'opal', .012); C.box('PostH%d' % k, px + .07, px + .35, -12.25, -11.97, 2.55, 2.57, 'black', .004)
        g = C.gate[k]; a, b = (hx + .03, .885) if k == 0 else (.915, hx - .03)
        for n, q in dict(A=(a, a + .05, .06, 1.95), B=(b - .05, b, .06, 1.95), C=(a, b, .06, .11), D=(a, b, 1.9, 1.95)).items(): g.append(C.box('GF%d%s' % (k, n), q[0], q[1], -12.14, -12.08, q[2], q[3], 'black', .003))
        n = 13; w = (b - a - .1) / n
        for i in range(n): g.append(C.box('GS%d_%d' % (k, i), a + .05 + i * w + .012, a + .05 + (i + 1) * w - .012, -12.125, -12.095, .1, 1.91, 'woodv', .004))
        g.append(C.cyl('GH%d' % k, ((b - .13) if k == 0 else (a + .13), -12.2, 1.05), .014, .7, 'brass')); g += [C.cyl('GHp%d%d' % (k, q), ((b - .13) if k == 0 else (a + .13), -12.17, 1.05 + q * .28), .009, .07, 'brass', 24, 'y') for q in (-1, 1)]
        if dusk: C.spot((px + .21 , -12.75, .03), (0, .14, 1), 60, 50)
    C.slabs('GateF', 'xy', -.95, 2.75, -12.3, -11.3, -.03, 'floor', .92, 1.0, thick=.05, match='random')
    lawn = [(-15.3, -.1, -11.9, -7.0), (-15.3, -9.4, -7.0, 12), (2.1, 4.5, -11.9, -2.6), (-1.2, -.1, -7, -3), (1.95, 2.1, -11.2, -7), (10.5, 14.4, -11.9, 4)]
    C.lawn(lawn)
    for x, y0_, y1_ in ((-14.7, -11.4, 9), (13.9, -11.4, 9)):
        for i in range(int((y1_ - y0_) / .55)): C.place('shrub_02', (x + .25 * (i % 2), y0_ + i * .55, 0), i * 83, .62 + .12 * (i % 3), part=i)
    for i in range(9): C.place('jacaranda_tree' if i % 3 == 0 else 'island_tree_02', (-36 + i * 9, 30 + 5 * (i % 2), 0), i * 47, height=11 + 2 * (i % 3))
    for i in range(22): C.place('shrub_02', (-14.9 + (i % 11) * 1.05 * .55, -11.4 + (i // 11) * .5, 0), i * 57, .32 + .1 * (i % 3), part=i)
    for i in range(16): C.place('shrub_04', (3.0 + .25 * (i % 5), -11.2 + i * .53, 0), i * 77, 1.1, part=i); C.place('fern_02', (-9.9 - .35 * (i % 3), -5.8 + i * .55, 0), i * 61, .8, part=i)
    for i in range(14): C.place('anthurium_botany_01', (11.0 + .4 * (i % 3), -8 + i * .75, 0), i * 41, 1.2, part=i)
    C.place('island_tree_01', (-13.2, -1.5, 0), 40, height=9.5); C.place('tree_small_02', (12.6, -4.5, 0), 0, height=6.2); C.place('island_tree_02', (-11.8, 11, 0), 120, height=11)
    C.place('jacaranda_tree', (13, 19, 0), 60, height=17); C.place('jacaranda_tree', (-6, 26, 0), 200, height=19); C.place('jacaranda_tree', (-28, 20, 0), 10, height=17); C.place('jacaranda_tree', (30, 22, 0), 130, height=16); C.place('island_tree_02', (20, 6, 0), 20, height=9)
    C.place('island_tree_01', (-22, -2, 0), 170, height=10)
    C.horizon(0, 0, 44, 34)
    if dusk:
        for x, y, z in ((-13.2, -2.6, .1), (12.4, -5.6, .1), (-11.4, -8, .1)): C.spot((x, y, z), (0, .25, 1), 260, 75)
        for x in (2.8, 4.1): C.spot((x, -.75, .06), (0, .1, 1), 150, 26)
        for i in range(5): C.spot((-8.4 + i * 1.5, py1 - .05, -.25), (0, -1, -.05), 26, 110, (.75, .95, 1))
        for i in range(6): C.cyl('Bol%d' % i, (2.45, -3.6 - i * 1.4, .25), .035, .5, 'black', 24); C.cyl('BolL%d' % i, (2.45, -3.6 - i * 1.4, .46), .036, .03, 'lamp', 24)
        C.sky('belfast_sunset_puresky', 200, .42)
    else:
        C.sky('kloofendal_48d_partly_cloudy_puresky', 215, .55); C.sun((.55, .75, -.62), 3.4)

    ex = 1.0 if dusk else .75
    C.view('hero', (-9.5, -17.5, 1.55), (-.4, 0, 3.55), 25, 9, exposure=ex); C.view('front', (.9, -20.5, 1.6), (.7, 0, 3.9), 27, 9, exposure=ex)
    C.view('entry', (-2.6, -6.6, 1.5), (1.9, 1.5, 2.7), 24, 6, exposure=ex); C.view('pool', (-11.4, -8.2, .75), (-2.5, .5, 2.9), 26, 5, exposure=ex)
    C.view('stone', (.9, -3.9, 1.6), (3.3, -.2, 2.5), 35, 2.8, exposure=ex); C.view('pano', (-.4, -8.0, 1.6), (1.2, 0, 1.6), pano=True, exposure=ex)
    return C


def slab(C, stone):
    a, size, pol, *vs = STONES[stone]; C.pbr('stone', a, size, polish=pol, **(dict(val=vs[0], sat=vs[1]) if vs else {}))


def down(C, x, y, z, w):
    C.cyl('dl', (x, y, z + .004), .045, .012, 'lamp', 24); C.torus('dr', (x, y, z), .052, .007, 'black', 32); C.spot((x, y, z - .02), (0, 0, -1), w, 72)


def mull(C, n, a0, a1, at, z0, z1, k, axis='x'):
    """slim black frames with real panes; axis 'y' = a side wall"""
    B = (lambda nm, u0, u1, d0, d1, c0, c1, m, b=.003: C.box(nm, u0, u1, at + d0, at + d1, c0, c1, m, b)) if axis == 'x' else (lambda nm, u0, u1, d0, d1, c0, c1, m, b=.003: C.box(nm, at + d0, at + d1, u0, u1, c0, c1, m, b))
    B(n + 't', a0, a1, -.05, .05, z1 - .06, z1, 'black'); B(n + 'b', a0, a1, -.05, .05, z0, z0 + .05, 'black')
    for i in range(k + 1): u = a0 + (a1 - a0) * i / k; B('%sm%d' % (n, i), max(a0, u - .025), min(a1, u + .025) if u < a1 else a1, -.05, .05, z0, z1, 'black') if a0 < u < a1 else B('%sm%d' % (n, i), u if u == a0 else u - .05, u + .05 if u == a0 else u, -.05, .05, z0, z1, 'black')
    for i in range(k): B('%sg%d' % (n, i), a0 + (a1 - a0) * i / k + .02, a0 + (a1 - a0) * (i + 1) / k - .02, -.002, .002, z0 + .04, z1 - .05, 'glass', 0)


def glassrail(C, n, x0, x1, y, z, h=1.05):
    k = max(1, round((x1 - x0) / 1.5)); w = (x1 - x0) / k
    for i in range(k): C.box('%sg%d' % (n, i), x0 + i * w + .01, x0 + (i + 1) * w - .01, y, y + .012, z + .02, z + h, 'glass', .002)
    C.box(n + 'shoe', x0, x1, y - .03, y + .042, z, z + .09, 'black', .004); C.box(n + 'top', x0, x1, y - .015, y + .027, z + h, z + h + .02, 'brass', .004)
