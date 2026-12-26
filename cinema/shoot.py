# blender -b --factory-startup --python cinema/shoot.py -- <scene> <day|dusk> <view> <stone | - | M A0 A2 B0 B2 UV> <width> <samples> <out.jpg>
# scene walk: view = a stop of the walk (gate door hall wall kitchen bath, or hallpano kitchenpano bathpano).
# M A0 A2 B0 B2 = the wall stone (A) and the floor (B) in dark, middle and light grey, UV = the map of both: together the page can show any slab on each of them
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sc, light, view, stone, w, spp, out = sys.argv[sys.argv.index('--') + 1:]
any_ = stone in ('M', 'A0', 'A2', 'B0', 'B2', 'UV')
if sc == 'walk':
    import walk
    s, clip, i, room = walk.STOPS[view.replace('pano', '')]; p = walk.stop(view.replace('pano', '')); C = importlib.import_module('villa' if s == 'v' else 'house').build(light, *([] if stone == '-' else ['white' if any_ else stone]))
    if s == 'h': C.M['stone'] = C.rooms[room]
    if 'pano' in view:
        import math
        q = dict(hall=(3.4, -1.7), kitchen=(.75, -5.6), bath=(7.2, .9)).get(room, p[:2]); a = math.radians(p[3]); C.view(view, (*q, 1.55), (q[0] + math.cos(a), q[1] + math.sin(a), 1.55), pano=True, exposure=p[5])
    else: C.view(view, (0, 0, 0), (0, 1, 0), walk.LENS); C.views[view]['yaw'] = p
else: C = importlib.import_module(sc).build(light, *([] if stone == '-' else ['white' if any_ else stone]))
pano = C.views[view]['pano']; w = int(w); w = (8192 if w >= 3840 else w * 8 // 5) if pano else w; h = w // 2 if pano else w * 9 // 16; out = os.path.abspath(out)
if stone == 'UV': C.stone_map(view, out[:-4] + '.npz', w, h)
else:
    if any_: a, b = C.LEVELS[stone]; C.neutral(a); C.neutral(b, 'floor')
    C.render(view, out, w, h, int(spp) * 2 // 3 if pano and w >= 8192 else int(spp))      # an 8K picture has so many pixels that fewer samples each give the same clean result
