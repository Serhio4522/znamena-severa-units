"""Критические и вторые удары ветки Скелета. Позы как в crits_pa.py. Лучники бьют вторым ударом с сильным натяжением (это умеет страница), крит у каждого свой."""
import math
import engine, rig, skeletons, anyone, bows, fire
from crits_pa import K, mix, back, STAND, WIDE, LUNGE, KNEEL, TUCK, FLY, RUN, RUN2, CROUCH, LEGUP
from crits_op import two, rays, dirt, done
from crits_two import boot, butt, shove, fist, backhand, ram, P
from crits_col import ball, ringed, many, H, S, end
from kit import d
anyone.dress(skeletons, legs=False)
INK = skeletons.K


def skelet(u):
    """сам падает от своего замаха, но кость прилетает точно в лоб"""
    w = K(u, **H(35, 2, -50), off=(8, 30), away=True, behind=True, lean=-16, dx=-4, feet=((15, 57, 0), (45, 54, -20)), mouth=1)
    return end(u, [K(u, **H(44, 22, -14), away=True, lean=-6), dict(w, lean=-11), w, K(u, **H(52, 10, 38), away=True, lean=4, dx=5, dy=-6, feet=TUCK, mouth=1), K(u, **H(58, 42, 112), off=(6, 30), lean=25, dx=14, bob=4, feet=LUNGE, mouth=1, arcs=[S('bone', -70, 108, 44, 14)]), K(u, **H(56, 47, 128), off=(8, 36), lean=30, dx=14, bob=8, feet=KNEEL), K(u, **H(52, 45, 70), lean=12, dx=8, bob=4, feet=WIDE)], 4)
def skelet_voin(u):
    """щитом вверх, мечом под рёбра"""
    w = K(u, **H(30, 47, 118), off=(46, 22), behind=True, lean=6, dx=4, bob=3, feet=WIDE)
    return end(u, [K(u, **H(38, 46, 60), off=(34, 38), lean=2, bob=2), dict(w, off=(42, 32)), w, K(u, **H(30, 47, 112), off=(56, 16), behind=True, lean=9, dx=8, dy=-2, feet=RUN, mouth=1, extra=rays(66, 12, 'glow', 4, 11, 8)), K(u, **H(60, 40, 84), off=(20, 24), lean=17, dx=14, bob=3, feet=LUNGE, mouth=1, smear='line'), K(u, **H(60, 40, 84), off=(16, 28), lean=18, dx=15, bob=3, feet=LUNGE), K(u, **H(50, 42, 30), lean=5, dx=6, feet=WIDE)], 4)
def kostyanoy_latnik(u):
    """разбегается и рубит с прыжка всем весом костяных лат"""
    w = K(u, **H(42, 2, -34), off=(9, 30), away=True, behind=True, lean=-10, dx=2, dy=-9, feet=TUCK, mouth=1)
    return end(u, [K(u, **H(47, 34, -10), lean=7, bob=3, feet=CROUCH), dict(w, dy=-4, dx=0), w, dict(w, dy=-14, dx=6, lean=-4), K(u, **H(59, 43, 110), off=(7, 34), lean=21, dx=15, bob=6, feet=LUNGE, mouth=1, arcs=[S('bone', -80, 106, 50, 15)], extra=dirt(90)), K(u, **H(58, 46, 118), off=(8, 38), lean=20, dx=14, bob=7, feet=LUNGE), K(u, **H(51, 42, 40), lean=6, dx=6, bob=2, feet=WIDE)], 4)
def kostyanoy_strazh(u):
    """упёр щит в землю, крутнул копьё над головой и вогнал его поверх щита"""
    r = lambda q: K(u, **H(46, 4, q), off=(16, 44), away=True, lean=-3, bob=2, feet=WIDE)
    w = dict(r(84), lean=-8, dx=-4, hand=(34, 12))
    return end(u, [r(-60), dict(r(-250), arcs=[('teal', 46, 4, 40, -200, -70, 9)]), dict(r(-420), arcs=[('teal', 46, 4, 40, -390, -260, 9)]), dict(w, mouth=1), dict(w, dx=-6, lean=-11, mouth=1), K(u, **H(60, 34, 100), off=(20, 42), lean=17, dx=6, bob=3, feet=LUNGE, mouth=1, smear='line', extra=rays(100, 42, 'teal', 5, 16, 9)), K(u, **H(59, 35, 101), off=(18, 42), lean=16, dx=6, bob=3, feet=LUNGE), K(u, **H(50, 41, 40), lean=5, dx=5, feet=WIDE)], 5)
