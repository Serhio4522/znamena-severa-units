"""Все картинки игры на одной странице, у каждой свой номер: python -B tools/gallery.py  ->  ../Интерфейс Знамёна Севера.html
Номера не меняются: они записаны в tools/gallery.json, новые картинки получают следующие."""
import base64, io, json, re
from pathlib import Path
from PIL import Image
G = Path(__file__).resolve().parents[1]; A = G / 'art'; D = G / 'data'; OUT = G.parent / 'Интерфейс Знамёна Севера.html'; NUM = G / 'tools' / 'gallery.json'
load = lambda n: json.loads((D / (n + '.json')).read_text(encoding='utf8'))
num = json.loads(NUM.read_text(encoding='utf8')) if NUM.exists() else {}

# имена по началу слова: самое длинное совпадение главнее
RU = {
 'i_it_': 'Вещь: ', 'i_potion_heal': 'Зелье лечения', 'i_potion_might': 'Зелье силы', 'i_potion_rise': 'Зелье воскрешения', 'i_potion_mana': 'Зелье маны', 'hex_fill': 'Клетка, заливка', 'hex_line': 'Клетка, линия', 'hex_thick': 'Клетка, толстая линия', 'shex': 'Кнопка способности',
 'paper': 'Пергамент', 'panel_dark': 'Панель тёмная', 'panel_wood': 'Панель деревянная', 'panel_stone': 'Панель каменная', 'cell': 'Ячейка', 'slot_red': 'Рамка бойца красная', 'slot': 'Рамка бойца, тир ', 'btn': 'Кнопка ', 'ribbon': 'Лента', 'tab': 'Вкладка ', 'cap': 'Шапка ', 'bar_hp': 'Полоска здоровья', 'bar_ok': 'Полоска здоровья своя', 'bar_xp': 'Полоска опыта', 'bar_mp': 'Полоска маны', 'barbox': 'Рамка полоски', 'chain': 'Цепь', 'beam': 'Балка', 'flake': 'Снежинка', 'tag': 'Бирка',
 'i_new': 'Новый поход', 'i_tree': 'Прокачка', 'i_camp': 'Лагерь', 'i_continue': 'Продолжить', 'i_settings': 'Настройки', 'i_about': 'Об игре', 'i_bag': 'Сумка', 'i_auto': 'Автобой', 'i_shop': 'Лавка', 'i_hire': 'Наём', 'i_creative': 'Креатив', 'i_map': 'Карта', 'i_moon': 'Луна', 'i_sun': 'Солнце', 'i_glass': 'Песочные часы', 'i_flagme': 'Флаг свой', 'i_flagfoe': 'Флаг врага', 'i_battle': 'Битва', 'i_quest': 'Цель', 'i_bed': 'Отдых', 'i_music': 'Музыка', 'i_squad': 'Отряд', 'i_coins': 'Монеты', 'i_sword': 'Меч', 'i_plus': 'Плюс', 'i_minus': 'Минус', 'i_sound': 'Звук', 'i_play': 'Пуск', 'i_crown': 'Корона', 'i_def': 'Броня', 'i_lock': 'Замок', 'i_range': 'Дальность', 'i_skull': 'Череп', 'i_up': 'Повышение', 'i_back': 'Назад', 'i_yes': 'Да', 'i_no': 'Нет', 'i_speed': 'Скорость боя', 'i_atk': 'Атака', 'i_agi': 'Ловкость', 'i_gold': 'Золото', 'i_heart': 'Здоровье', 'i_ini': 'Инициатива', 'i_move': 'Ход', 'i_dice': 'Кости', 'i_smith': 'Кузнец', 'i_xp': 'Опыт', 'i_eye': 'Обзор', 'i_infinity': 'Бесконечность', 'i_left': 'Влево', 'i_right': 'Вправо',
 'keep': 'Замок', 'bridge': 'Мост', 'peak': 'Гора', 'speak': 'Гора в снегу', 'drake': 'Дракон на горе, кадр', 'fly': 'Дракон улетает, кадр', 'dragon_': 'Драконья гора пустая', 'dragon': 'Драконья гора', 'town': 'Деревня', 'mine': 'Рудник', 'field': 'Поле с хутором', 'tower': 'Башня', 'church': 'Церковь', 'tavern': 'Таверна', 'camp': 'Лагерь', 'hut': 'Хижина', 'graves': 'Могилы', 'lair': 'Логово', 'dungeon': 'Подземелье', 'shrine': 'Святилище', 'mill': 'Мельница', 'ruin': 'Руины', 'pine': 'Ель', 'spine': 'Ель в снегу', 'leaf': 'Дерево', 'sleaf': 'Дерево в снегу', 'fall': 'Дерево осеннее', 'dead': 'Сухое дерево', 'sdead': 'Сухое дерево в снегу', 'sign': 'Указатель', 'reed': 'Камыш', 'shoal': 'Отмель', 'chest': 'Сундук', 'rock': 'Камень', 'bush': 'Куст', 'fbush': 'Куст осенний', 'stump': 'Пень', 'log': 'Бревно', 'mush': 'Грибы', 'tuft': 'Трава', 'stuft': 'Трава в снегу', 'lily': 'Кувшинка', 'flower': 'Цветы', 'gate': 'Ворота',
 'high_': 'Возвышенность ', 'pthrone': 'Трон', 'turret': 'Башня стены', 'sturret': 'Башня в снегу', 'cturret': 'Башня склепа', 'pcolb': 'Колонна зала, обломок', 'pcol': 'Колонна зала', 'pwall': 'Стена зала', 'pgal': 'Галерея зала', 'pwindow': 'Витраж зала', 'pexit': 'Дверь зала', 'pdark': 'Темнота зала', 'psidel': 'Боковая стена зала слева', 'psider': 'Боковая стена зала справа', 'prail': 'Перила зала', 'pstep': 'Ступени зала', 'sgate': 'Ворота в снегу', 'cgate': 'Ворота склепа', 'bigskull': 'Череп дракона', 'column': 'Колонна', 'rcolumn': 'Колонна руин', 'columnb': 'Обломок колонны', 'deadtree': 'Сухое дерево', 'sdeadtree': 'Сухое дерево в снегу', 'oak': 'Дуб', 'fir': 'Ель', 'sfir': 'Ель в снегу', 'soak': 'Дуб в снегу', 'maple': 'Клён', 'obelisk': 'Обелиск', 'statue': 'Статуя', 'post': 'Столб стены', 'spost': 'Столб в снегу', 'cpost': 'Столб склепа', 'rockwall': 'Скала у края', 'srockwall': 'Скала в снегу', 'brockwall': 'Скала чёрная', 'crockwall': 'Скала склепа', 'shroom': 'Гриб', 'wall': 'Стена', 'swall': 'Стена в снегу', 'cwall': 'Стена склепа', 'portal': 'Портал', 'hay': 'Стог', 'well': 'Колодец', 'tent': 'Шатёр', 'boulder': 'Валун', 'mboulder': 'Валун замшелый', 'sboulder': 'Валун в снегу', 'bboulder': 'Валун чёрный', 'stalag': 'Сталагмит', 'bstalag': 'Сталагмит чёрный', 'tapr': 'Гобелен красный', 'tapb': 'Гобелен синий', 'crates': 'Ящики', 'side': 'Боковая стена', 'sside': 'Боковая стена в снегу', 'cside': 'Боковая стена склепа', 'barrels': 'Бочки', 'crystal': 'Кристалл', 'leafl': 'Створка ворот левая', 'leafr': 'Створка ворот правая', 'ribs': 'Рёбра', 'banner_red': 'Знамя красное', 'banner_blue': 'Знамя синее', 'cart': 'Телега', 'window': 'Окно', 'ledge': 'Уступ', 'bledge': 'Уступ чёрный', 'wheat': 'Пшеница', 'logs': 'Брёвна', 'rlogs': 'Брёвна гнилые', 'peb': 'Камешки', 'mpeb': 'Камешки замшелые', 'speb': 'Камешки в снегу', 'bpeb': 'Камешки чёрные', 'stakes': 'Колья', 'brazier': 'Жаровня', 'hedge': 'Живая изгородь', 'shedge': 'Изгородь в снегу', 'fence': 'Ограда', 'hot': 'Горячая трещина', 'low': 'Низкая стенка', 'slow': 'Низкая стенка в снегу', 'clow': 'Низкая стенка склепа', 'rlow': 'Низкая стенка руин', 'coffin': 'Гроб', 'campfire': 'Костёр', 'bones': 'Кости', 'torch': 'Факел', 'puddle': 'Лужа', 'skull': 'Череп', 'rubble': 'Обломки', 'srubble': 'Обломки в снегу', 'crubble': 'Обломки склепа', 'brubble': 'Обломки чёрные', 'leaves': 'Листья', 'straw': 'Солома', 'crack': 'Трещина', 'sword': 'Меч в земле', 'fern': 'Папоротник', 'arrow': 'Стрела', 'shield': 'Щит на земле',
 'brand': 'Огонь инквизитора', 'angel': 'Ангел', 'pike': 'Копьё с неба', 'jaws': 'Челюсти капкана', 'slash': 'Росчерк', 'twist': 'Смерч', 'cross': 'Крест-удар', 'star': 'Вспышка', 'shards': 'Осколки', 'claws': 'Когти', 'burst': 'Взрыв', 'rock_big': 'Скала', 'wave': 'Волна по земле', 'shaft': 'Стрела с неба', 'gas': 'Ядовитое облако', 'ice': 'Лёд', 'fire_': 'Огонь ', 'splash': 'Брызги', 'smoke': 'Дым', 'soul_': 'Огонь духа ', 'viol_': 'Огонь лиловый ', 'scorch': 'Ожог на земле', 'ball': 'Огненный шар', 'venom': 'Яд, сгусток', 'spell': 'Чары, сгусток', 'drip': 'Капля', 'bubble': 'Пузырь'}
