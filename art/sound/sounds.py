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
    cards=('cards*.8@1.3', 'quill_hit@1.1'), fire=('fireball_cast*.7@1.3', 'fire_hit'), rocket=('fireball_cast*.6@1.5', 'fireworks*.8@1.6'), wand=('sense*.4@1.6', 'poof+shine*.25@1.3'), pin=('miss_whoosh', 'wood_hit@1.25'), bells=('melee_swing*.7+chain*.4@1.3', 'gold_hit*.8@1.3'), clown=('miss_whoosh@1.1', 'boing'), puppet=('string', 'wood_hit@1.3+bone_hit*.4'), chest=('melee_swing@.75', 'wood_hit@.7+coin_bag*.6'), purse2=('miss_whoosh', 'coin_bag@1.15'), mirror=('glide*.6@1.5', 'ice_pierce*.5@.8+ghost_touch*.6'), pool=('melee_swing@.9', 'wood_hit@.95'), cups=('miss_whoosh@1.2', 'wood_hit@1.4'),
    club=('melee_swing@.62', 'wood_hit@.62+blunt_hit*.8@.75'), ironclub=('melee_swing@.6', 'wood_hit@.6+armor_hit*.7@.75+blunt_hit*.6@.8'), maul=('melee_swing@.55', 'stone_hit@.7+armor_hit*.6@.7'), bigfist=('miss_whoosh@.6', 'flesh_hit@.7+blunt_hit*.8@.75'), ironfist=('miss_whoosh@.58', 'armor_hit@.7+blunt_hit*.8@.72'), pike=('melee_swing@.7', 'sword_clash*.8@.75+blunt_hit*.6@.75'))

W.update(bite=('miss_whoosh@1.1', 'claw_hit*.8+flesh_hit*.7'), tusks=('step_heavy*.5@1.3', 'blunt_hit*.9+flesh_hit*.6'), claws=('miss_whoosh@.75', 'claws*.9+flesh_hit*.6@.8'), antlers=('miss_whoosh@.7', 'wood_hit@.8+blunt_hit*.7'), dragonbite=('miss_whoosh@.65', 'claws@.85+flesh_hit@.75'),
         hydrabite=('snake_strike*.8', 'snake_bite*.8@.85+flesh_hit*.7@.85'), katana=('miss_whoosh@1.05+melee_swing*.6', 'sword_clash*.8@1.12+claw_hit*.4'), rapier=('miss_whoosh@1.4', 'light_steel@1.1+pierce*.25@1.3'))
# ---------------------------------------------------------------- стрелы: натяжение, выстрел, попадание
SH = dict(
    bow=('bow_draw', 'bow_release', 'arrow_impact'), bigbow=('bow_draw@.85', 'bow_release@.85+arrow_flight*.5@.9', 'arrow_impact@.88+blunt_hit*.35'),
    harpoon=('bow_draw@.85', 'bow_release@.85', 'arrow_impact@.85+light_steel*.6@.8'), tusk=('bow_draw@.8', 'bow_release@.8+arrow_flight*.5@.8', 'arrow_impact@.8+bone_hit*.5@.8'), leaf=('bow_draw', 'bow_release@.92+light_arrow*.25', 'arrow_impact+leaves*.5'),
    xbow=('', 'xbow_shot', 'bolt_hit'), xbow_heavy=('', 'xbow_shot@.86', 'bolt_hit@.86+armor_hit*.35'), xbow_long=('', 'xbow_shot*1.05@.94+xbow_far*.3', 'bolt_hit@.94'),
    poison=('bow_draw', 'poison_arrow', 'poison_hit'), poison_big=('bow_draw@.9', 'poison_arrow@.88', 'poison_hit@.88'), viper=('bow_draw', 'poison_arrow*.9@.94', 'poison_hit@.94'), curse=('bow_draw@.85', 'poison_arrow@.8+dark_magic*.25@1.6', 'poison_hit@.8+dark_magic*.4@1.5'),
    bonebow=('bow_draw*.8+bone_hit*.25', 'bone_arrow', 'arrow_impact+bone_hit*.4'), bonepoison=('bow_draw*.8+bone_hit*.25', 'bone_arrow+poison_arrow*.4', 'arrow_impact*.7+poison_hit*.6'), plague=('bow_draw+bone_hit*.25', 'poison_arrow@.85+bone_arrow*.4', 'poison_hit@.85'), deadbow=('bow_draw@.9', 'bone_arrow@.9+arrow_flight*.4', 'arrow_impact@.9+ghost_touch*.4'),
    light=('sense*.35@1.4', 'light_arrow', 'light_hit'), throw=('', 'miss_whoosh', 'pot_break'),
    rock=('giant*.35@1.2', 'melee_swing*.8@.7', 'stone_hit@.85'), boulder=('giant*.45', 'melee_swing@.55', 'stone_hit@.65+step_heavy*.6'), roll=('giant*.3@1.15', 'rolling', 'stone_hit@.75+blunt_hit*.4'),
    spark=('sense*.35@1.3', 'spell', 'light_hit*.7@1.2'), firebolt=('fireball_cast*.35@1.4', 'spell@.9+fire_hit*.35@1.3', 'fire_hit@1.15'), icebolt=('sense*.3@1.5', 'spell@1.2', 'ice_hit@1.1'), hexbolt=('dark_magic*.3@1.5', 'spell@.72', 'ghost_touch*.7@.8+zap*.35@.7'), bloodbolt=('dark_magic*.3@1.3', 'spell@.8', 'flesh_hit*.6@1.2+ghost_touch*.5'), soulbolt=('sense*.35@.8', 'spell@.62', 'ghost_touch*.8+bone_hit*.35'))
SH.update(throwknife=('light_steel*.3@1.3', 'miss_whoosh@1.3', 'light_steel*.8@1.1+flesh_hit*.5'), throwrocket=('fireball_cast*.35@1.5', 'fireball_cast*.7@1.5', 'fireworks*.7@1.5'), throwpot=('potions*.4@1.2', 'miss_whoosh', 'pot_break*.8@1.1+poison_hit*.5'), throwrope=('string*.4@.8', 'miss_whoosh@.9', 'wood_hit*.6+string*.6@.7'),
          throwtrap=('chain*.4', 'miss_whoosh@.85+chain*.3', 'trap*.6@1.1+light_steel*.5'), trident=('chain*.3', 'miss_whoosh@.8', 'arrow_impact@.8+light_steel*.6'), bigharpoon=('giant*.25@1.4', 'miss_whoosh@.65', 'pierce*.7@.8+blunt_hit*.5'))

