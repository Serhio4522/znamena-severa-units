"""Критические и вторые удары ветки Убийцы. Позы как в crits_pa.py: кадр 2 — вершина замаха. FX — что происходит у цели на странице."""
import engine, rig, assassins, anyone, bows
from crits_pa import K as K_, mix, back, STAND, WIDE, LUNGE, KNEEL, TUCK, FLY, RUN, RUN2, CROUCH, LEGUP
from crits_op import two, rays, done
from crits_two import boot, backhand, fist
from kit import d
anyone.dress(assassins)
K = K_
S = lambda m, q0, q1, R=44, w=12, x=38, y=30: (m, x, y, R, q0, q1, w)
H = lambda x, y, q, **k: dict(hand=(x, y), wa=q, **k)
O = lambda x, y, q=0: dict(off=(x, y), oa=q + 30)      # левый клинок: угол от вертикали
def end(u, ks, hit, reach=0): return done(u, ks + [back(u, ks[-1], .5), K(u)], hit, reach)
def fade(k, s): return dict(k, sheer=s)
def dots(x, y, m, n=5, r=4, R=12, q=0): return lambda a, p, u: [a.E(m, x + d(q + i * 360 / n)[0] * (R if i % 2 else r + 4), y + d(q + i * 360 / n)[1] * (R if i % 2 else r + 4), 1.7, 1.7, vol=0, ink=False, lift=1) for i in range(n)]
def coin(x, y): return lambda a, p, u: (a.E('gold', x, y, 2.8, 2.8, vol=1), a.tone('white', 4, x - 1, y - 1))


def nayomnik(u):
    """подбросил монету, враг поднял глаза, и меч снизу вверх. Монету поймать успел"""
    w = K(u, off=(13, 22), **H(32, 46, 200), behind=True, lean=-5, bob=3, feet=CROUCH, extra=coin(15, -8))
    return end(u, [K(u, off=(14, 30), **H(44, 45, 130), lean=2, bob=2, extra=coin(15, 14)), dict(w, extra=coin(15, 2)), w, K(u, off=(12, 26), **H(46, 48, 140), lean=9, dx=6, bob=4, feet=RUN, extra=coin(15, -4)), K(u, off=(10, 30), **H(57, 27, 52), lean=6, dx=12, feet=LUNGE, mouth=1, arcs=[S('steel', 206, 50, 46, 13, 38, 38)], extra=coin(14, 6)),
                   K(u, off=(13, 23), **H(52, 14, 14), away=True, lean=-2, dx=9, feet=WIDE), K(u, off=(14, 26), **H(50, 26, 20), lean=-2, dx=5, feet=WIDE)], 4)
def ten(u):
    """растаял в дыму и вышел уже вплотную к врагу"""
    w = fade(K(u, **H(40, 44, 200), off=(18, 34), lean=6, bob=6, dx=-3, feet=CROUCH), .75)
    return end(u, [K(u, **H(44, 42, 120), lean=4, bob=3, feet=CROUCH), fade(dict(w, dx=-1), .4), w, fade(K(u, **H(42, 30, 190), lean=10, dx=9, bob=4, feet=RUN), .92), K(u, **H(57, 44, 112), off=(9, 32), lean=21, dx=16, bob=5, feet=LUNGE, arcs=[S('moon', -50, 110, 38, 11)]), K(u, **H(56, 46, 116), off=(9, 33), lean=20, dx=15, bob=5, feet=LUNGE),
                   K(u, **H(46, 42, 70), lean=5, dx=7, bob=4, feet=CROUCH)], 4)
def nindzya(u):
    """подскок в три роста и разрез сверху донизу"""
    w = K(u, **two((30, 30), -60), behind=True, lean=-6, bob=7, feet=CROUCH)
    return end(u, [mix(K(u), w, .6), dict(w, bob=5), w, K(u, **two((34, 14), -40), behind=True, away=True, lean=-9, dy=-17, dx=4, feet=TUCK), K(u, **two((40, 6), -20), away=True, lean=3, dy=-21, dx=9, feet=FLY), K(u, **two((54, 46), 118), lean=22, dx=15, bob=8, feet=KNEEL, arcs=[S('blood', -64, 116, 48, 15)]),
                   K(u, **two((53, 47), 120), lean=20, dx=14, bob=8, feet=KNEEL), K(u, **H(48, 40, 70), lean=6, dx=8, bob=5, feet=CROUCH)], 5)
def nochnoy(u):
    """два клинка из-за спины накрест: на враге остаётся полумесяц"""
    w = K(u, **H(26, 14, -70), **O(36, 14, 70), away=True, behind=True, lean=-9, dy=-7, feet=TUCK)
    return end(u, [K(u, **H(38, 28, -30), **O(24, 28, 30), away=True, bob=4, feet=CROUCH), dict(w, dy=-3), w, K(u, **H(38, 12, -20), **O(26, 12, -10), away=True, lean=6, dx=6, dy=-6, feet=FLY), K(u, **H(56, 45, 120), **O(50, 30, 58), lean=19, dx=14, bob=4, feet=LUNGE, arcs=[S('moon', -70, 118, 44, 13), S('moon', 196, 52, 42, 10, 40, 38)]),
                   K(u, **H(54, 47, 128), **O(50, 24, 40), lean=17, dx=13, bob=4, feet=LUNGE), K(u, **H(50, 42, 60), **O(20, 36), lean=6, dx=7, bob=2, feet=WIDE)], 4)
