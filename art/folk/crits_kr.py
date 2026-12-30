"""Критические удары и вторые удары ветки Крестьянина. Позы как в crits_pa.py: кадр 2 — вершина замаха, на нём боец замирает.
FX — что происходит у цели на странице; строки того же вида, что LIST в scripts/crit.gd игры."""
import engine, rig
from crits_pa import K, mix, back, done as done_, STAND, WIDE, LUNGE, KNEEL, TUCK, FLY, RUN, RUN2, CROUCH, LEGUP
from crits_op import two, rays, dirt, done
from crits_two import boot, butt, shove, fist, ram
from arms import offaxe
from kit import d
S = lambda m, q0, q1, R=46, w=13, x=38, y=30: (m, x, y, R, q0, q1, w)      # серп от удара
Hg = lambda x, y, q, **k: dict(hand=(x, y), wa=q, **k)
def end(u, ks, hit, reach=0): return done(u, ks + [back(u, ks[-1], .5), K(u)], hit, reach)


def oborvanets(u):
    """зажмурился и молотит палкой куда попало: раз, два, три"""
    w = K(u, **Hg(36, 12, -40), away=True, off=(9, 30), lean=-12, dx=-4, bob=3, feet=RUN2, blink=True, mouth=1)
    H = lambda q0, **k: K(u, **{**Hg(55, 38, 100), **dict(off=(9, 34), lean=16, dx=9, bob=2, feet=LUNGE, blink=True, mouth=1, arcs=[S('linen', q0, 100, 38, 10)]), **k}); up = K(u, **Hg(44, 14, -10), away=True, off=(13, 28), lean=2, dx=5, feet=WIDE, blink=True, mouth=1)
    return end(u, [mix(K(u), w, .5), dict(w, lean=-7, bob=1), w, H(-40), up, H(-20, **Hg(54, 42, 112)), dict(up, dx=7), H(-60, **Hg(56, 43, 114), lean=20, dx=12, bob=4)], 3)
def krestyanin(u):
    """вилы под самую землю, поддел врага, как копну, и перекинул через себя"""
    w = K(u, **two((28, 42), 98), lean=-12, dx=-7, bob=4, feet=((12, 58, 0), (43, 57, -12)))
    return end(u, [mix(K(u), w, .5), dict(w, lean=-7), w, K(u, **two((46, 47), 104), lean=16, dx=6, bob=4, feet=LUNGE, mouth=1), K(u, **two((54, 45), 100), lean=20, dx=12, bob=5, feet=LUNGE, mouth=1, smear='line', quiet=1),
                   K(u, **two((52, 30), 48), lean=4, dx=9, bob=2, feet=WIDE, mouth=1, arcs=[S('linen', 104, 46, 46, 9, 38, 42)]), K(u, **two((44, 16), -8), away=True, lean=-9, dx=5, bob=1, feet=WIDE, mouth=1), K(u, **two((46, 26), 6), lean=-3, dx=3, feet=WIDE)], 4, 7)
def drovosek(u):
    """поплевал на ладони, размахнулся из-за спины и расколол, как чурбан"""
    w = K(u, **two((31, 9), -72), away=True, behind=True, lean=-15, dx=-3, bob=2, feet=((17, 58, 0), (45, 55, -18)))
    return end(u, [K(u, hand=(37, 36), wa=20, off=(27, 34), lean=4, bob=1), K(u, **two((42, 20), -20), away=True, behind=True, lean=-6, bob=1), w, K(u, **two((44, 6), 2), away=True, lean=2, dy=-8, dx=4, feet=TUCK, mouth=1),
                   K(u, **two((53, 46), 118), lean=22, dx=10, bob=6, feet=WIDE, mouth=1, arcs=[S('steel', -80, 112, 46, 15)], extra=dirt(78)), K(u, **two((53, 47), 120), lean=21, dx=10, bob=7, feet=WIDE), K(u, **two((50, 44), 84), lean=11, dx=7, bob=4, feet=WIDE)], 4)
def yunyy_viking(u):
    """прыгнул на врага со щитом, оттолкнулся от него и рубанул на лету"""
    w = K(u, off=(14, 38), oa=-12, **Hg(41, 44, 60), lean=-12, dx=-6, bob=5, feet=CROUCH)
    return end(u, [mix(K(u), w, .5), dict(w, bob=3), w, K(u, off=(55, 33), oa=8, **Hg(28, 26, -70), behind=True, lean=12, dx=11, dy=-7, feet=FLY, mouth=1), K(u, off=(20, 30), oa=-10, **Hg(38, 6, -34), away=True, behind=True, lean=-8, dx=8, dy=-15, feet=TUCK, mouth=1),
                   K(u, off=(9, 37), **Hg(56, 42, 112), lean=20, dx=13, bob=5, feet=LUNGE, mouth=1, arcs=[S('steel', -76, 108, 46, 13)], extra=dirt(80)), K(u, off=(10, 39), **Hg(55, 45, 116), lean=18, dx=12, bob=5, feet=LUNGE)], 5)
