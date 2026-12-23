"""Кто как звучит. Запись звука: 'имя*громкость@скорость', несколько вместе через '+'.
Имена: свои из sound/new (synth.py) и старые из sound/game62 (взяты из игры 6.2.0). Время в кадрах движения, туда приходится самый громкий момент.
python -B sound/sounds.py  ->  sound/sounds.json, это же берёт смотрелка (app.py)"""
import json, re
from pathlib import Path
HERE = Path(__file__).resolve().parent; GAME = HERE / 'game62'

# ---------------------------------------------------------------- оружие: взмах, попадание
W = dict(
    wood=('melee_swing*.8@1.1', 'wood_hit'), staff=('melee_swing*.8@.95', 'wood_hit@.88+blunt_hit*.4'),
    steel=('melee_swing', 'sword_clash'), heavy=('melee_swing@.78', 'sword_clash@.84+armor_hit*.7'), dagger=('miss_whoosh@1.25', 'light_steel'),
    scythe=('melee_swing@.7+miss_whoosh*.5@.8', 'sword_clash*.8@1.12+claw_hit*.8@.8'), rust=('melee_swing*.9@.95', 'sword_clash*.7@.82+chain*.35'),
    bone=('melee_swing*.8@1.05', 'bone_hit'), boneaxe=('melee_swing@.85', 'bone_heavy@1.15+light_steel*.35@.8'), bonefist=('miss_whoosh@.85', 'bone_heavy'), bonefist_big=('miss_whoosh@.68', 'bone_heavy@.82+blunt_hit*.6@.8'),
    bonespear=('miss_whoosh@1.05', 'bone_hit@.85+light_steel*.45'), tomb=('melee_swing@.7', 'stone_hit+bone_heavy*.5@.8+shine*.12'),
    gold=('melee_swing*.9', 'gold_hit'), goldhammer=('melee_swing@.75', 'gold_heavy'), goldfist=('miss_whoosh@.8', 'gold_hit@.92'), goldfist_big=('miss_whoosh@.65', 'gold_heavy@.88+blunt_hit*.5'),
    purse=('melee_swing*.7+chain*.35', 'coin_bag'), sack=('melee_swing@.68', 'blunt_hit@.8+coin_bag@.85+gold_hit*.4'), scales=('chain*.7+melee_swing*.6', 'scales*.7+light_steel*.7'),
    quill=('miss_whoosh*.8@1.4', 'quill_hit'), hook=('miss_whoosh', 'light_steel@.85+wood_hit*.5'), horseshoe=('melee_swing*.9', 'horseshoe'), dice=('chain*.6+melee_swing*.6', 'blunt_hit*.6+dice'), dicemorg=('chain+melee_swing*.6@.9', 'bone_heavy+dice*.5@.85'),
    snake=('melee_swing*.8+snake_strike*.4@1.2', 'wood_hit*.7@.9+dark_magic*.4@1.5'),
    ghost=('glide*.8@1.4', 'ghost_touch'), frost=('glide*.8@1.4', 'ghost_touch*.8@1.15+ice_hit*.4@1.3'), claw=('miss_whoosh@1.1', 'claw_hit+ghost_touch*.4'), soul=('glide@1.2', 'claw_hit*.8@.85+dark_magic*.5@1.4'),
    icespike=('miss_whoosh@1.2', 'ice_pierce'), icesword=('melee_swing@.95', 'ice_hit+sword_clash*.4@1.15'), icestaff=('melee_swing@.8+ice_blizzard*.25@1.4', 'ice_hit@.85+wood_hit*.4@.8'),
    pan=('melee_swing*.9@.95', 'pan_hit'), ball=('chain+melee_swing*.6@.85', 'stone_hit@1.1+chain*.7'), beam=('melee_swing@.7+fire_hit*.2@1.3', 'wood_hit@.7+fire_hit*.8'),
    bolt=('zap*.4@1.4+miss_whoosh', 'zap+lightning_strike*.75@1.15'), drum=('miss_whoosh*.5@1.2', 'drum'), drumbig=('miss_whoosh*.6', 'drum@.84'), totem=('melee_swing@.75', 'wood_hit@.72+blunt_hit*.6+shine*.12'),
    pot=('miss_whoosh', 'pot_break'), fist=('miss_whoosh@1.1', 'flesh_hit'), kick=('miss_whoosh@.95', 'flesh_hit@.9+blunt_hit*.5'), knives=('miss_whoosh@1.3', 'light_steel@1.1'), manyknives=('miss_whoosh@1.3', 'light_steel@1.1+sword_clash*.4@1.25'),
    cards=('cards*.8@1.3', 'quill_hit@1.1'), fire=('fireball_cast*.7@1.3', 'fire_hit'), rocket=('fireball_cast*.6@1.5', 'fireworks*.8@1.6'), wand=('sense*.4@1.6', 'poof+shine*.25@1.3'), pin=('miss_whoosh', 'wood_hit@1.25'), bells=('melee_swing*.7+chain*.4@1.3', 'gold_hit*.8@1.3'), clown=('miss_whoosh@1.1', 'boing'), puppet=('string', 'wood_hit@1.3+bone_hit*.4'), chest=('melee_swing@.75', 'wood_hit@.7+coin_bag*.6'), purse2=('miss_whoosh', 'coin_bag@1.15'), mirror=('glide*.6@1.5', 'ice_pierce*.5@.8+ghost_touch*.6'), pool=('melee_swing@.9', 'wood_hit@.95'), cups=('miss_whoosh@1.2', 'wood_hit@1.4'))

