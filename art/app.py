"""Тест персонажа: все анимации, звуки, ходьба и дальность, один файл без интернета:  python -B app.py  ->  папка «Тест способностей» рядом с папкой проекта и такая же внутри него: её через гит получает второй разработчик
К игре не относится. Берёт готовые картинки из sheets, far, arrows и parts, звуки из sound, ход и дальность из generator/units_v7.py."""
import sys, io, os, json, base64, importlib, hashlib, tempfile
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import skills
from pathlib import Path
ART = Path(__file__).resolve().parent
OUT = ART.parent.parent / 'Тест способностей' / 'Тест способностей.html'
COPY = ART.parent / OUT.parent.name / OUT.name                  # копия для гита
MOD = dict(merchant='units', archer='archers', skeleton='skeletons', spirit='spirits', giant='giants', elder='elders', mammoth='mammoths', gods='gods', boss='bosses', sorcerer='sorcerers', beast='beasts', assassin='assassins', trapper='trappers', jester2='jesters2')      # новую ветку дописать сюда и в branch.py

TREE = dict(merchant='MERCHANT', archer='ARCHER', skeleton='SKELETON', spirit='SPIRIT', giant='GIANT', elder='SHAMAN', mammoth='MAMMOTH', gods='GODS', boss='BOSSES', sorcerer='SORCERER', jester2='JESTER_A', beast='BEASTS2', assassin='ASSASSIN')
NAME = dict(merchant='Купец', archer='Лучник', skeleton='Скелет', spirit='Дух', giant='Великан', elder='Великан-шаман', mammoth='Мамонт', gods='Боги', boss='Боссы', sorcerer='Колдун', beast='Звери', assassin='Убийца', trapper='Ловец', jester2='Шут')
HERO = dict(mag='Герой Маг', paladin='Герой Паладин', luchnik='Герой Лучница', skelet='Герой Скелет')      # облики веток, art/hero/looks*.py
PLUS = dict(**HERO, peasant='Крестьянин', militia='Ополченец', church='Церковь', shepherd='Пастух')      # у них способности без своих картинок, всё о них в folk/cards.py
BETA = ('luchnik', 'skelet', 'giant', 'elder', 'mammoth', 'gods', 'boss', 'merchant', 'beast')              # автор ещё обсудит эти модельки: под каждой стоит «бета»
DONE = ('ce_svyatoy_voitel',)      # утверждённые автором внутри этих веток: без «беты»
WAIT = dict(beast='zhelezny_klyk molodoy_drakon vzroslyy_drakon ognennyy_drakon ledyanoy_drakon gidra staraya_gidra yadovitaya_gidra'.split())      # в этих ветках «бета» осталась только у перечисленных


PIX = {}; KEEP = Path(tempfile.gettempdir()) / 'znamena_page'; KEEP.mkdir(exist_ok=True)
def kept(f, tag, make):
    """сжатая картинка лежит во временной папке, пока сама картинка не изменилась: иначе страница собиралась бы 45 секунд"""
    q = f.stat(); c = KEEP / hashlib.md5(f'{f}|{q.st_mtime_ns}|{q.st_size}|{tag}'.encode()).hexdigest()
    if c.exists(): return c.read_text()
    t = make(); c.write_text(t); return t
def url(f):
    """картинка внутрь страницы: WebP без потерь, втрое легче PNG, иначе файл не влезет в гит"""
    def make(): b = io.BytesIO(); Image.open(f).convert('RGBA').save(b, 'WEBP', lossless=True, method=2, quality=60); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
    if f not in PIX: PIX[f] = kept(f, 'url', make)
    return PIX[f]


def mini(f, j):
    """только стойка бойца, одной полоской: из неё рисуются список и все, кто стоит на поле"""
    n = j['frame']; a = j['anims']['idle']; k = max(a['frames'], (a.get('blink') or {}).get('col', 0) + 1); y = a['row'] * n
    def make(): b = io.BytesIO(); Image.open(f).convert('RGBA').crop((0, y, k * n, y + n)).save(b, 'WEBP', lossless=True, method=2, quality=60); return 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
    return kept(f, f'mini{y},{k},{n}', make)