def vechny_strazh(u):
    """закрылся щитом, отвёл копьё до упора, клинок разгорелся; рывок и укол на всю длину, потом поднял врага на острие"""
    lit = lambda x, y, r, R: rays(x, y, 'aqua', r, R, 8)
    w = K(u, **H(24, 38, 94), off=(33, 40), behind=True, lean=-13, dx=-8, bob=4, feet=((10, 58, 0), (43, 58, 0)))
    return end(u, [K(u, **H(38, 40, 70), off=(22, 40), lean=-4, bob=2, feet=WIDE), dict(w, lean=-9, dx=-5), w, dict(w, lean=-15, dx=-10, mouth=1, extra=lit(72, 34, 4, 13)), K(u, **H(46, 37, 95), off=(20, 40), lean=8, dx=6, bob=2, feet=RUN, mouth=1, smear='line'),
                   K(u, **H(52, 38, 95), off=(8, 40), lean=19, dx=9, bob=5, feet=LUNGE, mouth=1, smear='line', extra=many(lit(98, 42, 5, 16), lambda a, p, u: [a.l('aqua', 3 + (i == 0), 2.4 - .5 * abs(i), 66, 40 + i * 7, 96, 41 + i * 3.4) for i in (-1, 0, 1)])),
                   K(u, **H(55, 38, 95), off=(8, 40), lean=19, dx=9, bob=5, feet=LUNGE, mouth=1), K(u, **H(56, 24, 42), off=(9, 41), away=True, lean=2, dx=11, feet=WIDE, mouth=1, arcs=[S('aqua', 96, 40, 60, 11)])], 5)
def rytsar_smerti(u):
    """меч волочится по земле и вспарывает врага снизу вверх, потом падает сверху"""
    w = K(u, **two((26, 47), 214), behind=True, lean=13, dx=-4, bob=5, feet=((12, 58, 0), (44, 58, 0)))
    return end(u, [K(u, **two((36, 47), 150), lean=6, bob=3), dict(w, lean=10), w, K(u, **two((54, 24), 40), away=True, lean=-4, dx=8, feet=LUNGE, mouth=1, arcs=[S('ruby', 215, 42, 54, 14)]), K(u, **two((46, 2), -26), away=True, behind=True, lean=-9, dx=10, dy=-3, feet=TUCK, mouth=1), K(u, **two((57, 43), 114), lean=22, dx=9, bob=6, feet=LUNGE, mouth=1, arcs=[S('ruby', -80, 110, 56, 18)], extra=dirt(90)), K(u, **two((56, 45), 118), lean=20, dx=9, bob=6, feet=LUNGE), K(u, **two((50, 42), 50), lean=7, dx=8, bob=2, feet=WIDE)], 5)
def povelitel_uzhasa(u):
    """раздул душу в ладони до потолка и скосил врага, пока тот на неё смотрит"""
    so = lambda s: lambda a, p, u: fire.fire(a, p.off[0], p.off[1] - 2, 16 * s, 26 * s, p.f / 7, 'viol', 2, arch=.8, cup=True)
    w = K(u, **H(52, 22, -14), off=(12, 18), away=True, lean=-7, bob=1, feet=WIDE, mouth=1, extra=so(1.7))
    return end(u, [K(u, **H(50, 32, -4), off=(10, 30), extra=so(1.1)), dict(w, extra=so(1.4)), w, K(u, **H(33, 10, -80), off=(12, 26), away=True, behind=True, lean=-13, dx=-3, feet=WIDE, mouth=1, extra=so(1.2)), K(u, **H(60, 36, 98), off=(6, 30), lean=17, dx=14, bob=4, feet=LUNGE, mouth=1, arcs=[S('viol', -60, 96, 56, 19), S('viol', -20, 84, 42, 8)]), K(u, **H(52, 47, 150), off=(8, 34), lean=16, dx=13, bob=5, feet=LUNGE, arcs=[S('viol', 60, 148, 54, 10)]), K(u, **H(50, 42, 50), lean=5, dx=6, feet=WIDE)], 4)