# ---------------------------------------------------------------- стрелы: натяжение, выстрел, попадание
SH = dict(
    bow=('bow_draw', 'bow_release', 'arrow_impact'), bigbow=('bow_draw@.85', 'bow_release@.85+arrow_flight*.5@.9', 'arrow_impact@.88+blunt_hit*.35'),
    harpoon=('bow_draw@.85', 'bow_release@.85', 'arrow_impact@.85+light_steel*.6@.8'), tusk=('bow_draw@.8', 'bow_release@.8+arrow_flight*.5@.8', 'arrow_impact@.8+bone_hit*.5@.8'), leaf=('bow_draw', 'bow_release@.92+light_arrow*.25', 'arrow_impact+leaves*.5'),
    xbow=('', 'xbow_shot', 'bolt_hit'), xbow_heavy=('', 'xbow_shot@.86', 'bolt_hit@.86+armor_hit*.35'), xbow_long=('', 'xbow_shot*1.05@.94+xbow_far*.3', 'bolt_hit@.94'),
    poison=('bow_draw', 'poison_arrow', 'poison_hit'), poison_big=('bow_draw@.9', 'poison_arrow@.88', 'poison_hit@.88'), viper=('bow_draw', 'poison_arrow*.9@.94', 'poison_hit@.94'), curse=('bow_draw@.85', 'poison_arrow@.8+dark_magic*.25@1.6', 'poison_hit@.8+dark_magic*.4@1.5'),
    bonebow=('bow_draw*.8+bone_hit*.25', 'bone_arrow', 'arrow_impact+bone_hit*.4'), bonepoison=('bow_draw*.8+bone_hit*.25', 'bone_arrow+poison_arrow*.4', 'arrow_impact*.7+poison_hit*.6'), plague=('bow_draw+bone_hit*.25', 'poison_arrow@.85+bone_arrow*.4', 'poison_hit@.85'), deadbow=('bow_draw@.9', 'bone_arrow@.9+arrow_flight*.4', 'arrow_impact@.9+ghost_touch*.4'),
    light=('sense*.35@1.4', 'light_arrow', 'light_hit'), throw=('', 'miss_whoosh', 'pot_break'))

