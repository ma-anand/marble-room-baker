# Film-quality scene toolkit (Blender 4.5, Cycles). Every material is a scanned CC0 texture, every edge is
# bevelled, stone is laid slab by slab with real joints, and all light is path traced.
# Metres, Z up, the front of a house faces -y.
import bpy, bmesh, math, os, random, glob, json
from mathutils import Vector, Matrix

A = os.environ.get('ASSETS', 'assets')


class Cine:
    def __init__(s, light='day'):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        s.scn = bpy.context.scene; s.light = light; s.dusk = light == 'dusk'
        s.M = {}; s.lib = {}; s.views = {}; s.rnd = random.Random(7); s.missing = []
        s.src = bpy.data.collections.new('SRC')            # originals of placed models (never linked, so never rendered)

    # ------------------------------------------------------------ materials
    def _img(s, path, data=False):
        im = bpy.data.images.load(path, check_existing=True)
        if data: im.colorspace_settings.name = 'Non-Color'
        return im

    def plain(s, name, col, rough=0.5, metal=0.0, coat=0.0, emit=0.0, bump=0.0, bump_scale=60.0, trans=0.0):
        if name in s.M: return s.M[name]
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; p = nt.nodes['Principled BSDF']
        p.inputs['Base Color'].default_value = (*col, 1); p.inputs['Roughness'].default_value = rough
        p.inputs['Metallic'].default_value = metal; p.inputs['Coat Weight'].default_value = coat; p.inputs['Coat Roughness'].default_value = 0.05
        p.inputs['Transmission Weight'].default_value = trans
        if emit: p.inputs['Emission Color'].default_value = (*col, 1); p.inputs['Emission Strength'].default_value = emit
        if bump:
            c = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = bump_scale; n.inputs['Detail'].default_value = 6
            b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = bump; b.inputs['Distance'].default_value = 0.004
            nt.links.new(c.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal'])
        s.M[name] = m; return m

    def pbr(s, name, asset, size=2.0, polish=None, tint=None, normal=1.0, sat=1.0, val=1.0, coat=0.0, aniso=None, turn=0):
        """a scanned material from assets/tex/<asset>/ laid in metres (uv is in metres, one picture = size m).
        polish: roughness of a polished stone; faint smudges and a very slight waviness keep it from looking like plastic"""
        if name in s.M: return s.M[name]
        d = os.path.join(A, 'tex', asset)
        def f(*keys):
            for k in keys:
                h = [x for x in sorted(glob.glob(d + '/*')) if k in os.path.basename(x).lower() and x.lower().endswith(('.jpg', '.png'))]
                if h: return h[0]
        col = f('_color', '_diff', '_col')
        if not col: s.missing.append(asset); return s.plain(name, (0.6, 0.58, 0.55), polish or 0.6)
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links; p = nt.nodes['Principled BSDF']
        uv = nt.nodes.new('ShaderNodeUVMap'); uv.uv_map = 'uv'
        mp = nt.nodes.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / size,) * 3; mp.inputs['Rotation'].default_value = (0, 0, math.radians(turn)); L.new(uv.outputs[0], mp.inputs[0])
        def tex(path, data=False):
            t = nt.nodes.new('ShaderNodeTexImage'); t.image = s._img(path, data); L.new(mp.outputs[0], t.inputs[0]); return t
        out = tex(col).outputs[0]
        if sat != 1 or val != 1:
            h = nt.nodes.new('ShaderNodeHueSaturation'); h.inputs['Saturation'].default_value = sat; h.inputs['Value'].default_value = val; L.new(out, h.inputs['Color']); out = h.outputs[0]
        if tint:
            x = nt.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; L.new(out, x.inputs[6]); x.inputs[7].default_value = (*tint, 1); out = x.outputs[2]
        L.new(out, p.inputs['Base Color'])
        ro = f('_rough')
        if polish is not None:
            c = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.3; n.inputs['Detail'].default_value = 8
            r = nt.nodes.new('ShaderNodeMapRange'); r.inputs[1].default_value = 0.35; r.inputs[2].default_value = 0.75; r.inputs[3].default_value = polish; r.inputs[4].default_value = polish * 1.9 + 0.015
            L.new(c.outputs['Object'], n.inputs['Vector']); L.new(n.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs['Roughness'])
            w = nt.nodes.new('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 1.1; L.new(c.outputs['Object'], w.inputs['Vector'])
            b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.05; b.inputs['Distance'].default_value = 0.01; L.new(w.outputs[0], b.inputs['Height']); L.new(b.outputs[0], p.inputs['Normal'])
            p.inputs['Specular IOR Level'].default_value = 0.55
        else:
            if ro: L.new(tex(ro, True).outputs[0], p.inputs['Roughness'])
            no = f('_normalgl', '_nor_gl')
            if no and normal:
                n = nt.nodes.new('ShaderNodeNormalMap'); n.uv_map = 'uv'; n.inputs[0].default_value = normal; L.new(tex(no, True).outputs[0], n.inputs[1]); L.new(n.outputs[0], p.inputs['Normal'])
        p.inputs['Coat Weight'].default_value = coat
        s.M[name] = m; return m

    def glass(s, name='glass', tint=(0.93, 0.97, 0.95), rough=0.0):
        """window glass: mirror reflections by angle, clear to look and light through"""
        if name in s.M: return s.M[name]
        m = bpy.data.materials.new(name); m.use_nodes = True; nt = m.node_tree; L = nt.links; nt.nodes.clear()
        o = nt.nodes.new('ShaderNodeOutputMaterial'); mx = nt.nodes.new('ShaderNodeMixShader'); fr = nt.nodes.new('ShaderNodeFresnel'); fr.inputs[0].default_value = 1.52
        t = nt.nodes.new('ShaderNodeBsdfTransparent'); t.inputs[0].default_value = (*tint, 1); g = nt.nodes.new('ShaderNodeBsdfAnisotropic'); g.inputs['Roughness'].default_value = rough
        c = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 0.55
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.04; b.inputs['Distance'].default_value = 0.02          # real panes are never perfectly flat
        L.new(c.outputs['Object'], n.inputs['Vector']); L.new(n.outputs[0], b.inputs['Height']); L.new(b.outputs[0], g.inputs['Normal'])
        ge = nt.nodes.new('ShaderNodeNewGeometry'); iv = nt.nodes.new('ShaderNodeMath'); iv.operation = 'SUBTRACT'; iv.inputs[0].default_value = 1; L.new(ge.outputs['Backfacing'], iv.inputs[1])
        mu = nt.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; L.new(fr.outputs[0], mu.inputs[0]); L.new(iv.outputs[0], mu.inputs[1])        # only the outer face mirrors: the inner face would turn black at an angle
        L.new(mu.outputs[0], mx.inputs[0]); L.new(t.outputs[0], mx.inputs[1]); L.new(g.outputs[0], mx.inputs[2]); L.new(mx.outputs[0], o.inputs[0])
        s.M[name] = m; return m

    def water(s):
        m = s.plain('water', (0.55, 0.80, 0.80), 0.0, trans=1.0); nt = m.node_tree; p = nt.nodes['Principled BSDF']; p.inputs['IOR'].default_value = 1.33
        c = nt.nodes.new('ShaderNodeTexCoord'); n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = 2.2; n.inputs['Detail'].default_value = 3
        b = nt.nodes.new('ShaderNodeBump'); b.inputs['Strength'].default_value = 0.12; b.inputs['Distance'].default_value = 0.03
        nt.links.new(c.outputs['Object'], n.inputs['Vector']); nt.links.new(n.outputs[0], b.inputs['Height']); nt.links.new(b.outputs[0], p.inputs['Normal']); return m

    def sheer(s):
        if 'sheer' in s.M: return s.M['sheer']
        m = bpy.data.materials.new('sheer'); m.use_nodes = True; nt = m.node_tree; L = nt.links; o = nt.nodes['Material Output']; p = nt.nodes['Principled BSDF']; p.inputs['Base Color'].default_value = (.9, .88, .84, 1); p.inputs['Roughness'].default_value = .9
        t = nt.nodes.new('ShaderNodeBsdfTranslucent'); t.inputs[0].default_value = (.92, .9, .86, 1); q = nt.nodes.new('ShaderNodeBsdfTransparent')
        a = nt.nodes.new('ShaderNodeMixShader'); a.inputs[0].default_value = .5; L.new(p.outputs[0], a.inputs[1]); L.new(t.outputs[0], a.inputs[2])
        b = nt.nodes.new('ShaderNodeMixShader'); b.inputs[0].default_value = .35; L.new(a.outputs[0], b.inputs[1]); L.new(q.outputs[0], b.inputs[2]); L.new(b.outputs[0], o.inputs[0])
        s.M['sheer'] = m; return m

    # ------------------------------------------------------------ geometry (uv in metres, by box projection)
    def _obj(s, name, bm, mat, smooth=False, off=(0, 0)):
        bm.normal_update(); uvl = bm.loops.layers.uv.new('uv')
        for f in bm.faces:
            n = f.normal; ax = max(range(3), key=lambda i: abs(n[i]))
            for l in f.loops:
                c = l.vert.co; u, v = ((c.y, c.z), (c.x, c.z), (c.x, c.y))[ax]; l[uvl].uv = (u + off[0], v + off[1])
            f.smooth = smooth
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); s.scn.collection.objects.link(ob)
        me.materials.append(s.M[mat] if isinstance(mat, str) else mat); return ob

    def box(s, name, x0, x1, y0, y1, z0, z1, mat, bev=0.006, seg=2):
        bm = bmesh.new(); bmesh.ops.create_cube(bm, size=1)
        for v in bm.verts: v.co = Vector(((x0 + x1) / 2 + v.co.x * (x1 - x0), (y0 + y1) / 2 + v.co.y * (y1 - y0), (z0 + z1) / 2 + v.co.z * (z1 - z0)))
        if bev: bmesh.ops.bevel(bm, geom=list(bm.edges), offset=min(bev, (x1 - x0) / 3, (y1 - y0) / 3, (z1 - z0) / 3), segments=seg, profile=.5, affect='EDGES')
        return s._obj(name, bm, mat, smooth=False)

    def cyl(s, name, c, r, h, mat, seg=48, axis='z', r2=None):
        bm = bmesh.new(); bmesh.ops.create_cone(bm, cap_ends=True, segments=seg, radius1=r, radius2=r if r2 is None else r2, depth=h)
        M = {'z': Matrix(), 'x': Matrix.Rotation(math.pi / 2, 4, 'Y'), 'y': Matrix.Rotation(math.pi / 2, 4, 'X')}[axis]
        bmesh.ops.transform(bm, matrix=Matrix.Translation(Vector(c)) @ M, verts=bm.verts); ob = s._obj(name, bm, mat)
        for p in ob.data.polygons: p.use_smooth = len(p.vertices) == 4
        return ob

    def torus(s, name, c, R, r, mat, seg=128, sq=None):
        bm = bmesh.new(); n = 12; vs = [[bm.verts.new((c[0] + (R + r * math.cos(2 * math.pi * j / n)) * math.cos(2 * math.pi * i / seg), c[1] + (R + r * math.cos(2 * math.pi * j / n)) * math.sin(2 * math.pi * i / seg), c[2] + (sq or r) * math.sin(2 * math.pi * j / n))) for j in range(n)] for i in range(seg)]
        for i in range(seg):
            for j in range(n): bm.faces.new((vs[i][j], vs[(i + 1) % seg][j], vs[(i + 1) % seg][(j + 1) % n], vs[i][(j + 1) % n]))
        return s._obj(name, bm, mat, smooth=True)

    def loft(s, name, rings, mat, seg=96, p=2.4):
        """rounded shell through rings (cx, cy, z, half width x, half width y); p = 2 oval ... 4 rounded rectangle"""
        bm = bmesh.new(); R = []
        for cx, cy, z, a, b in rings:
            q = []
            for i in range(seg): t = 2 * math.pi * i / seg; c, d = math.cos(t), math.sin(t); q.append(bm.verts.new((cx + a * math.copysign(abs(c) ** (2 / p), c), cy + b * math.copysign(abs(d) ** (2 / p), d), z)))
            R.append(q)
        for u, v in zip(R, R[1:]):
            for i in range(seg): bm.faces.new((u[i], u[(i + 1) % seg], v[(i + 1) % seg], v[i]))
        bm.faces.new(list(reversed(R[0]))); bm.faces.new(R[-1]); bmesh.ops.recalc_face_normals(bm, faces=bm.faces); return s._obj(name, bm, mat, smooth=True)

    def slabs(s, name, plane, a0, a1, b0, b1, at, mat, sw=1.2, sh=2.4, thick=0.02, gap=0.003, face=1, match='book', tex=2.4, holes=()):
        """stone laid piece by piece. plane 'xz' = a wall facing y (face -1 = towards -y), 'yz' = a wall facing x, 'xy' = a floor.
        match: 'book' mirrors every second slab (veins meet at the joint), 'random' takes a new part of the block for each piece"""
        nu = max(1, round((a1 - a0) / sw)); nv = max(1, round((b1 - b0) / sh)); du = (a1 - a0) / nu; dv = (b1 - b0) / nv
        bm = bmesh.new(); uvl = bm.loops.layers.uv.new('uv')
        for i in range(nu):
            for j in range(nv):
                u0, u1, v0, v1 = a0 + i * du + gap / 2, a0 + (i + 1) * du - gap / 2, b0 + j * dv + gap / 2, b0 + (j + 1) * dv - gap / 2
                if any(u0 < h[1] and u1 > h[0] and v0 < h[3] and v1 > h[2] for h in holes): continue
                e = 0.0012; q = [(u0 + e, v0 + e, 1), (u1 - e, v0 + e, 1), (u1 - e, v1 - e, 1), (u0 + e, v1 - e, 1), (u0, v0, 1 - e / thick), (u1, v0, 1 - e / thick), (u1, v1, 1 - e / thick), (u0, v1, 1 - e / thick), (u0, v0, 0), (u1, v0, 0), (u1, v1, 0), (u0, v1, 0)]
                def P(u, v, w):
                    d = at + face * thick * w
                    return (u, d, v) if plane == 'xz' else (d, u, v) if plane == 'yz' else (u, v, d)
                vs = [bm.verts.new(P(*c)) for c in q]
                ru, rv = (s.rnd.random() * tex, s.rnd.random() * tex) if match == 'random' else (0.13, j * dv)
                fl = match == 'book' and i % 2; fv = match == 'random' and s.rnd.random() < .5
                for idx in ((0, 1, 2, 3), (4, 5, 1, 0), (5, 6, 2, 1), (6, 7, 3, 2), (7, 4, 0, 3), (8, 9, 5, 4), (9, 10, 6, 5), (10, 11, 7, 6), (11, 8, 4, 7)):
                    f = bm.faces.new([vs[k] for k in idx])
                    for l, k in zip(f.loops, idx):
                        u, v = q[k][0] - u0, q[k][1] - v0
                        if fl: u = du - u
                        if fv: u, v = -u, -v
                        l[uvl].uv = (u + ru, v + rv)
        bmesh.ops.recalc_face_normals(bm, faces=bm.faces)
        me = bpy.data.meshes.new(name); bm.to_mesh(me); bm.free(); ob = bpy.data.objects.new(name, me); s.scn.collection.objects.link(ob); me.materials.append(s.M[mat] if isinstance(mat, str) else mat); return ob

    def curtain(s, name, x0, x1, y, z0, z1, mat, axis='x', amp=0.05, wave=0.16):
        bm = bmesh.new(); n = int((x1 - x0) / 0.012); rows = []
        ph = s.rnd.random() * 6
        for k in range(9):
            z = z0 + (z1 - z0) * k / 8; r = []
            for i in range(n + 1):
                t = i / n; u = x0 + (x1 - x0) * t; w = amp * (1 - .35 * k / 8) * (math.sin(u / wave * 2 * math.pi + ph + .5 * math.sin(u * 3.1)) + .3 * math.sin(u * 23 + k * .25))
                r.append(bm.verts.new((u, y + w, z) if axis == 'x' else (y + w, u, z)))
            rows.append(r)
        for a, b in zip(rows, rows[1:]):
            for i in range(n): bm.faces.new((a[i], a[i + 1], b[i + 1], b[i]))
        return s._obj(name, bm, mat, smooth=True)

    # ------------------------------------------------------------ scanned models
    def model(s, key):
        """loads assets/models/<key>/ once; returns [(mesh object, matrix)] with the origin at the bottom centre"""
        if key in s.lib: return s.lib[key]
        g = glob.glob(os.path.join(A, 'models', key, '*.gltf')) + glob.glob(os.path.join(A, 'models', key, '*.glb'))
        if not g: s.missing.append(key); s.lib[key] = []; return []
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=g[0]); new = [o for o in bpy.data.objects if o not in before]
        bpy.context.view_layer.update(); out = [(o, o.matrix_world.copy()) for o in new if o.type == 'MESH']
        for o in new:
            for c in list(o.users_collection): c.objects.unlink(o)
            s.src.objects.link(o)
        s.lib[key] = out; return out

    @staticmethod
    def _bb(parts):
        P = [M @ Vector(c) for o, M in parts for c in o.bound_box]
        return Vector([min(p[i] for p in P) for i in range(3)]), Vector([max(p[i] for p in P) for i in range(3)])

    def place(s, key, loc, rot=0.0, scale=1.0, height=None, part=None, sink=0.0):
        """part: number of one plant in a set of plants (sets lie side by side in one file)"""
        parts = s.model(key)
        if not parts: return []
        if part is not None: parts = [parts[part % len(parts)]]
        lo, hi = s._bb(parts); k = height / (hi.z - lo.z) if height else scale
        if key.startswith('island_tree') and not sink: sink = .045 * k * (hi.z - lo.z)          # the scan ends in a pale skirt round the trunk: under the ground with it
        T = Matrix.Translation(Vector(loc) - Vector((0, 0, sink))) @ Matrix.Rotation(math.radians(rot), 4, 'Z') @ Matrix.Scale(k, 4) @ Matrix.Translation(-Vector(((lo.x + hi.x) / 2, (lo.y + hi.y) / 2, lo.z)))
        r = []
        for o, M in parts:
            q = bpy.data.objects.new(o.name, o.data); q.matrix_world = T @ M; s.scn.collection.objects.link(q); r.append(q)
        return r

    def plant(s, x, y, z, h, r=.2, mat='ceramic', key='pachira_aquatica_01', part=None):
        """a plant in a round pot with soil"""
        s.plain('earth', (.035, .024, .016), .95, bump=.8); ph = r * 1.75
        s.loft('Pot', [(x, y, z, r * .72, r * .72), (x, y, z + .02, r * .78, r * .78), (x, y, z + ph * .6, r * .98, r * .98), (x, y, z + ph, r, r), (x, y, z + ph + .004, r * .985, r * .985), (x, y, z + ph, r * .93, r * .93), (x, y, z + ph - .05, r * .92, r * .92)], mat, p=2)
        s.cyl('Soil', (x, y, z + ph - .045), r * .925, .02, 'earth', 64); parts = s.model(key)
        if part is None and key.startswith('pachira'):       # the file holds four plants side by side: take the tall one, its trunk in the middle of the pot
            parts = [q for q in parts if q[0].name.split('.')[0].endswith('_d')]; lo, hi = s._bb(parts); k = (h - ph) / (hi.z - lo.z); c = next(M for o, M in parts if 'bark' in o.name).translation
            T = Matrix.Translation((x, y, z + ph - .04)) @ Matrix.Rotation(s.rnd.uniform(0, 6.283), 4, 'Z') @ Matrix.Scale(k, 4) @ Matrix.Translation((-c.x, -c.y, -lo.z))
            for o, M in parts: q = bpy.data.objects.new(o.name, o.data); q.matrix_world = T @ M; s.scn.collection.objects.link(q)
        else: s.place(key, (x, y, z + ph - .04), s.rnd.uniform(0, 360), height=h - ph, part=part)

    def scatter(s, key, areas, n, smin=.8, smax=1.3, avoid=(), hgt=None):
        """many small plants (memory is shared, so thousands are fine). areas / avoid = [(x0, x1, y0, y1)]"""
        parts = s.model(key)
        if not parts: return
        tot = sum((a[1] - a[0]) * (a[3] - a[2]) for a in areas)
        for x0, x1, y0, y1 in areas:
            for _ in range(int(n * (x1 - x0) * (y1 - y0) / tot)):
                x, y = s.rnd.uniform(x0, x1), s.rnd.uniform(y0, y1)
                if any(a[0] < x < a[1] and a[2] < y < a[3] for a in avoid): continue
                sc = s.rnd.uniform(smin, smax)
                s.place(key, (x, y, -0.01), s.rnd.uniform(0, 360), sc, height=hgt * sc if hgt else None, part=s.rnd.randrange(len(parts)))

    def lawn(s, areas, avoid=(), step=.36, h=.055, big=1):
        """a mown lawn, blade by blade: eight different patches of about 1100 blades each, turned and mixed"""
        if 'blade' not in s.M:
            m = s.plain('blade', (.09, .17, .025), .5); nt = m.node_tree; p = nt.nodes['Principled BSDF']; L = nt.links
            oi = nt.nodes.new('ShaderNodeObjectInfo'); at = nt.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'tone'; g = nt.nodes.new('ShaderNodeTexCoord')
            n = nt.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .5; ge = nt.nodes.new('ShaderNodeNewGeometry'); L.new(ge.outputs['Position'], n.inputs['Vector'])
            a = nt.nodes.new('ShaderNodeMath'); a.operation = 'MULTIPLY_ADD'; L.new(at.outputs['Fac'], a.inputs[0]); a.inputs[1].default_value = .65; L.new(n.outputs[0], a.inputs[2])
            r = nt.nodes.new('ShaderNodeValToRGB'); e = r.color_ramp.elements; e[0].position = .3; e[0].color = (.028, .075, .012, 1); e[1].position = 1.05; e[1].color = (.17, .24, .05, 1); q = e.new(.65); q.color = (.075, .155, .025, 1)
            L.new(a.outputs[0], r.inputs[0]); L.new(r.outputs[0], p.inputs['Base Color']); p.inputs['Subsurface Weight'].default_value = 0
            t = nt.nodes.new('ShaderNodeBsdfTranslucent'); L.new(r.outputs[0], t.inputs[0]); x = nt.nodes.new('ShaderNodeMixShader'); x.inputs[0].default_value = .35; L.new(p.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], nt.nodes['Material Output'].inputs[0])
            s.patch = []
            for k in range(8):
                V, F, tone = [], [], []; w = step * 1.35
                for _ in range(1100):
                    x0, y0, a = s.rnd.uniform(-w / 2, w / 2), s.rnd.uniform(-w / 2, w / 2), s.rnd.uniform(0, 6.283); hh = h * s.rnd.uniform(.55, 1.25); b = s.rnd.uniform(.1, .75) * hh; c, d = math.cos(a), math.sin(a); wd = s.rnd.uniform(.0016, .003); n0 = len(V); tn = s.rnd.random()
                    for f, ww in ((0, 1), (.55, .8)): V += [(x0 + c * b * f * f - d * wd * ww, y0 + d * b * f * f + c * wd * ww, hh * f), (x0 + c * b * f * f + d * wd * ww, y0 + d * b * f * f - c * wd * ww, hh * f)]
                    V.append((x0 + c * b, y0 + d * b, hh * .97)); F += [(n0, n0 + 1, n0 + 3, n0 + 2), (n0 + 2, n0 + 3, n0 + 4)]; tone += [tn] * 5
                me = bpy.data.meshes.new('patch%d' % k); me.from_pydata(V, [], F); at_ = me.attributes.new('tone', 'FLOAT', 'POINT'); at_.data.foreach_set('value', tone); me.materials.append(m); s.patch.append(me)
        for x0, x1, y0, y1 in areas:
            for i in range(int((x1 - x0) / step) + 1):
                for j in range(int((y1 - y0) / step) + 1):
                    x, y = x0 + (i + .5) * step + s.rnd.uniform(-.05, .05), y0 + (j + .5) * step + s.rnd.uniform(-.05, .05)
                    if x > x1 - .1 or y > y1 - .1 or any(a[0] - .2 < x < a[1] + .2 and a[2] - .2 < y < a[3] + .2 for a in avoid): continue
                    o = bpy.data.objects.new('g', s.rnd.choice(s.patch)); o.location = (x, y, -.055); o.rotation_euler = (0, 0, s.rnd.uniform(0, 6.283)); o.scale = (big, big, s.rnd.uniform(.85, 1.2) * min(big, 1.7)); s.scn.collection.objects.link(o)

    def horizon(s, cx, cy, r0=34, n=30):
        """a ring of far trees and a clipped hedge, so no view ends in bare ground"""
        K = ('island_tree_01', 'jacaranda_tree', 'island_tree_02', 'jacaranda_tree', 'tree_small_02')
        for ring, (r, m) in enumerate(((r0, n), (r0 + 12, n))):
            for i in range(m):
                a = 2 * math.pi * (i + .5 * ring) / m; q = r + s.rnd.uniform(-3, 3); s.place(K[(i * 3 + ring) % 5], (cx + q * math.cos(a), cy + q * math.sin(a), -.1), s.rnd.uniform(0, 360), height=s.rnd.uniform(7, 10) + 3 * ring)
            for i in range(m * 4): a = 2 * math.pi * i / (m * 4); q = r - 4; s.place('shrub_02', (cx + q * math.cos(a), cy + q * math.sin(a), -.1), s.rnd.uniform(0, 360), s.rnd.uniform(.9, 1.4), part=i)

    def moved(s, M, fn):
        """runs fn (which builds a room round its own centre) and puts everything it made at M in the house"""
        old = set(s.scn.objects); r = fn(); R = M.to_3x3()
        for o in [o for o in s.scn.objects if o not in old]:
            if o.type == 'LIGHT': d = R @ (o.rotation_euler.to_matrix() @ Vector((0, 0, -1))); o.location = M @ o.location; o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()      # a mirrored lamp must stay a normal lamp
            else: o.matrix_basis = M @ o.matrix_basis
        return r

    # ------------------------------------------------------------ light
    def sky(s, name, rot=0.0, strength=1.0):
        w = bpy.data.worlds.new('W'); s.scn.world = w; w.use_nodes = True; nt = w.node_tree; bg = nt.nodes['Background']; bg.inputs[1].default_value = strength
        p = glob.glob(os.path.join(A, 'hdri', name + '*'))
        if not p: s.missing.append(name); bg.inputs[0].default_value = (.5, .65, .9, 1); return
        c = nt.nodes.new('ShaderNodeTexCoord'); m = nt.nodes.new('ShaderNodeMapping'); m.inputs['Rotation'].default_value = (0, 0, math.radians(rot)); e = nt.nodes.new('ShaderNodeTexEnvironment'); e.image = bpy.data.images.load(p[0])
        nt.links.new(c.outputs['Generated'], m.inputs[0]); nt.links.new(m.outputs[0], e.inputs[0]); nt.links.new(e.outputs[0], bg.inputs[0])

    def area(s, loc, d, w, h, power, col=(1, .78, .55), spread=170):
        l = bpy.data.lights.new('area', 'AREA'); l.shape = 'RECTANGLE'; l.size = w; l.size_y = h; l.energy = power; l.color = col; l.spread = math.radians(spread)
        o = bpy.data.objects.new('area', l); o.location = loc; o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; s.scn.collection.objects.link(o); return o

    def spot(s, loc, d, power, ang=60, col=(1, .76, .5), r=.02, blend=.7):
        l = bpy.data.lights.new('spot', 'SPOT'); l.energy = power; l.color = col; l.spot_size = math.radians(ang); l.spot_blend = blend; l.shadow_soft_size = r
        o = bpy.data.objects.new('spot', l); o.location = loc; o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); o.visible_camera = False; s.scn.collection.objects.link(o); return o

    def sun(s, d, strength, col=(1, .95, .88), ang=.53):
        l = bpy.data.lights.new('sun', 'SUN'); l.energy = strength; l.color = col; l.angle = math.radians(ang); o = bpy.data.objects.new('sun', l); o.rotation_euler = Vector(d).to_track_quat('-Z', 'Y').to_euler(); s.scn.collection.objects.link(o)

    # ------------------------------------------------------------ cameras and the render
    def view(s, key, p, t, lens=28, fstop=8, level=True, exposure=0.0, pano=False):
        s.views[key] = dict(p=p, t=t, lens=lens, fstop=fstop, level=level, exposure=exposure, pano=pano)

    # ------------------------------------------------------------ one picture for every stone
    LEVELS = {'L0': (.04, .04), 'L1': (.25, .25), 'L2': (.80, .80), 'M': (.25, .25), 'A0': (.04, .25), 'A2': (.80, .25), 'B0': (.25, .04), 'B2': (.25, .80)}      # brightness of the first surface (wall, counter) and of the floor

    def neutral(s, a, mat='stone'):
        """the stone as plain polished grey of brightness a: three such pictures tell the page how any colour looks in this light"""
        nt = s.M[mat].node_tree; p = nt.nodes['Principled BSDF']; i = p.inputs['Base Color']
        for l in list(i.links): nt.links.remove(l)
        i.default_value = (a, a, a, 1); s.sharp = True

    def home_map(s, *a): s.stone_map(*a, ids=True)          # four stones m1 .. m4: blue = number / 4

    def stone_map(s, key, out, w, h, ids=False):
        """where the stone is, and which point of the slab (in metres) every pixel shows"""
        import numpy as np
        for o in list(s.scn.objects):
            if o.type == 'LIGHT': bpy.data.objects.remove(o)
        s.scn.world = None; s.sharp = True
        for m in bpy.data.materials:
            if not m.use_nodes: continue
            nt = m.node_tree; L = nt.links; o = next((n for n in nt.nodes if n.type == 'OUTPUT_MATERIAL'), None)
            if not o: continue
            for l in list(o.inputs[1].links) + list(o.inputs[2].links): L.remove(l)
            if m.name == 'glass': t = nt.nodes.new('ShaderNodeBsdfTransparent'); L.new(t.outputs[0], o.inputs[0]); continue
            e = nt.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value = (0, 0, 0, 1); e.inputs[1].default_value = 1
            k = next((i for i in range(1, 5) if ids and s.M.get('m%d' % i) == m), 0)
            if ids and k: u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'uv'; v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY_ADD'; v.inputs[1].default_value = (1 / 32, 1 / 32, 0); v.inputs[2].default_value = (.5, .5, k / 4); L.new(u.outputs[0], v.inputs[0]); L.new(v.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0]); continue
            if not ids and m in (s.M['stone'], s.M['floor']):
                u = nt.nodes.new('ShaderNodeUVMap'); u.uv_map = 'uv'; v = nt.nodes.new('ShaderNodeVectorMath'); v.operation = 'MULTIPLY_ADD'; v.inputs[1].default_value = (1 / 32, 1 / 32, 0); v.inputs[2].default_value = (.5, .5, 1 if m == s.M['stone'] else .5); L.new(u.outputs[0], v.inputs[0]); L.new(v.outputs[0], e.inputs[0]); L.new(e.outputs[0], o.inputs[0]); continue
            p = next((n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'), None); al = p and p.inputs['Alpha']
            if al and al.is_linked:
                g = nt.nodes.new('ShaderNodeMath'); g.operation = 'GREATER_THAN'; g.inputs[1].default_value = .5; L.new(al.links[0].from_socket, g.inputs[0]); t = nt.nodes.new('ShaderNodeBsdfTransparent'); x = nt.nodes.new('ShaderNodeMixShader'); L.new(g.outputs[0], x.inputs[0]); L.new(t.outputs[0], x.inputs[1]); L.new(e.outputs[0], x.inputs[2]); L.new(x.outputs[0], o.inputs[0])
            else: L.new(e.outputs[0], o.inputs[0])
        s.maponly = True; s.render(key, out + '.exr', w, h, 1, look='None'); im = bpy.data.images.load(out + '.exr'); im.colorspace_settings.name = 'Non-Color'
        a = np.empty(w * h * im.channels, np.float32); im.pixels.foreach_get(a); a = a.reshape(h, w, im.channels)[::-1, :, :3]; print('STONE', float((a[..., 2] > .75).mean()), 'FLOOR', float(((a[..., 2] > .25) & (a[..., 2] < .75)).mean())); np.savez_compressed(out, a=a); os.remove(out + '.exr'); print('DONE', out)

    def pose(s, p, lens):
        """camera at eye level, lens shifted instead of tilted, so walls stay upright while walking"""
        x, y, z, yaw, sl, ex = p
        if 'walk' not in bpy.data.objects: o = bpy.data.objects.new('walk', bpy.data.cameras.new('walk')); s.scn.collection.objects.link(o)
        o = bpy.data.objects['walk']; c = o.data; s.scn.camera = o; c.lens = lens; c.sensor_width = 36; c.clip_start = .02; c.clip_end = 500; c.dof.use_dof = False
        o.location = (x, y, z); o.rotation_euler = (math.pi / 2, 0, math.radians(yaw - 90)); c.shift_y = lens / 36 * sl; s.scn.view_settings.exposure = ex

    def blur(s, before, now, after, lens):
        """the camera moves while the picture is taken (half of the frame time), as in a real film camera"""
        for f, p in ((1, before), (2, now), (3, after)):
            s.pose(p, lens); o = s.scn.camera
            for k in ('location', 'rotation_euler'): o.keyframe_insert(k, frame=f)
        for c in o.animation_data.action.fcurves:
            for q in c.keyframe_points: q.interpolation = 'LINEAR'
        R = s.scn.render; R.use_motion_blur = True; R.motion_blur_shutter = .5; R.motion_blur_position = 'CENTER'; s.scn.frame_set(2); s.pose(now, lens)

    def swing(s, gate, door):
        from common import turn, DOOR
        turn(s, s.gate[0], -.95, -12.11, gate); turn(s, s.gate[1], 2.75, -12.11, -gate); turn(s, s.leaf, *DOOR, door)

    def film_setup(s, w, spp):
        s.sharp = True; s.views['_'] = dict(p=(0, 0, 0), t=(0, 1, 0), lens=21, fstop=8, level=True, exposure=0, pano=False); s.render('_', '', w, w * 9 // 16, spp, go=False); s.scn.render.use_persistent_data = True

    def shot(s, out, seed=0):
        s.scn.cycles.seed = seed; s.scn.render.filepath = out; bpy.ops.render.render(write_still=True); print('FRAME', out, flush=True)

    def render(s, key, out, w=3840, h=2160, spp=160, look='AgX - Medium High Contrast', go=True):
        V = s.views[key]; R = s.scn.render; cy = s.scn.cycles; R.engine = 'CYCLES'; cy.device = 'CPU'
        c = bpy.data.cameras.new('cam'); o = bpy.data.objects.new('cam', c); s.scn.collection.objects.link(o); s.scn.camera = o
        p, t = Vector(V['p']), Vector(V['t']); d = t - p; o.location = p; c.clip_end = 500; c.clip_start = .02
        if V['pano']:
            c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; o.rotation_euler = Vector((d.x, d.y, 0)).to_track_quat('-Z', 'Y').to_euler()
        else:
            c.lens = V['lens']; c.sensor_width = 36
            if V['level']:                     # like an architecture photographer: camera level, lens shifted, so vertical lines stay vertical
                o.rotation_euler = Vector((d.x, d.y, 0)).to_track_quat('-Z', 'Y').to_euler(); c.shift_y = V['lens'] / 36 * d.z / math.hypot(d.x, d.y)
            else: o.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
            c.dof.use_dof = not getattr(s, 'sharp', False); c.dof.focus_distance = d.length; c.dof.aperture_fstop = V['fstop']
        cy.samples = spp; cy.use_adaptive_sampling = True; cy.adaptive_threshold = .012 if spp < 90 else .007; cy.use_denoising = True; cy.denoiser = 'OPENIMAGEDENOISE'; cy.denoising_input_passes = 'RGB_ALBEDO_NORMAL'; cy.denoising_prefilter = 'ACCURATE'
        cy.max_bounces = 12; cy.diffuse_bounces = 5; cy.glossy_bounces = 6; cy.transmission_bounces = 8; cy.transparent_max_bounces = 24; cy.caustics_reflective = False; cy.caustics_refractive = False
        cy.sample_clamp_indirect = 8; cy.blur_glossy = .5; cy.use_light_tree = True
        R.resolution_x, R.resolution_y, R.resolution_percentage = w, h, 100; R.film_transparent = False
        vs = s.scn.view_settings; vs.view_transform = 'AgX'; vs.look = look; vs.exposure = V['exposure']
        if getattr(s, 'maponly', False):
            cy.use_denoising = False; cy.use_adaptive_sampling = False; cy.pixel_filter_type = 'BOX'; cy.filter_width = .01; vs.view_transform = 'Raw'; vs.exposure = 0
            R.image_settings.file_format = 'OPEN_EXR'; R.image_settings.color_depth = '32'; R.image_settings.color_mode = 'RGB'
        else:
            s._lens(); R.image_settings.file_format = 'JPEG'; R.image_settings.quality = 97
        if 'yaw' in V: s.pose(V['yaw'], V['lens'])
        if not go: return
        R.filepath = out
        print('MISSING', sorted(set(s.missing))); print('TRIS', sum(len(q.data.polygons) for q in s.scn.objects if q.type == 'MESH')); bpy.ops.render.render(write_still=True); print('DONE', out)

    def _lens(s):
        """what a real lens adds: a soft glow around bright lamps"""
        s.scn.use_nodes = True; nt = s.scn.node_tree; nt.nodes.clear(); r = nt.nodes.new('CompositorNodeRLayers'); g = nt.nodes.new('CompositorNodeGlare'); o = nt.nodes.new('CompositorNodeComposite')
        try:
            g.inputs['Type'].default_value = 'Bloom'
        except Exception:
            try: g.glare_type = 'BLOOM'
            except Exception: pass
        for k, v in (('Threshold', 1.5), ('Strength', .12), ('Size', .5)):
            if k in g.inputs: g.inputs[k].default_value = v
        nt.links.new(r.outputs[0], g.inputs[0]); nt.links.new(g.outputs[0], o.inputs[0])
