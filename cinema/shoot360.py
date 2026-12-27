# blender -b --factory-startup --python cinema/shoot360.py -- <scene>[@<spot of spots.py>] <day|dusk> <what,what,..> <width> <samples> <out folder>
# The same rooms as homeshoot.py, seen all the way round (360 degrees; up and down 60 degrees each). what = look, M, 1a 1b .., UV as there.
# M and UV have the full width; the dark and light pictures 1a 1b .. have half of it: they only tell the page how bright a stone gets, the sharp detail comes from M.
# hall, kitchen, bath = the rooms of the house walk: stone 1 = wall or counter, 2 = floor
import sys, os, json, math, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy
from mathutils import Vector
job, light, what, w, spp, out = sys.argv[sys.argv.index('--') + 1:]; sc, spot = (job + '@').split('@')[:2]; name = f'{sc}-{spot}' if spot else sc; w = int(w); out = os.path.abspath(out); os.makedirs(out, exist_ok=True); W = what.split(',')
from spots import SPOTS

def dress(C):
    """the wall behind the camera of the still picture: a door, a picture with a console under it, a plant"""
    from home import art, at, STONES
    a, size = STONES['goldonyx'][:2]; C.pbr('picture', a, size * .6, sat=.7, val=.9)          # the pictures on the walls: a framed slab
    x0, x1, y0, y1, H = C.dims; wide = x1 - x0
    def wall():          # x to the left seen from the room, the wall is y = 0
        d = -wide / 2 + 1.25 if wide > 4.6 else 0
        C.box('BDoor', d - .46, d + .46, -.05, 0, 0, 2.25, 'woodv', .004); C.box('BDoorF', d - .53, d + .53, -.03, 0, 0, 2.32, 'black', .004); C.cyl('BDoorH', (d + .36, -.09, 1.05), .012, .5, 'brass')
        if wide < 4.6: return
        c = wide / 2 - 2.0 if wide > 5.6 else wide / 2 - 1.5; C.box('BCon', c - .75, c + .75, -.36, -.02, .74, .79, 'wood', .005); C.box('BConB', c - .72, c + .72, -.34, -.03, .60, .739, 'wood', .003); [C.box('BConL', c + q - .02, c + q + .02, -.33, -.05, 0, .60, 'brass', .003) for q in (-.66, .66)]
        art(C, c, 0, 1.15, 1.2, .9 if H < 4 else 1.3, 'picture'); C.place('ceramic_vase_02', (c - .45, -.19, .79), 0, height=.3); C.place('brass_vase_01', (c + .45, -.19, .79), 0, height=.32)
        if wide > 5.6: C.plant(c + 1.15, -.42, 0, 1.6, .2)
    C.moved(at((x0 + x1) / 2, y0, 180), wall)
    side = {'dining': -.4, 'kitchen_l': -1.7}.get(sc)          # a big empty wall on the right
    if side is not None: C.moved(at(x1, side, -90), lambda: art(C, 0, 0, 1.0, 1.7, 1.15, 'picture'))

def behind(C, x0, x1, y0, y1):
    """bright.outside() has a garden on the two sides of the still picture; here are the other two: fence, lawn, bushes, trees"""
    C.lawn([(x0 - 6, x1 + 7, y0 - 7, y0 - .1), (x1 + .1, x1 + 7, y0 - .1, y1 + 7)]); f = lambda n, a, b, c, d, i: C.box(n, a, b, c, d, -.1, 1.75 + .02 * (i % 3), 'woodv', .004)
    for i in range(int((x1 - x0 + 14) * 2)): u = x0 - 7 + i * .5; f('Ff%d' % i, u, u + .47, y0 - 7.03, y0 - 7, i)
    for i in range(int((y1 - y0 + 14) * 2)): v = y0 - 7 + i * .5; f('Fr%d' % i, x1 + 7, x1 + 7.03, v, v + .47, i)
    for i in range(8): v = y0 - 7 + i * .5; f('Fl%d' % i, x0 - 7.03, x0 - 7, v, v + .47, i)
    for i in range(int((x1 - x0 + 12) / .66)): C.place('shrub_02' if i % 3 else 'shrub_04', (x0 - 6 + i * .66, y0 - 6.2 + .35 * (i % 2), 0), i * 67, .95 + .18 * (i % 4), part=i)
    for i in range(int((y1 - y0 + 12) / .7)): C.place('shrub_02' if i % 4 else 'shrub_04', (x1 + 6.1 + .35 * (i % 2), y0 - 6 + i * .7, 0), i * 41, .95 + .16 * (i % 4), part=i)
    for k, x, y, h in (('tree_small_02', x1 + 4.2, y0 - 2.5, 4.8), ('island_tree_01', x1 + 5, y1 - 2, 6), ('tree_small_02', x0 + 5.5, y0 - 5.4, 3.8), ('jacaranda_tree', x1 + 13, y0 - 6, 12), ('island_tree_02', x1 + 12, y0 + 8, 9)): C.place(k, (x, y, 0), 40 * x, height=h)          # the sun comes from the front left: only low trees there

