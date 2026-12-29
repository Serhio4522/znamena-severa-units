"""Бойцы страниц 4–7 и четыре героя для «Теста способностей» (app.py): цифры, способности, звуки.
Своих картинок у способностей пока нет (p=1): боец показывает обычный удар, выстрел или взмах."""
import sys
from pathlib import Path
ART = Path(__file__).resolve().parents[1]
import folk, oldrules, skills
from trees import trees
from riders import CAV
KEYS = ('area', 'line', 'burn', 'dash', 'summon', 'ally')     # остальное в правиле — цифры для battle.js
SOUND = dict(blade='steel', stab='pike', blunt='club', magic='staff')
FAR = dict(arrow='bow', magic='light', stab='throwknife', blunt='throw', blade='throw')


def kind(b, n, rng):
    """чем бьёт: как в игре"""
    n = n.lower(); has = lambda s: any(z in n for z in s.split())
    k = dict(peasant='blade', militia='blade').get(b, 'blunt')
    if has('копей пик алебард лучник налётчик механик инженер'): k = 'stab'
    if has('кузнец подмаст мастер-ор бронник молот щитолом стенолом вышиб голиаф крестьянин оборван'): k = 'blunt'
    return 'magic' if rng > 2 and b == 'church' else k


def ability(name, text, status, src, rng, trap):
    if trap:                                                  # ловушки Ловца достались Укротителю и его веткам
        return dict(n=name, k=skills.S[trap], d=trap, c=None, csrc='', bsrc='', an=None, far_hit=None, auto=0, p=1)
    r = dict(oldrules.O.get(name) or oldrules.X[name]); k = dict(aim=r.pop('aim'), r=r.pop('r'), icon=r.pop('icon')); k.update({q: r.pop(q) for q in KEYS if q in r}); k['st'] = [s[:2] for s in r.get('st', [])]
    if r.get('me') or k['aim'] == 'around' and k.get('ally'): r['wide'] = k['r']; k['aim'] = 'self'      # на всех своих рядом: кнопка над самим бойцом
    return dict(n=name, k=k, d='', R=r, c=None, csrc='', bsrc='', an=None, far_hit=None, auto=int(r['m'] == 'pass'), p=1)


def folk_units():
    """ветка -> {id: всё, чего нет в картинках}, звуки"""
    V, T, resolve = trees(); out = {}; snd = {}
    trap = {t: i for i, t in ((U.id, U.name) for U in __import__('trappers').ALL)}
    for b, l in folk.BR.items():
        by = {n['name']: n for n in T[b]}; out[b] = {}
        for U in l:
            root = U.name == 'Оборванец' and b != 'peasant'; n = by.get(U.name)
            assert n or root, (b, U.name)
            ch = [n]
            while ch[0]['parent'] in by: ch.insert(0, by[ch[0]['parent']])
            s = V.stats(n['role'], n['tier'], n['over']); sk = [dict(name=k['name'], text=k['text'], src=k['src'].split('|')[0], status=k['status']) for k in resolve(ch) + oldrules.EXTRA.get(U.id, [])]; sk.sort(key=lambda k: k['status'] == 'old')
            ab = [ability(k['name'], k['text'], k['status'], k['src'], s['range'], None if k['name'] in oldrules.O else trap[k['src']]) for k in sk]
            q = oldrules.KIND.get(U.id) or kind(b, U.name, s['range']); out[b][U.id] = dict(s, xp=(n['over'].get('bal') or [0] * 6)[4], tier=n['tier'], note=n['note'], skills=sk, ab=ab, hits=[], kind=q, cav=int(n['role'].startswith('cav')), role=n['role'], folk=1)
            snd[U.id] = dict(w=(FAR if s['range'] > 2 else SOUND)[q], skill=[], body='human')
    out['peasant']['katapulta'] = dict(hp=60, atk=24, ini=5, agi=1, move=2, range=5, tier=2, note='Её ставит Инженер. Катится на 2 клетки, кидает камни поверх стен.', skills=[], ab=[], hits=[], kind='blunt', cav=0, role='', folk=1, **{'def': 4}); snd['katapulta'] = dict(w='throw', skill=[], body='human')
    return out, snd


def hero_units():
    """начальные герои и все облики их веток: цифры и способности из generator/heroes_v8.py. Кнопки: правила в hero/rules.py, вид в hero/powers.js"""
    from heroes import HEROES; import looks, rules, heroes_v8 as V; from voices import V as VOICES
    U = {u.name: u for u in looks.ALL}; out = {}; snd = {}; lines = {}
    for key, ident, _, title, L, _ in V.PAGES:
        h = HEROES[ident]; out[key] = {}; by = {u[0]: u for u in L}; up = {u[2] for u in L}; lines[key] = []
        for u in L:
            way = [u]
            while way[0][2]: way.insert(0, by[way[0][2]])
            sk = {}
            for q in way:
                for op, sid, name, text in q[3]:
                    if op == '-': sk.pop(sid, None)
                    else: sk[sid] = dict(name=name, text=text, src=q[0], status=('new' if op == '+' else 'up') if q is u else 'old')
            i = U[u[0]].id; st = V.stats(ident, u[1], u[4], V.price(u))
            out[key][i] = dict(zip(('hp', 'atk', 'def', 'ini', 'agi', 'move', 'range'), st), tier=u[1], note='Конный: враг рядом его не останавливает, но пики бьют по нему сильнее.' if i in CAV else '' if sk else 'Начало пути: бьёт обычной атакой, способностей ещё нет.', skills=sorted(sk.values(), key=lambda k: k['status'] == 'old'), ab=rules.abilities(sorted(sk.values(), key=lambda k: k['status'] == 'old'), u[0]), hits=[], kind=h['kind'], cav=int(i in CAV), role='', folk=1)
            snd[i] = dict(w=i if i in VOICES else h['snd'][0], skill=[], body=h['snd'][1])
            if u[0] not in up: lines[key].append([u[0], ' '.join(U[q[0]].id for q in way)])
    return out, snd, lines