def prizrak(u):
    """прошёл сквозь врага и обратно: два удара, а шаг слышен один"""
    w = fade(K(u, **H(36, 40, 96), **O(20, 40, 90), lean=-10, dx=-6, bob=4, feet=((14, 58, 0), (43, 56, -16))), .35)
    return end(u, [mix(K(u), w, .5), dict(w, lean=-5), w, fade(K(u, **H(54, 40, 92), **O(44, 42, 90), lean=22, dx=12, bob=3, feet=FLY), .7), fade(K(u, **H(58, 38, 90), **O(52, 44, 96), lean=24, dx=18, bob=3, feet=LUNGE, arcs=[S('aqua', 20, 96, 44, 11), S('aqua', 170, 100, 42, 9)]), .85), fade(K(u, **H(50, 26, 40), **O(30, 28, -20), lean=4, dx=15, feet=TUCK, dy=-6), .9),
                   K(u, **H(57, 42, 112), **O(48, 45, 118), lean=19, dx=13, bob=4, feet=LUNGE, arcs=[S('moon', -60, 110, 46, 13)]), K(u, **H(50, 42, 60), **O(20, 38), lean=6, dx=7, bob=2, feet=WIDE)], 6)
def lovets(u):
    """пригвоздил к земле саму тень врага"""
    w = K(u, **H(46, 6, 176), away=True, off=(13, 26), lean=-9, dy=-9, dx=2, feet=TUCK, mouth=1)
    return end(u, [K(u, **H(50, 24, 120), away=True, bob=3, feet=CROUCH), dict(w, dy=-4), w, dict(w, dx=6, dy=-10, lean=0), K(u, **H(56, 47, 166), off=(11, 34), lean=22, dx=12, bob=8, feet=KNEEL, mouth=1, extra=rays(72, 58, 'glow', 4, 14, 9)), K(u, **H(56, 48, 166), off=(11, 35), lean=22, dx=12, bob=8, feet=KNEEL, extra=rays(72, 58, 'glow', 8, 17, 9, 20)), K(u, **H(50, 42, 90), lean=7, dx=7, bob=4, feet=CROUCH)], 4)
def oko(u):
    """фонарём в лицо, враг слепнет, и кривой клинок проходит от плеча до бедра"""
    w = K(u, off=(50, 20), **H(30, 38, -86), behind=True, lean=4, dx=2, bob=1, feet=WIDE, extra=rays(50, 34, 'glow', 11, 24, 12))
    return end(u, [K(u, off=(38, 26), **H(38, 40, -60), behind=True, lean=-2), dict(w, extra=rays(50, 34, 'glow', 9, 15, 10)), w, K(u, off=(20, 26), **H(38, 8, -40), away=True, behind=True, lean=-6, dx=5, dy=-4, feet=TUCK, mouth=1), K(u, off=(8, 34), **H(56, 44, 118), lean=20, dx=13, bob=5, feet=LUNGE, mouth=1, arcs=[S('glow', -70, 114, 48, 15)]), K(u, off=(8, 36), **H(54, 47, 126), lean=18, dx=12, bob=5, feet=LUNGE), K(u, **H(49, 42, 70), lean=6, dx=6, bob=2, feet=WIDE)], 4)
def uskolzayushchiy(u):
    """кувырок врагу под ноги и нож снизу"""
    w = K(u, **H(42, 46, 130), off=(20, 40), lean=14, bob=8, dx=-4, feet=CROUCH)
    return end(u, [mix(K(u), w, .6), dict(w, lean=8, bob=6), w, K(u, **H(42, 40, 150), off=(22, 40), spin=130, dx=3, dy=6, feet=TUCK), K(u, **H(42, 40, 150), off=(22, 40), spin=290, dx=10, dy=5, feet=TUCK), K(u, **H(55, 20, 34), off=(12, 40), away=True, lean=2, dx=13, dy=-7, feet=TUCK, mouth=1, arcs=[S('lime', 196, 34, 44, 12, 38, 38)]),
                   K(u, **H(51, 13, 8), off=(12, 38), away=True, lean=-6, dx=10, dy=-3, feet=TUCK), K(u, **H(49, 34, 30), lean=0, dx=6, bob=3, feet=CROUCH)], 5)
def neulovimyy(u):
    """левый, правый, левый, правый: пять ножей быстрее одного вздоха"""
    R = lambda x, y, q, dx, **k: K(u, **H(x, y, q), **O(20, 34, 70), lean=16, dx=dx, bob=3, feet=LUNGE, **k); L = lambda x, y, q, dx, **k: K(u, **H(33, 34, 70), **O(x, y, q), behind=False, lean=13, dx=dx, bob=3, feet=LUNGE, **k)
    w = K(u, **H(30, 36, 80), **O(14, 34, 80), lean=-9, dx=-5, bob=5, feet=CROUCH)
    return end(u, [mix(K(u), w, .6), dict(w, lean=-5), w, L(56, 32, 86, 6), R(58, 38, 92, 8), L(57, 42, 98, 10), R(59, 32, 84, 13, mouth=1, arcs=[S('emer', 30, 88, 42, 10)]), K(u, **H(54, 42, 110), **O(48, 44, 110), lean=19, dx=14, bob=4, feet=LUNGE, arcs=[S('emer', -50, 108, 42, 12)])], 3)
