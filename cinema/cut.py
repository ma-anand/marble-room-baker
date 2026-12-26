"""python cut.py <frames folder> <out> <step>: joins the frames into one mp4 per part of the walk, mixes the two scenes at the front door, writes walk.json (TV corners in every frame)
python cut.py - <out> <step>: only walk.json"""
import sys, os, json, glob, subprocess, shutil, walk
from PIL import Image
src, out, step = sys.argv[1], sys.argv[2], int(sys.argv[3]); os.makedirs(out, exist_ok=True); J = {}; c0 = walk.cut()
for c in walk.CLIPS:
    in_h = lambda f, p: p if walk.CLIPS[c][0] == 'h' else [p[0] + walk.OFF[0], p[1] + walk.OFF[1], p[2] + walk.OFF[2], *p[3:]] if c == 'c2' and f >= c0 else None
    P = walk.path(c); J[c] = dict(fps=walk.FPS, step=step, n=len(P), tv=[(lambda q: walk.quad(q) if q else None)(in_h(f, p)) for f, p in enumerate(P)])
J['stops'] = {k: walk.quad(walk.stop(k)) if walk.STOPS[k][0] == 'h' else None for k in walk.STOPS}
json.dump(J, open(f'{out}/walk.json', 'w'), separators=(',', ':'))
for c in walk.CLIPS if src != '-' else ():
    P = walk.path(c); have = {}; d = f'/tmp/{c}'; shutil.rmtree(d, True); os.makedirs(d); miss = []
    for n, f in enumerate(range(0, len(P), step)):
        o = f'{d}/{n:05d}.jpg'
        a, b = f'{src}/{c}_v_{f:05d}.jpg', f'{src}/{c}_h_{f:05d}.jpg'; A, B = os.path.exists(a), os.path.exists(b)
        if A and B: Image.blend(Image.open(a), Image.open(b), (f - c0 + 1) / 11).save(o, quality=97, subsampling=0)
        elif A or B: shutil.copy(a if A else b, o)
        else: miss.append(f); n and shutil.copy(f'{d}/{n - 1:05d}.jpg', o)
    w = Image.open(f'{d}/00000.jpg').width; r = walk.FPS / step
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-framerate', str(r), '-i', f'{d}/%05d.jpg', '-c:v', 'libx264', '-preset', 'slow', '-crf', '17', '-maxrate', '20M', '-bufsize', '40M', '-pix_fmt', 'yuv420p', '-vf', 'scale=in_range=full:out_range=tv:out_color_matrix=bt709', '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-g', '30', '-movflags', '+faststart', f'{out}/{c}.mp4'], check=True)
    print(c, len(P), 'missing', len(miss), miss[:8], os.path.getsize(f'{out}/{c}.mp4') // 1024, 'KB')
