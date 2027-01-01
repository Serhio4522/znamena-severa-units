"""Сборка любой ветки:  python -B branch.py merchant|archer|skeleton|spirit|sorcerer|giant [id бойцов]
В конце пересобирает смотрелку «Тест способностей» (app.py)"""
import sys, json, importlib
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from PIL import Image, ImageChops, ImageOps
ART = Path(__file__).resolve().parent
sys.path[:0] = [str(ART), str(ART / 'skeleton'), str(ART / 'spirit'), str(ART / 'sorcerer'), str(ART / 'giant'), str(ART / 'boss'), str(ART / 'elder'), str(ART / 'mammoth'), str(ART / 'gods'), str(ART / 'beast'), str(ART / 'assassin'), str(ART / 'trapper'), str(ART / 'hero'), str(ART / 'folk'), str(ART / 'jester2')]
import engine, bows, rig, skills
from kit import Art, N, OX, OY
MOD = dict(merchant='units', archer='archers', skeleton='skeletons', spirit='spirits', sorcerer='sorcerers', giant='giants', boss='bosses', elder='elders', mammoth='mammoths', gods='gods', beast='beasts', assassin='assassins', trapper='trappers', hero='looks', folk='folk', jester2='jesters2')      # папка ветки -> файл бойцов
FRAME = dict(merchant=rig.frame, archer=bows.frame)                                         # остальные рисует engine
GROUPS = dict(body=('hfire', 'wback', 'back', 'legs', 'body', 'head'), off_arm=('armL', 'off'), arm=('armR', 'arm'), weapon=('weapon',), hand=('hand',))
A = 64                                                         # клетка картинки снаряда
STEP = dict(side=(62, 0), up=(31, -54), down=(31, 54), upl=(-31, -54), downl=(-31, 54))     # куда стоит соседняя клетка


def step(u, fr, way):
    """шаг к врагу, как в игре 6.2.0: столько точек вдоль линии удара, чтобы оружие дошло до середины врага"""
    x, y = STEP[way]; L = (x * x + y * y) ** .5; hit = getattr(fr, 'hit', None)
    if not hit: return 7                                       # бубен: бьёт звуком, почти не сходит с места
    z = getattr(u, 'scale', 1); sx, sy = z * (hit[0] - OX - 30), z * (hit[1] - OY - 60); return round(max(7, min(.42 * L, ((x - sx) * x + (y - 26 - sy) * y) / L - 5)))


def poses(br, u, a):
    if br not in FRAME or a[:4] in ('kick', 'crit', 'stab', 'bare'): return engine.poses(u, a)
    m = rig if br == 'merchant' else bows; return m.attack(u, a[7:]) if a.startswith('attack_') else getattr(m, a)(u)


BACK = ('fxback', 'wback', 'back', 'legs', 'body', 'wmid', 'head', 'off', 'smear', 'arm', 'weapon', 'hand', 'hfire', 'armL', 'armR')      # всё, кроме самого эффекта
B = 128                                                        # клетка картинки «что происходит у цели»