def otravitel(u):
    """окунул нож во флакон и медленно, со вкусом, повернул его в ране"""
    w = K(u, **H(40, 33, -28), off=(32, 38), away=True, lean=-6, bob=2, extra=dots(37, 18, 'tox', 7, 3, 10))
    return end(u, [K(u, **H(42, 38, -20), off=(30, 40), away=True), dict(w, extra=dots(37, 20, 'tox', 5, 2, 7)), w, K(u, **H(32, 40, 90), off=(16, 38), lean=-9, dx=-4, bob=4, feet=((14, 58, 0), (43, 57, -10))), K(u, **H(58, 41, 92), off=(9, 34), lean=20, dx=14, bob=4, feet=LUNGE, extra=dots(82, 40, 'tox', 8, 4, 14)), K(u, **H(58, 40, 100), off=(9, 34), lean=22, dx=15, bob=4, feet=LUNGE, extra=dots(82, 40, 'tox', 8, 8, 19, 25)),
                   K(u, **H(48, 42, 70), lean=6, dx=7, bob=2, feet=WIDE)], 4)
def naemnyy(u):
    """прыгнул врагу на плечи и вогнал оба клинка сверху"""
    w = K(u, **H(45, 9, 168), **O(17, 9, 168), away=True, lean=-6, dy=-14, dx=3, feet=TUCK, mouth=1)
    return end(u, [K(u, **H(46, 42, 120), **O(16, 42, 120), lean=6, bob=7, feet=CROUCH), dict(w, dy=-8), w, dict(w, dx=9, dy=-16, lean=4), K(u, **H(57, 40, 146), **O(47, 42, 146), lean=20, dx=14, bob=4, feet=LUNGE, mouth=1, arcs=[S('blood', -40, 128, 42, 12)]), K(u, **H(57, 43, 146), **O(47, 45, 146), lean=20, dx=14, bob=6, feet=LUNGE), K(u, **H(50, 42, 60), **O(18, 40), lean=6, dx=7, bob=2, feet=WIDE)], 4)
def assasin(u):
    """прыжок веры: руки в стороны, и клинок входит точно под шлем"""
    w = K(u, hand=(58, 24), wa=70, off=(4, 24), lean=-4, dy=-15, dx=2, feet=((18, 54, 40), (42, 52, -20)))
    return end(u, [K(u, **H(44, 44, 120), off=(18, 44), lean=8, bob=7, feet=CROUCH), dict(w, dy=-8), w, dict(w, dx=8, dy=-18, lean=10), K(u, hand=(56, 38), wa=122, off=(44, 30), lean=25, dx=14, bob=5, feet=((4, 57, 50), (48, 58, 0)), arcs=[S('white', -20, 116, 42, 9)]), K(u, hand=(56, 41), wa=124, off=(44, 33), lean=25, dx=14, bob=7, feet=((4, 57, 50), (48, 58, 0))), K(u, **H(49, 42, 60), lean=8, dx=8, bob=4, feet=CROUCH)], 4)
def master_gildii(u):
    """раскрыл договор, поставил печать, и пламенный меч забирает долг"""
    w = K(u, off=(44, 27), **H(50, 14, 10), away=True, lean=-4, bob=-1, feet=WIDE, extra=rays(46, 27, 'blood', 11, 20, 12))
    return end(u, [K(u, off=(38, 32), **H(50, 24, 6), away=True), dict(w, extra=None), w, K(u, off=(14, 32), **H(33, 10, -60), away=True, behind=True, lean=-13, dx=-3, bob=2, feet=((15, 58, 0), (45, 55, -18)), mouth=1), K(u, off=(8, 32), **H(56, 43, 112), lean=22, dx=13, bob=5, feet=LUNGE, mouth=1, arcs=[S('blood', -80, 108, 52, 17), S('gold', -60, 106, 46, 6)]), K(u, off=(9, 35), **H(54, 46, 120), lean=20, dx=12, bob=5, feet=LUNGE), K(u, **H(50, 41, 70), lean=8, dx=7, bob=2, feet=WIDE)], 4)
def alkhimik(u):
    """взболтал самую большую колбу двумя руками и запустил через голову"""
    sh = lambda y, l: K(u, hand=(44, y), wa=0, off=(33, y + 3), lean=l, bob=1)
    w = K(u, hand=(37, 9), wa=0, off=(26, 11), away=True, lean=-14, dx=-4, bob=3, feet=((15, 58, 0), (44, 55, -18)))
    ks = end(u, [sh(38, -3), sh(32, 3), w, K(u, hand=(48, 6), wa=0, off=(36, 9), away=True, lean=2, dx=3, dy=-8, feet=TUCK), K(u, hand=(59, 20), wa=20, off=(46, 24), away=True, lean=14, dx=9, dy=-3, feet=FLY), K(u, hand=(57, 38), wa=30, off=(42, 40), lean=16, dx=9, bob=3, feet=LUNGE), K(u, **H(54, 48, 16), lean=5, dx=5, feet=WIDE)], 4)
    for i in (5, 6): ks[i]['gone'] = True
    return ks
