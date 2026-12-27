"""Критические удары ветки Ополченца: у каждого своя атака всем телом (позы как в crits_pa.py). Кадр 2 — вершина замаха.
FX — что происходит у цели на странице; строки того же вида, что LIST в scripts/crit.gd игры (туда их ещё предстоит перенести)."""
from crits_pa import K, mix, back, done as done_, grip, both, STAND, WIDE, LUNGE, KNEEL, TUCK, FLY, RUN, RUN2, CROUCH, LEGUP
from kit import d
import folk

def done(u, ks, hit, reach=0):
    """тело наклоняется вместе с оружием: в глубоком выпаде поправляем угол, чтобы клинок пришёл туда, где кончается след. reach — на сколько отступить длинному оружию"""
    for k in ks:
        if k.get('lean', 0) >= 14 and not k.get('behind'): k['wa'] = k['wa'] - k['lean'] * .8; k['dx'] = k.get('dx', 0) - reach
    return done_(u, ks, hit)
def two(h, q, n=9, **k): return dict(hand=h, wa=q, off=grip(h, q, n), **k)      # оружие в двух руках
def rays(x, y, m='glow', r=6, R=15, n=8, q=0): return lambda a, p, u: [a.l(m, 4 if i % 2 else 3, 2, x + d(q + i * 360 / n)[0] * r, y + d(q + i * 360 / n)[1] * r, x + d(q + i * 360 / n)[0] * (R if i % 2 else R * .7), y + d(q + i * 360 / n)[1] * (R if i % 2 else R * .7)) for i in range(n)]
def dirt(x, n=7, R=14): return lambda a, p, u: [a.l('linen', 3 - i % 2, 2.6, x + d(-80 + 160 * i / (n - 1))[0] * 5, 58 + d(-80 + 160 * i / (n - 1))[1] * 4, x + d(-80 + 160 * i / (n - 1))[0] * R, 58 + d(-80 + 160 * i / (n - 1))[1] * R * .8) for i in range(n)]


