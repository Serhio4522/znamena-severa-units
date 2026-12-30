"""Способности веток главных героев в «Тесте способностей»: имя из generator/heroes_v8.py -> правило. Одинаковые имена различает «имя@облик».
pw — что происходит (hero/powers.js), pose — каким движением героя. Остальные ключи те же, что в art/battle.js: пассивные считает он сам."""
def A(m, aim='self', r=0, icon='sword', pw='', **k): return dict(m=m, aim=aim, r=r, icon=icon, pw=pw, **k)
def S(i, n, **v): return [i, n, v]
act = lambda *a, **k: A('act', *a, **k); pas = lambda icon, pw, **k: A('pass', 'self', 0, icon, pw, **k)
BLIND, FREEZE, STUN, ROOT = S('down', 1, blind=.5), S('frost', 1, stun=1), S('stun', 1, stun=1), S('trap', 1, move=-99)
NOHEAL = lambda n: S('curse', n, noheal=1)
UNDEAD = ['skeleton', 'spirit']
R = {
 # ---- Маг: пространство
 'Поднять в воздух': [('Бросить гекс', act('shot', 3, 'knock', 'tear', x=1.5)), ('Поднять врага', act('shot', 3, 'wind', 'carry', far=3))],
 'Поднять врага': act('shot', 3, 'wind', 'carry', far=3),
 'Скачок': act(icon='swap', pw='blink', cell=40, cd=3, useMove=1), 'Врата': act(icon='swap', pw='gates', cell=40, cd=5), 'Массовый скачок': act(icon='swap', pw='blink', cell=40, cd=4, team=6, mass=.25, useMove=1),
 'Огромная глыба': act('shot', 4, 'stone', 'tear', x=1.5, side=.5, big=1, stay=2), 'Каменный град': act('shot', 5, 'rocks', 'stones', x=1.1, n=3, cd=2), 'Гора с небес': act('shot', 5, 'peak', 'mountain', x=1.2, area=2, cd=3),
 'Перестройка поля': act(icon='bonewall', pw='wall', cell=4, look='stonewall', n=3, cd=3), 'Тяготение': act('shot', 4, 'tornado', 'gravity', x=.8, area=2, cd=4, st=[S('slow', 1, move=-2)]),
 'Крепкие цепи': act('shot', 3, 'lunge', 'chains', n=1, cd=3, st=[STUN, S('trap', 2, move=-99)]), 'Нерушимые оковы': act('shot', 4, 'lunge', 'chains', n=3, cd=5, st=[STUN, S('trap', 2, move=-99)]),
 # стихии
 'Общий поток': pas('soul', 'flow', magup=.15),
 'Водяной вал': act('shot', 4, 'drain', 'wave', x=.8, len=4, push=1, st=[S('slow', 2, wet=1)]), 'Великая волна': act('shot', 14, 'drain', 'wave', x=.8, len=20, wide=1, push=2, hl=15, cd=4),
 'Ледяной плен': act('shot', 4, 'frost', 'icebolt', x=1.2, cd=2, st=[S('frost', 1, move=-2)]), 'Вечная зима': act('shot', 5, 'blizzard', 'winter', area=3, n=3, x=.5, cd=5, st=[S('frost', 1, move=-2)]),
 'Сила прилива': pas('soul', 'tide', sea=dict(out=.5, df=4, near=.9, ndf=8)), 'Воля океана': pas('soul', 'tide', sea=dict(out=1.2, df=12, near=1.2, ndf=12, inn=-.4, regen=.15, fast=1)),
 'Разлив': act(icon='drain', pw='flood', x=.7, dmg=.4, n=3, cd=4, st=[S('slow', 2, wet=1)]),
 'Живая вода': act(icon='heart', pw='mend', cell='ally', r=3, hl=25, cd=2, look='aqua', clean=1),
 'Вязкое время': act('shot', 4, 'slow', 'timeslow', cd=2, st=[S('slow', 2, move=-2, ini=-3)]), 'Застывший миг': act('shot', 4, 'stun', 'timestop', area=1, cd=5, st=[STUN]), 'Лишний миг': act(icon='swap', pw='gift', cell='ally', r=3, cd=3),
 'Шаг в прошлое': act(icon='swap', pw='stepback', cd=4), 'Откат времени': act(icon='swap', pw='rewind', once=1),
 'Сила грозы': pas('soul', 'gale', magup=.15, gale=[.25, 3, .6]), 'Удар молнии': act('shot', 4, 'drain', 'strike', x=1.6, cd=2), 'Цепной разряд': pas('soul', 'forks', fork=[2, .4]), 'Цепная гроза': pas('soul', 'forks', fork=[3, .6]),
 'Грозовая туча': act('shot', 5, 'tornado', 'cloud', x=.6, dmg=.25, area=1, n=3, cd=4), 'Великая буря': act(icon='tornado', pw='tempest', x=.45, dmg=.2, n=3, cd=6),
 # тьма
 'Кровавая сделка': act('shot', 3, 'blood' if 0 else 'drain', 'deal', x=1.7, cost_hp=10, ret=20, cd=2, strike=0), 'Кровавая сделка@Повелитель воли': act('shot', 3, 'drain', 'deal', x=1.7, cost_hp=10, ret=20, cd=2, st=[NOHEAL(1)]),
 'Собранные души': pas('soul', 'souls', reap=[4, .05, 0, 3]), 'Сытость': pas('soul', 'souls', reap=[4, .05, 0, 5], flat_heal=10), 'Взрыв душ': act('shot', 4, 'soul', 'soulburst', x=.25, area=2, cd=3),
 'Голос с того света': act(icon='ghost', pw='ghost', life=1, cd=5), 'Душа с того света': act(icon='ghost', pw='ghost', life=2, cd=5, any=1),
 'Чёрная метка': act('shot', 4, 'curse', 'hexmark', cd=2, st=[S('curse', 2, out=-.2, noheal=1)]), 'Чёрная метка@Ломающий волю': act('shot', 4, 'curse', 'hexmark', cd=3, rob=.35, st=[S('curse', 2, out=-.35, noheal=1)]),
 'Облик демона': act(icon='horns', pw='demon', n=3, cd=6, form=dict(out=1.2, df=10, inn=-.3, mv=6)), 'Истинный облик': act(icon='horns', pw='demon', n=0, once=1, killheal=40, form=dict(out=2, df=16, inn=-.5, mv=7)),
 # ---- Паладин: щит
 'Клятва щита': act(icon='shield', pw='oath', cell='ally', r=1, only=1, st=[S('shield', 0, inn=-.3)]), 'Живая стена': pas('shield', 'bulwark', front=.25), 'Ответ щитом': pas('shield', 'bulwark', front=.25, thorns=.2),
 'Последний рубеж': pas('shield', 'laststand', last=1), 'Стяг обета': act(icon='crown', pw='banner', look='flag', area=2, n=3, cd=5, st=[S('up', 1, out=.1, **{'def': 2})]), 'Великое знамя': act(icon='crown', pw='banner', look='flagbig', area=3, n=99, cd=4, st=[S('up', 1, out=.15, **{'def': 4})]),
 'На помощь': act(icon='lunge', pw='rescue', cell='ally', r=4, only=1, cd=3, st=[S('shield', 1, inn=-1)]), 'Общая клятва': pas('heads', 'bond', area=2, bond=[2, 0]), 'Нерушимое братство': pas('heads', 'bond', area=3, bond=[3, .15]),
 'Расплата': pas('rage', 'payback', payback=[.1, .3]), 'Кровь за кровь': pas('sword', 'avenge', avenge=[4, 1.3], payback=[.1, .3]),
 # свет
 'Светлый клинок': pas('heart', 'lightblade', bladeheal=[2, .2]), 'Возложение рук': act(icon='heart', pw='mend', cell='ally', r=1, hl=30, cd=2, look='gold'), 'Чистый свет': act(icon='heart', pw='mend', cell='ally', r=3, hl=40, cd=2, look='gold', clean=2),
 'Встань и сражайся': act(icon='heart', pw='raiseally', once=1, part=.3), 'Тёплый свет': pas('heart', 'halo', area=2, warm=[2, 5]), 'Полдень': pas('fire', 'halo', area=3, warm=[3, 7], dread=[3, .15, -1, 0]),
 'Вспышка': act(icon='firering', pw='flash', x=.8, area=1, cd=3, st=[BLIND]), 'Луч зари': act('shot', 4, 'pierce', 'sunray', x=.9, len=4, prc=1, cd=3), 'Рассвет': act('shot', 14, 'pierce', 'sunray', x=1.1, len=20, prc=1, cd=4, st=[BLIND], big=1),
 'Изгнание нечисти': pas('sword', 'smite', bane=UNDEAD, baneX=1.3), 'Столп света': act('shot', 4, 'firering', 'pillar', x=1, area=2, cd=4, st=[BLIND]),
 # кара
 'Тяжёлый замах': act('blow', 1, 'sword', 'blow', x=1.6, cd=2, pose='crit'), 'Раскол доспеха': act('blow', 1, 'crack', 'blow', x=1.6, prc=.5, cd=2, pose='crit', split=1, st=[S('crack', 2, **{'def': -3})]),
 'Широкий взмах': act('blow', 1, 'scythe', 'sweep', x=1.1, arc=3, cd=2, pose='crit'), 'Вихрь стали': act(icon='tornado', pw='whirl', x=1.2, area=1, hl=5, cd=3, pose='crit', look='steel'),
 'Приговор': pas('scythe', 'verdict', doomed=[.3, 1.3]), 'Без пощады': pas('scythe', 'verdict', doomed=[.4, 1.3], frenzy=1),
 'Натиск': act('blow', 1, 'horns', 'charge', len=5, x=1, step=.08, push=1, n=1, cd=2, pose='crit'), 'Сквозь строй': act('blow', 1, 'horns', 'charge', len=5, x=1, step=.08, push=0, n=2, cd=2, pose='crit'), 'Лавина': act('blow', 1, 'horns', 'charge', len=6, x=1, step=.08, push=0, n=9, cd=3, pose='crit', first=[STUN]),
 'Вызов на поединок': act('shot', 3, 'taunt', 'duel', cd=4, st=[S('taunt', 2, only=1, vs=.3)]), 'Слава победителя': pas('crown', 'glory', glory=[.1, 2, 3]),
 # ---- Лучник
 'Точный выстрел': pas('mark', 'steady', steady=.2), 'Дальний выстрел': pas('mark', 'steady', steady=.25, reachup=2), 'Метка добычи': act('shot', 9, 'mark', 'prey', cd=3, st=[S('mark', 3, inn=.15)]), 'Никуда не уйдёт': act('shot', 14, 'mark', 'prey', cd=3, far=1, st=[S('mark', 3, inn=.2)]),
 'Стрела насквозь': act('shot', 6, 'pierce', 'arrowline', x=1, len=6, prc=.5, cd=2), 'Неотвратимая': act('shot', 14, 'pierce', 'arrowline', x=1.2, len=20, prc=1, cd=4, big=1),
 'Две стрелы': act('shot', 5, 'arrow2', 'volley', x=.85, n=2, cd=2), 'Три стрелы': act('shot', 5, 'arrow3', 'volley', x=.7, n=3, cd=2), 'Ливень стрел': act('shot', 5, 'debris', 'arrowrain', x=.9, area=2, cd=3),
 'Стрела навстречу': pas('eye', 'watch', watch=[3, .5, 1]), 'Никто не подойдёт': pas('eye', 'watch', watch=[3, .5, 3], halt=1),
 'Шаг и выстрел': pas('wind', 'skirm', skirm=1), 'Дымная стрела': act('shot', 4, 'gas', 'smoke', area=1, n=2, cd=3), 'Исчезнуть': act(icon='hide', pw='vanish', cd=4, self=[S('hide', 2, hide=1)]), 'Без следа': pas('hide', 'traceless', traceless=1),
 'Едкий дым': act('shot', 4, 'gas', 'smoke', area=1, n=2, cd=3, foul=1, flat=6), 'Туман': act('shot', 5, 'gas', 'smoke', area=3, n=3, cd=5, foul=1, flat=6, big=1),
 'Сокол': pas('wing', 'falcon', falcon=[6, .25]), 'В глаза': pas('wing', 'falcon', falcon=[6, .35], blindhit=1), 'Орёл': act('shot', 6, 'wing', 'eagle', x=1.1, cd=3),
 'Верный волк': pas('howl', 'wolves', wolves=['volk'], hp=.5, atk=.5), 'Два волка': pas('howl', 'wolves', wolves=['belyy_vozhak', 'volkodav'], hp=.5, atk=.5, packup=.1),
 'Зачарованная стрела': [('Огненная стрела', act('shot', 5, 'fire', 'runearrow', x=1.2, look='fire', cd=2, st=[S('fire', 2, burn=1)])), ('Ледяная стрела', act('shot', 5, 'frost', 'runearrow', x=1.2, look='ice', cd=2, st=[S('frost', 1, move=-2)]))],
 'Горящая стрела': act('shot', 5, 'fire', 'runearrow', x=1.2, look='fire', cd=2, spreadfire=1, st=[S('fire', 2, burn=1)]), 'Взрывная стрела': act('shot', 5, 'firerain', 'runearrow', x=.8, look='boom', area=1, cd=2, st=[S('fire', 2, burn=1)]),
 'Звездопад': act('shot', 6, 'firerain', 'starfall', x=.85, n=5, cd=4, st=[S('fire', 2, burn=1)]), 'Огненная птица': act('shot', 14, 'wing', 'firebird', x=.8, len=20, cd=3, st=[S('fire', 2, burn=1)]), 'Туда и обратно': act('shot', 14, 'wing', 'firebird', x=.8, len=20, cd=4, ret=1, hl=10, st=[S('fire', 2, burn=1)]),
 'Лунная стрела': act('shot', 5, 'arrow', 'runearrow', x=1, look='moon', prc=1, cd=2, st=[S('slow', 1, move=-2)]), 'Стрела мороза': act('shot', 4, 'icewall', 'runearrow', x=1, look='ice', cd=3, freeze=1, st=[FREEZE]), 'Лунная стужа': act('shot', 4, 'icewall', 'runearrow', x=.8, look='ice', area=1, cd=4, freeze=1, st=[FREEZE]),
 'Прибитая тень': act('shot', 5, 'trap', 'pinshadow', x=1.1, cd=3, st=[S('trap', 2, move=-99)]), 'Лунная паутина': act('shot', 5, 'net', 'moonweb', area=1, n=2, hl=8, cd=5, st=[S('trap', 1, move=-99)]),
 # ---- Скелет
 'Холодный клинок': pas('frost', 'coldblade', on=1, st=[S('frost', 2, move=-1, ini=-2)]), 'Стылая рана': pas('frost', 'coldblade', on=1, coldup=.15, st=[S('frost', 2, move=-1, ini=-2)]), 'Могильный холод': pas('blizzard', 'gravecold', area=2, tomb=[2, 2, 0]), 'Мерзлота': pas('blizzard', 'gravecold', area=3, tomb=[3, 2, 4]),
 'Удар инея': act('blow', 1, 'icewall', 'blow', x=1, cd=3, pose='crit', freeze=1, st=[FREEZE]), 'Ледяные осколки': act('blow', 1, 'icewall', 'blow', x=1.1, cd=3, pose='crit', freeze=1, burst=.5, st=[FREEZE]),
 'Жажда жизни': pas('drain', 'leech', leech=.15), 'Кровавый щит': pas('drain', 'leech', leech=.2, overheal=30), 'Ненасытность': pas('drain', 'leech', leech=.25, onemore=1),
 'Круговой взмах': act(icon='scythe', pw='whirl', x=.8, area=1, leechup=.25, cd=2, pose='crit', look='red'), 'Последний взмах': act(icon='scythe', pw='whirl', x=.9, area=1, leechup=.25, reaper=.15, cd=3, pose='crit', look='red', big=1),
 'Вставай': act(icon='skull', pw='raise', life=3, cd=3), 'Вечная служба': act(icon='skull', pw='raise', life=0, cd=3, most=2), 'Приказ мёртвым': pas('order', 'command', boneup=.1), 'Воля короля': pas('crown', 'command', boneup=.15, bonerise=.3),
 'Костяное чудище': act(icon='tusks', pw='golem', unit='kostyanoy_golem', hp=1, atk=1, life=0, cd=4, merge=2), 'Костяной дракон': act(icon='wing', pw='golem', unit='sum_drakon', hp=1, atk=1, life=4, cd=6, breath=3),
 'Погоня': act('blow', 1, 'horns', 'charge', len=5, x=1, step=.08, push=0, n=1, cd=2, pose='crit', st=[S('slow', 2, move=-1)]), 'Мёртвая скачка': act('blow', 1, 'horns', 'charge', len=5, x=1, step=.08, push=0, n=2, cd=2, pose='crit', st=[S('slow', 2, move=-1)]), 'Дикая охота': act('blow', 1, 'horns', 'charge', len=6, x=1, step=.08, push=0, n=9, cd=3, pose='crit', leechup=.2, st=[S('slow', 2, move=-1)]),
 'Гон': pas('eye', 'hunt', coldup=.2), 'Печать гибели': pas('fear', 'hunt', coldup=.25, onemore=1),
 'Страх': pas('fear', 'terror', area=1, dread=[1, .1, -1, 0]), 'Дурная слава': pas('fear', 'terror', area=2, dread=[2, .15, -1, 0]), 'Вопль': act(icon='shout', pw='howl', area=2, cd=4, st=[S('fear', 1, stun=1)]), 'Кошмар наяву': act(icon='shout', pw='howl', area=3, cd=5, big=1, st=[S('fear', 1, stun=1, inn=.15)]),
 'Взгляд': act('shot', 4, 'eye', 'stare', cd=3, st=[STUN]), 'Окаменение': act('shot', 4, 'stone', 'stare', cd=5, stone=1, st=[S('stone', 2, stun=1, inn=.3)]),
 'Собраться заново': pas('heart', 'rise', reborn=[2, .3]), 'Не время умирать': pas('heart', 'rise', reborn=[1, .45]), 'Смерть отказалась': pas('heart', 'rise', reborn=[1, .45], twice=.1),
 'Череп со щита': act('shot', 4, 'skull', 'skulls', x=1.1, n=1, cd=2, st=[ROOT]), 'Стая черепов': act('shot', 4, 'skull', 'skulls', x=.7, n=3, cd=3, st=[ROOT]),
}
from heroicons import NAMES      # у каждой способности героя свой значок
def abilities(skills, unit):
    """кнопки облика: skills — его способности из heroes_v8"""
    out = []
    for s in skills:
        q = R.get(s['name'] + '@' + unit) or R[s['name']]
        for n, r in ([(s['name'] + ': ' + n.lower(), r) for n, r in q] if isinstance(q, list) else [(s['name'], q)]):
            r = dict(r); aim, icon = r.pop('aim'), NAMES.get(n, NAMES.get(s['name'], r['icon'])); r.pop('icon'); rr = r.get('r') or r.get('cell') or r.get('area') or 0
            k = dict(aim=aim, r=0 if isinstance(rr, str) else rr, icon=icon, st=[z[:2] for z in r.get('st', [])]); r['of'] = s['name']
            out.append(dict(n=n, k=k, d='', R=r, c=None, csrc='', bsrc='', an=None, far_hit=None, auto=0, p=1))
    return sorted(out, key=lambda a: a['R']['m'] == 'pass')
