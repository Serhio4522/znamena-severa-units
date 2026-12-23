"""Сборка: python -B build.py  ->  sheets, idle64, parts, arrows, index.html"""
import sys, json, base64
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops
sys.path.insert(0, str(Path(__file__).parent))
import bows, archers
from kit import Art, N, OX, OY

HERE = Path(__file__).parent
ROWS = [('idle', 7, True), ('walk', 11, True), ('attack_side', 12, False), ('attack_up', 12, False), ('attack_down', 12, False), ('skill', 9, False), ('hurt', 12, False), ('death', 11, False)]
GROUPS = dict(body=('wback', 'back', 'legs', 'body', 'head'), off_arm=('off',), arm=('arm',), weapon=('weapon',), hand=('hand',))
A = 64                                                         # клетка картинки стрелы


def poses(u, a):
    return bows.attack(u, a[7:]) if a.startswith('attack_') else bows.POSES[a](u)


def make(i):
    u = archers.ALL[i]()
    sheet = Image.new('RGBA', (N * 10, N * len(ROWS))); cut = 0
    meta = dict(id=u.id, name=u.name, tier=u.tier, skill=u.skill, look=u.look, parent=archers.PARENT.get(u.id), frame=N, anchor=[OX + 30, OY + 60], attack=u.kind, skill_kind=u.sk, anims={}, arrow={})
    for r, (a, fps, loop) in enumerate(ROWS):
        ps = poses(u, a)
        meta['anims'][a] = dict(row=r, frames=len(ps), fps=fps, loop=loop, **(dict(hit=bows.HIT) if a.startswith('attack') else {}))
        for c, p in enumerate(ps):
            im = bows.frame(u, p).compose(); b = im.getbbox()
            if b[0] == 0 or b[1] == 0 or b[2] == N or b[3] == N: cut += 1
            sheet.paste(im, (c * N, r * N))
    # стрела отдельно, по направлениям, и точка вылета от ног
    arrows = Image.new('RGBA', (A * 3, A))
    for c, w in enumerate(bows.DIRS):
        g = Art(); g.layers.clear(); g.order.clear(); g.use('weapon')
        with g.at(A / 2 - OX, A / 2 - OY, bows.DIRS[w], u.size): u.arrow(g, -u.alen / 2)
        arrows.paste(g.compose().crop((0, 0, A, A)), (c * A, 0))
        p = bows.attack(u, w)[bows.HIT]
        b = ImageChops.difference(bows.frame(u, p).compose().convert('RGB'), bows.frame(u, p, False).compose().convert('RGB')).getbbox()
        meta['arrow'][w] = dict(col=c, cell=A, angle=bows.DIRS[w], start=[(b[0] + b[2]) // 2 - OX - 30, (b[1] + b[3]) // 2 - OY - 60])
    arrows.save(HERE / 'arrows' / (u.id + '.png'))
    # спокойная стойка ровно 64x64 (без сияния) и отдельные части
    fr = bows.frame(u, bows.idle(u)[1]); im = fr.compose(('fxback',)); b = im.getbbox()
    assert b[2] - b[0] <= 64 and b[3] - b[1] <= 64, (u.id, b)
    x = max(b[2] - 64, min(b[0], OX)); y = max(b[3] - 64, min(b[1], OY)); meta['box64'] = [x, y]
    im.crop((x, y, x + 64, y + 64)).save(HERE / 'idle64' / (u.id + '.png'))
    parts = Image.new('RGBA', (N * len(GROUPS), N))
    for c, ls in enumerate(GROUPS.values()): parts.paste(fr.compose([n for n in fr.order if n not in ls]), (c * N, 0))
    parts.save(HERE / 'parts' / (u.id + '.png'))
    sheet.save(HERE / 'sheets' / (u.id + '.png'), optimize=True)
    (HERE / 'sheets' / (u.id + '.json')).write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf8')
    return meta, cut


if __name__ == '__main__':
    for d in ('sheets', 'idle64', 'parts', 'arrows'): (HERE / d).mkdir(exist_ok=True)
    only = [a for a in sys.argv[1:] if a[0] != '-']             # python -B build.py gadyuka — пересобрать только названных
    if '--page' not in sys.argv:
        with ProcessPoolExecutor(6) as ex:
            for m, cut in ex.map(make, [i for i, U in enumerate(archers.ALL) if not only or U.id in only]): print(m['id'], 'обрезано кадров:', cut)
    data = []
    for U in archers.ALL:
        m = json.loads((HERE / 'sheets' / (U.id + '.json')).read_text(encoding='utf8'))
        for k, d in (('src', 'sheets'), ('parts', 'parts'), ('asrc', 'arrows')):
            m[k] = 'data:image/png;base64,' + base64.b64encode((HERE / d / (U.id + '.png')).read_bytes()).decode()
        data.append(m)
    (HERE / 'index.html').write_text((HERE / 'page.html').read_text(encoding='utf8').replace('/*DATA*/[]', json.dumps(data, ensure_ascii=False)), encoding='utf8')
    print('index.html готов')