# ---------------------------------------------------------------- бойцы: оружие, умение [(кадр, звук)], тело (human, armor, big, bone, bonebig, ghost)
U = {}
def u(id, w, skill=(), body='human'): U[id] = dict(w=w, skill=list(skill), body=body)
# Купец
u('kupets', 'wood', [(1.5, 'coin_single'), (4, 'coin_single@1.12')])
u('torgovets', 'scales', [(1, 'scales'), (4.5, 'coin_single')])
u('schetovod', 'quill', [(1, 'paper'), (3.6, 'dome*.7')])
u('investor', 'staff', [(1, 'grow'), (4, 'coin_bag*.7'), (6, 'coin_single*.8')], 'human')
u('glavny_investor', 'gold', [(1, 'scales*.7'), (3, 'shine'), (4, 'coin_bag'), (6, 'coin_bag*.6@1.2')])
u('lyubitel_stavok', 'dice', [(1, 'miss_whoosh'), (4.6, 'dice'), (6.4, 'coin_single')])
u('azartny_igrok', 'dicemorg', [(1, 'cards'), (3.4, 'cards@1.15'), (5, 'wheel*.6@1.3'), (7, 'shine*.6')])
u('vezunchik', 'horseshoe', [(1, 'coin_flip'), (5, 'shine*.7')])
u('perekupshchik', 'hook', [(1, 'potions'), (5, 'potions*.6@1.15'), (6, 'coin_single')])
u('schastlivchik', 'goldhammer', [(.6, 'wheel'), (4, 'shine'), (6, 'coin_bag*.6')])
u('glava_gildii', 'heavy', [(1, 'chest_open*.8'), (3.4, 'shine'), (5, 'coin_bag*.5')], 'armor')
u('bogach', 'purse', [(1, 'coin_bag'), (3.6, 'dome'), (5, 'coin_single*.7')], 'big')
u('podkupshchik', 'dagger', [(1.2, 'coin_bag@1.15'), (4, 'miss_whoosh'), (7, 'coin_bag+coin_rain*.8@1.1'), (8.4, 'laugh*.35@.75')])
u('tayny_sovetnik', 'snake', [(.6, 'dark_magic'), (3, 'puppet'), (6, 'puppet*.8@.88'), (7.4, 'laugh*.35@.55')])
u('tolstosum', 'goldfist', [(1, 'coin_rain*.35@1.3'), (4.4, 'miss_whoosh@.7'), (5.1, 'gold_heavy@1.1+blunt_hit*.5'), (5.5, 'coin_rain*.6@1.15')], 'big')
u('denezhny_meshok', 'sack', [(.8, 'coin_rain*.5@1.15'), (4.3, 'melee_swing@.6'), (5.1, 'gong*.8@.8+gold_heavy@.7'), (5.4, 'coin_rain*1.2')], 'big')
u('zolotoy_baron', 'goldfist_big', [(.8, 'shine*.8'), (4.3, 'miss_whoosh@.55'), (5.1, 'gong+gold_heavy*.8@.8'), (5.9, 'coin_rain*.7@.95')], 'big')
# Лучник. Звук умения-выстрела лежит ниже, в SS; здесь умения без выстрела
u('luchnik', 'bow'); u('arbaletchik', 'xbow', (), 'armor')
u('tyazhely_arbaletchik', 'xbow_heavy', [(1, 'chain*.5'), (2.6, 'shield_plant'), (5, 'arrow_impact*.7+shield_block*.8'), (6.2, 'arrow_impact*.6@1.1+shield_block*.6@1.1')], 'armor')
u('snayper', 'xbow_long', (), 'armor')
u('volny_strelok', 'bow', ())
u('lesnoy_strelok', 'leaf', [(1, 'leaves'), (3, 'leaves*.8@.85'), (6, 'sense*.5@1.3')])
u('lesnoy_ataman', 'bigbow', ())
u('korol_lesa', 'leaf', [(1, 'trees'), (3.4, 'trees*.8@.85+shine*.4'), (5, 'dome*.7')])
u('yadovity_strelok', 'poison'); u('otravitel', 'poison_big', ())
u('gadyuka', 'viper', ())
u('aspid', 'curse', ())
u('okhotnik', 'bow', ())
u('sledopyt', 'bow', [(1, 'owl*.7'), (2.6, 'sense'), (6, 'trap*.35@1.3')])
u('eger', 'bigbow', [(.8, 'owl*.9'), (2.6, 'sense@.85'), (4.6, 'trap*.5'), (5.8, 'trap*.4@1.15')])
u('lovchiy', 'harpoon', ())
u('master_okhoty', 'tusk', (), 'big')
# Скелет
u('skelet', 'bone', [(2.4, 'arrow_impact*.6'), (2.8, 'bone_hit*.8'), (5, 'arrow_impact*.6@1.1+bone_hit*.7@1.15')], 'bone')
u('skelet_voin', 'rust', [(2.6, 'shield_block@.85+chain*.3'), (5, 'shield_block*.8')], 'bone')
u('kostyanoy_latnik', 'boneaxe', [(2.6, 'bone_heavy+shield_block*.6@.8'), (5, 'bone_hit*.7@.8')], 'bone')
u('kostyanoy_strazh', 'bonespear', [(.8, 'bones_rise@1.3'), (3.2, 'shield_plant'), (4.6, 'arrow_impact*.6+bone_hit*.5'), (5.8, 'arrow_impact*.5@1.1+bone_hit*.4')], 'bonebig')
u('vechny_strazh', 'tomb', [(1.6, 'bones_fall'), (5, 'light_arrow*.6@.6'), (5.6, 'bones_rise@1.5'), (7.6, 'dome*.8')], 'bonebig')
u('rytsar_smerti', 'heavy', [(1.6, 'dark_magic'), (3, 'ghost_undead*.9'), (5.4, 'laugh*.35@.55')], 'bone')
u('povelitel_uzhasa', 'scythe', [(1, 'fireball_cast*.4@.8'), (2, 'dark_magic@.85'), (3, 'ghost_undead@.85'), (4.6, 'laugh*.4@.48')], 'bone')
u('skelet_luchnik', 'bonepoison', (), 'bone'); u('kostyanoy_strelok', 'bonebow', (), 'bone')
u('myortvy_strelok', 'deadbow', (), 'bone'); u('prizrachny_strelok', 'light', (), 'bone')
u('chumnoy_strelok', 'plague', (), 'bone')
u('vestnik_chumy', 'plague', [(1, 'bell_dark'), (2.4, 'flies*.7'), (4.2, 'bell_dark*.8@.94'), (5, 'bones_rise@1.2'), (6, 'poison*.4')], 'bone')
u('kostyanaya_gruda', 'bonefist', [(.8, 'bones_rise@1.35'), (5.2, 'bone_heavy*.8')], 'bone'); u('kostyanoy_golem', 'bonefist', [(.8, 'bones_rise@1.15'), (5.2, 'bone_heavy')], 'bonebig')
u('kostyanoy_koloss', 'bonefist_big', [(1.4, 'miss_whoosh@.6'), (4, 'bone_heavy@.75+quake*.8@1.15')], 'bonebig'); u('kostyanoy_titan', 'bonefist_big', [(1.2, 'roar_hydra*.4@.7'), (4, 'quake+explosion_big*.6'), (4.7, 'stone_hit'), (5.6, 'stone_hit*.7@.85')], 'bonebig')
# Дух
G = 'ghost'
u('ogonyok', 'ghost', [(1.2, 'fireball_cast*.5@1.5'), (3.4, 'ghost_shot*.7@1.4'), (6, 'shine*.5@1.2')], G); u('prizrak', 'frost', [(.8, 'ghost_boo*.8@1.15'), (4.4, 'miss_whoosh*.8@.9'), (5.1, 'frost_crack')], G)
u('moroznyy_prizrak', 'icespike', [(.6, 'ice_blizzard*.8@1.15'), (4.4, 'miss_whoosh'), (5.1, 'frost_crack@.84+ice_pierce*.6')], G); u('ledyanoy_prizrak', 'icesword', [(1, 'ice_pierce*.7@.7'), (3.6, 'ice_hit*.8@.8'), (5, 'glide*.8@1.5+ice_pierce*.4@1.2')], G)
u('dukh_zimy', 'icestaff', [(.8, 'ice_blizzard'), (2.6, 'whirlwind*.7@.9'), (4.5, 'ice_hit*.5@1.2')], G); u('plakalshchitsa', 'ghost', [(1, 'sob')], G)
u('banshi', 'claw', [(1.8, 'scream')], G); u('vestnitsa_smerti', 'scythe', [(1.4, 'dark_magic*.8'), (2.2, 'bell_dark*.8@.8'), (5, 'ghost_undead*.6@.8')], G)
u('poltergeyst', 'throw', [(1, 'laugh*.35@1.35'), (3, 'dishes*.35@1.2'), (5, 'miss_whoosh@.9'), (8, 'blunt_hit@.8+dishes*.8')], G); u('buynyy_dukh', 'pan', [(1.2, 'dishes'), (4, 'pan_hit*.7@1.1'), (5.6, 'pot_break*.6')], G)
u('neupokoennyy', 'ball', [(1.4, 'glide'), (2.8, 'chain'), (3.4, 'ghost_boo'), (5, 'dark_magic*.5@1.2')], G); u('oderzhimyy_dukh', 'soul', [(1.4, 'glide'), (2.4, 'ghost_boo*.8@.8'), (3.4, 'dark_magic'), (5, 'string*.6@.7')], G)
u('gnevnyy_dukh', 'beam', [(1, 'fireball_cast*.7@.9'), (2, 'debris'), (5, 'stone_hit*.6')], G); u('dukh_buri', 'bolt', [(.8, 'whirlwind'), (3, 'lightning_strike'), (5.2, 'zap'), (6.2, 'lightning_strike*.5@1.15')], G)
u('dukh_khranitel', 'drum', [(1.4, 'drum'), (3.2, 'dome')], G); u('predok', 'staff', [(1, 'drum*.5@.8'), (2.6, 'dome@.85'), (4, 'shine*.35')], G)
u('dukh_roda', 'drumbig', [(1, 'drum@.84'), (2.6, 'drum*.8@.9'), (4.2, 'drum@.84'), (4.6, 'heal*.8')], G); u('velikiy_predok', 'totem', [(1, 'howl*.9'), (2.4, 'drum*.7@.7'), (4, 'shine*.6+dome*.6@.85')], G)
# Шут второго разработчика: анимации его, звуки мои
J = dict(akrobat=('kick', [(2, 'miss_whoosh'), (6, 'step_grass*1.6@.8')]), chrevoveshchatel=('puppet', [(1.5, 'laugh*.6@1.4'), (4, 'squeak*.7')]), fantom=('mirror', [(1, 'ghost_boo@1.3'), (3.4, 'sense@.7'), (5, 'ghost_touch*.8@.8+dome*.4')]), feyerverker=('rocket', [(4, 'fireworks'), (6, 'fireworks*.6@1.25')]), fokusnik=('wand', [(1, 'sense@.9'), (3.4, 'fireworks*.6@1.4+poof@.7'), (5.4, 'shine')]), illyuzionist=('mirror', [(1, 'sense@1.2'), (3.6, 'dome@1.2'), (5, 'poof*.5')]),
    kanatokhodets=('pool', [(1.6, 'miss_whoosh'), (3.6, 'miss_whoosh@.9'), (6.4, 'step_grass*1.6@.8')]), karmannik=('dagger', [(2, 'miss_whoosh@1.2'), (4, 'coin_bag@1.15')]), korol_shulerov=('cards', [(1, 'wheel*.8@1.2'), (4, 'gong*.8@1.5+cards'), (5.8, 'laugh*.6@.8')]), korol_vorov=('dagger', [(2, 'coin_bag'), (4, 'coin_bag@1.1'), (5.4, 'light_steel*.6')]), korolevsky_shut=('bells', [(2.6, 'laugh*.5'), (4.4, 'ice_hit*.6@.9')]), kukolnik=('puppet', [(2, 'string'), (4, 'string@.85'), (4.6, 'wood_hit*.5@1.3')]),
    master_mirazhey=('mirror', [(1.6, 'sense@.8'), (4, 'dome*.7')]), master_vor=('dagger', [(2, 'miss_whoosh@1.2'), (3.6, 'coin_bag'), (5.4, 'light_steel*.5@1.3')]), medvezhatnik=('chest', [(2, 'trap*.6@1.3'), (4, 'chest_open*.8')]), naperstochnik=('cups', [(1.4, 'wood_hit*.7@1.5'), (2.4, 'wood_hit*.7@1.6'), (3.4, 'wood_hit*.7@1.45'), (4.6, 'shine*.5')]), nasmeshnik=('kick', [(1.6, 'boing*.7'), (3, 'laugh')]), ogneglotatel=('fire', [(3.2, 'fireball_cast'), (4.2, 'fire_hit')]),
    peresmeshnik=('fist', [(2, 'laugh*.7@1.15'), (4.4, 'squeak*.7')]), plut=('dagger', [(2.4, 'miss_whoosh@1.2'), (4, 'shine*.6')]), provokator=('dagger', [(2, 'laugh*.8@.85'), (4.4, 'light_steel*.6')]), shtorm_klinkov=('manyknives', [(2, 'miss_whoosh@1.2'), (3, 'light_steel'), (4, 'sword_clash*.7@1.2'), (5, 'light_steel@1.15')]), shuler=('cards', [(1, 'dice'), (3, 'cards@.75'), (5, 'laugh*.4@1.1')]), skomorokh=('pin', [(1.6, 'boing*.8'), (3.4, 'laugh*.8@1.15')]), ulichny_shut=('cups', [(2, 'pop'), (3.6, 'pop@1.12'), (5.2, 'pop@.92')]),
    zadira=('clown', [(2, 'squeak'), (4, 'dome*.6')]), zhonglyor=('pin', [(3, 'miss_whoosh@1.3'), (4.6, 'light_steel')]), zhonglyor_klinkov=('knives', [(2.6, 'miss_whoosh@1.3'), (4, 'light_steel'), (4.6, 'light_steel*.8@1.1'), (5.2, 'light_steel*.7@1.2')]), zuboskal=('clown', [(2, 'laugh'), (4.6, 'boing*.7')]))
