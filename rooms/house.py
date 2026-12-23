# Full house: the front of a G+1 house seen from the street. Road, footpath, compound wall with gate
# pillars and a sliding gate, parking with a covered car, walkway, lawn, porch with steps and two
# designer pillars, an elevation cladding fin, a first-floor balcony with a designer railing.
# Plot sizes: S 9 x 14, M 12 x 16, L 15 x 18 m (30x45, 40x55, 50x60 ft).
import math
from d8lib import Room
from balcony import railing
from parking import car

PLOTS = {'S': (9.0, 14.0, 5.0), 'M': (12.0, 16.0, 5.5), 'L': (15.0, 18.0, 6.0)}   # width, depth, front setback
ROAD0, ROAD1, PATH1 = -7.5, -1.5, 0.0      # local y: road, footpath, compound wall line


def build(a):
    PW, PD, SB = PLOTS[a['size']]
    yl_min, yl_max = ROAD0, PD + 0.23
    cy = (yl_min + yl_max) / 2
    W, D, H = PW + 16.0, yl_max - yl_min, 9.0
    R = Room('house', a['size'], W, D, H, a, 'Full house')
    R.arch_min = 4096
    Y = lambda yl: yl - cy                              # local y (0 = compound wall) -> scene y
    HW = PW - 1.6; hx0, hx1 = -HW / 2, HW / 2
    yH = Y(0.23 + SB); HD = PD - SB - 1.5
    zP, zF, zR = 0.45, 3.6, 6.75                        # plinth, first floor, roof
    PZ, PDp = HW * 0.42, 2.4
    pz0 = hx0 + 0.6; pz1 = pz0 + PZ; pzc = (pz0 + pz1) / 2
    fx0 = pz1 + 0.45; fx1 = fx0 + (1.0 if a['size'] == 'S' else 1.4)
    rx0, rx1 = fx1 + 0.4, hx1 - 0.35; rxc = (rx0 + rx1) / 2; ww = min(2.4, rx1 - rx0 - 0.3)
    yp = yH - PDp                                       # porch front

    # ---------------------------------------------------------------- street
    R.box('Road', -W / 2, W / 2, Y(ROAD0), Y(ROAD1), -0.1, -0.02, 'road', 0, faces=lambda n: n.z > 0.5)
    for i in range(int(W / 4.5)):
        x = -W / 2 + 1 + i * 4.5
        R.box('Dash%d' % i, x, x + 2.2, Y(-4.55), Y(-4.45), -0.019, -0.015, 'kerb', 0, faces=lambda n: n.z > 0.5)
    R.box('Kerb', -W / 2, W / 2, Y(ROAD1), Y(ROAD1 + 0.15), -0.02, 0.15, 'kerb', 0.01)
    R.box('Footpath', -W / 2, W / 2, Y(ROAD1 + 0.15), Y(PATH1), 0.0, 0.12, 'kerb', 0.005, faces=lambda n: n.z > 0.5)
    # street light on the footpath, left
    lx, ly = -PW / 2 + 0.6, Y(-0.9)
    R.cyl('PoleL', lx, ly, 0.12, 6.0, 0.06, 'metal', 16)
    R.box('PoleArm', lx, lx + 1.1, ly - 0.03, ly + 0.03, 5.9, 5.96, 'metal', 0.01)
    R.box('PoleHead', lx + 0.8, lx + 1.3, ly - 0.12, ly + 0.12, 5.82, 5.92, 'metal', 0.02)
    R.box('PoleLED', lx + 0.83, lx + 1.27, ly - 0.1, ly + 0.1, 5.815, 5.82, 'emit_lamp', 0, group='none')
    R.lamp('L_street', 'SPOT', (lx + 1.05, ly, 5.78), 900, (1.0, 0.8, 0.6), (0.15, 0.3, -1), 0.1, 110, 0.9)

    # ---------------------------------------------------------------- compound wall + gate
    pk0, pk1 = fx0 - 0.4, PW / 2 - 0.23                 # parking area x
    gw = 3.0 if a['size'] == 'S' else 3.6
    gc = (pk0 + pk1) / 2; gx0, gx1 = gc - gw / 2, gc + gw / 2
    R.stone('ecomp', 'Compound wall', 'wall')
    comp = []
    comp.append(R.box('CompF1', -PW / 2, gx0 - 0.45, Y(0), Y(0.23), 0.0, 1.5, 's_ecomp', 0.004, faces=lambda n: n.z < 0.5))
    if gx1 + 0.45 < PW / 2 - 0.01:
        comp.append(R.box('CompF2', gx1 + 0.45, PW / 2, Y(0), Y(0.23), 0.0, 1.5, 's_ecomp', 0.004, faces=lambda n: n.z < 0.5))
    for sx in (-1, 1):
        comp.append(R.box('CompS%d' % sx, min(sx * PW / 2, sx * (PW / 2 + 0.23)), max(sx * PW / 2, sx * (PW / 2 + 0.23)), Y(0), Y(PD + 0.23), 0.0, 1.5, 's_ecomp', 0.004, faces=lambda n: n.z < 0.5))
    R.register(comp[0], 'ecomp', 'Compound wall', 'wall', (-PW / 2 + 1.2, Y(-0.005), 0.8), 'box', size=[PW, 1.5])
    for c in comp[1:]: R.add_to_surface(c, 'ecomp')
    for i, (x0, x1) in enumerate([(-PW / 2 - 0.02, gx0 - 0.43)] + ([(gx1 + 0.43, PW / 2 + 0.02)] if gx1 + 0.45 < PW / 2 else [])):
        R.box('CompCap%d' % i, x0, x1, Y(-0.03), Y(0.26), 1.5, 1.56, 'kerb', 0.006)
    for sx in (-1, 1):
        R.box('CompCapS%d' % sx, min(sx * (PW / 2 - 0.02), sx * (PW / 2 + 0.25)), max(sx * (PW / 2 - 0.02), sx * (PW / 2 + 0.25)), Y(0), Y(PD + 0.23), 1.5, 1.56, 'kerb', 0.006)
    R.stone('egate', 'Gate pillars', 'wall')
    gp = []
    for i, x in enumerate((gx0 - 0.225, gx1 + 0.225)):
        gp.append(R.box('GatePil%d' % i, x - 0.225, x + 0.225, Y(-0.11), Y(0.34), 0.0, 1.85, 's_egate', 0.005))
        R.box('GateCap%d' % i, x - 0.27, x + 0.27, Y(-0.155), Y(0.385), 1.85, 1.93, 'kerb', 0.008)
        R.box('GateLamp%d' % i, x - 0.1, x + 0.1, Y(0.015), Y(0.215), 1.93, 2.18, 'emit_lamp', 0.02, group='none')
        R.box('GateLampTop%d' % i, x - 0.13, x + 0.13, Y(-0.015), Y(0.245), 2.18, 2.22, 'metal', 0.01)
        R.lamp('L_gate%d' % i, 'POINT', (x, Y(0.115), 2.05), 22, (1.0, 0.72, 0.42), size=0.08)
    R.register(gp[0], 'egate', 'Gate pillars', 'wall', (gx0 - 0.225, Y(-0.115), 1.2), 'box', size=[0.45, 1.85])
    R.add_to_surface(gp[1], 'egate')
    # sliding gate, pushed open behind the wall on the left
    gy = Y(0.36)
    lx0 = gx0 - gw * 0.85
    R.box('GateRailT', lx0, lx0 + gw, gy - 0.025, gy + 0.025, 1.52, 1.58, 'metal', 0.005)
    R.box('GateRailB', lx0, lx0 + gw, gy - 0.025, gy + 0.025, 0.06, 0.12, 'metal', 0.005)
    for i in range(int(gw / 0.12) + 1):
        x = lx0 + i * gw / int(gw / 0.12)
        R.box('GateBar%d' % i, x - 0.012, x + 0.012, gy - 0.012, gy + 0.012, 0.06, 1.58, 'metal', 0)

    # ---------------------------------------------------------------- yard
    R.stone('epark', 'Parking', 'floor')
    pk = R.box('Parking', pk0, pk1, Y(0.23), yH, -0.02, 0.0, 's_epark', 0, faces=lambda n: n.z > 0.5)
    R.register(pk, 'epark', 'Parking', 'floor', (pk1 - 0.8, Y(0.23 + SB * 0.3), 0.002), 'floor', size=[pk1 - pk0, SB])
    R.add_to_surface(R.box('GateSill', gx0, gx1, Y(-0.0), Y(0.23), -0.02, 0.0, 's_epark', 0, faces=lambda n: n.z > 0.5), 'epark')
    R.stone('epath', 'Walkway', 'floor')
    wk = R.box('Walk', pzc - 1.2, pk0, yp - 1.3, yp, -0.02, 0.0, 's_epath', 0, faces=lambda n: n.z > 0.5)
    R.register(wk, 'epath', 'Walkway', 'floor', (pk0 - 0.9, yp - 0.65, 0.002), 'floor', size=[pk0 - pzc + 1.2, 1.3])
    R.box('Lawn1', -PW / 2, pk0, Y(0.23), yp - 1.3, -0.03, -0.01, 'grass', 0, faces=lambda n: n.z > 0.5)
    R.box('Lawn2', -PW / 2, pz0, yp - 1.3, yH, -0.03, -0.01, 'grass', 0, faces=lambda n: n.z > 0.5)
    if pzc - 1.2 > pz0 + 0.05: R.box('Lawn3', pz0, pzc - 1.2, yp - 1.3, yp, -0.03, -0.01, 'grass', 0, faces=lambda n: n.z > 0.5)
    for sx in (-1, 1):
        a0, a1 = (hx1, PW / 2) if sx > 0 else (-PW / 2, hx0)
        R.box('Side%d' % sx, a0, a1, yH, Y(PD + 0.23), -0.02, 0.0, 'kerb', 0, faces=lambda n: n.z > 0.5)
        n0, n1 = (PW / 2 + 0.23, W / 2) if sx > 0 else (-W / 2, -PW / 2 - 0.23)
        R.box('Next%d' % sx, n0, n1, Y(0), Y(PD + 0.23), -0.03, -0.01, 'grass', 0, faces=lambda n: n.z > 0.5)
    for i, (x, yy) in enumerate(((-PW / 2 + 0.6, Y(0.9)), (-PW / 2 + 0.6, yp - 2.2), (pk0 - 0.5, Y(0.8)))):
        R.place('potted_plant_02.glb', (x, yy, 0), 40 * i, 1.4, lm=False)
    car(R, (pk0 + pk1) / 2 + (0.2 if a['size'] == 'S' else 0.5), Y(0.23 + SB / 2) + 0.1)

    # ---------------------------------------------------------------- house
    R.box('House', hx0, hx1, yH, yH + HD, 0.0, zR, 'paint', 0.0, faces=lambda n: n.y > -0.5 and n.z > -0.5)
    R.box('Plinth', hx0, hx1, yH - 0.02, yH, 0.0, zP, 'kerb', 0.004, faces=lambda n: n.y < 0.5)
    R.stone('efront', 'Front wall', 'wall')
    door = (pzc + 0.15, pzc + 1.2, zP, zP + 2.4)
    win_p = (pz0 + 0.35, pz0 + min(1.6, PZ * 0.32), zP + 0.75, zP + 2.15)
    win_g = (rxc - ww / 2, rxc + ww / 2, zP + 0.75, zP + 2.25)
    win_f = (rxc - ww / 2, rxc + ww / 2, zF + 0.9, zF + 2.4)
    glass_door = (pzc - 1.1, pzc + 1.1, zF + 0.02, zF + 2.4)
    holes = [door, win_p, win_g, win_f, glass_door]
    front = facade(R, 'Facade', hx0, hx1, yH, zP, zR, holes, 's_efront')
    R.register(front, 'efront', 'Front wall', 'wall', (rxc, yH - 0.01, zF + 0.4), 'done', size=[HW, zR - zP])
    par = R.box('Parapet', hx0, hx1, yH - 0.02, yH + 0.23, zR, zR + 0.9, 's_efront', 0.004)
    R.add_to_surface(par, 'efront')
    R.box('ParCap', hx0 - 0.03, hx1 + 0.03, yH - 0.05, yH + 0.26, zR + 0.9, zR + 0.96, 'kerb', 0.006)
    R.box('RoofBand', hx0 - 0.3, hx1 + 0.3, yH - 0.45, yH + 0.02, zR - 0.15, zR, 'paint', 0.006)
    R.box('FloorBand', fx1, hx1 + 0.3, yH - 0.45, yH + 0.02, zF - 0.15, zF, 'paint', 0.006)
    for nm, (x0, x1, z0, z1) in (('door', door), ('wp', win_p), ('wg', win_g), ('wf', win_f), ('gd', glass_door)):
        opening(R, nm, x0, x1, z0, z1, yH, door=nm == 'door', glassdoor=nm == 'gd')
        if nm in ('wg', 'wf', 'wp'):
            R.box('Chajja_' + nm, x0 - 0.2, x1 + 0.2, yH - 0.55, yH + 0.02, z1 + 0.22, z1 + 0.3, 'paint', 0.006)
    # elevation cladding fin
    R.stone('efeat', 'Elevation cladding', 'wall')
    fin = R.box('Fin', fx0, fx1, yH - 0.35, yH + 0.01, 0.0, zR + 1.25, 's_efeat', 0.006, faces=lambda n: n.y < 0.5 and n.z > -0.5)
    R.register(fin, 'efeat', 'Elevation cladding', 'wall', ((fx0 + fx1) / 2, yH - 0.36, 2.2), 'box', size=[fx1 - fx0, zR + 1.25])
    for i, x in enumerate((fx0 + 0.25, fx1 - 0.25)):
        R.lamp('L_fin%d' % i, 'SPOT', (x, yH - 0.6, 0.08), 70, (1.0, 0.75, 0.48), (0, 0.18, 1), 0.03, 22, 0.6)
    # porch: plinth floor, steps, roof slab (= balcony floor), pillars
    R.stone('eporch', 'Porch floor', 'floor')
    pf = R.box('PorchFloor', pz0, pz1, yp, yH, zP - 0.02, zP, 's_eporch', 0.0, faces=lambda n: n.z > 0.5)
    R.register(pf, 'eporch', 'Porch floor', 'floor', (pz0 + 0.5, yp + 0.6, zP + 0.002), 'floor', size=[PZ, PDp])
    R.box('PorchBase', pz0, pz1, yp, yH, 0.0, zP - 0.02, 'kerb', 0.004, faces=lambda n: n.z < 0.5)
    R.stone('esteps', 'Steps', 'floor'); R.stone('eriser', 'Step risers', 'wall')
    sw = 1.9; tr, rs = 0.32, zP / 3
    st, rr = [], []
    for k in (1, 2):
        y0 = yp - (2 - k) * tr
        R.box('StepMass%d' % k, pzc - sw / 2, pzc + sw / 2, y0 - tr, y0, 0.0, k * rs - 0.03, 'kerb', 0, faces=lambda n: n.z < 0.5 and n.y > -0.5)
        st.append(R.box('Step%d' % k, pzc - sw / 2 - 0.02, pzc + sw / 2 + 0.02, y0 - tr - 0.025, y0, k * rs - 0.03, k * rs, 's_esteps', 0.004))
        rr.append(R.quad('Riser%d' % k, [(pzc - sw / 2, y0 - tr - 0.002, (k - 1) * rs), (pzc + sw / 2, y0 - tr - 0.002, (k - 1) * rs), (pzc + sw / 2, y0 - tr - 0.002, k * rs - 0.03), (pzc - sw / 2, y0 - tr - 0.002, k * rs - 0.03)], 's_eriser'))
    rr.append(R.quad('Riser3', [(pzc - sw / 2, yp - 0.002, 2 * rs), (pzc + sw / 2, yp - 0.002, 2 * rs), (pzc + sw / 2, yp - 0.002, zP - 0.02), (pzc - sw / 2, yp - 0.002, zP - 0.02)], 's_eriser'))
    R.register(st[0], 'esteps', 'Steps', 'floor', (pzc + 0.5, yp - tr * 1.5, rs + 0.002), 'floor', size=[sw, tr])
    R.add_to_surface(st[1], 'esteps')
    R.register(rr[0], 'eriser', 'Step risers', 'wall', (pzc - 0.5, yp - 2 * tr - 0.004, rs * 0.5), 'box', size=[sw, rs])
    for q in rr[1:]: R.add_to_surface(q, 'eriser')
    R.box('PorchSlab', pz0 - 0.1, pz1 + 0.1, yp - 0.1, yH, zF - 0.17, zF, 'paint', 0.006)
    R.box('BalFloor', pz0, pz1, yp, yH, zF, zF + 0.01, 'kerb', 0.0, faces=lambda n: n.z > 0.5)
    for i, (sx, x) in enumerate(((1, pz0 + 0.3), (-1, pz1 - 0.3))):
        R.live_proxy('pil', x, yp + 0.3, zP, zF - 0.17, 0.2)
    R.extra['pillars'] = {'z0': zP, 'z1': zF - 0.17, 'cap': 'slab'}
    per = 4 * 0.38
    R.virtual('pillar', 'Porch pillars', 'slab', (pz1 - 0.3 - 0.12, yp + 0.08, 2.3), per * (zF - zP) * 2)
    R.virtual('pildes', 'Pillar design', 'slab', (pz1 - 0.3, yp + 0.07, 1.6), per * (zF - zP) * 2 * 0.3)
    R.virtual('pilbase', 'Pillar base and top', 'slab', (pz1 - 0.3 - 0.1, yp + 0.03, zP + 0.12), 1.2)
    for i, x in enumerate((pz0 + PZ * 0.3, pz1 - PZ * 0.3)): R.spot(i, x, yp + PDp * 0.5, (0, 0), 60, 70, z=zF - 0.17)
    # balcony on the porch roof: railing along the front, low side walls, a lamp
    R.stone('coping', 'Railing top and base', 'slab')
    parts, n = railing(R, pz0 + 0.12, pz1 - 0.12, yp + 0.115, zF)
    R.register(parts[0], 'coping', 'Railing top and base', 'slab', (pz0 + 0.6, yp - 0.03, zF + 1.045), 'box', size=[PZ, 0.28]); R.surf[-1]['allfaces'] = 1
    R.add_to_surface(parts[1], 'coping')
    for sx, x in ((0, pz0), (1, pz1)):
        R.box('BalSide%d' % sx, x - 0.12 if sx else x, x if sx else x + 0.12, yp, yH, zF, zF + 1.04, 'paint', 0.004)
    R.virtual('rail', 'Railing pillars', 'slab', (pzc + 0.4, yp + 0.05, zF + 0.55), n * 0.26 * 0.8)
    R.box('BalLamp', glass_door[1] + 0.25, glass_door[1] + 0.4, yH - 0.08, yH, zF + 1.9, zF + 2.15, 'emit_lamp', 0.01, group='none')
    R.lamp('L_bal', 'POINT', (glass_door[1] + 0.32, yH - 0.2, zF + 2.0), 30, (1.0, 0.72, 0.45), size=0.05)
    R.place('potted_plant_04.glb', (pz0 + 0.35, yH - 0.4, zP), 0, 1.3, lm=False)
    R.place('potted_plant_02.glb', (pz1 - 0.4, yH - 0.45, zF + 0.01), 60, 1.0, lm=False)

    R.sky('f', turn=35)
    R.extra['outdoor'] = 1
    R.extra['bounds'] = [-PW / 2 - 5.5, Y(ROAD0 + 0.3), PW / 2 + 5.5, yH - 0.3]
    R.extra['zmax'] = 11.0
    R.view('street', 'House from the street', (PW * 0.12, Y(-3.6), 1.65), (-0.6, yH + 2.0, 3.3))
    R.view('drone', 'From above', (PW * 0.3, Y(-6.8), 9.8), (0, yH, 2.4))
    R.view('gate', 'Main gate', (gc - 0.4, Y(-2.7), 1.6), (gc - 0.9, Y(0.2), 1.0))
    R.view('porch', 'Porch and steps', (pzc + 1.0, yp - 3.3, 1.65), (pzc - 0.2, yH - 0.4, 1.3))
    R.view('pillars', 'Porch pillars', (pz1 + 0.9, yp - 1.7, 1.45), (pz1 - 0.3, yp + 0.3, 1.9))
    R.view('balcony', 'Balcony railing', (pzc + 0.6, yp - 4.6, 2.9), (pzc, yp, zF + 0.6))
    R.view('park', 'Car parking', (gc + 1.2, Y(0.7), 1.65), (pk0 + 0.5, yH, 0.9))
    R.view('feature', 'Elevation cladding', ((fx0 + fx1) / 2 + 0.9, yH - 4.6, 1.7), ((fx0 + fx1) / 2, yH, 3.6))
    R.view('compound', 'Compound wall', (-PW / 2 + 1.6, Y(-2.4), 1.55), (-PW / 2 + 4.5, Y(0.1), 0.75))
    R.finish(a['mode'], a['samples'], a['arch_res'], a['furn_res'])


