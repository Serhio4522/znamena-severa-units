"""Тест персонажа: все анимации, звуки, ходьба и дальность, один файл без интернета:  python -B app.py  ->  папка «Тест способностей» рядом с папкой проекта и такая же внутри него: её через гит получает второй разработчик
К игре не относится. Берёт готовые картинки из sheets, far, arrows и parts, звуки из sound, ход и дальность из generator/units_v7.py."""
import sys, io, json, base64, importlib
from concurrent.futures import ThreadPoolExecutor
from PIL import Image
import skills
from pathlib import Path
ART = Path(__file__).resolve().parent
OUT = ART.parent.parent / 'Тест способностей' / 'Тест способностей.html'
COPY = ART.parent / OUT.parent.name / OUT.name                  # копия для гита
MOD = dict(merchant='units', archer='archers', skeleton='skeletons', spirit='spirits', giant='giants', sorcerer='sorcerers', beast='beasts', jester='jesters', assassin='assassins', trapper='trappers', jester2='jesters2')      # новую ветку дописать сюда и в branch.py

TREE = dict(merchant='MERCHANT', archer='ARCHER', skeleton='SKELETON', spirit='SPIRIT', giant='GIANT', sorcerer='SORCERER', jester='JESTER_A', jester2='JESTER_A', beast='BEASTS2', assassin='ASSASSIN')
NAME = dict(merchant='Купец', archer='Лучник', skeleton='Скелет', spirit='Дух', giant='Великан', sorcerer='Колдун', beast='Звери', jester='Шут', assassin='Убийца', trapper='Ловец', jester2='Шут Сергея')
BETA = ('beast', 'jester', 'assassin', 'trapper', 'jester2')              # автор ещё обсудит эти модельки: под каждой стоит «бета»


PIX = {}
def url(f):
    """картинка внутрь страницы: WebP без потерь, втрое легче PNG, иначе файл не влезет в гит"""
    if f not in PIX: b = io.BytesIO(); Image.open(f).convert('RGBA').save(b, 'WEBP', lossless=True, method=2, quality=60); PIX[f] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
    return PIX[f]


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
    out = []; second = u.get('second', {}); pic = lambda d, i: url(ART / b / d / (i + '.png'))
    for q in u['skills']:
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
    out = {}
    import trappers as T
    names = {U.id: U.name for U in T.ALL}; trees = {b: getattr(V, t) for b, t in TREE.items()}; trees['beast'] = [n for t in trees['beast'] for n in t]
    trees['trapper'] = [V.N(U.name, U.tier, names.get(T.PARENT.get(U.id)), 'utility', V.SK[U.name]) for U in T.ALL]      # в v7 они живут на странице Пастуха
    for b, t in trees.items():
        nodes = {n['name']: n for n in t}
        for n in nodes.values(): s = V.stats(n['role'], n['tier'], n['over']); out[b, n['name']] = dict(s, tier=n['tier'], note=n['note'], skills=abilities(n, nodes))
    return out


def sound():
    sys.path.insert(0, str(ART / 'sound')); import sounds
    return dict(sounds.table(), data={n: [b64(p) for p in f] for n, f in sounds.files().items()})


def build():
    sys.path[:0] = [str(ART / b) for b in MOD] + [str(ART)]; data = []; PIX.clear()
    with ThreadPoolExecutor(4) as ex: list(ex.map(url, [f for b in MOD for d in ('sheets', 'parts', 'cast', 'boom', 'arrows') for f in (ART / b / d).glob('*.png')]))
    for b, m in MOD.items():
        mod = importlib.import_module(m); units = []
        for U in mod.ALL:
            f = U.id + '.png'; j = json.loads((ART / b / 'sheets' / (U.id + '.json')).read_text(encoding='utf8'))
            units.append(dict(j, src=url(ART / b / 'sheets' / f), parts=url(ART / b / 'parts' / f), asrc=url(ART / b / 'arrows' / f) if j['arrow'] else '', fsrc=''))
        data.append(dict(id=b, title=NAME[b], start=mod.START, beta=b in BETA, lines=mod.LINES, units=units))
    st = numbers()
    for b in data:
        ids = {u['name']: u['id'] for u in b['units']}
        for u in b['units']: u.update(st[b['id'], u['name']]); u['ab'] = buttons(b['id'], u, ids); u['hits'] = skills.hits(u['skills']); u.pop('second', None)
    page = (ART / 'app.html').read_text(encoding='utf8').replace('/*BATTLE*/', (ART / 'battle.js').read_text(encoding='utf8'))
    for a, v in (('/*ICONPIC*/', url(ART / 'icons' / 'icons.png')), ('/*ICONS*/{}', (ART / 'icons' / 'icons.json').read_text(encoding='utf8')), ('/*TRAPPIC*/', url(ART / 'trapper' / 'traps.png')), ('/*TRAPS*/{}', (ART / 'trapper' / 'traps.json').read_text(encoding='utf8')), ('/*DUMMY*/', url(ART / 'dummy' / 'dummy.png')), ('/*DATA*/[]', json.dumps(data, ensure_ascii=False)), ('/*SOUND*/{}', json.dumps(sound(), ensure_ascii=False))): page = page.replace(a, v)
    for o in (OUT, COPY): o.parent.mkdir(exist_ok=True); o.write_text(page, encoding='utf8')
    print(OUT.name, 'готов, бойцов:', sum(len(b['units']) for b in data))


if __name__ == '__main__': build()
