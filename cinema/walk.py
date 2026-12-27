"""The walk through the house: where the camera stands in every frame, and how far the gate and the door are open.
Plain Python (no Blender), so the page's TV overlay and the film use the same numbers.
Points: (x, y, height, look at x, y, z, exposure). 'v' = villa coordinates, 'h' = inside the house; h = v + (5.45, -9.9, -.45)."""
import math
FPS, LENS, OFF = 30, 21, (5.45, -9.9, -.45)
SPEED, TURN = 1.0, 17             # metres and degrees a second: a film camera turns slowly, or fine lines and lights flicker
CLIPS = {
 'c1': ('v', [(.9, -18.2, 1.55, .9, 0, 2.5, 1.0), (.93, -14.5, 1.55, .9, 0, 2.5, 1.0), (.98, -10.5, 1.55, .2, 0, 2.6, 1.0), (1.0, -7.0, 1.55, .6, 1, 2.5, 1.0), (1.0, -4.4, 1.6, .98, 2.3, 2.35, .95)]),
 'c2': ('v', [(1.0, -4.4, 1.6, .98, 2.3, 2.35, .95), (1.03, -3.2, 1.62, 1.0, 2.3, 2.25, .92), (1.08, -1.5, 2.0, 1.03, 7.8, 2.2, .85), (1.15, 1.2, 2.0, 1.05, 7.8, 2.05, .75), (1.15, 3.2, 2.0, 1.0, 7.8, 2.0, .65), (1.0, 5.2, 2.0, .3, 7.8, 2.0, .62), (.35, 6.45, 2.0, -3.4, 8.6, 2.1, .6), (-1.25, 6.85, 2.0, -7.05, 12.5, 2.45, .6)]),
 'c3': ('h', [(4.2, -3.05, 1.55, -1.6, 2.6, 2.0, .6), (2.8, -3.3, 1.55, -.9, 3.6, 2.1, .6), (1.2, -3.5, 1.5, -.25, 4, 2.15, .6)]),
 'c4': ('h', [(1.2, -3.5, 1.5, -.25, 4, 2.15, .6), (1.22, -3.45, 1.5, -4.5, -2.6, 1.7, .62), (1.2, -3.75, 1.48, .6, -10.5, 1.45, .66), (.9, -4.62, 1.45, -1.55, -10.5, 1.35, .7)]),
 'c5': ('h', [(.9, -4.62, 1.45, -1.55, -10.5, 1.35, .7), (1.0, -4.65, 1.47, -4.0, -4.3, 1.4, .68), (1.2, -4.0, 1.5, 1.6, 3.0, 1.8, .64), (2.2, -3.1, 1.52, 4.7, 2.0, 1.7, .6), (3.7, -2.2, 1.55, 4.3, 4.0, 1.8, .6), (4.05, 0, 1.55, 4.9, 2.4, 1.6, .6), (4.35, 1.35, 1.5, 10.5, 1.7, 1.5, .63), (5.5, 1.2, 1.4, 10.52, 1.95, 1.5, .65)]),
}
CUT = 3.0                          # in c2 the film goes from the villa to the inside when the camera is at this y, in the passage
STOPS = {'gate': ('v', 'c1', 0, 'cladding'), 'door': ('v', 'c1', -1, 'cladding'), 'hall': ('h', 'c3', 0, 'hall'), 'wall': ('h', 'c3', -1, 'hall'), 'kitchen': ('h', 'c4', -1, 'kitchen'), 'bath': ('h', 'c5', -1, 'bath')}
DOORWAYS = [('x', (5.05, 4.8), -3.68, -2.42), ('y', (-4.31, -4.0), .62, 1.78)]      # way through, both faces, left and right edge as you walk in: passage to hall, kitchen to hall
TV = (-1.05, 1.05, 1.05, 2.23, 3.89)

def _raw(p): dx, dy = p[3] - p[0], p[4] - p[1]; return [p[0], p[1], p[2], math.degrees(math.atan2(dy, dx)), (p[5] - p[2]) / math.hypot(dx, dy), p[6]]
def _cr(a, b, c, d, t): return .5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - d) * t * t + (3 * b - a - 3 * c + d) * t ** 3)