# ---------------------------------------------------------------- бойцы: оружие, умение [(кадр, звук)], тело (human, armor, big, bone, bonebig, ghost)
U = {}
def u(id, w, skill=(), body='human'): U[id] = dict(w=w, skill=list(skill), body=body)
# Купец
u('kupets', 'wood', [(1.5, 'coin_single'), (4, 'coin_single@1.12')])
u('torgovets', 'scales', [(1, 'scales'), (4.5, 'coin_single')])
u('schetovod', 'wood', [(1, 'paper'), (3.6, 'dome*.7')])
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
u('zolotoy_baron', 'goldhammer', [(.8, 'shine*.8'), (4.3, 'miss_whoosh@.55'), (5.1, 'gong+gold_heavy*.8@.8'), (5.9, 'coin_rain*.7@.95')], 'big')
# Лучник. Звук умения-выстрела лежит ниже, в SS; здесь умения без выстрела
u('luchnik', 'bow'); u('arbaletchik', 'xbow', (), 'armor')
u('tyazhely_arbaletchik', 'xbow_heavy', [(.6, 'crank*.7'), (2.6, 'armor_hit*.4@.8'), (4, 'sense*.6@1.2'), (6.4, 'string*.5@.7')], 'armor')
u('snayper', 'xbow_long', (), 'armor')
u('osadnyy_strelok', 'xbow_heavy', ()); u('ballistariy', 'xbow_heavy', (), 'armor'); u('master_ballisty', 'xbow_heavy', (), 'armor')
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
# Великан
g = lambda i, w, s=(), b='giant': u(i, w, s, b); LEAP = [(.6, 'giant@.95'), (1.6, 'miss_whoosh@.5')]
g('velikan', 'club'); g('zhelezny_velikan', 'ironclub', [(.6, 'giant@.8'), (4.2, 'melee_swing@.5'), (5.1, 'quake*.8@1.2+blunt_hit@.7'), (5.8, 'debris*.5')]); g('zhelezny_krushitel', 'ironclub', [(3.6, 'giant*.8@1.15'), (4.2, 'melee_swing@.62'), (5.1, 'quake*.7@1.3+armor_hit*.8@.7')], 'giantiron')
g('kostolom', 'maul', [(.8, 'giant'), (4.2, 'melee_swing@.5'), (5.1, 'armor_break+blunt_hit*.8@.7')], 'giantiron'); g('zemlekrushitel', 'maul', [(.6, 'giant@.72'), (4.2, 'melee_swing@.45'), (5.1, 'quake+explosion_big*.8'), (5.9, 'debris'), (6.6, 'stone_hit*.6@.8')], 'giantiron')
g('zhelezny_titan', 'ironfist', [(1, 'giant*.8@.9'), (4.3, 'miss_whoosh@.5'), (5.1, 'gong*.7@1.3+blunt_hit@.7')], 'giantiron'); g('stalnoy_titan', 'ironfist', [(1, 'giant*.8@.85'), (4.3, 'miss_whoosh@.45'), (5.1, 'gong*.9@1.05+armor_hit@.65'), (5.6, 'miss_whoosh*.8@.8')], 'giantiron')
g('nesokrushimy', 'ironfist', [(1, 'shield_plant@.8'), (4, 'arrow_impact*.5+shield_block'), (5, 'arrow_impact*.5@1.1+shield_block*.8@1.15'), (6, 'dome*.5@.7')], 'giantiron')
g('ogromny_velikan', 'bigfist', LEAP + [(4, 'belly+quake*.6@1.25')]); g('shipasty_gromila', 'bigfist', [(2, 'melee_swing*.8'), (4, 'thorns'), (4.6, 'flesh_hit*.6')]); g('gruda_myshts', 'bigfist', LEAP + [(4, 'belly@.85+quake@1.05'), (5, 'debris*.7')])
g('goliaf', 'maul', [(1, 'giant*.7@.7'), (2, 'melee_swing*.8'), (4, 'thorns@.85+shield_block*.6'), (4.6, 'flesh_hit*.7@.9')], 'giantiron')
g('zadira', 'bigfist', [(.8, 'giant@1.35'), (2.4, 'laugh*.6@.6'), (4.4, 'belly*.6@1.5'), (5.4, 'belly*.6@1.6')]); g('buyan', 'bigfist', [(.2, 'giant@1.15'), (1.6, 'miss_whoosh@.5+chain*.6'), (4, 'belly@.95+quake*.8@1.15'), (4.8, 'chain')]); g('vozhak_velikanov', 'bigfist', [(.2, 'hunt_horn*.8@.6'), (1.4, 'giant@.75'), (4, 'belly@.75+quake'), (4.8, 'debris+explosion_big*.4')])
g('velikan_metatel', 'rock'); g('bouler', 'roll'); g('kamnekat', 'roll'); g('lavina', 'roll'); g('metatel_valunov', 'boulder'); g('skalolom', 'boulder'); g('syn_gor', 'boulder')
g('strazh_vrat', 'maul', (), 'giantiron'); g('skovanny_vozhak', 'maul')      # боссы Долины великанов
for _i in 'velikan_shaman govoryashchiy_s_kamnyami kamenny_shaman khranitel_gor'.split(): g(_i, 'rock' if _i != 'velikan_shaman' else 'spark', [(1, 'giant*.4@.8'), (3, 'rolling*.5@1.3'), (4.4, 'stone_hit*.7@1.2+shine*.5')])      # Великан-шаман
for _i in 'kostoprav lekar_plemeni otets_plemeni'.split(): g(_i, 'spark', [(1, 'giant*.35@.85'), (3, 'potions*.9@.8'), (5, 'leaves*.8+heal*.8')])
for _i, _r in dict(bubenshchik=1.1, barabanshchik_voyny=1, budyashchiy_yarost=.92, golos_voyny=.8).items(): g(_i, 'drum' if _r > 1 else 'drumbig', [(1, f'drum@{_r}'), (3, f'drum@{_r}'), (4.6, f'drum@{_r * .85:.2f}+giant*.4@.8')])
g('zovushchiy_veter', 'icebolt', [(1, 'blow_in*.8'), (4.4, 'whirlwind*.9')])
for _i in 'snezhny_shaman vladyka_meteli zimniy_starets'.split(): g(_i, 'icebolt', [(1, 'blow_in*.7@.8'), (4, 'ice_blizzard*.9')])
for _i, _r in dict(mamont=1, mamont_taran=.95, zhelezny_biven=.92, sokrushitel_sten=.86, pogibel_voysk=.8, krivoy_biven=.95, groza_ushchelya=.88, kosmaty_mamont=.95, bronenosny_mamont=.88, khodyachaya_krepost=.8).items(): g(_i, 'tusks', [(.6, f'giant*.7@{_r * 1.5:.2f}'), (4.2, 'miss_whoosh@.6'), (5, 'blunt_hit@.8')], 'giantiron' if _r < .9 else 'giant')      # Мамонт
# Слуги богов. Звуки способностей играют scripts/gods.gd и hero/powers_gods.js, здесь только оружие
for _i, _w in dict(nebesny_strazh='bonespear', desnitsa_groma='bonespear', shchit_bogov='maul', sudya_pavshikh='heavy', providitsa='spark', starshaya_pryakha='spark', golos_roka='hexbolt', pererezayushchaya='spark', grifon='claws', khishchnik_nebes='claws', krylaty_shchit='claws', zolotoy_grifon='claws', kuznets_bogov='maul', kuyushchiy_molnii='maul', bronnik_chertoga='maul', razduvshiy_gorn='maul', gorgona='viper', tsaritsa_gorgon='viper', mat_zmey='viper', kamennaya_luchnitsa='bigbow').items(): u(_i, _w, (), 'armor' if _w in ('bonespear', 'heavy') else 'human')
# Колдун
u('uchenik_kolduna', 'spark'); u('charodey', 'firebolt'); u('ogneduv', 'firebolt'); u('piromant', 'firebolt', [(1, 'fireball_cast'), (3, 'inferno'), (6, 'fire_hit*.5@.8')]); u('povelitel_plameni', 'firebolt', [(1, 'fireball_cast@.75'), (4, 'inferno*.8@.85'), (4, 'explosion_big*.7'), (5, 'fire_hit@.8'), (6, 'explosion_big*.5@1.2'), (7, 'fire_hit@.9')])
u('stuzhnik', 'icebolt'); u('vladyka_stuzhi', 'icebolt', [(.8, 'ice_blizzard*.8'), (3, 'frost_crack'), (4.2, 'frost_crack@.8+step_heavy*.6'), (5.6, 'ice_pierce*.6@.7')])
u('vedun', 'hexbolt', [(1, 'owl*.7@.8'), (3, 'dark_magic@1.2'), (5.4, 'squeak*.35@.6')]); u('chernoknizhnik', 'bloodbolt'); u('proklinatel', 'hexbolt', [(1, 'bell_dark@.8'), (3.2, 'nail'), (4.2, 'nail*.8@1.12'), (5.2, 'nail*.8@.9+chain*.6'), (6.4, 'ghost_undead*.6@.8')])
u('cherny_koldun', 'hexbolt', [(.6, 'ghost_undead@.7'), (2, 'ghost_boo*.7@.8'), (3.2, 'ghost_boo*.7@1.1'), (5, 'dark_magic@.8+ghost_death*.7'), (7, 'laugh*.35@.5')])
u('shaman', 'spark', [(.6, 'drum'), (1.8, 'drum@1.05'), (3, 'drum@1.1'), (4.2, 'ghost_boo@1.3+shine*.4')]); u('zaklinatel_dukhov', 'soulbolt', [(.6, 'howl*.6@1.1'), (2, 'drum*.8@.8'), (4, 'ghost_boo@1.25'), (4.8, 'ghost_boo@1.45+shine*.4')])
u('grobokopatel', 'soulbolt', [(1, 'dig'), (2.4, 'dig@1.1'), (4, 'bones_rise')]); u('nekromant', 'soulbolt', [(.8, 'dark_magic@.9'), (2.4, 'dig*.6'), (4, 'bones_rise@.9')]); u('povelitel_mertvykh', 'soulbolt', [(.8, 'bell_dark*.8'), (3, 'bones_rise@1.05'), (4.4, 'bones_rise@.85'), (6, 'teeth*.8')]); u('lich', 'soulbolt', [(1.4, 'bones_fall'), (4, 'dark_magic@.75'), (5.6, 'bones_rise@.8'), (7, 'laugh*.4@.45')], 'bone')
# Шут
j = lambda i, w, s=(), b='human': u('s_shut_' + i, w, s, b)
u('oborvanets', 'wood'); j('ulichny_shut', 'pin')
j('nasmeshnik', 'bells', [(1.6, 'boing*.7'), (3.4, 'laugh')]); j('skomorokh', 'pan', [(1.6, 'boing*.8'), (3.4, 'laugh*.8@1.15')]); j('provokator', 'dagger', [(1.4, 'glide*.8'), (3, 'laugh*.8@.85'), (4.4, 'hunt_horn*.4@1.3')])
j('korolevsky_shut', 'gold', [(1.6, 'shine'), (3, 'laugh*.6'), (4.4, 'ice_hit*.7@.9+poof*.5')]); j('zadira', 'clown', [(1.6, 'squeak'), (4, 'boing'), (5, 'flesh_hit*.7')]); j('zuboskal', 'clown', [(1.4, 'teeth'), (3, 'laugh'), (5, 'teeth*.8@1.2')])
j('peresmeshnik', 'wood', [(1.6, 'laugh*.7@1.15'), (3, 'squeak'), (4.4, 'squeak*.8@.8')]); j('chrevoveshchatel', 'puppet', [(1.5, 'laugh*.6@1.4'), (3.6, 'squeak*.7'), (4.4, 'dark_magic*.5@1.3')]); j('kukolnik', 'puppet', [(1.6, 'string'), (3.4, 'string@.85'), (4.6, 'puppet')])
j('fokusnik', 'wand', [(1, 'sense@.9'), (3.4, 'fireworks*.5@1.4+poof@.7'), (5.4, 'shine')]); j('illyuzionist', 'mirror', [(1, 'sense@1.2'), (3.6, 'dome@1.2'), (5, 'poof*.5')]); j('fantom', 'dagger', [(1, 'ghost_boo@1.3'), (3.4, 'poof@.8'), (5, 'ghost_touch*.8@.8+dome*.4')])
j('master_mirazhey', 'mirror', [(1, 'sense@.8'), (3, 'dome'), (5, 'shine*.7@1.2')]); j('naperstochnik', 'cups', [(1.4, 'wood_hit*.7@1.5'), (2.4, 'wood_hit*.7@1.6'), (3.4, 'wood_hit*.7@1.45'), (4.6, 'shine*.5')])
j('zhonglyor', 'throwknife'); j('zhonglyor_klinkov', 'throwknife'); j('shtorm_klinkov', 'throwknife', [(1.4, 'whirlwind*.8@1.2'), (3, 'miss_whoosh@1.2+light_steel'), (4, 'light_steel+sword_clash*.7@1.2'), (5, 'light_steel@1.15')]); j('ogneglotatel', 'fire'); j('feyerverker', 'throwrocket')
j('karmannik', 'dagger', [(3.8, 'miss_whoosh@1.2'), (5.1, 'coin_bag@1.15+light_steel*.5')]); j('plut', 'dagger', [(2.4, 'miss_whoosh@1.2'), (4, 'shine*.8+paper*.6')]); j('shuler', 'cards', [(1, 'dice'), (3, 'cards@.75'), (5, 'laugh*.4@1.1')]); j('korol_shulerov', 'cards', [(1, 'wheel*.8@1.2'), (4, 'gong*.8@1.5+cards'), (5.8, 'laugh*.6@.8')])
j('akrobat', 'kick', [(1.6, 'miss_whoosh'), (3.6, 'miss_whoosh@1.15'), (6, 'step_grass*1.6@.8')]); j('kanatokhodets', 'pool', [(1.2, 'miss_whoosh'), (2.8, 'miss_whoosh@.9'), (4, 'wood_hit'), (6.4, 'step_grass*1.6@.8')]); j('medvezhatnik', 'steel', [(1.4, 'trap*.6@1.3'), (3, 'trap*.6@1.5'), (4, 'chest_open*.8+light_steel*.6')])
j('master_vor', 'dagger', [(2, 'miss_whoosh@1.2'), (3.8, 'coin_bag'), (5, 'potions*.7@1.2')]); j('korol_vorov', 'dagger', [(1.6, 'coin_bag'), (3.4, 'chest_open*.7'), (4.6, 'coin_rain*.7@1.1')])
# Приручённые звери
def z(b, w, **k): [u(i, w, s, b) for i, s in k.items()]
z('wolf', 'bite', volk=(), materyy_volk=(), staryy_volk=(), lovchiy_volk=[(1, 'roar_wolf*.7@1.1'), (4.6, 'miss_whoosh'), (5.1, 'snake_bite+flesh_hit*.6@.9')], volkodav=[(1, 'roar_wolf@.85'), (4.6, 'miss_whoosh@.9'), (5.1, 'trap*.8+flesh_hit@.85')],
  lyutyy_volk=[(1, 'roar_wolf@1.05'), (4.6, 'miss_whoosh'), (5.1, 'claws+flesh_hit*.6'), (6.4, 'drain*.7')], vozhak=[(1, 'howl*.7@1.15'), (4, 'roar_wolf*.6@1.2')], belyy_vozhak=[(.8, 'howl'), (3.4, 'howl*.6@1.18'), (5, 'shine*.4')])
