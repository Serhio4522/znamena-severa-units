"""Сборка: python -B build.py  ->  sheets/*.png + *.json, idle64/*.png, parts/*.png, index.html"""
import sys, json, base64
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageOps
sys.path.insert(0, str(Path(__file__).parent))
import rig, units
from kit import N, OX, OY

HERE = Path(__file__).parent
ROWS = [('idle', 7, True), ('walk', 11, True), ('attack_side', 13, False), ('attack_up', 13, False), ('attack_down', 13, False), ('skill', 9, False), ('hurt', 12, False), ('death', 11, False)]
GROUPS = dict(body=('wback', 'back', 'legs', 'body', 'head'), off_arm=('off',), arm=('arm',), weapon=('weapon',), hand=('hand',))


def poses(u, a):
    return rig.attack(u, a[7:]) if a.startswith('attack_') else getattr(rig, a)(u)


def make(i):
    u = units.ALL[i]()
    sheet = Image.new('RGBA', (N * 10, N * len(ROWS)))
    meta = dict(id=u.id, name=u.name, tier=u.tier, skill=u.skill, look=u.look, parent=units.PARENT.get(u.id), frame=N, anchor=[OX + 30, OY + 60], attack=u.kind, anims={})
    cut = 0
    for r, (a, fps, loop) in enumerate(ROWS):
        ps = poses(u, a)
        meta['anims'][a] = dict(row=r, frames=len(ps), fps=fps, loop=loop, **(dict(hit=rig.HIT) if a.startswith('attack') else {}))
        for c, p in enumerate(ps):
            im = rig.frame(u, p).compose()
            b = im.getbbox()
            if (b[0] == 0 or b[1] == 0 or b[2] == N or b[3] == N): cut += 1
            sheet.paste(im, (c * N, r * N))
    # спокойная стойка ровно 64x64 (без сияния) и отдельные части
    fr = rig.frame(u, rig.idle(u)[1])
    im = fr.compose(('fxback',)); b = im.getbbox()
    assert b[2] - b[0] <= 64 and b[3] - b[1] <= 64, (u.id, b)
    x = max(b[2] - 64, min(b[0], OX)); y = max(b[3] - 64, min(b[1], OY))
    meta['box64'] = [x, y]
    im.crop((x, y, x + 64, y + 64)).save(HERE / 'idle64' / (u.id + '.png'))
    parts = Image.new('RGBA', (N * len(GROUPS), N))
    for c, (g, ls) in enumerate(GROUPS.items()):
        parts.paste(fr.compose([n for n in fr.order if n not in ls]), (c * N, 0))
    parts.save(HERE / 'parts' / (u.id + '.png'))
    sheet.save(HERE / 'sheets' / (u.id + '.png'), optimize=True)
    (HERE / 'sheets' / (u.id + '.json')).write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf8')
    return meta, cut


if __name__ == '__main__':
    for d in ('sheets', 'idle64', 'parts'): (HERE / d).mkdir(exist_ok=True)
    if '--page' not in sys.argv:
        with ProcessPoolExecutor(4) as ex:
            for m, cut in ex.map(make, range(len(units.ALL))):
                print(m['id'], 'обрезано кадров:', cut)
    data = []
    for U in units.ALL:
        m = json.loads((HERE / 'sheets' / (U.id + '.json')).read_text(encoding='utf8'))
        for k, d in (('src', 'sheets'), ('parts', 'parts')):
            m[k] = 'data:image/png;base64,' + base64.b64encode((HERE / d / (U.id + '.png')).read_bytes()).decode()
        data.append(m)
    (HERE / 'index.html').write_text((HERE / 'page.html').read_text(encoding='utf8').replace('/*DATA*/[]', json.dumps(data, ensure_ascii=False)), encoding='utf8')
    print('index.html готов')