def shot(seq=None, hold=2, **m):
    """крит лучника: тот же лук, но тетива до уха, и тело помогает (dx, dy, bob, lean; back — отдача)"""
    def f(u):
        ks = bows.attack(u, 'side'); s = seq or ([0, 1, 2] + [3] * (1 + hold) + [4, 5, 6, 7])[-10:]; n = len(s); a = s.index(4); out = []; b = m.get('back', 0)
        for i, j in enumerate(s):
            q = dict(ks[j]); k = min(1, (i + 1) / a) if i <= a else max(0, 1 - (i - a) / (n - 1 - a)); z = b * k if i > a else 0
            q.update(f=i, t=i / 9, dx=q['dx'] + m.get('dx', 0) * k - z, dy=q['dy'] + m.get('dy', 0) * math.sin(math.pi / 2 * k), bob=q['bob'] + m.get('bob', 0) * k, lean=q['lean'] + m.get('lean', 0) * k - z * .5)
            if m.get('sheer') and 0 < i < a: q['sheer'] = m['sheer']
            if m.get('glow') and 1 < i <= a: q['extra'] = ball(76, 34, 2 + 2.2 * (i - 1), m['glow'], 6, i * 17)
            out.append(q)
        return out
    f.hit = (seq or ([0, 1, 2] + [3] * (1 + hold) + [4, 5, 6, 7])[-10:]).index(4); return f


# ---------------------------------------------------------------- големы: у каждого крит всей тушей
def gruda(u):
    """оторвал собственную голову и швырнул ею... то есть боднул с разгона"""
    w = K(u, hand=(44, 50), off=(8, 48), lean=-17, dx=-7, bob=4, headx=-5, feet=((14, 58, 0), (44, 57, 0)))
    return end(u, [K(u, lean=-7, bob=3), dict(w, lean=-13), w, K(u, hand=(38, 38), off=(6, 34), lean=12, dx=6, dy=-6, headx=4, feet=RUN, mouth=1), K(u, hand=(40, 46), off=(4, 36), lean=33, dx=19, bob=4, headx=8, feet=LUNGE, mouth=1, extra=rays(88, 34, 'bone', 5, 18, 10)), K(u, hand=(41, 47), off=(5, 38), lean=30, dx=18, bob=4, headx=7, feet=LUNGE), K(u, lean=8, dx=8, bob=2, feet=WIDE)], 4)
def golem(u):
    """подпрыгнул и приземлился кулаком"""
    w = K(u, hand=(46, 0), off=(6, 30), away=True, lean=-12, dx=2, dy=-12, feet=TUCK, mouth=1)
    return end(u, [K(u, hand=(48, 46), off=(12, 50), bob=6, lean=6, feet=CROUCH), dict(w, dy=-6, dx=0), w, dict(w, dy=-19, dx=8, lean=-3), K(u, hand=(64, 50), off=(4, 34), lean=23, dx=15, bob=8, feet=LUNGE, mouth=1, arcs=[S('bone', -70, 100, 44, 18)], extra=dirt(92, 9, 20)), K(u, hand=(63, 52), off=(6, 38), lean=22, dx=14, bob=8, feet=LUNGE), K(u, hand=(54, 46), lean=7, dx=7, bob=3, feet=WIDE)], 4)
def koloss(u):
    """поднял врага на рога и встряхнул"""
    w = K(u, hand=(52, 52), off=(6, 54), lean=24, dx=-6, bob=7, headx=4, feet=((10, 58, 0), (42, 58, 0)))
    return end(u, [K(u, hand=(52, 48), off=(8, 50), lean=12, bob=4), dict(w, lean=20), w, K(u, hand=(46, 44), off=(4, 42), lean=31, dx=8, bob=5, headx=7, feet=RUN, mouth=1), K(u, hand=(44, 46), off=(3, 40), lean=30, dx=18, bob=5, headx=8, feet=LUNGE, mouth=1, extra=rays(94, 40, 'flame', 5, 18, 10)), K(u, hand=(56, 26), off=(6, 28), lean=-13, dx=15, bob=-1, feet=WIDE, mouth=1), K(u, hand=(56, 24), off=(6, 26), lean=-17, dx=14, bob=-1, feet=WIDE, mouth=1), K(u, lean=2, dx=7, bob=1, feet=WIDE)], 4)
