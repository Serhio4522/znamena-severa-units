"""Готовит всё для игры: данные бойцов и картинки.   python -B export.py [units|data|sound]
Берёт бойцов из проекта рядом (../../znamena-severa-units): ветки, цифры, способности, спрайты, звуки. Бойцов без спрайтов рисует folk.py."""
import sys, json, re, io, hashlib, importlib, shutil, struct
from pathlib import Path
from concurrent.futures import ProcessPoolExecutor
from PIL import Image
HERE = Path(__file__).resolve().parent; GAME = HERE.parent; REPO = GAME.parent / 'znamena-severa-units'; ART = REPO / 'art'
sys.path[:0] = [str(HERE), str(REPO / 'generator'), str(ART / 'sound'), str(ART / 'folk')]
import folk, engine, skills, oldrules, crits_pa
from folk import Kata
from trees import trees
MOD = dict(merchant='units', archer='archers', skeleton='skeletons', spirit='spirits', giant='giants', elder='elders', mammoth='mammoths', gods='gods', boss='bosses', sorcerer='sorcerers', beast='beasts', jester2='jesters2', assassin='assassins', trapper='trappers', hero='looks')

sys.path[:0] = [str(ART / b) for b in MOD]
TREE = dict(merchant='MERCHANT', archer='ARCHER', skeleton='SKELETON', spirit='SPIRIT', giant='GIANT', elder='SHAMAN', mammoth='MAMMOTH', gods='GODS', boss='BOSSES', sorcerer='SORCERER', jester='JESTER_A', beast='BEASTS2', assassin='ASSASSIN')
TITLE = dict(peasant='Крестьянин', militia='Ополченец', church='Церковь', shepherd='Пастух', merchant='Купец', archer='Лучник', skeleton='Скелет', spirit='Дух', giant='Великан', elder='Великан-шаман', mammoth='Мамонт', gods='Боги', boss='Боссы', sorcerer='Колдун', beast='Звери', jester='Шут', assassin='Убийца', trapper='Ловец', hero='Герой')
N = 160; AX, AY = 76, 108


def rules():
    """таблица RULES из battle.js"""
    s = (ART / 'battle.js').read_text(encoding='utf8'); s = s[s.index('const RULES={') + 12:]; s = s[:s.index('}};') + 2]
    s = re.sub(r'//[^\n]*', '', s); s = s.replace("bad:q=>q.hp>=q.max*.5?'Нужен враг, у которого ОЗ ниже 50%':''", 'weakTo:.5'); s = re.sub(r'bad:merc\((\d)\)', r'merc:\1', s)
    s = re.sub(r'([{,]\s*)([A-Za-z_]\w*):', r'\1"\2":', s)
    return eval(s, dict(OUT={'m': 'out'}, ST=lambda i, n, v: [i, n, v], POISON=lambda n, v: ['poison', n, v], FIRE=lambda n: ['fire', n, {'burn': 1}]))


def pack(anims):
    """anims: имя -> [(картинка, dx, dy)], dx dy — где левый верхний угол картинки относительно точки на земле. Обрезает пустое и складывает в один лист"""
    seen = {}; fr = []; out = {}
    for n, l in anims.items():
        out[n] = []
        for im, dx, dy in l:
            b = im.getbbox()
            if not b: im = Image.new('RGBA', (1, 1)); b = (0, 0, 1, 1)
            c = im.crop(b); k = (hashlib.md5(c.tobytes()).digest(), c.size, dx + b[0], dy + b[1])
            if k not in seen: seen[k] = len(fr); fr.append((c, dx + b[0], dy + b[1]))
            out[n].append(seen[k])
    imgs = {}; pos = {}
    for i, (c, _, _) in enumerate(fr): imgs.setdefault((c.tobytes(), c.size), []).append(i)
    order = sorted(imgs, key=lambda k: -k[1][1]); W = 1024; x = y = h = 0
    for k in order:
        w, q = k[1]
        if x + w + 2 > W: x = 0; y += h; h = 0
        pos[k] = (x + 1, y + 1); x += w + 2; h = max(h, q + 2)
    S = Image.new('RGBA', (W, y + h)); fl = [None] * len(fr)
    for k, l in imgs.items():
        S.paste(fr[l[0]][0], pos[k])
        for i in l: fl[i] = [*pos[k], *k[1], fr[i][1], fr[i][2]]
    return S, fl, out