def viking(u):
    """ударил топорами друг о друга, развёл их и рубанул крест-накрест"""
    w = K(u, **Hg(49, 14, 20), off=(11, 14), oa=-20, away=True, lean=-9, dx=-3, bob=1, feet=WIDE, mouth=1)
    return end(u, [K(u, **Hg(40, 26, -8), off=(25, 26), oa=8, lean=2, bob=1, mouth=1, extra=rays(33, 4, r=3, R=9)), dict(w, lean=-4), w, dict(w, lean=-13, dx=-4, bob=2), K(u, **Hg(54, 40, 112), off=(47, 44), oa=68, lean=20, dx=12, bob=4, feet=LUNGE, mouth=1, arcs=[S('steel', -70, 110, 47, 13), S('red', 176, 62, 45, 11, 40, 36)]),
                   K(u, **Hg(52, 44, 124), off=(46, 40), oa=52, lean=19, dx=12, bob=4, feet=LUNGE), K(u, **Hg(50, 42, 70), off=(26, 42), oa=20, lean=9, dx=7, bob=2, feet=WIDE)], 4)
def berserk(u):
    """рёв, прыжок волчком и оба топора сверху"""
    w = K(u, **Hg(50, 24, 40), off=(8, 24), oa=-40, lean=-10, bob=4, dx=-4, feet=CROUCH, mouth=1, extra=rays(38, 22, 'ruby', 9, 18, 10))
    return end(u, [mix(K(u), w, .5), dict(w, extra=None, bob=2), w, K(u, **Hg(54, 30, 88), off=(10, 34), oa=-88, dy=-10, dx=4, feet=TUCK, mouth=1, arcs=[S('ruby', -90, 80, 44, 12, 31, 32), S('ruby', 90, 260, 44, 12, 31, 32)]),
                   K(u, **Hg(54, 30, 88), off=(10, 34), oa=-88, dy=-16, dx=8, feet=TUCK, mir=1, rear=1, arcs=[S('ruby', -60, 92, 46, 13, 31, 28), S('ruby', 120, 272, 46, 13, 31, 28)]), K(u, **Hg(44, 6, -16), off=(24, 6), oa=-16, away=True, dy=-13, dx=11, lean=-6, feet=TUCK, mouth=1),
                   K(u, **Hg(56, 44, 116), off=(48, 46), oa=112, lean=22, dx=14, bob=6, feet=LUNGE, mouth=1, arcs=[S('ruby', -84, 112, 50, 17)], extra=dirt(82, 9, 18)), K(u, **Hg(55, 46, 118), off=(47, 48), oa=114, lean=20, dx=13, bob=6, feet=LUNGE)], 6)
def dvuruchnik(u):
    """два шага разбега, прыжок и топор сверху всем весом"""
    w = K(u, **two((26, 36), -100), behind=True, lean=-13, dx=-9, bob=4, feet=((10, 58, 0), (41, 55, -20)))
    return end(u, [mix(K(u), w, .5), dict(w, lean=-7, bob=2), w, K(u, **two((28, 28), -80), behind=True, away=True, lean=9, dx=-1, feet=RUN, mouth=1), K(u, **two((38, 9), -44), behind=True, away=True, lean=-7, dx=6, dy=-8, feet=TUCK, mouth=1),
                   K(u, **two((54, 44), 112), lean=22, dx=13, bob=6, feet=LUNGE, mouth=1, arcs=[S('steel', -86, 108, 54, 17)], extra=dirt(84)), K(u, **two((53, 46), 118), lean=21, dx=13, bob=6, feet=LUNGE), K(u, **two((50, 42), 80), lean=10, dx=8, bob=3, feet=WIDE)], 5, 9)
def khuskarl(u):
    """прокрутил секиру вокруг себя и с того же разгона обрушил её сверху"""
    w = K(u, **two((20, 38), -100), behind=True, lean=-11, dx=-4, bob=4, feet=((14, 58, 0), (45, 57, -10)), mouth=1)
    return end(u, [mix(K(u), w, .5), dict(w, lean=-6, bob=2), w, K(u, **two((55, 35), 82), lean=8, dx=2, bob=2, feet=LUNGE, mouth=1, arcs=[S('gold', -100, 80, 50, 14, 34, 38)]), K(u, **two((52, 34), 80), mir=1, rear=1, away=True, dx=-3, bob=1, feet=WIDE, arcs=[('gold', 34, 38, 50, -60, 78, 14, 1)]),
                   K(u, **two((36, 9), -38), behind=True, away=True, lean=-8, dy=-5, dx=6, feet=TUCK, mouth=1, extra=rays(24, -13, r=5, R=12)), K(u, **two((54, 44), 110), lean=22, dx=13, bob=6, feet=LUNGE, mouth=1, arcs=[S('gold', -90, 106, 56, 19)], extra=dirt(84, 9, 20)), K(u, **two((53, 46), 116), lean=21, dx=13, bob=6, feet=LUNGE)], 6, 9)
