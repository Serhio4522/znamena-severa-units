"""Как применяется способность каждого бойца. Берёт это тест персонажа (app.py), пригодится и игре.
u(боец, как, докуда, значок над целью, эффекты под целью [(значок, ходов; 0 — до конца боя)], ...)
как:  self   на себя                                shot   выстрел прямо в цель (n — сколько стрел, line — сколько врагов подряд пробивает)
      blow   особый удар вплотную                   place  эффект появляется у цели (toss — туда летит брошенная вещь)
      touch  подходит вплотную сбоку                 around все враги в радиусе, бьёт с места
      gaze   действует взглядом или голосом на цель  ally   то же, но на своего
foe:  что при этом с врагом: puppet — дёргается на нитках, leave — уходит с поля, push — отлетает, fall — умирает и встаёт Скелетом, grave — уже павший враг, из него встаёт Скелет, raise — погибший свой встаёт"""
S = {}
def u(id, aim, r=0, icon='coin', st=(), **k): S[id] = dict(aim=aim, r=r, icon=icon, st=[list(x) for x in st], **k)


# Купец
for i in 'kupets torgovets schetovod investor glavny_investor perekupshchik glava_gildii'.split(): u(i, 'self')
for i in ('lyubitel_stavok', 'azartny_igrok'): u(i, 'self', icon='dice')
for i in ('vezunchik', 'schastlivchik'): u(i, 'self', icon='clover')
u('bogach', 'self', icon='shield', st=[('shield', 0)])
u('podkupshchik', 'place', 3, 'purse', toss=30, foe='leave'); u('tayny_sovetnik', 'place', 3, 'puppet', [('puppet', 0)], foe='puppet')
for i in ('tolstosum', 'denezhny_meshok'): u(i, 'blow', 1, 'coin')
u('zolotoy_baron', 'blow', 1, 'fist')
# Лучник
u('arbaletchik', 'shot', 4, 'pierce'); u('tyazhely_arbaletchik', 'self', icon='shield', st=[('shield', 0)]); u('snayper', 'shot', 6, 'mark')
u('osadnyy_strelok', 'shot', 4, 'fist', foe='push'); u('ballistariy', 'shot', 5, 'pierce', line=2); u('master_ballisty', 'shot', 6, 'pierce', line=9, foe='push')
u('volny_strelok', 'shot', 4, 'arrow2', n=2); u('lesnoy_strelok', 'self', icon='leaf', st=[('leaf', 0)]); u('lesnoy_ataman', 'shot', 4, 'pierce', line=2); u('korol_lesa', 'around', 9, 'leaf', [('leaf', 0)], ally=1)
u('yadovity_strelok', 'shot', 4, 'poison', [('poison', 2)]); u('otravitel', 'shot', 4, 'arrow3', [('poison', 2)], n=3); u('gadyuka', 'shot', 4, 'poison', [('poison', 2)]); u('aspid', 'shot', 4, 'curse', [('curse', 2)])
u('okhotnik', 'shot', 4, 'paw'); u('sledopyt', 'self', icon='eye'); u('eger', 'self', icon='eye'); u('lovchiy', 'shot', 4, 'trap', [('trap', 1)]); u('master_okhoty', 'shot', 4, 'paw')
# Скелет
u('skelet', 'self', icon='skull'); u('skelet_voin', 'self', icon='shield', st=[('shield', 0)]); u('kostyanoy_latnik', 'self', icon='shield', st=[('shield', 0)]); u('kostyanoy_strazh', 'self', icon='bonewall', st=[('shield', 0)]); u('vechny_strazh', 'self', icon='skull')
u('rytsar_smerti', 'around', 1, 'fear', [('weak', 1), ('fear', 1)]); u('povelitel_uzhasa', 'around', 2, 'fear', [('weak', 1), ('fear', 1)])
u('skelet_luchnik', 'shot', 3, 'poison', [('poison', 2)]); u('kostyanoy_strelok', 'shot', 3, 'arrow2', [('poison', 2)], n=2); u('myortvy_strelok', 'shot', 4, 'pierce', line=2); u('prizrachny_strelok', 'shot', 5, 'pierce', line=9)
u('chumnoy_strelok', 'shot', 3, 'plague', [('plague', 2)], spread=1); u('vestnik_chumy', 'place', 3, 'plague', foe='fall')
u('kostyanaya_gruda', 'self', icon='skull'); u('kostyanoy_golem', 'self', icon='skull'); u('kostyanoy_koloss', 'around', 1, 'quake', foe='push', hit=4); u('kostyanoy_titan', 'around', 2, 'quake', [('slow', 1)], hit=4)
# Дух
u('ogonyok', 'self', icon='ghost'); u('prizrak', 'blow', 1, 'frost', [('frost', 1)]); u('moroznyy_prizrak', 'blow', 1, 'frost', [('frost', 1)]); u('ledyanoy_prizrak', 'around', 1, 'blizzard', [('frost', 1)]); u('dukh_zimy', 'around', 2, 'blizzard', [('frost', 1)])
u('plakalshchitsa', 'around', 2, 'shout', [('weak', 2), ('slow', 2)]); u('banshi', 'around', 2, 'shout', [('fear', 1)]); u('vestnitsa_smerti', 'around', 2, 'mark', [('fear', 1)], first=[['mark', 2]])
u('poltergeyst', 'place', 3, 'fist', toss=10, foe='push'); u('buynyy_dukh', 'around', 2, 'wind', foe='push'); u('neupokoennyy', 'touch', 1, 'ghost', [('ghost', 1)]); u('oderzhimyy_dukh', 'touch', 1, 'ghost', [('ghost', 2)])
u('gnevnyy_dukh', 'around', 1, 'debris'); u('dukh_buri', 'around', 2, 'tornado')
u('dukh_khranitel', 'touch', 1, 'shield', [('shield', 0)], ally=1); u('predok', 'around', 2, 'shield', [('shield', 0)], ally=1); u('dukh_roda', 'touch', 1, 'heart', ally=1, foe='raise'); u('velikiy_predok', 'touch', 1, 'heart', ally=1, foe='raise')
# Великан. arc: сколько клеток дугой перед бойцом задевает удар; warn — клетки сперва краснеют; area — задевает и соседей цели; tip — первый на пути падает; fan — три камня тремя дорожками
u('zhelezny_velikan', 'blow', 1, 'club', arc=3, warn=1); u('zhelezny_krushitel', 'blow', 1, 'club', arc=3); u('kostolom', 'blow', 1, 'crack', [('crack', 2)], arc=3); u('zemlekrushitel', 'blow', 1, 'quake', arc=5)
u('zhelezny_titan', 'blow', 1, 'stun', [('stun', 1)]); u('stalnoy_titan', 'blow', 1, 'stun', [('stun', 1)], foe='push'); u('nesokrushimy', 'self', icon='shield', st=[('shield', 0)])
u('ogromny_velikan', 'around', 1, 'belly', hit=4); u('shipasty_gromila', 'self', icon='spikes', st=[('spikes', 0)]); u('gruda_myshts', 'around', 1, 'belly', [('slow', 2)], hit=4); u('goliaf', 'self', icon='spikes', st=[('spikes', 0)])
u('zadira', 'around', 2, 'taunt', [('taunt', 1)]); u('buyan', 'around', 2, 'belly', [('taunt', 1)], hit=4); u('vozhak_velikanov', 'around', 2, 'belly', [('taunt', 1)], hit=4)
u('bouler', 'shot', 4, 'rolling', line=9); u('kamnekat', 'shot', 5, 'knock', line=9, tip=1); u('lavina', 'shot', 5, 'rockfall', fan=5)
u('metatel_valunov', 'shot', 3, 'stone', toss=44, area=1); u('skalolom', 'shot', 3, 'rocks', toss=44, area=1); u('syn_gor', 'shot', 5, 'peak', toss=52, area=1, first=[['stun', 1]])
# Колдун. burn — сколько ходов горят клетки; wall — три льдины в ряд перед врагом; drain — жизнь врага перетекает к бойцу; summon — кто встаёт рядом
u('charodey', 'shot', 3, 'fire', [('fire', 1)]); u('ogneduv', 'shot', 3, 'fire', [('fire', 2)], area=1, burn=2); u('piromant', 'around', 2, 'firering', [('fire', 1)], burn=1); u('povelitel_plameni', 'place', 5, 'firerain', [('fire', 2)], area=2, burn=2)
u('stuzhnik', 'shot', 3, 'frost', [('frost', 2)]); u('vladyka_stuzhi', 'place', 3, 'icewall', wall=2)
u('vedun', 'place', 3, 'weak', [('weak', 2)]); u('chernoknizhnik', 'shot', 3, 'drain', drain=1); u('proklinatel', 'place', 3, 'curse', [('curse', 3)]); u('cherny_koldun', 'self', icon='soul', st=[('soul', 0)])
u('shaman', 'self', icon='ghost', summon=[[1, 0, 'ogonyok']]); u('zaklinatel_dukhov', 'self', icon='ghost', summon=[[1, 0, 'ogonyok'], [-1, 0, 'ogonyok']])
for i in ('grobokopatel', 'nekromant', 'povelitel_mertvykh'): u(i, 'place', 3, 'army' if i == 'povelitel_mertvykh' else 'skull', foe='grave')
u('lich', 'self', icon='skull')
# Шут. each — эффект рисуется у каждого задетого врага; fromxy — откуда летит снаряд, если у бойца нет стрел; breath — огонь или лёд прокатывается по всем задетым клеткам
u('s_shut_nasmeshnik', 'gaze', 3, 'taunt', [('taunt', 1)]); u('s_shut_skomorokh', 'self', icon='grimace'); u('s_shut_provokator', 'around', 2, 'crowd', [('taunt', 1)], each=1); u('s_shut_korolevsky_shut', 'gaze', 3, 'crown', [('taunt', 1)])
u('s_shut_zadira', 'self', icon='fist'); u('s_shut_zuboskal', 'self', icon='grin'); u('s_shut_peresmeshnik', 'gaze', 3, 'mimic'); u('s_shut_chrevoveshchatel', 'gaze', 3, 'order'); u('s_shut_kukolnik', 'gaze', 3, 'puppet', [('puppet', 1)], foe='puppet')
u('s_shut_fokusnik', 'gaze', 3, 'swap', ally=1); u('s_shut_illyuzionist', 'self', icon='ghost'); u('s_shut_fantom', 'self', icon='ghost'); u('s_shut_master_mirazhey', 'self', icon='ghost'); u('s_shut_naperstochnik', 'self', icon='cup')
u('s_shut_zhonglyor', 'shot', 3, 'dagger'); u('s_shut_zhonglyor_klinkov', 'shot', 3, 'knives', n=3); u('s_shut_shtorm_klinkov', 'around', 3, 'knives', each=1); u('s_shut_ogneglotatel', 'shot', 2, 'fire', [('fire', 2)], fromxy=[24, -34], breath='fire'); u('s_shut_feyerverker', 'shot', 4, 'rocket', [('fire', 1), ('down', 1)], area=1)
u('s_shut_karmannik', 'blow', 1, 'coin'); u('s_shut_plut', 'touch', 1, 'crown'); u('s_shut_shuler', 'gaze', 3, 'dice', [('slow', 1)]); u('s_shut_korol_shulerov', 'gaze', 3, 'ace', [('slow', 1)])
u('s_shut_akrobat', 'self', icon='wind'); u('s_shut_kanatokhodets', 'touch', 1, 'wind'); u('s_shut_medvezhatnik', 'touch', 1, 'key'); u('s_shut_master_vor', 'touch', 1, 'purse'); u('s_shut_korol_vorov', 'self', icon='key')
# Звери. dash — рывок по прямой не дальше стольких клеток
u('lovchiy_volk', 'blow', 1, 'bite', [('slow', 1)]); u('volkodav', 'blow', 1, 'bite', [('trap', 1)]); u('lyutyy_volk', 'blow', 1, 'drain'); u('vozhak', 'self', icon='paw'); u('belyy_vozhak', 'self', icon='howl', st=[('howl', 2)])
u('boevoy_kaban', 'blow', 1, 'tusks', dash=3, foe='push'); u('zhelezny_klyk', 'blow', 1, 'crack', dash=3, foe='push')
u('boevoy_medved', 'around', 1, 'shout', [('fear', 1)], each=1); u('medved_strazh', 'self', icon='shield', st=[('shield', 0)]); u('medved_shatun', 'self', icon='rage', st=[('rage', 0)]); u('boevoy_los', 'blow', 1, 'horns', foe='push')
u('molodoy_drakon', 'self', icon='wing'); u('ognennyy_drakon', 'shot', 3, 'fire', [('fire', 2)], fromxy=[34, -40], breath='fire'); u('ledyanoy_drakon', 'shot', 4, 'frost', [('frost', 1)], line=9, fromxy=[34, -40], breath='ice'); u('yadovitaya_gidra', 'around', 1, 'heads', [('poison', 2)], each=1, most=3)
# Убийца. gas — сколько ходов на клетках стоит ядовитое облако
u('ub_ten', 'self', icon='hide', st=[('hide', 0)]); u('ub_nindzya', 'self', icon='hide', st=[('hide', 0)]); u('ub_nochnoy', 'blow', 1, 'dagger'); u('ub_prizrak', 'self', icon='hide', st=[('hide', 0)]); u('ub_lovets', 'self', icon='eye'); u('ub_oko', 'gaze', 9, 'eye')
u('ub_uskolzayushchiy', 'self', icon='wind'); u('ub_neulovimyy', 'self', icon='wind'); u('ub_otravitel', 'blow', 1, 'poison', [('poison', 2)]); u('ub_naemnyy', 'blow', 1, 'drain'); u('ub_assasin', 'gaze', 3, 'mark', [('mark', 1)]); u('ub_master_gildii', 'gaze', 3, 'scythe', [('mark', 1)])
u('ub_alkhimik', 'shot', 3, 'gas', [('poison', 2)], area=1, gas=2, toss=20); u('ub_master_yadov', 'self', icon='cure', st=[('cure', 0)])
u('ub_duelyant', 'touch', 1, 'parry'); u('ub_fekhtovalshchik', 'blow', 1, 'lunge'); u('ub_master_klinka', 'blow', 1, 'lunge'); u('ub_tantsuyushchiy', 'around', 1, 'parry', each=1)
# Ловец. trap — какая ловушка ложится на клетку (картинки из trapper/traps.py), net — на сколько клеток в ряд
u('lov_zverolov', 'shot', 2, 'snare', [('slow', 1)], toss=20, trap='silok'); u('lov_kapkanshchik', 'shot', 2, 'trap', [('trap', 1)], toss=20, trap='kapkan'); u('lov_brakoner', 'shot', 2, 'traps', [('trap', 1)], toss=20, trap='rossyp')
u('lov_setochnik', 'shot', 2, 'net', [('trap', 1), ('slow', 2)], toss=20, trap='set', net=3); u('lov_zhelezny', 'shot', 2, 'trap', [('trap', 1), ('slow', 2)], toss=20, trap='zhelezny'); u('lov_titanov', 'shot', 2, 'jawbig', [('trap', 1), ('crack', 0)], toss=20, trap='titan')