def duelyant(u):
    """поклон, три укола в три пуговицы и взмах: следующий"""
    P_ = lambda y, dx, **k: K(u, hand=(58, y), wa=88 + (y - 38), off=(8, 28), lean=15, dx=dx, bob=2, feet=LUNGE, smear='line', quiet=1, **k); R_ = lambda dx: K(u, **H(42, 38, 86), off=(10, 27), lean=4, dx=dx, bob=2, feet=WIDE)
    w = K(u, **H(46, 26, 2), away=True, off=(12, 36), lean=9, bob=2)
    return end(u, [K(u, **H(48, 34, 10), lean=0), w, R_(-3), P_(32, 7), R_(5), P_(39, 10), R_(8), P_(46, 13, mouth=1)], 3)
def fekhtovalshchik(u):
    """шпага к шляпе, шаг, шаг и выпад длиной в две жизни"""
    w = K(u, **H(30, 38, 88), off=(10, 22), lean=-14, dx=-8, bob=5, feet=((11, 58, 0), (45, 57, -12)))
    return end(u, [K(u, **H(45, 27, 0), away=True, off=(13, 40), lean=-2), dict(w, lean=-8, bob=3), w, K(u, **H(42, 38, 90), off=(8, 24), lean=12, dx=2, dy=-3, feet=RUN), K(u, **H(63, 38, 91), off=(0, 28), lean=26, dx=19, bob=8, feet=((-4, 57, 42), (54, 58, 0)), mouth=1, smear='line', quiet=1, extra=rays(98, 40, 'aqua', 4, 14, 9)), K(u, **H(62, 38, 91), off=(0, 29), lean=25, dx=19, bob=8, feet=((-4, 57, 42), (54, 58, 0))), K(u, **H(52, 36, 40), off=(10, 34), lean=8, dx=9, bob=3, feet=WIDE)], 4, 6)
def master_klinka(u):
    """меч в ножнах, шляпа на глаза. Одна черта. Враг понимает, что случилось, только когда меч снова убран"""
    w = K(u, **H(27, 45, -118), behind=True, off=(20, 45), lean=13, dx=-6, bob=6, blink=True, stride=.5)
    ln = lambda n: lambda a, p, u: (a.flat('ice', 3, -34, 37, 40, 37 - n, 112, 36, 40, 37 + n), a.flat('white', 4, -20, 37, 40, 37 - n * .5, 98, 36, 40, 37 + n * .5))
    return end(u, [mix(K(u), w, .6), dict(w, lean=9, bob=4), w, dict(w, lean=17, dx=-7, bob=7), K(u, **H(61, 34, 74), off=(6, 38), lean=19, dx=18, bob=5, extra=ln(5), arcs=[S('ice', -110, 72, 54, 15, 32, 38)]), K(u, **H(60, 32, 66), off=(6, 38), lean=17, dx=18, bob=5, extra=ln(1.6)), K(u, **H(50, 22, -30), off=(16, 44), away=True, lean=3, dx=12, bob=3), K(u, **H(30, 43, -112), behind=True, off=(20, 44), lean=7, dx=6, bob=3, blink=True)], 4)
def tantsuyushchiy(u):
    """взлетает, трижды оборачивается в алом шёлке и падает вместе с клинком"""
    C = 31; A = lambda l, h, rx, ry, q0, q1, w, m, f=0: (l, C, h, rx, ry, q0, q1, w, m, f)
    right = dict(hand=(50, 38), wa=82, off=(11, 33), hair=4); left = dict(hand=(12, 38), wa=-82, off=(49, 33), turned=1)
    ks = [K(u, **H(40, 46, 120), off=(16, 32), bob=5, lean=-5, silk=(-5, -4, -11, 0, -15, 7, -20, 6), flare=1), K(u, **right, dy=-6, silk=(-7, 3, -12, -4, -19, -3, -25, 4), flare=5, arcs=[A('fx', 50, 40, 13, 262, 98, 9, 'moon')]),
          K(u, **left, dy=-13, silk=(7, 4, 13, -3, 20, -1, 27, 5), flare=7, arcs=[A('fxback', 44, 44, 15, 92, -84, 10, 'moon'), A('fx', 42, 45, 15, 180, 268, 10, 'gold')]), K(u, **right, dy=-18, dx=4, silk=(-7, 5, -13, -1, -20, 3, -27, -2), flare=7, arcs=[A('fxback', 38, 47, 16, 272, 446, 11, 'gold'), A('fx', 41, 46, 16, 92, 268, 11, 'moon')]),
          K(u, **H(38, 4, -24), off=(18, 20), away=True, dy=-20, dx=8, lean=-6, hair=2, flare=6, silk=(-6, -5, -13, -2, -18, -9, -26, -8), arcs=[A('fx', 38, 41, 40, 190, 330, 9, 'moon', 1)]),
          K(u, **H(56, 44, 108), off=(8, 28), lean=16, dx=13, bob=5, stride=.9, mouth=1, flare=7, hair=6, silk=(-7, 4, -13, -3, -22, 1, -29, -5, -36, -2), thrust=1, arcs=[('fx', 38, 34, 52, 52, -80, 106, 18, 'gold', 0), ('fx', 38, 34, 45, 45, -40, 104, 8, 'moon', 0)]),
          K(u, **H(55, 46, 112), off=(9, 31), lean=15, dx=13, bob=5, stride=.9, flare=3, hair=3, silk=(-6, 7, -13, 5, -19, 11, -28, 8), thrust=2, arcs=[('fx', 38, 34, 52, 52, -30, 106, 15, 'gold', 1)]), K(u, **H(50, 37, 196), off=(12, 38), lean=2, dx=6, bob=1, flare=1, silk=(-5, 4, -11, 6, -12, 13, -18, 15), arcs=[('fx', 50, 36, 27, 27, 40, 188, 6, 'moon', 1)])]
    return dance(u, ks + [back(u, ks[-1], .5), K(u)], 5)
