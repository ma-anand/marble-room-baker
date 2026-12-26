"""python3 cinema/homepack.py <raw folder> <out folder> : raw pictures of homeshoot.py -> small web files, one scene at a time.
<scene>_M.jpg, _1a.jpg .. _4b.jpg, _UV.npz, .json  ->  <scene>_m.jpg, _1a.jpg .., _uv.webp, each also half size as .._m.*"""
import sys, os, glob, json, shutil, numpy as np
from PIL import Image
Image.MAX_IMAGE_PIXELS = None
src, out = sys.argv[1:3]; os.makedirs(out, exist_ok=True); files = {os.path.basename(f): f for f in glob.glob(src + '/**/*.*', recursive=True)}; bad = 0
for k in sorted(f[:-7] for f in files if f.endswith('_UV.npz')):
    J = json.load(open(files[k + '.json'])); n = len(J['surfaces']); KEYS = ['M'] + [f'{i}{x}' for i in range(1, n + 1) for x in 'ab']; miss = [q for q in KEYS if f'{k}_{q}.jpg' not in files]
    if miss: print('INCOMPLETE', k, miss); bad = 1; continue
    a = np.load(files[k + '_UV.npz'])['a']; ID = np.clip(np.round(a[..., 2] * 4), 0, 4).astype(np.uint8); part = [round(float((ID == i).mean()), 3) for i in range(1, n + 1)]; uv = a[..., :2].copy()
    for _ in range(3):                                                  # carry the slab a few pixels over its edge, for the soft edge pixels
        for ax, d in ((0, 1), (0, -1), (1, 1), (1, -1)): r = np.roll(ID, d, ax); m = (ID == 0) & (r > 0); uv[m] = np.roll(uv, d, ax)[m]; ID[m] = r[m]
    q = np.clip(uv * 65535, 0, 65535).round().astype(np.uint16); L = [Image.open(files[f'{k}_{x}.jpg']).convert('RGB') for x in KEYS]; assert L[0].size == ID.shape[::-1], (L[0].size, ID.shape)
    for tag, st in (('', 1), ('_m', 2)):
        z = q[::st, ::st]; mm = ID[::st, ::st]; h = z.shape[0]; o = np.zeros((h * 2, z.shape[1], 3), np.uint8)
        for i in (0, 1): t = o[i * h:(i + 1) * h]; c = np.where(mm > 0, z[..., i], 0); t[..., 0] = c >> 8; t[..., 1] = c & 255; t[..., 2] = np.array([0, 64, 128, 191, 255], np.uint8)[mm]
        Image.fromarray(o).save(f'{out}/{k}_uv{tag}.webp', lossless=True, quality=60, method=4)
        for x, im in zip(KEYS, L): (im if st == 1 else im.resize((im.width // 2, im.height // 2), Image.LANCZOS)).save(f'{out}/{k}_{x.lower()}{tag}.jpg', quality=91 if x == 'M' else 87, subsampling=0 if x == 'M' and st == 1 else 2, optimize=True, progressive=True)
    J.update(w=L[0].width, h=L[0].height, part=part); json.dump(J, open(f'{out}/{k}.json', 'w')); f = files.get(k + '_look.jpg')
    if f: Image.open(f).convert('RGB').resize((1920, 1080), Image.LANCZOS).save(f'{out}/{k}_look.jpg', quality=90)
    print('PACKED', k, part, sum(os.path.getsize(f) for f in glob.glob(f'{out}/{k}_*')) // 1024, 'KB')
sys.exit(bad)