# drift — добыча летит от врага к вору, где бы враг ни стоял
for k, n in (('karmannik', 'coin'), ('master_vor', 'purse'), ('medvezhatnik', 'key')): u('s_shut_' + k, 'blow', 1, n, drift=int(k != 'medvezhatnik'))
u('s_shut_plut', 'gaze', 3, 'crown'); u('s_shut_kanatokhodets', 'blow', 1, 'wind'); S['s_shut_shtorm_klinkov'].pop('each'); S['s_shut_ogneglotatel'].pop('fromxy'); S['s_shut_feyerverker']['toss'] = 18

# Умения, которые боец сохранил от прошлых ступеней и применяет отдельной кнопкой: боец='от кого умение'. Движение рисует сам боец: branch.py берёт у предка только позу умения и эффект.
# Остальные старые способности (Торг, Нежить, Бесплотный, Охота, Удача и такие же) работают сами, движения у них нет
SECOND = dict(
    zolotoy_baron='denezhny_meshok', aspid='otravitel', gadyuka='otravitel', korol_lesa='lesnoy_ataman', lesnoy_ataman='lesnoy_strelok', lesnoy_strelok='volny_strelok', master_okhoty='lovchiy', otravitel='yadovity_strelok',
    snayper='tyazhely_arbaletchik', osadnyy_strelok='arbaletchik', ballistariy='osadnyy_strelok', master_ballisty='ballistariy', tyazhely_arbaletchik='arbaletchik', yadovity_strelok='volny_strelok', chumnoy_strelok='kostyanoy_strelok', kostyanoy_koloss='kostyanoy_golem', kostyanoy_strazh='kostyanoy_latnik',
    kostyanoy_titan='kostyanoy_golem', myortvy_strelok='kostyanoy_strelok', povelitel_uzhasa='kostyanoy_latnik', prizrachny_strelok='kostyanoy_strelok', rytsar_smerti='kostyanoy_latnik', vechny_strazh='kostyanoy_strazh',
    vestnik_chumy='kostyanoy_strelok', banshi='prizrak', dukh_buri='buynyy_dukh', dukh_roda='predok', dukh_zimy='moroznyy_prizrak', gnevnyy_dukh='buynyy_dukh', ledyanoy_prizrak='moroznyy_prizrak', neupokoennyy='buynyy_dukh',
    oderzhimyy_dukh='buynyy_dukh', plakalshchitsa='prizrak', velikiy_predok='predok', vestnitsa_smerti='prizrak', goliaf='gruda_myshts', gruda_myshts='shipasty_gromila', kamnekat='bouler', kostolom='zhelezny_krushitel',
    lavina='kamnekat', nesokrushimy='zhelezny_velikan stalnoy_titan', shipasty_gromila='ogromny_velikan', skalolom='metatel_valunov', stalnoy_titan='zhelezny_velikan', syn_gor='skalolom', zadira='ogromny_velikan',
    zemlekrushitel='kostolom', zhelezny_titan='zhelezny_velikan', chernoknizhnik='vedun', cherny_koldun='proklinatel', lich='povelitel_mertvykh', piromant='ogneduv', povelitel_plameni='piromant', proklinatel='chernoknizhnik',
    shaman='vedun', vladyka_stuzhi='stuzhnik', zaklinatel_dukhov='vedun',
    s_shut_skomorokh='s_shut_nasmeshnik', s_shut_korolevsky_shut='s_shut_provokator', s_shut_zadira='s_shut_nasmeshnik', s_shut_zuboskal='s_shut_nasmeshnik', s_shut_peresmeshnik='s_shut_nasmeshnik', s_shut_chrevoveshchatel='s_shut_nasmeshnik s_shut_peresmeshnik',
    s_shut_kukolnik='s_shut_nasmeshnik s_shut_peresmeshnik', s_shut_illyuzionist='s_shut_fokusnik', s_shut_fantom='s_shut_fokusnik', s_shut_master_mirazhey='s_shut_fokusnik', s_shut_naperstochnik='s_shut_illyuzionist', s_shut_zhonglyor='s_shut_fokusnik',
    s_shut_zhonglyor_klinkov='s_shut_fokusnik', s_shut_shtorm_klinkov='s_shut_fokusnik', s_shut_ogneglotatel='s_shut_fokusnik', s_shut_feyerverker='s_shut_fokusnik', s_shut_shuler='s_shut_plut', s_shut_korol_shulerov='s_shut_plut', s_shut_korol_vorov='s_shut_master_vor',
    medved_strazh='boevoy_medved', medved_shatun='boevoy_medved', ub_prizrak='ub_nochnoy', ub_naemnyy='ub_otravitel', ub_assasin='ub_naemnyy ub_otravitel', ub_master_gildii='ub_naemnyy ub_otravitel', ub_master_yadov='ub_alkhimik',
    ub_tantsuyushchiy='ub_master_klinka', lov_setochnik='lov_brakoner')


# обычный удар или выстрел, который сам накладывает эффект: имя способности -> эффект
HIT = {'Ядовитая стрела': ('poison', 2), 'Смертельный яд': ('poison', 2), 'Неснимаемый яд': ('curse', 2), 'Чутьё следопыта': ('poison', 2), 'Костяная стрела': ('poison', 2), 'Залп мёртвых': ('poison', 2), 'Ледяное касание': ('frost', 1), 'Стужа': ('frost', 1), 'Ледяная стрела': ('frost', 1)}


def hits(skills):
    out = [HIT[k['name']] for k in skills if k['name'] in HIT]; return [list(out[0])] if out else []
