# blender -b --factory-startup --python cinema/shoot.py -- <scene> <day|dusk> <view> <stone or -> <width> <samples> <out.jpg>
import sys, os, importlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sc, light, view, stone, w, spp, out = sys.argv[sys.argv.index('--') + 1:]
C = importlib.import_module(sc).build(light, *([] if stone == '-' else [stone])); w = int(w)
C.render(view, os.path.abspath(out), w, w // 2 if C.views[view]['pano'] else w * 9 // 16, int(spp))