z('boar', 'tusks', kaban=(), sekach=(), boevoy_kaban=[(1, 'roar_bear*.6@1.45'), (3.6, 'step_heavy*.8@1.3'), (5.1, 'blunt_hit+bone_hit*.6@.8')], zhelezny_klyk=[(1, 'roar_bear*.7@1.3'), (3.6, 'step_heavy@1.1+chain*.4'), (5.1, 'armor_break+blunt_hit@.85')])
z('bear', 'claws', medved=(), buryy_velikan=(), boevoy_medved=[(1, 'roar_bear@1.05'), (4, 'roar_bear*.7@.9+quake*.3@1.4')], medved_strazh=[(1, 'roar_bear*.7@.95'), (3, 'shield_plant@.9'), (4.6, 'shield_block*.8')], medved_shatun=[(.8, 'roar_bear@.85'), (3, 'claws'), (4.4, 'claws*.8@1.1+roar_bear*.6@.95')])
z('elk', 'antlers', los=(), staryy_los=(), boevoy_los=[(1, 'giant*.5@1.6'), (3, 'step_heavy*.8@1.2'), (5.1, 'wood_hit@.75+blunt_hit')])
z('dragon', 'dragonbite', molodoy_drakon=[(.8, 'whirlwind@1.15'), (2.8, 'whirlwind@1.1'), (5, 'whirlwind*.8')], vzroslyy_drakon=(), ognennyy_drakon=(), ledyanoy_drakon=())
z('hydra', 'hydrabite', gidra=(), staraya_gidra=(), yadovitaya_gidra=[(1, 'roar_hydra*.8@1.1'), (3, 'snake_lunge'), (4, 'snake_bite+venom_splash*.6'), (4.8, 'snake_bite*.8@1.15'), (5.6, 'snake_bite*.7@.9')])
# Убийца
a = lambda i, w, s=(), b='human': u('ub_' + i, w, s, b)
a('nayomnik', 'steel'); a('ten', 'dagger', [(1, 'glide*.7'), (3.4, 'poof*.8@1.1')]); a('nindzya', 'katana', [(1.4, 'miss_whoosh@1.2'), (3, 'poof'), (5, 'glide*.6@1.2')]); a('nochnoy', 'dagger', [(1.2, 'glide*.6@.8'), (4.5, 'miss_whoosh@1.35'), (5.1, 'pierce*.8+flesh_hit*.8')])
a('prizrak', 'claw', [(1, 'ghost_touch*.7@.8'), (3, 'ghost_boo*.6@.8+poof*.7'), (5.4, 'glide@.8')]); a('lovets', 'dagger', [(1, 'nail*.4@1.4'), (2.6, 'sense'), (5, 'shine*.5')]); a('oko', 'katana', [(1, 'owl'), (3, 'sense@.8'), (4.4, 'owl*.6@.85+light_hit*.4')])
a('uskolzayushchiy', 'dagger', [(2, 'miss_whoosh'), (3.4, 'step_grass*1.4@1.2'), (5, 'light_steel*.7')]); a('neulovimyy', 'dagger', [(1.6, 'whirlwind*.5@1.7'), (3, 'miss_whoosh@1.3'), (4.8, 'sword_clash*.8@1.25')]); a('otravitel', 'scythe', [(1, 'potions'), (4.4, 'miss_whoosh'), (5.1, 'venom_splash+claw_hit*.8')])
a('naemnyy', 'dagger', [(1, 'light_steel*.7@.8'), (4.4, 'miss_whoosh@1.1'), (5.1, 'flesh_hit@.85+pierce*.6'), (5.8, 'drain*.3@1.2')]); a('assasin', 'dagger', [(1, 'sense*.7@.7'), (3, 'dark_magic*.8@1.3'), (4.4, 'nail*.7')]); a('master_gildii', 'dagger', [(1, 'paper'), (2.8, 'quill_hit@.8'), (4, 'bell_dark'), (5, 'ghost_undead*.4@.7')])
a('alkhimik', 'throwpot'); a('master_yadov', 'throwpot', [(1, 'potions'), (3, 'blow_in*.6'), (4.4, 'heal*.8+shine*.4')]); a('duelyant', 'rapier', [(1.6, 'miss_whoosh@1.3'), (4, 'shield_block*.5@1.3+sword_clash@1.2'), (5.2, 'light_steel')])
a('fekhtovalshchik', 'rapier', [(1.6, 'step_grass*1.5'), (4.5, 'miss_whoosh@1.4'), (5.1, 'pierce@1.2+light_steel*.6')]); a('master_klinka', 'katana', [(1, 'sense*.5@.7'), (4.4, 'melee_swing@.8+miss_whoosh'), (5.1, 'pierce@.85+sword_clash@.9')])
a('tantsuyushchiy', 'manyknives', [(1.4, 'whirlwind*.6@1.2'), (3, 'sword_clash*.8@1.2'), (4, 'sword_clash@1.1'), (5, 'light_steel@1.2'), (6, 'shine*.4')])
# Ловец: бросает ловушку, она раскрывается на клетке
[u('lov_' + i, w, (), b) for i, w, b in (('zverolov', 'throwrope', 'human'), ('kapkanshchik', 'throwtrap', 'human'), ('brakoner', 'throwtrap', 'human'), ('setochnik', 'trident', 'armor'), ('zhelezny', 'throwtrap', 'armor'), ('titanov', 'bigharpoon', 'armor'))]