for k, (w, s) in J.items(): u('shut_' + k, w, s)

# ---------------------------------------------------------------- умения-выстрелы: своё натяжение, выстрел и попадание, чтобы не спутать с обычной стрелой
SS = dict(
    arbaletchik=('crank', 'xbow_shot@.72+blunt_hit*.4', 'pierce'), snayper=('crank*.6@1.3+sense*.6@1.2', 'snipe', 'pierce@1.2+light_hit*.5'),
    volny_strelok=('bow_draw@1.25', 'twin_shot', 'arrow_impact+arrow_impact*.7@1.2'), lesnoy_ataman=('hunt_horn*.7@.8', 'bow_release@.65+arrow_flight@.7', 'pierce*.8@.9+coin_bag*.7'),
    yadovity_strelok=('potions', 'poison_arrow@.75+snake_lunge*.3@.7', 'venom_splash@1.15'), otravitel=('potions@.85', 'triple_shot', 'venom_splash+venom_splash*.6@1.3'),
    gadyuka=('rattle', 'snake_lunge', 'snake_bite+venom_splash*.7@.9'), aspid=('dark_magic', 'curse_shot', 'curse_hit'),
    okhotnik=('hunt_horn', 'bow_release@.8+arrow_flight*.6', 'arrow_impact@.75+roar_wolf*.45@1.1'), lovchiy=('chain@.9+bow_draw*.5@.8', 'bow_release@.6+chain*.8@1.2', 'nail+chain*.6'),
    master_okhoty=('roar_bear', 'bow_release@.6+arrow_flight*.7@.75', 'claws+roar_bear*.55@1.18'),
    skelet_luchnik=('bones_rise*.7@1.5', 'bone_arrow@.75+bone_heavy*.5', 'bones_fall@1.3+venom_splash*.6@1.2'), kostyanoy_strelok=('teeth', 'twin_shot@.85+bone_hit*.6', 'bone_heavy*.8@1.2+arrow_impact*.6@1.2'),
    myortvy_strelok=('ghost_undead*.8@.9', 'ghost_shot*.8@.7', 'pierce@.8+bones_fall*.6@1.2'), prizrachny_strelok=('ghost_boo*.7@1.2', 'ghost_shot@1.15', 'light_hit@.7+ghost_death*.5@1.2'),
    chumnoy_strelok=('flies', 'poison_arrow@.68+flies*.4', 'venom_splash@.85+flies*.6@.9'))