def cells(im, row, n, dx=-AX, dy=-AY, s=N): return [(im.crop((c * s, row * s, (c + 1) * s, (row + 1) * s)), dx, dy) for c in range(n)]


def ready(job):
    """боец со спрайтами: листы из art/ветка"""
    b, i = job; D = ART / b; j = json.loads((D / 'sheets' / (i + '.json')).read_text(encoding='utf8')); im = Image.open(D / 'sheets' / (i + '.png')).convert('RGBA'); A = {}; meta = dict(scale=j['scale'], bulk=j.get('bulk', j['scale']), anims={}, casts={}, roll=j['roll'], lob=j['lob'], far_hit=j.get('far_hit'))
    if j.get('kick0'): meta['kick0'] = j['kick0']      # откуда летит снаряд второго удара
    for n, a in j['anims'].items():
        A[n] = cells(im, a['row'], a['frames']); meta['anims'][n] = [a['fps'], int(a['loop']), a.get('hit', 0), a.get('step', 0)]
        if 'blink' in a: A['blink'] = [cells(im, a['row'], a['blink']['col'] + 1)[a['blink']['col']]]; meta['blink'] = a['blink']['at']
    if j['arrow']:
        if i in crits_pa.MOVES: from_ = crits_pa.start(next(U for U in importlib.import_module(MOD[b]).ALL if U.id == i)())
        q = j['arrow']['side']; g = Image.open(D / 'arrows' / (i + '.png')).convert('RGBA'); A['arrow'] = [(g.crop((q['col'] * 64, 0, q['col'] * 64 + 64, 64)), -32, -32)]; meta['start'] = {w: v['start'] for w, v in j['arrow'].items()}; i in crits_pa.MOVES and meta['start'].update({'': from_})
    for own, name, c in [(1, i, j.get('cast'))] + [(0, i + '-' + k, dict(v['cast'], frames=v['frames'])) for k, v in j.get('second', {}).items()]:
        if not c: continue
        f = c.get('frames') or j['anims']['skill']['frames']; g = Image.open(D / 'cast' / (name + '.png')).convert('RGBA'); key = '' if own else name.split('-')[1]
        for r, w in enumerate(c['ways']): A[f'c{key}_{w}'] = cells(g, r, min(f, 10))
        m = dict(ways=c['ways'], land=c.get('land', 0), go=c.get('go', 0), blow=bool(c.get('blow')), beam=c.get('beam'), shot=c.get('shot')); q = D / 'boom' / (name + '.png')
        if c.get('land') and q.exists():
            g = Image.open(q).convert('RGBA'); A[f'b{key}'] = cells(g, 0, 11, -64, -112, 128)[1:]
            if c.get('shot'): A[f's{key}'] = [(g.crop((0, 0, 128, 128)), -64, -64)]
        meta['casts'][key] = m
    if i == 'eger':                                            # сова сорвалась с плеча: тот же крит без неё
        import archers, bows, engine; u = archers.Eger(); A['crit_bare'] = [(bows.frame(u, dict(p, nopet=1)).compose(), -AX, -AY) for p in engine.poses(u, 'crit')]; meta['anims']['crit_bare'] = meta['anims']['crit']; meta['perch'] = crits_pa.perch(u)
    j.get('round') and meta.update(round=j['round']); S, fl, an = pack(A); S.save(GAME / 'art' / 'units' / (i + '.png'), optimize=True); P = Image.open(D / 'idle64' / (i + '.png')).convert('RGBA')
    return i, dict(meta, fr=fl, an=an), P.tobytes(), 0