# ---------------------------------------------------------------- у каждого бойца свой удар: Крестьянин, Ополченец, Церковь, Пастух и те, кто раньше делил один звук на всех
def own(id, body, *r, skill=None):
    """r — два звука (взмах, попадание) или три (натяжение, выстрел, попадание)"""
    k = 'own_' + id; (SH if len(r) == 3 else W)[k] = r
    if id in U: U[id].setdefault('kw', U[id]['w']); U[id]['w'] = k                    # kw — чем бьёт на самом деле: по нему определяют тип удара
    else: u(id, k, skill or (), body)
H, AR, HO = 'human', 'armor', 'horse'
own('osadnyy_strelok', H, 'crank*.5@1.1', 'xbow_shot@.78+wood_hit*.35@.9', 'bolt_hit@.82+blunt_hit*.5'); own('ballistariy', AR, 'crank*.55@.95', 'xbow_shot@.7+xbow_far*.35@.9', 'bolt_hit@.74+armor_hit*.4'); own('master_ballisty', AR, 'crank*.6@.8+chain*.25', 'xbow_shot@.6+xbow_far*.5@.76', 'bolt_hit@.66+armor_hit*.5+stone_hit*.25@.9')
# Крестьянин: вилы, топоры, молоты
own('kr_oborvanets', H, 'miss_whoosh@1.15', 'flesh_hit@1.15'); own('kr_krestyanin', H, 'melee_swing*.7@1.2', 'pierce*.6@1.2+straw*.6'); own('kr_drovosek', H, 'melee_swing@.9', 'wood_hit@.8+claw_hit*.5')
own('kr_yunyy_viking', H, 'melee_swing@1.05', 'light_steel@.85+wood_hit*.5@.9'); own('kr_viking', H, 'melee_swing@.9', 'claw_hit@.85+sword_clash*.6@.85'); own('kr_berserk', H, 'melee_swing@.8+roar_bear*.35@1.6', 'claws*.8@1.1+flesh_hit@.8')
own('kr_khuskarl', AR, 'melee_swing@.68', 'claw_hit@.7+armor_hit*.7@.8'); own('kr_dvuruchnik', H, 'melee_swing@.72+miss_whoosh*.5@.7', 'sword_clash@.72+flesh_hit*.7@.8'); own('kr_bogatyr', AR, 'melee_swing@.6', 'gong*.35@1.5+sword_clash@.7')
own('kr_metatel_toporov', H, 'light_steel*.3@.9', 'miss_whoosh@.85+melee_swing*.4@1.3', 'wood_hit@.75+claw_hit*.7@.9'); own('kr_rubaka', H, 'melee_swing@1.12', 'sword_clash@1.08+flesh_hit*.6'); own('kr_vyshibala', H, 'miss_whoosh@.75', 'blunt_hit@.8+flesh_hit@.75')
own('kr_kuznets', H, 'melee_swing@.88', 'light_steel@.62+blunt_hit*.6'); own('kr_podmastere', H, 'melee_swing*.8@1.15', 'light_steel@.75+wood_hit*.4@1.2'); own('kr_oruzheynik', AR, 'melee_swing@1.02', 'sword_clash@1.15+light_steel*.5@.9')
own('kr_master_oruzheynik', AR, 'melee_swing@.85+light_steel*.2@1.4', 'light_steel@.55+gold_hit*.45@.8'); own('kr_bronnik', AR, 'melee_swing@.8', 'armor_hit@.8+light_steel*.5@.6'); own('kr_molotoboets', H, 'melee_swing@.66', 'blunt_hit@.68+stone_hit*.5@1.1')
own('kr_shchitolom', H, 'melee_swing@.7', 'armor_break*.8@1.05+wood_hit*.6@.7'); own('kr_stenolom', AR, 'melee_swing@.56', 'stone_hit@.72+debris*.5'); own('kr_mekhanik', H, 'crank*.6@1.3', 'xbow_shot@1.12', 'bolt_hit@1.12'); own('kr_inzhener', H, 'crank*.8@1.05', 'xbow_shot@.98+light_steel*.3@.8', 'bolt_hit+debris*.25@1.4')
# Ополченец: копья, алебарды, мечи, топоры палачей, знамёна
own('op_opolchenets', H, 'melee_swing*.9@1.1', 'sword_clash*.7@1.05+wood_hit*.4'); own('op_kopeyshchik', H, 'miss_whoosh@1.18', 'pierce*.8@1.05+wood_hit*.3@1.3'); own('op_pikinyor', AR, 'miss_whoosh@.95', 'pierce@.85+armor_hit*.4'); own('op_master_pik', AR, 'miss_whoosh@.82+glide*.3@1.3', 'pierce@.7+sword_clash*.5@1.2')
own('op_alebardist', AR, 'melee_swing@.78+miss_whoosh*.4', 'sword_clash*.8@.88+nail*.5@.8'); own('op_berdyshnik', AR, 'melee_swing@.72', 'claw_hit@.75+sword_clash*.7@.78'); own('op_sotnik', AR, 'melee_swing@.8+hunt_horn*.12@1.5', 'sword_clash@.8+pierce*.5@.9')
own('op_strazhnik', AR, 'melee_swing', 'sword_clash+shield_block*.3@1.2'); own('op_gvardeets', AR, 'melee_swing@.94', 'sword_clash@.92+armor_hit*.4@1.1'); own('op_griden', AR, 'melee_swing@.88', 'sword_clash@.86+light_steel*.6@.8'); own('op_knyazhiy_griden', AR, 'melee_swing@.82', 'sword_clash@.8+shine*.2+armor_hit*.5')
own('op_tyuremshchik', H, 'chain*.8+melee_swing*.5', 'chain@.8+blunt_hit*.7'); own('op_palach', H, 'melee_swing@.6', 'claw_hit@.62+wood_hit*.6@.6'); own('op_verkhovnyy_palach', H, 'melee_swing@.52+bell_dark*.15@1.4', 'claw_hit@.55+flesh_hit@.7+wood_hit*.5@.55')
own('op_shchitnik', AR, 'miss_whoosh@.9', 'shield_block@1.05+wood_hit*.4'); own('op_latnik', AR, 'melee_swing@.86+chain*.25', 'armor_hit@.95+sword_clash*.6'); own('op_bastion', AR, 'miss_whoosh@.68', 'shield_plant@.95+shield_block*.8@.75'); own('op_taranshchik', AR, 'step_heavy*.7@1.1', 'shield_block@.7+blunt_hit@.8')
own('op_znamenosets', AR, 'miss_whoosh@.85+leaves*.3@1.4', 'wood_hit@.92+sword_clash*.4@1.1'); own('op_knyazhiy_znamenosets', AR, 'miss_whoosh@.76+hunt_horn*.12@1.3', 'wood_hit@.78+gold_hit*.4')
# Церковь: посохи, булавы, свет, колокола, пение
own('ce_poslushnik', H, 'melee_swing*.7@1.2', 'wood_hit@1.15'); own('ce_khramovnik', AR, 'melee_swing@.95', 'blunt_hit@1.05+armor_hit*.5@1.1'); own('ce_rytsar_ordena', AR, 'melee_swing@.84', 'sword_clash@.95+shine*.25@1.2'); own('ce_paladin', AR, 'melee_swing@.76', 'blunt_hit@.85+gold_hit*.5@.9')
own('ce_svyatoy_voitel', AR, 'melee_swing@.72+shine*.2', 'gold_heavy*.6@1.1+blunt_hit*.8@.8+light_hit*.4'); own('ce_zashchitnik_very', AR, 'miss_whoosh@.8', 'shield_block@.88+gold_hit*.4@.8'); own('ce_magistr_ordena', AR, 'melee_swing@.6', 'blunt_hit@.62+gold_heavy*.5@.8+armor_hit*.4@.7')
own('ce_okhotnik_na_vedm', H, 'miss_whoosh@1.1+chain*.3', 'light_steel@.9+fire_hit*.4@1.3'); own('ce_inkvizitor', H, 'paper*.6+sense*.4@.8', 'spell@.8+fireball_cast*.4@1.2', 'fire_hit*.8@.95+bell_dark*.3@1.5'); own('ce_velikiy_inkvizitor', H, 'paper*.6@.85+bell_dark*.3@1.3', 'spell@.66+inferno*.35@1.3', 'fire_hit@.78+gong*.4@1.2')
own('ce_lekar', H, 'melee_swing*.7@1.1', 'wood_hit@1.02+potions*.4@1.2'); own('ce_tselitel', H, 'sense*.35@1.6', 'light_arrow*.8@1.2', 'light_hit*.8@1.2'); own('ce_svyashchennik', H, 'sense*.4@1.2', 'light_arrow@.9', 'light_hit@.92+gold_hit*.2@1.3'); own('ce_svyatitel', H, 'heal*.4@1.3', 'light_arrow@.7', 'light_hit@.75+sword_clash*.5@1.2')
own('ce_travnik', H, 'leaves*.5@1.2', 'miss_whoosh*.8@1.2', 'leaves*.8@.8+poof*.4@1.3'); own('ce_zvonar', H, 'melee_swing*.7', 'gold_hit@1.1'); own('ce_nabatchik', H, 'melee_swing*.7@.85', 'gold_hit@.75+gong*.25@1.5'); own('ce_master_kolokolov', H, 'melee_swing*.7@.72', 'gold_heavy*.8@.7+gong*.4@.95')
own('ce_pevchiy', H, 'sense*.6@1.4', 'light_hit*.7@1.4'); own('ce_regent_khora', H, 'sense*.6@1.1+shine*.2', 'light_hit*.8@1.1+gold_hit*.25@1.4')
# Пастух: кнуты, арканы, всадники, пращи на шестах, бумеранги
own('pa_pastukh', H, '', 'miss_whoosh@1.25', 'wood_hit*.7@1.7+light_steel*.3@1.7'); own('pa_ukrotitel', H, '', 'miss_whoosh@1.15', 'quill_hit@.8+light_steel*.35@1.6'); own('pa_psar', H, 'roar_wolf*.2@1.4', 'miss_whoosh@1.1', 'quill_hit@.7+claw_hit*.5@1.2')
own('pa_povelitel_stai', H, 'howl*.2@1.3', 'miss_whoosh@.98', 'quill_hit@.62+claws*.45@1.2'); own('pa_dressirovshchik', H, 'hawk*.25@1.1', 'miss_whoosh@1.05', 'quill_hit@.66+claw_hit*.5@1.4'); own('pa_khozyain_chudovishch', H, 'roar_hydra*.2@1.5', 'miss_whoosh@.88', 'quill_hit@.55+fire_hit*.35@1.3+claws*.4')
own('pa_kochevnik', HO, 'miss_whoosh@1.05', 'light_steel@.95+flesh_hit*.6'); own('pa_likhach', HO, 'melee_swing@1.15+step_heavy*.3@1.4', 'sword_clash@1.2+claw_hit*.4'); own('pa_sabelnik', HO, 'miss_whoosh@1.2+melee_swing*.5@1.2', 'sword_clash*.8@1.28+claw_hit*.6@1.1'); own('pa_burya_stepi', HO, 'whirlwind*.4@1.5+melee_swing@1.05', 'sword_clash@1.1+claw_hit*.8@.9')
own('pa_konnyy_luchnik', HO, 'bow_draw@1.2', 'bow_release@1.18', 'arrow_impact@1.18'); own('pa_nalyotchik', HO, 'bow_draw@1.05', 'bow_release@1.06+arrow_flight*.4@1.2', 'arrow_impact@1.05+flesh_hit*.4')
own('pa_arkanshchik', HO, 'string*.4@.9', 'miss_whoosh@.95', 'wood_hit*.4@1.3+string*.6@.8'); own('pa_konnyy_zagonshchik', HO, 'string*.4@.75', 'miss_whoosh@.85', 'wood_hit*.4@1.1+string*.7@.65'); own('pa_master_arkana', HO, 'string*.5@.65', 'miss_whoosh@.75+glide*.3@1.4', 'string*.8@.55+blunt_hit*.4@1.2')
own('pa_prashchnik', H, '', 'miss_whoosh@1.2', 'stone_hit@1.3'); own('pa_metkiy_prashchnik', H, '', 'miss_whoosh@1.32', 'stone_hit@1.42+light_steel*.3'); own('pa_master_prashchi', H, '', 'miss_whoosh@1.4+arrow_flight*.4@1.2', 'stone_hit@1.2+bone_hit*.5')
own('pa_shestovik', H, '', 'melee_swing*.6@1.2+miss_whoosh@1.1', 'stone_hit@1.1'); own('pa_kamnemyot', H, '', 'melee_swing*.7@.95+miss_whoosh@.95', 'stone_hit@.95'); own('pa_kamneboy', H, 'giant*.12@1.6', 'melee_swing*.8@.8+miss_whoosh@.8', 'stone_hit@.78+debris*.4@1.2')
own('pa_gradoboy', H, 'dice*.4@.9', 'miss_whoosh@1.1+melee_swing*.4', 'stone_hit*.8@1.2+dice*.5@.8'); own('pa_master_grada', H, 'dice*.5@.75', 'miss_whoosh@.95+melee_swing*.5@.9', 'stone_hit*.9@1.05+debris*.5'); own('pa_podzhigatel', H, 'potions*.4@1.1', 'miss_whoosh+fire_hit*.2@1.4', 'pot_break@1.05+fire_hit*.8')
own('pa_metatel_bumeranga', H, '', 'miss_whoosh@.95', 'wood_hit@1.25'); own('pa_kryuchnik', H, '', 'miss_whoosh@.9+light_steel*.2', 'light_steel@.85+wood_hit*.5'); own('pa_master_kryuka', H, '', 'miss_whoosh@.8+chain*.3@1.2', 'nail*.7+light_steel*.6@.75'); own('pa_sryvatel', H, '', 'miss_whoosh@.88', 'armor_break*.6@1.3+wood_hit*.4')
own('pa_vikhrevik', H, '', 'whirlwind*.4@1.6+miss_whoosh', 'wood_hit@1.1'); own('pa_master_vikhrya', H, '', 'whirlwind*.6@1.3+miss_whoosh@.9', 'wood_hit@.95+light_steel*.4'); own('pa_ognekrut', H, '', 'miss_whoosh@.9+fireball_cast*.4@1.3', 'fire_hit*.9@1.1+wood_hit*.4'); own('pa_pugach', H, '', 'miss_whoosh+squeak*.25@1.3', 'wood_hit@1.15+boing*.3@1.3')
own('pa_yastrebnik', H, 'hawk*.25', 'glide*.6@1.3+miss_whoosh', 'claw_hit@1.15'); own('pa_boevoy_metatel', H, '', 'miss_whoosh@.7+melee_swing*.5@.8', 'wood_hit@.7+blunt_hit*.7')
# те, кто делил звук с соседом по ветке
own('ub_ten', H, 'miss_whoosh@1.3', 'light_steel@1.15'); own('ub_nochnoy', H, 'glide*.4@1.6+miss_whoosh@1.2', 'pierce*.7@1.1+light_steel*.5@.95'); own('ub_lovets', H, 'miss_whoosh@1.15+chain*.15', 'light_steel@.9+claw_hit*.4'); own('ub_uskolzayushchiy', H, 'miss_whoosh@1.42', 'light_steel@1.3'); own('ub_neulovimyy', H, 'whirlwind*.25@1.8+miss_whoosh@1.35', 'light_steel@1.2+sword_clash*.4@1.4')
own('ub_naemnyy', H, 'miss_whoosh@1.05', 'flesh_hit@.95+light_steel*.7@.85'); own('ub_assasin', H, 'miss_whoosh@1.18+dark_magic*.12@1.6', 'pierce*.9@.95+flesh_hit*.4'); own('ub_master_gildii', H, 'miss_whoosh@1+paper*.2', 'pierce@.82+light_steel*.6@.75'); own('ub_nindzya', H, 'miss_whoosh@1.2+melee_swing*.4@1.2', 'sword_clash*.7@1.3+claw_hit*.4@1.1'); own('ub_oko', H, 'miss_whoosh@.95+owl*.15@.8', 'sword_clash*.8@.95+claw_hit*.6@.85'); own('ub_master_klinka', H, 'melee_swing@1.08+shine*.12@1.4', 'sword_clash@1.02+pierce*.4@1.2')
own('ub_tantsuyushchiy', H, 'miss_whoosh@1.25+whirlwind*.3@1.6', 'sword_clash@1.18+light_steel@1.3+shine*.2@1.3')
own('s_shut_provokator', H, 'miss_whoosh@1.2', 'light_steel@1.05+boing*.2@1.4'); own('s_shut_fantom', H, 'glide*.5@1.4', 'light_steel@1.1+ghost_touch*.4'); own('s_shut_karmannik', H, 'miss_whoosh@1.3', 'light_steel@1.22+coin_single*.4'); own('s_shut_plut', H, 'miss_whoosh@1.22', 'light_steel*.9+quill_hit*.4'); own('s_shut_master_vor', H, 'miss_whoosh@1.15', 'light_steel@.92+coin_single*.4@.85'); own('s_shut_korol_vorov', H, 'miss_whoosh@1.05+coin_single*.2', 'light_steel@.82+coin_bag*.5@1.1'); own('podkupshchik', H, 'miss_whoosh@1.1', 'light_steel@.98+coin_bag*.35@1.3')
own('s_shut_zhonglyor_klinkov', H, 'light_steel*.35@1.1', 'miss_whoosh@1.2', 'light_steel@.95+pierce*.4'); own('s_shut_shtorm_klinkov', H, 'light_steel*.4@.9', 'miss_whoosh@1.1+glide*.3@1.6', 'sword_clash*.6@1.3+light_steel*.8@.9'); own('s_shut_peresmeshnik', H, 'melee_swing*.8@1.2', 'wood_hit@1.2+squeak*.3@1.2')
own('volny_strelok', H, 'bow_draw@1.12', 'bow_release@1.1', 'arrow_impact@1.1'); own('okhotnik', H, 'bow_draw@.94', 'bow_release@.94', 'arrow_impact@.94+flesh_hit*.3'); own('sledopyt', H, 'bow_draw+leaves*.25', 'bow_release@1.03+poison_arrow*.25', 'arrow_impact+poison_hit*.35'); own('eger', H, 'bow_draw@.88', 'bow_release@.88+poison_arrow*.3@.9', 'arrow_impact@.9+poison_hit*.45@.9'); own('korol_lesa', H, 'bow_draw@.85+leaves*.3@.8', 'bow_release@.84+light_arrow*.3@.9', 'arrow_impact@.85+leaves*.7@.8')
own('ogneduv', H, 'blow_in*.5@1.2', 'spell@.82+fire_hit*.45@1.1', 'fire_hit+explosion_big*.2@1.6'); own('piromant', H, 'fireball_cast*.4@1.1', 'spell@.76+inferno*.3@1.5', 'fire_hit@.9+explosion_big*.25@1.4'); own('povelitel_plameni', H, 'inferno*.25@1.3', 'inferno*.5@1.4+spell*.6@.65', 'fire_hit@.76+explosion_big*.45@1.2'); own('vladyka_stuzhi', H, 'ice_blizzard*.3@1.3', 'spell@.95+ice_pierce*.4@1.2', 'ice_hit@.82+frost_crack*.5@1.2')
own('proklinatel', H, 'bell_dark*.2@1.4', 'spell@.66', 'ghost_touch*.7@.7+nail*.4'); own('cherny_koldun', H, 'dark_magic*.4@1.1', 'spell@.55+ghost_shot*.4@.7', 'ghost_touch@.6+zap*.5@.55'); own('shaman', H, 'drum*.4@1.2', 'spell@1.05', 'light_hit*.6@.95+drum*.4'); own('nekromant', H, 'dark_magic*.25@1.4', 'spell@.58+bone_hit*.2', 'ghost_touch*.8@.9+bone_hit*.5@.9'); own('povelitel_mertvykh', H, 'bell_dark*.25@1.2', 'spell@.52', 'ghost_touch*.8@.75+bone_heavy*.45'); own('lich', 'bone', 'dark_magic*.35@.9', 'ghost_shot*.7@.6+spell*.6@.5', 'ghost_death*.4@1.1+bone_heavy*.5@.85')
# колдуны: общий звук «spell» убран, у каждого свой голос чар и своё попадание; варианты чередуются, чтобы не долбило одним и тем же
own('uchenik_kolduna', H, '', 'mg_spark*.7', 'light_hit*.45@1.35'); own('charodey', H, '', 'mg_fire*.8@1.15', 'fire_hit*.6@1.2'); own('ogneduv', H, 'blow_in*.35@1.2', 'mg_fire*.75@.85', 'fire_hit*.7'); own('piromant', H, '', 'mg_fire*.8+fireball_cast*.25@1.3', 'fire_hit*.7@.9'); own('povelitel_plameni', H, '', 'mg_fire*.9@.7+inferno*.2@1.4', 'fire_hit*.7@.76+explosion_big*.25@1.3')
own('stuzhnik', H, '', 'mg_frost*.7@1.1', 'ice_hit*.6@1.15'); own('vladyka_stuzhi', H, '', 'mg_frost*.8@.8+ice_pierce*.2', 'ice_hit*.7@.85+frost_crack*.3@1.2')
own('vedun', H, '', 'mg_hex*.7@1.15', 'poison_hit*.5@.9'); own('chernoknizhnik', H, 'paper*.3', 'mg_blood*.85', 'flesh_hit*.5@1.2'); own('proklinatel', H, '', 'mg_hex*.75@.72+straw*.25', 'nail*.45@1.1'); own('cherny_koldun', H, '', 'mg_dark*.85', 'ghost_touch*.6@.6')
own('shaman', H, 'drum*.3@1.2', 'mg_ghost*.6@.9', 'drum*.35+light_hit*.3@.9'); own('zaklinatel_dukhov', H, '', 'mg_ghost*.75@1.15', 'ghost_boo*.35@1.4'); own('grobokopatel', H, 'melee_swing*.7@.9', 'pan_hit*.55@.8+dig*.4@1.2'); own('nekromant', H, '', 'mg_grave*.75', 'bone_hit*.5@.9'); own('povelitel_mertvykh', H, '', 'mg_grave*.8@.78+teeth*.2', 'bone_heavy*.45@.9'); own('lich', 'bone', '', 'mg_dark*.6@1.25+mg_frost*.35@.7', 'ghost_touch*.5@.8+frost_crack*.3@.8')
for i, r, k in (('volk', 1.15, .7), ('materyy_volk', 1.05, .7), ('staryy_volk', .92, .8), ('lovchiy_volk', 1.22, .7), ('volkodav', .85, .9), ('lyutyy_volk', 1, .9), ('vozhak', .96, .8), ('belyy_vozhak', .88, .8)): own(i, 'wolf', f'miss_whoosh@{r}+roar_wolf*.25@{r * 1.35:.2f}', f'claw_hit*.8@{r}+flesh_hit*{k}@{r}')
for i, r in (('medved', 1.1), ('buryy_velikan', .85), ('boevoy_medved', 1), ('medved_strazh', .92), ('medved_shatun', .8)): own(i, 'bear', f'miss_whoosh@{r * .75:.2f}+roar_bear*.2@{r * 1.2:.2f}', f'claws*.9@{r}+flesh_hit*.6@{r * .8:.2f}')
for i, r, x in (('molodoy_drakon', 1.15, ''), ('vzroslyy_drakon', .85, ''), ('ognennyy_drakon', .9, '+fire_hit*.5'), ('ledyanoy_drakon', .95, '+ice_hit*.6')): own(i, 'dragon', f'miss_whoosh@{r * .65:.2f}', f'claws@{r * .9:.2f}+flesh_hit@{r * .8:.2f}' + x)

