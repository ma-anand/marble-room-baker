"""Turns the raw pictures (M, A0, A2, B0, B2, UV of each view) into small web files, and the scanned stones into slab pictures."""
import sys, os, glob, json, colorsys, numpy as np
from PIL import Image, ImageEnhance, ImageFilter
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); files = {os.path.basename(f): f for f in glob.glob(src + '/**/*.*', recursive=True)}; V = {}
KEYS = ('M', 'A0', 'A2', 'B0', 'B2')          # middle grey, then wall dark / light, then floor dark / light
for k in sorted({f.rsplit('_', 1)[0] for f in files if f.endswith('_UV.npz')}):
    if not all(f'{k}_{q}.jpg' in files for q in KEYS): print('INCOMPLETE', k); continue
    a = np.load(files[k + '_UV.npz'])['a']; ID = np.where(a[..., 2] > .75, 2, np.where(a[..., 2] > .25, 1, 0)).astype(np.uint8); part = [round(float((ID == q).mean()), 3) for q in (2, 1)]; uv = a[..., :2].copy()
    for _ in range(3):                                                  # carry the slab a few pixels over its edge, for the soft edge pixels
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(ID, d, ax); n = (ID == 0) & (r > 0); uv[n] = np.roll(uv, d, ax)[n]; ID[n] = r[n]
    q = np.clip(uv * 65535, 0, 65535).round().astype(np.uint16); L = [Image.open(files[f'{k}_{x}.jpg']).convert('RGB') for x in KEYS]
    for tag, st in (('', 1), ('_m', 2)):
        z = q[::st, ::st]; mm = ID[::st, ::st]; o = np.zeros((z.shape[0] * 2, z.shape[1], 3), np.uint8)
        for i in (0, 1): t = o[i * z.shape[0]:(i + 1) * z.shape[0]]; c = np.where(mm > 0, z[..., i], 0); t[..., 0] = c >> 8; t[..., 1] = c & 255; t[..., 2] = np.array([0, 128, 255], np.uint8)[mm]
        Image.fromarray(o).save(f'{out}/{k}_uv{tag}.webp', lossless=True, quality=60, method=4)
        for x, im in zip(KEYS, L): (im if st == 1 else im.resize((im.width // 2, im.height // 2), Image.LANCZOS)).save(f'{out}/{k}_{x.lower()}{tag}.jpg', quality=91 if x == 'M' else 87, subsampling=0 if x == 'M' and st == 1 else 2, optimize=True, progressive=True)
    V[k] = dict(w=L[0].width, h=L[0].height, wall=part[0], floor=part[1]); print('PACKED', k, V[k], sum(os.path.getsize(f) for f in glob.glob(f'{out}/{k}_*')) // 1024, 'KB')
json.dump(V, open(out + '/views.json', 'w'), indent=1)
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import re, ast
t = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'villa.py'), encoding='utf-8').read(); S = ast.literal_eval(re.search(r'^STONES = (\{.*?^\})', t, re.S | re.M).group(1))
for k, (asset, size, pol, *vs) in S.items():
    f = glob.glob(f"{os.environ['ASSETS']}/tex/{asset}/*_Color.jpg"); im = Image.open(f[0]).convert('RGB').resize((2048, 2048), Image.LANCZOS)
    if vs: x = np.asarray(im).astype(np.float32) / 255; x = x ** 2.2 * vs[0]; g = x.mean(-1, keepdims=True); x = np.clip(g + (x - g) * vs[1], 0, 1) ** (1 / 2.2); im = Image.fromarray((x * 255).astype(np.uint8))
    im.save(f'{out}/s_{k}.jpg', quality=88, optimize=True); im.crop((400, 400, 1300, 1300)).resize((160, 160), Image.LANCZOS).save(f'{out}/c_{k}.jpg', quality=85)
f = glob.glob(f"{os.environ['ASSETS']}/tex/Marble019/*_Color.jpg"); im = Image.open(f[0]).convert('RGB').resize((2048, 2048), Image.LANCZOS); im.save(out + '/s_ivory.jpg', quality=88, optimize=True); im.crop((400, 400, 1300, 1300)).resize((160, 160), Image.LANCZOS).save(out + '/c_ivory.jpg', quality=85)          # the floor the house was built with
print('STONES', len(S) + 1)