def dance(u, ks, hit):
    out = done(u, ks, hit)
    for a, b in zip(out, ks): a['stride'] = b.get('stride', 0); a.pop('feet', None)
    for k in out[:-1]: [k.setdefault(n, 0) for n in ('flare', 'hair', 'turned', 'thrust')]
    return out
def stride(f):      # широкие штаны вместо ступней
    def g(u):
        ks = f(u); return ks
    return g
MOVES = {'ub_' + f.__name__: (f, h) for f, h in ((nayomnik, 4), (ten, 4), (nindzya, 5), (nochnoy, 4), (prizrak, 6), (lovets, 4), (oko, 4), (uskolzayushchiy, 5), (neulovimyy, 3), (otravitel, 4), (naemnyy, 4), (assasin, 4), (master_gildii, 4), (alkhimik, 4), (duelyant, 3), (fekhtovalshchik, 4), (master_klinka, 4), (tantsuyushchiy, 5))}
MOVES['ub_master_yadov'] = (alkhimik, 4)


# ---------------------------------------------------------------- второй обычный удар (и третий у мастеров)
def P(u, *ks, th=96):
    r = rig.rest(u); out = []
    for i, k in enumerate(ks): q = dict(r); q.update(th=th, smear=None, pose='crit', shot=0, stride=0, k=1); q.update(k); q.update(hang=q['wa'], f=i, t=i / 9); out.append(q)
    return out
def left(u):
    """клинком в левой руке: короткий тычок поверх правого"""
    b = H(44, 45, 70)
    return P(u, dict(b, **O(14, 38, 30), lean=-3), dict(b, **O(9, 34, 60), lean=-9, dx=-3, bob=1), dict(b, **O(7, 33, 74), lean=-12, dx=-5, bob=2, stride=-.4), dict(b, **O(34, 32, 82), lean=5, dx=5, stride=.5), dict(b, **O(57, 33, 90), lean=16, dx=12, bob=1, stride=1), dict(b, **O(55, 34, 92), lean=14, dx=11, bob=1, stride=.9), dict(b, **O(30, 39, 30), lean=4, dx=4, stride=.4), {})
def rib(u):
    """присел и коротко снизу, под рёбра"""
    return P(u, H(46, 46, 120, lean=3, bob=2), H(36, 48, 140, lean=7, dx=-3, bob=5), H(32, 48, 150, lean=9, dx=-5, bob=6, stride=-.3), H(46, 47, 100, lean=9, dx=5, bob=4, stride=.6), H(58, 38, 66, lean=9, dx=13, bob=2, stride=1, smear=(150, 66)), H(56, 34, 54, lean=6, dx=12, bob=1, stride=.9), H(50, 38, 40, lean=3, dx=5, stride=.4), {})
def lamp(u):
    """фонарём наотмашь: тяжёлый, железный и горит"""
    b = H(42, 45, 80)
    return P(u, dict(b, off=(10, 28), lean=-4), dict(b, off=(6, 20), lean=-10, dx=-3, bob=1), dict(b, off=(5, 16), lean=-13, dx=-5, bob=2, stride=-.4), dict(b, off=(34, 15), lean=6, dx=5, stride=.6), dict(b, off=(58, 22), lean=15, dx=11, bob=1, stride=1, mouth=1), dict(b, off=(57, 28), lean=13, dx=10, bob=1, stride=.9), dict(b, off=(28, 34), lean=4, dx=4, stride=.4), {})
def flick(u):
    """Дуэлянт: хлёсткий удар кистью, крест-накрест"""
    return P(u, H(46, 32, 0, lean=-3, off=(11, 32)), H(41, 22, -40, away=True, lean=-7, dx=-2, off=(10, 30)), H(39, 20, -56, away=True, lean=-9, dx=-4, bob=1, off=(9, 28)), H(50, 26, 30, lean=4, dx=5, stride=.6, off=(9, 28), smear=(-60, 30)), H(57, 36, 100, lean=10, dx=10, stride=1, off=(8, 28), smear=(-20, 98), mouth=1), H(54, 40, 126, lean=8, dx=9, stride=.9, off=(9, 30)), H(50, 38, 60, lean=3, dx=4, stride=.4), {})