WORD = {'red': 'красная', 'blue': 'синяя', 'green': 'зелёная', 'gold': 'золотая', 'wood': 'деревянная', 'stone': 'каменная', 'dark': 'тёмная', 'scroll': 'свиток', 'grey': 'серая', 'steel': 'сталь', 'aqua': 'бирюза', 'dust': 'пыль', 'fire': 'огонь', 'bone': 'кость', 'd': 'нажатая', 'off': 'не выбрана', 'big': 'большая', 'old': 'силок', 'l': 'большой', 'm': 'средний', 'n': 'малый', 's': 'искра', 'fall': 'осенний', 'snow': 'в снегу', 'dead': 'сухой', 'grass': 'трава', 'moss': 'мох', 'rock': 'скала', 'court': 'двор', 'crypt': 'склеп', 'ruin': 'руины', 'lava': 'лава', 'r': 'красный', 'b': 'синий', 'p': 'лиловый'}
def items():
    s = (G / 'scripts' / 'items.gd').read_text(encoding='utf8'); return dict(re.findall(r'(\w+)\s*=\s*\{[^}]*?\bn\s*=\s*"([^"]+)"', s))
IT = items()
OLD = {'x_potion_' + k: 'i_potion_' + k for k in ('heal', 'might', 'rise', 'mana')}   # новые зелья держат номера старых
RANK = ('простая', 'добротная', 'редкая', 'чудесная', 'легендарная'); SLOT = dict(weapon='оружие', armor='защита', charm='сувенир'); WHO = dict(man='воины и герои', beast='звери и чудовища', spirit='духи', machine='машины')
KEY = dict(hp='ОЗ', atk='атака', ini='инициатива', move='ход', range='дальность'); KEY['def'] = 'броня'
def wares():
    """вещи из items.gd: имя, место, цена, прибавки, сила словами, редкость (как Items.rank)"""
    s = (G / 'scripts' / 'items.gd').read_text(encoding='utf8'); o = {}
    for m in re.finditer(r'^\t(\w+) = \{((?:who|slot) = .*?)\}[,}]*$', s[s.index('const ITEMS'):s.index('const KEYS')], re.M):
        q = m[2]; f = lambda k: (re.search(r'\b' + k + r' = "([^"]*)"', q) or [0, ''])[1]; v = lambda k: int((re.search(r'\b' + k + r' = (-?\d+)', q.split('R = ')[0]) or [0, 0])[1])
        t = f('t'); p = v('price'); plus = [f'{v(k):+d} {w}'.replace('-', '−') for k, w in KEY.items() if v(k) and not (k == 'range' and t)]
        o[m[1]] = dict(n=f('n'), slot=f('slot'), who=f('who') or 'man', price=p, t=t, plus=', '.join(plus), rank=v('rank') if v('rank') else (0 if p < 100 else 1) if not t else 2 if p < 200 else 3 if p < 250 else 4)
    return o
