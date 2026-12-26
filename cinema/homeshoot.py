# blender -b --factory-startup --python cinema/homeshoot.py -- <scene> <day|dusk> <what,what,..> <width> <samples> <out folder>
# what: look = the scene in its own stones; M = every stone middle grey; 1a 1b 2a 2b .. = stone 1, 2 .. dark / light; UV = map of the stones and the corners of TV and photo frames
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, numpy as np
from home import SCENES
from mathutils import Vector
from bpy_extras.object_utils import world_to_camera_view as wc
sc, light, what, w, spp, out = sys.argv[sys.argv.index('--') + 1:]; w = int(w); h = w * 9 // 16; os.makedirs(out, exist_ok=True); out = os.path.abspath(out); C = SCENES[sc][0](light); names = SCENES[sc][3]; assert len(names) == C.n
def grey(i, a): C.neutral(a, 'm%d' % i)
W = what.split(',')
if 'look' in W: C.render('main', f'{out}/{sc}_look.jpg', w, h, int(spp))
for k in [k for k in W if k not in ('look', 'UV')]:
    if k[0] != 'M' and int(k[0]) > C.n: continue
    for i in range(1, C.n + 1): grey(i, .25)
    if k != 'M': grey(int(k[0]), .04 if k[1] == 'a' else .80)
    C.render('main', f'{out}/{sc}_{k}.jpg', w, h, int(spp))
if 'UV' in W:
    C.render('main', '', w, h, 1, go=False); cam = C.scn.camera; bpy.context.view_layer.update(); q = {k: [[round(p.x * 1920, 1), round((1 - p.y) * 1080, 1)] for p in (wc(C.scn, cam, Vector(v)) for v in P)] for k, P in C.quads.items()}
    json.dump(dict(scene=sc, room=SCENES[sc][1], design=SCENES[sc][2], surfaces=names, quads=q, light=light), open(f'{out}/{sc}.json', 'w')); C.home_map('main', f'{out}/{sc}_UV.npz', w, h)
