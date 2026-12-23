"""Сборка любой ветки:  python -B branch.py merchant|archer|skeleton|spirit [id бойцов]
В конце пересобирает смотрелку «Тест анимаций» (app.py)"""
import sys, json, importlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops, ImageOps
ART = Path(__file__).resolve().parent
sys.path[:0] = [str(ART), str(ART / 'skeleton'), str(ART / 'spirit')]
import engine, bows, rig
from kit import Art, N, OX, OY
MOD = dict(merchant='units', archer='archers', skeleton='skeletons', spirit='spirits')      # папка ветки -> файл бойцов
FRAME = dict(merchant=rig.frame, archer=bows.frame)                                         # остальные рисует engine
GROUPS = dict(body=('hfire', 'wback', 'back', 'legs', 'body', 'head'), off_arm=('armL', 'off'), arm=('armR', 'arm'), weapon=('weapon',), hand=('hand',))
A = 64                                                         # клетка картинки снаряда
STEP = dict(side=(62, 0), up=(31, -54), down=(31, 54), upl=(-31, -54), downl=(-31, 54))     # куда стоит соседняя клетка


def step(u, fr, way):
    """шаг к врагу, как в игре 6.2.0: столько точек вдоль линии удара, чтобы оружие дошло до середины врага"""
    x, y = STEP[way]; L = (x * x + y * y) ** .5; hit = getattr(fr, 'hit', None)
    if not hit: return 7                                       # бубен: бьёт звуком, почти не сходит с места
    sx, sy = hit[0] - OX - 30, hit[1] - OY - 60; return round(max(7, min(.42 * L, ((x - sx) * x + (y - 26 - sy) * y) / L - 5)))


def poses(br, u, a):
    if br not in FRAME: return engine.poses(u, a)
    m = rig if br == 'merchant' else bows; return m.attack(u, a[7:]) if a.startswith('attack_') else getattr(m, a)(u)


BACK = ('fxback', 'wback', 'back', 'legs', 'body', 'wmid', 'head', 'off', 'smear', 'arm', 'weapon', 'hand', 'hfire', 'armL', 'armR')      # всё, кроме самого эффекта
B = 128                                                        # клетка картинки «что происходит у цели»