def words(q): return (q['plus'] + ('. ' if q['plus'] and q['t'] else '') + q['t']).strip()
DRINK = dict(heal='Возвращает бойцу 60% ОЗ', might='+25% атаки бойцу в следующем бою', rise='Поднимает павшего бойца', mana='Так нарисован целебный источник на карте')
def framed(U, icon, rank):
    """вещь в своей рамке, вдвое крупнее, чем в игре"""
    ui = Image.open(A / 'ui.png').convert('RGBA'); cut = lambda n: ui.crop((U[n][0], U[n][1], U[n][0] + U[n][2], U[n][1] + U[n][3])); c = cut('cell_%d' % rank if rank else 'cell').resize((72, 72), 0); i = cut(icon); c.alpha_composite(i, (max(0, (72 - i.width) // 2), max(0, (72 - i.height) // 2))) ; return c
# нарисовано, но игра этого сейчас не показывает
SPARE = {'panel_stone', 'hex_line', 'crux', 'twist_viol', 'twist_soul', 'soul_s', 'viol_s', 'ladder', 'h_skip', 'h_skin', 'h_golem', 'h_ispolin', 'h_pact2', 'speb2', 'mpeb1', 'sboulder3', 'mboulder3', 'bush_dead3', 'sdeadtree2', 'sdeadtree3'} | {c + 'rockwall%d' % i for c in ('', 's', 'b', 'c') for i in (0, 1)}
def ru(n):
    n = OLD.get(n, n)
    if n[:2] == 's_' and 'i_' + n[2:] in RU: return RU['i_' + n[2:]] + ', маленький'
    k = max((p for p in RU if n.startswith(p)), key=len, default=''); t = n[len(k):].strip('_') if k else n; w = [WORD.get(x, 'вид ' + str(int(x) + 1) if x.isdigit() else x) for x in re.findall(r'\d+|[a-z]+', t)]; return ' '.join([(RU[k].strip() if k else n)] + (w if k else [])).strip()

SECT = []; IMG = {}
def pic(n, f=None):
    if not isinstance(IMG.get(n), str): b = io.BytesIO(); (IMG[n] if n in IMG else Image.open(f or A / (n + '.png')).convert('RGBA')).save(b, 'WEBP', lossless=True, method=3, quality=60); IMG[n] = 'data:image/webp;base64,' + base64.b64encode(b.getvalue()).decode()
    return n
def code(letter, name):
    t = num.setdefault(letter, {}); t.setdefault(name, max(t.values(), default=0) + 1); return f'{letter}-{t[name]}'
def sect(letter, title, note, l, keep=False):
    """l: (внутреннее имя, подпись, лист, кадры [[x, y, w, h]…], кадров в секунду)"""
    SECT.append(dict(t=title, n=note, l=[dict(c=code(letter, OLD.get(q[0], 'i_' + q[0][2:] if q[0].startswith('x_it_') else q[0])), n=q[1], k=q[0], i=q[2], f=q[3], s=q[4], **(q[5] if len(q) > 5 else {}), **({'z': 1} if q[0] in SPARE else {})) for q in l]))
    if not keep: SECT[-1]['l'].sort(key=lambda q: int(q['c'].split('-')[1]))

def scheme():
    """вещи для страницы «Предметы» в схеме: python -B tools/gallery.py --items  ->  ../znamena-severa-units/art/items"""
    U = load('ui'); o = G.parent / 'znamena-severa-units' / 'art' / 'items'; o.mkdir(exist_ok=True); W = wares()
    for k, q in W.items(): framed(U, 'x_it_' + k, q['rank']).save(o / (k + '.png'), optimize=True)
    for k in OLD: framed(U, k, 0).save(o / (k + '.png'), optimize=True)
    d = dict(who=WHO, slot=SLOT, rank=RANK, items={k: dict(n=q['n'], who=q['who'], slot=q['slot'], rank=q['rank'], price=q['price'], text=words(q)) for k, q in W.items()}, drink={k: [ru(k), DRINK[k[9:]]] for k in OLD})
    (o / 'items.json').write_text(json.dumps(d, ensure_ascii=False, indent=0), encoding='utf8'); print('вещей', len(W))

def main():
    U = load('ui'); box = lambda q: [[int(v) for v in q[:4]]]; icon = lambda n: n[:2] in ('i_', 's_')
    sect('З', 'Значки', 'Кнопки меню, характеристики, стрелки', [(n, ru(n), pic('ui'), box(q), 0) for n, q in U.items() if icon(n)])
    W = wares(); L = [('x_it_' + k, q['n'], framed(U, 'x_it_' + k, q['rank'])) for k, q in W.items()] + [(n, ru(n), framed(U, n, 0)) for n in OLD]; S = Image.new('RGBA', (72 * 12, 72 * -(-len(L) // 12))); at = {}
    for i, (n, t, im) in enumerate(L): S.paste(im, (i % 12 * 72, i // 12 * 72)); at[n] = [[i % 12 * 72, i // 12 * 72, 72, 72]]
    IMG['wares'] = S; pic('wares')
    for who, t in WHO.items():
        l = sorted((q['slot'] != 'weapon', q['slot'] == 'charm', q['rank'], q['price'], k) for k, q in W.items() if q['who'] == who)
        sect('В', 'Вещи: ' + t, 'Рамка показывает редкость: дуб — простая, зелёная — добротная, синяя — редкая, фиолетовая — чудесная, золотая со свечением — легендарная', [('x_it_' + k, W[k]['n'], 'wares', at['x_it_' + k], 0, dict(d=words(W[k]), g=W[k]['rank'], e=f"{RANK[W[k]['rank']]} вещь, {SLOT[W[k]['slot']]}, цена {W[k]['price']}")) for *_, k in l], True)
    sect('В', 'Зелья', 'Их пьют на экране «Отряд»', [(n, ru(n), 'wares', at[n], 0, dict(d=DRINK[n[9:]])) for n in OLD])
    sect('К', 'Кнопки, рамки, панели', 'Из них собраны все экраны', [(n, ru(n), pic('ui'), box(q), 0) for n, q in U.items() if n[:2] not in ('i_', 's_', 'x_')])
    S = load('abicons'); who = {}
    for u in load('units')['units'].values() if isinstance(load('units')['units'], dict) else load('units')['units']:
        for a in u['ab']:
            if a.get('icon'): who.setdefault(a['icon'], {}).setdefault(a['n'], a.get('t', ''))
    sect('С', 'Значки способностей', 'Кнопки способностей и знаки над бойцами', [(n, ', '.join(list(who[n])[:3]) + (' и ещё %d' % (len(who[n]) - 3) if len(who[n]) > 3 else '') if n in who else RU.get(n, 'Знак состояния'), pic('abicons'), [[int(i) % 64 * 32, int(i) // 64 * 32, 32, 32]], 0) for n, i in S.items()])
    sect('М', 'Карта похода', 'Места, горы, деревья, мосты', [(n, ru(n), pic('land'), box(q), 0) for n, q in load('land').items()])
    sect('П', 'Поле боя', 'Стены, деревья, камни, мелочи', [(n, ru(n), pic('field'), box(q), 0) for n, q in load('field').items()])
    sect('Т', 'Полы поля боя', 'Чем выстлана земля', [(p.stem, p.stem.replace('floor_', 'пол '), pic(p.stem), [[0, 0, *Image.open(p).size]], 0) for p in sorted(A.glob('floor_*.png'))])
    sect('Э', 'Эффекты', 'Огонь, яд, росчерки, вспышки', [(n, ru(n), pic('fx'), [[*p, q['w'], q['h']] for p in q['at']], q['fps']) for n, q in load('fx').items()])
    j = load('traps'); T = Image.open(A / 'traps.png'); R = j['rows'] if isinstance(j['rows'], list) else list(j['rows']); sect('Л', 'Ловушки', 'Лежат на клетке', [(str(r), str(r), pic('traps'), [[c * j['w'], i * j['h'], j['w'], j['h']] for c in range(T.width // j['w'])], j['fps'] if isinstance(j['fps'], (int, float)) else 8) for i, r in enumerate(R)])
    sect('Р', 'Птицы и дракончик', 'Летают в критах и способностях', [(n, n, pic('birds'), [[c * 64, r * 64, 64, 64] for c in range(8)], 8) for r, n in enumerate(('Ястреб тёмный', 'Ястреб светлый', 'Дракончик'))])
    known = {'ui', 'abicons', 'land', 'field', 'fx', 'traps', 'birds', 'portraits', 'noise', 'font', 'text', 'title', 'bold', 'boldp', 'bare'}      # новые отдельные листы не теряются
    more = [p for p in sorted(A.glob('*.png')) if p.stem not in known and not p.stem.startswith('floor_')]
    if more: sect('О', 'Остальные листы', 'Целиком', [(p.stem, p.stem, pic(p.stem), [[0, 0, *Image.open(p).size]], 0) for p in more])
    J = load('units'); N = dict(idle='стойка', walk='ходьба', attack_side='удар вбок', attack_up='удар вверх', attack_down='удар вниз', attack_upl='удар влево вверх', attack_downl='удар влево вниз', attack_up2='выстрел круто вверх', attack_down2='выстрел круто вниз', crit='критический удар', skill='способность', hurt='ранен', death='гибель', turn='разворот', arrow='снаряд', blink='моргает')
    B = {}
    for i, u in J['units'].items():
        s = u['sp']; an = {}
        if u.get('art', i) != i: continue                                            # уровни героя рисуются тем же листом
        for a, l in sorted(s['an'].items(), key=lambda q: list(N).index(q[0]) if q[0] in N else 99):
            m = s['anims'].get(a); an[N.get(a, a)] = [m[0] if m else 9, [s['fr'][k] for k in l]]
        B.setdefault(u['branch'], []).append(dict(c=code('Б', i), n=u['name'], k=i, u=pic('u_' + i, A / 'units' / (i + '.png')), a=an, t=u['tier'], h=[u['hp'], u['atk'], u['def'], u['ini']], ab=[q['n'] for q in u['ab']]))
    NUM.write_text(json.dumps(num, ensure_ascii=False, indent=0), encoding='utf8')
    data = json.dumps(dict(s=SECT, b=[dict(t=J['titles'].get(k, 'Орудия'), l=sorted(l, key=lambda q: q['t'])) for k, l in B.items()], i=IMG), ensure_ascii=False, separators=(',', ':'))
    OUT.write_text(HTML.replace('/*DATA*/', data), encoding='utf8'); print(OUT.name, OUT.stat().st_size // 2 ** 20, 'МБ, картинок', sum(len(q['l']) for q in SECT), 'бойцов', sum(map(len, B.values())))

HTML = '''<!doctype html><html lang="ru"><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Интерфейс Знамёна Севера</title><style>
body{margin:0;background:#1b1622;color:#e9dcc3;font:15px/1.35 Verdana,sans-serif}header{position:sticky;top:0;z-index:5;background:#2a2030;border-bottom:3px solid #8a5a2c;padding:10px 14px}h1{margin:0 0 6px;font-size:20px;color:#f0c060}
input{font:inherit;background:#120e1a;color:#fff;border:2px solid #6d4c2c;padding:7px 10px;width:min(420px,90%)}nav{margin-top:8px;display:flex;flex-wrap:wrap;gap:6px;max-height:68px;overflow-y:auto}nav a{white-space:nowrap;color:#e9dcc3;background:#3a2c3c;padding:4px 9px;text-decoration:none;border:1px solid #6d4c2c}
main{padding:0 14px 60px}h2{color:#f0c060;margin:26px 0 2px;scroll-margin-top:175px}p{margin:0 0 10px;color:#b7a894}.g{display:flex;flex-wrap:wrap;gap:8px}.c{background:#2a2230;border:2px solid #4a3848;padding:8px;cursor:pointer;display:flex;flex-direction:column;align-items:center;gap:5px;max-width:230px;min-width:96px}.c:hover,.c:focus{border-color:#f0c060;outline:0}
.c b{color:#f0c060;font-size:16px}.c span{font-size:12px;text-align:center}small{font-size:11px;color:#b7a894;text-align:center}small.d{color:#e9dcc3;font-size:12px}.c.w{width:170px}.c i{font-size:11px;font-style:normal;background:#6e1a36;color:#ffd9c0;padding:2px 6px}.r1{color:#8edc7c}.r2{color:#7cb8ff}.r3{color:#cf9cff}.r4{color:#ffd65c}canvas{image-rendering:pixelated;max-width:210px;object-fit:contain}.hide{display:none}
dialog{background:#2a2230;color:inherit;border:3px solid #8a5a2c;max-width:min(1100px,94vw);max-height:90vh;overflow:auto}dialog::backdrop{background:#000b}dialog h2{margin:0 0 4px}.r{display:flex;flex-wrap:wrap;gap:12px;margin-top:10px}.r figure{margin:0;background:#1b1622;padding:8px;text-align:center}figcaption{font-size:13px;color:#f0c060}.fr{display:flex;flex-wrap:wrap;gap:4px;margin-top:10px}.fr div{background:#1b1622;padding:4px;text-align:center;font-size:12px}button{font:inherit;background:#6d3a1c;color:#fff;border:2px solid #c08040;padding:6px 12px;cursor:pointer}
</style><header><h1>Знамёна Севера: все картинки</h1><input id="q" placeholder="Номер или название: М-12, ель, Берсерк, не используется" aria-label="Поиск"><nav id="n"></nav></header><main id="m"></main><dialog id="d"></dialog><script>
const X=/*DATA*/;const I={},M=document.getElementById('m'),N=document.getElementById('n'),Q=document.getElementById('q'),Dg=document.getElementById('d');let live=[];
const el=(t,p={},...k)=>{const e=Object.assign(document.createElement(t),p);e.append(...k);return e};
const im=n=>I[n]||(I[n]=new Promise(r=>{const i=new Image;i.onload=()=>r(i);i.src=X.i[n]}));
function simple(q,k){const w=Math.max(...q.f.map(f=>f[2])),h=Math.max(...q.f.map(f=>f[3])),c=el('canvas',{width:w,height:h});c.style.width=w*k+'px';c.style.height='auto';im(q.i).then(i=>{const v=c.getContext('2d'),d=n=>{const f=q.f[n];v.clearRect(0,0,w,h);v.drawImage(i,f[0],f[1],f[2],f[3],0,0,f[2],f[3])};d(0);if(q.s&&q.f.length>1)live.push({c,d,n:q.f.length,s:q.s})});return c}
function man(u,l,k,one){const x0=Math.min(...l.map(f=>f[4])),y0=Math.min(...l.map(f=>f[5])),x1=Math.max(...l.map(f=>f[4]+f[2])),y1=Math.max(...l.map(f=>f[5]+f[3])),c=el('canvas',{width:x1-x0,height:y1-y0});c.style.width=(x1-x0)*k+'px';c.style.maxWidth='none';im(u.u).then(i=>{const v=c.getContext('2d'),d=n=>{const f=l[n];v.clearRect(0,0,c.width,c.height);v.drawImage(i,f[0],f[1],f[2],f[3],f[4]-x0,f[5]-y0,f[2],f[3])};d(0);if(!one&&l.length>1)live.push({c,d,n:l.length,s:one===0?9:l.s||9})});return c}
function open_(...k){Dg.replaceChildren(el('button',{textContent:'Закрыть',onclick:()=>Dg.close()}),...k);Dg.showModal();Dg.scrollTop=0}
function card(q,c,f){const e=el('div',{className:'c',tabIndex:0,onclick:f,onkeydown:v=>{if(v.key==='Enter')f()}},c,el('b',{textContent:q.c}),el('span',{textContent:q.n,className:q.g===undefined?'':'r'+q.g}));if(q.e)e.append(el('small',{textContent:q.e}));if(q.d){e.append(el('small',{className:'d',textContent:q.d}));e.classList.add('w')}if(q.z)e.append(el('i',{textContent:'не используется'}));e.dataset.s=(q.c+' '+q.n+' '+q.k+' '+(q.x||'')+' '+(q.d||'')+' '+(q.e||'')+(q.z?' не используется':'')).toLowerCase();return e}
const lazy=new IntersectionObserver(l=>l.forEach(z=>{if(z.isIntersecting){lazy.unobserve(z.target);z.target.fill()}}),{rootMargin:'400px'});
function sect(t,n,l,mk,id){const g=el('div',{className:'g'});N.append(el('a',{href:'#'+id,textContent:t+' '+l.length}));M.append(el('section',{},el('h2',{id,textContent:t}),el('p',{textContent:n}),g));for(const q of l){const h=el('div'),e=mk(q,h);h.fill=()=>h.append(h.make());h.style.minHeight='32px';lazy.observe(h);g.append(e)}}
X.s.forEach((s,j)=>sect(s.t,s.n,s.l,(q,h)=>{h.make=()=>simple(q,q.f[0][2]<40?3:q.f[0][2]<90?2:1);return card(q,h,()=>open_(el('h2',{textContent:q.c+' · '+q.n}),el('p',{textContent:(q.e?q.e+'. ':'')+(q.d||'')}),el('p',{textContent:'Имя в игре: '+q.k+', размер '+q.f[0][2]+'×'+q.f[0][3]}),simple(q,q.f[0][2]<60?8:q.f[0][2]<160?4:2),el('div',{className:'fr'},...(q.f.length>1?q.f.map((f,i)=>el('div',{},simple({...q,f:[f],s:0},1.5),el('br'),'кадр '+(i+1))):[]))))},'s'+j));
X.b.forEach((b,j)=>sect(b.t,'Нажмите на бойца: все движения по кадрам',b.l,(q,h)=>{q.x=b.t+' '+q.ab.join(' ');const A=q.a['стойка'];h.make=()=>{A[1].s=A[0];return man(q,A[1],1.5)};const e=card({...q,n:q.n+' · тир '+(q.t<0?'−1':q.t)},h,()=>{const box=el('div',{className:'fr'}),show=(n,a)=>box.replaceChildren(el('p',{textContent:q.c+', '+n+':'}),...a[1].map((f,i)=>el('div',{},man(q,[f],2,1),el('br'),'кадр '+(i+1))));open_(el('h2',{textContent:q.c+' · '+q.n}),el('p',{textContent:'ОЗ '+q.h[0]+', атака '+q.h[1]+', броня '+q.h[2]+', инициатива '+q.h[3]+(q.ab.length?'. Способности: '+q.ab.join(', '):'')}),el('p',{textContent:'Нажмите на движение, чтобы увидеть его по кадрам.'}),el('div',{className:'r'},...Object.entries(q.a).map(([n,a])=>{a[1].s=a[0];return el('figure',{onclick:()=>{show(n,a);box.scrollIntoView({behavior:'smooth'})},style:'cursor:pointer'},man(q,a[1],2),el('figcaption',{textContent:n}))})),box)});return e},'b'+j));
Q.oninput=()=>{const s=Q.value.trim().toLowerCase();for(const e of document.querySelectorAll('.c'))e.classList.toggle('hide',!!s&&!(/^[а-я]-\\d+$/.test(s)?e.dataset.s.startsWith(s+' '):e.dataset.s.includes(s)));for(const e of M.children)e.classList.toggle('hide',!e.querySelector('.c:not(.hide)'))};
setInterval(()=>{const t=performance.now()/1000;live=live.filter(q=>q.c.isConnected||t<3);for(const q of live){const r=q.c.getBoundingClientRect();if(r.bottom>0&&r.top<innerHeight)q.d(Math.floor(t*q.s)%q.n)}},70);
</script></html>'''
import sys
if __name__ == '__main__': scheme() if '--items' in sys.argv else main()
