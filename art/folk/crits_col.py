"""Критические и вторые удары ветки Колдуна. Позы как в crits_pa.py: кадр 2 — вершина, на нём копится сила. FX — что происходит у цели на странице."""
import math
import engine, rig, sorcerers, anyone, fire
from crits_pa import K, mix, back, STAND, WIDE, LUNGE, KNEEL, TUCK, FLY, RUN, RUN2, CROUCH
from crits_op import two, rays, dirt, done
from kit import d
anyone.dress(sorcerers)
H = lambda x, y, q=0, **k: dict(hand=(x, y), wa=q, **k)
S = lambda m, q0, q1, R=46, w=13, x=38, y=30: (m, x, y, R, q0, q1, w)
def end(u, ks, hit): return done(u, ks + [back(u, ks[-1], .5), K(u)], hit)
def ball(x, y, r, m, n=6, q=0):
    """сгусток силы: ядро, ореол и искры, которые в него слетаются"""
    def f(a, p, u):
        [a.E(m, x + d(q + i * 360 / n)[0] * (r + 5 + i % 3 * 3), y + d(q + i * 360 / n)[1] * (r + 5 + i % 3 * 3), 1.6, 1.6, vol=0, ink=False, lift=1) for i in range(n)]
        a.E(m, x, y, r, r, vol=1, ink=False); a.E(m, x, y, r * .72, r * .72, vol=0, ink=False, lift=1); a.E('white', x, y, r * .4, r * .4, vol=0, ink=False)
    return f
def ringed(x, y, r, m, q=0, sq=1): return lambda a, p, u: [a.l(m, 4 if i % 2 else 3, 2.2, *[v for j in range(5) for v in (x + d(q + i * 60 + j * 9)[0] * r, y + d(q + i * 60 + j * 9)[1] * r * sq)]) for i in range(6)]
def many(*fs): return lambda a, p, u: [f(a, p, u) for f in fs]
def flamey(x, y, s, m='flame', n=5): return lambda a, p, u: fire.fire(a, x, y, (n * 3.6 + 2) * s, 18 * s, p.f / 8, m, n)
def wisps(x, y, r, m, n=4, q=0): return lambda a, p, u: [sorcerers.wisp(a, x + r * math.cos(q + i * 6.283 / n), y + r * .5 * math.sin(q + i * 6.283 / n), q / 6 + i / n, m) for i in range(n)]


def uchenik_kolduna(u):
    """перепутал слово: ветка искрит, он зажмурился, а заклинание вышло втрое больше. Самого посадило на землю"""
    w = K(u, **H(50, 26, -6), off=(27, 26), away=True, lean=-9, bob=2, blink=True, feet=CROUCH, extra=ball(47, -4, 7, 'aqua', 7, 10))
    return end(u, [K(u, **H(50, 32, -4), off=(20, 34), extra=ball(48, 4, 3, 'aqua', 4)), dict(w, blink=False, extra=ball(47, -4, 5, 'aqua', 6)), w, dict(w, lean=-13, extra=ball(47, -4, 10, 'aqua', 9, 40)), K(u, **H(53, 30, 50), off=(9, 26), lean=-6, dx=3, mouth=1, blink=True, feet=WIDE, extra=rays(72, 14, 'aqua', 4, 17, 10)),
                   K(u, **H(48, 40, 20), off=(7, 40), lean=-22, dx=-7, bob=9, blink=True, feet=((36, 55, -30), (50, 55, -34))), K(u, **H(48, 42, 14), off=(8, 48), lean=-14, dx=-7, bob=9, feet=((36, 56, -30), (50, 56, -34)))], 4)
def charodey(u):
    """чертит посохом огненный круг и толкает его двумя руками"""
    w = K(u, **H(46, 10, 12), off=(16, 24), away=True, lean=-6, bob=-1, feet=WIDE, mouth=1, extra=ringed(64, 20, 9, 'flame', 20))
    return end(u, [K(u, **H(50, 30, 30), away=True, lean=2, extra=ringed(64, 20, 5, 'flame')), dict(w, extra=ringed(64, 20, 7, 'flame', 10)), w, K(u, **two((32, 32), 40), lean=-13, dx=-4, bob=2, feet=((14, 58, 0), (44, 57, -12)), extra=many(ringed(64, 24, 8, 'flame', 45), ball(64, 24, 3, 'flame'))), K(u, **two((55, 35), 70), lean=17, dx=9, bob=2, feet=LUNGE, mouth=1, extra=rays(84, 24, 'flame', 4, 12, 7)),
                   K(u, **two((54, 36), 72), lean=15, dx=8, bob=2, feet=LUNGE), K(u, **H(51, 38, 30), lean=4, dx=4, feet=WIDE)], 4)