def b64(f): return base64.b64encode(f.read_bytes()).decode()


def abilities(n, nodes):
    """все способности бойца с полным текстом: ветка от корня, + новое, ^ улучшено, - потеряно (как resolve в build7.py)"""
    chain = [n]
    while chain[0]['parent'] in nodes: chain.insert(0, nodes[chain[0]['parent']])
    sk = {}
    for q in chain:
        for op, sid, name, text in q['delta']:
            if op == '-': sk.pop(sid, None)
            else: sk[sid] = dict(name=name, text=text, src=q['name'].split('|')[0], status=('new' if op == '+' else 'up') if q is n else 'old')
    return sorted(sk.values(), key=lambda k: k['status'] == 'old')


def buttons(b, u, ids):
    """все способности бойца по отдельности. Своя рисуется из sheets и cast, старая — из cast/боец-предок.png, остальные старые работают сами (auto)"""
    sys.path[:0] = [str(ART / 'folk')]; import cards, oldrules
    out = []; second = u.get('second', {}); pic = lambda d, i: url(ART / b / d / (i + '.png'))
    for q in u['skills']:
        if q['name'] in oldrules.X: out.append(cards.ability(q['name'], q['text'], q['status'], q['src'], u['range'], None)); continue      # вторая способность того же бойца, без своей картинки
        own = q['name'] == u['skill']; d = u['id'] if own else ids[q['src']]; k = skills.S.get(d); a = dict(n=q['name'], k=k, d='' if own else d, c=None, csrc='', bsrc='', an=None, far_hit=u.get('far_hit') if own else None, auto=0)
        assert k, (u['id'], q['name'])
        if own: a['c'] = u.get('cast'); i = u['id']
        elif d in second: x = second[d]; a.update(c=x['cast'], far_hit=x['far_hit'], an=dict(row=0, frames=x['frames'], fps=9, loop=False)); i = u['id'] + '-' + d
        else: a['auto'] = 1
        if a['c']: a['csrc'] = pic('cast', i); a['bsrc'] = pic('boom', i) if a['c'].get('land') else ''
        out.append(a)
    return sorted(out, key=lambda a: (a['d'] != '', a['auto']))


def numbers():
    """ход, дальность и способности каждого бойца из веток v7"""
    sys.path.insert(0, str(ART.parent / 'generator')); import units_v7 as V
    out = {}; import trappers as T
    names = {U.id: U.name for U in T.ALL}; trees = {b: getattr(V, t) for b, t in TREE.items()}; trees['beast'] = [n for t in trees['beast'] for n in t]
    trees['trapper'] = [V.N(U.name, U.tier, names.get(T.PARENT.get(U.id)), 'utility', V.SK[U.name]) for U in T.ALL]; V.balance('shepherd', trees['trapper'])      # в v7 они живут на странице Пастуха
    for b, t in trees.items():
        nodes = {n['name']: n for n in t}
        for n in nodes.values(): s = V.stats(n['role'], n['tier'], n['over']); out[b, n['name']] = dict(s, xp=(n['over'].get('bal') or [0] * 6)[4], tier=n['tier'], note=n['note'], skills=abilities(n, nodes))
    out['beast', 'Гидра (новая)'] = dict(out['beast', 'Гидра']); return out


def sound(more):
    sys.path.insert(0, str(ART / 'sound')); import sounds
    t = sounds.table(); t['units'].update({i: v for i, v in more.items() if i not in t['units']})
    return dict(t, data={n: [b64(p) for p in f] for n, f in sounds.files().items()})


def card(d, U):
    f = U.id + '.png'; j = json.loads((ART / d / 'sheets' / (U.id + '.json')).read_text(encoding='utf8'))
    return dict(j, src=url(ART / d / 'sheets' / f), mini=mini(ART / d / 'sheets' / f, j), parts=url(ART / d / 'parts' / f), asrc=url(ART / d / 'arrows' / f) if j['arrow'] else '', fsrc='')