def rubaka(u):
    """две зарубки углом, как на стволе: сверху и снизу"""
    w = K(u, **Hg(37, 11, -50), away=True, behind=True, off=(8, 34), lean=-11, dx=-4, bob=2, feet=((16, 58, 0), (44, 56, -14)))
    return end(u, [mix(K(u), w, .5), dict(w, lean=-6), w, K(u, **Hg(54, 42, 122), off=(9, 36), lean=16, dx=9, bob=4, feet=LUNGE, mouth=1, arcs=[S('steel', -56, 118, 42, 12)]), K(u, **Hg(40, 48, 176), off=(11, 38), lean=9, dx=7, bob=5, feet=WIDE),
                   K(u, **Hg(56, 30, 60), off=(9, 38), lean=11, dx=12, bob=1, feet=LUNGE, mouth=1, arcs=[S('steel', 172, 58, 44, 12, 38, 38)]), K(u, **Hg(54, 20, 30), off=(11, 39), away=True, lean=3, dx=10, feet=WIDE)], 5)
def metatel_toporov(u):
    """подпрыгнул и вогнал топор сверху двумя руками. Топор остаётся в руках: бросает он только умением"""
    w = K(u, hand=(34, 7), wa=-60, off=(27, 9), away=True, behind=True, lean=-16, dx=-4, bob=3, feet=((16, 58, 0), (44, 55, -18)))
    ks = end(u, [mix(K(u), w, .5), dict(w, lean=-9), w, K(u, hand=(44, 6), wa=-10, off=(36, 7), away=True, lean=-4, dy=-9, dx=5, feet=TUCK, mouth=1), K(u, hand=(55, 43), wa=114, off=(45, 41), lean=20, dx=12, bob=5, feet=LUNGE, mouth=1, arcs=[S('steel', -80, 110, 44, 13)]), K(u, hand=(54, 45), wa=118, off=(44, 43), lean=18, dx=12, bob=5, feet=LUNGE), K(u, hand=(50, 42), wa=60, off=(24, 43), lean=8, dx=6, bob=1, feet=WIDE)], 4)
    return held(ks)
def held(ks):
    """у метателя топор в ближнем бою не вылетает из руки"""
    for k in ks: k.update(shot=0, gone=False, pose='crit')
    return ks
def chop(u):
    """враг вплотную: рубит с плеча, как Рубака"""
    w = K(u, **Hg(40, 13, -42), away=True, behind=True, off=(10, 38), lean=-9, dx=-3, bob=2, feet=((14, 58, 0), (43, 57, -8)))
    h = K(u, **Hg(55, 40, 110), off=(10, 38), lean=15, dx=9, bob=3, feet=LUNGE, mouth=1, arcs=[S('steel', -50, 106, 42, 11)])
    ks = [mix(K(u), w, .55), w, dict(w, lean=-11), K(u, **Hg(50, 20, 24), away=True, off=(10, 38), lean=4, dx=4, bob=1, feet=WIDE), h, dict(h, hand=(54, 43), wa=118, arcs=[]), mix(dict(h, arcs=[]), K(u), .5)]
    return held(done_(u, ks + [back(u, ks[-1], .6)], 4))
def vyshibala(u):
    """взял за шиворот, врезал лбом и добавил киянкой снизу"""
    w = K(u, **Hg(38, 46, 150), off=(50, 32), lean=-13, dx=-2, bob=3, feet=((15, 58, 0), (45, 57, -10)), headx=-3)
    return end(u, [K(u, **Hg(44, 45, 120), off=(54, 33), lean=9, dx=6, feet=LUNGE), dict(w, lean=-7), w, K(u, **Hg(34, 47, 190), off=(48, 34), lean=30, dx=13, headx=8, bob=3, feet=LUNGE, mouth=1), K(u, **Hg(28, 48, 226), off=(16, 38), behind=True, lean=7, dx=8, bob=5, feet=WIDE),
                   K(u, **Hg(55, 25, 48), off=(9, 38), lean=-2, dx=12, bob=-1, feet=TUCK, dy=-4, mouth=1, arcs=[S('linen', 200, 46, 42, 13, 38, 40)]), K(u, **Hg(50, 14, 8), off=(10, 38), away=True, lean=-7, dx=9, feet=WIDE)], 5)
def bogatyr(u):
    """раскрутил палицу над головой и с земли вверх: враг улетает в небо"""
    w = K(u, **two((22, 46), -122), behind=True, lean=9, dx=-6, bob=7, feet=((11, 58, 0), (47, 58, 0)), mouth=1)
    return end(u, [K(u, **two((44, 12), 40), away=True, lean=-3, arcs=[S('gold', -110, 36, 40, 10, 44, 12)]), K(u, **two((36, 12), -70), away=True, behind=True, lean=-5, bob=1, arcs=[('gold', 40, 12, 40, 60, 280, 10, 1)]), w, dict(w, lean=13, bob=8, dx=-7), K(u, **two((47, 47), 140), lean=14, dx=7, bob=6, feet=LUNGE, mouth=1, arcs=[S('gold', 236, 136, 48, 15, 36, 42)], extra=dirt(56)),
                   K(u, **two((55, 26), 50), lean=2, dx=13, bob=0, feet=LUNGE, mouth=1, arcs=[S('gold', 200, 48, 54, 20, 36, 40)]), K(u, **two((46, 8), -4), away=True, lean=-13, dx=10, dy=-3, feet=WIDE, mouth=1), K(u, **two((46, 20), 4), away=True, lean=-6, dx=6, feet=WIDE)], 5, 0)
