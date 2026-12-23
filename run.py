# blender -b --factory-startup --python run.py -- <room> <S|M|L> <mode> <work> <sky.hdr> <models> [samples] [arch_res] [furn_res]
# mode: glb (geometry only, fast check) | preview_day | preview_night | bake | all (bake + small previews)
import os, sys, importlib
here = os.path.dirname(os.path.abspath(__file__))
sys.path[:0] = [here, os.path.join(here, 'rooms')]
import d8lib
a = d8lib.args()
importlib.import_module(a['room']).build(a)