def plus(data):
    """герои и четыре ветки со страниц 4–7"""
    sys.path[:0] = [str(ART / 'folk'), str(ART / 'hero'), str(ART.parent / 'generator')]; import folk, looks, cards
    H, s1, HL = cards.hero_units(); F, s2 = cards.folk_units(); K = {U.id: U for U in folk.ALL}
    for b, t in PLUS.items():
        l = [(('hero', U), H[b][U.id]) for U in looks.ALL if U.id in H[b]] if b in HERO else [(('folk', K[i]), v) for i, v in F[b].items()]
        units = [dict(card(*c), **v) for c, v in l]; [u.pop('second', None) for u in units]
        for u in units: u.update(dict(ok=1) if u['id'] in DONE else {})
        data.append(dict(id=b, title=t, start=units[0 if b in HERO else 1]['id'], beta=b in BETA, lines=HL[b] if b in HERO else folk.lines(b), units=units))
        for u in units:
            if u['id'] == 'hero_skelet_drakon': u['alone'] = card('hero', next(U for U in looks.ALL if U.id == 'hero_skelet_drakon_bez'))      # дракон сошёл со спины
            if u['id'] == 'hero_mag_voploshchenie': u['form'] = card('hero', next(U for U in looks.ALL if U.id == 'hero_mag_istinnyy'))      # во что превращает «Истинный облик»
    return dict(s1, **s2)