def path(clip):
    """one pose [x, y, z, yaw, slope, exposure] for every frame"""
    K = [_raw(p) for p in CLIPS[clip][1]]
    for a, b in zip(K, K[1:]):
        while b[3] - a[3] > 180: b[3] -= 360
        while b[3] - a[3] < -180: b[3] += 360
    P = [K[0]]; n = 80
    for i in range(len(K) - 1):
        q = [K[max(0, i - 1)], K[i], K[i + 1], K[min(len(K) - 1, i + 2)]]
        for j in range(1, n + 1): P.append([_cr(*(r[k] for r in q), j / n) for k in range(6)])
    S = [0]
    for a, b in zip(P, P[1:]): S.append(S[-1] + max(math.dist(a[:3], b[:3]) / SPEED, abs(b[3] - a[3]) / TURN, 1e-5))      # seconds at walking pace
    T, e = S[-1], 1.6; dur = T + e; N = round(dur * FPS); out = []; i = 0                 # e = seconds to start and to stop
    for f in range(N + 1):
        t = f / N * dur
        def ramp(t): return e * ((t / e) ** 3 - .5 * (t / e) ** 4)          # soft start: speed goes 0 to 1 without a jerk
        s = ramp(t) if t < e else T - ramp(dur - t) if t > dur - e else t - e / 2
        s = min(T, max(0, s))
        while i < len(S) - 2 and S[i + 1] < s: i += 1
        k = (s - S[i]) / (S[i + 1] - S[i]); out.append([a + (b - a) * k for a, b in zip(P[i], P[i + 1])])
    # no corners in the way or in the turning: a soft average over about a second, the ends stay where they are
    r = 30; W = [math.exp(-(j / 14) ** 2) for j in range(-r, r + 1)]; w = sum(W); R = []
    for f in range(len(out)):
        q = [0] * 6
        for j in range(-r, r + 1):
            g = f + j; v = out[min(max(g, 0), len(out) - 1)]
            if g < 0: v = [2 * a - b for a, b in zip(out[0], out[min(-g, len(out) - 1)])]
            if g > len(out) - 1: v = [2 * a - b for a, b in zip(out[-1], out[max(2 * len(out) - 2 - g, 0)])]
            for k in range(6): q[k] += v[k] * W[j + r] / w
        R.append(q)
    a, b = K[0], K[-1]                       # the horizon and the brightness go once from the first stop to the next, never up and down on the way
    for f, q in enumerate(R): k = ease(f, 0, len(R) - 1); q[4] = a[4] + (b[4] - a[4]) * k; q[5] = a[5] + (b[5] - a[5]) * k
    return R

def ease(t, a, b): t = min(1, max(0, (t - a) / (b - a))); return t * t * t * (t * (6 * t - 15) + 10)
def opening(clip, f):
    """(gate, door) angles in degrees"""
    t = f / FPS; return (96 * ease(t, .2, 4.2) if clip == 'c1' else 96 if clip == 'c2' else 0, 88 * ease(t, .2, 3.4) if clip == 'c2' else 0)
def frames(clip, step=1):
    """[(scene, frame, pose in that scene)]; around the cut both scenes are rendered and mixed"""
    P = path(clip); sc = CLIPS[clip][0]; out = []
    if clip != 'c2': return [(sc, f, p) for f, p in enumerate(P) if f % step == 0]
    c = next(f for f, p in enumerate(P) if p[1] > CUT)
    for f, p in enumerate(P):
        if f % step: continue
        if f < c + 10: out.append(('v', f, p))
        if f >= c: out.append(('h', f, [p[0] + OFF[0], p[1] + OFF[1], p[2] + OFF[2], *p[3:]]))
    return out
def cut(): return next(f for f, p in enumerate(path('c2')) if p[1] > CUT)
def stop(k): s, c, i, _ = STOPS[k]; return path(c)[i]
def quad(p, W=1920):
    """the four corners of the hall's TV on a 1920 x 1080 picture, or None when it cannot be seen; a fifth pair = the left and right limit of a doorway in front of it"""
    x0, y0, z0, yaw, sl, _ = p; fx, fy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw)); k = LENS / 36; q = []
    for x, z in ((TV[0], TV[3]), (TV[1], TV[3]), (TV[1], TV[2]), (TV[0], TV[2])):
        a, b = x - x0, TV[4] - y0; f = a * fx + b * fy; r = a * fy - b * fx
        if f < .3: return None
        q.append([round(W * (.5 + k * r / f), 1), round(W * 9 / 32 - W * k * ((z - z0) / f - sl), 1)])
    lo, hi = 0, W                                                      # seen through a doorway: only what lies between its upright edges
    for ax, d, a, b in DOORWAYS:
        for v in d:
            if (x0 <= v if ax == 'x' else y0 >= v or x0 > 4.8): continue           # already through this face, or in the passage
            for side, u in ((0, a), (1, b)):
                X, Y = (v, u) if ax == 'x' else (u, v); f = (X - x0) * fx + (Y - y0) * fy
                if f < .05: continue
                s = W * (.5 + k * ((X - x0) * fy - (Y - y0) * fx) / f)
                if side: hi = min(hi, s)
                else: lo = max(lo, s)
    l, r = max(lo, min(c[0] for c in q)), min(hi, max(c[0] for c in q))
    if r - l < 1 or TV[4] <= y0: return None
    return q + ([[round(lo, 1), round(hi, 1)]] if lo > 0 or hi < W else [])
if __name__ == '__main__':
    import json, sys
    if len(sys.argv) > 1: n, step = int(sys.argv[1]), int(sys.argv[2]); J = [f'{c}:{i}:{math.ceil(len(frames(c, step)) / n)}' for c in CLIPS for i in range(math.ceil(len(frames(c, step)) / n))]; print(json.dumps(J))
    else: [print(c, len(path(c)), round(len(path(c)) / FPS, 1), 's') for c in CLIPS]; print('cut', cut(), {k: [round(v, 2) for v in stop(k)] for k in STOPS}, quad(stop('hall')), quad(stop('wall')))