def bpy_obj(R, name):
    import bpy
    return bpy.data.objects[name]


def facade(R, name, x0, x1, y, z0, z1, holes, m):
    """a wall in the x-z plane at y, facing the street (-y), with rectangular holes; uv in metres"""
    import bmesh
    from mathutils import Vector
    xs = sorted({x0, x1} | {h[0] for h in holes} | {h[1] for h in holes})
    bm = bmesh.new(); uvq = []
    for i in range(len(xs) - 1):
        a, b = xs[i], xs[i + 1]; mid = (a + b) / 2
        hz = sorted((h[2], h[3]) for h in holes if h[0] < mid < h[1])
        cur = z0; iv = []
        for za, zb in hz:
            if za > cur + 1e-6: iv.append((cur, za))
            cur = max(cur, zb)
        if cur < z1 - 1e-6: iv.append((cur, z1))
        for za, zb in iv:
            pts = [(a, za), (b, za), (b, zb), (a, zb)]
            bm.faces.new([bm.verts.new((u, y, z)) for u, z in pts]); uvq.append(pts)
    ob = R.obj(name, bm, m)
    uvl = ob.data.uv_layers.new(name='uv')
    for p, pts in zip(ob.data.polygons, uvq):
        for li, (u, z) in zip(p.loop_indices, pts): uvl.data[li].uv = (u - x0, z)
    ob['uvdone'] = 1
    return ob


