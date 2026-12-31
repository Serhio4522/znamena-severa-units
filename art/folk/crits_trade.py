"""Критические удары купцов и великанов (просьба автора 31.12). Один сильный удар своим оружием: долгий замах, короткий миг удара. Рука с оружием не меняется, лишних предметов нет.
Метатели камней бьют критом обычным броском, только камень летит больше (way и big в FX): так он попадает в любую сторону."""
import sys
from kit import d
from crits_ce import P
MOVES = {}; FX = {}
H = lambda x, y, q, **k: dict(hand=(x, y), wa=q, **k)
UP = dict(away=True, behind=True)


# ---------------- купцы
def chop(u):
    """вскочил и обрушил оружие сверху всем весом"""
    o = lambda x, y: dict(off=(x, y))
    return P(u, H(47, 40, 20, lean=3, bob=3), H(43, 34, -30, lean=2, bob=6, dx=-3, behind=True, **o(12, 40)), H(42, 14, -62, lean=-7, dy=-9, dx=1, **UP, **o(9, 30)), H(42, 10, -70, lean=-9, dy=-14, dx=6, **UP, **o(8, 27)), H(48, 14, 20, lean=6, dy=-8, dx=10, away=True, smear=(-60, 20), **o(10, 32)),
             H(56, 45, 112, lean=20, dx=13, bob=6, stride=.9, mouth=1, smear=(-50, 110), **o(9, 38)), H(56, 47, 116, lean=20, dx=13, bob=7, stride=.9, **o(9, 40)), H(51, 44, 80, lean=9, dx=8, bob=3, stride=.5), {})
def twohand(u):
    """посох в обеих руках: поднял над головой и огрел"""
    ks = P(u, H(47, 40, 14, lean=-1), H(46, 22, -10, lean=-6, dx=-2, away=True), H(44, 12, -44, lean=-10, dx=-4, bob=-1, **UP), H(44, 11, -52, lean=-12, dx=-5, bob=-1, mouth=1, **UP), H(50, 22, 40, lean=6, dx=5, away=True, stride=.5, smear=(-46, 40)), H(55, 42, 104, lean=17, dx=11, bob=4, stride=.9, mouth=1, smear=(-46, 102)), H(55, 44, 108, lean=17, dx=11, bob=4, stride=.9), H(51, 42, 70, lean=7, dx=6, bob=1, stride=.4), {})
    for i, k in enumerate(ks[1:8]): x, y = d(k['wa']); k['off'] = (k['hand'][0] - x * 9, k['hand'][1] - y * 9)
    return ks
def lash(u):
    """раскрутил над головой и хлестнул"""
    s = dict(away=True, sh=(-6, -17)); w = lambda q, a, b, **k: H(41, 12, q, lean=-3, bob=-1, off=(12, 38), smear=(a, b), **s, **k)
    return P(u, H(48, 30, -20, lean=-2, away=True), w(-80, -10, -80, behind=True), w(60, -80, 60), dict(w(-86, 0, 0, behind=True), smear=None), H(40, 13, -96, lean=-10, dx=-4, bob=1, mouth=1, off=(10, 36), **UP), H(57, 40, 100, lean=17, dx=12, bob=3, stride=.9, mouth=1, off=(9, 38), smear=(-70, 98)), H(56, 45, 120, lean=17, dx=12, bob=4, stride=.9, off=(9, 40), smear=(30, 120)), H(50, 43, 90, lean=7, dx=7, bob=2, stride=.4), {})
def fence(u):
    """выпад фехтовальщика: сжался и выстрелил остриём"""
    return P(u, H(44, 38, 60, lean=-4, bob=1), H(34, 37, 82, lean=-10, dx=-5, bob=4, off=(12, 36)), H(30, 37, 88, lean=-13, dx=-8, bob=6, stride=-.5, off=(10, 33)), H(30, 37, 88, lean=-14, dx=-9, bob=6, stride=-.6, off=(10, 32), mouth=1), H(50, 36, 90, lean=10, dx=8, bob=3, stride=.8, off=(8, 30), smear='line'), H(61, 36, 90, lean=17, dx=19, bob=6, stride=1.1, off=(4, 27), mouth=1, smear='line'), H(60, 36, 90, lean=16, dx=18, bob=6, stride=1.1, off=(5, 28)), H(50, 39, 70, lean=6, dx=9, bob=2, stride=.5), {})