# ---------------------------------------------------------------- умения-выстрелы: своё натяжение, выстрел и попадание, чтобы не спутать с обычной стрелой
SS = dict(
    arbaletchik=('crank', 'xbow_shot@.72+blunt_hit*.4', 'pierce'), snayper=('crank*.6@1.3+sense*.6@1.2', 'snipe', 'pierce@1.2+light_hit*.5'),
    osadnyy_strelok=('crank@.85', 'xbow_shot@.66+wood_hit*.5@.8', 'bolt_hit@.72+blunt_hit*.8+quake*.25@1.5'), ballistariy=('crank@.72+chain*.4', 'xbow_shot@.58+xbow_far*.7@.8', 'pierce@.8+armor_break*.5'), master_ballisty=('crank@.6+chain*.6@.8+giant*.25@1.3', 'xbow_shot@.5+explosion_big*.4@1.4+xbow_far@.66', 'pierce@.7+armor_break*.6@.85+quake*.5@1.2'),
    volny_strelok=('bow_draw@1.25', 'twin_shot', 'arrow_impact+arrow_impact*.7@1.2'), lesnoy_ataman=('hunt_horn*.7@.8', 'bow_release@.65+arrow_flight@.7', 'pierce*.8@.9+coin_bag*.7'),
    yadovity_strelok=('potions', 'poison_arrow@.75+snake_lunge*.3@.7', 'venom_splash@1.15'), otravitel=('potions@.85', 'triple_shot', 'venom_splash+venom_splash*.6@1.3'),
    gadyuka=('rattle', 'snake_lunge', 'snake_bite+venom_splash*.7@.9'), aspid=('dark_magic', 'curse_shot', 'curse_hit'),
    okhotnik=('hunt_horn', 'bow_release@.8+arrow_flight*.6', 'arrow_impact@.75+roar_wolf*.45@1.1'), lovchiy=('chain@.9+bow_draw*.5@.8', 'bow_release@.6+chain*.8@1.2', 'nail+chain*.6'),
    master_okhoty=('roar_bear', 'bow_release@.6+arrow_flight*.7@.75', 'claws+roar_bear*.55@1.18'),
    skelet_luchnik=('bones_rise*.7@1.5', 'bone_arrow@.75+bone_heavy*.5', 'bones_fall@1.3+venom_splash*.6@1.2'), kostyanoy_strelok=('teeth', 'twin_shot@.85+bone_hit*.6', 'bone_heavy*.8@1.2+arrow_impact*.6@1.2'),
    myortvy_strelok=('ghost_undead*.8@.9', 'ghost_shot*.8@.7', 'pierce@.8+bones_fall*.6@1.2'), prizrachny_strelok=('ghost_boo*.7@1.2', 'ghost_shot@1.15', 'light_hit@.7+ghost_death*.5@1.2'),
    bouler=('giant*.6@1.1', 'rolling@.95', 'stone_hit@.7+wood_hit*.7@.7'), kamnekat=('giant*.7', 'rolling@.85+chain*.4', 'stone_hit@.6+death_fall*.8'), lavina=('ice_blizzard*.7@.8', 'rolling@.72+quake*.5@1.3', 'stone_hit@.62+ice_hit*.5@.8'),
    metatel_valunov=('giant@.95', 'miss_whoosh@.5', 'stone_hit@.55+quake*.6@1.3'), skalolom=('giant@.88+light_steel*.3@.7', 'miss_whoosh@.46', 'stone_hit@.5+debris'), syn_gor=('giant@.62+quake*.35@1.4', 'miss_whoosh@.4', 'explosion_big*.7+stone_hit@.45+debris'),
    charodey=('fireball_cast*.8@1.15', 'inferno*.5@1.6', 'fire_hit+explosion_big*.35@1.4'), ogneduv=('blow_in', 'inferno@1.2', 'explosion_big*.9+fire_hit@.8'), stuzhnik=('ice_blizzard*.7@1.2', 'ice_pierce@.75', 'frost_crack'), chernoknizhnik=('dark_magic', 'curse_shot*.8@1.2', 'drain'),
    s_shut_zhonglyor=('boing*.5@1.2+light_steel*.4', 'miss_whoosh@1.4+light_steel*.4@1.4', 'nail*.8@1.2+light_steel*.7'), s_shut_zhonglyor_klinkov=('light_steel+light_steel*.7@1.2', 'triple_shot*.6@1.3+miss_whoosh@1.3', 'nail*.8+sword_clash*.6@1.25'), s_shut_ogneglotatel=('potions*.7@.9', 'inferno@1.15+blow_in*.6', 'fire_hit+explosion_big*.4@1.3'),
    s_shut_feyerverker=('laugh*.4@1.2+fireball_cast*.4@1.5', 'fireball_cast@1.3', 'fireworks+explosion_big*.5@1.3'),
    ognennyy_drakon=('blow_in@.7+roar_hydra*.6@.75', 'inferno@.8', 'explosion_big*.7+fire_hit@.75'), ledyanoy_drakon=('blow_in@.8+roar_hydra*.6@.85', 'ice_blizzard+ice_pierce*.6@.7', 'frost_crack@.8+ice_hit*.8@.8'), ub_alkhimik=('potions', 'miss_whoosh@.85', 'pot_break+blow_in*.7@.9+venom_splash*.5'),
    lov_zverolov=('string*.7', 'miss_whoosh@.9', 'step_grass*1.4+string@.8'), lov_kapkanshchik=('crank*.7@1.1', 'miss_whoosh@.8+chain*.4', 'shield_plant*.5@1.3+trap*.7'), lov_brakoner=('leaves', 'miss_whoosh@.85+chain*.5', 'trap*.7@1.1+trap*.5@1.3'), lov_setochnik=('chain*.8', 'glide@.8+miss_whoosh@.7', 'chain+string*.7@.6'),
    lov_zhelezny=('crank@.85', 'miss_whoosh@.65+chain*.5', 'shield_plant*.8+trap'), lov_titanov=('crank@.65+giant*.3@1.3', 'miss_whoosh@.5+chain*.6', 'shield_plant@.7+trap@.75+quake*.3@1.4'),
    chumnoy_strelok=('flies', 'poison_arrow@.68+flies*.4', 'venom_splash@.85+flies*.6@.9'))