if sc in ('hall', 'kitchen', 'bath'):
    import walk
    s, clip, i, room = walk.STOPS[sc]; p = walk.stop(sc); any_ = W != ['look']; C = importlib.import_module('house').build(light, *(['white'] if any_ else [])); C.M['stone'] = C.rooms[room]
    start = dict(name='Whole room', pitch=0, fov=90); q = dict(hall=(3.4, -1.7), kitchen=(.75, -5.6), bath=(7.2, .9))[sc]; a = math.radians(p[3]); pos = Vector((*q, 1.55)); fwd = Vector((math.cos(a), math.sin(a), 0)); ex = p[5]; mats = ['stone', 'floor']; names = ['Stone', 'Floor']; quads = dict(tv=[(x, walk.TV[4], z) for x, z in ((walk.TV[0], walk.TV[3]), (walk.TV[1], walk.TV[3]), (walk.TV[1], walk.TV[2]), (walk.TV[0], walk.TV[2]))]) if sc == 'hall' else {}
else:
    from home import SCENES
    C = SCENES[sc][0](light); names = SCENES[sc][3]; mats = ['m%d' % (i + 1) for i in range(C.n)]; V = C.views['main']; quads = C.quads
    if hasattr(C, 'dims'): dress(C)
    if sc in ('patio', 'courtyard'): behind(C, *((-4.6, 4.4, -4, 3.6) if sc == 'patio' else (-4.8, 4.4, -4.2, 4.2)))
    key, label, pos, look, fov = next((q for q in SPOTS[sc] if q[0] == spot), SPOTS[sc][0]); pos, look = Vector(pos), Vector(look); fwd = look - pos; flat = math.hypot(fwd.x, fwd.y); down = math.degrees(math.atan2(fwd.z, flat)); fwd = Vector((fwd.x, fwd.y, 0)).normalized(); ex = V['exposure']; start = dict(name=label, pitch=round(down, 1), fov=fov)
C.view('round', tuple(pos), tuple(pos + fwd), exposure=ex, pano=True); n = len(mats); right = fwd.cross(Vector((0, 0, 1)))
_r = bpy.ops.render.render
def shoot(k, w, spp, go=True):
    w = int(w); h = 2 * round(w / 6); C.render('round', f'{out}/{k}.jpg', w, h, spp, go=False); band(w, h); C.scn.render.filepath = f'{out}/{k}.jpg'
    if go: print('MISSING', sorted(set(C.missing))); _r(write_still=True); print('DONE', k, flush=True)
def band(w, h): c = C.scn.camera.data; c.latitude_min, c.latitude_max = -math.pi * h / w, math.pi * h / w; c.longitude_min, c.longitude_max = -math.pi, math.pi
if 'look' in W: shoot(name + '_look', min(w, 4096), int(spp))
for k in [k for k in W if k not in ('look', 'UV')]:
    if k != 'M' and int(k[0]) > n: continue
    for m in mats: C.neutral(.25, m)
    if k != 'M': C.neutral(.04 if k[1] == 'a' else .80, mats[int(k[0]) - 1])
    shoot(f'{name}_{k}', w if k == 'M' else w // 2, int(spp) * 2 // 3 if k == 'M' else int(spp) * 3 // 4)
if 'UV' in W:
    def ang(v): d = (Vector(v) - pos).normalized(); return [round(d.dot(right), 5), round(d.z, 5), round(d.dot(fwd), 5)]          # right, up, forward as seen by the page
    h = 2 * round(w / 6); json.dump(dict(scene=sc, spot=spot, start=start, surfaces=list(names), quads={k: [ang(v) for v in P] for k, P in quads.items()}, light=light, w=w, h=h, ids='home' if mats[0] == 'm1' else 'walk'), open(f'{out}/{name}.json', 'w'))
    old = C.render                                                    # the map uses the same camera with the same band of latitude
    def render(key, o, w, h, spp, look='None'): old(key, o, w, h, spp, look=look, go=False); band(w, h); C.scn.render.filepath = o; _r(write_still=True)
    C.render = render; C.stone_map('round', f'{out}/{name}_UV.npz', w, h, ids=mats[0] == 'm1')