def kuznets(u):
    """стучит, как по наковальне: тук, тук и в полную силу"""
    H = lambda dx, **k: K(u, **{**Hg(54, 41, 112), **dict(off=(12, 40), lean=13, dx=dx, bob=3, feet=LUNGE, extra=rays(76, 42, r=3, R=9, q=20)), **k}); up = lambda y, dx: K(u, **Hg(47, y, 6), away=True, off=(12, 38), lean=0, dx=dx, bob=1, feet=WIDE)
    w = K(u, **Hg(37, 9, -46), away=True, behind=True, off=(8, 32), lean=-13, dx=0, bob=2, feet=((15, 58, 0), (45, 56, -14)), mouth=1)
    return end(u, [mix(K(u), w, .6), up(20, 3), w, H(5), up(24, 6), H(8), up(6, 7), H(12, lean=21, bob=6, mouth=1, arcs=[S('flame', -70, 108, 44, 14)], extra=rays(80, 44, 'flame', 4, 18, 11, 10))], 3)
def podmastere(u):
    """споткнулся, но наковальню удержал: она приходит врагу прямо в грудь"""
    w = K(u, off=(8, 44), oa=-24, **Hg(44, 45, 40), lean=-14, dx=-7, bob=4, feet=((12, 58, 0), (42, 56, -18)), blink=True)
    return end(u, [mix(K(u), w, .5), dict(w, lean=-8), w, K(u, off=(26, 36), oa=-8, **Hg(41, 40, 10), lean=14, dx=2, dy=-4, feet=RUN, mouth=1), K(u, off=(58, 34), oa=10, **Hg(34, 28, -50), behind=True, lean=27, dx=16, bob=3, feet=((-1, 55, 50), (47, 58, 0)), mouth=1, extra=rays(76, 32, 'linen', 6, 15, 9)),
                   K(u, off=(56, 38), oa=14, **Hg(35, 31, -44), behind=True, lean=26, dx=16, bob=5, feet=((-1, 56, 50), (47, 58, 0))), K(u, off=(30, 44), oa=4, **Hg(44, 40, 10), lean=11, dx=9, bob=3, feet=WIDE)], 4)
def oruzheynik(u):
    """молот слева, молот справа и третий, самый точный, острым концом в стык лат"""
    w = K(u, **Hg(25, 36, -80), behind=True, off=(13, 40), lean=-9, dx=-3, bob=2, feet=((15, 58, 0), (45, 57, -10)))
    return end(u, [mix(K(u), w, .5), dict(w, lean=-5), w, K(u, **Hg(56, 34, 86), off=(10, 37), lean=11, dx=8, feet=LUNGE, mouth=1, arcs=[S('steel', -96, 84, 42, 12, 36, 34)]), K(u, **Hg(56, 34, 132), off=(10, 37), lean=8, dx=8, feet=WIDE), K(u, **Hg(42, 7, -14), away=True, behind=True, off=(12, 30), lean=-8, dx=8, dy=-6, feet=TUCK, mouth=1),
                   K(u, **Hg(56, 42, 112), off=(10, 38), lean=20, dx=14, bob=5, feet=LUNGE, mouth=1, arcs=[S('gold', -78, 108, 46, 14)], extra=rays(82, 44, 'glow', 4, 15, 9)), K(u, **Hg(55, 44, 114), off=(10, 39), lean=18, dx=13, bob=5, feet=LUNGE)], 6)
def master_oruzheynik(u):
    """золотой молот раскаляется над головой и бьёт, как в день лучшей ковки"""
    w = K(u, **Hg(44, 10, 0), away=True, off=(34, 14), lean=-8, bob=-2, feet=WIDE, mouth=1, extra=rays(44, -14, 'flame', 7, 17, 10))
    return end(u, [K(u, **Hg(46, 26, 2), away=True, off=(36, 30), lean=-3), dict(w, extra=rays(44, -14, 'glow', 5, 11, 8)), w, K(u, **two((32, 6), -58), away=True, behind=True, lean=-14, dx=-3, bob=3, feet=((16, 58, 0), (45, 55, -18)), mouth=1),
                   K(u, **two((55, 43), 110), lean=22, dx=13, bob=6, feet=LUNGE, mouth=1, arcs=[S('flame', -84, 106, 50, 19)], extra=rays(84, 44, 'flame', 5, 22, 13)), K(u, **two((54, 45), 114), lean=21, dx=13, bob=6, feet=LUNGE, extra=rays(84, 44, 'glow', 9, 18, 10, 15)), K(u, **two((50, 42), 76), lean=9, dx=7, bob=3, feet=WIDE)], 4)