# у Шута в руке другая вещь, чем в таблице
U['s_shut_nasmeshnik']['w'] = 'fist'; U['s_shut_skomorokh']['w'] = 'pin'

BODY = dict(horse=('step_heavy*.35@1.5', 'flesh_hit*.8', [(1, 'giant*.35@1.9'), (4.6, 'death_fall@.9+step_heavy*.5')], 'step_heavy*.3@1.5'),      # шаг, получил урон, гибель [(кадр, звук)], разворот
    human=('step_grass', 'flesh_hit', [(1, 'flesh_hit*.6'), (4.6, 'death_fall')], 'step_grass*.8@1.1'), armor=('step_grass+chain*.12', 'armor_hit', [(1, 'armor_hit*.6'), (4.6, 'death_fall+armor_hit*.6@.85')], 'step_grass*.8+chain*.12'),
    big=('step_heavy*.45@1.1', 'flesh_hit@.85+blunt_hit*.4', [(1, 'flesh_hit*.6@.85'), (4.6, 'death_fall@.85+step_heavy*.7')], 'step_heavy*.35@1.2'), bone=('step_bone*.45', 'bone_hit@.9', [(1, 'bone_hit*.7'), (2.6, 'bones_fall')], 'step_bone*.4'),
    giant=('step_heavy*.75@.9', 'giant*.8@1.2+flesh_hit*.6@.75', [(1, 'giant@.8'), (4.6, 'death_fall@.7+quake*.6@1.3')], 'step_heavy*.55'), giantiron=('step_heavy*.75@.85+chain*.12', 'armor_hit@.75+giant*.6@1.1', [(1, 'giant@.72'), (4.6, 'death_fall@.7+armor_hit*.7@.7+quake*.6@1.3')], 'step_heavy*.55@.9+chain*.12'),
    wolf=('step_grass*.8@1.25', 'flesh_hit*.6+roar_wolf*.5@1.45', [(.8, 'roar_wolf*.7@1.6'), (4.6, 'death_fall*.8@1.2')], 'step_grass*.8@1.3'), boar=('step_grass@.9', 'flesh_hit*.7@.9+roar_bear*.4@1.7', [(.8, 'roar_bear*.6@1.75'), (4.6, 'death_fall')], 'step_grass*.8@.95'),
    bear=('step_heavy*.5', 'flesh_hit*.7@.8+roar_bear*.5@1.2', [(.8, 'roar_bear*.8@1.25'), (4.6, 'death_fall@.8+step_heavy*.7')], 'step_heavy*.4@1.1'), elk=('step_heavy*.45@1.25', 'flesh_hit*.7@.9+giant*.4@1.7', [(.8, 'giant*.6@1.8'), (4.6, 'death_fall@.85+step_heavy*.6')], 'step_heavy*.4@1.3'),
    dragon=('step_heavy*.6@.95+whirlwind*.2', 'claw_hit*.7@.8+roar_hydra*.5@1.35', [(.8, 'roar_hydra*.9@1.2'), (4.8, 'death_fall@.7+quake*.6@1.2')], 'whirlwind*.5@1.2'), hydra=('rolling*.35@1.4', 'snake_strike*.6@.8+flesh_hit*.6@.8', [(.8, 'roar_hydra@.9'), (4.6, 'death_fall@.75+quake*.5@1.3')], 'glide*.6@.7'),
    bonebig=('step_heavy*.5', 'bone_heavy', [(1, 'bone_heavy*.7'), (2.6, 'bones_fall@.85')], 'step_heavy*.4@1.1'), ghost=('glide*.4', 'ghost_hurt', [(1, 'ghost_death')], 'glide*.45@1.5'))