def cast(br, u, frame, HERE):
    """дальнее умение по частям, чтобы игра могла применить его на любого врага:
    cast/имя.png — сам боец во все стороны без летящей стрелы, boom/имя.png — первый кадр снаряд (летит вправо), дальше 10 кадров у цели, ноги цели в точке (64, 112)"""
    blow = getattr(u, 'sk', '') == 'blow'; aims = getattr(u, 'sk', '') == 'shot'; ways = engine.DIRS + engine.more(u) if aims else engine.DIRS if blow else ('side',); ways = tuple(w for w in ways if w not in getattr(u, 'noway', ())); land = getattr(u, 'land', bows.LAND); fly = aims or getattr(u, 'flies', u.kind == 'throw') or getattr(u, 'toss', False); cut = 0; hits = []
    body = Image.new('RGBA', (N * 10, N * len(ways))); boom = Image.new('RGBA', (B * 11, B)); tx = OX + 30 + round(u.far[0] * 62 / getattr(u, 'scale', 1))
    for r, w in enumerate(ways):
        ps = u.motion('skill', w) if hasattr(u, 'motion') else (engine.shoot if u.kind in ('magic', 'throw') else bows.skill)(u, w) if aims else rig.blow(u, w) if blow else poses(br, u, 'skill')
        if (aims or blow) and br not in FRAME and not hasattr(u, 'motion'): [u.tweak(k) for k in ps]
        for c, p in enumerate(ps):
            im = frame(u, dict(p, cast=1)).compose(('fx',) if fly and c >= land - (2 if aims else 4) else ()); b = im.getbbox(); body.paste(im, (c * N, r * N)); cut += (aims and c > 4 or blow) and (b[0] == 0 or b[1] == 0 or b[2] == N or b[3] == N)
            if r: continue
            wide = Image.new('RGBA', (N * 2, N)); [wide.paste(frame(u, dict(p, cast=2), view=v).compose(BACK), (v, 0)) for v in (0, N)]
            if fly and c == getattr(u, 'shotframe', 5 if aims else 6):
                q = wide.crop(wide.getbbox()); assert q.width <= B and q.height <= B, (u.id, q.size); boom.paste(q, ((B - q.width) // 2, (B - q.height) // 2)); size = q.size
            if not fly or c >= land or aims and c < 5: q = wide.crop((tx - 64, OY + 60 - 112, tx + 64, OY + 60 + 32)); hits.append((c, q))
    low = max([q.getbbox()[3] + 1 - B for c, q in hits if q.getbbox()] + [0])            # круг на земле не влез снизу: весь эффект на столько же выше
    [boom.paste(q.crop((0, low, B, low + B)), ((c + 1) * B, 0)) for c, q in hits]
    if low > 9: print(u.id, 'эффект поднят на', low)
    for d, im in (('cast', body), ('boom', boom)): (HERE / d).mkdir(exist_ok=True); im.save(HERE / d / (u.id + '.png'), optimize=True)
    return dict(ways=list(ways), land=land, go=5 if aims or blow else 4, blow=blow, shot=size if fly else None, beam=getattr(u, 'beam', None)), cut


def second(U, D):
    """старое умение у нового бойца: тело, руки и оружие свои, поза умения и эффект от предка D"""
    own = {n: getattr(D, n) for n in ('sk', 'far', 'land', 'cast', 'tweak', 'fx', 'hitfx', 'land_', 'folk', 'dummy', 'toss', 'shotframe', 'beam', 'skill', 'act', 'roar') if hasattr(D, n)}; donor = D()
    if own['sk'] != 'shot' or not D.far: own.setdefault('land', bows.LAND)
    if D.id in getattr(U, 'stead', {}): own['fx'] = getattr(U, U.stead[D.id])      # новый боец показывает это умение по-своему
    return type(U.__name__ + D.__name__, (U,), dict(own, id=U.id + '-' + D.id, __getattr__=lambda self, n: getattr(donor, n)))


def seconds(br, U, mod, frame, HERE):
    """картинки старых умений лежат в cast и boom под именем боец-предок"""
    out = {}; cut = 0; by = {x.id: x for x in getattr(mod, 'EVERY', mod.ALL)}
    for i in skills.SECOND.get(U.id, '').split():
        u = second(U, by[i])(); far = getattr(u, 'far', ()); ps = poses(br, u, 'skill')
        if far: m, k = cast(br, u, frame, HERE); cut += k
        else:
            W = Image.new('RGBA', (N * 10, N)); m = dict(ways=['side']); (HERE / 'cast').mkdir(exist_ok=True)
            for c, p in enumerate(ps): im = frame(u, dict(p, cast=1)).compose(); b = im.getbbox(); cut += b[0] == 0 or b[1] == 0 or b[2] == N or b[3] == N; W.paste(im, (c * N, 0))
            W.save(HERE / 'cast' / (u.id + '.png'), optimize=True)
        out[i] = dict(cast=m, frames=len(ps), far_hit=getattr(u, 'land', bows.LAND) if far else None)
    return out, cut


def make(job):
    br, i = job; mod = importlib.import_module(MOD[br]); HERE = ART / br; u = mod.ALL[i](); frame = FRAME.get(br, engine.frame); far = getattr(u, 'far', ())
    rows = [r for r in engine.ROWS if r[0] != 'turn' or not hasattr(u, 'motion')]      # звери поворачиваются без отдельных кадров
    own = engine.crits().get(u.id); boot = engine.kicks().get(u.id); boot2 = engine.kicks().get(u.id + '+') if own else None; jab = engine.kicks().get(u.id + '=') if own else None; pace = getattr(u, 'pace', 12); tail = ([('crit', 12, False)] if own else []) + ([('kick', 12, False)] if boot else []) + ([('kick2', 12, False)] if boot2 else []) + ([('stab', 12, False)] if jab else []) + ([('bare', 7, True)] if getattr(u, 'lob', 0) or getattr(u, 'roll', 0) else []) + ([('rush', 12, False)] if hasattr(u, 'rush') else []) + ([(a, f, False) for a, f in importlib.import_module('hay').acts(u.id)] if br == 'folk' else []) + [(q, 12, False) for q in getattr(u, 'acts', ())] + ([('crit_' + w, 12, False) for w in importlib.import_module('crit_moves').ways(u, engine.crits())] if own and br == 'hero' else [])      # свой критический удар, строка crit
    sheet = Image.new('RGBA', (N * max(10, len(poses(br, u, 'skill'))), N * (len(rows) + len(tail) + len(engine.more(u))))); cut = 0; shoots = u.kind in ('bow', 'xbow', 'throw', 'magic'); aims = engine.DIRS + engine.more(u)
    meta = dict(id=u.id, name=u.name, tier=u.tier, skill=u.skill, look=u.look, parent=mod.PARENT.get(u.id), frame=N, anchor=[OX + 30, OY + 60], attack=u.kind, skill_kind=getattr(u, 'sk', 'cast'), far=list(far), scale=getattr(u, 'scale', 1), bulk=getattr(u, 'bulk', getattr(u, 'scale', 1)), roll=getattr(u, 'roll', False), lob=getattr(u, 'lob', False), anims={}, arrow={}, **(dict(round=u.round) if getattr(u, 'round', None) else {}), **(dict(fly=u.fly()) if getattr(u, 'fly', None) and u.fly() else {}))
    for r, (a, fps, loop) in enumerate(rows + [('attack_' + w, 12, False) for w in aims[5:]] + tail):
        if a[7:] in getattr(u, 'noway', ()): continue          # звери назад не бьют: сначала разворачиваются
        ps = poses(br, u, a); wide = a == 'skill' and far; fps += a.startswith('attack') and br == 'merchant'; fps = pace if a.startswith('attack') else fps; shut = [c for c, p in enumerate(ps) if p.get('blink')] if a == 'idle' else []
        if shut and len(ps) > 9: ps = [dict(p, blink=False) for p in ps]; shut = []      # в листе 10 столбцов: на моргание места уже нет
        ps += [dict(ps[c]) for c in shut]; [ps[c].update(blink=False) for c in shut]          # моргает отдельным кадром в конце строки: игра вставляет его раз в несколько секунд
        meta['anims'][a] = dict(row=r, frames=len(ps) - len(shut), fps=fps, loop=loop, **(dict(blink=dict(at=shut[0], col=len(ps) - 1)) if shut else {}), **(dict(hit=u.acts[a][1]) if a in getattr(u, 'acts', ()) else dict(hit=own[1]) if a[:4] == 'crit' else dict(hit=boot[1]) if a == 'kick' else dict(hit=boot2[1]) if a == 'kick2' else dict(hit=jab[1], step=9) if a == 'stab' else dict(hit=3) if a == 'rush' else dict(hit=importlib.import_module('hay').HIT) if a == 'hay' else dict(hit=getattr(u, 'hit', engine.HIT)) if a.startswith('attack') else dict(hit=u.act_hit) if a == 'skill' and getattr(u, 'act_hit', None) else {}))
        for c, p in enumerate(ps):
            fr = frame(u, p); im = fr.compose(); b = im.getbbox()
            if a == 'turn' and c > 1: im = ImageChops.offset(ImageOps.mirror(im), 2 * (OX + 30) - N, 0)      # вторая половина разворота смотрит уже влево
            if a.startswith('attack') and c == engine.HIT and not shoots: meta['anims'][a]['step'] = step(u, fr, a[7:])
            if (a[:4] == 'crit' and c == own[1] or a == 'kick' and c == boot[1] or a == 'kick2' and c == boot2[1]) and not shoots: meta['anims'][a]['step'] = step(u, fr, a[5:] or 'side' if a[:4] == 'crit' else 'side')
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
    meta['second'], k = seconds(br, mod.ALL[i], mod, frame, HERE); cut += k
    if shoots:                             # снаряд отдельно и точка вылета от ног
        (HERE / 'arrows').mkdir(exist_ok=True); arrows = Image.new('RGBA', (A * len(aims), A))
        for c, w in enumerate(aims):
            g = Art(); g.layers.clear(); g.order.clear(); g.use('weapon')
            with g.at(A / 2 - OX, A / 2 - OY, bows.DIRS[w], u.size): u.arrow(g, -u.alen / 2)
            arrows.paste(g.compose().crop((0, 0, A, A)), (c * A, 0)); p = poses(br, u, 'attack_' + w)[engine.HIT]
            if getattr(u, 'own', None): meta['arrow'][w] = dict(col=c, cell=A, angle=bows.DIRS[w], start=engine.muzzle(u, w)); continue
            b = ImageChops.difference(frame(u, p).compose().convert('RGB'), frame(u, p, False).compose().convert('RGB')).getbbox()
            meta['arrow'][w] = dict(col=c, cell=A, angle=bows.DIRS[w], start=[round(meta['scale'] * v) for v in ((b[0] + b[2]) // 2 - OX - 30, (b[1] + b[3]) // 2 - OY - 60)])
        arrows.save(HERE / 'arrows' / (u.id + '.png'))
    if shoots and own and br not in ('hero', 'folk') or shoots and boot:      # откуда летит снаряд крита и второго удара, от точки ног
        for a, k in (('crit', own), ('kick', boot)):
            if not k: continue
            p = poses(br, u, a)[k[1]]; frame(u, p, False); x, y = u.off_at if p.get('from_off') else u.end_ if u.kind == 'magic' else u.hand_; v = bows.d(p.get('th', 90)); m = u.muzzle + u.alen / 2 + 3 if u.kind == 'bow' else 0
            meta[a + '0'] = [round(meta['scale'] * (x - OX - 30 + v[0] * m)), round(meta['scale'] * (y - OY - 60 + v[1] * m))]
    if getattr(u, 'twice', None): meta['twice'] = u.twice      # кадр второго удара: левый топор
    fr = frame(u, poses(br, u, 'idle')[1]); im = fr.compose(('fxback', 'fxfront', 'hfire')); b = im.getbbox()
    if br == 'folk': meta['box64'] = [0, 0]                 # их портреты делает folk/pics.py, всадники шире клетки
    else:
        tall = getattr(u, 'tall', False)                       # герой выше клетки портрета: берём от макушки, ступни не видны
        if max(b[2] - b[0], b[3] - b[1]) > 64 and not tall:      # высокий боец не влезает в портрет: рисуем его заново поменьше, а не сжимаем
            was = u.size
            while max(b[2] - b[0], b[3] - b[1]) > 63: u.size *= .97; im = frame(u, poses(br, u, 'idle')[1]).compose(('fxback', 'fxfront', 'hfire')); b = im.getbbox()
            u.size = was
        assert tall or b[2] - b[0] <= 64 and b[3] - b[1] <= 64, (u.id, b)
        x = max(b[2] - 64, min(b[0], OX)) if b[2] - b[0] <= 64 else min(max(b[0], OX - 3), b[2] - 64); y = b[1] if tall else max(b[3] - 64, min(b[1], OY)); meta['box64'] = [x, y]
        im.crop((x, y, x + 64, y + 64)).save(HERE / 'idle64' / (u.id + '.png'))
    parts = Image.new('RGBA', (N * len(GROUPS), N))
    for c, ls in enumerate(GROUPS.values()): parts.paste(fr.compose([n for n in fr.order if n not in ls]), (c * N, 0))
    parts.save(HERE / 'parts' / (u.id + '.png')); sheet.save(HERE / 'sheets' / (u.id + '.png'), optimize=True)
    (HERE / 'sheets' / (u.id + '.json')).write_text(json.dumps(meta, ensure_ascii=False, indent=1), encoding='utf8')
    return u.id, cut


if __name__ == '__main__':
    br = sys.argv[1]; only = [a for a in sys.argv[2:] if a[0] != '-']; HERE = ART / br; mod = importlib.import_module(MOD[br])
    for d in ('sheets', 'idle64', 'parts'): (HERE / d).mkdir(exist_ok=True)
    with ProcessPoolExecutor(6) as ex:
        for i, cut in ex.map(make, [(br, i) for i, U in enumerate(mod.ALL) if not only or U.id in only]): print(i, 'обрезано кадров:', cut)
    if '--no-page' not in sys.argv: import app; app.build()