BODY = dict(      # шаг, получил урон, гибель [(кадр, звук)], разворот
    human=('step_grass', 'flesh_hit', [(1, 'flesh_hit*.6'), (4.6, 'death_fall')], 'step_grass*.8@1.1'), armor=('step_grass+chain*.12', 'armor_hit', [(1, 'armor_hit*.6'), (4.6, 'death_fall+armor_hit*.6@.85')], 'step_grass*.8+chain*.12'),
    big=('step_heavy*.45@1.1', 'flesh_hit@.85+blunt_hit*.4', [(1, 'flesh_hit*.6@.85'), (4.6, 'death_fall@.85+step_heavy*.7')], 'step_heavy*.35@1.2'), bone=('step_bone*.45', 'bone_hit@.9', [(1, 'bone_hit*.7'), (2.6, 'bones_fall')], 'step_bone*.4'),
    bonebig=('step_heavy*.5', 'bone_heavy', [(1, 'bone_heavy*.7'), (2.6, 'bones_fall@.85')], 'step_heavy*.4@1.1'), ghost=('glide*.4', 'ghost_hurt', [(1, 'ghost_death')], 'glide*.45@1.5'))
STRAW = 'straw*.4'                                              # соломенная мишень; в игре вместо неё звук того, в кого попали
PEAK = dict(melee_swing=130, miss_whoosh=90, lightning_strike=120, death_fall=180, buff=380, summon=750, glide=250, light_arrow=30)      # где в файле самый громкий момент, мс
VOL = dict(step_grass=.45, bow_draw=.55, arrow_flight=.5, melee_swing=.7, miss_whoosh=.6, bow_release=.8, arrow_impact=.8, sword_clash=.85, armor_hit=.85, blunt_hit=.85, flesh_hit=.85, shield_block=.8, roar_wolf=.9, coin_single=.85, chest_open=.9, death_fall=.8, ghost_undead=.8, heal=.8, poison=.75, fireball_cast=.85, ice_blizzard=.85, lightning_strike=.95)      # громкости из 6.2.0


