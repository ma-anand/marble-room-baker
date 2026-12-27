"""python3 cinema/pack360.py <raw folder> <out folder> : raw pictures of shoot360.py -> <scene>_360.bin and, half size, <scene>_360_m.bin
One file: length of the list (4 bytes), the list {info: .., files: {name: [start, length]}}, the pictures. id = number of the part, uv = point of the slab (half as wide), m = all stones grey, 1a 1b .. = stone 1 dark and light (half as wide)"""
import sys, os, glob, json, struct, io, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); files = {os.path.basename(f): f for f in glob.glob(src + '/**/*.*', recursive=True)}; bad = 0
def enc(im, kind='WEBP', **k): b = io.BytesIO(); im.save(b, kind, **k); return b.getvalue()          # AVIF with full colour: WebP photos gave red specks on dark edges
for k in sorted(f[:-7] for f in files if f.endswith('_UV.npz')):
    J = json.load(open(files[k + '.json'])); n = len(J['surfaces']); KEYS = ['M'] + [f'{i}{x}' for i in range(1, n + 1) for x in 'ab']; miss = [q for q in KEYS if f'{k}_{q}.jpg' not in files]
    if miss: print('INCOMPLETE', k, miss); bad = 1; continue
    a = np.load(files[k + '_UV.npz'])['a']; b = a[..., 2]; ID = np.clip(np.round(b * 4), 0, 4).astype(np.uint8) if J['ids'] == 'home' else np.where(b > .75, 1, np.where(b > .25, 2, 0)).astype(np.uint8); uv = a[..., :2].copy(); J['part'] = [round(float((ID == i).mean()), 3) for i in range(1, n + 1)]
    for _ in range(3):                                                  # carry the slab a few pixels over its edge, for the soft edge pixels
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(ID, d, ax); m = (ID == 0) & (r > 0); uv[m] = np.roll(uv, d, ax)[m]; ID[m] = r[m]
    q = np.clip(uv * 65535, 0, 65535).round().astype(np.uint16); L = {x: Image.open(files[f'{k}_{x}.jpg']).convert('RGB') for x in KEYS}; assert L['M'].size == ID.shape[::-1]
    for tag, st in (('', 1), ('_m', 2)):
        mm = ID[::st, ::st]; h, w = mm.shape; z = q[::st * 2, ::st * 2]; mh = mm[::2, ::2]; hh = z.shape[0]; o = np.zeros((hh * 2, z.shape[1], 3), np.uint8); G = np.array([0, 64, 128, 191, 255], np.uint8)
        for i in (0, 1): t = o[i * hh:(i + 1) * hh]; c = np.where(mh > 0, z[..., i], 0); t[..., 0] = c >> 8; t[..., 1] = c & 255; t[..., 2] = G[mh]
        P = {'id': enc(Image.fromarray(np.stack([G[mm]] * 3, 2)), lossless=True, quality=70, method=4), 'uv': enc(Image.fromarray(o), lossless=True, quality=90, method=5)}          # which part: every pixel; which point of the slab: every second pixel, the page fills in the rest
        for x, im in L.items(): w2 = im.width // st; P[x.lower()] = enc(im if st == 1 else im.resize((w2, im.height // 2), Image.LANCZOS), 'AVIF', quality=88 if x == 'M' else 82, subsampling='4:4:4', speed=6)
        at, F = 0, {}
        for x, y in P.items(): F[x] = [at, len(y)]; at += len(y)
        info = {**{x: J[x] for x in ('scene', 'spot', 'start', 'quads', 'part')}, 'w': w, 'h': h}; head = json.dumps(dict(info=info, files=F)).encode(); open(f'{out}/{k}_360{tag}.bin', 'wb').write(struct.pack('<I', len(head)) + head + b''.join(P.values())); print('PACKED', k + tag, J['part'], {x: v[1] // 1024 for x, v in F.items()}, 'KB, all', at // 1024)
    f = files.get(k + '_look.jpg')
    if f: Image.open(f).save(f'{out}/{k}_360look.jpg', quality=90)
sys.exit(bad)
