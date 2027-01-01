"""Способности веток Крестьянин, Ополченец, Церковь, Пастух цифрами, по их описаниям в generator/units_v7.py.
Ключ — имя способности. m: hit каждый удар, pass сама, act по нажатию. Остальное как в art/battle.js и art/skills.py."""
def S(i, n, **v): return [i, n, v]
def A(m, aim='self', r=0, icon='sword', **k): return dict(m=m, aim=aim, r=r, icon=icon, **k)
O = {
 # Крестьянин
 'Злость': A('pass', icon='rage', anger=[.25, .08, .24]), 'Ярость': A('pass', icon='rage', anger=[.25, .12, .36]),
 'Удар за ударом': A('pass', icon='wind', killstep=1), 'Кровавая резня': A('pass', icon='wind', killstep=2),
 'Удар по кругу': A('act', 'around', 1, 'wind', x=1, strike=1, cd=1), 'Вихрь топора': A('act', 'around', 1, 'tornado', x=1, strike=1, toss=1, cd=1, self=[S('shield', 1, inn=-.2)]),
 'Метательный топор': A('act', 'shot', 3, 'pierce', x=1.5, strike=1, breach=1, cd=1), 'Подсечка': A('hit', 'blow', 1, 'slow', st=[S('slow', 1, move=-1)]),
 'Пинок': A('act', 'blow', 1, 'knock', x=1, strike=1, push=1, wall=.4, cd=1), 'Богатырский толчок': A('act', 'blow', 1, 'fist', x=1, strike=1, push=2, wall=.4, cd=1),
 'Подточить': A('act', 'touch', 1, 'sword', ally=1, st=[S('up', 2, out=.15)]), 'Ремонт брони': A('act', 'touch', 1, 'shield', ally=1, each=1, st=[S('shield', 0, **{'def': 3})]),
 'Закалка': A('act', 'touch', 1, 'pierce', ally=1, cd=1, st=[S('up', 2, pierce=.5)]), 'Латы': A('act', 'touch', 1, 'shield', ally=1, each=1, st=[S('shield', 0, **{'def': 5}), S('block', 0, block=1)]),
 'Прицел': A('pass', icon='mark', scope=[2, 1]), 'Катапульта': A('act', icon='stone', once=1, summon=[[1, 0, 'katapulta']]),
 'Оглушение': A('hit', 'blow', 1, 'stun', stun=[.35, .2]), 'Пролом': A('hit', 'blow', 1, 'crack', breach=1, stun=[.25, .15]), 'Круговой пролом': A('act', 'around', 1, 'quake', x=1, strike=1, breach=1, cd=1),
 # стог сена: только стоя рядом с ним. Движения folk/hay.py, вид hero/powers_hay.js и scripts/hay.gd в игре
 'Сеном в глаза': A('act', 'shot', 3, 'hay', pw='hay', pose='hay', x=.5, st=[S('down', 1, blind=.25)]),
 # Ополченец
 'Длинное копьё': A('pass', icon='pierce', cav=1.5), 'Крюк алебарды': A('hit', 'blow', 1, 'trap', cav=1.8, unhorse=1), 'Рубящий замах': A('hit', 'blow', 1, 'club', behind=.7),
 'Командир': A('pass', icon='crown', aura=dict(r=2, out=.1, ini=1)), 'Упор пики': A('pass', icon='pierce', brace=.6), 'Стена пик': A('pass', icon='pierce', brace=.7, zone=2),
 'Прикрытие': A('pass', icon='shield', body=[1, 0, 1]), 'Телохранитель': A('pass', icon='shield', body=[1, .4, 99]), 'Клятва': A('pass', icon='shield', body=[1, .5, 99], oath=.3), 'Несгибаемый': A('pass', icon='shield', solid=1),
 'Кандалы': A('act', 'blow', 1, 'trap', x=1, strike=1, cd=1, st=[S('trap', 2, move=-2)]), 'Казнь': A('hit', 'blow', 1, 'scythe', execute=.25), 'Показательная казнь': A('hit', 'blow', 1, 'scythe', execute=.3, terror=1),
 'Щит перед собой': A('pass', icon='shield', front=.4), 'Плечом к плечу': A('pass', icon='shield', phalanx=3), 'Щиты для всех': A('act', 'around', 2, 'shield', ally=1, cd=3, cover=1, st=[S('block', 0, block=1)], self=[S('shield', 1, inn=-.5)]),
 'Таран': A('act', 'blow', 1, 'horns', dash=3, x=1.1, strike=1, cd=1), 'Знамя': A('pass', icon='crown', aura={'r': 2, 'def': 1}, brave=2), 'Знамя князя': A('pass', icon='crown', aura={'r': 3, 'def': 1, 'out': .1}, brave=3),
 # Церковь
 'Рука помощи': A('act', 'touch', 1, 'heart', ally=1, heal=.15, cd=2), 'Рука света': A('act', 'touch', 1, 'heart', ally=1, heal=.25, clean=1, cd=2), 'Священный удар': A('hit', 'blow', 1, 'heart', holy=.15), 'Аура веры': A('pass', icon='heart', aura=dict(r=2, mag=.2)),
 'Свет': A('hit', 'blow', 1, 'heart', x=1.2, holy=.25, bane=['skeleton', 'spirit'], baneX=1.5), 'Против нечисти': A('pass', icon='sword', bane=['skeleton', 'spirit'], baneX=1.25), 'Знамя ордена': A('pass', icon='crown', aura=dict(r=2, mag=.2, out=.1)),
 'Серебро': A('pass', icon='sword', bane=['skeleton', 'spirit', 'sorcerer'], baneX=1.25), 'Немота': A('act', 'gaze', 3, 'curse', cd=2, mage=1, st=[S('mute', 2, mute=1)]), 'Печать молчания': A('act', 'gaze', 3, 'curse', cd=2, mage=1, area=2, st=[S('mute', 2, mute=1)]),
 'Перевязка': A('act', 'touch', 1, 'heart', ally=1, heal=.2, clean=1), 'Исцеление': A('act', 'gaze', 3, 'heart', ally=1, heal=.25, clean=1), 'Молитва': A('act', 'around', 2, 'heart', ally=1, me=1, cd=2, st=[S('heart', 2, regen=.08)]),
 'Чудо исцеления': A('act', 'gaze', 3, 'heart', ally=1, heal=.3, clean=1, miracle=1), 'Травяной сбор': A('pass', icon='leaf', feast=.1),
 'Колокол': A('act', 'around', 2, 'shout', ally=1, me=1, cd=1, st=[S('up', 1, ini=1)]), 'Набат': A('act', 'around', 20, 'shout', ally=1, me=1, cd=1, st=[S('up', 1, ini=1)], dread2=2), 'Благовест': A('act', 'around', 20, 'cure', ally=1, me=1, once=1, cleanse=1),
 'Псалом': A('pass', icon='heart', aura=dict(r=2, mag=.1, regen=.05)), 'Хорал': A('pass', icon='heart', aura=dict(r=3, mag=.15, regen=.08)),
 # Пастух
 'Приручение': A('act', 'gaze', 3, 'paw', tame=['small', .5], pets=['volk']), 'Свора': A('act', 'gaze', 3, 'paw', tame=['small', .5], herd=.1, pets=['volk', 'kaban']), 'Вожак стаи': A('act', 'gaze', 3, 'paw', tame=['small', .5], herd=.2, pets=['materyy_volk', 'materyy_volk']), 'Дрессировка': A('act', 'gaze', 3, 'paw', tame=['big', .4], pets=['medved']), 'Повелитель чудовищ': A('act', 'gaze', 3, 'paw', tame=['monster', .3], pets=['molodoy_drakon']),
 'Стрельба на скаку': A('pass', icon='wind', skirm=1), 'Налёт': A('pass', icon='wind', skirm=1), 'Аркан': A('act', 'gaze', 2, 'mark', pull=1, x=1, strike=1), 'Длинный аркан': A('act', 'gaze', 3, 'mark', pull=1, x=1.1, strike=1), 'Враг на верёвке': A('act', 'gaze', 3, 'mark', pull=1, x=1, strike=1, more=1, tow=1, cd=1),
 'Разгон': A('pass', icon='wind', charge=[.08, .4]), 'Удар с разгона': A('hit', 'blow', 1, 'horns', ram=3), 'Топот': A('act', 'shot', 4, 'quake', x=.9, strike=1, line=9, trample=1, cd=1),
 'Навесной бросок': A('hit', 'shot', 4, 'stone', pierce=.3), 'Тяжёлый камень': A('hit', 'shot', 4, 'knock', x=1.1, shove=1, stun=[.2, .2]), 'Валун': A('hit', 'shot', 4, 'rolling', x=1.4, shove=2, breach=1),
 'Град камней': A('act', 'shot', 4, 'rocks', x=1, area=1, cd=1), 'Каменный ливень': A('act', 'shot', 5, 'rockfall', x=.8, area=2, cd=1, st=[S('slow', 1, move=-1)]), 'Рикошет': A('hit', 'shot', 5, 'stone', rico=[.6]), 'Двойной рикошет': A('hit', 'shot', 5, 'stone', rico=[.7, .5], stun=[.15, .15]),
 'Огненный горшок': A('act', 'shot', 4, 'fire', x=.8, area=1, burn=2, cd=1, st=[S('fire', 2, burn=1)]), 'Бумеранг': A('hit', 'shot', 3, 'wind', loop=.6, catch=.2), 'Крюк': A('hit', 'shot', 4, 'trap', hook=1), 'Крюк с рывком': A('act', 'shot', 4, 'trap', x=1, strike=1, hook=1, pull=1, cd=1),
 'Сорвать щит': A('act', 'shot', 4, 'shield', x=1.1, strike=1, strip=2, cd=1), 'Вихрь': A('act', 'around', 2, 'tornado', x=.8, strike=1), 'Вихрь лезвий': A('act', 'around', 2, 'tornado', x=1.1, strike=1, push=1, cd=1), 'Огненная кромка': A('act', 'around', 2, 'firering', x=.8, strike=1, st=[S('fire', 2, burn=1)]),
 'Ястреб': A('act', 'shot', 4, 'wing', x=.8, area=1, push=1, cd=1), 'Стая ястребов': A('act', 'shot', 4, 'wing', x=.8, area=2, push=1, cd=1, st=[S('down', 1, blind=.2)]), 'Боевой бумеранг': A('act', 'shot', 6, 'pierce', x=1.4, strike=1, line=9, cd=1, st=[S('stun', 1, skip=.2)]),
}
# Что боец умеет с предметами поля. Потомкам не достаётся и в generator/units_v7.py не записано
EXTRA = {'kr_krestyanin': [dict(name='Сеном в глаза', src='kr_krestyanin', status='new', text='Стоя у стога сена, подцепляет охапку вилами и кидает во врага: дальность 3, 50% урона, 1 ход враг на 25% чаще промахивается. Одного стога хватает на 3 броска.')]}
# Вторая способность того же бойца на страницах 8–18: у его id уже занята строка в RULES и skills.S, поэтому берётся по имени (export.py, app.py). Своей картинки у неё нет: летит обычный снаряд бойца
X = {
 'Ледяная стрела': A('hit', 'shot', 3, 'frost', st=[S('frost', 1, move=-1)]),
 # Великан-шаман. Оберег — рунный камешек над головой (значок ward), бубен — удар сильнее. pw: вид и порядок в hero/powers_vale.js и scripts/hero.gd
 'Каменный оберег': A('act', 'gaze', 3, 'ward', ally=1, cd=2, st=[S('ward', 2, **{'def': 4})]), 'Общий оберег': A('act', 'around', 1, 'ward', ally=1, me=1, cd=3, st=[S('ward', 2, **{'def': 5})]), 'Оберег племени': A('act', 'around', 2, 'ward', ally=1, me=1, cd=3, st=[S('ward', 2, **{'def': 4})]),
 'Горные травы': A('act', 'gaze', 2, 'herbs', ally=1, heal=.25, cd=2), 'Крепкий отвар': A('act', 'gaze', 2, 'herbs', ally=1, heal=.3, clean=1, cd=2), 'Котёл на всех': A('act', 'around', 2, 'cauldron', ally=1, me=1, heal=.22, clean=1, cd=3),
 'Боевой бубен': A('act', 'gaze', 3, 'drum', ally=1, cd=2, st=[S('drum', 0, next=.3)]), 'Гром барабанов': A('act', 'around', 2, 'drum', ally=1, me=1, cd=3, st=[S('drum', 2, out=.15)]), 'Поступь великанов': A('act', 'around', 2, 'drum', ally=1, me=1, cd=3, st=[S('drum', 2, out=.2, move=1)]),
 'Ещё раз!': A('act', 'gaze', 2, 'encore', ally=1, pw='encore', cd=4),
 'Порыв ветра': A('act', 'blow', 1, 'wind', pw='gust', flat=28, push=2, cd=3),
 'Снежная буря': A('act', 'shot', 4, 'blizzard', area=1, pw='snow', n=2, flat=30, cd=4), 'Великая вьюга': A('act', 'shot', 4, 'blizzard', area=2, pw='snow', n=2, flat=35, cd=5), 'Вечная зима': A('act', 'shot', 4, 'blizzard', area=2, pw='snow', n=2, flat=25, ice=1, cd=5),
 # Мамонт. charge — тот же разбег, что у конных героев, но урон в очках и нужна хотя бы клетка дороги (run)
 'Разбег': A('act', 'blow', 1, 'tuskrush', pw='charge', run=1, len=3, x=1, step=0, flat=48, push=2, n=1, cd=3), 'Сквозь строй': A('act', 'blow', 1, 'tuskrush', pw='charge', run=1, len=3, x=1, step=0, flat=52, push=0, aside=1, n=9, cd=3),
 'Неудержимый': A('act', 'blow', 1, 'tuskrush', pw='charge', run=1, len=5, x=1, step=0, flat=62, push=0, aside=1, n=9, trip=6, cd=3), 'Ломает всё': A('pass', icon='crack', breaker=.5),
 'Поддеть бивнями': A('act', 'blow', 1, 'tuskflip', pw='flip', back=1, flat=50, cd=3, st=[S('stun', 1, stun=1)]), 'Бросить в толпу': A('act', 'blow', 1, 'tuskflip', pw='flip', back=2, flat=60, crowd=30, cd=3, st=[S('stun', 1, stun=1)]),
 # Великан: то, чему бойцы учатся сверх главной способности (она в RULES из battle.js)
 'Тяжёлая рука': A('hit', icon='stun', stun=[.15, .05]), 'Стальной кулак': A('hit', icon='stun', stun=[.35, .15], shove=1), 'Сбить с ног': A('hit', 'shot', 5, 'knock', line=9, fall=.2, all=1, tip=.3),
 # Боссы долины: правила в scripts/bosses.gd игры, здесь только значки. pose — строка движения в листе, по ней страница теста показывает способность
 'Каменная шкура': A('pass', icon='stone'), 'Удар ключом': A('pass', icon='key', pose='slam'), 'Обвал': A('pass', icon='rockfall', pose='call'), 'Расколотый камень': A('pass', icon='crack', pose='wake'),
 'Рывок цепи': A('pass', icon='h_chain', pose='yank'), 'Удар колонной': A('pass', icon='h_pillar', pose='slam'), 'Цепь богов': A('pass', icon='h_lock', pose='wake'), 'Хлёст цепей': A('pass', icon='h_whirl', pose='lash'),
 # Слуги богов: двигают бойцов и видны по-своему — scripts/gods.gd игры и hero/powers_gods.js страницы, остальное обычным путём. pose — своё движение в листе
 'Не пройдёшь': A('pass', icon='down', halt=[1, .5]), 'Никто не пройдёт': A('pass', icon='down', halt=[2, .5]), 'Кровь из золота': A('pass', icon='crack', goldblood=[.5, 6, 25]), 'Последний суд': A('hit', icon='h_scales', execute=.2, spare=1),
 'Громовое копьё': A('act', 'shot', 3, 'h_boltdown', pw='hurl', pose='hurl', flat=75, cd=3), 'Гром небес': A('act', 'shot', 4, 'h_boltdown', pw='skyfall', pose='sky', flat=90, crowd=40, cd=3), 'Сквозной приговор': A('act', 'shot', 4, 'h_boltdown', pw='hurl', pose='hurl', flat=70, through=4, cd=3),
 'Переплести нити': A('act', 'gaze', 3, 'swap', pw='weave', pose='weave', cd=3), 'Спутать нити': A('act', 'gaze', 3, 'swap', pw='weave', pose='weave', cd=3, st=[S('down', 1, out=-.4, move=-2)]),
 'Предвидение': A('act', 'gaze', 3, 'h_lantern', ally=1, pose='omen', cd=3, st=[S('block', 2, block=1)]), 'Двойное предвидение': A('act', 'gaze', 3, 'h_lantern', ally=1, pose='omen', cd=3, st=[S('block', 2, block=1, pair=1)]),
 'Назначенный час': A('act', 'gaze', 4, 'mark', pw='knell', pose='knell', bell=85, crowd=40, cd=4, st=[S('mark', 3, bell=85, crowd=40)]), 'Обрезать нить': A('act', 'gaze', 3, 'scythe', pw='snip', pose='snip', flat=60, reap=.33, cd=3),
 'Бросок с неба': A('act', 'shot', 4, 'h_eagle', pw='pounce', pose='soar', flat=80, cd=3), 'Уронить с высоты': A('act', 'shot', 4, 'h_eagle', pw='snatch', pose='soar', flat=85, crowd=40, cd=3),
 'Взмах крыльев': A('act', 'around', 1, 'wind', pw='squall', pose='gust', flat=30, push=2, cd=3), 'Буря крыльев': A('act', 'around', 2, 'wind', pw='squall', pose='gust', flat=45, push=2, cd=3),
 'Укрыть всех': A('act', 'around', 1, 'shield', ally=1, pose='cover', cd=3, st=[S('shield', 2, inn=-.33)]), 'Слепящие перья': A('pass', icon='h_flash', dazzle=.2),
 'Раскалённый молот': A('act', 'blow', 1, 'h_maul', pw='smash', pose='smash', flat=75, cd=3, st=[S('fire', 2, burn=1)]), 'Расплавленная земля': A('act', 'blow', 1, 'h_maul', pw='melt', pose='melt', flat=70, cd=3),
 'Закалить': A('act', 'gaze', 2, 'sword', ally=1, pose='temper', cd=2, st=[S('up', 2, out=.25)]), 'Молния в клинке': A('act', 'gaze', 3, 'sword', ally=1, pose='temper', cd=3, st=[S('up', 2, out=.25, zap=35)]), 'Золотые латы': A('act', 'gaze', 2, 'h_plate', ally=1, pose='gild', cd=3, st=[S('shield', 2, soak=1, soakhp=70)]),
 'Каменный взгляд': A('act', 'gaze', 3, 'h_petrify', pw='glare', pose='glare', cd=3, st=[S('stone', 1, stun=1, inn=-.5, keep=1)]), 'Взгляд на всех': A('act', 'around', 2, 'h_petrify', pw='glare', pose='glare', cd=5, st=[S('stone', 1, stun=1, inn=-.5, keep=1)]),
 'Змеиный яд': A('hit', icon='poison', st=[S('poison', 2, flat=12)]), 'Змеиная кровь': A('hit', icon='poison', st=[S('poison', 3, flat=18)]), 'Клубок змей': A('act', 'shot', 4, 'h_nags', area=1, pw='nags', pose='nags', flat=40, cd=3, st=[S('poison', 2, flat=18)]), 'Каменная стрела': A('act', 'shot', 6, 'pierce', flat=80, shatter=120, cd=3),
 'Живая стена': A('pass', icon='bonewall', cover=1), 'Толстая шкура': A('pass', icon='shield', iron=.2), 'Широкая спина': A('pass', icon='bonewall', cover=3),
}

