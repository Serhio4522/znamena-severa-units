"""Тест персонажа: все анимации, звуки, ходьба и дальность, один файл без интернета:  python -B app.py  ->  папка «test animations» рядом с проектом
К игре не относится. Берёт готовые картинки из sheets, far, arrows и parts, звуки из sound, ход и дальность из generator/units_v7.py."""
import sys, json, base64, importlib
import skills
from pathlib import Path
ART = Path(__file__).resolve().parent
OUT = ART.parent.parent / 'test animations' / 'Тест анимаций.html'
MOD = dict(merchant='units', archer='archers', skeleton='skeletons', spirit='spirits')      # новую ветку дописать сюда и в branch.py

TREE = dict(merchant='MERCHANT', archer='ARCHER', skeleton='SKELETON', spirit='SPIRIT', jester='JESTER_A')
NAME = dict(merchant='Купец', archer='Лучник', skeleton='Скелет', spirit='Дух')


def url(f): return 'data:image/png;base64,' + base64.b64encode(f.read_bytes()).decode()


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


def numbers():
    """ход, дальность и способности каждого бойца из веток v7"""
    sys.path.insert(0, str(ART.parent / 'generator')); import units_v7 as V
    out = {}
    for b, t in TREE.items():
        nodes = {n['name']: n for n in getattr(V, t)}
        for n in nodes.values(): s = V.stats(n['role'], n['tier'], n['over']); out[b, n['name']] = dict(move=s['move'], range=s['range'], tier=n['tier'], note=n['note'], skills=abilities(n, nodes))
    return out


def sound():
    sys.path.insert(0, str(ART / 'sound')); import sounds
    return dict(sounds.table(), data={n: [b64(p) for p in f] for n, f in sounds.files().items()})


def jester():
    """Шут второго разработчика: кадр 64, удар только вбок. В остальные стороны боец просто шагает к врагу"""
    J = ART / 'jester'; units = []
    for f in sorted(J.glob('*.json')):
        j = json.loads(f.read_text(encoding='utf8')); an = {('attack_side' if a == 'attack' else a): dict(m, hit=m.get('hit_frame', m.get('effect_frame', 0))) for a, m in j['animations'].items()}; an['attack_side']['step'] = 22
        units.append(dict(id='shut_' + j['id'], name=j['unit'], tier=None, skill=j['skill'], look='', frame=j['frame_w'], anchor=[j['anchor']['x'], j['anchor']['y']], attack='swing', far=[], arrow={}, anims=an, src=url(f.with_suffix('.png')), parts='', asrc='', fsrc=''))
    return dict(id='jester', title='Шут', start=units[0]['id'], lines=[['Вся труппа', ' '.join(u['id'] for u in units)]], units=units)


def build():
    sys.path[:0] = [str(ART / b) for b in MOD] + [str(ART)]; data = []
    for b, m in MOD.items():
        mod = importlib.import_module(m); units = []
        for U in mod.ALL:
            f = U.id + '.png'; j = json.loads((ART / b / 'sheets' / (U.id + '.json')).read_text(encoding='utf8'))
            if 'turn' not in j['anims']: print('старая сборка, пропущен:', U.id); continue
            units.append(dict(j, src=url(ART / b / 'sheets' / f), parts=url(ART / b / 'parts' / f), asrc=url(ART / b / 'arrows' / f) if j['arrow'] else '', fsrc='', csrc=url(ART / b / 'cast' / f) if j.get('cast') else '', bsrc=url(ART / b / 'boom' / f) if j.get('cast', {}).get('land') else ''))
        data.append(dict(id=b, title=NAME[b], start=mod.START, lines=mod.LINES, units=units))
    data.append(jester()); st = numbers()
    for b in data:
        for u in b['units']: u.update(st[b['id'], u['name']]); u['sk'] = skills.S.get(u['id']) if u['skills'] else None; u['hits'] = skills.hits(u['skills'])
    page = (ART / 'app.html').read_text(encoding='utf8')
    for a, v in (('/*ICONPIC*/', url(ART / 'icons' / 'icons.png')), ('/*ICONS*/{}', (ART / 'icons' / 'icons.json').read_text(encoding='utf8')), ('/*DUMMY*/', url(ART / 'dummy' / 'dummy.png')), ('/*DATA*/[]', json.dumps(data, ensure_ascii=False)), ('/*SOUND*/{}', json.dumps(sound(), ensure_ascii=False))): page = page.replace(a, v)
    OUT.parent.mkdir(exist_ok=True); OUT.write_text(page, encoding='utf8'); print(OUT.name, 'готов, бойцов:', sum(len(b['units']) for b in data))


if __name__ == '__main__': build()
