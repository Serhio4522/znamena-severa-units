"""Как применяется способность каждого бойца. Берёт это тест персонажа (app.py), пригодится и игре.
u(боец, как, докуда, значок над целью, эффекты под целью [(значок, ходов; 0 — до конца боя)], ...)
как:  self   на себя                                shot   выстрел прямо в цель (n — сколько стрел, line — сколько врагов подряд пробивает)
      blow   особый удар вплотную                   place  эффект появляется у цели (toss — туда летит брошенная вещь)
      touch  подходит вплотную сбоку                 around все враги в радиусе, бьёт с места
      gaze   действует взглядом или голосом на цель  ally   то же, но на своего
foe:  что при этом с врагом: puppet — дёргается на нитках, leave — уходит с поля, push — отлетает, fall — умирает и встаёт Скелетом, raise — погибший свой встаёт"""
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
u('volny_strelok', 'shot', 4, 'arrow2', n=2); u('lesnoy_strelok', 'self', icon='leaf', st=[('leaf', 0)]); u('lesnoy_ataman', 'shot', 4, 'pierce', line=2); u('korol_lesa', 'around', 9, 'leaf', [('leaf', 0)], ally=1)
u('yadovity_strelok', 'shot', 4, 'poison', [('poison', 2)]); u('otravitel', 'shot', 4, 'arrow3', [('poison', 2)], n=3); u('gadyuka', 'shot', 4, 'poison', [('poison', 2)]); u('aspid', 'shot', 4, 'curse', [('curse', 2)])
u('okhotnik', 'shot', 4, 'paw'); u('sledopyt', 'self', icon='eye'); u('eger', 'self', icon='eye'); u('lovchiy', 'shot', 4, 'trap', [('trap', 1)]); u('master_okhoty', 'shot', 4, 'paw')
# Скелет
u('skelet', 'self', icon='skull'); u('skelet_voin', 'self', icon='shield', st=[('shield', 0)]); u('kostyanoy_latnik', 'self', icon='shield', st=[('shield', 0)]); u('kostyanoy_strazh', 'self', icon='shield', st=[('shield', 0)]); u('vechny_strazh', 'self', icon='skull')
u('rytsar_smerti', 'around', 1, 'fear', [('weak', 1), ('fear', 1)]); u('povelitel_uzhasa', 'around', 2, 'fear', [('weak', 1), ('fear', 1)])
u('skelet_luchnik', 'shot', 3, 'poison', [('poison', 2)]); u('kostyanoy_strelok', 'shot', 3, 'arrow2', [('poison', 2)], n=2); u('myortvy_strelok', 'shot', 4, 'pierce', line=2); u('prizrachny_strelok', 'shot', 5, 'pierce', line=9)
u('chumnoy_strelok', 'shot', 3, 'plague', [('plague', 2)], spread=1); u('vestnik_chumy', 'place', 3, 'plague', foe='fall')
u('kostyanaya_gruda', 'self', icon='skull'); u('kostyanoy_golem', 'self', icon='skull'); u('kostyanoy_koloss', 'around', 1, 'quake', foe='push', hit=4); u('kostyanoy_titan', 'around', 2, 'quake', [('slow', 1)], hit=4)
# Дух
u('ogonyok', 'self', icon='ghost'); u('prizrak', 'blow', 1, 'frost', [('frost', 1)]); u('moroznyy_prizrak', 'blow', 1, 'frost', [('frost', 1)]); u('ledyanoy_prizrak', 'around', 1, 'frost', [('frost', 1)]); u('dukh_zimy', 'around', 2, 'frost', [('frost', 1)])
u('plakalshchitsa', 'around', 2, 'shout', [('weak', 2), ('slow', 2)]); u('banshi', 'around', 2, 'shout', [('fear', 1)]); u('vestnitsa_smerti', 'around', 2, 'mark', [('fear', 1)], first=[['mark', 2]])
u('poltergeyst', 'place', 3, 'fist', toss=10, foe='push'); u('buynyy_dukh', 'around', 2, 'wind', foe='push'); u('neupokoennyy', 'touch', 1, 'ghost', [('ghost', 1)]); u('oderzhimyy_dukh', 'touch', 1, 'ghost', [('ghost', 2)])
u('gnevnyy_dukh', 'around', 1, 'wind'); u('dukh_buri', 'around', 2, 'wind')
u('dukh_khranitel', 'touch', 1, 'shield', [('shield', 0)], ally=1); u('predok', 'around', 2, 'shield', [('shield', 0)], ally=1); u('dukh_roda', 'touch', 1, 'heart', ally=1, foe='raise'); u('velikiy_predok', 'touch', 1, 'heart', ally=1, foe='raise')
# Шут: картинки второго разработчика, у них нет отдельного эффекта на цели
J = dict(
    akrobat=('self', 0, 'wind'), kanatokhodets=('touch', 1, 'wind'), karmannik=('touch', 1, 'coin'), master_vor=('touch', 1, 'purse'), korol_vorov=('self', 0, 'coin'), medvezhatnik=('touch', 1, 'shield'), plut=('gaze', 3, 'crown'), shuler=('gaze', 3, 'dice', [('slow', 1)]), korol_shulerov=('gaze', 3, 'crown', [('slow', 1)]),
    chrevoveshchatel=('gaze', 3, 'puppet', [('puppet', 1)]), kukolnik=('gaze', 3, 'puppet', [('puppet', 1)]), nasmeshnik=('gaze', 3, 'taunt', [('taunt', 1)]), peresmeshnik=('gaze', 3, 'taunt'), provokator=('around', 2, 'taunt', [('taunt', 1)]), korolevsky_shut=('gaze', 3, 'crown', [('taunt', 1)]),
    skomorokh=('self', 0, 'taunt'), zadira=('self', 0, 'fist'), zuboskal=('self', 0, 'taunt'), fokusnik=('self', 0, 'ghost'), illyuzionist=('self', 0, 'ghost'), fantom=('self', 0, 'ghost'), master_mirazhey=('self', 0, 'ghost'), naperstochnik=('self', 0, 'ghost'),
    feyerverker=('gaze', 4, 'fire', [('fire', 2)]), ogneglotatel=('gaze', 2, 'fire', [('fire', 2)]), shtorm_klinkov=('around', 3, 'sword'), zhonglyor=('gaze', 3, 'sword'), zhonglyor_klinkov=('gaze', 3, 'sword'))
for k, v in J.items(): u('shut_' + k, *v)

# обычный удар или выстрел, который сам накладывает эффект: имя способности -> эффект
HIT = {'Ядовитая стрела': ('poison', 2), 'Смертельный яд': ('poison', 2), 'Неснимаемый яд': ('curse', 2), 'Чутьё следопыта': ('poison', 2), 'Костяная стрела': ('poison', 2), 'Залп мёртвых': ('poison', 2), 'Ледяное касание': ('frost', 1), 'Стужа': ('frost', 1)}


def hits(skills):
    out = [HIT[k['name']] for k in skills if k['name'] in HIT]; return [list(out[0])] if out else []