def ogneduv(u):
    """вдохнул полную грудь жара из жаровни и дохнул, как кузнечный горн"""
    w = K(u, **H(42, 34, -16), off=(17, 47), away=True, lean=-19, dx=-5, bob=1, feet=((14, 58, 0), (45, 56, -14)), extra=lambda a, p, u: [a.E('flame', 38 - i * 1.4, 6 + i * 5.4, 2.6 - i * .3, 2.2, vol=0, ink=False, lift=i % 2) for i in range(4)])
    def blow(k):
        def f(a, p, u):                                        # струя пламени: клубы огня растут от губ к врагу, каждый живой
            for i in (4, 3, 2, 1, 0): w = 5 + i * 3.4 * k; h = 6 + i * 3.6 * k; fire.fire(a, 48 + i * 8.6 * k, 27 + h * .42 + i * .5, w, h, p.f / 8 + i * .27, 'flame', i + 2, cup=True)
        return f
    return end(u, [K(u, **H(45, 38, -6), lean=-6), dict(w, lean=-12), w, K(u, **H(42, 40, 0), off=(15, 47), lean=4, dx=1, bob=1, feet=WIDE), K(u, **H(41, 46, 20), off=(11, 45), lean=20, dx=9, bob=3, feet=LUNGE, mouth=1, extra=blow(1)), K(u, **H(41, 46, 20), off=(11, 45), lean=22, dx=9, bob=3, feet=LUNGE, mouth=1, extra=blow(1.3)), K(u, **H(41, 46, 20), off=(11, 45), lean=19, dx=8, bob=3, feet=LUNGE, mouth=1, extra=blow(.8))], 4)
def piromant(u):
    """свёл огонь двух ладоней в один шар и лопнул его о врага"""
    w = K(u, **H(52, 14, 20), off=(12, 14), away=True, lean=-7, dy=-5, feet=TUCK, mouth=1, extra=many(ball(31, -13, 9, 'flame', 9, 15), flamey(31, -14, .8)))
    return end(u, [K(u, **H(52, 32, 10), off=(10, 30), lean=-2, extra=ball(31, -4, 3, 'flame')), dict(w, dy=-2, extra=ball(31, -11, 6, 'flame', 7)), w, K(u, **H(48, 12, 40), off=(38, 10), away=True, lean=5, dx=4, dy=-6, feet=TUCK, mouth=1, extra=ball(52, -8, 10, 'flame', 9, 40)), K(u, **H(56, 40, 98), off=(46, 40), lean=20, dx=11, bob=4, feet=LUNGE, mouth=1, extra=rays(84, 34, 'flame', 6, 24, 13)),
                   K(u, **H(55, 42, 102), off=(44, 42), lean=18, dx=10, bob=4, feet=LUNGE), K(u, **H(51, 41, 50), lean=6, dx=5, bob=2, feet=WIDE)], 4)
def povelitel_plameni(u):
    """поднял посох к небу и сорвал с него горящий камень"""
    w = K(u, **H(48, 8, -6), off=(15, 12), away=True, lean=-8, bob=-2, dy=-3, feet=WIDE, mouth=1, extra=rays(43, -26, 'flame', 9, 21, 12))
    return end(u, [K(u, **H(50, 24, 0), off=(10, 30), away=True), dict(w, dy=0, extra=rays(43, -26, 'flame', 6, 12, 9)), w, dict(w, dy=-5, lean=-12, extra=rays(43, -26, 'flame', 11, 27, 12, 15)), K(u, **H(56, 38, 88), off=(9, 30), lean=17, dx=9, bob=3, feet=LUNGE, mouth=1, arcs=[S('flame', -40, 84, 52, 15)]), K(u, **H(55, 42, 98), off=(10, 34), lean=16, dx=9, bob=4, feet=LUNGE), K(u, **H(51, 40, 40), lean=5, dx=5, bob=1, feet=WIDE)], 4)
def stuzhnik(u):
    """вогнал посох в землю, и лёд побежал к врагу зубьями"""
    ice = lambda n: lambda a, p, u: [a.P('ice', 52 + i * 9, 60, 60 + i * 9, 60, 58 + i * 9.6, 60 - (9 + i * 5) * (1 if i < n else 0) - 1, vol=1) for i in range(n)]
    w = K(u, **two((46, 10), 176), away=True, lean=-9, dy=-6, feet=TUCK, mouth=1)
    return end(u, [K(u, **two((47, 30), 150), away=True, lean=-3), dict(w, dy=-2), w, dict(w, dy=-9, dx=3), K(u, **two((52, 36), 178), lean=13, dx=5, bob=7, feet=KNEEL, mouth=1, extra=ice(3)), K(u, **two((52, 37), 178), lean=13, dx=5, bob=7, feet=KNEEL, extra=ice(4)), K(u, **H(51, 40, 60), lean=6, dx=4, bob=3, feet=WIDE)], 4)
