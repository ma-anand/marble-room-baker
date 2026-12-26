"""Turns the raw pictures (L0, L1, L2, UV of each view) into small web files, and the scanned stones into slab pictures."""
import sys, os, glob, json, colorsys, numpy as np
from PIL import Image, ImageEnhance, ImageFilter
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); files = {os.path.basename(f): f for f in glob.glob(src + '/**/*.*', recursive=True)}; V = {}
for k in sorted({f.rsplit('_', 1)[0] for f in files if f.endswith('_UV.npz')}):
    if not all(f'{k}_{q}.jpg' in files for q in ('L0', 'L1', 'L2')): print('INCOMPLETE', k); continue
    a = np.load(files[k + '_UV.npz'])['a']; m = a[..., 2] > .5; uv = a[..., :2].copy()
    for _ in range(3):                                                  # carry the slab a few pixels over its edge, for the soft edge pixels
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): n = np.roll(m, d, ax) & ~m; uv[n] = np.roll(uv, d, ax)[n]; m = m | n
    q = np.clip(uv * 65535, 0, 65535).round().astype(np.uint16); near = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).resize((m.shape[1] // 8, m.shape[0] // 8), Image.BOX).filter(ImageFilter.MaxFilter(5)).resize((m.shape[1], m.shape[0]), Image.NEAREST)) > 0
    L = [Image.open(files[f'{k}_{x}.jpg']).convert('RGB') for x in ('L0', 'L1', 'L2')]
    for tag, st in (('', 1), ('_m', 2)):
        z = q[::st, ::st]; mm = m[::st, ::st]; o = np.zeros((z.shape[0] * 2, z.shape[1], 3), np.uint8)
        for i in (0, 1): t = o[i * z.shape[0]:(i + 1) * z.shape[0]]; c = np.where(mm, z[..., i], 0); t[..., 0] = c >> 8; t[..., 1] = c & 255; t[..., 2] = mm * 255
        Image.fromarray(o).save(f'{out}/{k}_uv{tag}.webp', lossless=True, quality=60, method=4)
        for i, im in enumerate(L):
            j = im if st == 1 else im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
            if i != 1: n = near[::st, ::st]; b = np.asarray(j).copy(); b[~n] = 0; j = Image.fromarray(b)      # outside the stone one picture is enough
            j.save(f'{out}/{k}_l{i}{tag}.jpg', quality=90 if i == 1 else 88, subsampling=0 if st == 1 else 2, optimize=True, progressive=True)
    V[k] = dict(w=L[0].width, h=L[0].height, stone=round(float(m.mean()), 3)); print('PACKED', k, V[k], sum(os.path.getsize(f) for f in glob.glob(f'{out}/{k}_*')) // 1024, 'KB')
json.dump(V, open(out + '/views.json', 'w'), indent=1)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re, ast
t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'villa.py'), encoding='utf-8').read(); S = ast.literal_eval(re.search(r'^STONES = (\{.*?^\})', t, re.S | re.M).group(1))
for k, (asset, size, pol, *vs) in S.items():
    f = glob.glob(f"{os.environ['ASSETS']}/tex/{asset}/*_Color.jpg"); im = Image.open(f[0]).convert('RGB').resize((2048, 2048), Image.LANCZOS)
    if vs: x = np.asarray(im).astype(np.float32) / 255; x = x ** 2.2 * vs[0]; g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * vs[1], 0, 1) ** (1 / 2.2); im = Image.fromarray((x * 255).astype(np.uint8))
    im.save(f'{out}/s_{k}.jpg', quality=88, optimize=True); im.crop((400, 400, 1300, 1300)).resize((160, 160), Image.LANCZOS).save(f'{out}/c_{k}.jpg', quality=85)
print('STONES', len(S))