def titan(u):
    """вырывает из груди сердце-солнце и бьёт им о землю: трещина до самого врага"""
    w = K(u, hand=(50, -2), off=(12, -2), away=True, lean=-9, dy=-6, bob=-2, feet=WIDE, mouth=1, extra=ball(31, -20, 11, 'viol', 9, 20))
    return end(u, [K(u, hand=(40, 40), off=(22, 40), bob=2, extra=ball(31, 38, 5, 'viol', 6)), dict(w, hand=(48, 10), off=(14, 10), dy=-2, extra=ball(31, -8, 7, 'viol', 7)), w, dict(w, lean=-13, dy=-9, extra=ball(31, -21, 14, 'viol', 11, 50)), K(u, hand=(64, 50), off=(48, 53), lean=24, dx=12, bob=9, feet=LUNGE, mouth=1, extra=many(rays(86, 52, 'viol', 7, 27, 12), lambda a, p, u: u.teeth('side', 100, 5)(a, p, u))), K(u, hand=(63, 52), off=(47, 55), lean=23, dx=12, bob=9, feet=LUNGE, extra=lambda a, p, u: u.teeth('side', 100, 5)(a, p, u)), K(u, hand=(56, 46), off=(16, 48), lean=8, dx=6, bob=4, feet=WIDE)], 4)
B = dict(skelet_luchnik=shot(bob=2, lean=-5), kostyanoy_strelok=shot([0, 1, 2, 3, 4, 2, 3, 4, 5, 7], dx=3, lean=4), myortvy_strelok=shot(hold=2, lean=-6, back=12, bob=1, glow='aqua'), prizrachny_strelok=shot(hold=2, dy=-9, sheer=.6, lean=-3), chumnoy_strelok=shot(hold=2, bob=3, lean=5, glow='slime'), vestnik_chumy=shot(hold=2, dy=-5, lean=-7, glow='slime'))
MOVES = dict(skelet=(skelet, 4), skelet_voin=(skelet_voin, 4), kostyanoy_latnik=(kostyanoy_latnik, 4), kostyanoy_strazh=(kostyanoy_strazh, 5), vechny_strazh=(vechny_strazh, 5), rytsar_smerti=(rytsar_smerti, 5), povelitel_uzhasa=(povelitel_uzhasa, 4),
             kostyanaya_gruda=(gruda, 4), kostyanoy_golem=(golem, 4), kostyanoy_koloss=(koloss, 4), kostyanoy_titan=(titan, 4), **{i: (f, f.hit) for i, f in B.items()})


# ---------------------------------------------------------------- второй обычный удар
def bite(u):
    """щёлкнул челюстью: голова сама отлетает вперёд"""
    b = dict(hand=u.hand, wa=u.wa)
    return P(u, dict(b, lean=-4, bob=1, headx=-2), dict(b, lean=-9, bob=1, dx=-3, headx=-5), dict(b, lean=-11, bob=2, dx=-4, headx=-6, stride=-.4, mouth=1), dict(b, lean=7, dx=4, headx=6, stride=.5, mouth=1), dict(b, lean=15, dx=10, headx=15, bob=1, stride=.9), dict(b, lean=14, dx=9, headx=13, bob=1, stride=.8), dict(b, lean=6, dx=4, headx=4, stride=.3), {})
def upper(u):
    """кулак от земли в подбородок, вторая рука прижата"""
    m = u.smear; b = dict(off=(u.off[0] + 2, u.off[1] + 2))
    return P(u, dict(b, hand=(46, 50), lean=4, bob=2), dict(b, hand=(40, 56), lean=10, bob=5, dx=-3), dict(b, hand=(38, 58), lean=13, bob=6, dx=-4, stride=-.3), dict(b, hand=(56, 48), lean=6, bob=2, dx=5, stride=.5), dict(b, hand=(64, 22), lean=-7, bob=-2, dx=11, stride=.8, mouth=1, away=True, arcs=[(m, 44, 32, 30, 160, 62, 13)]), dict(b, hand=(60, 10), lean=-10, bob=-2, dx=10, stride=.7, away=True), dict(b, hand=(54, 32), lean=-2, dx=4, stride=.3), {})
def stomp(u):
    """топнул: у врага подкосились ноги"""
    b = dict(hand=(u.hand[0] + 2, u.hand[1] - 8), off=(u.off[0] - 2, u.off[1] - 8))
    return P(u, dict(b, lean=-3), dict(b, lean=-8, feet=((20, 58, 0), (48, 46, -14))), dict(b, lean=-12, dx=-2, feet=((20, 58, 0), (52, 38, -20)), mouth=1), dict(b, lean=-4, dx=5, feet=((18, 58, 0), (58, 44, -10)), mouth=1), dict(lean=11, dx=9, bob=5, feet=((14, 58, 0), (56, 59, 0)), mouth=1, extra=dirt(80, 9, 20)), dict(lean=10, dx=8, bob=5, feet=((14, 58, 0), (56, 59, 0))), dict(lean=3, dx=4, bob=2, feet=WIDE), {})