def bite(u):
    """кинжал снизу под рёбра: нырнул и вынырнул вплотную"""
    return P(u, H(44, 44, 110, lean=5, bob=3), H(38, 49, 120, lean=12, dx=-2, bob=8, off=(12, 42)), H(35, 50, 124, lean=15, dx=-3, bob=10, off=(11, 42), stride=-.4), H(46, 50, 104, lean=16, dx=8, bob=10, off=(10, 42), stride=.7, smear='line'), H(58, 36, 62, lean=8, dx=17, bob=3, stride=1, off=(8, 40), mouth=1, smear=(150, 60)), H(58, 28, 44, lean=2, dx=17, dy=-2, stride=.9, off=(8, 38), mouth=1), H(52, 36, 50, lean=4, dx=9, bob=2, stride=.4), {})
def sweep(u):
    """завёл оружие далеко за спину и снёс врага широким взмахом на уровне пояса"""
    return P(u, H(44, 38, -20, lean=-3, behind=True), H(33, 40, -76, lean=-9, dx=-3, bob=2, behind=True), H(27, 41, -98, lean=-14, dx=-6, bob=4, behind=True, stride=-.5), H(26, 41, -102, lean=-15, dx=-6, bob=4, behind=True, stride=-.6, mouth=1), H(46, 32, 20, lean=2, dx=5, bob=2, stride=.5, smear=(-104, 20)), H(58, 40, 94, lean=15, dx=13, bob=4, stride=1, mouth=1, smear=(-100, 94)), H(56, 45, 122, lean=14, dx=13, bob=4, stride=1, smear=(20, 122)), H(50, 43, 80, lean=6, dx=7, bob=2, stride=.4), {})
def verdict(u):
    """медленно, по-хозяйски поднял жезл к небу, замер и опустил врагу на голову"""
    return P(u, H(48, 34, 6), H(47, 22, 2, lean=-3, away=True, bob=-1), H(46, 13, 0, lean=-5, away=True, bob=-2), H(46, 11, -6, lean=-7, away=True, bob=-2, dx=-1), H(45, 11, -16, lean=-9, away=True, bob=-2, dx=-2, mouth=1), H(56, 36, 88, lean=13, dx=11, bob=3, stride=.8, mouth=1, smear=(-16, 88)), H(56, 40, 100, lean=13, dx=11, bob=4, stride=.8), H(51, 40, 56, lean=5, dx=6, bob=1, stride=.3), {})
def snake(u):
    """посох-змея: отвёл голову змеи за плечо и клюнул сверху вниз"""
    return P(u, H(46, 30, 20, lean=-3, away=True), H(38, 18, 60, lean=-9, dx=-4, away=True), H(33, 15, 78, lean=-13, dx=-7, bob=1, away=True, stride=-.4), H(32, 14, 80, lean=-14, dx=-8, bob=1, away=True, stride=-.5, mouth=1), H(46, 17, 96, lean=6, dx=5, away=True, stride=.6, smear='line'), H(58, 28, 112, lean=16, dx=13, bob=3, stride=1, mouth=1, smear='line'), H(57, 29, 114, lean=15, dx=12, bob=3, stride=1), H(50, 36, 60, lean=5, dx=6, stride=.4), {})
