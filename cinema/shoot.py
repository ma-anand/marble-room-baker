# blender -b --factory-startup --python cinema/shoot.py -- <scene> <day|dusk> <view> <stone | - | L0 L1 L2 UV> <width> <samples> <out.jpg>
# L0 L1 L2 = the stone in dark, middle and light grey, UV = the map of the stone: together the page can show any slab in the picture
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sc, light, view, stone, w, spp, out = sys.argv[sys.argv.index('--') + 1:]
any_ = stone in ('L0', 'L1', 'L2', 'UV'); C = importlib.import_module(sc).build(light, *([] if stone == '-' else ['white' if any_ else stone]))
pano = C.views[view]['pano']; w = int(w); w = (8192 if w >= 3840 else w * 8 // 5) if pano else w; h = w // 2 if pano else w * 9 // 16; out = os.path.abspath(out)
if stone == 'UV': C.stone_map(view, out[:-4] + '.npz', w, h)
else:
    if any_: C.neutral(C.LEVELS[stone])
    C.render(view, out, w, h, int(spp) * 2 // 3 if pano and w >= 8192 else int(spp))      # an 8K picture has so many pixels that fewer samples each give the same clean result