# Чем бьёт каждый боец: blunt дробит (кости и лёд), stab колет, blade рубит, arrow стреляет, magic колдует. Раньше тип угадывался по имени звука оружия, теперь звук можно менять свободно
KIND = {i: k for k, l in dict(
 blunt='shchit_bogov kuznets_bogov kuyushchiy_molnii bronnik_chertoga razduvshiy_gorn mamont mamont_taran sokrushitel_sten pogibel_voysk kosmaty_mamont bronenosny_mamont khodyachaya_krepost krivoy_biven groza_ushchelya zhelezny_biven kupets torgovets schetovod investor glavny_investor lyubitel_stavok azartny_igrok vezunchik schastlivchik glava_gildii bogach tolstosum denezhny_meshok zolotoy_baron skelet vechny_strazh kostyanaya_gruda '
  'kostyanoy_golem kostyanoy_koloss kostyanoy_titan velikan zhelezny_velikan zhelezny_krushitel kostolom zemlekrushitel zhelezny_titan stalnoy_titan nesokrushimy ogromny_velikan shipasty_gromila gruda_myshts zadira buyan '
  'vozhak_velikanov velikan_metatel bouler kamnekat lavina metatel_valunov skalolom syn_gor oborvanets s_shut_ulichny_shut s_shut_nasmeshnik s_shut_skomorokh s_shut_korolevsky_shut s_shut_zadira s_shut_zuboskal s_shut_peresmeshnik '
  's_shut_chrevoveshchatel s_shut_kukolnik s_shut_fokusnik s_shut_illyuzionist s_shut_master_mirazhey s_shut_naperstochnik s_shut_shuler s_shut_korol_shulerov s_shut_akrobat s_shut_kanatokhodets s_shut_medvezhatnik kaban sekach boevoy_kaban '
  'zhelezny_klyk los staryy_los boevoy_los ub_alkhimik ub_master_yadov kr_oborvanets kr_vyshibala kr_kuznets kr_master_oruzheynik kr_podmastere kr_molotoboets kr_shchitolom kr_stenolom '
  'kr_bronnik ce_poslushnik ce_khramovnik ce_zashchitnik_very ce_magistr_ordena ce_lekar ce_zvonar ce_nabatchik ce_master_kolokolov ce_pevchiy ce_regent_khora '
  'pa_prashchnik lov_brakoner pa_pastukh lov_kapkanshchik lov_zhelezny lov_zverolov pa_psar pa_povelitel_stai pa_ukrotitel pa_dressirovshchik pa_khozyain_chudovishch pa_arkanshchik pa_konnyy_zagonshchik '
  'pa_master_arkana pa_shestovik pa_kamnemyot pa_kamneboy pa_gradoboy pa_master_grada pa_metkiy_prashchnik pa_master_prashchi pa_podzhigatel pa_metatel_bumeranga pa_kryuchnik pa_master_kryuka '
  'pa_sryvatel pa_vikhrevik pa_master_vikhrya pa_ognekrut pa_pugach pa_yastrebnik pa_boevoy_metatel',
 blade='sudya_pavshikh grifon khishchnik_nebes krylaty_shchit zolotoy_grifon ub_nayomnik ub_prizrak rytsar_smerti ce_rytsar_ordena ce_paladin ce_svyatoy_voitel ce_okhotnik_na_vedm pa_likhach pa_sabelnik pa_burya_stepi pa_kochevnik perekupshchik skelet_voin kostyanoy_latnik povelitel_uzhasa volk materyy_volk staryy_volk lovchiy_volk volkodav lyutyy_volk vozhak belyy_vozhak medved buryy_velikan boevoy_medved medved_strazh medved_shatun molodoy_drakon '
  'vzroslyy_drakon ognennyy_drakon ledyanoy_drakon gidra staraya_gidra yadovitaya_gidra ub_nindzya ub_oko ub_otravitel ub_master_klinka kr_viking kr_berserk kr_yunyy_viking kr_dvuruchnik kr_khuskarl kr_drovosek kr_metatel_toporov '
  'kr_rubaka kr_bogatyr kr_oruzheynik op_opolchenets op_berdyshnik op_sotnik op_strazhnik op_gvardeets op_griden op_knyazhiy_griden op_tyuremshchik op_palach op_verkhovnyy_palach op_shchitnik op_latnik op_bastion op_taranshchik '
  'op_znamenosets op_knyazhiy_znamenosets',
 stab='nebesny_strazh desnitsa_groma kr_krestyanin podkupshchik tayny_sovetnik kostyanoy_strazh goliaf s_shut_provokator s_shut_fantom s_shut_zhonglyor s_shut_zhonglyor_klinkov s_shut_shtorm_klinkov s_shut_karmannik s_shut_plut s_shut_master_vor s_shut_korol_vorov ub_ten ub_nochnoy '
  'ub_lovets ub_uskolzayushchiy ub_neulovimyy ub_naemnyy ub_assasin ub_master_gildii ub_duelyant ub_fekhtovalshchik ub_tantsuyushchiy kr_mekhanik kr_inzhener op_kopeyshchik op_alebardist op_pikinyor op_master_pik lov_setochnik '
  'lov_titanov pa_konnyy_luchnik pa_nalyotchik',
 arrow='gorgona tsaritsa_gorgon mat_zmey kamennaya_luchnitsa luchnik arbaletchik tyazhely_arbaletchik snayper osadnyy_strelok ballistariy master_ballisty volny_strelok lesnoy_strelok lesnoy_ataman korol_lesa yadovity_strelok otravitel gadyuka aspid okhotnik sledopyt eger lovchiy master_okhoty skelet_luchnik kostyanoy_strelok '
  'myortvy_strelok prizrachny_strelok chumnoy_strelok vestnik_chumy',
 magic='providitsa starshaya_pryakha golos_roka pererezayushchaya velikan_shaman govoryashchiy_s_kamnyami kamenny_shaman khranitel_gor kostoprav lekar_plemeni otets_plemeni bubenshchik barabanshchik_voyny budyashchiy_yarost golos_voyny zovushchiy_veter snezhny_shaman vladyka_meteli zimniy_starets ogonyok prizrak moroznyy_prizrak ledyanoy_prizrak dukh_zimy plakalshchitsa banshi vestnitsa_smerti poltergeyst buynyy_dukh neupokoennyy oderzhimyy_dukh gnevnyy_dukh dukh_buri dukh_khranitel predok dukh_roda velikiy_predok '
  'uchenik_kolduna charodey ogneduv piromant povelitel_plameni stuzhnik vladyka_stuzhi vedun chernoknizhnik proklinatel cherny_koldun shaman zaklinatel_dukhov grobokopatel nekromant povelitel_mertvykh lich s_shut_ogneglotatel '
  's_shut_feyerverker ce_inkvizitor ce_velikiy_inkvizitor ce_tselitel ce_svyashchennik ce_svyatitel ce_travnik',
).items() for i in l.split()}