def goldfist(u):
    """золотая рука: провернул плечо мельницей и врезал прямым"""
    b = dict(off=(12, 42), wa=0)
    return P(u, H(47, 48, 0, lean=3, bob=2), H(30, 47, 0, lean=-6, dx=-4, bob=3, behind=True, off=(16, 40)), H(33, 22, 0, lean=-12, dx=-7, bob=1, away=True, off=(20, 38)), H(44, 10, 0, lean=-12, dx=-6, bob=-1, away=True, off=(20, 38), mouth=1), H(58, 20, 0, lean=3, dx=6, away=True, stride=.6, off=(14, 42), smear=(-10, 50)), H(67, 34, 0, lean=16, dx=15, bob=3, stride=1, mouth=1, off=(9, 44), th=92, smear='line'), H(66, 35, 0, lean=15, dx=14, bob=3, stride=1, off=(9, 44)), H(56, 42, 0, lean=6, dx=7, bob=1, stride=.4), {})


# ---------------- великаны с молотами: обе руки не отпускают рукоять
def _hold(u, ks, n=13.4):
    for i, k in enumerate(ks): x, y = d(k['wa']); g = u.haft if i in (0, len(ks) - 1) else n; k['off'] = (k['hand'][0] - x * g, k['hand'][1] - y * g)
    return ks
def leap(u):
    """прыгнул с молотом за спиной и вбил врага в землю"""
    return _hold(u, P(u, H(45, 44, 60, lean=5, bob=4), H(43, 37, -20, lean=2, bob=8, dx=-4, behind=True), H(41, 22, -86, lean=-8, dy=-10, dx=1, **UP), H(41, 20, -96, lean=-11, dy=-15, dx=7, mouth=1, **UP), H(45, 21, 0, lean=4, dy=-9, dx=11, away=True, smear=(-90, 0)),
                      H(50, 47, 118, lean=17, dx=15, bob=8, stride=.9, mouth=1, smear=(-60, 116)), H(50, 48, 120, lean=17, dx=15, bob=9, stride=.9, mouth=1), H(49, 45, 96, lean=10, dx=10, bob=5, stride=.6), H(47, 42, 66, lean=4, dx=4, bob=2, stride=.2), {}))
def whirl(u):
    """крутанулся на месте вместе с молотом: на полуобороте видна спина, удар приходит с полного круга"""
    return _hold(u, P(u, H(42, 42, 20, lean=-3, bob=1), H(33, 41, -62, lean=-9, dx=-3, bob=3, behind=True), H(31, 41, -80, lean=-12, dx=-5, bob=4, behind=True, stride=-.4), H(48, 43, 92, lean=5, dx=0, bob=3, mir=1, smear=(20, 92)), H(33, 41, -78, lean=-5, dx=3, bob=3, behind=True, mouth=1, stride=.4),
                      H(50, 44, 94, lean=13, dx=11, bob=4, stride=1, mouth=1, smear=(-80, 92)), H(48, 45, 112, lean=13, dx=11, bob=5, stride=1, smear=(20, 112)), H(47, 42, 70, lean=5, dx=6, bob=2, stride=.4), {}))
def nail(u):
    """поднял молот отвесно вверх, замер и уронил на голову, как на гвоздь"""
    return _hold(u, P(u, H(46, 40, 30, lean=0, bob=1), H(46, 30, 4, lean=-2, bob=2, away=True), H(46, 24, -8, lean=-4, bob=-1, away=True), H(46, 23, -14, lean=-6, dx=-2, bob=-2, away=True), H(46, 23, -18, lean=-7, dx=-3, bob=-2, away=True, mouth=1), H(51, 45, 102, lean=13, dx=12, bob=7, stride=.8, mouth=1, smear=(-18, 100)),
                      H(51, 46, 106, lean=13, dx=12, bob=8, stride=.8, mouth=1), H(48, 43, 80, lean=7, dx=7, bob=4, stride=.5), {}))


# ---------------- великаны с кулаками
def clap(u):
    """раскинул руки и хлопнул врага с двух сторон, как комара"""
    b = lambda h, o, **k: dict(hand=h, off=o, wa=0, **k)
    return P(u, b((56, 40), (5, 41), lean=-2), b((62, 32), (-1, 33), lean=-7, dx=-3, bob=1), b((64, 28), (-3, 29), lean=-10, dx=-5, bob=2, stride=-.3), b((64, 27), (-3, 28), lean=-11, dx=-6, bob=2, stride=-.4, mouth=1), b((66, 30), (22, 30), lean=6, dx=7, stride=.6, mouth=1), b((64, 33), (53, 33), lean=15, dx=16, bob=2, stride=1, mouth=1, th=94), b((63, 34), (52, 34), lean=14, dx=15, bob=2, stride=1), b((56, 42), (22, 42), lean=5, dx=7, bob=1, stride=.4), {})