def vladyka_stuzhi(u):
    """раскрутил снежинку над головой в целую пургу и обрушил её ледяной тюрьмой"""
    w = K(u, **two((44, 12), 10), away=True, lean=-6, bob=-2, feet=WIDE, mouth=1, extra=ringed(50, -22, 23, 'ice', 15, .5))
    return end(u, [K(u, **H(50, 26, 4), away=True, off=(12, 30)), dict(w, extra=ringed(50, -20, 16, 'ice', 0, .5)), w, dict(w, lean=-10, extra=many(ringed(50, -22, 25, 'ice', 45, .5), ringed(50, -14, 17, 'white', 20, .5))), K(u, **two((55, 40), 92), lean=17, dx=8, bob=4, feet=LUNGE, mouth=1, arcs=[S('ice', -50, 88, 54, 17)]), K(u, **two((54, 43), 100), lean=16, dx=8, bob=4, feet=LUNGE, extra=dirt(86)), K(u, **H(52, 41, 40), lean=5, dx=4, bob=1, feet=WIDE)], 4)
def vedun(u):
    """глаз на посохе распахнулся и посмотрел на врага в упор"""
    eye = lambda s: lambda a, p, u: (a.S('paper', 66 - 15 * s, 18, 66, 18 - 9 * s, 66 + 15 * s, 18, 66, 18 + 9 * s, vol=1), a.E('hex', 66, 18, 6 * s, 6.6 * s, vol=1), a.E('black', 66, 18, 2 * s, 4.6 * s, vol=0, ink=False), a.tone('white', 4, 64, 15))
    w = K(u, **H(50, 28, 26), off=(11, 26), away=True, lean=-7, bob=1, feet=WIDE, extra=eye(.8))
    return end(u, [K(u, **H(50, 34, 16), extra=eye(.2)), dict(w, extra=eye(.5)), w, dict(w, lean=-10, extra=eye(1)), K(u, **H(55, 33, 60), off=(8, 24), lean=13, dx=6, bob=1, feet=LUNGE, mouth=1, extra=many(eye(1.1), rays(66, 18, 'hex', 17, 27, 10))), K(u, **H(54, 34, 58), off=(8, 27), lean=11, dx=5, feet=LUNGE, extra=eye(.6)), K(u, **H(51, 38, 30), lean=3, dx=3, feet=WIDE)], 4)
def chernoknizhnik(u):
    """книга раскрылась, как пасть, и всё, что в жилах врага, полетело на страницы"""
    st = lambda k, n: lambda a, p, u: [a.E('ruby', 88 - (i * 9 + k * 4) % 52, 30 + 6 * math.sin(i * 1.3 + k), 2.6 - (i % 3) * .5, 2.4 - (i % 3) * .5, vol=0, ink=False, lift=i % 2) for i in range(n)]
    w = K(u, **H(51, 26, 6), off=(36, 32), away=True, lean=-8, bob=1, feet=WIDE, extra=ball(36, 12, 5, 'ruby', 6))
    return end(u, [K(u, **H(50, 34, 4), off=(24, 36)), dict(w, extra=ball(36, 14, 3, 'ruby', 5)), w, K(u, **H(50, 30, 20), off=(48, 34), lean=4, dx=3, feet=WIDE, mouth=1), K(u, **H(47, 45, 40), off=(56, 30), lean=14, dx=8, bob=1, feet=LUNGE, mouth=1, extra=st(0, 9)), K(u, **H(47, 45, 40), off=(54, 31), lean=10, dx=6, bob=1, feet=LUNGE, mouth=1, extra=st(1, 8)), K(u, **H(48, 42, 24), off=(40, 34), lean=0, dx=3, feet=WIDE, mouth=1, extra=st(2, 5))], 4)
def proklinatel(u):
    """сорвал куклу с посоха и воткнул в неё три иглы подряд"""
    doll = lambda x, y, n: lambda a, p, u: (a.L('linen', 4, x - 6, y + 2, x + 6, y + 2, vol=1), a.L('linen', 4, x - 3, y + 11, x, y + 4, x + 3, y + 11, vol=1), a.S('linen', x - 3.6, y, x - 3.6, y + 7, x + 3.6, y + 7, x + 3.6, y, vol=1), a.E('linen', x, y - 4, 5, 4.8, vol=1), a.tone('black', 0, x - 2, y - 5, x + 1, y - 5), [a.l('silver', 4, 1.4, x + (-1, 3, 0)[i], y + (-4, 2, 5)[i], x + (8, 12, 10)[i], y + (-13, -4, 9)[i]) for i in range(n)], [a.E('ruby', x + (8, 12, 10)[i], y + (-13, -4, 9)[i], 1.5, 1.5, vol=0, ink=False) for i in range(n)])
    w = K(u, off=(56, 30), **H(50, 14, -8), away=True, lean=-6, bob=1, feet=WIDE, extra=doll(62, 14, 0))
    A = lambda n, h: K(u, off=(56, 32), **H(*h, 30), lean=4, dx=2, bob=2, feet=WIDE, mouth=n == 3, extra=doll(62, 16, n))
    return end(u, [K(u, off=(46, 36), **H(50, 34, 8), extra=doll(50, 20, 0)), dict(w), w, A(1, (44, 12)), A(1, (48, 16)), A(2, (44, 14)), A(2, (49, 20)), A(3, (47, 24))], 3)
