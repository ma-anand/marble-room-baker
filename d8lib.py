# Design 8 room toolkit for Blender 4.5 (background mode).
# A room script builds geometry with these helpers, then calls R.finish(mode).
# Coordinates: metres, Blender Z-up, floor at z=0, room centred on the origin,
# width W along x, depth D along y. Walls: b (+y, "Main wall"), f (-y, "Wall behind you"),
# l (-x, "Left wall"), r (+x, "Right wall").
import bpy, bmesh, math, os, sys, json, time
import numpy as np
from mathutils import Vector, Matrix, Euler

UP = Vector((0, 0, 1))
INWARD = {'b': Vector((0, -1, 0)), 'f': Vector((0, 1, 0)), 'l': Vector((1, 0, 0)), 'r': Vector((-1, 0, 0))}
WALL_LABEL = {'b': 'Main wall', 'l': 'Left wall', 'r': 'Right wall', 'f': 'Wall behind you'}
WARM = (1.0, 0.74, 0.46)



# loose furniture and decor that the viewer's "no furniture" button hides (built-ins, fittings and lights stay)
import re as _re
KIT_RE = _re.compile(r'^(Base[BL]|Plinth[BL]|GrB|GrL|DrawerLineB|Top[BL]|Sink|Tap$|Spout|Splash|Hob|Burner|Hood|Duct|WallCab|WallLED|WCg|Canister|CanLid|Kettle|UtRail|Utensil|UtHead|Board|Ctr)')
FURN_RE = _re.compile(r'^(Sofa|SofaLeg|Pillow|Rug|Mat|OutRug|BedBase|BedPlinth|Headboard$|Mattress|Duvet|Throw|Cushion|TableTop|TableLeg|Board|Canister|CanLid|Kettle|Jar|Plate|Bowl|Utensil|UtHead|UtRail|Bottle|Soap|Tumbler|Brush|Roll|Towel$|Towel2|ToiletRoll|Books|KeyBowl|ScooterCover|SHandle|SMirror|SStand|SWheel|CarCover|Wheel|Chowki|Urli|HangPot|HangRope|RailPot|RailFlowers|HoseReel|HoseCore|Clock|Pic|ArtCanvas|ArtFrame|StairPic|DoorPic)')
class Room:
    def __init__(s, key, size, W, D, H, args, label=''):
        s.key, s.size, s.W, s.D, s.H, s.label = key, size, W, D, H, label
        s.work, s.hdr, s.models = args['work'], args['hdr'], args['models']
        os.makedirs(s.work, exist_ok=True)
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s.scn = bpy.context.scene
        s.M, s.surf, s.views, s.lamps, s.furn, s.nolm, s.emit = {}, [], {}, [], [], [], {}
        s.walls = {}
        s.live, s.live_objs, s.extra = [], [], {}
        s.arch_min = 0
        s.day_keep, s.day_only = [], []      # lamps lit in both bakes / only in the daytime bake
        s.base_materials()

    # ------------------------------------------------------------ materials
    def mat(s, name, col, rough=0.6, kind='std', metal=0.0):
        if name in s.M: return s.M[name]
        m = bpy.data.materials.new(name); m.use_nodes = True
        nt = m.node_tree; p = nt.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = (*col, 1)
        p.inputs['Roughness'].default_value = rough
        p.inputs['Metallic'].default_value = metal
        out = nt.nodes['Material Output']
        if kind == 'glass':
            t = nt.nodes.new('ShaderNodeBsdfTransparent'); nt.links.new(t.outputs[0], out.inputs[0])
        elif kind == 'sheer':
            t = nt.nodes.new('ShaderNodeBsdfTransparent'); tl = nt.nodes.new('ShaderNodeBsdfTranslucent')
            tl.inputs[0].default_value = (0.95, 0.93, 0.9, 1)
            a = nt.nodes.new('ShaderNodeMixShader'); a.inputs[0].default_value = 0.45
            nt.links.new(t.outputs[0], a.inputs[1]); nt.links.new(tl.outputs[0], a.inputs[2])
            b = nt.nodes.new('ShaderNodeMixShader'); b.inputs[0].default_value = 0.35
            nt.links.new(a.outputs[0], b.inputs[1]); nt.links.new(p.outputs[0], b.inputs[2])
            nt.links.new(b.outputs[0], out.inputs[0])
        s.M[name] = m
        return m

    def emitter(s, name, col, strength, day=0.0):
        """emissive material, glowing in the evening bake (and at `day` strength in the daytime bake)"""
        s.mat(name, (0.85, 0.85, 0.85), 0.5)
        s.emit[name] = (col, strength, day)
        return name

    def base_materials(s):
        s.mat('paint', (0.80, 0.77, 0.72), 0.85)
        s.mat('ceiling', (0.86, 0.85, 0.83), 0.9)
        s.mat('skirting', (0.85, 0.84, 0.82), 0.5)
        s.mat('walnut', (0.16, 0.10, 0.07), 0.5)
        s.mat('oak', (0.45, 0.32, 0.20), 0.5)
        s.mat('white_lam', (0.82, 0.81, 0.78), 0.35)
        s.mat('metal', (0.04, 0.04, 0.04), 0.35, metal=1.0)
        s.mat('steel', (0.6, 0.6, 0.6), 0.25, metal=1.0)
        s.mat('glass', (1, 1, 1), 0.0, kind='glass')
        s.mat('mirror', (0.9, 0.9, 0.9), 0.02, metal=1.0)
        s.mat('ceramic', (0.88, 0.88, 0.86), 0.08)
        s.mat('tv', (0.01, 0.01, 0.012), 0.15)
        s.mat('fabric', (0.60, 0.56, 0.50), 0.9)
        s.mat('fabric_white', (0.86, 0.85, 0.82), 0.9)
        s.mat('pillow', (0.55, 0.32, 0.20), 0.9)
        s.mat('pillow2', (0.30, 0.34, 0.27), 0.9)
        s.mat('rug', (0.62, 0.58, 0.50), 0.95)
        s.mat('curtain', (0.92, 0.90, 0.86), 0.9, kind='sheer')
        s.mat('art', (0.55, 0.47, 0.38), 0.8)
        s.mat('black', (0.03, 0.03, 0.03), 0.6)
        s.emitter('emit_cove', (1.0, 0.70, 0.40), 38)
        s.emitter('emit_led', (1.0, 0.72, 0.45), 40)
        s.emitter('emit_spot', (1.0, 0.85, 0.7), 30)
        s.emitter('emit_lamp', (1.0, 0.78, 0.5), 12)
        s.emitter('emit_win', (1.0, 0.74, 0.45), 3)
        s.emitter('emit_tvbl', (1.0, 0.64, 0.34), 55, day=22)     # LED strip behind a wall TV
        for i, c in enumerate(((0.42, 0.10, 0.08), (0.10, 0.20, 0.30), (0.78, 0.70, 0.55), (0.16, 0.26, 0.18), (0.80, 0.78, 0.74))):
            s.mat('book%d' % i, c, 0.7)
        s.mat('art2', (0.70, 0.64, 0.55), 0.8)
        s.mat('marigold', (0.95, 0.42, 0.04), 0.8)
        s.mat('terracotta', (0.55, 0.26, 0.14), 0.85)
        s.mat('marigold2', (0.98, 0.72, 0.08), 0.8)
        s.mat('leafg', (0.12, 0.32, 0.08), 0.7)
        s.mat('rangoli_r', (0.70, 0.08, 0.12), 0.9)
        s.mat('rangoli_w', (0.92, 0.90, 0.86), 0.9)
        s.mat('gold', (1.0, 0.76, 0.33), 0.25, metal=1.0)
        s.mat('brass', (0.72, 0.52, 0.2), 0.35, metal=1.0)
        s.mat('red_cloth', (0.42, 0.05, 0.05), 0.9)
        s.mat('live', (0.72, 0.71, 0.70), 0.4)
        s.mat('ground', (0.30, 0.33, 0.22), 0.95)
        s.mat('grass', (0.20, 0.28, 0.11), 0.95)
        s.mat('road', (0.16, 0.16, 0.16), 0.9)
        s.mat('kerb', (0.55, 0.54, 0.51), 0.85)
        s.mat('cover', (0.36, 0.37, 0.39), 0.75)
        s.mat('leaf', (0.10, 0.20, 0.07), 0.8)

    def stone(s, key, label, typ, albedo=0.72):
        """a surface the customer can change (stone, tile or paint)"""
        return s.mat('s_' + key, (albedo, albedo * 0.99, albedo * 0.97), 0.35)

    # ------------------------------------------------------------ mesh helpers
    def obj(s, name, bm, mats, group='arch'):
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free()
        ob = bpy.data.objects.new(name, me); s.scn.collection.objects.link(ob)
        for m in (mats if isinstance(mats, (list, tuple)) else [mats]):
            me.materials.append(s.M[m] if isinstance(m, str) else m)
        ob['lm'] = group
        for p in me.polygons: p.use_smooth = False
        return ob

    def box(s, name, x0, x1, y0, y1, z0, z1, m, bevel=0.0, seg=2, group='arch', rot=None, pivot=None, faces=None):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
        if faces is not None:
            bmesh.ops.delete(bm, geom=[f for f in bm.faces if not faces(f.normal)], context='FACES')
        if bevel > 0:
            bmesh.ops.bevel(bm, geom=list(bm.edges), offset=bevel, segments=seg, profile=0.5, affect='EDGES', clamp_overlap=True)
        if rot is not None:
            c = Vector(pivot) if pivot else Vector(((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2))
            R = Euler(rot).to_matrix().to_4x4()
            bmesh.ops.transform(bm, matrix=Matrix.Translation(c) @ R @ Matrix.Translation(-c), verts=bm.verts)
        return s.obj(name, bm, m, group)

    def boxes(s, name, items, group='arch'):
        """many plain boxes in one object: items = [(x0, x1, y0, y1, z0, z1, material)]"""
        mats = sorted({it[6] for it in items}); bm = bmesh.new()
        for x0, x1, y0, y1, z0, z1, m in items:
            g = bmesh.ops.create_cube(bm, size=1.0)
            for v in g['verts']:
                v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
            fs = {f for v in g['verts'] for f in v.link_faces}
            for f in fs: f.material_index = mats.index(m)
        return s.obj(name, bm, mats, group)

    def balls(s, name, items, seg=10, group='arch'):
        """many small spheres in one object: items = [(x, y, z, r, material)]"""
        mats = sorted({it[4] for it in items}); bm = bmesh.new()
        for x, y, z, r, m in items:
            g = bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=max(4, seg // 2), radius=r)
            for v in g['verts']: v.co += Vector((x, y, z))
            for f in {f for v in g['verts'] for f in v.link_faces}: f.material_index = mats.index(m)
        ob = s.obj(name, bm, mats, group)
        for p in ob.data.polygons: p.use_smooth = True
        return ob

    def tv_wall(s, name, cx, wall_y, sg, w, z0, z1, gap=0.05, power=26, day_power=9):
        """a wall-mounted TV with an LED strip behind it that throws a soft glow on the wall.
        wall_y: the wall face, sg: +1 if the wall is at +y (TV faces -y), -1 if at -y"""
        yb = wall_y - sg * gap; yf = yb - sg * 0.035
        s.box(name, cx - w / 2, cx + w / 2, min(yb, yf), max(yb, yf), z0, z1, 'tv', .004)
        s.box(name + 'Bracket', cx - 0.2, cx + 0.2, min(wall_y, yb), max(wall_y, yb), (z0 + z1) / 2 - 0.15, (z0 + z1) / 2 + 0.15, 'black', group='none')
        i, t = 0.05, 0.012                                       # LED strip: a ring on the back of the TV
        y0, y1 = sorted((yb, yb + sg * 0.004))
        s.boxes(name + 'LED', [(cx - w / 2 + i, cx + w / 2 - i, y0, y1, z1 - i - t, z1 - i, 'emit_tvbl'),
                               (cx - w / 2 + i, cx + w / 2 - i, y0, y1, z0 + i, z0 + i + t, 'emit_tvbl'),
                               (cx - w / 2 + i, cx - w / 2 + i + t, y0, y1, z0 + i, z1 - i, 'emit_tvbl'),
                               (cx + w / 2 - i - t, cx + w / 2 - i, y0, y1, z0 + i, z1 - i, 'emit_tvbl')], group='none')
        loc = (cx, yb + sg * 0.006, (z0 + z1) / 2); d = (0, sg, 0)
        s.lamp(name + '_bl', 'AREA', loc, power, (1.0, 0.66, 0.38), d, size=w * 0.85, size_y=(z1 - z0) * 0.8)
        s.day_only.append(s.lamp(name + '_bl_day', 'AREA', loc, day_power, (1.0, 0.66, 0.38), d, size=w * 0.85, size_y=(z1 - z0) * 0.8))

    def cyl(s, name, x, y, z0, z1, r, m, seg=32, bevel=0.0, group='arch', r2=None):
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=z1 - z0)
        for v in bm.verts: v.co += Vector((x, y, (z0 + z1) / 2))
        if bevel > 0:
            edges = [e for e in bm.edges if len(e.link_faces) == 2 and abs(e.link_faces[0].normal.dot(e.link_faces[1].normal)) < 0.5]
            bmesh.ops.bevel(bm, geom=edges, offset=bevel, segments=3, profile=0.5, affect='EDGES', clamp_overlap=True)
        ob = s.obj(name, bm, m, group)
        for p in ob.data.polygons: p.use_smooth = abs(p.normal.z) < 0.9
        return ob

    def ball(s, name, x, y, z, r, m, seg=24, group='arch'):
        bm = bmesh.new(); bmesh.ops.create_uvsphere(bm, u_segments=seg, v_segments=seg // 2, radius=r)
        for v in bm.verts: v.co += Vector((x, y, z))
        ob = s.obj(name, bm, m, group)
        for p in ob.data.polygons: p.use_smooth = True
        return ob

    def basin(s, name, x0, x1, y0, y1, ztop, depth, rim, m, group='arch'):
        """an open-top hollow box (sink / tub): outer walls + inner walls + bottom"""
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1.0)
        for v in bm.verts:
            v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), ztop - depth / 2 + v.co.z * depth))
        top = [f for f in bm.faces if f.normal.z > 0.5][0]
        r = bmesh.ops.inset_individual(bm, faces=[top], thickness=rim)
        bmesh.ops.translate(bm, vec=(0, 0, -(depth - 0.015)), verts=list(top.verts))
        return s.obj(name, bm, m, group)

    def disc(s, name, c, normal, r, m, thick=0.01, seg=48, group='arch'):
        """a round plate (mirror, clock) facing `normal`, centred at c"""
        bm = bmesh.new()
        bmesh.ops.create_cone(bm, cap_ends=True, cap_tris=False, segments=seg, radius1=r, radius2=r, depth=thick)
        q = Vector(normal).to_track_quat('Z', 'Y')
        bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ q.to_matrix().to_4x4(), verts=bm.verts)
        return s.obj(name, bm, m, group)

    def quad(s, name, pts, m, group='arch'):
        bm = bmesh.new(); vs = [bm.verts.new(p) for p in pts]; bm.faces.new(vs)
        return s.obj(name, bm, m, group)

    def lathe(s, name, prof, x, y, z0, m, seg=32, group='arch'):
        """a turned shape (pillar, dome, bell): prof = [(radius, height), ...] bottom to top"""
        bm = bmesh.new(); rings = []
        for r, z in prof:
            if r < 1e-5: rings.append([bm.verts.new((x, y, z0 + z))])
            else: rings.append([bm.verts.new((x + r * math.cos(2 * math.pi * k / seg), y + r * math.sin(2 * math.pi * k / seg), z0 + z)) for k in range(seg)])
        for a, b in zip(rings, rings[1:]):
            if len(a) == 1 and len(b) == 1: continue
            for k in range(seg):
                k1 = (k + 1) % seg
                if len(a) == 1: bm.faces.new((a[0], b[k1], b[k]))
                elif len(b) == 1: bm.faces.new((a[k], a[k1], b[0]))
                else: bm.faces.new((a[k], a[k1], b[k1], b[k]))
        bmesh.ops.remove_doubles(bm, verts=bm.verts, dist=1e-6)
        ob = s.obj(name, bm, m, group)
        s.smooth_sharp(ob)
        return ob

    def smooth_sharp(s, ob, deg=38):
        """smooth shading with sharp edges where faces meet at a clear angle"""
        bm = bmesh.new(); bm.from_mesh(ob.data)
        for f in bm.faces: f.smooth = True
        lim = math.cos(math.radians(deg))
        for e in bm.edges:
            if len(e.link_faces) == 2: e.smooth = e.link_faces[0].normal.dot(e.link_faces[1].normal) > lim
            else: e.smooth = False
        bm.to_mesh(ob.data); bm.free()

    def extrude_xz(s, name, pts, y0, y1, m, group='arch'):
        """a flat outline in the x-z plane (an arch, a panel) pulled from y0 to y1"""
        bm = bmesh.new()
        f = bm.faces.new([bm.verts.new((px, y0, pz)) for px, pz in pts])
        r = bmesh.ops.extrude_face_region(bm, geom=[f])
        bmesh.ops.translate(bm, vec=(0, y1 - y0, 0), verts=[e for e in r['geom'] if isinstance(e, bmesh.types.BMVert)])
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        return s.obj(name, bm, m, group)

    # ------------------------------------------------------------ live designer objects
    def live_proxy(s, kind, x, y, z0, z1, r, seg=40, nz=8):
        """A stand-in cylinder where the viewer builds an object the customer designs (pillar,
        railing pillar). It casts its shadow in the bake and catches the light the real object
        gets; it is baked into its own strip (lm_live) and left out of room.glb."""
        bm = bmesh.new()
        rows = [[bm.verts.new((x + r * math.cos(2 * math.pi * k / seg), y + r * math.sin(2 * math.pi * k / seg), z0 + (z1 - z0) * j / nz))
                 for k in range(seg + 1)] for j in range(nz + 1)]
        for j in range(nz):
            for k in range(seg): bm.faces.new((rows[j][k], rows[j][k + 1], rows[j + 1][k + 1], rows[j + 1][k]))
        i = len(s.live)
        ob = s.obj('Live_%s_%d' % (kind, i), bm, 'live', 'live')
        for p in ob.data.polygons: p.use_smooth = True
        ob['uvdone'] = 1; ob['live'] = i; ob['seg'] = seg; ob['nz'] = nz
        s.live.append({'i': i, 'kind': kind, 'x': round(x, 4), 'y': round(y, 4), 'z0': round(z0, 4), 'z1': round(z1, 4), 'r': r})
        s.live_objs.append(ob)
        return ob

    def live_uvs(s):
        """column i of the strip = proxy i, unrolled: u = angle around (from +x, counter-clockwise), v = height"""
        N = max(1, len(s.live)); pu, pv = 0.1, 0.03
        for ob in s.live_objs:
            me = ob.data; i = ob['live']; seg = ob['seg']
            uv = me.uv_layers.new(name='uv'); lm = me.uv_layers.new(name='lm')
            P = s.live[i]
            for p in me.polygons:
                # the polygon's corner order is (k, k+1, k+1 top, k top): use the face index for k, not atan2 (seam)
                k = p.index % seg
                for c, li in enumerate(p.loop_indices):
                    co = me.vertices[me.loops[li].vertex_index].co
                    kk = k + (1 if c in (1, 2) else 0)
                    a = kk / seg; h = (co.z - P['z0']) / max(1e-6, P['z1'] - P['z0'])
                    uv.data[li].uv = (a, h)
                    lm.data[li].uv = ((i + pu + (1 - 2 * pu) * a) / N, pv + (1 - 2 * pv) * h)
            me.uv_layers.active = lm
        return N

    # ------------------------------------------------------------ surfaces registry
    def register(s, ob, key, label, typ, hot, uvmode='box', origin=None, right=None, size=None):
        ob['surf'] = key
        s.surf.append({'k': key, 'label': label, 'type': typ, 'hot': list(hot), 'uv': uvmode,
                       'size': size, 'area': 0.0, 'obj': [ob.name]})
        ob['uvmode'] = uvmode
        if origin is not None: ob['uvo'] = list(origin)
        if right is not None: ob['uvr'] = list(right)
        return ob

    def virtual(s, key, label, typ, hot, area, size=None):
        """a surface the viewer builds itself (designer pillars, railing): no mesh in the room file"""
        s.surf.append({'k': key, 'label': label, 'type': typ, 'hot': list(hot), 'uv': 'live', 'size': size,
                       'area': round(area, 3), 'obj': [], 'virtual': 1})

    def add_to_surface(s, ob, key):
        for e in s.surf:
            if e['k'] == key: e['obj'].append(ob.name); ob['surf'] = key; ob['uvmode'] = 'box'

    # ------------------------------------------------------------ room shell
    def wall_frame(s, side):
        W, D = s.W, s.D
        n = INWARD[side]; r = (-n).cross(UP)
        o = {'b': (-W / 2, D / 2, 0), 'f': (W / 2, -D / 2, 0), 'l': (-W / 2, -D / 2, 0), 'r': (W / 2, D / 2, 0)}[side]
        L = W if side in 'bf' else D
        return Vector(o), r, n, L

    def wall(s, side, openings=(), surface=True, H=None):
        """A wall with holes. openings: dicts {u0,u1,z0,z1,kind:'window'|'door'|'hole', depth}"""
        H = H or s.H
        o, r, n, L = s.wall_frame(side)
        us = sorted({0.0, L} | {op['u0'] for op in openings} | {op['u1'] for op in openings})
        bm = bmesh.new(); uvq = []
        for i in range(len(us) - 1):
            a, b = us[i], us[i + 1]; mid = (a + b) / 2
            holes = sorted((op['z0'], op['z1']) for op in openings if op['u0'] < mid < op['u1'])
            cur = 0.0; iv = []
            for z0, z1 in holes:
                if z0 > cur + 1e-6: iv.append((cur, z0))
                cur = max(cur, z1)
            if cur < H - 1e-6: iv.append((cur, H))
            for z0, z1 in iv:
                pts = [(a, z0), (b, z0), (b, z1), (a, z1)]
                bm.faces.new([bm.verts.new(o + r * u + UP * z) for u, z in pts])
                uvq.append(pts)
        key = 'wall_' + side
        mname = ('s_' + key) if surface else 'paint'
        if surface: s.stone(key, WALL_LABEL[side], 'wall', 0.78)
        ob = s.obj('Wall_' + side, bm, mname)
        # metric uv: u along the wall from its left corner (seen from inside), v = height
        uvl = ob.data.uv_layers.new(name='uv')
        for p, pts in zip(ob.data.polygons, uvq):
            for li, (u, z) in zip(p.loop_indices, pts): uvl.data[li].uv = (u, z)
        ob['uvdone'] = 1
        # solid strip for the hotspot
        best = max(((us[i + 1] - us[i], (us[i] + us[i + 1]) / 2) for i in range(len(us) - 1)
                    if not any(op['u0'] < (us[i] + us[i + 1]) / 2 < op['u1'] for op in openings)), default=(L, L / 2))
        hot = o + r * best[1] + UP * min(1.6, H * 0.55) + n * 0.01
        if surface:
            s.register(ob, key, WALL_LABEL[side], 'wall', hot, 'done', size=[L, H])
        s.walls[side] = {'o': o, 'r': r, 'n': n, 'L': L, 'open': list(openings)}
        for k, op in enumerate(openings):
            s.opening(side, op, k)
        return ob

    def at(s, side, u, z, inset=0.0):
        """world point on a wall: u along it, z height, inset = metres into the room"""
        w = s.walls[side] if side in s.walls else dict(zip(('o', 'r', 'n', 'L'), s.wall_frame(side)))
        return w['o'] + w['r'] * u + UP * z + w['n'] * inset

    def opening(s, side, op, k):
        o, r, n, L = s.wall_frame(side)
        dep = op.get('depth', 0.2)
        P = lambda u, z, d=0.0: o + r * u + UP * z - n * d
        u0, u1, z0, z1 = op['u0'], op['u1'], op['z0'], op['z1']
        nm = '%s_%s%d' % (op['kind'], side, k)
        # reveals
        if z0 > 0.001:
            s.quad(nm + '_sill', [P(u0, z0), P(u0, z0, dep), P(u1, z0, dep), P(u1, z0)][::(1 if side in 'bl' else 1)], 'skirting')
        s.quad(nm + '_head', [P(u0, z1), P(u1, z1), P(u1, z1, dep), P(u0, z1, dep)], 'paint')
        s.quad(nm + '_jl', [P(u0, z0), P(u0, z1), P(u0, z1, dep), P(u0, z0, dep)], 'paint')
        s.quad(nm + '_jr', [P(u1, z0), P(u1, z0, dep), P(u1, z1, dep), P(u1, z1)], 'paint')
        for q in (nm + '_sill', nm + '_head', nm + '_jl', nm + '_jr'):
            ob = bpy.data.objects.get(q)
            if ob is None: continue
            # make the reveal face point into the opening/room
            c = sum((v.co for v in ob.data.vertices), Vector()) / 4
            mid = P((u0 + u1) / 2, (z0 + z1) / 2, dep / 2)
            if ob.data.polygons[0].normal.dot(mid - c) < 0: ob.data.flip_normals()
        fd = dep - 0.07
        def fbox(name, ua, ub, za, zb, m='metal'):
            a, b = P(ua, za, fd - 0.03), P(ub, zb, fd + 0.03)
            s.box(name, min(a.x, b.x), max(a.x, b.x), min(a.y, b.y), max(a.y, b.y), min(a.z, b.z), max(a.z, b.z), m, 0.004)
        if op['kind'] == 'window':
            fw = 0.05
            fbox(nm + '_fb', u0, u1, z0, z0 + fw); fbox(nm + '_ft', u0, u1, z1 - fw, z1)
            fbox(nm + '_fl', u0, u0 + fw, z0, z1); fbox(nm + '_fr', u1 - fw, u1, z0, z1)
            panes = op.get('panes', max(1, round((u1 - u0) / 0.95)))
            for i in range(1, panes):
                uu = u0 + (u1 - u0) * i / panes; fbox(nm + '_m%d' % i, uu - 0.025, uu + 0.025, z0, z1)
            if op.get('transom'):
                zt = op['transom']; fbox(nm + '_tr', u0, u1, zt - 0.025, zt + 0.025)
            g = s.quad(nm + '_glass', [P(u0, z0, fd), P(u1, z0, fd), P(u1, z1, fd), P(u0, z1, fd)], 'glass', group='none')
        elif op['kind'] == 'door':
            a, b = P(u0, 0, dep * 0.3), P(u1, z1, dep * 0.3 + 0.04)
            s.box(nm + '_leaf', min(a.x, b.x), max(a.x, b.x), min(a.y, b.y), max(a.y, b.y), 0, z1, op.get('mat', 'walnut'), 0.003)
            h = P(u0 + 0.09, 1.0, dep * 0.3 - 0.03); h2 = P(u0 + 0.11, 1.16, dep * 0.3 + 0.01)
            s.box(nm + '_handle', min(h.x, h2.x), max(h.x, h2.x), min(h.y, h2.y), max(h.y, h2.y), 1.0, 1.16, 'steel', 0.004)
            for nn, (ua, ub, za, zb) in (('l', (u0 - 0.05, u0, 0, z1 + 0.05)), ('r', (u1, u1 + 0.05, 0, z1 + 0.05)), ('t', (u0 - 0.05, u1 + 0.05, z1, z1 + 0.05))):
                a, b = P(ua, za, -0.012), P(ub, zb, 0.06)
                s.box(nm + '_j' + nn + 'x', min(a.x, b.x), max(a.x, b.x), min(a.y, b.y), max(a.y, b.y), za, zb, 'skirting', 0.003)
        elif op['kind'] == 'hole':
            # a passage: a short dim corridor behind it so it is not empty
            a, b = P(u0, z0, dep), P(u1, z1, dep + 1.6)
            x0, x1, y0, y1 = min(a.x, b.x), max(a.x, b.x), min(a.y, b.y), max(a.y, b.y)
            s.box(nm + '_corr', x0, x1, y0, y1, z0, z1, 'paint', 0, faces=lambda nn_: nn_.dot(n) < 0.5)
            bpy.data.objects[nm + '_corr'].data.flip_normals()

    def shell(s, openings=None, surfaces='blrf', skirting=True):
        openings = openings or {}
        W, D, H = s.W, s.D, s.H
        s.stone('floor', 'Floor', 'floor', 0.74)
        fl = s.quad('Floor', [(-W / 2, -D / 2, 0), (W / 2, -D / 2, 0), (W / 2, D / 2, 0), (-W / 2, D / 2, 0)], 's_floor')
        s.register(fl, 'floor', 'Floor', 'floor', (W * 0.18, -D * 0.12, 0.002), 'floor', size=[W, D])
        for sd in 'blrf':
            s.wall(sd, openings.get(sd, ()), surface=sd in surfaces)
        if skirting: s.skirting(openings)

    def skirting(s, openings, h=0.09, t=0.012, sides='blrf'):
        for sd in sides:
            o, r, n, L = s.wall_frame(sd)
            cuts = sorted((op['u0'] - (0.05 if op['kind'] == 'door' else 0), op['u1'] + (0.05 if op['kind'] == 'door' else 0))
                          for op in openings.get(sd, ()) if op['z0'] < 0.01)
            segs, cur = [], 0.0
            for a, b in cuts:
                if a > cur: segs.append((cur, a))
                cur = max(cur, b)
            if cur < L: segs.append((cur, L))
            for i, (a, b) in enumerate(segs):
                p0, p1 = o + r * a, o + r * b + n * t
                s.box('Skirt_%s%d' % (sd, i), min(p0.x, p1.x), max(p0.x, p1.x), min(p0.y, p1.y), max(p0.y, p1.y), 0, h, 'skirting', 0.002,
                      faces=lambda nn: nn.dot(-n) < 0.5)

    def ceiling(s, band=0.6, band_z=None, spots=(), cove=True, lip=0.06):
        """flat slab + optional dropped band ring with a cove LED and recessed spots"""
        W, D, H = s.W, s.D, s.H
        s.quad('Ceiling', [(-W / 2, -D / 2, H), (-W / 2, D / 2, H), (W / 2, D / 2, H), (W / 2, -D / 2, H)], 'ceiling')
        bz = band_z or H - 0.25
        s.band_z = bz if band > 0 else H
        if band > 0:
            IX, IY = W / 2 - band, D / 2 - band
            down = lambda nn: nn.z < 0.5
            s.box('Band_F', -W / 2, W / 2, -D / 2, -IY, bz, bz + 0.1, 'ceiling', .003, faces=down)
            s.box('Band_B', -W / 2, W / 2, IY, D / 2, bz, bz + 0.1, 'ceiling', .003, faces=down)
            s.box('Band_L', -W / 2, -IX, -IY, IY, bz, bz + 0.1, 'ceiling', .003, faces=down)
            s.box('Band_R', IX, W / 2, -IY, IY, bz, bz + 0.1, 'ceiling', .003, faces=down)
            if cove:
                z1 = bz + 0.1
                s.box('Lip_F', -IX, IX, -IY, -IY + .015, z1, z1 + lip, 'ceiling', .002)
                s.box('Lip_B', -IX, IX, IY - .015, IY, z1, z1 + lip, 'ceiling', .002)
                s.box('Lip_L', -IX, -IX + .015, -IY, IY, z1, z1 + lip, 'ceiling', .002)
                s.box('Lip_R', IX - .015, IX, -IY, IY, z1, z1 + lip, 'ceiling', .002)
                for nm, a in (('F', (-IX, IX, -IY - .06, -IY - .04)), ('B', (-IX, IX, IY + .04, IY + .06)),
                              ('L', (-IX - .06, -IX - .04, -IY, IY)), ('R', (IX + .04, IX + .06, -IY, IY))):
                    s.box('Cove_' + nm, a[0], a[1], a[2], a[3], z1, z1 + .008, 'emit_cove', group='none')
        for i, sp in enumerate(spots):
            s.spot(i, *sp)

    def spot(s, i, x, y, aim=(0, 0), power=40, cone=48, z=None):
        z = (z or s.band_z) - 0.001
        bm = bmesh.new(); bmesh.ops.create_circle(bm, cap_ends=True, radius=0.04, segments=20)
        for v in bm.verts: v.co = Vector((x + v.co.x, y + v.co.y, z))
        for f in bm.faces:
            if f.normal.z > 0: f.normal_flip()
        s.obj('Spot_%d' % i, bm, 'emit_spot', 'none')
        s.box('SpotRing_%d' % i, x - .05, x + .05, y - .05, y + .05, z - .003, z, 'metal', 0.0, group='none', faces=lambda nn: nn.z < -0.5)
        d = Vector((aim[0], aim[1], -1)).normalized()
        s.lamp('L_spot%d' % i, 'SPOT', (x, y, z - 0.02), power, (1.0, 0.80, 0.60), d, 0.025, cone)

    def lamp(s, name, kind, loc, energy, col, direction=None, size=0.05, cone=50, blend=0.75, size_y=None):
        ld = bpy.data.lights.new(name, kind); ld.energy = energy; ld.color = col
        if kind in ('POINT', 'SPOT'): ld.shadow_soft_size = size
        if kind == 'SPOT': ld.spot_size = math.radians(cone); ld.spot_blend = blend
        if kind == 'AREA':
            ld.size = size
            if size_y: ld.shape = 'RECTANGLE'; ld.size_y = size_y
        ob = bpy.data.objects.new(name, ld); ob.location = loc
        if direction is not None: ob.rotation_euler = Vector(direction).to_track_quat('-Z', 'Y').to_euler()
        s.scn.collection.objects.link(ob); s.lamps.append(ob)
        return ob

    def curtain(s, side, u0, u1, z1=None, inset=0.1, amp=0.035):
        z1 = z1 or (s.band_z - 0.03)
        o, r, n, L = s.wall_frame(side)
        bm = bmesh.new(); nu, nz = max(12, int((u1 - u0) / 0.012)), 2; rows = []
        for j in range(nz + 1):
            z = 0.015 + (z1 - 0.015) * j / nz; row = []
            for i in range(nu + 1):
                u = u0 + (u1 - u0) * i / nu
                p = o + r * u + UP * z + n * (inset + amp * math.sin(2 * math.pi * (u - u0) / 0.11))
                row.append(bm.verts.new(p))
            rows.append(row)
        for j in range(nz):
            for i in range(nu): bm.faces.new((rows[j][i], rows[j][i + 1], rows[j + 1][i + 1], rows[j + 1][i]))
        ob = s.obj('Curtain_%s_%d' % (side, int(u0 * 100)), bm, 'curtain')
        for p in ob.data.polygons: p.use_smooth = True
        return ob

    def rod(s, side, u0, u1, z, inset=0.1):
        a, b = s.at(side, u0, z - 0.01, inset - 0.02), s.at(side, u1, z + 0.01, inset + 0.02)
        s.box('Rod_%s' % side, min(a.x, b.x), max(a.x, b.x), min(a.y, b.y), max(a.y, b.y), z - 0.01, z + 0.01, 'metal', .003)

    # ------------------------------------------------------------ imported furniture (Poly Haven, CC0)
    def place(s, fname, loc, rz=0.0, sc=1.0, lm=True, name=None):
        before = set(bpy.data.objects); imgs0 = set(bpy.data.images)
        path = fname if os.path.isabs(fname) else os.path.join(s.models, fname)
        bpy.ops.import_scene.gltf(filepath=path)
        for img in set(bpy.data.images) - imgs0:            # keep the glb small
            if img.size[0] > 512: img.scale(512, 512)
        new = [o for o in bpy.data.objects if o not in before]
        for r in [o for o in new if o.parent is None]:
            r.matrix_world = Matrix.Translation(loc) @ Matrix.Rotation(math.radians(rz), 4, 'Z') @ Matrix.Scale(sc, 4) @ r.matrix_world
        bpy.context.view_layer.update()
        meshes = [o for o in new if o.type == 'MESH']
        base = name or os.path.splitext(os.path.basename(fname))[0]
        for k, o in enumerate(meshes):
            o.data = o.data.copy(); mw = o.matrix_world.copy(); o.parent = None; o.matrix_world = mw
            o.data.transform(o.matrix_world); o.matrix_world = Matrix.Identity(4)
            o.name = base + ('' if len(meshes) == 1 else '_%d' % k)
            o['lm'] = 'furn' if lm else 'none'
            (s.furn if lm else s.nolm).append(o)
        for o in new:
            if o.type != 'MESH': bpy.data.objects.remove(o)
        return meshes

    # ------------------------------------------------------------ cameras for the viewer
    def view(s, key, label, cam, target):
        s.views[key] = {'n': label, 'p': list(cam), 't': list(target)}

    # ------------------------------------------------------------ uv
    def metric_uvs(s):
        for o in s.scn.objects:
            if o.type != 'MESH' or o in s.furn or o in s.nolm or o.get('uvdone'): continue
            me = o.data
            uv = me.uv_layers.new(name='uv') if not me.uv_layers else me.uv_layers[0]
            mode = o.get('uvmode', 'box')
            for p in me.polygons:
                n = p.normal; ax = max(range(3), key=lambda i: abs(n[i]))
                for li in p.loop_indices:
                    co = me.vertices[me.loops[li].vertex_index].co
                    if mode == 'floor' or ax == 2: u, v = co.x, co.y
                    elif ax == 0: u, v = co.y, co.z
                    else: u, v = co.x, co.z
                    uv.data[li].uv = (u, v)

    def unwrap(s, objs, margin):
        if not objs: return
        for o in objs:
            me = o.data
            if not me.uv_layers: me.uv_layers.new(name='uv')
            if 'lm' not in me.uv_layers: me.uv_layers.new(name='lm')
            me.uv_layers[0].active_render = True
            me.uv_layers.active = me.uv_layers['lm']
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=margin, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
        bpy.ops.uv.select_all(action='SELECT'); bpy.ops.uv.average_islands_scale()
        bpy.ops.uv.pack_islands(rotate=True, margin=margin)
        bpy.ops.object.mode_set(mode='OBJECT')

    # ------------------------------------------------------------ sky + sun
    def sky(s, window_side, turn=25):
        img = bpy.data.images.load(s.hdr); w, h = img.size
        px = np.empty(w * h * 4, np.float32); img.pixels.foreach_get(px); px = px.reshape(h, w, 4).copy()
        lum = px[..., 0] * .2126 + px[..., 1] * .7152 + px[..., 2] * .0722
        r_, c_ = np.unravel_index(np.argmax(lum), lum.shape)
        u, v = (c_ + .5) / w, (r_ + .5) / h
        phi = (u - 0.5) * 2 * math.pi; el = (v - 0.5) * math.pi
        T = max(25.0, float(np.percentile(lum, 99.5)) * 3); mask = lum > T
        rows = (np.arange(h) + .5) / h
        dw = (2 * math.pi / w) * (math.pi / h) * np.cos((rows - .5) * math.pi)
        win = (slice(max(0, r_ - 40), r_ + 40), slice(max(0, c_ - 40), c_ + 40))
        skyc = np.median(px[win][..., :3][~mask[win]], axis=0)
        exc = np.where(mask[..., None], np.maximum(px[..., :3] - skyc, 0), 0)
        E = (exc * dw[:, None, None]).sum(axis=(0, 1)); px[mask, :3] = skyc
        img2 = bpy.data.images.new('sky_nosun', w, h, alpha=False, float_buffer=True); img2.pixels.foreach_set(px.ravel())
        out = os.path.join(s.work, 'sky_nosun.hdr'); img2.filepath_raw = out; img2.file_format = 'HDR'; img2.save()
        img2 = bpy.data.images.load(out)
        Ey = float(E[0] * .2126 + E[1] * .7152 + E[2] * .0722)
        n = INWARD[window_side]
        sun_az = math.atan2(-n.y, -n.x) - math.radians(turn)
        hdr_az = math.atan2(math.cos(el) * math.sin(phi), -math.cos(el) * math.cos(phi))
        s.world_rot = hdr_az - sun_az; s.sun_el = el
        world = bpy.data.worlds.new('W'); s.scn.world = world; world.use_nodes = True
        wn = world.node_tree; s.bg = wn.nodes['Background']
        tc = wn.nodes.new('ShaderNodeTexCoord'); mp = wn.nodes.new('ShaderNodeMapping'); s.env = wn.nodes.new('ShaderNodeTexEnvironment')
        s.env.image = img2; mp.inputs['Rotation'].default_value = (0, 0, s.world_rot)
        wn.links.new(tc.outputs['Generated'], mp.inputs['Vector']); wn.links.new(mp.outputs[0], s.env.inputs[0])
        s.night_rgb = wn.nodes.new('ShaderNodeRGB'); s.night_rgb.outputs[0].default_value = (0.010, 0.016, 0.034, 1)
        s.wn = wn
        d = Vector((math.cos(el) * math.cos(sun_az), math.cos(el) * math.sin(sun_az), math.sin(el)))
        sd = bpy.data.lights.new('Sun', 'SUN'); sd.energy = Ey; sd.color = tuple((E / max(E.max(), 1e-6)).tolist()); sd.angle = math.radians(1.2)
        s.sun = bpy.data.objects.new('Sun', sd); s.scn.collection.objects.link(s.sun)
        s.sun.rotation_euler = (-d).to_track_quat('-Z', 'Y').to_euler()
        s.day_lamps = []

    def spots_on_by_day(s):
        """small or inner rooms: keep the ceiling spots lit in the daytime bake too"""
        s.day_lamps = [o for o in s.lamps if o.name.startswith('L_spot')]
        s.day_emit = {'emit_spot'}

    def set_mode(s, m):
        day = m == 'day'
        s.wn.links.new((s.env if day else s.night_rgb).outputs[0], s.bg.inputs[0]); s.bg.inputs[1].default_value = 1.0
        for o in s.lamps:
            o.hide_render = (day and o not in s.day_lamps and o not in s.day_keep and o not in s.day_only) or (not day and o in s.day_only)
        s.sun.hide_render = not day
        for name, (col, st, dst) in s.emit.items():
            p = s.M[name].node_tree.nodes['Principled BSDF']
            on = (not day) or name in getattr(s, 'day_emit', ())
            p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = st if on else dst

    # ------------------------------------------------------------ render / bake
    def cycles(s, samples):
        s.scn.render.engine = 'CYCLES'; cy = s.scn.cycles
        cy.device = 'CPU'; cy.samples = samples; cy.use_denoising = True
        cy.max_bounces = 10; cy.diffuse_bounces = 5; cy.glossy_bounces = 3; cy.transparent_max_bounces = 12; cy.transmission_bounces = 4
        cy.caustics_reflective = False; cy.caustics_refractive = False; cy.sample_clamp_indirect = 8.0; cy.blur_glossy = 1.0
        s.scn.view_settings.view_transform = 'AgX'

    def preview(s, m, view=None, small=False):
        s.set_mode(m)
        v = s.views.get(view) or next(iter(s.views.values()))
        cam = bpy.data.objects.new('Cam', bpy.data.cameras.new('C')); cam.data.lens = 18; cam.data.sensor_width = 36
        s.scn.collection.objects.link(cam); s.scn.camera = cam
        cam.location = v['p']; cam.rotation_euler = (Vector(v['t']) - Vector(v['p'])).to_track_quat('-Z', 'Y').to_euler()
        s.scn.render.resolution_x, s.scn.render.resolution_y = (640, 360) if small else (960, 540)
        s.scn.render.filepath = os.path.join(s.work, 'preview_%s%s.png' % (m, '_' + view if view else '')); s.scn.render.image_settings.file_format = 'PNG'
        s.scn.view_settings.exposure = 0.8 if m == 'day' else 1.0
        bpy.ops.render.render(write_still=True)

    def bake_set(s, objs, img):
        for o in objs:
            for m in o.data.materials:
                nt = m.node_tree
                n = nt.nodes.get('LMBAKE') or nt.nodes.new('ShaderNodeTexImage'); n.name = 'LMBAKE'; n.image = img; nt.nodes.active = n
        bpy.ops.object.select_all(action='DESELECT')
        for o in objs: o.select_set(True)
        bpy.context.view_layer.objects.active = objs[0]
        bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, margin=12, use_clear=True)

    def denoise(s, img, path):
        raw = path.replace('.exr', '_raw.exr')
        img.filepath_raw = raw; img.file_format = 'OPEN_EXR'; img.save()
        sc = bpy.data.scenes.new('DN'); sc.render.engine = 'BLENDER_WORKBENCH'
        cam = bpy.data.objects.new('DNCam', bpy.data.cameras.new('DNCam')); sc.collection.objects.link(cam); sc.camera = cam
        sc.use_nodes = True; nt = sc.node_tree
        for n in list(nt.nodes): nt.nodes.remove(n)
        ni = nt.nodes.new('CompositorNodeImage'); ni.image = bpy.data.images.load(raw)
        dn = nt.nodes.new('CompositorNodeDenoise'); dn.use_hdr = True
        try: dn.prefilter = 'NONE'
        except Exception: pass
        co = nt.nodes.new('CompositorNodeComposite')
        nt.links.new(ni.outputs[0], dn.inputs['Image']); nt.links.new(dn.outputs[0], co.inputs[0])
        sc.render.resolution_x, sc.render.resolution_y = img.size; sc.render.resolution_percentage = 100
        sc.render.image_settings.file_format = 'OPEN_EXR'; sc.render.image_settings.color_depth = '32'
        sc.view_settings.view_transform = 'Standard'; sc.render.filepath = path
        bpy.ops.render.render(write_still=True, scene=sc.name)
        bpy.data.scenes.remove(sc)
        try: os.remove(raw)
        except OSError: pass

    def encode(s, path, png):
        im = bpy.data.images.load(path); w, h = im.size
        px = np.empty(w * h * 4, np.float32); im.pixels.foreach_get(px); px = np.maximum(px.reshape(h, w, 4)[..., :3], 0)
        mx = px.max(axis=2); valid = mx > 1e-6
        S = float(np.percentile(mx[valid], 99.9)) if valid.any() else 1.0
        out = np.ones((h, w, 4), np.float32); out[..., :3] = np.clip(px / S, 0, 1) ** (1 / 2.2)
        o = bpy.data.images.new(os.path.basename(png), w, h, alpha=False, float_buffer=False)
        o.colorspace_settings.name = 'Non-Color'; o.pixels.foreach_set(out.ravel()); o.filepath_raw = png; o.file_format = 'PNG'; o.save()
        return S

    def finish(s, mode, samples=64, arch_res=2048, furn_res=1024):
        """mode: preview_day | preview_night | bake | bake_day | bake_night"""
        arch_res = max(arch_res, s.arch_min)
        s.metric_uvs()
        # furniture and loose things: the viewer can hide them ("no furniture"), so the room is also baked without them (lm_arche_*)
        fobjs = [o for o in s.scn.objects if o.type == 'MESH' and (o in s.furn or o in s.nolm or FURN_RE.match(o.name))]
        for o in fobjs: o['furn'] = 1
        # lamp shades and glowing lamp bodies must not hide their own lamp: the light gets out and falls on the floor, grass and walls
        for o in s.scn.objects:
            if o.type == 'MESH' and any(sl.material and sl.material.name == 'emit_lamp' for sl in o.material_slots): o.visible_shadow = False
        if s.key in ('parking', 'house', 'balcony'):           # outdoors at night: a little moonlight, not black
            s.night_rgb.outputs[0].default_value = (0.035, 0.05, 0.09, 1)
        # the viewer puts its own basin and tap (catalogue models) in their place: bake without them, so the vanity top has no dark patch
        if s.key == 'bathroom':
            for o in s.scn.objects:
                if o.type == 'MESH' and o.name in ('Basin', 'Tap', 'Spout'): o['lm'] = 'none'; o.hide_render = True
        arch = [o for o in s.scn.objects if o.type == 'MESH' and o.get('lm') == 'arch']
        far = [o for o in s.scn.objects if o.type == 'MESH' and o.get('lm') == 'far']      # the street around an outdoor scene: its own light set
        s.unwrap(arch, 0.004); s.unwrap(s.furn, 0.006); s.unwrap(far, 0.004)
        live_n = s.live_uvs() if s.live_objs else 0
        # surface areas (m2) for quantities
        for e in s.surf:
            if e.get('virtual'): continue
            a = 0.0
            for nm in e['obj']:
                ob = bpy.data.objects[nm]
                a += sum(p.area for p in ob.data.polygons if (e['type'] not in ('floor', 'slab') or e.get('allfaces') or p.normal.z > 0.5))
            e['area'] = round(a, 3)
        s.cycles(samples)
        if mode.startswith('preview'):
            for m in (('day', 'night') if mode == 'preview_both' else (mode.split('_')[1],)):
                for k in s.views: s.preview(m, k, small=True)
            print('DONE', s.key, s.size, flush=True); return
        previews = mode.startswith('all')                 # all, all_day, all_night: bake (one half or both) + small previews
        if previews: mode = mode.replace('all', 'bake')
        bpy.ops.object.select_all(action='DESELECT')
        for o in s.live_objs: o.hide_set(True)          # the viewer builds these itself
        bpy.ops.export_scene.gltf(filepath=os.path.join(s.work, 'room.glb'), export_format='GLB', export_apply=True, export_texcoords=True,
                                  export_normals=True, export_materials='EXPORT', export_image_format='JPEG', export_jpeg_quality=85,
                                  export_extras=True, export_cameras=False, export_lights=False, export_yup=True, use_visible=True)
        for o in s.live_objs: o.hide_set(False)
        if mode == 'glb':
            print('GLB', s.key, s.size, len(arch), 'arch', len(s.furn), 'furn', live_n, 'live', [(e['k'], e['area']) for e in s.surf], flush=True); return
        only = mode.split('_')[1] if '_' in mode else None
        meta = {'room': s.key, 'size': s.size, 'label': s.label, 'W': s.W, 'D': s.D, 'H': s.H, 'band': getattr(s, 'band_z', s.H),
                'sun_elev': math.degrees(s.sun_el), 'world_rot': math.degrees(s.world_rot),
                'surfaces': s.surf, 'views': s.views, 'scale': {}, 'live': s.live, 'live_n': live_n, 'extra': s.extra}
        mp = os.path.join(s.work, 'meta.json')
        if only and os.path.exists(mp): meta['scale'] = json.load(open(mp)).get('scale', {})
        for m in ('day', 'night'):
            if only and m != only: continue
            s.set_mode(m)
            for grp, objs, res in (('arch', arch, arch_res), ('furn', s.furn, furn_res), ('live', s.live_objs, (min(4096, max(512, 64 * live_n)), 512)), ('far', far, min(arch_res, 2048))):
                if not objs: continue
                t = time.time()
                rw, rh = res if isinstance(res, tuple) else (res, res)
                img = bpy.data.images.new('LM_%s_%s' % (grp, m), rw, rh, alpha=False, float_buffer=True)
                s.bake_set(objs, img)
                exr = os.path.join(s.work, 'lm_%s_%s.exr' % (grp, m))
                s.denoise(img, exr)
                meta['scale']['%s_%s' % (grp, m)] = s.encode(exr, os.path.join(s.work, 'lm_%s_%s.png' % (grp, m)))
                print('BAKED %s %s %s %dx%dpx in %.0fs' % (s.key, grp, m, rw, rh, time.time() - t), flush=True)
                json.dump(meta, open(mp, 'w'), indent=1)
            # the same light with things taken out: furniture (empty room), and in the bathroom the vanity unit (wall-hung or pedestal basin)
            vobjs = [o for o in s.scn.objects if o.type == 'MESH' and s.key == 'bathroom' and o.name in ('VanityBody', 'VanityGroove', 'VanityTop', 'VanityLED')]
            # kitchen: the platform, cabinets, chimney and counter things taken out (the viewer builds other kitchen designs live)
            kobjs = [o for o in s.scn.objects if o.type == 'MESH' and s.key == 'kitchen' and KIT_RE.match(o.name)]
            for tag, gone in (('arche', fobjs), ('archv', vobjs), ('archk', kobjs)):
                if not (gone and arch): continue
                t = time.time(); was = [o.hide_render for o in gone]
                for o in gone: o.hide_render = True
                img = bpy.data.images.new('LM_%s_%s' % (tag, m), arch_res, arch_res, alpha=False, float_buffer=True)
                s.bake_set([o for o in arch if o not in gone], img)
                exr = os.path.join(s.work, 'lm_%s_%s.exr' % (tag, m))
                s.denoise(img, exr)
                meta['scale']['%s_%s' % (tag, m)] = s.encode(exr, os.path.join(s.work, 'lm_%s_%s.png' % (tag, m)))
                for o, w in zip(gone, was): o.hide_render = w
                print('BAKED %s %s %s in %.0fs' % (s.key, tag, m, time.time() - t), flush=True)
                json.dump(meta, open(mp, 'w'), indent=1)
        json.dump(meta, open(mp, 'w'), indent=1)
        if previews:
            s.scn.cycles.samples = 24
            for m in ('day', 'night'):
                if only and m != only: continue
                s.preview(m, None, small=True)
        print('DONE', s.key, s.size, flush=True)


def args():
    a = sys.argv[sys.argv.index('--') + 1:]
    # room size mode work hdr models [samples] [arch_res] [furn_res]
    ab = os.path.abspath
    return {'room': a[0], 'size': a[1], 'mode': a[2], 'work': ab(a[3]), 'hdr': ab(a[4]), 'models': ab(a[5]),
            'samples': int(a[6]) if len(a) > 6 else 64, 'arch_res': int(a[7]) if len(a) > 7 else 2048,
            'furn_res': int(a[8]) if len(a) > 8 else 1024}