STRAW = 'straw*.4'                                              # соломенная мишень; в игре вместо неё звук того, в кого попали
PEAK = dict(melee_swing=130, miss_whoosh=90, lightning_strike=120, death_fall=180, buff=380, summon=750, glide=250, light_arrow=30)      # где в файле самый громкий момент, мс
VOL = dict(step_grass=.45, bow_draw=.55, arrow_flight=.5, melee_swing=.7, miss_whoosh=.6, bow_release=.8, arrow_impact=.8, sword_clash=.85, armor_hit=.85, blunt_hit=.85, flesh_hit=.85, shield_block=.8, roar_wolf=.9, coin_single=.85, chest_open=.9, death_fall=.8, ghost_undead=.8, heal=.8, poison=.75, fireball_cast=.85, ice_blizzard=.85, lightning_strike=.95)      # громкости из 6.2.0


def names(o):
    if isinstance(o, str): return {re.split(r'[*@]', p)[0] for p in o.split('+') if p}
    return set().union(*map(names, o.values() if isinstance(o, dict) else o)) if isinstance(o, (dict, list, tuple)) else set()


def heroes():
    """свои звуки обликов героев (hero/voices.py) и всё, что звучит в их способностях и критах"""
    import sys; sys.path[:0] = [str(HERE.parent / 'hero')]; import voices as h
    for i, v in h.V.items(): (SH if len(v) == 3 else W)[i] = v
    js = ''.join(f.read_text(encoding='utf8') for n in ('powers', 'critacts') for f in (HERE.parent / 'hero').glob(n + '*.js'))
    return [r for l in h.CRY.values() for _, r in l] + [q for a in re.findall(r"sing\(([^;{}]+)\)", js) + re.findall(r"RUNE=\{[^\n]+", js) for q in re.findall(r"'([^']+)'", a) if q.split('*')[0].split('@')[0].split('+')[0] in STOCK()]
