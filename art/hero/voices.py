"""Свой звук у каждого облика героя: обычный удар (V) и критический (CRY). Запись как в sound/sounds.py: 'имя*громкость@скорость+…'.
V: ближний бой — «взмах | попадание», стрелки и маги — «натяжение | выстрел | попадание». CRY: сдвиг от попадания в мс -> звук."""
V, CRY = {}, {}
def branch(b, text):
    for l in text.strip().splitlines():
        i, *p = [q.strip() for q in l.split('|')]; k = f'hero_{b}_{i}' if i != '-' else 'hero_' + b; c = p.pop(); V[k] = tuple(p); CRY[k] = []
        for z in filter(None, (q.strip() for q in c.split(';'))): t, r = z.split(' ', 1); CRY[k].append((int(t), r))
branch('mag', '''
- | sense*.3@1.2 | spell@.9+shine*.25@1.3 | light_hit*.6+fire_hit*.4@1.3 | -300 whirlwind*.4@1.2; 0 light_hit+shine*.5
prostranstvo | stone_hit*.35@1.3+dig*.5@1.2 | miss_whoosh@.75+dark_magic*.3@1.5 | stone_hit@.95+debris*.5 | -620 quake*.5@1.3+dig; 0 explosion_big*.6@.9+debris
portaly | dark_magic*.35@1.7 | glide*.8@1.5+zap*.3@.8 | light_hit*.5@.8+glide*.5@1.7 | -420 glide@.8+dark_magic*.5@1.3; 0 zap@.7+shine*.4
vrata | creak*.35@1.3 | dark_magic*.6@1.2+iron_*0 | bell_dark*.4@1.4+light_hit*.4@.7 | -560 creak@.8; 0 bell_dark*.7+dark_magic*.5
pov_prostranstva | sense*.4@.6 | dark_magic*.7@.9+harp*.25@.5 | zap*.6@.55+shine*.4@.7 | -620 dark_magic@.55+choirdark*.35@1.4; -20 slice@.6+pot_break*.7@.7+shine*.5@.6
glyby | rolling*.4@1.3 | miss_whoosh@.6 | stone_hit@.82+rolling*.3 | -500 rolling*.8@.8
sotryasatel | quake*.3@1.5 | melee_swing@.6+rolling*.3 | stone_hit@.75+quake*.35@1.2 | -200 rolling*.8@.7; 0 quake+stone_hit
rushitel_gor | rolling*.35@.7 | melee_swing@.5+dark_magic*.25@.6 | stone_hit@.6+explosion_big*.3@1.2 | -420 miss_whoosh@.4+rolling*.7@.6; 0 explosion_big@.65+quake
zemlya_hoz | dig*.5@.8 | miss_whoosh@.7+leaves*.4 | debris*.7+stone_hit*.7@1.1 | -340 dig@.7+quake*.6
tyagotenie | sense*.3@.5 | dark_magic*.6@.6 | blunt_hit*.8@.55+zap*.3@.5 | -500 blow_in*.8@.6+dark_magic@.5; 0 explosion_big*.7@.5+blunt_hit@.6
skovyvayushchiy | chain*.5@1.3 | chain*.8@1.1+miss_whoosh*.5 | chain+light_steel*.5@.8 | -240 chain@1.1; 0 trap*.8+chain; 200 chain*.7@.8
okovy | chain*.5@.8 | chain@.85+miss_whoosh*.6@.8 | armor_hit*.8@.75+chain | -420 chain@.7+rattle*.4@.7; 0 gong*.35@.6+trap@.7
stikhii | drip_*0+sense*.3 | glide*.7@1.6+fire_hit*.2@1.6 | splash*.5@1.3+stone_hit*.4@1.3 | 0 shine*.4
voda | splash*.3@1.5 | splash*.6@1.3+glide*.4 | splash*.9@1.1 | -330 splash@.8+glide; 0 splash@.9
lyod | frost_crack*.3@1.5 | ice_pierce*.7@1.2 | ice_hit@.95 | -430 ice_pierce@.9; 0 frost_crack+ice_hit*.6@.8
zima | ice_blizzard*.3@1.3 | ice_blizzard*.5@1.5+glide*.4 | frost_crack*.8+ice_hit*.5@.7 | -620 ice_blizzard@.9+howl*.2@.6; 0 frost_crack@.75
prilivy | harp*.25@1.2 | splash*.6@1.5+harp*.25 | splash*.8@1.3+heal*.2@1.4 | -360 splash@.75; -130 splash*.8
okean | splash*.35@.8 | splash*.7@.8+miss_whoosh*.6 | pierce*.6+splash*.9@.7 | -250 splash@.6+whirlwind*.4@.6; 0 splash@.7+blunt_hit*.6@.8
zemlya | zap*.25@1.3 | zap*.7@1.1+melee_swing*.4 | zap*.9+lightning_strike*.2@1.6 | -300 zap@1.2; -150 zap*.9; 0 lightning_strike*.6@1.3+zap
kamen | zap*.3@.9 | zap*.8@.9+miss_whoosh*.5 | zap@.8+lightning_strike*.25@1.5 | -240 miss_whoosh+zap; 0 lightning_strike*.7@1.2+zap@.8
zemletryaseniya | zap*.3@.7+quake*.15 | zap*.9@.75+quake*.3 | zap@.7+lightning_strike*.35@1.4 | -540 zap*.7@.7; 0 lightning_strike@1+quake*.6
golemy | whirlwind*.15@1.3 | zap*.6@1.2+glide*.4 | zap*.8@1.1 | -400 whirlwind*.4; 140 lightning_strike*.4@1.4
khran_gor | whirlwind*.3@.7+quake*.15 | zap*.8@.8+whirlwind*.4 | zap@.8+lightning_strike*.3@1.3 | -400 whirlwind@.6; 820 lightning_strike@.9+quake*.5
chernoknizhnik | heart*.5@1.2 | curse_shot*.7 | curse_hit*.8+flesh_hit*.4 | -260 heart+dark_magic*.5; 0 claw_hit+curse_hit
zhnets | ghost_shot*.35 | slice*.6@.8+ghost_shot*.5 | slice@.75+ghost_touch*.5 | 0 slice@.55+scream*.25@.8; 200 ghost_death*.5
provodnik | bell_dark*.3@1.8 | ghost_shot*.7@.8+chain*.2@1.6 | ghost_touch*.8@.8+bell_dark*.3@1.5 | -260 bell_dark*.6@1.3; 0 ghost_undead*.7
tot_svet | creak*.3@.7 | ghost_shot*.8@.65+choirdark*.2@1.2 | ghost_death*.6@.8+chain*.3 | -500 creak@.65+choirdark*.5; -200 chain@.8
poglotitel | blow_in*.4@1.3 | ghost_shot*.8@1.2 | bite*.6+ghost_touch*.6 | -430 scream*.4@1.2+ghost_shot; 220 drain*.6
sosud_bezdny | choirdark*.3@.6 | dark_magic*.7@.55+ghost_shot*.4@.6 | ghost_undead*.6@.7+zap*.3@.4 | -620 choirdark@.7; 0 scream*.4@.5+explosion_big*.5@.5
proklyatiya | paper*.5@.8 | curse_shot*.7@.85+paper*.4 | curse_hit*.8@.8+paper*.4 | -420 paper@.7+dark_magic*.5; 0 curse_hit+bell_dark*.4
lom_volya | heart*.5@.8 | dark_magic*.5@1.6+curse_shot*.5 | curse_hit*.7@1.2+heart*.7 | -400 heart; 0 drain+curse_hit@.7
pov_voli | string*.5@.7 | string*.8@.9+curse_shot*.4@.7 | curse_hit*.7@.65+string*.5 | -420 string@.6+puppet*.6; 130 blunt_hit@.8+string*.7@.5
sosud_demona | roar_bear*.25@.7 | fireball_cast*.6+roar_bear*.2 | claw_hit*.7@.8+fire_hit*.7 | -40 claws@.7+roar_bear*.7@.6; 60 fire_hit
voploshchenie | inferno*.25@.7 | fireball_cast*.8@.7+flap*.4@.7 | fire_hit@.7+explosion_big*.3@1.1 | -600 flap@.6+roar_bear*.7@.45; -40 explosion_big@.6+inferno; 120 roar_hydra*.5@.6
vremya | tick*.6 | tick*.8@.8+glide*.5@1.3 | tick@.7+light_hit*.5@.9 | 0 gong*.5@1.2+light_hit*.5
mgnoveniya | tick*.6@1.3 | tick*.7@1.3+harp*.3@1.2 | tick@1.2+harp*.35 | 0 harp*.6+tick; 260 tick@1.4+shine*.4
chasy | tick*.6@.6 | tick*.8@.6+gong*.2@1.5 | gong*.4@1.1+tick@.6 | 0 gong@.7
vspyat | tick*.5@.9+blow_in*.25 | blow_in*.5@1.4+tick*.6 | tick@.9+ghost_touch*.4@1.4 | 0 blow_in*.8+ghost_touch*.5
minuvshee | tick*.5@.5+choir*.15 | glide*.7@.7+tick*.7@.5 | gong*.35@.8+choir*.25@.8 | -160 blow_in@.7; 380 gong@.55+quake*.5
''')
branch('paladin', '''
- | melee_swing@.85 | sword_clash@.9+armor_hit*.5 | 0 slice+sword_clash@.8; 90 sword_clash@1.1
obet | melee_swing@.95 | sword_clash+bladering*.25 | 0 shield_block+armor_hit*.7
bastion | melee_swing@.72 | blunt_hit*.7@.9+armor_hit@.8 | -120 shield_plant; 0 shield_block@.75+armor_hit@.7
nepreklonny | melee_swing@.66+chain*.2 | blunt_hit@.72+armor_hit@.65 | 0 gong*.4@.8+armor_break
posledniy | melee_swing@.6 | bladering*.5@.7+armor_hit@.75 | -420 choir*.5@.8; 0 shield_block@.6+gong*.5@.7
styag | miss_whoosh+flap*.4@1.3 | stab+armor_hit*.4 | -220 flap+hunt_horn*.4; 0 shield_plant+stab
znamya | miss_whoosh@.85+flap*.5 | stab@.85+armor_hit*.6@.9 | -360 hunt_horn*.7; -40 flap@.8+shield_plant@.8+gong*.3
zastupnik | miss_whoosh@1.1 | stab@1.1+shield_block*.35@1.2 | 0 stab+shield_block*.7
brat | melee_swing@.9+slice*.2 | sword_clash@1.06+shield_block*.3 | 0 shield_block+sword_clash*.7@1.2
otets | melee_swing@.75+slice*.3@.8 | slice*.7@.7+sword_clash@.8 | -300 choir*.4@.75; 0 slice@.6+explosion_big*.3@1.2; 100 sword_clash; 220 sword_clash@1.1
mstitel | slice*.6@.9 | slice*.8+flesh_hit*.5 | -420 heart; 0 slice@.8+sword_clash@.85
desnitsa | melee_swing@.68+fire_hit*.2@1.4 | slice*.7@.65+fire_hit*.4@1.2 | -120 choir*.4@.6; 0 lightning_strike*.6@.9+slice@.6
svet | melee_swing@1.05+light_arrow*.3 | light_hit*.7+sword_clash*.6 | -40 choir*.4@1.2+light_hit; 0 slice
vrachuyushchiy | melee_swing*.8+shine*.2 | blunt_hit*.7+heal*.25@1.3 | 0 light_hit+heal*.6
zhizn | miss_whoosh*.9+leaves*.3 | light_hit*.5@1.2+leaves*.5+blunt_hit*.5 | 0 slice+leaves*.7; 540 heal*.8
voskresenie | melee_swing*.8@.9+choir*.15 | light_hit*.7@.85+blunt_hit*.6 | -1180 choir@1.05+flap*.6; -260 choir*.7@1.2; 0 light_hit@.7+blunt_hit*.6
svetoch | miss_whoosh+fire_hit*.2@1.5 | light_hit*.8@1.1+fire_hit*.4@1.4 | -300 light_arrow@.8; 0 light_hit+fire_hit*.6
solntse | miss_whoosh@.8+fireball_cast*.25@1.4 | stab*.8@.9+light_hit*.6@.8+fire_hit*.3 | -620 choir*.8@.9; -80 light_arrow@.6+fire_hit; 0 fire_hit@.8
svetonosets | melee_swing@1.1+shine*.25 | light_steel+light_hit*.5 | 0 light_hit+slice; 90 slice@1.2
zarya | slice*.5@1.1+shine*.3 | slice*.7@1.1+fire_hit*.35@1.4 | -80 harp*.6; 0 slice@.9+fire_hit*.7
rassvet | melee_swing@.78+harp*.2@.8 | slice*.7@.85+light_hit*.7@.75 | -560 choir*.7@.95; -60 light_hit@.7; 0 gong*.3@1.2+slice@.7
nechist | melee_swing@.92+fire_hit*.2 | sword_clash*.9+fire_hit*.5@1.1 | -80 fire_hit; 0 slice@.85+scream*.2@1.4
gnev_nebes | melee_swing@.62 | blunt_hit@.8+lightning_strike*.35@1.3 | -60 lightning_strike; 0 explosion_big*.7+blunt_hit@.7
kara | melee_swing@.88+slice*.25 | slice*.7@.95+armor_hit*.5 | 0 slice@.9; 90 armor_break*.7
sokrushitel | melee_swing@.6 | armor_break*.6+blunt_hit@.8 | 0 armor_break+blunt_hit@.6
rassekayushchiy | slice*.6@.75+melee_swing*.6 | slice@.8+armor_hit*.4 | -120 whirlwind*.6; 0 slice@.6+flesh_hit
vikhr | miss_whoosh@.65+whirlwind*.3 | slice@.7+armor_break*.4 | -140 whirlwind; 0 slice@.6+armor_break*.5; 160 sword_clash@.7; 260 slice@.65
vershitel | melee_swing@.58+bladering*.2 | blunt_hit*.8@.75+bladering*.4@.8 | 0 blunt_hit; 190 slice@.55
pravosudie | melee_swing@.7+bladering*.3@.8 | bladering*.7@.75+sword_clash*.6@.8 | 0 bladering@1.1; 90 bladering; 200 bladering@.6+explosion_big*.4
natisk | miss_whoosh@.95+step_heavy*.4 | stab@.95+wood_hit*.5 | -260 step_heavy; 0 stab@.8+armor_hit
stroy | miss_whoosh@.75+step_heavy*.4@.8 | stab@.75+pierce*.6 | -260 step_heavy@.8; 0 pierce+stab@.65; 90 armor_break*.6
burya | miss_whoosh@.7+ice_blizzard*.2@1.4 | stab*.8@.85+ice_hit*.5 | -300 ice_blizzard*.8; 0 stab@.7+frost_crack
poedinshchik | miss_whoosh@1.15+step_heavy*.3 | stab@1.1+wood_hit*.4 | -260 step_heavy*.8@1.1; 0 stab@1.05+armor_hit*.6; 170 stab@.9+armor_break*.5
nepobezhdyonny | miss_whoosh@.85+step_heavy*.4 | stab@.85+gold_hit*.3 | -420 hunt_horn*.4@1.2; 0 stab@.7+armor_break*.7
''')
branch('luchnik', '''
- | bow_draw | bow_release+arrow_flight*.3 | arrow_impact | -420 bow_draw*.8@.8; 0 arrow_impact@.8+pierce*.4
metkiy_glaz | bow_draw@1.05 | bow_release@1.05+arrow_flight*.4@1.1 | arrow_impact@1.1+light_steel*.2 | -420 bow_draw@.75; 0 pierce+arrow_impact
dalniy | bow_draw@.8 | bow_release@.85+arrow_flight*.7@.8 | arrow_impact@.85 | -400 bow_release@.75+arrow_flight@.7; 0 pierce@.8+blunt_hit*.5
golovy | bow_draw@.9+chain*.15 | bow_release@.92 | arrow_impact*.9+flesh_hit*.5 | -560 bell_dark*.4; 0 flesh_hit@.8+pierce
oko | bow_draw*.8@.9+sense*.3@1.3 | bow_release*.8+shine*.3@.8 | arrow_impact*.7+ice_hit*.4@1.3 | -500 sense@.8; 0 light_arrow@.7+ice_pierce
naskvoz | bow_draw@.78+crank*.2 | bow_release@.78+snipe*.3 | pierce*.9+arrow_impact*.6 | -20 snipe*.8; 0 pierce@.75+armor_break*.6
sudba | bow_draw*.8+harp*.2 | bow_release*.8+harp*.3@1.2 | arrow_impact*.8+bell_dark*.2@2 | -560 harp@.8; -100 triple_shot*.8; 20 gong*.4@1.3
svyazuyushchiy | bow_draw*.8+string*.3 | bow_release+string*.5 | arrow_impact*.7+trap*.4 | 0 trap+string; 240 string@.7
bystraya | bow_draw*.7@1.3 | twin_shot*.8@1.1 | arrow_impact@1.2 | -30 twin_shot; 250 arrow_impact@1.2
skorostrel | bow_draw*.6@1.5 | bow_release*.8@1.3 | arrow_impact*.9@1.35 | 0 arrow_impact@1.2; 166 arrow_impact@1.3; 332 arrow_impact@1.2; 498 arrow_impact
groza | bow_draw@.85+zap*.15 | bow_release*.9+zap*.35@1.2 | arrow_impact*.8+lightning_strike*.25@1.5 | -400 triple_shot; -40 lightning_strike; 60 triple_shot@.8+arrow_impact
steregushchiy | bow_draw*.8@.95 | bow_release@.95+trap*.15@1.4 | arrow_impact@.95+blunt_hit*.3 | -500 sense*.6; 0 arrow_impact@.75+trap*.6
nacheku | bow_draw*.8@1.15 | bow_release*.9@1.12+miss_whoosh*.4 | arrow_impact*.9@1.05+light_steel*.3 | -420 miss_whoosh@.8; 0 arrow_impact+light_steel*.7
lesnoy | bow_draw*.8+leaves*.25 | bow_release*.8+leaves*.4 | arrow_impact*.8+trees*.3 | -320 leaves; 0 thorns+arrow_impact
dymnyy | bow_draw*.6+poof*.2 | poof*.4+bow_release*.7 | arrow_impact*.9@.9+poof*.25 | -540 poof; 0 arrow_impact@.85+poof*.6@.8
nevidimyy | sense*.25@1.5 | bow_release*.45@1.15 | arrow_impact*.8@1.1+slice*.35@1.3 | -500 sense*.5@1.4; 0 slice@1.1+flesh_hit
prizrak_chashchi | bow_draw*.6+ghost_shot*.2 | ghost_shot*.5+bow_release*.6 | arrow_impact*.7+ghost_touch*.5 | -450 owl*.8; 0 ghost_touch+arrow_impact
lis | bow_draw*.8@1.2+squeak*.1 | bow_release@1.18+arrow_flight*.4@1.4 | arrow_impact@1.15+wood_hit*.3@1.4 | -400 miss_whoosh@1.2; 0 wood_hit@1.3; 280 arrow_impact+flesh_hit*.6
tuman | bow_draw*.7@.8+blow_in*.15 | bow_release*.7@.88+glide*.5 | arrow_impact*.8@.88+glide*.4 | -520 blow_in*.7+owl*.4@.7; 0 triple_shot; 140 arrow_impact@.8
drug_zverey | bow_draw*.8@1.1 | bow_release*.9@1.08 | arrow_impact*.9@1.08+claw_hit*.3 | 60 claw_hit
volchiy | bow_draw*.8@.9+roar_wolf*.12 | bow_release@.94 | arrow_impact@.92+bite*.35 | 0 bite+roar_wolf*.6
staya | bow_draw*.8@.85+howl*.1 | bow_release@.88+arrow_flight*.4 | arrow_impact@.88+bite*.4@.9 | 0 bite+roar_wolf*.7; 190 bite@.85+roar_wolf*.7@.8
sokoly | bow_draw*.8+wings*.2 | bow_release@1.02+wings*.35@1.3 | arrow_impact+claws*.25@1.3 | 60 claws*.7; 260 claws*.7@1.2
nebo | bow_draw*.9@.82+flap*.25 | bow_release@.86+flap*.5 | arrow_impact@.86+claws*.35 | -420 hawk@.7; 0 claws+flap@.7; 520 blunt_hit@.8
zacharovannyy | bow_draw*.7+sense*.3 | bow_release*.7+spell*.45@1.2 | arrow_impact*.6+light_hit*.5@1.2 | -500 spell@.8; 0 fire_hit*.7; 80 ice_hit*.7; 160 light_hit
ognennyy | bow_draw*.8+fire_hit*.12@1.5 | bow_release*.8+fireball_cast*.45@1.4 | arrow_impact*.7+fire_hit*.7@1.1 | -150 fireball_cast; 0 fire_hit@.8+inferno*.5
podryvnik | crank*.3@1.2+bow_draw*.6 | bow_release*.8@.9+fireworks*.25@1.6 | explosion_big*.4@1.6+arrow_impact*.5 | -300 fireworks*.4@1.3; 0 explosion_big; 120 explosion_big*.6@1.3
zvyozdy | bow_draw*.7+harp*.25@1.4 | bow_release*.7+light_arrow*.5@1.2 | light_hit*.6@1.3+arrow_impact*.6 | -430 light_arrow; 0 explosion_big*.7@.9+shine
feniks | bow_draw*.8+flap*.2@1.3 | fireball_cast*.5@1.2+bow_release*.7 | fire_hit*.8+arrow_impact*.5 | 0 fire_hit@.85+explosion_big*.4
krylya | bow_draw*.8@.85+flap*.35 | fireball_cast*.6+flap*.6 | fire_hit@.85+explosion_big*.2@1.4 | 0 explosion_big*.8@.8+inferno*.7
lunnyy | bow_draw*.6+harp*.25 | bow_release*.6+harp*.4 | arrow_impact*.6+shine*.35@1.2 | -500 harp; 0 light_hit@1.2+shine
ledyanoy | bow_draw*.8+frost_crack*.15@1.5 | bow_release*.8+ice_pierce*.4 | ice_hit*.8+arrow_impact*.5 | 0 frost_crack+ice_pierce
dyhanie_luny | bow_draw*.6@.85+harp*.25@.7 | ice_blizzard*.25@1.6+bow_release*.6+harp*.3@.7 | ice_hit*.6@1.2+harp*.3@.8 | -540 choir*.4@1.3; -240 ice_blizzard; 0 frost_crack+harp*.6@.7
tkach | string*.35@1.3+harp*.2@1.5 | string*.7@1.2+bow_release*.5 | arrow_impact*.5+harp*.45@1.3 | -420 string@.8+harp; 0 string@1.2+light_hit*.6
''')
branch('skelet', '''
- | melee_swing*.9@.95 | bone_hit*.6+light_steel*.6@.85 | 0 slice@.9+bone_hit; 90 sword_clash*.7
mechnik | melee_swing@.92+rattle*.1 | light_steel*.8@.8+bone_hit*.6 | 0 slice@.85; 90 sword_clash@.9+rattle*.4
stuzha | melee_swing@.95+frost_crack*.12 | ice_hit*.8+light_steel*.4 | 0 slice+ice_hit; 60 frost_crack*.8
sklep | melee_swing@.75 | stone_hit*.7@.9+sword_clash*.5@.7 | -220 stone_hit@.7; -40 ghost_undead*.8+dig; 0 slice@.7
merzlota | melee_swing@.68+ice_blizzard*.2 | frost_crack*.7+ice_hit*.7@.8 | -300 ice_blizzard*.7; 0 ice_hit@.7+slice@.7; 60 frost_crack@.7
iney | miss_whoosh+ice_pierce*.3 | ice_pierce*.8+ice_hit*.4@1.2 | 0 ice_pierce@.8+frost_crack
vechnyy_holod | melee_swing@.62+choirdark*.15 | ice_hit*.8@.65+frost_crack*.4@.8 | -330 choirdark*.6+ice_blizzard*.6; 0 frost_crack@.65; 120 frost_crack+howl*.3@.5
pyushchiy | slice*.5@1.1 | stab*.8+drain*.25@1.3 | 0 stab@.9+flesh_hit; 180 drink
krov_knyaz | slice*.5@.95+heart*.25 | slice*.7+drain*.3 | -480 flap+screech*.4@1.3; 60 bite; 200 drink*.7
nenasytnyy | melee_swing@.72+heart*.4 | flesh_hit*.8@.75+drain*.5@.8 | -300 heart@.8; 0 stab@.75+flesh_hit@.7; 200 drink@.8; 520 laugh*.4@.6
kosar | slice*.6@.65 | slice@.7+flesh_hit*.4 | 0 slice@.65; 150 slice@.75+flesh_hit
smert | slice*.6@.5+ghost_shot*.25@.7 | slice@.55+bell_dark*.3 | -350 bell_dark; 0 slice@.5; 120 slice@.6; 240 slice@.45+choirdark*.5
budyashchiy | melee_swing@.88 | bone_heavy*.7@1.1+ghost_touch*.35 | -200 bones_rise; 0 bone_hit+dig*.7
polkovodets | melee_swing@.8+chain*.2 | sword_clash*.8@.78+bone_hit*.4 | -120 triple_shot@.7; 0 pierce+armor_hit*.7
druzhina | miss_whoosh@.85+flap*.3@.8 | stab*.8@.8+bone_hit*.5@.85 | -340 bones_rise+hunt_horn*.3@.7; 0 sword_clash@.9; 130 bone_heavy+slice*.6
korol | melee_swing@.65+choirdark*.12@1.3 | bladering*.5@.65+bone_heavy*.6@.8 | -480 choirdark*.6; 0 bite; 60 bone_heavy@.7+gong*.3@.6
sobiratel | melee_swing*.8+rattle*.35 | bones_fall*.5@1.2+bone_heavy*.6 | -200 rattle; 0 bones_fall+bone_heavy
drakon | melee_swing@.62+flap*.25@.7 | bone_heavy*.8@.72+roar_hydra*.15@.8 | -640 flap@.6; 0 fire_hit@.6+ghost_undead*.5
nosyashchiy | miss_whoosh@.9+rattle*.3+step_heavy*.3 | stab@.88+bone_hit*.5 | -260 step_heavy+rattle*.5; 0 stab@.75+bone_heavy
kurgan | miss_whoosh@.78+rattle*.3@.8 | stab@.76+bone_heavy*.4 | -260 step_heavy@.8+rattle*.6; 0 pierce@.8+stab@.65; 90 bone_heavy*.7@.7
krepost | miss_whoosh@.7+ice_blizzard*.15@1.3 | stab*.9@.72+bone_heavy*.4 | -420 hunt_horn*.5@.7; 0 stab@.62+armor_break*.6
yozh | slice*.5@.75+ghost_shot*.2@.7 | slice*.8@.8+flesh_hit*.4 | -340 choirdark*.4@.8; 0 slice@.6+flesh_hit@.8
oskolki | slice*.5@.62+ghost_shot*.3@.6 | slice*.8@.66+bell_dark*.2 | -420 scream*.3@.5; 0 slice@.52+bell_dark*.6; 90 step_heavy@.7
knyaz | melee_swing*.9@.86+curse_shot*.2 | bone_hit*.6+curse_hit*.4 | -140 curse_shot; 0 curse_hit+bell_dark*.4
uzhas | melee_swing*.8@.7+ghost_shot*.3@.6 | slice*.6@.7+ghost_boo*.3@.7 | -460 choirdark*.7@.8; 0 claws@.8+scream*.3@.5
vopyashchiy | miss_whoosh@.8+screech*.15 | bone_hit*.7+screech*.3@1.2 | -320 hunt_horn*.5@.5+scream; 0 screech
koshmar | slice*.5@.6+choirdark*.12@1.6 | claw_hit*.8@.75+ghost_undead*.25 | -320 ghost_undead@.6; 0 claws@.6+scream*.4@.6
vzglyad | melee_swing*.8@.9+sense*.2@.6 | bone_hit*.6@.9+zap*.35@.6 | -160 zap@.45+sense@.5; 0 curse_hit@.8
kamen_vzor | miss_whoosh@.75 | stab*.8@.72+stone_hit*.5@1.1 | -200 sense*.8@.5; 0 stab@.7; 60 stone_hit@.8+debris*.6
pokoy | melee_swing@1.02 | wood_hit*.5+bone_hit*.6+light_steel*.4 | -240 wood_hit@.8; 0 slice+bone_hit
vechnyy_knyaz | slice*.5+ghost_shot*.3 | slice*.7@.9+ghost_touch*.5@.9 | 0 slice@.8; 90 slice@.95; 180 slice@.7+ghost_death*.4
ne_umiraet | melee_swing@.66+fire_hit*.2@.7 | slice*.7@.6+fire_hit*.4@.7 | -600 fireball_cast*.7@.6+bones_rise*.7; 0 slice@.5+explosion_big*.5@.7
cherep | melee_swing*.8+teeth*.3 | bone_hit*.8+teeth*.5 | -300 laugh*.5@.7; 340 miss_whoosh
hor | melee_swing@.74+choirdark*.15@1.4 | bone_heavy*.6+choirdark*.3@1.5 | -520 choirdark@1.1; 0 scream*.4+teeth; 200 choirdark*.8@.9
''')
import re
for k, v in V.items(): V[k] = tuple(re.sub(r'\+?\w+_\*0\+?', '', r) for r in v)