def opolchenets(u):
    """зажмурился, разбежался и ткнул копьём изо всех сил"""
    w = K(u, hand=(30, 40), wa=84, off=(17, 38), lean=-13, dx=-9, bob=3, feet=((14, 58, 0), (42, 56, -20)), blink=True)
    ks = [mix(K(u), w, .5), dict(w, lean=-6, dx=-5), w, K(u, hand=(36, 39), wa=90, off=(16, 36), lean=12, dx=0, dy=-3, feet=RUN, mouth=1, blink=True), K(u, hand=(40, 39), wa=90, off=(14, 36), lean=16, dx=7, dy=-3, feet=RUN2, mouth=1, blink=True),
          K(u, hand=(57, 40), wa=92, off=(9, 36), lean=24, dx=15, bob=4, feet=LUNGE, mouth=1, smear='line', quiet=1), K(u, hand=(55, 41), wa=94, off=(9, 38), lean=22, dx=14, bob=4, feet=LUNGE), K(u, hand=(48, 40), wa=60, lean=8, dx=8, bob=2, feet=WIDE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5, 8)
def kopeyshchik(u):
    """упёр копьё в землю, взлетел на нём, как на шесте, и врезал обеими ногами"""
    V = lambda h, q, **k: K(u, **{**two(h, q, 8), **dict(away=True, mouth=1, quiet=1), **k})
    w = V((50, 40), 150, lean=10, dx=2, bob=4, feet=RUN)
    ks = [mix(K(u), w, .5), dict(w, lean=4, dx=-3, bob=2, wa=128, off=grip((50, 40), 128, 8)), w, V((48, 28), 172, lean=-6, dy=-10, dx=3, feet=TUCK), V((46, 24), 190, lean=-26, dy=-18, dx=7, feet=((38, 47, -40), (48, 44, -40))),
          V((40, 26), 206, lean=-38, dy=-17, dx=12, feet=((58, 44, -62), (64, 40, -62))), V((42, 28), 200, lean=-28, dy=-11, dx=9, feet=((52, 48, -40), (58, 45, -40))), K(u, hand=(47, 38), wa=20, lean=4, dx=5, bob=5, feet=WIDE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5)
def alebardist(u):
    """крюком алебарды дёрнул врага за ногу, тут же вскинул её и рубанул сверху"""
    w = K(u, **two((30, 12), -58), away=True, behind=True, lean=-12, dx=-4, bob=3, feet=((15, 58, 0), (43, 56, -16)))
    ks = [K(u, **two((52, 44), 112), lean=13, dx=6, bob=3, feet=LUNGE), K(u, **two((40, 46), 116), lean=-8, dx=-3, bob=4, feet=WIDE, mouth=1), w, K(u, **two((36, 6), -28), away=True, lean=-6, dy=-7, dx=3, feet=TUCK, mouth=1),
          K(u, **two((54, 42), 108), lean=19, dx=10, bob=4, feet=LUNGE, mouth=1, arcs=[('steel', 38, 28, 52, -70, 104, 15)], extra=dirt(80)), K(u, **two((53, 46), 114), lean=18, dx=10, bob=5, feet=LUNGE), K(u, **two((50, 42), 80), lean=9, dx=6, bob=3, feet=WIDE)]
    ks += [back(u, ks[6], .5), K(u)]; return done(u, ks, 4, 6)
def berdyshnik(u):
    """полный оборот с бердышом на вытянутых руках и удар с разгона"""
    w = K(u, **two((20, 38), -100), behind=True, lean=-10, dx=-4, bob=4, feet=((14, 58, 0), (45, 57, -10)))
    ks = [mix(K(u), w, .5), dict(w, lean=-5, bob=2), w, K(u, **two((55, 36), 84), lean=8, dx=2, bob=2, feet=LUNGE, mouth=1, arcs=[('steel', 34, 38, 48, -100, 82, 12)]),
          K(u, **two((52, 34), 80), mir=1, rear=1, lean=4, dx=-3, bob=1, feet=WIDE, away=True, arcs=[('steel', 34, 38, 48, -60, 78, 12, 1)]), K(u, **two((24, 20), -66), behind=True, away=True, lean=-8, dy=-6, dx=5, feet=TUCK, mouth=1),
          K(u, **two((55, 42), 104), lean=21, dx=12, bob=5, feet=LUNGE, mouth=1, arcs=[('red', 38, 28, 52, -90, 102, 17)], extra=dirt(82)), K(u, **two((54, 46), 112), lean=20, dx=12, bob=5, feet=LUNGE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 6, 9)
def sotnik(u):
    """вскинул золотой бердыш, крикнул и указал на врага: из строя выбегают два копейщика, и он рубит вместе с ними"""
    w = K(u, hand=(47, 21), wa=4, off=(8, 26), oa=-20, away=True, lean=-6, bob=-2, feet=WIDE, mouth=1, extra=rays(49, -29, r=5, R=12, q=8))
    ks = [K(u, hand=(48, 28), wa=2, lean=-2), dict(w, hand=(47, 20), extra=None, mouth=0), w, dict(w, extra=rays(49, -27, r=6, R=13, q=30)), K(u, **two((38, 8), -34), away=True, behind=True, lean=-9, dx=-1, feet=((16, 58, 0), (45, 56, -16)), mouth=1),
          K(u, **two((54, 42), 106), lean=19, dx=10, bob=4, feet=LUNGE, mouth=1, arcs=[('gold', 38, 28, 53, -80, 102, 17)], extra=dirt(82)), K(u, **two((53, 45), 112), lean=18, dx=10, bob=5, feet=LUNGE), K(u, **two((50, 40), 70), lean=8, dx=2, bob=3, feet=WIDE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5, 8)
def pikinyor(u):
    """опустился на колено, упёр пику и трижды быстро уколол из-за руки"""
    G = lambda x, q=90, **k: K(u, **{**dict(hand=(x, 40), wa=q, off=(x - 17, 42), lean=8, bob=5, feet=KNEEL), **k})
    w = G(28, lean=-8, dx=-4)
    ks = [mix(K(u), w, .5), dict(w, bob=3, lean=-3), w, G(36, dx=0), G(56, lean=20, dx=10, mouth=1, smear='line', quiet=1), G(34, 87, lean=0, dx=3), G(56, 86, lean=19, dx=10, mouth=1, smear='line', quiet=1), G(34, 95, lean=1, dx=4), G(58, 95, lean=22, dx=12, mouth=1, smear='line', quiet=1)]
    ks += [back(u, ks[8], .6)]; return done(u, ks, 4, 16)
def master_pik(u):
    """раскрутил пику перед собой колесом и вложил весь разгон в один длинный выпад"""
    S = lambda q, **k: K(u, **{**dict(hand=(43, 26), wa=q, off=(35, 31), away=True, lean=-4, bob=1, feet=WIDE, arcs=[('emer', 43, 26, 44, q - 150, q - 14, 7), ('emer', 43, 26, 44, q + 30, q + 166, 7)]), **k})
    w = K(u, hand=(26, 38), wa=88, off=(40, 40), lean=-15, dx=-7, bob=5, feet=((11, 58, 0), (46, 57, -14)))
    ks = [S(60, arcs=None), S(190), dict(S(330), lean=-7, mouth=1), S(470), w, K(u, hand=(61, 38), wa=91, off=(3, 36), lean=25, dx=17, bob=6, feet=((-2, 57, 40), (52, 58, 0)), mouth=1, smear='line', quiet=1, extra=lambda a, p, u: a.use('fxback') or [a.l('gold', 4 - i % 2, 2, -6 - i % 2 * 5, 26 + i * 6, 22, 29 + i * 5) for i in range(4)]),
          K(u, hand=(60, 38), wa=91, off=(3, 37), lean=24, dx=17, bob=6, feet=((-2, 57, 40), (52, 58, 0))), K(u, hand=(52, 40), wa=60, lean=10, dx=1, bob=3, feet=WIDE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5, 29)
def strazhnik(u):
    """щитом в лицо и сразу мечом под щит"""
    w = K(u, off=(13, 36), oa=-16, hand=(41, 46), wa=62, lean=-13, dx=-5, bob=3, feet=((14, 58, 0), (44, 57, -14)))
    ks = [mix(K(u), w, .5), dict(w, lean=-7, bob=2), w, K(u, off=(56, 30), oa=10, hand=(32, 45), wa=-104, behind=True, lean=15, dx=12, bob=2, feet=LUNGE, mouth=1), K(u, off=(26, 32), oa=-8, hand=(30, 44), wa=96, lean=2, dx=9, bob=4, feet=WIDE),
          K(u, off=(10, 36), hand=(59, 44), wa=88, lean=21, dx=15, bob=6, feet=LUNGE, mouth=1, smear='line', quiet=1), K(u, off=(10, 38), hand=(57, 44), wa=88, lean=19, dx=14, bob=6, feet=LUNGE), K(u, off=(14, 41), hand=(50, 42), wa=50, lean=8, dx=8, bob=3, feet=WIDE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5)
def gvardeets(u):
    """меч вырывается от земли вверх, прыжок следом и второй удар сверху вниз: крест"""
    w = K(u, hand=(26, 48), wa=226, off=(11, 38), lean=10, dx=-5, bob=6, behind=True, feet=((13, 58, 0), (46, 58, 0)))
    ks = [K(u, hand=(44, 40), wa=178, lean=3, bob=2), dict(w, hand=(34, 46), wa=200, bob=4), w, K(u, hand=(56, 24), wa=46, off=(9, 38), away=True, lean=4, dx=9, dy=-5, feet=RUN, mouth=1, arcs=[('aqua', 38, 32, 47, 216, 48, 13)]),
          K(u, hand=(38, 4), wa=-28, off=(11, 32), away=True, lean=-5, dx=11, dy=-14, feet=TUCK, mouth=1), K(u, hand=(55, 45), wa=126, off=(8, 34), lean=20, dx=14, bob=5, feet=LUNGE, mouth=1, arcs=[('steel', 38, 28, 48, -50, 122, 14)]), K(u, hand=(53, 47), wa=134, off=(9, 36), lean=18, dx=13, bob=5, feet=LUNGE), K(u, hand=(51, 40), wa=150, lean=7, dx=7, bob=2, feet=WIDE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5)
def griden(u):
    """прикрылся щитом, прошёл сквозь удары и рубанул из-за плеча так, что присел"""
    w = K(u, off=(37, 36), oa=4, hand=(24, 22), wa=-70, behind=True, away=True, lean=9, dx=-2, bob=3, feet=RUN)
    ks = [K(u, off=(30, 38), hand=(44, 34), wa=0, lean=3, bob=2), dict(w, dx=-5, feet=RUN2, hand=(30, 20), wa=-50), w, dict(w, dx=4, feet=RUN2, dy=-2), K(u, off=(24, 34), oa=-8, hand=(38, 5), wa=-22, away=True, lean=-4, dy=-10, dx=8, feet=TUCK, mouth=1),
          K(u, off=(8, 38), oa=-16, hand=(56, 47), wa=112, lean=23, dx=14, bob=8, feet=((4, 58, 50), (50, 58, 0)), mouth=1, arcs=[('steel', 38, 28, 52, -60, 108, 16)], extra=dirt(84)), K(u, off=(8, 40), oa=-14, hand=(55, 48), wa=116, lean=22, dx=14, bob=8, feet=((4, 58, 50), (50, 58, 0))), K(u, hand=(50, 42), wa=60, lean=9, dx=7, bob=4, feet=WIDE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5)
def knyazhiy_griden(u):
    """княжеская клятва: меч у лица, вспышка на клинке, и один удар сверху, от которого падает столб света"""
    w = K(u, hand=(46, 16), wa=2, off=(20, 32), oa=-6, away=True, lean=-7, bob=-2, feet=WIDE, mouth=1, extra=rays(48, -22, r=5, R=16))
    ks = [K(u, hand=(40, 33), wa=0, off=(22, 38), lean=2, bob=1), K(u, hand=(42, 26), wa=0, off=(22, 36), lean=0), w, dict(w, extra=rays(48, -22, r=7, R=20, q=22)), K(u, hand=(36, 5), wa=-40, off=(13, 32), away=True, behind=True, lean=-9, dy=-7, dx=2, feet=TUCK, mouth=1),
          K(u, hand=(57, 42), wa=100, off=(6, 34), oa=-20, lean=20, dx=14, bob=5, feet=LUNGE, mouth=1, arcs=[('gold', 38, 28, 56, -80, 98, 18)]), K(u, hand=(56, 44), wa=106, off=(7, 36), oa=-16, lean=19, dx=14, bob=5, feet=LUNGE), K(u, hand=(51, 40), wa=60, lean=8, dx=7, bob=3, feet=WIDE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5, 3)
def tyuremshchik(u):
    """булавой слева, справа и добивает сверху"""
    w = K(u, hand=(22, 32), wa=-84, behind=True, off=(13, 40), lean=-10, dx=-4, bob=3, feet=WIDE)
    ks = [mix(K(u), w, .5), w, dict(w, lean=-14, bob=4, dx=-6), K(u, hand=(57, 32), wa=88, off=(9, 40), lean=11, dx=8, bob=2, feet=LUNGE, mouth=1, arcs=[('steel', 38, 36, 34, -90, 86, 10)]), K(u, hand=(24, 38), wa=-96, off=(12, 42), lean=2, dx=9, bob=3, feet=WIDE, arcs=[('steel', 36, 38, 32, 80, -80, 9)]),
          K(u, hand=(38, 4), wa=-16, off=(12, 32), away=True, lean=-6, dx=9, dy=-9, feet=TUCK, mouth=1), K(u, hand=(57, 44), wa=108, off=(8, 38), lean=21, dx=15, bob=5, feet=LUNGE, mouth=1, arcs=[('steel', 40, 30, 36, -60, 106, 13)]), K(u, hand=(54, 45), wa=104, lean=15, dx=12, bob=4, feet=LUNGE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 6)
def palach(u):
    """не спеша поднял топор над головой, замер и уронил его отвесно, как на плахе"""
    w = K(u, **two((35, 4), -22), away=True, lean=-9, bob=-2, feet=WIDE)
    ks = [K(u, **two((44, 24), -44), lean=-2, away=True, behind=True), K(u, **two((38, 10), -34), lean=-6, away=True, behind=True), w, dict(w, **two((34, 2), -30), lean=-12, bob=-3, dx=-2, mouth=1),
          K(u, **two((55, 45), 102), lean=23, dx=11, bob=8, feet=((6, 58, 40), (48, 58, 0)), mouth=1, arcs=[('red', 38, 26, 52, -60, 100, 18)], extra=dirt(82, 9, 18)), K(u, **two((55, 47), 104), lean=24, dx=11, bob=9, feet=((6, 58, 40), (48, 58, 0)), extra=dirt(82, 9, 24)), K(u, **two((54, 46), 102), lean=20, dx=10, bob=7, feet=LUNGE), K(u, **two((50, 40), 60), lean=8, dx=5, bob=3, feet=WIDE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 4, 7)
def verkhovnyy_palach(u):
    """провёл топором круг над головой, взлетел и обрушил приговор: с неба падает лезвие больше самого врага"""
    w = K(u, **two((43, 14), 60), away=True, lean=-3, bob=4, feet=WIDE, mouth=1, arcs=[('red', 38, 13, 44, -100, 56, 9)])
    ks = [K(u, **two((42, 20), -30), away=True, behind=True, lean=-4), K(u, **two((36, 6), -60), away=True, behind=True, lean=-8), w, K(u, **two((38, 2), -58), away=True, behind=True, lean=-9, dy=-6, feet=TUCK, mouth=1), K(u, **two((37, 4), -50), away=True, lean=-4, dy=-1, dx=7, feet=FLY, mouth=1, arcs=[('red', 38, 26, 54, -130, -62, 9, 1)]),
          K(u, **two((56, 46), 104), lean=25, dx=14, bob=9, feet=((4, 58, 50), (50, 58, 0)), mouth=1, arcs=[('red', 38, 26, 56, -70, 102, 20)], extra=dirt(84, 9, 20)), K(u, **two((56, 47), 105), lean=25, dx=14, bob=9, feet=((4, 58, 50), (50, 58, 0)), extra=dirt(84, 9, 27)), K(u, **two((51, 41), 64), lean=9, dx=0, bob=4, feet=WIDE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5, 20)
def shchitnik(u):
    """спрятался за щитом, выскочил и подсёк краем щита в подбородок"""
    w = K(u, off=(31, 47), oa=0, hand=(40, 47), wa=70, lean=8, dx=-5, bob=9, feet=CROUCH)
    ks = [K(u, off=(24, 44), hand=(44, 45), wa=40, lean=4, bob=4, feet=WIDE), dict(w, bob=7, dx=-3), w, dict(w, dx=-6, bob=10), K(u, off=(54, 24), oa=26, hand=(34, 44), wa=-110, behind=True, lean=4, dx=13, dy=-7, feet=((20, 57, 30), (44, 54, 0)), mouth=1, quiet=1),
          K(u, off=(52, 18), oa=32, hand=(34, 44), wa=-110, behind=True, lean=-2, dx=13, dy=-9, feet=((22, 57, 30), (42, 54, 0)), mouth=1, quiet=1), K(u, off=(40, 32), oa=10, lean=2, dx=9, bob=3, feet=WIDE)]
    ks += [back(u, ks[6], .5), K(u)]; return done(u, ks, 4)
def latnik(u):
    """всем весом лат бросился плечом в щит и снёс врага с места"""
    w = K(u, off=(24, 38), oa=-4, hand=(36, 44), wa=-96, behind=True, lean=-9, dx=-9, bob=3, feet=((11, 58, 0), (42, 56, -18)))
    ks = [mix(K(u), w, .5), dict(w, dx=-5, lean=-5), w, K(u, off=(42, 38), oa=6, hand=(30, 42), wa=-100, behind=True, lean=20, dx=0, dy=-2, feet=RUN, mouth=1, quiet=1), K(u, off=(46, 38), oa=8, hand=(30, 42), wa=-100, behind=True, lean=25, dx=10, dy=-2, feet=RUN2, mouth=1, quiet=1),
          K(u, off=(55, 36), oa=12, hand=(26, 40), wa=-104, behind=True, lean=30, dx=21, bob=3, feet=((0, 57, 40), (52, 58, 0)), mouth=1, quiet=1), K(u, off=(54, 37), oa=12, hand=(26, 42), wa=-104, behind=True, lean=28, dx=21, bob=3, feet=((0, 57, 40), (52, 58, 0))), K(u, off=(30, 40), hand=(46, 38), wa=-40, behind=True, lean=10, dx=11, bob=2, feet=WIDE)]
    ks += [back(u, ks[7], .5, wa=130), K(u)]; return done(u, ks, 5)
def bastion(u):
    """поднял щит-стену над собой и вбил в землю: под врагом из земли встаёт башня"""
    w = K(u, off=(34, 6), oa=4, hand=(47, 14), wa=20, away=True, lean=-9, bob=-2, dy=-4, feet=TUCK, mouth=1, quiet=1)
    ks = [K(u, off=(20, 34), lean=-3, bob=2), K(u, off=(28, 18), hand=(47, 28), wa=20, lean=-6, away=True), w, dict(w, dy=-9, off=(35, 4)), K(u, off=(44, 24), oa=6, hand=(46, 22), wa=-30, behind=True, lean=5, dy=-4, dx=3, feet=TUCK, mouth=1, quiet=1),
          K(u, off=(50, 40), oa=0, hand=(40, 40), wa=-70, behind=True, lean=12, dx=5, bob=5, feet=WIDE, mouth=1, quiet=1, extra=dirt(55, 9, 22)), K(u, off=(50, 41), oa=0, hand=(40, 41), wa=-70, behind=True, lean=13, dx=5, bob=6, feet=WIDE, mouth=1, quiet=1, extra=dirt(55, 9, 30)), K(u, off=(48, 41), hand=(42, 42), wa=-40, behind=True, lean=9, dx=4, bob=4, feet=WIDE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5)
def taranshchik(u):
    """роет землю ногой, как бык, и сносит врага рогами: тот взлетает"""
    B = dict(off=(14, 46), hand=(41, 44), wa=74)
    w = K(u, **B, lean=22, dx=-9, bob=6, feet=((4, 56, 40), (42, 58, 0)), extra=dirt(6, 5, 10))
    ks = [K(u, **B, lean=8, bob=3, feet=WIDE), K(u, **B, lean=18, dx=-7, bob=5, feet=((14, 57, 20), (42, 58, 0))), w, K(u, **B, lean=30, dx=2, bob=4, dy=-2, feet=RUN, mouth=1, quiet=1), K(u, **B, lean=33, dx=13, bob=4, dy=-2, feet=RUN2, mouth=1, quiet=1),
          K(u, off=(10, 40), hand=(40, 44), wa=80, lean=16, dx=22, bob=0, dy=-3, headx=4, feet=LUNGE, mouth=1, quiet=1), K(u, off=(9, 34), hand=(44, 40), wa=60, lean=-8, dx=21, bob=-1, feet=WIDE, mouth=1, quiet=1), K(u, lean=2, dx=11, bob=2, feet=WIDE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5)
def znamenosets(u):
    """накрыл врага полотнищем, крутанул древко и ударил навершием"""
    w = K(u, hand=(30, 14), wa=-54, off=(14, 30), away=True, behind=True, lean=-12, dx=-4, bob=2, feet=((15, 58, 0), (45, 57, -14)), sway=-3)
    ks = [mix(K(u), w, .5), dict(w, lean=-6), w, K(u, hand=(54, 26), wa=68, off=(36, 32), away=True, lean=8, dx=6, feet=LUNGE, mouth=1, sway=4, arcs=[('gold', 38, 26, 44, -60, 64, 9)]), K(u, hand=(34, 38), wa=78, off=(18, 40), lean=-6, dx=4, bob=4, feet=WIDE, sway=-3),
          K(u, hand=(58, 38), wa=88, off=(10, 38), lean=22, dx=15, bob=4, feet=LUNGE, mouth=1, smear='line', quiet=1, sway=-4), K(u, hand=(57, 39), wa=88, off=(10, 39), lean=21, dx=15, bob=4, feet=LUNGE, sway=-2), K(u, hand=(50, 40), wa=40, lean=7, dx=7, bob=2, feet=WIDE, sway=2)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5, 10)
def knyazhiy_znamenosets(u):
    """воткнул знамя в землю и поднял руку: на зов выбегает княжеская дружина"""
    w = K(u, hand=(47, 11), wa=0, off=(9, 34), away=True, lean=-6, bob=-2, dy=-5, feet=TUCK, mouth=1, quiet=1, sway=3)
    ks = [K(u, hand=(47, 30), wa=2, lean=-2, bob=1), K(u, hand=(47, 20), wa=0, lean=-4, away=True, bob=3, feet=CROUCH), w, K(u, hand=(50, 42), wa=2, off=(10, 34), lean=8, bob=6, feet=WIDE, mouth=1, quiet=1, sway=-3, extra=dirt(52, 9, 20)), K(u, hand=(50, 42), wa=2, off=(4, 12), oa=-20, lean=-2, bob=2, feet=WIDE, mouth=1, quiet=1, sway=3, extra=rays(4, 8, r=5, R=14)),
          K(u, hand=(50, 41), wa=2, off=(58, 28), oa=80, lean=9, dx=2, bob=2, feet=LUNGE, mouth=1, quiet=1, sway=-3), K(u, hand=(50, 41), wa=2, off=(58, 29), oa=80, lean=9, dx=2, bob=2.6, feet=LUNGE, mouth=1, quiet=1, sway=3), K(u, hand=(50, 41), wa=2, off=(30, 36), lean=4, bob=1, feet=WIDE)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5)


MOVES = {'op_' + f.__name__: (f, h) for f, h in ((opolchenets, 5), (kopeyshchik, 5), (alebardist, 4), (berdyshnik, 6), (sotnik, 5), (pikinyor, 4), (master_pik, 5), (strazhnik, 5), (gvardeets, 5), (griden, 5), (knyazhiy_griden, 5), (tyuremshchik, 6), (palach, 4), (verkhovnyy_palach, 5), (shchitnik, 4), (latnik, 5), (bastion, 5), (taranshchik, 5), (znamenosets, 5), (knyazhiy_znamenosets, 5))}
_ = lambda w, *k, **o: dict(w=w, k=[list(z) for z in k], **o)
FX = dict(
    op_opolchenets=_(180, ['fx', 0, 'star_steel'], ['fx', 0, 'puff', 1, 0, 26], ['fling', 0, 'nudge', 300], ['snd', 0, 'stab*.8+blunt_hit*.4'], size=.7, calm=1),
    op_kopeyshchik=_(220, ['fx', 0, 'star_steel', 1, 0, -10], ['fx', 0, 'puff', 1, 0, 26], ['fling', 0, 'back', 460], ['snd', 0, 'armor_hit@.8+blunt_hit'], size=.8),
    op_alebardist=_(260, ['fling', -300, 'drag', 240], ['fx', -290, 'spark_steel', 1, 0, 20], ['fx', 0, 'slash_steel', 1, 0, 0, .3], ['wave', 40, 'wave_dust'], ['quake', 0, 6], ['snd', -290, 'chain*.6'], ['snd', 0, 'sword_clash@.8+flesh_hit']),
    op_berdyshnik=_(320, ['fx', -240, 'slash_steel'], ['fx', 0, 'slash_red', 1, 0, 0, .3], ['fling', 0, 'back', 420], ['wave', 40, 'wave_dust'], ['quake', 0, 8], ['snd', -240, 'melee_swing'], ['snd', 0, 'sword_clash@.7+flesh_hit']),
    op_sotnik=_(360, ['beast', 0, 'op_kopeyshchik', -1, -18], ['beast', 160, 'op_kopeyshchik', -1, 16], ['fx', 0, 'slash_gold', 1, 0, 0, .3], ['fx', 160, 'star_steel'], ['fx', 320, 'star_steel', 1, 8, -8], ['wave', 40, 'wave_dust'], ['quake', 0, 12], ['snd', -420, 'hunt_horn*.7@1.2'], ['snd', 0, 'sword_clash@.7+armor_hit'], ['snd', 160, 'stab'], late=420),
    op_pikinyor=_(240, ['fx', 0, 'star_steel', 1, 0, 4], ['fx', 170, 'star_steel', 1, 6, -14], ['fx', 340, 'star_steel', 1, -4, 14], ['fx', 340, 'slash_red', 1, 0, 0, 1.4], ['fling', 340, 'back', 380], ['snd', 0, 'stab'], ['snd', 170, 'stab@1.1'], ['snd', 340, 'stab@.9+flesh_hit'], size=.8),
    op_master_pik=_(320, ['fx', 0, 'star_gold'], ['fx', 60, 'shards_gold'], ['fx', 0, 'slash_green', 1, 0, 0, 1.4], ['fling', 0, 'back', 520], ['quake', 0, 6], ['snd', -420, 'whirlwind*.7@1.3'], ['snd', 0, 'pierce+gold_hit*.6']),
    op_strazhnik=_(200, ['fx', -170, 'star_steel', 1, 0, -12], ['fx', 0, 'slash_steel', 1, 0, 8, 1.4], ['fling', -170, 'back', 160], ['fling', 0, 'nudge', 300], ['snd', -170, 'shield_block'], ['snd', 0, 'stab+flesh_hit*.6'], size=.75),
    op_gvardeets=_(260, ['fx', -170, 'slash_aqua', 1, 0, 0, 2.6], ['fx', 0, 'slash_steel', 1, 0, 0, .4], ['fx', 80, 'star_aqua'], ['fling', 0, 'nudge', 380], ['snd', -170, 'sword_clash@1.2'], ['snd', 0, 'sword_clash@.9+flesh_hit'], size=.85),
    op_griden=_(320, ['fx', 0, 'slash_red', 1, 0, 0, .4], ['fx', 0, 'shards_stone'], ['wave', 40, 'wave_dust'], ['fling', 0, 'back', 460], ['quake', 0, 10], ['snd', 0, 'sword_clash@.7+stone_hit*.6']),
    op_knyazhiy_griden=_(400, ['beam', 0, 620], ['fx', 0, 'cross_gold'], ['fx', 90, 'star_gold'], ['fx', 90, 'shards_gold'], ['wave', 60, 'wave_gold'], ['quake', 0, 14], ['snd', -400, 'shine'], ['snd', 0, 'sword_clash@.6+gold_heavy*.7']),
    op_tyuremshchik=_(260, ['fx', -250, 'star_steel', 1, -8, 0], ['fling', -250, 'nudge', 160], ['act', 0], ['fx', 0, 'star_red'], ['quake', 0, 5], ['snd', -250, 'blunt_hit'], ['snd', 0, 'chain+blunt_hit@.8'], size=.85),
    op_palach=_(420, ['fx', 0, 'slash_red', 1, 0, 0, .5], ['fx', 40, 'shards_stone', 1, 0, 14], ['wave', 40, 'wave_dust'], ['quake', 0, 16], ['fling', 0, 'trip', 520], ['snd', 0, 'flesh_hit@.7+stone_hit*.7']),
    op_verkhovnyy_palach=_(440, ['act', 0], ['fx', 0, 'slash_red', 1, 0, 0, .5], ['wave', 0, 'wave_dust'], ['wave', 110, 'wave_dust'], ['quake', 0, 24], ['snd', -300, 'miss_whoosh@.6'], ['snd', 0, 'flesh_hit@.6+giant*.6']),
    op_shchitnik=_(200, ['fx', 0, 'star_steel', 1, 0, -14], ['fx', 0, 'puff', 1, 0, 20], ['fling', 0, 'hop', 460], ['snd', 0, 'shield_block@.8+wood_hit'], size=.75),
    op_latnik=_(260, ['fx', 0, 'star_steel'], ['fx', 0, 'puff', 1, 0, 26], ['fling', 0, 'back', 640], ['quake', 0, 9], ['snd', 0, 'shield_block@.6+armor_hit@.7'], size=.9),
    op_bastion=_(400, ['act', 0], ['wave', 0, 'wave_dust'], ['quake', 0, 20], ['snd', 0, 'shield_plant+stone_hit@.6'], ['snd', 90, 'quake*.8']),
    op_taranshchik=_(300, ['fx', 0, 'star_red'], ['fx', 0, 'puff', 1, 0, 26], ['act', 0], ['quake', 0, 8], ['snd', -420, 'dig'], ['snd', 0, 'blunt_hit@.6+bone_hit']),
    op_znamenosets=_(300, ['fx', -170, 'slash_red', 1, 0, 0, 1.4], ['fx', 0, 'star_gold'], ['fling', 0, 'back', 420], ['snd', -170, 'flap'], ['snd', 0, 'stab+gold_hit*.5']),
    op_knyazhiy_znamenosets=_(420, ['wave', -250, 'wave_gold'], ['beast', 0, 'op_gvardeets', -1, -20], ['beast', 140, 'op_griden', -1, 16], ['beast', 280, 'op_gvardeets', 1, -4], ['fx', 0, 'slash_gold'], ['fx', 140, 'slash_steel', -1], ['fx', 280, 'cross_gold'], ['quake', 280, 14], ['snd', -420, 'hunt_horn*.8'], ['snd', 0, 'sword_clash'], ['snd', 140, 'sword_clash@.8'], ['snd', 280, 'sword_clash@.7+gold_hit'], late=420))
