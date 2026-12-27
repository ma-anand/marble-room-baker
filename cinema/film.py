# blender -b --factory-startup --python cinema/film.py -- <clip:part:parts> <width> <samples> <step> <folder>
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import bpy, math, walk
job, w, spp, step, out = sys.argv[sys.argv.index('--') + 1:]; clip, i, n = job.split(':'); F = walk.frames(clip, int(step)); a, b = len(F) * int(i) // int(n), len(F) * (int(i) + 1) // int(n); C = None; now = None; done = {}; out = os.path.abspath(out)
for sc, f, p in F[a:b]:
    if sc != now: import villa, house; C = (villa if sc == 'v' else house).build('dusk'); now = sc; C.film_setup(int(w), int(spp))
    P = done.setdefault(clip, None) or walk.path(clip); done[clip] = P; o = [p[i] - P[f][i] for i in range(3)] + [0, 0, 0]; near = [[a + b for a, b in zip(P[min(max(g, 0), len(P) - 1)], o)] for g in (f - 1, f + 1)]
    C.blur(near[0], p, near[1], walk.LENS)
    if sc == 'v': C.swing(*walk.opening(clip, f))
    C.shot(f'{out}/{clip}_{sc}_{f:05d}.jpg', f)
print('DONE', b - a)