def STOCK(): return {re.sub(r'_\d+$', '', p.stem) for p in [*(HERE / 'new').glob('*.wav'), *GAME.glob('*.ogg')]}


def files():
    """имя -> файлы с вариантами. Проверяет, что все звуки на месте"""
    out = {}; more = heroes(); used = names([W, SH, SS, BODY, STRAW, more] + [x['skill'] for x in U.values()])
    for n in sorted(used):
        if n == 'pop': n0 = 'wood_hit'; f = sorted((HERE / 'new').glob(n0 + '_*.wav'))[:1]
        else: f = [p for p in sorted((HERE / 'new').glob(n + '_*.wav')) + sorted(GAME.glob(n + '_*.ogg')) + sorted(GAME.glob(n + '.ogg')) + sorted((HERE / 'new').glob(n + '.wav')) if re.fullmatch(re.escape(n) + r'(_\d+)?', p.stem)]
        assert f, 'нет звука ' + n
        out[n] = f
    return out


def table():
    heroes()
    for i, x in U.items(): assert x['w'] in W or x['w'] in SH, i
    assert not set(SS) - set(U)
    return dict(weapon=W, shot=SH, skillshot=SS, body=BODY, units=U, straw=STRAW, peak=PEAK, vol=VOL)


if __name__ == '__main__':
    F = files(); t = table(); t['files'] = {n: ['new/' + p.name if p.suffix == '.wav' else 'game62/' + p.name for p in f] for n, f in F.items()}
    (HERE / 'sounds.json').write_text(json.dumps(t, ensure_ascii=False, indent=1), encoding='utf8')
    own = {p for f in F.values() for p in f if p.suffix == '.wav'}; free = [p.name for p in (HERE / 'new').glob('*.wav') if p not in own]
    print('бойцов', len(U), 'звуков', len(F), 'файлов', sum(map(len, F.values())), 'не используются:', free)