def crits(data):
    """критический удар: что происходит у цели (folk/fx_crits.py читает LIST из scripts/crit.gd игры), откуда летит снаряд, тот же удар без питомца"""
    import folk, engine, crits_pa, fx_crits; T = fx_crits.load(); us = {u['id']: u for b in data for u in b['units']}; K = {U.id: U for U in folk.ALL}; K.update({U.id: U for U in importlib.import_module('trappers').ALL})
    import archers; K['eger'] = archers.Eger
    for i in [*crits_pa.MOVES, 'eger']:
        if 'crit' not in us[i]['anims']: continue
        q = K[i](); FR = engine.frame
        if i == 'eger': import bows; FR = lambda u, p, arrows: bows.frame(u, p)
        else: us[i]['crit0'] = crits_pa.start(q)
        if getattr(q, 'pet', None):
            n = us[i]['frame']; l = engine.poses(q, 'crit'); S = Image.new('RGBA', (n * len(l), n)); b = io.BytesIO(); [S.paste(FR(q, dict(p, nopet=1), arrows=False).compose(), (k * n, 0)) for k, p in enumerate(l)]
            S.save(b, 'WEBP', lossless=True, method=2, quality=60); us[i].update(bare='data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode(), perch=crits_pa.perch(q))
    import crit_fx, looks, looks_arc; T.update(crit_fx.table()); engine.crits(); [T.update(getattr(sys.modules[f.stem], 'FX', {})) for f in sorted((ART / 'folk').glob('crits_*.py'))]; import plain; T = plain.calm(T)      # новое и переделанное, чего в игре ещё нет
    for i, l in looks_arc.PETS.items(): us[i]['pets'] = l
    for U in looks.ALL:
        if U().kind == 'bow':
            us[U.id]['crit0'] = crits_pa.start(U()); import crit_moves
            us[U.id]['critS'] = {'side': us[U.id]['crit0'], **{w: crits_pa.start(U(), 'crit_' + w) for w in crit_moves.ways(U(), engine.crits())}}
    return T


def js(n): return '\n'.join(p.read_text(encoding='utf8') for p in [ART / 'hero' / (n + '.js'), *sorted((ART / 'hero').glob(n + '_*.js'))])      # общие кисти, потом файлы веток
def props():
    out = {}; [out.update(json.loads(p.read_text(encoding='utf8'))) for p in [ART / 'hero' / 'props.json', *sorted((ART / 'hero').glob('props_*.json'))]]; return out


def build():
    sys.path[:0] = [str(ART / b) for b in MOD] + [str(ART), str(ART / 'folk')]; data = []; PIX.clear(); import oldrules
    with ThreadPoolExecutor(8) as ex: list(ex.map(url, [f for b in (*MOD, 'hero', 'folk') for d in ('sheets', 'parts', 'cast', 'boom', 'arrows') for f in (ART / b / d).glob('*.png')]))
    for b, m in MOD.items():
        mod = importlib.import_module(m); units = []
        for U in mod.ALL:
            f = U.id + '.png'; j = json.loads((ART / b / 'sheets' / (U.id + '.json')).read_text(encoding='utf8'))
            units.append(dict(j, **(dict(ok=1) if b in WAIT and U.id not in WAIT[b] else {}), src=url(ART / b / 'sheets' / f), mini=mini(ART / b / 'sheets' / f, j), parts=url(ART / b / 'parts' / f), asrc=url(ART / b / 'arrows' / f) if j['arrow'] else '', fsrc=''))
        data.append(dict(id=b, title=NAME[b], start=mod.START, beta=b in BETA, lines=mod.LINES, units=units))
    st = numbers()
    for b in data:
        ids = {u['name']: u['id'] for u in b['units']}
        for u in b['units']: u.update(st[b['id'], u['name']]); u['kind'] = oldrules.KIND.get(u['id']); u['ab'] = buttons(b['id'], u, ids); u['hits'] = skills.hits(u['skills']); u.pop('second', None)
    snd = plus(data); CR = crits(data)
    page = (ART / 'app.html').read_text(encoding='utf8').replace('/*BATTLE*/', (ART / 'battle.js').read_text(encoding='utf8')).replace('/*POWERS*/', 'const SEAGL=' + json.dumps((ART / 'hero' / 'sea.glsl').read_text(encoding='utf8'), ensure_ascii=False) + ';\n' + js('powers')).replace('/*CRITACTS*/', js('critacts')).replace('/*PROPS*/{}', json.dumps(props())).replace('/*PROPPICS*/{}', json.dumps({p.stem: url(p) for p in sorted((ART / 'hero').glob('props_*.png'))})).replace('/*PROPPIC*/', url(ART / 'hero' / 'props.png'))
    for a, v in (('/*ICONPIC*/', url(ART / 'icons' / 'icons.png')), ('/*ICONS*/{}', (ART / 'icons' / 'icons.json').read_text(encoding='utf8')), ('/*TRAPPIC*/', url(ART / 'trapper' / 'traps.png')), ('/*TRAPS*/{}', (ART / 'trapper' / 'traps.json').read_text(encoding='utf8')), ('/*FXPIC*/', url(ART / 'fx' / 'fx.png')), ('/*BIRDPIC*/', url(ART / 'fx' / 'birds.png')), ('/*CRITS*/{}', json.dumps(CR)), ('/*FX*/{}', (ART / 'fx' / 'fx.json').read_text(encoding='utf8')), ('/*DUMMY*/', url(ART / 'dummy' / 'dummy.png')), ('/*DATA*/[]', json.dumps(data, ensure_ascii=False)), ('/*SOUND*/{}', json.dumps(sound(snd), ensure_ascii=False))): page = page.replace(a, v)
    # Только полигон. В архиве прежние рисунки зверей и конных паладинов без правил, характеристик и звуков.
    page = page.replace('/*COMPARE*/{}', (ART / 'compare.json').read_text(encoding='utf8'))
    for o in ([Path(os.environ['PAGE_OUT'])] if os.environ.get('PAGE_OUT') else (OUT, COPY)): o.parent.mkdir(exist_ok=True); o.write_text(page, encoding='utf8')
    print(OUT.name, 'готов, бойцов:', sum(len(b['units']) for b in data))


if __name__ == '__main__': build()