def bronnik(u):
    """щитом снизу в подбородок, молотом сверху по шлему"""
    w = K(u, off=(17, 45), oa=-10, **Hg(40, 44, 80), lean=9, dx=-3, bob=6, feet=CROUCH)
    return end(u, [mix(K(u), w, .5), dict(w, bob=4), w, K(u, off=(53, 26), oa=-14, **Hg(30, 34, -84), behind=True, lean=4, dx=11, bob=-1, feet=LUNGE, mouth=1), K(u, off=(20, 32), oa=-8, **Hg(38, 6, -36), away=True, behind=True, lean=-9, dx=9, dy=-5, feet=TUCK, mouth=1),
                   K(u, off=(9, 38), **Hg(56, 41, 108), lean=20, dx=14, bob=5, feet=LUNGE, mouth=1, arcs=[S('steel', -78, 104, 48, 15)], extra=dirt(82)), K(u, off=(10, 40), **Hg(55, 44, 112), lean=18, dx=13, bob=5, feet=LUNGE)], 5)
def bolt(knee, recoil):
    def f(u):
        q = dict(feet=KNEEL, bob=6) if knee else dict(feet=WIDE, bob=2); a = lambda **k: K(u, **{**dict(hand=(48, 34), wa=90, off=(33, 40), lean=3, **q), **k})
        return end(u, [K(u, hand=(46, 42), wa=30, off=(36, 40), lean=4, bob=2), K(u, hand=(44, 44), wa=20, off=(40, 34), lean=7, bob=4, feet=WIDE), a(lean=4, hand=(49, 33)), a(lean=5, hand=(49, 33)), a(hand=(48 - recoil, 31), wa=90 - recoil * 3, lean=-recoil * 1.4, dx=-recoil, mouth=1), a(hand=(48 - recoil * .7, 31), wa=90 - recoil * 2, lean=-recoil, dx=-recoil), a()], 4)
    return f
def molotoboets(u):
    """широкий удар сбоку, как по столбу: разворот всем телом"""
    w = K(u, **two((20, 38), -104), behind=True, lean=-12, dx=-5, bob=5, feet=((13, 58, 0), (46, 57, -12)))
    return end(u, [mix(K(u), w, .5), dict(w, lean=-7, bob=3), w, K(u, **two((40, 46), 170), lean=5, dx=3, bob=4, feet=WIDE, mouth=1, arcs=[S('linen', 250, 168, 44, 12, 34, 40)]), K(u, **two((57, 34), 86), lean=15, dx=12, bob=3, feet=LUNGE, mouth=1, arcs=[S('linen', 236, 84, 50, 17, 34, 38)]), K(u, **two((50, 22), 28), away=True, lean=3, dx=11, feet=WIDE, mouth=1), K(u, **two((42, 15), -24), away=True, behind=True, lean=-6, dx=7, feet=WIDE)], 4)
def shchitolom(u):
    """клюв молота цепляет край щита, рывок, и молот падает в открывшуюся грудь"""
    w = K(u, **two((38, 44), 106), lean=-15, dx=-5, bob=5, feet=((12, 58, 0), (43, 56, -16)), mouth=1)
    return end(u, [K(u, **two((54, 38), 96), lean=14, dx=9, bob=2, feet=LUNGE), K(u, **two((48, 41), 102), lean=0, dx=3, bob=4, feet=WIDE), w, K(u, **two((36, 5), -40), away=True, behind=True, lean=-9, dx=3, dy=-10, feet=TUCK, mouth=1),
                   K(u, **two((54, 43), 110), lean=22, dx=12, bob=6, feet=LUNGE, mouth=1, arcs=[S('steel', -84, 106, 50, 17)], extra=dirt(82)), K(u, **two((53, 45), 116), lean=21, dx=12, bob=6, feet=LUNGE), K(u, **two((50, 42), 80), lean=10, dx=7, bob=3, feet=WIDE)], 4, 5)
def stenolom(u):
    """молот до неба, прыжок и удар, от которого трескается земля"""
    w = K(u, **two((41, 14), -14), away=True, lean=-9, bob=6, feet=((13, 58, 0), (48, 58, 0)), mouth=1, extra=rays(35, -18, r=8, R=17, n=10))
    return end(u, [mix(K(u), w, .5), dict(w, extra=None, bob=3), w, K(u, **two((36, 9), -50), away=True, behind=True, lean=-10, dx=4, dy=-6, feet=TUCK, mouth=1), K(u, **two((38, 9), -44), away=True, behind=True, lean=-5, dx=8, dy=-9, feet=TUCK, mouth=1),
                   K(u, **two((54, 46), 112), lean=23, dx=9, bob=8, feet=((6, 58, 10), (50, 58, 0)), mouth=1, arcs=[S('gold', -88, 108, 54, 22)], extra=dirt(84, 11, 26)), K(u, **two((53, 47), 116), lean=22, dx=9, bob=8, feet=((6, 58, 10), (50, 58, 0)), extra=dirt(84, 11, 34)), K(u, **two((50, 43), 80), lean=11, dx=8, bob=4, feet=WIDE)], 5, 7)