def cast(br, u, frame, HERE):
    """дальнее умение по частям, чтобы игра могла применить его на любого врага:
    cast/имя.png — сам боец во все стороны без летящей стрелы, boom/имя.png — первый кадр снаряд (летит вправо), дальше 10 кадров у цели, ноги цели в точке (64, 112)"""
    blow = getattr(u, 'sk', '') == 'blow'; aims = u.kind in ('bow', 'xbow') and getattr(u, 'sk', '') == 'shot'; ways = engine.DIRS + engine.MORE if aims else engine.DIRS if blow else ('side',); land = getattr(u, 'land', bows.LAND); fly = aims or u.kind == 'throw' or getattr(u, 'toss', False); cut = 0
    body = Image.new('RGBA', (N * 10, N * len(ways))); boom = Image.new('RGBA', (B * 11, B)); tx = OX + 30 + round(u.far[0] * 62)
    for r, w in enumerate(ways):
        ps = bows.skill(u, w) if aims else rig.blow(u, w) if blow else poses(br, u, 'skill')
        if (aims or blow) and br in ('skeleton', 'spirit'): [u.tweak(k) for k in ps]
        for c, p in enumerate(ps):
            im = frame(u, dict(p, cast=1)).compose(('fx',) if fly and c >= land - (2 if aims else 4) else ()); b = im.getbbox(); body.paste(im, (c * N, r * N)); cut += (aims and c > 4 or blow) and (b[0] == 0 or b[1] == 0 or b[2] == N or b[3] == N)
            if r: continue
            wide = Image.new('RGBA', (N * 2, N)); [wide.paste(frame(u, dict(p, cast=2), view=v).compose(BACK), (v, 0)) for v in (0, N)]
            if fly and c == getattr(u, 'shotframe', 5 if aims else 6):
                q = wide.crop(wide.getbbox()); assert q.width <= B and q.height <= B, (u.id, q.size); boom.paste(q, ((B - q.width) // 2, (B - q.height) // 2)); size = q.size
            if not fly or c >= land or aims and c < 5: q = wide.crop((tx - 64, OY + 60 - 112, tx + 64, OY + 60 + 16)); boom.paste(q, ((c + 1) * B, 0))
    for d, im in (('cast', body), ('boom', boom)): (HERE / d).mkdir(exist_ok=True); im.save(HERE / d / (u.id + '.png'), optimize=True)
    return dict(ways=list(ways), land=land, go=5 if aims or blow else 4, blow=blow, shot=size if fly else None, beam=getattr(u, 'beam', None)), cut


def make(job):
    br, i = job; mod = importlib.import_module(MOD[br]); HERE = ART / br; u = mod.ALL[i](); frame = FRAME.get(br, engine.frame); far = getattr(u, 'far', ())
    sheet = Image.new('RGBA', (N * 10, N * (len(engine.ROWS) + 2 * (u.kind in ('bow', 'xbow'))))); cut = 0; shoots = u.kind in ('bow', 'xbow', 'throw'); aims = engine.DIRS + engine.MORE * (u.kind in ('bow', 'xbow'))
    meta = dict(id=u.id, name=u.name, tier=u.tier, skill=u.skill, look=u.look, parent=mod.PARENT.get(u.id), frame=N, anchor=[OX + 30, OY + 60], attack=u.kind, skill_kind=getattr(u, 'sk', 'cast'), far=list(far), anims={}, arrow={})
    for r, (a, fps, loop) in enumerate(engine.ROWS + [('attack_' + w, 12, False) for w in aims[5:]]):
        ps = poses(br, u, a); wide = a == 'skill' and far; fps += a.startswith('attack') and br == 'merchant'
        meta['anims'][a] = dict(row=r, frames=len(ps), fps=fps, loop=loop, **(dict(hit=engine.HIT) if a.startswith('attack') else {}))
        for c, p in enumerate(ps):
            fr = frame(u, p); im = fr.compose(); b = im.getbbox()
            if a == 'turn' and c > 1: im = ImageChops.offset(ImageOps.mirror(im), 2 * (OX + 30) - N, 0)      # вторая половина разворота смотрит уже влево
            if a.startswith('attack') and c == engine.HIT and not shoots: meta['anims'][a]['step'] = step(u, fr, a[7:])
            cut += b[0] == 0 or b[1] == 0 or b[2] == N and not wide or b[3] == N
            sheet.paste(im, (c * N, r * N))
        if a == 'skill' and wide and u.skill: meta['cast'], k = cast(br, u, frame, HERE); cut += k
        if a == 'skill' and getattr(u, 'folk', False):          # то же умение без нарисованных чужих бойцов
            W = Image.new('RGBA', (N * 10, N)); [W.paste(frame(u, dict(p, cast=1)).compose(), (c * N, 0)) for c, p in enumerate(ps)]; (HERE / 'cast').mkdir(exist_ok=True); W.save(HERE / 'cast' / (u.id + '.png'), optimize=True); meta['cast'] = dict(ways=['side'])
        if wide:                                               # вторая половина широкого кадра умения: то, что происходит у далёкой цели
            W = Image.new('RGBA', (N * 10, N)); meta['far_hit'] = getattr(u, 'land', bows.LAND); meta['far_dummy'] = getattr(u, 'dummy', True)
            for c, p in enumerate(ps):
                im = frame(u, p, view=N).compose(); b = im.getbbox()
                if b: cut += b[1] == 0 or b[2] == N or b[3] == N; W.paste(im, (c * N, 0))
            (HERE / 'far').mkdir(exist_ok=True); W.save(HERE / 'far' / (u.id + '.png'), optimize=True)
    if shoots:                             # снаряд отдельно и точка вылета от ног
        (HERE / 'arrows').mkdir(exist_ok=True); arrows = Image.new('RGBA', (A * len(aims), A))
        for c, w in enumerate(aims):
            g = Art(); g.layers.clear(); g.order.clear(); g.use('weapon')
            with g.at(A / 2 - OX, A / 2 - OY, bows.DIRS[w], u.size): u.arrow(g, -u.alen / 2)
            arrows.paste(g.compose().crop((0, 0, A, A)), (c * A, 0)); p = poses(br, u, 'attack_' + w)[engine.HIT]
            b = ImageChops.difference(frame(u, p).compose().convert('RGB'), frame(u, p, False).compose().convert('RGB')).getbbox()
            meta['arrow'][w] = dict(col=c, cell=A, angle=bows.DIRS[w], start=[(b[0] + b[2]) // 2 - OX - 30, (b[1] + b[3]) // 2 - OY - 60])
        arrows.save(HERE / 'arrows' / (u.id + '.png'))
    fr = frame(u, poses(br, u, 'idle')[1]); im = fr.compose(('fxback', 'fxfront', 'hfire')); b = im.getbbox()
    assert b[2] - b[0] <= 64 and b[3] - b[1] <= 64, (u.id, b)
    x = max(b[2] - 64, min(b[0], OX)); y = max(b[3] - 64, min(b[1], OY)); meta['box64'] = [x, y]
    im.crop((x, y, x + 64, y + 64)).save(HERE / 'idle64' / (u.id + '.png'))
    parts = Image.new('RGBA', (N * len(GROUPS), N))
    for c, ls in enumerate(GROUPS.values()): parts.paste(fr.compose([n for n in fr.order if n not in ls]), (c * N, 0))
    parts.save(HERE / 'parts' / (u.id + '.png')); sheet.save(HERE / 'sheets' / (u.id + '.png'), optimize=True)
    (HERE / 'sheets' / (u.id + '.json')).write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf8')
    return u.id, cut


if __name__ == '__main__':
    br = sys.argv[1]; only = [a for a in sys.argv[2:] if a[0] != '-']; HERE = ART / br; mod = importlib.import_module(MOD[br])
    for d in ('sheets', 'idle64', 'parts'): (HERE / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(3) as ex:
        for i, cut in ex.map(make, [(br, i) for i, U in enumerate(mod.ALL) if not only or U.id in only]): print(i, 'обрезано кадров:', cut)
    import app; app.build()
