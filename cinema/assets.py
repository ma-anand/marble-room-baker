"""Downloads the scanned CC0 assets a scene needs (Poly Haven models and skies, ambientCG materials). Runs on GitHub's machines."""
import json, os, sys, io, zipfile, urllib.request, concurrent.futures as cf, time
OUT = os.environ.get('ASSETS', 'assets'); UA = {'User-Agent': 'cc0-scene-builder'}
def get(u):
    for k in range(5):
        try: return urllib.request.urlopen(urllib.request.Request(u, headers=UA), timeout=180).read()
        except Exception as e: err = e; time.sleep(3 * (k + 1))
    raise err
def save(p, b): os.makedirs(os.path.dirname(p), exist_ok=True); open(p, 'wb').write(b)
def model(k, res='2k'):
    j = json.loads(get('https://api.polyhaven.com/files/' + k))['gltf']; g = j.get(res, j[sorted(j)[0]])['gltf']; d = f'{OUT}/models/{k}/'
    save(d + os.path.basename(g['url']), get(g['url']))
    for rel, f in g['include'].items(): save(d + rel, get(f['url']))
def hdri(k, res='4k'):
    j = json.loads(get('https://api.polyhaven.com/files/' + k))['hdri']; save(f'{OUT}/hdri/{k}.hdr', get(j[res]['hdr']['url']))
def acg(k, res='4K'):
    z = zipfile.ZipFile(io.BytesIO(get(f'https://ambientcg.com/get?file={k}_{res}-JPG.zip')))
    for n in z.namelist():
        if n.lower().endswith('.jpg') and any(q in n for q in ('_Color', '_Roughness', '_NormalGL')): save(f'{OUT}/tex/{k}/{os.path.basename(n)}', z.read(n))
def ph(k, res='4k'):
    j = json.loads(get('https://api.polyhaven.com/files/' + k))
    for m in ('Diffuse', 'Rough', 'nor_gl'):
        if m in j: f = j[m][res]['jpg']['url']; save(f'{OUT}/tex/{k}/{os.path.basename(f)}', get(f))
def main(lists):
    F = {'model': model, 'hdri': hdri, 'acg': acg, 'ph': ph}
    jobs = sorted({(t, k) for l in lists for t, ks in l.items() for k in ks})
    with cf.ThreadPoolExecutor(8) as ex:
        fs = {ex.submit(F[t], k): (t, k) for t, k in jobs}
        for f in cf.as_completed(fs): print('ok  ' if not f.exception() else 'FAIL', *fs[f], f.exception() or '')
if __name__ == '__main__': main([json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'needs.json')))])