def low(u):
    """Фехтовальщик: выпад под защиту, почти на шпагат"""
    f = ((0, 57, 34), (50, 58, 0))
    return P(u, H(44, 38, 80, lean=-3, off=(11, 32)), H(34, 42, 92, lean=-8, dx=-4, bob=3, off=(10, 26)), H(31, 43, 94, lean=-10, dx=-6, bob=4, off=(9, 24)), H(46, 44, 98, lean=10, dx=4, bob=5, off=(6, 26), stride=.6), H(60, 46, 98, lean=19, dx=14, bob=8, off=(3, 28), feet=f, smear='line', mouth=1), H(59, 46, 98, lean=18, dx=13, bob=8, off=(3, 29), feet=f), H(50, 41, 60, lean=6, dx=6, bob=3, stride=.6), {})
def rise(u):
    """Мастер клинка, второй удар: из нижней стойки вверх через всего врага"""
    return P(u, two((44, 46), 130, lean=3, bob=2), two((30, 47), 196, lean=6, bob=4, dx=-3, behind=True), two((25, 45), 222, lean=9, bob=5, dx=-5, behind=True, stride=-.4), two((46, 47), 132, lean=8, bob=3, dx=5, stride=.6, arcs=[S('ice', 230, 130, 50, 11, 36, 38)]), two((56, 26), 48, lean=3, dx=10, stride=1, away=True, arcs=[S('ice', 206, 46, 54, 16, 36, 38)]), two((49, 11), 6, lean=-5, dx=9, stride=.9, away=True, arcs=[('moon', 36, 38, 54, 110, 10, 7)]), two((50, 28), 14, dx=4, stride=.4), {})
def iai(u):
    """Мастер клинка, третий удар: выхватил, провёл поперёк и убрал"""
    w = dict(H(27, 46, -112), behind=True, off=(21, 45), lean=9, bob=4)
    return P(u, dict(w, lean=5, bob=2), dict(w, dx=-3), dict(w, lean=12, dx=-5, bob=5, stride=-.4), H(48, 40, 30, lean=9, dx=5, bob=3, stride=.6, off=(14, 42), arcs=[S('ice', -110, 28, 50, 9, 34, 38)]), H(60, 35, 90, lean=12, dx=12, bob=3, stride=1, off=(8, 40), arcs=[S('ice', -70, 88, 54, 15, 34, 38)]), H(58, 40, 122, lean=10, dx=11, bob=3, stride=.9, off=(9, 40)), dict(H(34, 42, -96), behind=True, off=(20, 45), lean=5, dx=4, bob=2, stride=.4), {})
def moon(u):
    """Танцующий клинок, второй удар: полумесяц снизу вверх с поворотом, шёлк летит следом"""
    a = lambda q0, q1, w, m='gold', f=0: ('fx', 34, 38, 52, 52, q0, q1, w, m, f); s = lambda *q: dict(silk=q)
    return dance_(u, [dict(H(42, 47, 130), off=(15, 32), lean=-3, bob=2, **s(-5, -3, -11, 1, -16, 7, -21, 6)), dict(H(26, 47, 208), behind=True, off=(12, 26), lean=6, bob=4, dx=-3, flare=2, **s(-6, -5, -12, -4, -18, -9, -25, -8)), dict(hand=(13, 38), wa=-86, off=(48, 34), turned=1, bob=1, dy=-3, flare=6, **s(7, 3, 14, -2, 21, 1, 28, -3), arcs=[a(210, 262, 9, 'moon')]),
                      dict(H(46, 47, 138), off=(10, 30), lean=7, dx=5, bob=2, stride=.5, flare=5, hair=4, **s(-7, 3, -13, -3, -20, 0, -28, -5), arcs=[a(250, 136, 11)]), dict(H(57, 27, 52), off=(8, 36), lean=4, dx=10, stride=1, flare=6, hair=6, mouth=1, **s(-6, 6, -13, 3, -20, 9, -28, 7), arcs=[a(216, 50, 18), ('fx', 34, 38, 44, 44, 180, 54, 7, 'moon', 0)]),
                      dict(H(50, 11, 8), off=(9, 38), away=True, lean=-4, dx=9, stride=.9, flare=4, hair=2, **s(-5, 7, -11, 9, -15, 15, -22, 16), arcs=[a(130, 12, 13, 'gold', 1)]), dict(H(51, 28, 16), off=(11, 37), dx=4, stride=.4, flare=1), {}])
