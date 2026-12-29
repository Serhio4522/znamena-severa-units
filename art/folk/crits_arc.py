"""Критические удары ветки Лучника: луки и арбалеты. Поза собирается из обычного выстрела (crits_ske.shot), у каждого своё движение тела; что происходит у цели — в FX."""
import math
import engine, archers, anyone
from crits_ske import shot
from crits_col import ball
anyone.dress(archers, legs=False)
KICKS = {}      # второй обычный удар лучников — выстрел с натяжкой до упора, его делают страница и игра


def lit(f, x=70, y=40, m='amber', r=2.2):
    """на острие копится сила: до выстрела растёт огонёк"""
    def g(u):
        ks = f(u)
        for i, k in enumerate(ks):
            if 1 <= i < f.hit: k['extra'] = ball(x, y, r + 1.2 * i, m, 7, i * 23)
        return ks
    g.hit = f.hit; return g
def free(u):
    """Гадюка: вскидывает руки, и из-под плаща со всех сторон к врагу ползут змеи"""
    import bows; ks = [dict(k) for k in bows.attack(u, 'side')]; r = dict(ks[7]); out = []
    A = ((-3, 1, 0, 40, (16, 34)), (-7, 0, -2, 32, (12, 24)), (-10, -1, -5, 24, (9, 14)), (-11, -1, -6, 20, (8, 10)), (6, 3, 2, 60, (24, 40)), (9, 5, 4, 84, (40, 50)), (8, 4, 3, 86, (40, 50)), (4, 2, 1, 86, (26, 47)), (0, 0, 0, 86, u.off))
    for i, (l, b, y, q, o) in enumerate(A): out.append(dict(r, lean=l, bob=b, dy=y * .6, wa=q, hand=(54, 34 - (8 if i in (1, 2, 3) else 0)), off=o, loosed=int(2 <= i < 8), pose='attack', away=i in (2, 3), headx=-1 if i < 4 else 2, shot=0, hold=False, nock=False, mouth=int(3 <= i <= 6), f=i, t=i / 9, th=90, stride=.5 * (4 <= i <= 6)))
    out[4]['shot'] = 0; return out
free.hit = 4
def owlsend(u):
    """Егерь: опускает лук, вскидывает руку, и сова срывается у него с плеча на врага"""
    import bows; r = dict(bows.attack(u, 'side')[7]); out = []
    A = ((0, 1, 70, (52, 39), (13, 42)), (-3, 2, 50, (50, 42), (12, 34)), (-6, 1, 40, (49, 44), (13, 22)), (-7, 0, 36, (49, 44), (16, 12)), (6, 2, 34, (48, 44), (40, 24)), (8, 2, 34, (48, 44), (46, 28)), (6, 2, 38, (49, 43), (44, 30)), (3, 1, 54, (51, 41), (28, 38)), (0, 0, 74, (53, 38), (15, 43)))
    for i, (l, b, q, h, o) in enumerate(A): x = .06 * l; out.append(dict(r, lean=l, bob=b, dy=0, dx=l * .4, wa=q, hand=h, off=o, pose='attack', shot=0, hold=False, nock=False, mouth=int(2 <= i <= 5), f=i, t=i / 9, th=90, stride=.5 * (4 <= i <= 6), petp=(10 + l * .5, 22 + b * .5)))
    return out
owlsend.hit = 4

B = dict(
    luchnik=shot(bob=2, lean=-5), arbaletchik=shot(bob=6, lean=2, back=7), tyazhely_arbaletchik=shot(hold=2, bob=4, lean=3, back=13), snayper=shot(hold=3, bob=7, lean=3, back=6),
    osadnyy_strelok=lit(shot(hold=2, bob=5, lean=4, back=17), 74, 45), ballistariy=shot([0, 1, 2, 3, 4, 2, 3, 4, 5, 7], bob=3, lean=3, back=9), master_ballisty=lit(shot(hold=3, bob=7, lean=5, back=22), 80, 45, 'amber', 3.4),
    volny_strelok=shot(hold=1, dy=-12, lean=5, dx=4), lesnoy_strelok=shot(hold=1, dy=-9, dx=8, lean=9), lesnoy_ataman=shot(hold=2, bob=3, lean=-9, back=9), korol_lesa=lit(shot(hold=3, dy=-7, lean=-4), 67, 36, 'lime'),
    yadovity_strelok=lit(shot(hold=2, bob=5, lean=5), 66, 42, 'slime', 1.8), otravitel=lit(shot([0, 1, 2, 3, 4, 2, 3, 4, 5, 7], dx=2, lean=3), 66, 38, 'slime'), gadyuka=free, aspid=lit(shot(hold=3, dy=-5, lean=-7, back=8), 67, 37, 'ruby', 2.6),
    okhotnik=shot(hold=1, bob=5, lean=6), sledopyt=shot(hold=2, bob=8, lean=8), eger=owlsend, lovchiy=shot(hold=2, dx=-4, lean=-6, back=14), master_okhoty=shot(hold=3, bob=3, lean=-10, back=12))