def stub(job):
    """боец без спрайтов: рисует folk.py"""
    b, k = job; u = Kata() if b == 'kata' else folk.BR[b][k](); A = {}; cut = 0; meta = dict(scale=getattr(u, 'scale', 1), anims={}, casts={}, roll=False, lob=False, far_hit=None, stub=1); OX, OY = AX - 30, AY - 60
    for a, fps, loop in engine.ROWS + [('attack_' + w, 12, False) for w in engine.MORE if u.kind == 'bow'] + [('crit', 12, False)] * (u.id in engine.crits()) + [('kick', 12, False)] * (u.id in engine.kicks()) + [(q, z, False) for q, z in importlib.import_module('hay').acts(u.id)]:
        ps = engine.poses(u, a); l = []
        shut = [c for c, p in enumerate(ps) if p.get('blink')] if a == 'idle' else []
        for c, p in enumerate(ps):
            p = dict(p); p.update(blink=False) if shut else 0; im = engine.frame(u, p, arrows=False).compose(); q = im.getbbox(); cut += bool(q) and (q[0] == 0 or q[1] == 0 or q[2] == N or q[3] == N)
            if a == 'turn' and c > 1: from_ = im; im = Image.new('RGBA', (N, N)); im.paste(from_.transpose(Image.FLIP_LEFT_RIGHT), (2 * AX - N, 0))
            l.append((im, -AX, -AY))
        if shut: A['blink'] = [(engine.frame(u, ps[shut[0]]).compose(), -AX, -AY)]; meta['blink'] = shut[0]
        A[a] = l; meta['anims'][a] = [fps, int(loop), engine.crits()[u.id][1] if a == 'crit' else engine.kicks()[u.id][1] if a == 'kick' else importlib.import_module('hay').HIT if a == 'hay' else getattr(u, 'hit', engine.HIT) if a.startswith('attack') else 0, 9 if (a.startswith('attack') or a in ('crit', 'kick')) and u.kind in ('swing', 'thrust', 'punch') else 0]
    if 'crit' in A and getattr(u, 'pet', None):                  # питомец сорвался с плеча: тот же удар без него
        A['crit_bare'] = [(engine.frame(u, dict(p, nopet=1), arrows=False).compose(), -AX, -AY) for p in engine.poses(u, 'crit')]; meta['anims']['crit_bare'] = meta['anims']['crit']; meta['perch'] = crits_pa.perch(u)
    if getattr(u, 'fly', None) and u.fly(): meta['fly'] = u.fly()
    if u.kind in ('throw', 'magic', 'bow'):
        from kit import Art; import bows
        g = Art(); g.layers.clear(); g.order.clear(); g.use('weapon')
        with g.at(32 - OX, 32 - OY, 90, u.size): u.arrow(g, -4 if u.kind != 'bow' else -u.alen / 2)
        A['arrow'] = [(g.compose().crop((0, 0, 64, 64)), -32, -32)]; meta['start'] = {w: engine.launch(u, w) for w in engine.DIRS + engine.MORE * (u.kind == 'bow')}
    if 'start' in meta and u.id in crits_pa.MOVES: meta['start'][''] = crits_pa.start(u)      # игра ищет по направлению удара, у crit его нет
    if getattr(u, 'round', None): meta['round'] = u.round
    f = ART / 'folk' / 'sheets' / (u.id + '.json')
    if 'start' in meta and f.exists() and json.loads(f.read_text(encoding='utf8')).get('kick0'): meta['kick0'] = json.loads(f.read_text(encoding='utf8'))['kick0']
    if getattr(u, 'act_hit', None): meta['anims']['skill'][2] = u.act_hit
    S, fl, an = pack(A); S.save(GAME / 'art' / 'units' / (u.id + '.png'), optimize=True)
    im = A['idle'][1][0]; q = im.getbbox(); x = max(0, min(N - 64, (q[0] + q[2]) // 2 - 32)); y = q[3] - 64 if q[3] - q[1] <= 64 else q[1]; P = im.crop((x, y, x + 64, y + 64))
    return u.id, dict(meta, fr=fl, an=an), P.tobytes(), cut


SKIP = set()      # облики, которые ещё не доделаны: в игру не идут, ветка кончается перед ними


def golems(out, sp):
    """каменные голем и исполин, которых поднимает маг земли: кадры лежат в картинках способностей"""
    M = json.loads((ART / 'hero' / 'props_mag.json').read_text(encoding='utf8')); im = Image.open(ART / 'hero' / 'props_mag.png').convert('RGBA'); row = dict(idle=(6, 7, 0), walk=(8, 11, 6), attack_side=(8, 12, 14), attack_up=(8, 12, 22), attack_down=(8, 12, 30), skill=(10, 9, 38), hurt=(4, 12, 48), death=(8, 11, 52))
    out['hero_mag_istinnyy'] = dict(out['hero_mag_voploshchenie'], id='hero_mag_istinnyy', tree='', branch='machine', parent=None, ab=[]); out['hero_mag_istinnyy'].pop('look', 0)      # истинный облик: только рисунок для превращения
    for i, key, name, k in (('sum_golem', 'mag_golem', 'Каменный голем', 1), ('sum_ispolin', 'mag_giant', 'Каменный исполин', 1.25)):
        m = M[key]; A = {n: [(im.crop((m['at'][s + j][0], m['at'][s + j][1], m['at'][s + j][0] + m['w'], m['at'][s + j][1] + m['h'])), -m['x'], -m['y']) for j in range(c)] for n, (c, _, s) in row.items()}
        S, fl, an = pack(A); S.save(GAME / 'art' / 'units' / (i + '.png'), optimize=True); o = out['kostyanoy_koloss']
        out[i] = dict(o, id=i, name=name, tree='', branch='machine', parent=None, tier=1, ab=[], role='', move=3, range=1, kind='blunt'); out[i].pop('look', 0)
        sp[i] = dict(scale=k, anims={n: [f, int(n in ('idle', 'walk')), 4 if 'attack' in n else 0, 9 if 'attack' in n else 0] for n, (_, f, _) in row.items()}, casts={}, roll=False, lob=False, far_hit=None, fr=fl, an=an, pic=sp['kostyanoy_koloss'].get('pic', 0))

    # костяной дракон, который сошёл со спины хозяина: свои кадры и холодное дыхание на 3 клетки; хозяин без дракона — отдельный рисунок
    out['hero_skelet_drakon_bez'] = dict(out['hero_skelet_drakon'], id='hero_skelet_drakon_bez', tree='', branch='machine', parent=None, ab=[]); out['hero_skelet_drakon_bez'].pop('look', 0)
    m = json.loads((ART / 'hero' / 'props_ske.json').read_text(encoding='utf8'))['ske_drake']; im = Image.open(ART / 'hero' / 'props_ske.png').convert('RGBA'); o = out['ledyanoy_drakon']; os_ = sp['ledyanoy_drakon']; ice = Image.open(GAME / 'art' / 'units' / 'ledyanoy_drakon.png').convert('RGBA')
    A = {n: [(im.crop((m['at'][s + j][0], m['at'][s + j][1], m['at'][s + j][0] + m['w'], m['at'][s + j][1] + m['h'])), -m['x'], -m['y']) for j in range(c)] for n, (c, _, s) in {**row, 'c_side': (10, 9, 38), 'c_up': (10, 9, 38), 'c_down': (10, 9, 38)}.items()}
    for n in ('b', 's'): A[n] = [(ice.crop((x, y, x + w, y + h)), a, b) for x, y, w, h, a, b in (os_['fr'][j] for j in os_['an'][n])]
    S, fl, an = pack(A); S.save(GAME / 'art' / 'units' / 'sum_drakon.png', optimize=True); ab = json.loads(json.dumps(o['ab']))
    for a in ab:
        if a.get('breath'): a.update(n='Холодное дыхание', t='Линия на 3 клетки: 80% урона.', r=3); a['R']['x'] = .8; a['R'].pop('st', 0)
    out['sum_drakon'] = dict(o, id='sum_drakon', name='Костяной дракон', tree='', branch='machine', parent=None, tier=4, ab=ab, role=''); out['sum_drakon'].pop('look', 0)
    sp['sum_drakon'] = dict(os_, scale=1, bulk=1.35, anims={n: [f, int(n in ('idle', 'walk')), 4 if 'attack' in n else 0, 9 if 'attack' in n else 0] for n, (_, f, _) in row.items()}, fr=fl, an=an); sp['sum_drakon'].pop('blink', 0)


def heroes(out):
    """ветки главных героев: каждый облик — свой боец со своими способностями. Правила — art/hero/rules.py, поля pw играет scripts/hero.gd"""
    from heroes import HEROES
    import cards, rules as hr, heroicons, looks_arc
    us, snd, _ = cards.hero_units(); name = {U.id: U.name for U in importlib.import_module('looks').ALL}; import sounds; TB = sounds.table(); VO = {**TB['weapon'], **TB['shot']}
    for b, l in us.items():
        base = HEROES['hero_' + b]; chain = {}
        for w in _[b]:
            q = w[1].split()
            for a, z in zip([None] + q, q): chain[z] = a
        for i, u in l.items():
            if i in SKIP: continue
            ab = []
            for s in u['skills']:
                q = hr.R.get(s['name'] + '@' + name[i]) or hr.R[s['name']]
                for n, r in (q if isinstance(q, list) else [(s['name'], q)]):
                    r = json.loads(json.dumps(r)); aim = r.pop('aim'); icon = heroicons.NAMES.get(n, heroicons.NAMES.get(s['name'], r['icon'])); r.pop('icon'); rr = r.pop('r')
                    a = dict(n=n, t=s['text'], src=i, c=None, aim=aim, r=rr, icon=icon, own=1, st=s['status'], R=r)
                    if r['pw'] == 'charge': a['dash'] = r['len']
                    a['rk'] = n if not isinstance(q, list) else s['name'] + ': ' + n.lower(); ab.append(a)
            ab.sort(key=lambda a: a['R']['m'] == 'pass')
            out[i] = dict(id=i, name=name[i], branch='hero', tree='hero', tier=u['tier'], parent=chain.get(i), **{k: u[k] for k in ('hp', 'atk', 'def', 'ini', 'agi', 'move', 'range')}, role='', hire=60 * (u['tier'] + 1), pay=0, tag=0, note=u['note'], look='', kind=base['kind'], cav=u.get('cav', 0), ab=ab, snd=[i if i in VO else base['snd'][0], base['snd'][1], []], fam=base['fam'])
            if i in looks_arc.PETS: out[i]['pets'] = looks_arc.PETS[i]


def data(sprites):
    from heroes import HEROES
    V, T, resolve = trees(); R = rules(); import sounds; ST = sounds.table(); out = {}; ids = {}
    for b, m in MOD.items():
        for U in importlib.import_module(m).ALL: ids['jester' if b == 'jester2' else b, U.name] = U.id
    for b, l in folk.BR.items():
        for U in l: ids[b, U.name] = U.id
    ids['jester', 'Оборванец'] = 'kr_oborvanets'      # начало у Крестьянина и Шута одно
    own = lambda b, n: ids.get(('trapper', n)) if b == 'shepherd' and ('trapper', n) in ids else ids.get((b, n))
    bad = []
    for b, t in T.items():
        by = {n['name']: n for n in t}
        for n in t:
            if b == 'jester' and n['name'] == 'Оборванец': continue
            i = own(b, n['name']); s = V.stats(n['role'], n['tier'], n['over']); c = V.cost(n['role'], n['tier'], n['over']); ch = [n]
            while ch[0]['parent'] in by: ch.insert(0, by[ch[0]['parent']])
            assert i, (b, n['name']); br = 'trapper' if i.startswith('lov_') else b; ab = []
            for k in resolve(ch) + oldrules.EXTRA.get(i, []):
                src = k['src'] if k in oldrules.EXTRA.get(i, []) else own(b, k['src'])
                if src[:3] in ('kr_', 'op_', 'ce_', 'pa_') or k['name'] in oldrules.X:
                    r = oldrules.O.get(k['name']) or oldrules.X.get(k['name']); r is None and bad.append((n['name'], k['name'])); r = dict(r or dict(m='pass', aim='self', r=0, icon='sword')); a = dict(n=k['name'], t=k['text'], src=src, c=None)
                    a.update(aim=r.pop('aim'), r=r.pop('r'), icon=r.pop('icon')); a.update({q: r.pop(q) for q in ('ally', 'area', 'line', 'burn', 'dash', 'summon', 'me') if q in r}); a['R'] = r
                else:
                    r = dict(R[src]); q = dict(skills.S[src]); a = dict(n=k['name'], t=k['text'], src=src, aim=q.pop('aim'), r=q.pop('r'), icon=q.pop('icon'), R=r); q.pop('st', 0)
                    a.update({('cnt' if z == 'n' else z): v for z, v in q.items()}); sp = sprites.get(i, {}); own_ = src == i; a['c'] = ('' if own_ and '' in sp.get('casts', {}) else src if src in sp.get('casts', {}) else None); a['own'] = int(own_)
                if a['R'].get('pw'): a['rk'] = k['name']; a['R']['pw'] == 'charge' and a.update(dash=a['R']['len'])
                a['st'] = k['status']; ab.append(a)
            sn = ST['units'].get(i, {}); w = sn.get('w'); par = by.get(n['parent'])
            KIND = dict(peasant='blade', militia='blade', church='blunt', shepherd='blunt')
            ARR = 'bow xbow xbow_heavy xbow_long leaf bigbow poison poison_big viper curse harpoon tusk bonepoison bonebow deadbow light plague'.split(); STAB = 'throwknife rapier trident bigharpoon dagger snake quill bonespear pike knives manyknives'.split(); BLADE = 'bite claws dragonbite hydrabite katana rust boneaxe scythe hook'.split()
            kind = 'magic' if b in ('sorcerer', 'spirit') or w in ('fire', 'rocket', 'throwrocket') else 'arrow' if w in ARR else 'stab' if w in STAB else 'blade' if w in BLADE else KIND.get(b, 'blunt') if not w else 'blunt'
            if not w and any(z in n['name'].lower() for z in ('копей', 'пик', 'алебард', 'лучник', 'налётчик', 'механик', 'инженер')): kind = 'stab'
            if not w and any(z in n['name'].lower() for z in ('кузнец', 'подмаст', 'мастер-ор', 'бронник', 'молот', 'щитолом', 'стенолом', 'вышиб', 'голиаф', 'крестьянин', 'оборван')): kind = 'blunt'
            if s['range'] > 2 and b == 'church': kind = 'magic'
            kind = oldrules.KIND.get(i, kind)
            out[i] = dict(id=i, name=n['name'].split('|')[0], branch=br, tree=b, tier=n['tier'], parent=own(b, n['parent']) if n['parent'] in by else ('kr_oborvanets' if n['name'] == 'Пастух' else None), hp=s['hp'], atk=s['atk'], **{'def': s['def']}, ini=s['ini'], agi=s['agi'], move=s['move'], range=s['range'], role=n['role'], hire=c[0], pay=c[1], wage=c[1], xp=n['over'].get('xp') or (n['over'].get('bal') or [0] * 5)[4] or V.NEED.get(n['tier'], 0), tag=n.get('tag') or 0, note=n.get('note') or '', look=(sprites.get(i) or {}).get('look', ''), kind=kind, cav=int(n['role'].startswith('cav')), ab=ab, snd=[w or '', sn.get('body', 'human'), sn.get('skill', [])])
    assert not bad, bad
    from balance import XP_IN
    for u in out.values():
        if u['name'] in XP_IN: u['xin'] = XP_IN[u['name']]
    heroes(out)
    for i, t in HEROES.items():                                  # hero_mag_1…4 — уровни из старых сохранений (до 1.9.9)
        for lv in range(1, 5):
            s = dict(zip(('hp', 'atk', 'def', 'ini', 'agi', 'move', 'range'), t['stats'][lv])); k = i + (f'_{lv}' if lv else '')
            out[k] = dict(id=k, name=t['name'], branch='hero', tree='old', tier=lv, parent=None, **s, role='', hire=60 * (lv + 1), pay=0, tag=0, note='', look='', kind=t['kind'], cav=0, ab=[], snd=t['snd'], art=i, fam=t['fam'])
    out['katapulta'] = dict(id='katapulta', name='Катапульта', branch='machine', tree='', tier=2, parent=None, hp=60, atk=24, **{'def': 4}, ini=5, agi=1, move=2, range=5, role='', hire=0, pay=0, tag=0, note='', look='', kind='blunt', cav=0, ab=[], snd=['stone', 'human', []])
    return out, ST


if __name__ == '__main__':
    what = sys.argv[1:] or ['units', 'data', 'sound']; [(GAME / d).mkdir(parents=True, exist_ok=True) for d in ('art/units', 'data', 'sound')]; C = GAME / 'tools' / 'cache.json'
    if 'units' in what:
        jobs = [(ready, (b, U.id)) for b, m in MOD.items() for U in importlib.import_module(m).ALL]; st = [(stub, (b, k)) for b, l in folk.BR.items() for k in range(len(l))] + [(stub, ('kata', 0))]; sp = {}
        few = [w for w in what if w not in ('units', 'data', 'sound')]      # только эти бойцы: export.py units data kr_khuskarl katapulta
        if few:
            sp = json.loads(C.read_text(encoding='utf8')); name = lambda f, j: j[1] if f is ready else 'katapulta' if j[0] == 'kata' else folk.BR[j[0]][j[1]].id; st = [q for q in st if name(*q) in few]; jobs = [q for q in jobs if name(*q) in few]
        with ProcessPoolExecutor(8) as ex:
            for r in [ex.submit(f, j) for f, j in st + jobs]:
                i, m, _, cut = r.result(); sp[i] = m
                cut and print(i, 'обрезано кадров', cut)
        C.write_text(json.dumps(sp), encoding='utf8'); print('бойцов', len(sp))
    if 'data' in what:
        sp = json.loads(C.read_text(encoding='utf8')); D, ST = data(sp); golems(D, sp)
        for i, u in D.items(): u['sp'] = sp[u.get('art', i)]
        import portraits; portraits.build(D)
        ST.pop('units'); (GAME / 'data' / 'units.json').write_text(json.dumps(dict(units=D, titles=TITLE, sound={k: ST[k] for k in ('weapon', 'shot', 'skillshot', 'body', 'vol', 'peak')}), ensure_ascii=False, separators=(',', ':')), encoding='utf8'); print('данные', len(D), (GAME / 'data' / 'units.json').stat().st_size // 1024, 'КБ')
        import crit_fx, fx_crits; FX = fx_crits.load(); FX.update(crit_fx.table())      # критические удары: таблицы веток важнее того, что записано в crit.gd
        for p in sorted((ART / 'folk').glob('crits_*.py')): FX.update(getattr(importlib.import_module(p.stem), 'FX', {}))
        import plain; FX = plain.calm(FX)
        FX = {i: dict(q, n='Критический удар', k=[['rec', 0] if z[0] == 'act' else z for z in q['k']]) for i, q in FX.items() if i in D}
        # живая вода: текст шейдера один на «Тест способностей» и игру
        (GAME / 'shaders' / 'sea.gdshader').write_text('shader_type canvas_item;\nrender_mode unshaded, blend_disabled;\n// Собрано из ../znamena-severa-units/art/hero/sea.glsl (tools/export.py data): править там\nuniform sampler2D noise : filter_linear, repeat_enable;\nuniform vec2 at;\nvarying vec2 wp;\n' + (ART / 'hero' / 'sea.glsl').read_text(encoding='utf8') + '\nvoid vertex() { wp = VERTEX; }\nvoid fragment() { COLOR = sea(floor(wp) + at); }\n', encoding='utf8', newline='\n')
        (GAME / 'data' / 'crits.json').write_text(json.dumps(FX, ensure_ascii=False, separators=(',', ':')), encoding='utf8'); print('критов', len(FX))
        pr = {}; (GAME / 'art' / 'props').mkdir(exist_ok=True)      # картинки способностей героев
        for p in sorted((ART / 'hero').glob('props*.json')):
            shutil.copy(p.with_suffix('.png'), GAME / 'art' / 'props' / (p.stem + '.png'))
            for n, m in json.loads(p.read_text(encoding='utf8')).items(): pr[n] = dict({k: m[k] for k in ('w', 'h', 'x', 'y', 'fps', 'at')}, p=p.stem)
        (GAME / 'data' / 'props.json').write_text(json.dumps(pr, separators=(',', ':')), encoding='utf8'); print('картинок способностей', len(pr))
        shutil.copy(ART / 'icons' / 'icons.png', GAME / 'art' / 'abicons.png'); shutil.copy(ART / 'icons' / 'icons.json', GAME / 'data' / 'abicons.json'); shutil.copy(ART / 'trapper' / 'traps.png', GAME / 'art' / 'traps.png'); shutil.copy(ART / 'trapper' / 'traps.json', GAME / 'data' / 'traps.json')
    if 'sound' in what:
        import sounds
        for n, l in sounds.files().items():
            for k, p in enumerate(l):
                if p.suffix == '.wav' or not (GAME / 'sound' / f'{n}__{k}.wav').exists(): shutil.copy(p, GAME / 'sound' / f'{n}__{k}{p.suffix}')  # Opus Godot не читает: переведённый wav уже лежит
        print('звуков', len(list((GAME / 'sound').glob('*__*'))))
    if 'sound' in what:                                        # музыка и звуки кнопок из 6.2.0 (CC0), общий список
        A6 = GAME.parent / 'Старая игра 6.2.0' / 'audio'
        for n in 'title_nordic_wist map_day_exploration map_night_rising_moon battle_medieval battle_battlegrounds boss_strength_of_the_titans castle_bards_tale stinger_victory stinger_defeat'.split(): (GAME / 'sound' / (n + '.wav')).exists() or shutil.copy(A6 / 'music' / (n + '.ogg'), GAME / 'sound' / (n + '.ogg'))
        for n in 'ui_tap_1 ui_tap_2 ui_tap_3 ui_back ui_tab ui_error ui_panel_open coin_cascade_end coin_single_1 hire_recruit level_up promotion new_day night_falls site_enter castle_captured chest_open footstep_road_1 footstep_road_2 footstep_road_3 purchase_big village_gate'.split(): shutil.copy(A6 / 'ui' / (n + '.ogg'), GAME / 'sound' / ('u_' + n + '.ogg'))
        shutil.copy(A6 / 'music' / 'LICENSES.md', GAME / 'sound' / 'LICENSES.md'); L = {}
        for p in sorted((GAME / 'sound').glob('*__*.*')):
            if p.suffix in ('.wav', '.ogg'): L.setdefault(p.stem.rsplit('__', 1)[0], []).append(p.name)
        (GAME / 'data' / 'sounds.json').write_text(json.dumps(L), encoding='utf8')