def petals(u):
    """Танцующий клинок, третий удар: два быстрых пореза крестом, шёлк хлещет врага по глазам"""
    a = lambda q0, q1, w, m='gold', f=0: ('fx', 36, 34, 50, 50, q0, q1, w, m, f); s = lambda *q: dict(silk=q)
    return dance_(u, [dict(H(45, 24, -10), away=True, off=(14, 40), lean=-4, bob=1), dict(H(36, 10, -58), away=True, behind=True, off=(12, 40), lean=-9, bob=2, dx=-3, flare=2, **s(-5, 5, -10, 11, -17, 12, -22, 18)), dict(H(55, 40, 108), off=(9, 30), lean=10, dx=5, bob=2, stride=.7, flare=5, hair=4, **s(-7, 2, -14, -4, -21, -1, -29, -6), arcs=[a(-56, 104, 13, 'moon')]),
                      dict(H(44, 48, 176), off=(26, 30), lean=6, dx=6, bob=3, stride=.8, flare=4, hair=2, **s(5, -4, 11, -3, 18, -7, 25, -4)), dict(H(57, 25, 48), off=(46, 32), lean=8, dx=11, stride=1, flare=6, hair=6, mouth=1, **s(8, -3, 15, 2, 23, -3, 31, 1, 38, -3), arcs=[a(190, 46, 16)]),
                      dict(H(52, 14, 14), away=True, off=(36, 34), lean=1, dx=10, stride=.9, flare=3, hair=3, **s(6, 4, 12, 6, 18, 12, 24, 13), arcs=[a(110, 16, 11, 'gold', 1)]), dict(H(51, 30, 14), off=(16, 37), dx=4, stride=.4, flare=1), {}])
def dance_(u, ks):
    r = rig.rest(u); out = []
    for i, k in enumerate(ks): q = dict(r, flare=0, hair=0, turned=0, thrust=0); q.update(th=96, smear=None, pose='crit', shot=0, stride=0, k=1); q.update(k); q.update(hang=180, f=i, t=i / 9); out.append(q)
    return out
def underarm(u):
    """колбу низом, катышком"""
    ks = P(u, H(50, 50, 16, lean=2, bob=1), H(40, 50, 0, lean=5, dx=-3, bob=3), H(34, 48, -10, lean=6, dx=-5, bob=4, stride=-.4), H(48, 50, 0, lean=5, dx=3, bob=3, stride=.5), H(60, 40, 0, lean=7, dx=8, bob=1, stride=.9, shot=1), H(59, 32, 0, lean=3, dx=7, stride=.8), H(55, 46, 8, dx=3, stride=.3), {}, th=90)
    for i in (4, 5, 6): ks[i]['gone'] = True
    return ks
KICKS = {}
for f, ids in ((boot, 'nayomnik uskolzayushchiy'), (rib, 'ten lovets otravitel'), (backhand, 'nindzya'), (left, 'nochnoy prizrak neulovimyy naemnyy'), (lamp, 'oko master_gildii'), (fist, 'assasin'), (underarm, 'alkhimik master_yadov'), (flick, 'duelyant'), (low, 'fekhtovalshchik'), (rise, 'master_klinka'), (moon, 'tantsuyushchiy')):
    for i in ids.split(): KICKS['ub_' + i] = (f, engine.HIT)
KICKS['ub_master_klinka+'] = (iai, engine.HIT); KICKS['ub_tantsuyushchiy+'] = (petals, engine.HIT)