MOVES = {i: (f, f.hit) for i, f in B.items()}

_ = lambda w, *k, **o: dict(w=w, k=[list(z) for z in k], **o)
FX = dict(
    luchnik=_(240, ['fx', 0, 'star_steel'], ['fx', 40, 'spark_gold', 1, 4, -8], ['fling', 0, 'nudge', 320], ['quake', 0, 4], ['snd', -260, 'bow_draw*.8@.8'], ['snd', 0, 'arrow_impact@.85+blunt_hit*.5'], shot=dict(fast=1.6, flat=1, trail='fff0b0'), size=.8, calm=1),
    arbaletchik=_(280, ['fx', 0, 'star_steel'], ['fx', 50, 'slash_steel', 1, 0, 0, .2], ['fx', 90, 'shards_stone'], ['fling', 0, 'back', 420], ['quake', 0, 6], ['snd', -300, 'crank*.7'], ['snd', 0, 'pierce+armor_break*.6'], shot=dict(big=1.4, fast=1.5, flat=1, trail='b4d8ff'), size=.85),
    tyazhely_arbaletchik=_(340, ['fx', 0, 'star_gold'], ['fx', 40, 'cross_steel'], ['fx', 90, 'shards_stone'], ['wave', 40, 'wave_dust'], ['fling', 0, 'back', 540], ['quake', 0, 11], ['snd', -340, 'crank@.8'], ['snd', 0, 'bolt_hit@.7+armor_break+stone_hit*.4'], shot=dict(big=1.8, fast=1.5, flat=1, trail='ffd866')),
    snayper=_(520, ['aim', -500], ['fx', 0, 'star_aqua'], ['fx', 40, 'slash_aqua', 1, 0, 0, .1], ['fx', 110, 'claws_aqua'], ['wave', 60, 'wave_ice'], ['fling', 0, 'lift', 520], ['quake', 0, 9], ['snd', -520, 'sense*.7@1.3'], ['snd', 0, 'snipe*.5+pierce@.9+light_hit*.7'], shot=dict(big=1.3, fast=3.2, flat=1, trail='7ce8f0')),
    osadnyy_strelok=_(380, ['fx', 0, 'burst'], ['fx', 0, 'star_fire'], ['fx', 80, 'shards_stone'], ['wave', 0, 'wave_dust'], ['fling', 0, 'trip', 620], ['wave', 560, 'wave_dust'], ['quake', 0, 12], ['snd', -400, 'crank@.7+chain*.5'], ['snd', 0, 'bolt_hit@.6+wood_hit@.7+quake*.5@1.3'], shot=dict(big=1.8, fast=1.4, flat=1, trail='ffc060')),
    ballistariy=_(400, ['more', 0, 1, 210], ['fx', 0, 'star_ice'], ['fx', 30, 'slash_steel', 1, 0, 0, .1], ['fx', 210, 'star_steel'], ['fx', 230, 'shards_glass'], ['fx', 250, 'cross_steel'], ['wave', 210, 'wave_dust'], ['fling', 0, 'nudge', 190], ['fling', 210, 'back', 560], ['quake', 0, 7], ['quake', 210, 14], ['snd', -420, 'crank@.66+chain*.5'], ['snd', 0, 'pierce@.8+armor_hit'], ['snd', 210, 'pierce@.66+armor_break+stone_hit*.6@.8'], shot=dict(big=1.6, fast=1.7, flat=1, trail='b4e8ff')),
    master_ballisty=_(560, ['fx', 0, 'burst'], ['fx', 0, 'star_gold'], ['fx', 60, 'cross_gold'], ['fx', 80, 'shards_stone'], ['fx', 150, 'shards_gold', -1], ['wave', 0, 'wave_gold'], ['wave', 90, 'wave_dust'], ['wave', 200, 'wave_dust'], ['fling', 0, 'trip', 780], ['wave', 720, 'wave_dust'], ['quake', 0, 26], ['snd', -560, 'crank@.55+giant*.3@1.2'], ['snd', 0, 'explosion_big@.8+pierce@.6+armor_break@.7'], ['snd', 720, 'quake*.6'], shot=dict(big=2.4, fast=1.9, flat=1, trail='ffd866')),
    volny_strelok=_(260, ['more', 0, 2, 90], ['fx', 0, 'star_steel', 1, -6, -4], ['fx', 90, 'star_steel', -1, 6, 4], ['fx', 180, 'star_gold'], ['fling', 0, 'nudge', 90], ['fling', 90, 'nudge', 90], ['fling', 180, 'back', 380], ['quake', 180, 5], ['snd', -260, 'bow_draw@1.2'], ['snd', 0, 'arrow_impact@1.1'], ['snd', 90, 'arrow_impact'], ['snd', 180, 'arrow_impact@.85+blunt_hit*.5'], shot=dict(fast=1.6, flat=1, trail='c8f07c'), size=.85),
    lesnoy_strelok=_(280, ['ghosts', -420, 380], ['fx', 0, 'slash_green'], ['fx', 70, 'slash_green', -1], ['fx', 90, 'star_steel'], ['fling', 0, 'spin', 420], ['quake', 0, 5], ['snd', -300, 'leaves*.9'], ['snd', 0, 'arrow_impact@.9+claw_hit*.7'], shot=dict(big=1.2, fast=2, flat=1, trail='a8e060'), size=.9),
    lesnoy_ataman=_(380, ['rain', 120, 7], ['fx', 0, 'star_gold'], ['fx', 200, 'star_steel', 1, -14, 4], ['fx', 330, 'star_steel', -1, 14, 2], ['fling', 0, 'nudge', 120], ['fling', 130, 'shiver', 420], ['quake', 0, 6], ['quake', 330, 9], ['snd', -400, 'hunt_horn*.8@.9'], ['snd', 0, 'arrow_impact@.7+pierce*.6'], ['snd', 130, 'arrow_impact+arrow_impact*.7@1.2'], ['snd', 280, 'arrow_impact*.9@.9'], ['snd', 400, 'arrow_impact*.8@1.1'], shot=dict(big=1.4, fast=1.5, flat=1, trail='ffe28a')),
    korol_lesa=_(520, ['act', 0], ['beast', 380, 'boevoy_los', -1], ['fx', 0, 'star_aqua'], ['fx', 380, 'claws_gold'], ['fx', 420, 'star_gold'], ['wave', 380, 'wave_dust'], ['fling', 0, 'shiver', 360], ['fling', 380, 'lift', 560], ['quake', 0, 7], ['quake', 380, 14], ['snd', -500, 'trees@.8+hunt_horn*.6'], ['snd', 0, 'arrow_impact@.8+trees'], ['snd', 380, 'blunt_hit@.7+claw_hit+stone_hit*.4'], shot=dict(big=1.6, fast=1.6, flat=1, trail='8cf0a0')),
    yadovity_strelok=_(320, ['fx', 0, 'venom'], ['fx', 60, 'star_viol'], ['fx', 140, 'gas'], ['fling', 0, 'shiver', 520], ['quake', 0, 5], ['snd', -320, 'potions*.9'], ['snd', 0, 'arrow_impact@.8+venom_splash'], shot=dict(big=1.4, fast=1.5, flat=1, trail='b8f060'), size=.9),
    otravitel=_(360, ['more', 0, 2, 120], ['fx', 0, 'shards_glass'], ['fx', 0, 'venom'], ['fx', 120, 'venom', -1, -12, 4], ['fx', 240, 'venom', 1, 12, 0], ['fx', 260, 'gas'], ['fx', 380, 'gas2', -1], ['fling', 0, 'nudge', 110], ['fling', 120, 'nudge', 110], ['fling', 240, 'drag', 620], ['quake', 240, 8], ['snd', -360, 'potions@.8'], ['snd', 0, 'pot_break+venom_splash'], ['snd', 120, 'venom_splash@1.2'], ['snd', 240, 'venom_splash@.8+flies*.5'], shot=dict(big=1.3, fast=1.5, trail='b8f060')),
    gadyuka=_(460, ['act', 0], ['fx', 0, 'venom'], ['fx', 160, 'venom', -1, -8, 6], ['fx', 330, 'gas', 1, 0, 6], ['fling', 0, 'shiver', 620], ['quake', 0, 7], ['snd', -560, 'rattle'], ['snd', -120, 'snake_lunge'], ['snd', 0, 'snake_bite'], ['snd', 110, 'snake_bite@1.2'], ['snd', 220, 'snake_bite@.85+venom_splash'], shot=dict(hide=1, fast=1.4)),
    aspid=_(460, ['fx', 0, 'star_red'], ['fx', 70, 'jaws_big'], ['fx', 220, 'claws_red'], ['fx', 240, 'soul_n', 1, 0, -16], ['wave', 200, 'wave_viol'], ['fling', 0, 'shiver', 200], ['fling', 200, 'drag', 620], ['quake', 200, 12], ['snd', -460, 'dark_magic+choirdark*.5'], ['snd', 0, 'curse_hit'], ['snd', 200, 'bite@.7+curse_hit@.8+flesh_hit'], shot=dict(big=1.7, fast=1.5, flat=1, trail='ff5a4a')),
    okhotnik=_(240, ['beast', 260, 'volk', -1], ['fx', 0, 'star_steel'], ['fx', 260, 'claws_red'], ['fling', 0, 'nudge', 220], ['fling', 260, 'back', 380], ['quake', 260, 5], ['snd', -260, 'hunt_horn*.8'], ['snd', 0, 'arrow_impact'], ['snd', 260, 'claws*.8+flesh_hit*.6'], shot=dict(fast=1.5, flat=1, trail='fff0b0'), size=.8),
    sledopyt=_(320, ['aim', -420], ['fx', 0, 'star_aqua', 1, 0, 18], ['fx', 50, 'slash_dust', 1, 0, 20], ['fx', 120, 'venom', 1, 0, 14], ['fling', 0, 'trip', 520], ['quake', 0, 5], ['snd', -420, 'sense*.8@1.2'], ['snd', 0, 'arrow_impact@.8+flesh_hit*.7+venom_splash*.4'], shot=dict(big=1.2, fast=1.7, flat=1, trail='7ce8f0'), size=.9),
    eger=_(360, ['act', 0], ['fx', 0, 'star_steel'], ['fx', 260, 'claws_aqua', 1, 0, -10], ['fx', 330, 'puff', 1, 0, -14], ['fling', 0, 'nudge', 220], ['fling', 260, 'spin', 460], ['quake', 260, 6], ['snd', -360, 'owl'], ['snd', 0, 'arrow_impact'], ['snd', 160, 'wings*.8'], ['snd', 260, 'claw_hit+flesh_hit*.6+owl*.5@1.2'], shot=dict(fast=1.6, flat=1, trail='d8f0ff'), size=.95),
    lovchiy=_(360, ['fx', 0, 'star_steel'], ['fx', 90, 'jaws', 1, 0, 14], ['fx', 170, 'claws_bone', 1, 0, 10], ['fling', 0, 'drag', 640], ['quake', 90, 7], ['snd', -360, 'chain@.9'], ['snd', 0, 'nail+chain'], ['snd', 90, 'trap@.9+flesh_hit*.6'], shot=dict(big=1.5, fast=1.5, flat=1, trail='ffb060')),
    master_okhoty=_(460, ['beast', 320, 'medved', -1], ['fx', 0, 'star_red'], ['fx', 320, 'claws_red'], ['fx', 380, 'claws_bone', -1], ['wave', 340, 'wave_dust'], ['fling', 0, 'back', 280], ['fling', 320, 'trip', 660], ['quake', 0, 7], ['quake', 320, 16], ['snd', -460, 'roar_bear'], ['snd', 0, 'pierce@.8'], ['snd', 320, 'claws+roar_bear*.7@1.1+flesh_hit'], shot=dict(big=1.7, fast=1.6, flat=1, trail='ff9060')))