def cherny_koldun(u):
    """его тень встаёт за спиной и сама тянется к врагу когтями"""
    def sh(k):
        def f(a, p, u):                                        # тень-демон: рогатая голова, плечи и поднятые когтистые руки, снизу расползается дымом
            a.use('fxback'); g = 16 * k; q = math.sin(p.f * 1.3); top = 6 - g
            for z in (-1, 1):
                X = lambda v: 31 + z * v; e = 34 + 3 * k; a.L('dusk', 8, X(16), 24 - g * .6, X(e - 4), 22 - g * .8 + q, X(e), 8 - g * 1.1 + q, vol=2)
                for i in (-1, 0, 1): a.P('viol', X(e - 2 + i * 4), 8 - g * 1.1 + q, X(e + 2 + i * 4), 8 - g * 1.1 + q, X(e + 1 + i * 6), -3 - g * 1.1 + q + abs(i) * 2, vol=1)
                a.S('viol', X(5), top + 1, X(11), top - 5, X(17), top - 15, X(14), top - 3, X(10), top + 5, vol=2)
            a.S('dusk', 7, 58, 3, 46, 7, 36, 4, 28 - g * .3, 11, 18 - g * .6, 21, 15 - g * .8, 41, 15 - g * .8, 51, 18 - g * .6, 58, 28 - g * .3, 55, 36, 59, 46, 55, 58, 46, 54 + q, 38, 59, 28, 54 - q, 18, 59, vol=5)
            a.S('dusk', 19, 16 - g * .9, 18, top + 3, 24, top - 3, 38, top - 3, 44, top + 3, 43, 16 - g * .9, 31, 21 - g * .9, vol=3)
            for z in (-1, 1): a.P('viol', 31 + z * 3, top + 7, 31 + z * 10, top + 3, 31 + z * 9, top + 8.4, vol=0, ink=False, lift=2)
            a.l('viol', 4, 1.8, 24, top + 12, 28, top + 14, 31, top + 12, 34, top + 14, 38, top + 12); a.use('fx')
        return f
    def claw(a, p, u):                                         # рука тени тянется поверх плеча к врагу
        a.use('fxback'); a.L('dusk', 12, 14, 18, 34, 0, 60, 2, vol=3); a.L('dusk', 9, 58, 2, 74, 10, 82, 19, vol=3); a.E('dusk', 83, 20, 6.6, 6, vol=2)
        for i in range(4): a.P('viol', 80 + i * 3.2, 17 + i * 3, 84 + i * 2.4, 14 + i * 4, 96 - i * 3.4, 25 + i * 6, vol=1)
        a.use('fx')
    w = K(u, **H(53, 14, 4), off=(6, 14), away=True, lean=-6, bob=-2, feet=WIDE, mouth=1, extra=sh(1))
    return end(u, [K(u, **H(52, 30, 2), off=(8, 34), away=True, extra=sh(.1)), dict(w, extra=sh(.55)), w, dict(w, lean=-10, extra=sh(1.2)), K(u, **H(48, 42, 14), off=(56, 26), lean=13, dx=6, feet=LUNGE, mouth=1, extra=claw), K(u, **H(48, 42, 14), off=(54, 28), lean=11, dx=5, feet=LUNGE, extra=claw), K(u, **H(50, 41, 6), off=(30, 38), lean=3, dx=3, feet=WIDE)], 4)
def shaman(u):
    """три удара в бубен, на третий из земли бьёт духовой столб"""
    B = lambda x, y, q, r, **k: K(u, off=(34, 36), **H(x, y, q), **{**dict(lean=0, bob=1, feet=WIDE, extra=ringed(34, 36, r, 'aqua', r * 3) if r else None), **k})
    w = B(52, 14, 30, 0, away=True, lean=-5, bob=0)
    return end(u, [B(50, 24, 20, 0, away=True), B(45, 34, -40, 17, bob=3), w, B(45, 34, -40, 24, bob=3), B(52, 10, 34, 0, away=True, dy=-7, feet=TUCK, mouth=1), B(45, 35, -44, 30, bob=5, mouth=1, lean=4, feet=CROUCH), B(46, 35, -30, 36, bob=3, lean=2)], 5)