_ = lambda w, *k, **o: dict(w=w, k=[list(z) for z in k], **o)
FX = dict(
    ub_nayomnik=_(260, ['fx', 0, 'slash_steel', 1, 0, 0, 2.4], ['fx', 0, 'star_gold', 1, 0, -10], ['fling', 0, 'nudge', 380], ['quake', 0, 4], ['snd', -420, 'coin_flip*.7@1.3'], ['snd', 0, 'slice+flesh_hit*.7'], size=.65, calm=1),
    ub_ten=_(260, ['fx', -330, 'smoke'], ['fx', 0, 'slash_viol', 1, 0, 0, .4], ['fx', 40, 'smoke'], ['fling', 0, 'shiver', 420], ['snd', -330, 'poof'], ['snd', 0, 'stab+slice*.6'], size=.7),
    ub_nindzya=_(300, ['fx', 0, 'slash_red', 1, 0, 0, .4], ['fx', 70, 'slash_steel', 1, 0, 0, .4], ['wave', 30, 'wave_dust'], ['quake', 0, 6], ['fling', 0, 'back', 420], ['snd', -260, 'whirlwind*.4@1.4'], ['snd', 0, 'slice+sword_clash*.6'], size=.85),
    ub_nochnoy=_(320, ['fx', 0, 'cross_steel'], ['fx', 80, 'star_aqua'], ['fling', 0, 'shiver', 480], ['quake', 0, 7], ['snd', 0, 'slice@.9+slice@1.2+flesh_hit*.6'], size=.95),
    ub_prizrak=_(380, ['fx', -170, 'slash_aqua', -1], ['fling', -170, 'spin', 360], ['fx', 0, 'claws_aqua'], ['fx', 90, 'soul_n', 1, 0, -20], ['quake', 0, 8], ['snd', -260, 'ghost_boo'], ['snd', 0, 'slice@.8+ghost_touch*.8']),
    ub_lovets=_(320, ['fx', 0, 'star_gold', 1, 0, 24], ['wave', 0, 'wave_gold'], ['fx', 90, 'viol_n', 1, 0, 0], ['fling', 60, 'drag', 420], ['snd', 0, 'stab@.8+curse_hit*.6'], size=.85),
    ub_oko=_(400, ['fx', -420, 'burst'], ['fling', -420, 'shiver', 380], ['fx', 0, 'slash_gold', 1, 0, 0, .4], ['fx', 80, 'star_gold'], ['quake', 0, 9], ['fling', 0, 'back', 460], ['snd', -420, 'light_hit*.7'], ['snd', 0, 'slice@.8+sword_clash*.7']),
    ub_uskolzayushchiy=_(240, ['fx', -150, 'puff', 1, 0, 26], ['fx', 0, 'slash_green', 1, 0, 0, 2.5], ['fling', 0, 'hop', 440], ['snd', -200, 'miss_whoosh'], ['snd', 0, 'slice@1.1+flesh_hit*.6'], size=.75),
    ub_neulovimyy=_(220, ['fx', 0, 'star_steel', 1, -6, -6], ['fx', 85, 'star_steel', 1, 6, 2], ['fx', 170, 'star_steel', 1, -3, 8], ['fx', 250, 'venom', 1, 4, -10], ['fx', 340, 'slash_green'], ['fling', 0, 'shiver', 340], ['fling', 340, 'back', 420], ['quake', 340, 7], ['snd', 0, 'stab@1.2'], ['snd', 85, 'stab@1.3'], ['snd', 170, 'stab@1.1'], ['snd', 250, 'stab@1.35'], ['snd', 340, 'slice+flesh_hit*.7'], size=.9),
    ub_otravitel=_(280, ['fx', 0, 'venom'], ['fx', 90, 'gas'], ['fx', 200, 'drip'], ['fling', 0, 'shiver', 520], ['snd', -420, 'potions*.8'], ['snd', 0, 'stab@.8+venom_splash*.7'], size=.7),
    ub_naemnyy=_(320, ['fx', 0, 'claws_red', 1, 0, -10], ['fx', 60, 'star_red'], ['fling', 0, 'trip', 520], ['quake', 0, 7], ['snd', 0, 'stab@.8+stab@1.1+flesh_hit*.8'], size=.85),
    ub_assasin=_(360, ['fx', 0, 'star_red', 1, 0, -14], ['fx', 60, 'slash_steel', 1, 0, 0, .4], ['wave', 40, 'wave_dust'], ['fling', 0, 'trip', 620], ['quake', 0, 6], ['snd', -260, 'owl*.6'], ['snd', 0, 'stab@.9+slice*.7'], size=.9),
    ub_master_gildii=_(460, ['fx', -420, 'burst'], ['fx', 0, 'cross_red'], ['fx', 90, 'star_gold'], ['wave', 40, 'wave_gold'], ['quake', 0, 14], ['fling', 0, 'back', 540], ['snd', -420, 'bell_dark*.8'], ['snd', 0, 'sword_clash@.6+slice@.7+fire_hit*.5']),
    ub_alkhimik=_(320, ['fx', 0, 'splash'], ['fx', 40, 'gas2'], ['fx', 80, 'shards_glass'], ['fling', 0, 'back', 460], ['quake', 0, 5], ['snd', -400, 'potions'], ['snd', 0, 'pot_break+venom_splash*.7'], shot=dict(big=1.6, trail='b0f040'), size=.9),
    ub_master_yadov=_(420, ['fx', 0, 'splash'], ['fx', 40, 'gas2'], ['fx', 160, 'gas2', -1], ['fx', 260, 'gas', 1, 0, -10], ['fx', 80, 'shards_glass'], ['fling', 0, 'back', 560], ['quake', 0, 10], ['snd', -400, 'potions@.8'], ['snd', 0, 'pot_break@.8+venom_splash@.8+explosion_big*.3'], shot=dict(big=2, trail='b0f040')),
    ub_duelyant=_(260, ['fx', 0, 'star_steel', 1, 0, -12], ['fx', 170, 'star_steel', 1, 0, -2], ['fx', 340, 'star_gold', 1, 0, 8], ['fling', 0, 'nudge', 150], ['fling', 170, 'nudge', 150], ['fling', 340, 'back', 340], ['snd', 0, 'stab@1.3'], ['snd', 170, 'stab@1.2'], ['snd', 340, 'stab+light_steel*.6'], size=.7),
    ub_fekhtovalshchik=_(320, ['fx', 0, 'star_aqua'], ['fx', 50, 'star_steel', -1], ['fling', 0, 'back', 520], ['quake', 0, 5], ['snd', -420, 'light_steel@1.4'], ['snd', 0, 'stab@.9+sword_clash*.5'], size=.85),
    ub_master_klinka=_(560, ['fx', 60, 'slash_steel', 1, 0, 0, 1.5], ['fling', 60, 'shiver', 380], ['fx', 440, 'slash_red', 1, 0, 0, 1.5], ['fx', 470, 'star_red'], ['quake', 440, 12], ['fling', 440, 'trip', 600], ['snd', 0, 'slice@.8+whirlwind*.3@1.5'], ['snd', 360, 'light_steel*.6@1.4'], ['snd', 440, 'flesh_hit@.8+slice@.6'], late=440),
    ub_tantsuyushchiy=_(420, ['fx', -420, 'slash_gold'], ['fx', -300, 'slash_steel', -1], ['fx', 0, 'slash_gold', 1, 0, 0, .4], ['fx', 60, 'cross_gold'], ['fx', 120, 'star_red'], ['wave', 40, 'wave_gold'], ['quake', 0, 14], ['fling', 0, 'trip', 580], ['snd', -460, 'bladering'], ['snd', 0, 'slice@.7+sword_clash@.7+harp*.4']))