MOVES = {'kr_' + f.__name__: (f, h) for f, h in ((oborvanets, 3), (krestyanin, 4), (drovosek, 4), (yunyy_viking, 5), (viking, 4), (berserk, 6), (dvuruchnik, 5), (khuskarl, 6), (rubaka, 5), (metatel_toporov, 4), (vyshibala, 5), (bogatyr, 5), (kuznets, 3), (podmastere, 4), (oruzheynik, 6), (master_oruzheynik, 4), (bronnik, 5), (molotoboets, 4), (shchitolom, 4), (stenolom, 5))}
MOVES.update(kr_mekhanik=(bolt(1, 3), 4), kr_inzhener=(bolt(0, 9), 4))


# ---------------------------------------------------------------- второй обычный удар
def P(u, *ks, th=96):
    r = rig.rest(u); out = []
    for i, k in enumerate(ks): q = dict(r); q.update(th=th, smear=None, pose='crit', shot=0, stride=0, k=1); q.update(k); q.update(hang=q['wa'], f=i, t=i / 9); out.append(q)
    return out
def side(u):
    """тяжёлым молотом сбоку, на уровне пояса"""
    return P(u, two((40, 40), -60, behind=True, lean=-3, bob=1), two((28, 42), -96, behind=True, lean=-8, dx=-3, bob=3), two((25, 44), -110, behind=True, lean=-11, dx=-5, bob=4, stride=-.4), two((44, 46), 160, lean=5, dx=4, bob=3, stride=.5, smear=(250, 160)), two((54, 41), 98, lean=13, dx=10, bob=3, stride=.9, mouth=1, smear=(200, 98)), two((54, 34), 74, lean=9, dx=9, bob=2, stride=.8), two((50, 32), 20, lean=3, dx=4, stride=.4), {})
def hook(u):
    """короткий удар обухом: рука не уходит за голову, топор тычет вперёд"""
    return P(u, Hg(46, 40, 0, lean=-3, bob=1), Hg(38, 36, 20, lean=-7, dx=-3, bob=2), Hg(35, 36, 34, lean=-9, dx=-5, bob=2, stride=-.4), Hg(48, 36, 50, lean=6, dx=5, stride=.5), Hg(58, 36, 62, lean=14, dx=12, bob=1, stride=1, mouth=1), Hg(57, 37, 60, lean=12, dx=11, bob=1, stride=.9), Hg(50, 40, 30, lean=4, dx=5, stride=.4), {})
def upper(u):
    """молотом снизу вверх"""
    return P(u, Hg(46, 46, 130, lean=2, bob=2), Hg(36, 48, 186, lean=6, dx=-2, bob=4), Hg(30, 48, 214, lean=9, dx=-4, bob=5, behind=True, stride=-.3), Hg(48, 48, 130, lean=6, dx=5, bob=3, stride=.5, smear=(214, 130)), Hg(57, 32, 64, lean=4, dx=11, stride=.9, mouth=1, smear=(170, 64)), Hg(54, 20, 26, lean=-2, dx=10, stride=.7, away=True), Hg(50, 32, 14, dx=4, stride=.3), {})
def under(u):
    """топор летит снизу, от бедра"""
    return P(u, Hg(46, 46, 150, lean=2, bob=1, f=0), Hg(34, 48, 200, lean=5, dx=-3, bob=3), Hg(27, 46, 230, lean=7, dx=-5, bob=4, behind=True, stride=-.4), Hg(44, 48, 150, lean=5, dx=3, bob=3, stride=.5), Hg(58, 38, 88, lean=7, dx=8, bob=1, stride=.9, mouth=1, shot=1), Hg(57, 28, 50, lean=2, dx=7, stride=.8), Hg(51, 38, 20, lean=1, dx=3, stride=.3), {}, th=90)
def armless(f):
    """топор улетел: рука пустая, пока он не достал новый"""
    def g(u):
        ks = f(u)
        for i in (4, 5, 6): ks[i]['gone'] = True
        return ks
    return g
def hip(u):
    """выстрел навскидку, от бедра"""
    b = dict(off=(33, 45))
    return P(u, dict(b, **Hg(46, 44, 60), lean=-2), dict(b, **Hg(43, 46, 80), lean=-4, bob=2), dict(b, **Hg(43, 46, 88), lean=-3, bob=3), dict(b, **Hg(44, 46, 90), lean=-2, bob=3), dict(b, **Hg(39, 44, 80), lean=-8, dx=-4, bob=3, mouth=1, shot=1), dict(b, **Hg(41, 45, 84), lean=-6, dx=-3, bob=3), dict(b, **Hg(45, 44, 60), lean=-1, bob=1), {}, th=90)