def zaklinatel_dukhov(u):
    """снял все три огня с пояса, раскрутил и выпустил роем"""
    w = K(u, **H(52, 16, 6), off=(11, 14), away=True, lean=-5, dy=-5, feet=TUCK, mouth=1, extra=wisps(31, 14, 34, 'soul', 5, 1))
    return end(u, [K(u, **H(51, 32, 4), off=(10, 32), away=True, extra=wisps(31, 40, 27, 'soul', 5, 0)), dict(w, dy=-2, extra=wisps(31, 26, 31, 'soul', 5, .5)), w, dict(w, dy=-7, lean=-9, extra=wisps(31, 8, 29, 'soul', 5, 1.7)), K(u, **H(55, 34, 66), off=(48, 30), lean=16, dx=8, bob=2, feet=LUNGE, mouth=1, extra=wisps(80, 20, 14, 'soul', 5, 2.2)), K(u, **H(54, 36, 70), off=(45, 33), lean=14, dx=7, bob=2, feet=LUNGE), K(u, **H(52, 40, 30), lean=4, dx=3, feet=WIDE)], 4)
def grobokopatel(u):
    """копнул, швырнул землю в глаза и плашмя по макушке"""
    lump = lambda a, p, u: [a.S('dfur', x - r, y, x, y - r, x + r, y, x, y + r, vol=1) for x, y, r in ((74, 24, 4), (82, 18, 3), (84, 30, 3.4), (90, 24, 2.4), (68, 32, 2.6))]
    w = K(u, **two((40, 44), 124), lean=13, dx=-1, bob=6, feet=WIDE)
    return end(u, [K(u, **two((42, 40), 100), lean=5, bob=3), dict(w, lean=9), w, K(u, **two((52, 24), 44), away=True, lean=-7, dx=3, feet=WIDE, mouth=1, extra=lump), K(u, **two((40, 5), -30), away=True, behind=True, lean=-9, dx=5, dy=-9, feet=TUCK, mouth=1), K(u, **two((54, 41), 106), lean=21, dx=12, bob=5, feet=LUNGE, mouth=1, arcs=[S('soul', -70, 104, 48, 15)], extra=dirt(82)), K(u, **two((53, 44), 112), lean=19, dx=11, bob=5, feet=LUNGE), K(u, **two((50, 42), 60), lean=8, dx=6, bob=2, feet=WIDE)], 5)
def nekromant(u):
    """череп на посохе заговорил, и мёртвые руки полезли из-под врага"""
    w = K(u, **H(50, 18, 2), off=(12, 20), away=True, lean=-5, bob=1, feet=WIDE, mouth=1, extra=many(ringed(51, -13, 13, 'soul', 0), wisps(51, -13, 20, 'soul', 3, 1)))
    return end(u, [K(u, **H(50, 30, 2), off=(12, 34), away=True), dict(w, extra=ringed(51, -13, 9, 'soul')), w, dict(w, lean=-9, extra=many(ringed(51, -13, 16, 'soul', 30), wisps(51, -13, 23, 'soul', 3, 2))), K(u, **two((54, 38), 150), lean=12, dx=5, bob=5, feet=KNEEL, mouth=1, extra=rays(66, 58, 'soul', 4, 17, 9)), K(u, **two((54, 39), 150), lean=12, dx=5, bob=5, feet=KNEEL, extra=rays(66, 58, 'soul', 9, 22, 9, 20)), K(u, **H(52, 40, 30), lean=4, dx=3, bob=1, feet=WIDE)], 4)
def povelitel_mertvykh(u):
    """щёлкнул пальцами: челюсть с целого дракона закрылась"""
    w = K(u, **H(51, 30, 0), off=(44, 18), away=True, lean=-6, bob=-1, feet=WIDE, extra=ball(44, 8, 5, 'soul', 7))
    return end(u, [K(u, **H(51, 38, 2), off=(26, 30)), dict(w, extra=ball(44, 8, 3, 'soul', 5)), w, dict(w, lean=-9, extra=ball(44, 8, 7, 'soul', 9, 20)), K(u, **H(50, 40, 10), off=(58, 24), lean=9, dx=5, feet=LUNGE, mouth=1, extra=rays(62, 14, 'soul', 5, 16, 9)), K(u, **H(50, 40, 10), off=(56, 26), lean=7, dx=4, feet=LUNGE), K(u, **H(51, 40, 4), off=(32, 36), lean=2, dx=2, feet=WIDE)], 4)