def hammerfall(u):
    """подпрыгнул и обрушил сцепленные кулаки"""
    b = lambda x, y, **k: dict(hand=(x + 5, y), off=(x - 5, y), wa=0, **k)
    return P(u, b(38, 48, lean=4, bob=5), b(36, 44, lean=2, bob=8, dx=-3), b(32, 12, lean=-6, dy=-9, away=True), b(31, 7, lean=-10, dy=-14, dx=6, away=True, mouth=1), b(46, 12, lean=5, dy=-8, dx=11, away=True, mouth=1), b(58, 48, lean=18, dx=15, bob=8, stride=.9, mouth=1, th=110), b(57, 50, lean=18, dx=15, bob=9, stride=.9, mouth=1), b(48, 48, lean=9, dx=9, bob=4, stride=.5), {})
def shoulder(u):
    """разбежался и снёс врага плечом"""
    b = dict(wa=0)
    return P(u, dict(b, hand=(50, 48), off=(10, 46), lean=4, bob=3), dict(b, hand=(46, 46), off=(8, 42), lean=-6, dx=-8, bob=4, stride=-.5), dict(b, hand=(45, 45), off=(7, 40), lean=-9, dx=-12, bob=5, stride=-.7, mouth=1), dict(b, hand=(46, 47), off=(6, 40), lean=12, dx=-2, bob=5, stride=.8, mouth=1), dict(b, hand=(44, 48), off=(4, 38), lean=22, dx=10, bob=4, stride=-.7, mouth=1),
             dict(b, hand=(43, 48), off=(2, 36), lean=30, dx=23, bob=4, stride=1.1, mouth=1, th=90), dict(b, hand=(44, 48), off=(4, 38), lean=26, dx=22, bob=4, stride=1.1), dict(b, hand=(50, 47), off=(9, 45), lean=9, dx=11, bob=2, stride=.4), {})
def haymaker(u):
    """размахнулся из-за спины так, что провернулись плечи, и врезал сбоку"""
    b = lambda h, o, **k: dict(hand=h, off=o, wa=0, **k)
    return P(u, b((52, 40), (10, 44), lean=-3), b((52, 26), (18, 42), lean=-9, dx=-4, bob=1, away=True), b((44, 15), (24, 42), lean=-14, dx=-7, bob=2, away=True, stride=-.4), b((42, 13), (26, 42), lean=-16, dx=-8, bob=2, away=True, stride=-.5, mouth=1), b((60, 17), (16, 44), lean=4, dx=6, stride=.6, mouth=1, away=True), b((68, 34), (6, 44), lean=18, dx=16, bob=3, stride=1, mouth=1, th=96, smear='line'), b((63, 45), (6, 45), lean=18, dx=16, bob=4, stride=1), b((55, 46), (9, 46), lean=7, dx=8, bob=1, stride=.4), {})
def butt(u):
    """откинулся и врезал лбом"""
    b = lambda **k: dict(hand=(53, 46), off=(8, 46), wa=0, **k)
    return P(u, b(lean=-5, bob=1, headx=-1), dict(b(lean=-13, dx=-4, bob=2, headx=-3), hand=(56, 42), off=(5, 42)), dict(b(lean=-19, dx=-7, bob=3, headx=-5, stride=-.4), hand=(57, 40), off=(4, 40)), dict(b(lean=-21, dx=-8, bob=3, headx=-6, stride=-.5, mouth=1), hand=(57, 40), off=(4, 40)), b(lean=12, dx=8, headx=4, stride=.7), b(lean=34, dx=21, headx=9, bob=4, stride=1.1, mouth=1, th=100), b(lean=30, dx=20, headx=8, bob=4, stride=1.1), b(lean=10, dx=9, headx=2, stride=.4), {})