KICKS = {'kr_metatel_toporov=': (chop, engine.HIT)}      # обычный удар вблизи: броски в его листе нужны только умению
for f, ids in ((boot, 'oborvanets rubaka'), (butt, 'krestyanin dvuruchnik khuskarl'), (hook, 'drovosek oruzheynik'), (shove, 'yunyy_viking podmastere bronnik'), (offaxe, 'viking berserk'), (fist, 'vyshibala kuznets'), (side, 'bogatyr molotoboets shchitolom stenolom'), (upper, 'master_oruzheynik'), (lambda u: held(under(u)), 'metatel_toporov'), (hip, 'mekhanik inzhener')):
    for i in ids.split(): KICKS['kr_' + i] = (f, engine.HIT)

_ = lambda w, *k, **o: dict(w=w, k=[list(z) for z in k], **o)
FX = dict(
    kr_oborvanets=_(160, ['fx', 0, 'star_steel', 1, -6, -10], ['fx', 170, 'star_steel', 1, 8, 0], ['fx', 340, 'star_steel'], ['fx', 340, 'puff', 1, 0, 26], ['fling', 0, 'nudge', 160], ['fling', 170, 'nudge', 160], ['fling', 340, 'shiver', 320], ['snd', 0, 'wood_hit@1.2'], ['snd', 170, 'wood_hit@1.1'], ['snd', 340, 'wood_hit'], size=.6, calm=1),
    kr_krestyanin=_(200, ['fx', 0, 'star_steel', 1, 0, 8], ['fx', 90, 'puff', 1, 0, 26], ['fling', 60, 'lift', 640], ['wave', 640, 'wave_dust'], ['quake', 640, 4], ['snd', 0, 'stab@.9'], ['snd', 640, 'blunt_hit@.8'], size=.65, calm=1),
    kr_drovosek=_(240, ['fx', 0, 'slash_steel', 1, 0, 0, .5], ['fx', 40, 'shards_bone', 1, 0, 10], ['wave', 40, 'wave_dust'], ['quake', 0, 6], ['fling', 0, 'hop', 380], ['snd', 0, 'wood_hit@.7+flesh_hit'], size=.7),
    kr_yunyy_viking=_(240, ['fx', -170, 'star_steel', 1, 0, -10], ['fling', -170, 'nudge', 150], ['fx', 0, 'slash_steel', 1, 0, 0, .4], ['wave', 40, 'wave_dust'], ['quake', 0, 5], ['snd', -170, 'shield_block'], ['snd', 0, 'sword_clash@.8+flesh_hit'], size=.8),
    kr_viking=_(300, ['fx', 0, 'cross_red'], ['fx', 60, 'star_steel'], ['fling', 0, 'back', 440], ['quake', 0, 7], ['snd', -420, 'sword_clash@1.3'], ['snd', 0, 'flesh_hit@.8+sword_clash@.8'], size=.9),
    kr_berserk=_(380, ['fx', -240, 'slash_red'], ['fx', -120, 'slash_red', -1], ['fx', 0, 'slash_red', 1, 0, 0, .5], ['fx', 60, 'claws_red'], ['wave', 40, 'wave_dust'], ['quake', 0, 14], ['fling', 0, 'trip', 560], ['snd', -420, 'giant@1.3'], ['snd', -160, 'whirlwind*.7'], ['snd', 0, 'flesh_hit@.7+sword_clash@.65']),
    kr_dvuruchnik=_(320, ['fx', 0, 'slash_steel', 1, 0, 0, .4], ['fx', 40, 'shards_stone', 1, 0, 14], ['wave', 40, 'wave_dust'], ['quake', 0, 11], ['fling', 0, 'back', 460], ['snd', 0, 'sword_clash@.65+stone_hit*.6']),
    kr_khuskarl=_(400, ['fx', -250, 'slash_gold'], ['fx', 0, 'slash_gold', 1, 0, 0, .4], ['fx', 70, 'shards_gold', 1, 0, 8], ['wave', 40, 'wave_gold'], ['quake', 0, 18], ['fling', 0, 'trip', 580], ['snd', -260, 'whirlwind*.6'], ['snd', 0, 'sword_clash@.55+gold_heavy*.6+stone_hit*.5']),
    kr_rubaka=_(220, ['fx', -170, 'slash_steel', 1, 0, 0, .5], ['fx', 0, 'slash_steel', 1, 0, 4, 2.4], ['fx', 60, 'star_steel'], ['fling', 0, 'nudge', 360], ['snd', -170, 'light_steel@.8'], ['snd', 0, 'sword_clash+flesh_hit*.6'], size=.75),
    kr_metatel_toporov=_(280, ['fx', 0, 'star_red'], ['fx', 40, 'slash_steel', 1, 0, 0, .4], ['fling', 0, 'back', 520], ['quake', 0, 5], ['snd', 0, 'sword_clash@.8+flesh_hit'], size=.9),
    kr_vyshibala=_(300, ['fx', -170, 'star_steel', 1, 0, -16], ['fling', -170, 'shiver', 160], ['fx', 0, 'star_gold', 1, 4, -12], ['fx', 0, 'puff', 1, 0, 26], ['fling', 0, 'hop', 520], ['quake', 0, 6], ['snd', -170, 'bone_hit@.7'], ['snd', 0, 'blunt_hit@.7+wood_hit']),
    kr_bogatyr=_(420, ['fx', 0, 'star_gold'], ['fx', 0, 'shards_stone', 1, 0, 16], ['wave', 0, 'wave_dust'], ['fling', 0, 'lift', 780], ['wave', 760, 'wave_dust'], ['quake', 0, 10], ['quake', 760, 18], ['snd', -420, 'whirlwind*.8@.8'], ['snd', 0, 'blunt_hit@.55+giant*.5'], ['snd', 760, 'stone_hit@.6+quake*.6']),
    kr_kuznets=_(200, ['fx', 0, 'star_steel', 1, -4, 0], ['fx', 170, 'star_steel', 1, 6, -8], ['fx', 340, 'star_fire'], ['fx', 340, 'shards_fire'], ['fling', 340, 'back', 380], ['snd', 0, 'light_steel@.8'], ['snd', 170, 'light_steel@.9'], ['snd', 340, 'armor_hit@.7+fire_hit*.4'], size=.65),
    kr_podmastere=_(240, ['fx', 0, 'star_steel'], ['fx', 0, 'puff', 1, 0, 26], ['fling', 0, 'back', 560], ['quake', 0, 7], ['snd', 0, 'armor_hit@.6+gold_hit*.5@.6'], size=.8),
    kr_oruzheynik=_(300, ['fx', -250, 'star_steel', 1, -6, 0], ['fling', -250, 'nudge', 150], ['fx', 0, 'star_gold'], ['fx', 40, 'shards_glass'], ['fling', 0, 'back', 380], ['quake', 0, 6], ['snd', -250, 'armor_hit@1.1'], ['snd', 0, 'armor_break*.8+light_steel'], size=.85),
    kr_master_oruzheynik=_(420, ['fx', 0, 'star_fire'], ['fx', 40, 'shards_fire'], ['fx', 90, 'burst'], ['wave', 40, 'wave_gold'], ['burn', 200], ['quake', 0, 16], ['fling', 0, 'back', 540], ['snd', -420, 'fireball_cast*.7'], ['snd', 0, 'gold_heavy@.7+explosion_big*.5']),
    kr_bronnik=_(380, ['fx', -170, 'star_steel', 1, 0, -14], ['fling', -170, 'hop', 170], ['fx', 0, 'star_gold', 1, 0, -10], ['fx', 40, 'shards_stone'], ['wave', 40, 'wave_dust'], ['quake', 0, 13], ['fling', 0, 'trip', 520], ['snd', -170, 'shield_block@.8'], ['snd', 0, 'armor_break@.8+blunt_hit@.7']),
    kr_mekhanik=_(260, ['aim', -420], ['more', 0, 2, 130], ['fx', 0, 'star_steel'], ['fx', 130, 'star_steel', 1, 6, -10], ['fx', 260, 'star_gold', 1, -5, 8], ['fling', 260, 'nudge', 360], ['snd', -300, 'crank'], ['snd', 130, 'pierce@1.1'], ['snd', 260, 'pierce'], shot=dict(fast=1.3, trail='c8f0ff'), size=.8),
    kr_inzhener=_(400, ['aim', -420], ['fx', 0, 'star_fire'], ['fx', 40, 'burst'], ['fx', 40, 'shards_stone'], ['wave', 40, 'wave_dust'], ['quake', 0, 14], ['fling', 0, 'back', 620], ['snd', -400, 'crank@.8'], ['snd', 0, 'explosion_big*.8+pierce@.7'], shot=dict(big=1.7, fast=1.3, trail='ffb050')),
    kr_molotoboets=_(260, ['fx', 0, 'star_steel'], ['fx', 0, 'puff', 1, 0, 26], ['fling', 0, 'back', 600], ['quake', 0, 7], ['snd', 0, 'blunt_hit@.65+bone_hit*.6'], size=.8),
    kr_shchitolom=_(330, ['fx', -340, 'star_steel', 1, 0, -4], ['fling', -300, 'drag', 240], ['fx', 0, 'star_gold'], ['fx', 40, 'shards_glass'], ['fx', 60, 'shards_stone', 1, 0, 12], ['wave', 40, 'wave_dust'], ['quake', 0, 10], ['snd', -320, 'chain*.7'], ['snd', 0, 'armor_break@.8+stone_hit*.6']),
    kr_stenolom=_(440, ['fx', 0, 'star_gold'], ['fx', 0, 'shards_stone', 1, 0, 8], ['fx', 80, 'shards_stone', -1, 0, 14], ['wave', 0, 'wave_dust'], ['wave', 110, 'wave_dust'], ['wave', 220, 'wave_dust'], ['quake', 0, 26], ['fling', 0, 'hop', 560], ['snd', 0, 'quake+stone_hit@.55+giant*.5']))