def opening(R, nm, x0, x1, z0, z1, y, door=False, glassdoor=False, dep=0.23):
    """reveals, frame, glass with a lit curtain behind it (glows in the evening), or a door leaf"""
    R.box(nm + '_rv', x0, x1, y, y + dep, z0, z1, 'paint', 0, faces=lambda n: abs(n.y) < 0.5)
    for o in [R.scn.objects[nm + '_rv']]: o.data.flip_normals()
    if door:
        R.box(nm + '_leaf', x0, x1, y + 0.08, y + 0.13, z0, z1, 'walnut', 0.004)
        R.box(nm + '_handle', x0 + 0.08, x0 + 0.1, y + 0.03, y + 0.08, z0 + 0.95, z0 + 1.25, 'brass', 0.004)
        return
    fw, fd = 0.05, y + 0.09
    for k, (a, b, c, d) in enumerate(((x0, x1, z0, z0 + fw), (x0, x1, z1 - fw, z1), (x0, x0 + fw, z0, z1), (x1 - fw, x1, z0, z1))):
        R.box('%s_f%d' % (nm, k), a, b, fd - 0.03, fd + 0.03, c, d, 'metal', 0.004)
    panes = max(2, round((x1 - x0) / 0.8))
    for i in range(1, panes):
        u = x0 + (x1 - x0) * i / panes
        R.box('%s_m%d' % (nm, i), u - 0.025, u + 0.025, fd - 0.03, fd + 0.03, z0, z1, 'metal', 0.004)
    if not glassdoor:
        R.box(nm + '_sill', x0 - 0.06, x1 + 0.06, y - 0.06, y + 0.02, z0 - 0.05, z0, 'kerb', 0.004)
    R.quad(nm + '_glass', [(x0, fd, z0), (x1, fd, z0), (x1, fd, z1), (x0, fd, z1)], 'glass', group='none')
    R.quad(nm + '_curtain', [(x0, y + 0.3, z0), (x1, y + 0.3, z0), (x1, y + 0.3, z1), (x0, y + 0.3, z1)], 'emit_win', group='none')