def lich(u):
    """вынул из груди врага саму душу и сжал её в кулаке"""
    w = K(u, **H(52, 20, 6), off=(9, 22), away=True, lean=-6, dy=-4, mouth=1, feet=WIDE, extra=ringed(31, 60, 33, 'soul', 0, .3))
    so = lambda x, y, s: lambda a, p, u: sorcerers.soul(a, x, y, s)
    return end(u, [K(u, **H(52, 32, 4), off=(10, 32), away=True, extra=ringed(31, 60, 18, 'soul', 0, .3)), dict(w, dy=-2, extra=ringed(31, 60, 26, 'soul', 10, .3)), w, dict(w, off=(30, 24), lean=0, extra=ringed(31, 60, 36, 'soul', 30, .3)), K(u, **H(50, 40, 10), off=(58, 28), lean=11, dx=5, dy=-3, feet=LUNGE, mouth=1, extra=so(84, 22, 1)), K(u, **H(50, 38, 8), off=(52, 24), lean=2, dx=3, dy=-3, feet=WIDE, mouth=1, extra=so(66, 16, 1)), K(u, **H(51, 36, 4), off=(44, 20), away=True, lean=-5, dy=-2, feet=WIDE, mouth=1, extra=rays(46, 8, 'soul', 4, 15, 10))], 4)
MOVES = {f.__name__: (f, h) for f, h in ((uchenik_kolduna, 4), (charodey, 4), (ogneduv, 4), (piromant, 4), (povelitel_plameni, 4), (stuzhnik, 4), (vladyka_stuzhi, 4), (vedun, 4), (chernoknizhnik, 4), (proklinatel, 3), (cherny_koldun, 4), (shaman, 5), (zaklinatel_dukhov, 4), (grobokopatel, 5), (nekromant, 4), (povelitel_mertvykh, 4), (lich, 4))}


# ---------------------------------------------------------------- второй обычный удар: те же чары, но другим движением
def P(u, *ks):
    r = rig.rest(u); out = []
    for i, k in enumerate(ks): q = dict(r); q.update(th=90, smear=None, pose='crit', shot=0, stride=0, k=1); q.update(k); q.update(hang=q['wa'], f=i, t=i / 9); out.append(q)
    return out
def palm(u):
    """посох стоит, чары срываются с ладони"""
    b = dict(hand=(u.hand[0], u.hand[1] - 1), wa=u.wa); m = u.smear; z = .6 if u.id == 'charodey' else 1; B_ = lambda x, y, r, *k: ball(x, y, r * z, *k)
    return P(u, dict(b, off=(17, 38), lean=-2, extra=B_(17, 30, 2.4, m, 4)), dict(b, off=(13, 28), lean=-7, dx=-2, bob=1, extra=B_(13, 19, 4, m, 5, 20)), dict(b, off=(11, 25), lean=-10, dx=-3, bob=2, stride=-.3, extra=B_(11, 15, 5.4, m, 6, 45)), dict(b, off=(33, 26), lean=3, dx=3, stride=.4, extra=B_(35, 18, 5.4, m, 5, 70)), dict(b, off=(59, 30), lean=12, dx=8, bob=1, stride=.8, mouth=1, from_off=1, extra=rays(66, 30, m, 4, 13, 9)), dict(b, off=(58, 31), lean=10, dx=7, bob=1, stride=.7), dict(b, off=(30, 38), lean=3, dx=3, stride=.3), {})
def spin(u):
    """посох колесом перед собой, чары срываются с разгона"""
    m = u.smear; a = lambda q: [(m, 46, 30, u.wlen, q - 120, q - 10, 7)]
    return P(u, H(48, 34, 40, lean=-2), H(46, 30, 150, lean=-4, bob=1, off=(12, 36), arcs=a(150)), H(46, 28, 262, lean=-6, dx=-2, bob=1, off=(11, 33), away=True, arcs=a(262)), H(48, 28, 380, lean=2, dx=2, stride=.3, off=(11, 33), away=True, arcs=a(380)), H(55, 34, 426, lean=10, dx=7, bob=1, stride=.8, mouth=1, off=(9, 36), arcs=[(m, 44, 32, u.wlen + 4, 330, 424, 9)]), H(54, 36, 432, lean=8, dx=6, stride=.7), H(51, 39, 384, lean=2, dx=2, stride=.3), dict(wa=u.wa + 360))
def sweep(u):
    """замах снизу, чары зачерпнул от земли"""
    m = u.smear; L = u.wlen + 6
    return P(u, H(49, 38, 92, lean=1, bob=1), H(43, 32, 128, lean=3, dx=-2, bob=2), H(38, 29, 150, lean=5, dx=-4, bob=3, stride=-.3), H(49, 34, 112, lean=5, dx=3, bob=2, stride=.4, arcs=[(m, 42, 32, L * .9, 156, 116, 8)]), H(56, 31, 58, lean=5, dx=8, stride=.8, mouth=1, arcs=[(m, 42, 34, L, 140, 60, 11)]), H(54, 23, 32, lean=0, dx=7, stride=.7, away=True), H(51, 34, 16, dx=3, stride=.3), {})