def names(o):
    if isinstance(o, str): return {re.split(r'[*@]', p)[0] for p in o.split('+') if p}
    return set().union(*map(names, o.values() if isinstance(o, dict) else o)) if isinstance(o, (dict, list, tuple)) else set()


def files():
    """имя -> файлы с вариантами. Проверяет, что все звуки на месте"""
    out = {}; used = names([W, SH, SS, BODY, STRAW] + [x['skill'] for x in U.values()])
    for n in sorted(used):
        if n == 'pop': n0 = 'wood_hit'; f = sorted((HERE / 'new').glob(n0 + '_*.wav'))[:1]
        else: f = [p for p in sorted((HERE / 'new').glob(n + '_*.wav')) + sorted(GAME.glob(n + '_*.ogg')) + sorted(GAME.glob(n + '.ogg')) + sorted((HERE / 'new').glob(n + '.wav')) if re.fullmatch(re.escape(n) + r'(_\d+)?', p.stem)]
        assert f, 'нет звука ' + n
        out[n] = f
    return out


def table():
    for i, x in U.items(): assert x['w'] in W or x['w'] in SH, i
    assert not set(SS) - set(U)
    return dict(weapon=W, shot=SH, skillshot=SS, body=BODY, units=U, straw=STRAW, peak=PEAK, vol=VOL)


if __name__ == '__main__':
    F = files(); t = table(); t['files'] = {n: ['new/' + p.name if p.suffix == '.wav' else 'game62/' + p.name for p in f] for n, f in F.items()}
    (HERE / 'sounds.json').write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding='utf8')
    own = {p for f in F.values() for p in f if p.suffix == '.wav'}; free = [p.name for p in (HERE / 'new').glob('*.wav') if p not in own]
    print('бойцов', len(U), 'звуков', len(F), 'файлов', sum(map(len, F.values())), 'не используются:', free)