def soulslap(u):
    """чужой душой из ладони в лицо"""
    from crits_col import palm; return [{k: v for k, v in q.items() if k != 'from_off'} for q in palm(u)]
def hook(u):
    """вторая рука, короткий боковой"""
    return fist(u)
KICKS = {}
for f, ids in ((bite, 'skelet'), (shove, 'skelet_voin vechny_strazh kostyanoy_latnik'), (boot, 'rytsar_smerti'), (butt, 'kostyanoy_strazh'), (soulslap, 'povelitel_uzhasa'), (ram, 'kostyanaya_gruda kostyanoy_koloss'), (upper, 'kostyanoy_golem'), (stomp, 'kostyanoy_titan')):
    for i in ids.split(): KICKS[i] = (f, engine.HIT)

_ = lambda w, *k, **o: dict(w=w, k=[list(z) for z in k], **o)
FX = dict(
    skelet=_(260, ['fx', 0, 'star_steel', 1, 0, -14], ['fx', 40, 'shards_bone', 1, 0, -10], ['fling', 0, 'shiver', 460], ['quake', 0, 5], ['snd', -260, 'bone_hit*.5@1.4'], ['snd', 0, 'bone_heavy+pan_hit*.4'], size=.8),
    skelet_voin=_(280, ['fx', -120, 'star_steel', 1, 0, -20], ['fling', -120, 'nudge', 110], ['fx', 0, 'slash_steel'], ['fx', 60, 'cross_red'], ['fling', 0, 'back', 380], ['quake', 0, 6], ['snd', -120, 'shield_block'], ['snd', 0, 'slice+flesh_hit*.6'], size=.85),
    kostyanoy_latnik=_(300, ['fx', 0, 'slash_steel'], ['fx', 40, 'shards_bone', 1, 0, 14], ['fx', 80, 'star_red'], ['wave', 30, 'wave_dust'], ['fling', 0, 'trip', 520], ['quake', 0, 10], ['snd', -200, 'bone_heavy*.6'], ['snd', 0, 'slice@.8+bone_heavy'], size=.9),
    kostyanoy_strazh=_(320, ['fx', 0, 'star_aqua'], ['fx', 30, 'slash_steel'], ['fx', 90, 'shards_bone'], ['fling', 0, 'back', 520], ['quake', 0, 9], ['snd', -420, 'whirlwind*.8'], ['snd', 0, 'pierce+bone_heavy*.8'], size=.95),
    vechny_strazh=_(360, ['fx', 0, 'star_aqua'], ['fx', 20, 'slash_aqua'], ['fx', 90, 'shards_bone'], ['wave', 0, 'wave_soul'], ['fling', 0, 'hop', 420], ['quake', 0, 13], ['snd', -420, 'curse_hit*.4@1.4'], ['snd', 0, 'pierce@.85+bone_heavy+gold_hit*.5']),
    rytsar_smerti=_(360, ['fx', -170, 'slash_red', -1], ['fling', -170, 'hop', 160], ['fx', 0, 'slash_red'], ['fx', 60, 'cross_red'], ['fx', 90, 'star_red'], ['wave', 20, 'wave_dust'], ['fling', 0, 'trip', 560], ['quake', 0, 13], ['snd', -170, 'slice@1.1'], ['snd', 0, 'slice@.7+flesh_hit+curse_hit*.6'], size=.95),
    povelitel_uzhasa=_(480, ['fx', 0, 'slash_viol'], ['fx', 90, 'slash_viol', -1], ['fx', 120, 'star_viol'], ['fx', 160, 'soul_n', 1, 0, -22], ['wave', 40, 'wave_viol'], ['fling', 0, 'spin', 520], ['quake', 0, 15], ['snd', -460, 'choirdark*.9'], ['snd', 0, 'slice@.75+ghost_death*.7+curse_hit']),
    skelet_luchnik=_(260, ['fx', 0, 'star_steel'], ['fx', 50, 'venom'], ['fling', 0, 'nudge', 320], ['quake', 0, 4], ['snd', 0, 'arrow_impact@.8+venom_splash*.5'], shot=dict(fast=1.6, flat=1, trail='a8d860'), size=.8),
    kostyanoy_strelok=_(280, ['more', 0, 1, 230], ['fx', 0, 'star_steel'], ['fx', 230, 'shards_bone'], ['fling', 0, 'nudge', 200], ['fling', 230, 'back', 400], ['quake', 230, 6], ['snd', 0, 'arrow_impact'], ['snd', 230, 'arrow_impact@.8+bone_hit'], shot=dict(fast=1.5, flat=1, trail='f0e8d0'), size=.85),
    myortvy_strelok=_(320, ['fx', 0, 'star_aqua'], ['fx', 60, 'claws_aqua'], ['fx', 90, 'shards_bone'], ['fling', 0, 'back', 520], ['quake', 0, 10], ['snd', -200, 'choirdark*.4'], ['snd', 0, 'arrow_impact@.7+bone_heavy*.8+ghost_touch*.5'], shot=dict(big=1.4, fast=2, flat=1, trail='7ce8f0'), size=.9),
    prizrachny_strelok=_(400, ['more', 0, 2, 90], ['fx', 0, 'star_soul'], ['fx', 90, 'slash_soul'], ['fx', 190, 'soul_n', 1, 0, -10], ['wave', 180, 'wave_soul'], ['fling', 0, 'lift', 520], ['quake', 180, 11], ['snd', -260, 'ghost_boo*.6'], ['snd', 0, 'arrow_impact*.7+ghost_touch'], ['snd', 180, 'ghost_hurt'], shot=dict(big=1.2, fast=1.7, flat=1, trail='7cecb0')),
    chumnoy_strelok=_(340, ['fx', 0, 'venom'], ['fx', 60, 'gas'], ['fx', 220, 'gas2', -1, 10, 0], ['fling', 0, 'shiver', 620], ['quake', 0, 7], ['snd', 0, 'arrow_impact@.8+venom_splash+potions*.5'], shot=dict(big=1.5, fast=1.4, trail='a8d860'), size=.9),
    vestnik_chumy=_(460, ['toll', -200, 1, 'a8d860'], ['fx', 0, 'gas'], ['fx', 60, 'venom'], ['fx', 180, 'gas2', -1, -10, 0], ['fx', 260, 'claws_bone', 1, 0, 12], ['toll', 0, 2, 'a8d860'], ['fling', 0, 'drag', 640], ['quake', 0, 14], ['snd', -200, 'bell_dark'], ['snd', 0, 'arrow_impact@.7+venom_splash+bones_rise*.7'], shot=dict(big=1.7, fast=1.5, trail='a8d860')),
    kostyanaya_gruda=_(280, ['fx', 0, 'star_steel', 1, 0, -8], ['fx', 40, 'shards_bone'], ['fling', 0, 'back', 460], ['quake', 0, 7], ['snd', -260, 'teeth*.8'], ['snd', 0, 'bone_heavy@.9+blunt_hit'], size=.85),
    kostyanoy_golem=_(320, ['fx', 0, 'shards_bone', 1, 0, 8], ['fx', 0, 'star_steel'], ['wave', 0, 'wave_dust'], ['fling', 0, 'trip', 600], ['quake', 0, 13], ['snd', 0, 'bone_heavy@.75+stone_hit*.8'], size=.95),
    kostyanoy_koloss=_(400, ['fx', 0, 'star_fire'], ['fx', 40, 'cross_bone'], ['fling', 0, 'lift', 640], ['wave', 640, 'wave_dust'], ['fx', 640, 'shards_bone', 1, 0, 14], ['burn', 200], ['quake', 0, 9], ['quake', 640, 17], ['snd', -420, 'roar_bear*.7'], ['snd', 0, 'bone_heavy@.7+flesh_hit'], ['snd', 640, 'stone_hit@.7+quake*.7']),
    kostyanoy_titan=_(520, ['fx', 0, 'claws_bone', 1, 0, 12], ['fx', 0, 'star_viol'], ['fx', 90, 'shards_viol'], ['fx', 140, 'shards_bone', -1], ['wave', 0, 'wave_viol'], ['wave', 130, 'wave_dust'], ['fling', 0, 'lift', 700], ['quake', 0, 24], ['quake', 700, 10], ['snd', -460, 'choirdark*.7+roar_bear*.6@.7'], ['snd', 0, 'quake+bone_heavy@.6+explosion_big*.5']))