def shovel(u):
    """черенком лопаты под дых"""
    from crits_two import butt; return butt(u)
KICKS = {}
for f, ids in ((palm, 'charodey piromant vladyka_stuzhi cherny_koldun zaklinatel_dukhov povelitel_mertvykh lich proklinatel'), (spin, 'uchenik_kolduna povelitel_plameni stuzhnik vedun'), (sweep, 'ogneduv chernoknizhnik shaman nekromant'), (shovel, 'grobokopatel')):
    for i in ids.split(): KICKS[i] = (f, engine.HIT)

_ = lambda w, *k, **o: dict(w=w, k=[list(z) for z in k], **o)
FX = dict(
    uchenik_kolduna=_(360, ['fx', 0, 'star_aqua'], ['fx', 60, 'spark_aqua'], ['fx', 120, 'puff', 1, 0, 20], ['fling', 0, 'hop', 460], ['quake', 0, 5], ['snd', -420, 'mg_spark@1.3'], ['snd', -160, 'boing*.6'], ['snd', 0, 'light_hit+poof'], shot=dict(big=2.1, trail='7ce8f0'), size=.8),
    charodey=_(340, ['fx', 0, 'star_fire'], ['fx', 120, 'fire_s', 1, 0, 16], ['burn', 200], ['fling', 0, 'nudge', 360], ['snd', -400, 'mg_fire*.7@1.3'], ['snd', 0, 'fire_hit'], shot=dict(big=1.15, trail='ffb050'), size=.7),
    ogneduv=_(320, ['loop', 0, 'fire_l', 620], ['fx', 0, 'star_fire'], ['fx', 300, 'scorch', 1, 0, 24], ['burn', 260], ['fling', 0, 'back', 640], ['quake', 0, 6], ['snd', -420, 'blow_in'], ['snd', 0, 'inferno*.8@1.1+fire_hit*.7'], shot=dict(hide=1, fast=2)),
    piromant=_(400, ['fx', 0, 'burst'], ['fx', 0, 'star_fire'], ['fx', 80, 'shards_fire'], ['loop', 60, 'fire_m', 560], ['wave', 40, 'wave_gold'], ['burn', 260], ['quake', 0, 14], ['fling', 0, 'back', 560], ['snd', -420, 'fireball_cast@.9'], ['snd', 0, 'explosion_big*.8+fire_hit'], shot=dict(big=2.3, trail='ff8030')),
    povelitel_plameni=_(480, ['meteor', 0, 'rock_fire'], ['fx', 0, 'burst'], ['fx', 40, 'shards_fire'], ['loop', 80, 'fire_l', 700], ['wave', 0, 'wave_gold'], ['wave', 120, 'wave_dust'], ['burn', 260], ['quake', 0, 22], ['fling', 0, 'trip', 660], ['snd', -460, 'inferno*.6@.8'], ['snd', 0, 'explosion_big+quake*.7+fire_hit'], shot=dict(hide=1, fast=2)),
    stuzhnik=_(340, ['fx', -90, 'ice', -1, -14, 6], ['fx', 0, 'ice'], ['fx', 60, 'star_ice'], ['fling', 0, 'lift', 560], ['wave', 540, 'wave_ice'], ['quake', 0, 7], ['snd', -90, 'frost_crack*.7@1.2'], ['snd', 0, 'ice_pierce+frost_crack'], ['snd', 540, 'ice_hit*.7'], shot=dict(hide=1, fast=2), size=.9),
    vladyka_stuzhi=_(460, ['fx', 0, 'ice'], ['fx', 60, 'ice', -1], ['fx', 120, 'star_ice'], ['fx', 560, 'shards_ice'], ['wave', 0, 'wave_ice'], ['wave', 560, 'wave_ice'], ['quake', 0, 9], ['quake', 560, 15], ['fling', 0, 'shiver', 540], ['fling', 560, 'back', 420], ['snd', -440, 'ice_blizzard*.8'], ['snd', 0, 'frost_crack@.8'], ['snd', 560, 'ice_hit@.75+frost_crack+ice_pierce*.7'], shot=dict(big=2, trail='c8f0ff')),
    vedun=_(360, ['fx', 0, 'star_viol'], ['fx', 80, 'gas2'], ['fx', 160, 'viol_n', 1, 0, 0], ['fling', 0, 'shiver', 620], ['quake', 0, 5], ['snd', -400, 'owl*.8@.8'], ['snd', 0, 'mg_hex@.8+venom_splash*.6'], shot=dict(big=1.7, trail='c47cf0'), size=.9),
    chernoknizhnik=_(400, ['fx', 0, 'star_red'], ['fx', 60, 'drip'], ['fx', 260, 'drip', -1], ['fx', 120, 'claws_red'], ['fling', 0, 'drag', 620], ['quake', 0, 7], ['snd', -420, 'paper+heart*.6'], ['snd', 0, 'drain*.9+flesh_hit*.6'], ['snd', 360, 'drink*.8'], shot=dict(hide=1, fast=2)),
    proklinatel=_(420, ['fx', 0, 'star_red', 1, -6, -14], ['fx', 170, 'star_red', 1, 8, 0], ['fx', 340, 'star_viol'], ['fx', 360, 'viol_n', 1, 0, 0], ['fling', 0, 'shiver', 150], ['fling', 170, 'shiver', 150], ['fling', 340, 'spin', 480], ['quake', 340, 8], ['snd', 0, 'nail@1.2'], ['snd', 170, 'nail@1.05'], ['snd', 340, 'nail@.85+curse_hit+ghost_hurt*.5'], shot=dict(hide=1, fast=3)),
    cherny_koldun=_(480, ['fx', 0, 'jaws'], ['fx', 60, 'slash_viol'], ['fx', 110, 'slash_viol', -1], ['fx', 160, 'soul_n', 1, 0, -20], ['wave', 60, 'wave_viol'], ['quake', 0, 16], ['fling', 0, 'drag', 560], ['snd', -460, 'choirdark*.8+mg_dark'], ['snd', 0, 'bite@.7+curse_hit+ghost_death*.6'], shot=dict(hide=1, fast=2)),
    shaman=_(320, ['toll', -340, 1, '7ce8f0'], ['fx', 0, 'soul_n'], ['fx', 0, 'star_aqua'], ['beam', 0, 420], ['toll', 0, 2, '7ce8f0'], ['fling', 0, 'lift', 520], ['quake', 0, 9], ['snd', -760, 'drum'], ['snd', -340, 'drum@1.08'], ['snd', 0, 'drum@.7+ghost_boo*.6+howl*.5'], shot=dict(hide=1, fast=2), size=.9),
    zaklinatel_dukhov=_(440, ['more', 0, 2, 110], ['fx', 0, 'star_soul'], ['fx', 110, 'soul_n', -1, -14, 0], ['fx', 220, 'soul_n', 1, 14, -8], ['fx', 260, 'slash_soul'], ['wave', 220, 'wave_soul'], ['fling', 0, 'spin', 460], ['quake', 220, 9], ['snd', -420, 'howl*.6@1.2'], ['snd', 0, 'mg_ghost'], ['snd', 110, 'mg_ghost@1.2'], ['snd', 220, 'ghost_boo*.8+ghost_touch'], shot=dict(big=1.3, trail='7cecb0')),
    grobokopatel=_(300, ['fx', -340, 'puff', 1, 0, -10], ['fling', -340, 'shiver', 260], ['fx', 0, 'star_steel', 1, 0, -14], ['fx', 40, 'puff', 1, 0, 26], ['wave', 40, 'wave_dust'], ['quake', 0, 8], ['fling', 0, 'trip', 520], ['snd', -440, 'dig'], ['snd', 0, 'pan_hit@.75+blunt_hit'], size=.85),
    nekromant=_(400, ['fx', 0, 'claws_bone', 1, 0, 14], ['fx', 90, 'claws_bone', -1, 0, 8], ['fx', 60, 'shards_bone', 1, 0, 14], ['fx', 160, 'soul_n', 1, 0, 0], ['fling', 0, 'drag', 620], ['quake', 0, 8], ['snd', -420, 'teeth+mg_grave*.6'], ['snd', 0, 'bones_rise+claws'], shot=dict(hide=1, fast=2)),
    povelitel_mertvykh=_(440, ['fx', -40, 'jaws_big'], ['fx', 90, 'shards_bone'], ['fx', 120, 'star_soul'], ['wave', 100, 'wave_soul'], ['quake', 60, 16], ['fling', 60, 'shiver', 520], ['snd', -420, 'dice@.8'], ['snd', 40, 'bite@.6+bone_heavy+bones_fall*.7'], shot=dict(hide=1, fast=2)),
    lich=_(520, ['fx', 0, 'star_soul'], ['fx', 90, 'soul_n', 1, 0, -24], ['fx', 420, 'slash_soul'], ['fx', 440, 'star_ice'], ['fling', 0, 'lift', 460], ['wave', 440, 'wave_soul'], ['quake', 440, 14], ['fling', 460, 'trip', 520], ['snd', -460, 'choirdark'], ['snd', 0, 'ghost_hurt+mg_ghost@.7'], ['snd', 440, 'ghost_death+frost_crack*.7'], shot=dict(hide=1, fast=2)))