def lift(u):
    """присел и обоими кулаками снизу подбросил врага"""
    b = lambda x, y, **k: dict(hand=(x + 6, y), off=(x - 6, y), wa=0, **k)
    return P(u, b(40, 48, lean=5, bob=3), b(38, 54, lean=11, dx=-2, bob=8), b(37, 56, lean=14, dx=-4, bob=10, stride=-.4), b(37, 56, lean=15, dx=-4, bob=11, stride=-.4, mouth=1), b(52, 50, lean=9, dx=8, bob=4, stride=.7), b(59, 27, lean=-2, dx=15, dy=-4, bob=-1, stride=1, mouth=1, th=40), b(54, 12, lean=-9, dx=14, dy=-6, bob=-2, stride=.9, mouth=1), b(48, 36, lean=0, dx=7, stride=.4), {})


for f, l, hit in ((twohand, 'kupets', 5), (lash, 'torgovets lyubitel_stavok bogach', 5), (chop, 'schetovod vezunchik schastlivchik denezhny_meshok', 5), (fence, 'investor perekupshchik', 5), (bite, 'podkupshchik', 4), (sweep, 'azartny_igrok glava_gildii', 5), (verdict, 'glavny_investor zolotoy_baron', 5), (snake, 'tayny_sovetnik', 5), (goldfist, 'tolstosum', 5),
                  (leap, 'velikan zemlekrushitel', 5), (whirl, 'zhelezny_velikan zhelezny_krushitel goliaf skovanny_vozhak', 5), (nail, 'kostolom strazh_vrat', 5), (clap, 'zhelezny_titan ogromny_velikan', 5), (hammerfall, 'stalnoy_titan vozhak_velikanov', 5), (shoulder, 'nesokrushimy shipasty_gromila', 5), (haymaker, 'gruda_myshts', 5), (butt, 'zadira', 5), (lift, 'buyan', 5)):
    for i in l.split(): MOVES[i] = (f, hit)

GOLD = 'glavny_investor zolotoy_baron tolstosum bogach denezhny_meshok schastlivchik schetovod torgovets kupets goliaf vozhak_velikanov'.split(); STAR = dict(investor='ice', lyubitel_stavok='red', azartny_igrok='red', vezunchik='soul', perekupshchik='gold', glava_gildii='soul', podkupshchik='steel', tayny_sovetnik='viol', zemlekrushitel='fire', stalnoy_titan='ice', strazh_vrat='ice', skovanny_vozhak='gold')
SND = dict(kupets='blunt_hit', torgovets='gold_hit*.7+blunt_hit', schetovod='blunt_hit+gold_hit*.5@1.3', investor='slice@1.1', glavny_investor='gold_heavy*.8', lyubitel_stavok='blunt_hit@1.2', azartny_igrok='armor_hit@.9', vezunchik='armor_hit@1.3', perekupshchik='slice', schastlivchik='gold_heavy*.7@1.1', glava_gildii='slice@.7+armor_hit*.5', bogach='gold_hit+blunt_hit*.7', podkupshchik='slice@1.3', tayny_sovetnik='slice@.9', tolstosum='gold_heavy@.8', denezhny_meshok='gold_heavy*.8+blunt_hit', zolotoy_baron='gold_heavy@.7')
import units, giants, bosses
for U in units.ALL + giants.ALL + bosses.ALL:
    c = STAR.get(U.id, 'gold' if U.id in GOLD else 'steel'); big = U in giants.ALL + bosses.ALL; s = SND.get(U.id, 'giant*.8+stone_hit@.6' if U.kind == 'throw' else 'giant*.7+blunt_hit@.6' if U.kind == 'punch' else 'giant*.7+armor_hit@.6')
    FX[U.id] = dict(w=250 + 15 * U.tier, k=[['fx', 0, 'star_' + c], ['snd', 0, s]])
    if U.kind == 'throw': FX[U.id].update(way=1, shot=dict(trail='d8d0c0'), rock=1)
