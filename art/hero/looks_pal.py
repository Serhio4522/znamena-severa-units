"""Паладин: щит, свет, кара"""
from gearkit import *
from gearkit import _at
from heroes import Paladin
import sys; from pathlib import Path; sys.path.append(str(Path(__file__).resolve().parents[1] / 'folk'))
import crits_ce as ce
from arms import *
from arms import arm as arm_
import riders; from riders import warhorse, mounted
def palash(a, p, u):
    """длинный двуручный палаш, как у Святого воителя: в покое лежит на плече"""
    import folk; folk.greatsword(a, p, u, 48, 3, 'steel', 'gold', 'ruby', 'ruby')
palash.L = 48; palash.how = 'cut'
def palashed(u, way):
    import folk; return folk.cleaved(u, way)

# ---- шлемы: рисуют всю голову
def hopen(m='steel', trim='gold', hair='blond', nose=False, gem=None, glow=None, long=0):
    def f(a, p, u):
        coif(a); face(a, p, 'skin', hair, glow=glow); beard(a, hair, long); openhelm(a, m, trim, nose)
        if gem: a.gem(gem, 32.4, 12.6, 2)
    return f
def hgreat(m='steel', trim='gold', eye='aqua', cross=True):
    """глухой шлем-ведро с крестом"""
    def f(a, p, u):
        a.S(m, 16.6, 35, 16, 17, 20.6, 7.6, 31, 4.4, 41, 7, 46, 16, 45.6, 34, 39, 38.4, 23, 38.4, vol=4); a.P(K, 19.6, 20.6, 31, 21.6, 45.6, 20.2, 45.4, 25, 32, 26.6, 20, 25.4, vol=0, ink=False)
        if not (p.blink or p.hurt): [a.l(eye, 3, 2.2, x - 1.6, 23.2, x + 1.6, 23.2) or a.tone('white', 4, x, 22.8) for x in (26, 38.4)]
        a.L(trim, 2.8, 16.4, 18.6, 31, 17.6, 46, 17.6, vol=1)
        if cross: a.L(trim, 3, 32.4, 6, 33, 37, vol=1)
        for x in (22.6, 26, 38, 41.4): [a.l(K, 0, 1.1, x, y, x, y + 1.6) for y in (29.4, 32.6)]
    return f
def _coif3(a): a.S('grey', 19, 30, 44.4, 30, 46.6, 37, 41.6, 42, 31.6, 44, 21.6, 42, 16.6, 37, vol=3); [a.tone('silver', 3, x, y) for y in (37, 39, 41) for x in range(21 + (y // 2) % 2 + (y - 37) // 2, 43 - (y - 37) // 2, 3)]
def hknight(m='steel', trim='gold', eye='aqua', open_=True):
    """рыцарский шлем: круглый купол, личина сужается к подбородку, золотой крест личины, под ним кольчуга"""
    def f(a, p, u):
        _coif3(a); a.S(m, 18.4, 27, 18, 15.6, 22.6, 8, 31.6, 4.8, 40.8, 8, 45.4, 15.6, 45, 27, 41.4, 35, 31.6, 39.4, 22, 35, vol=4)
        a.P(K, 20.4, 22, 30, 23, 30, 26.4, 21.4, 26.2, vol=0, ink=False); a.P(K, 43, 22, 33.4, 23, 33.4, 26.4, 42, 26.2, vol=0, ink=False)
        if not (p.blink or p.hurt): [a.l(eye, 3, 1.8, x - 1.4, 24.4, x + 1.4, 24.4) for x in (26.2, 37.2)]
        a.P(trim, 19, 18.4, 31.6, 20, 44.4, 18.4, 44.4, 21.2, 31.6, 22.8, 19, 21.2, vol=1); a.P(trim, 29.8, 6, 33.4, 6, 33.6, 36.6, 31.6, 39, 29.6, 36.6, vol=1); [a.tone(K, 0, x, y) for x in (24, 26, 28, 35, 37, 39) for y in (30, 32)]; a.l(m, 4, 1.2, 22.4, 13, 26, 8.6)
    return f
def hbarbute(m='steel', trim='gold', eye='aqua'):
    """открытый спереди шлем с прорезью буквой «Т», внутри темно и видны только глаза"""
    def f(a, p, u):
        _coif3(a); a.S(m, 18, 34, 17.4, 16, 22.4, 7.6, 31.6, 3.8, 41, 7.6, 46, 16, 45.4, 34, 38, 40, 31.6, 38, 25.4, 40, vol=4)
        a.P(K, 20.6, 19.6, 29.4, 22.4, 31.7, 26, 34, 22.4, 42.8, 19.6, 42.4, 26, 35.4, 28, 34.6, 39.4, 28.8, 39.4, 28, 28, 21, 26, vol=0, ink=False)
        if not (p.blink or p.hurt): [a.l(eye, 3, 2.2, x - 1.4, 23.6 + z, x + 1.4, 23.6 - z) or a.tone('white', 4, x, 23.4) for x, z in ((25, -.5), (38.4, .5))]
        a.l(trim, 3, 1.6, 20, 18.4, 29.6, 21, 31.7, 24.4, 33.8, 21, 43.4, 18.4); a.l(trim, 2, 1.2, 27, 28.4, 27.8, 39.4); a.l(trim, 2, 1.2, 36.4, 28.4, 35.6, 39.4); a.L(m, 2.4, 31.7, 4, 31.7, 18, vol=1); [a.E(trim, x, 32, 1.1, 1.1, vol=0, ink=False, lift=1) for x in (22, 41.6)]
    return f
def havenger(m='steel', trim='gold', eye='ruby', hair='red'):
    """шлем Мстителя: глухой, с насупленным золотым надбровьем, щитками на щеках и гребнем вдоль макушки. На куполе зарубки, как на клинке"""
    def f(a, p, u):
        s = p.sway; _coif3(a)
        a.S(hair, 20 - s, 9, 21, -1, 26 - s, -7, 33 - s, -9.6, 40, -6, 43, 1, 42, 9, 31.6, 12, vol=3); [a.l(hair, 1, 1, 31.6 + x * .5, 4, 31.6 + x - s, -7 + abs(x) * .36) for x in (-8, -4, 0, 4, 8)]
        a.S(m, 17.4, 33, 16.8, 16, 22, 8, 31.6, 4.6, 41.4, 8, 46.6, 16, 46, 33, 40.6, 38.6, 31.6, 42, 22.8, 38.6, vol=4)
        a.P(K, 20.4, 21, 30, 24.4, 33.4, 24.4, 43, 21, 42.6, 27.4, 34.8, 29, 34, 40, 29.4, 40, 28.6, 29, 21, 27.4, vol=0, ink=False)
        if not (p.blink or p.hurt): [a.l(eye, 3, 2.4, x - 1.8, 24.6 + z, x + 1.8, 24.6 - z) or a.tone('white', 4, x, 24.4) for x, z in ((25.2, -.7), (38.4, .7))]
        for k in (-1, 1):                                       # щёки: кованые пластины с кромкой и двумя заклёпками
            X = lambda x: 31.7 + k * x
            a.S(m, X(3.4), 29.6, X(12.6), 27.6, X(14), 33, X(9), 38.6, X(3.2), 41.4, vol=2, lift=1); a.l(trim, 3, 1.4, X(3), 29.4, X(2.7), 41); a.l(trim, 2, 1.4, X(3), 41, X(8.8), 38.4, X(14), 33); [a.tone(trim, 4, X(x), y) for x, y in ((11, 30.4), (7, 36))]
        a.P(trim, 16.6, 15.6, 24, 17, 31.7, 21.4, 39.4, 17, 46.8, 15.6, 46.2, 20, 39.6, 21.4, 33.4, 25.4, 31.7, 28.6, 30, 25.4, 23.8, 21.4, 17.2, 20, vol=2)      # насупленная бровь с наносником
        a.L(trim, 3.2, 31.7, 4.4, 31.7, 19, vol=1); a.gem(eye, 31.7, 20.4, 2.1)
        for x, y in ((21, 12.6), (24.6, 9.6)): a.l(K, 0, 1.2, x, y, x + 2.4, y + 3)           # зарубки
    return f
def hstorm(m='steel', trim='gold', eye='ruby', hair='red'):
    """шлем Стального вихря: от макушки назад летит длинный конский хвост, взгляд горит сквозь золотую личину"""
    def f(a, p, u):
        s = p.sway; _coif3(a)
        a.S(hair, 34, 2, 25, -9, 13, -10 + s * .6, 4 - s, -2, 0 - s * 1.6, 11, 3 - s * 1.8, 25, 8 - s, 16, 13, 9, 21, 7, vol=4); [a.l(hair, k, 1.2, 28, -3 + i * 2, 16, -5 + i * 3.4, 8 - s * .6 + i * 2, 4 + i * 3, 4 - s * 1.4 + i * 2, 16 + i) for i, k in enumerate((4, 1, 0))]
        a.S(m, 17.4, 33, 16.8, 16, 22, 8, 31.6, 4.6, 41.4, 8, 46.6, 16, 46, 33, 40, 38.6, 31.6, 42, 23.2, 38.6, vol=4)
        a.P(K, 20, 20.4, 30, 23.6, 33.4, 23.6, 43.4, 20.4, 43, 27.4, 34.4, 28.6, 29, 28.6, 20.4, 27.4, vol=0, ink=False)
        if not (p.blink or p.hurt): [a.l(eye, 3, 2.4, x - 2, 24 + z, x + 2, 24 - z) or a.tone('white', 4, x, 23.8) for x, z in ((25, -.7), (38.4, .7))]
        a.P(trim, 16.6, 15.4, 24, 16.4, 31.7, 19.4, 39.4, 16.4, 46.8, 15.4, 46.4, 19.4, 39.8, 20.6, 33.6, 24.4, 33.2, 40, 31.7, 42.4, 30.2, 40, 29.8, 24.4, 23.6, 20.6, 17, 19.4, vol=2); a.gem(eye, 31.7, 19.8, 2.2)
        [a.l(K, 0, 1.2, 31.7 + k * x, 31 + x * .1, 31.7 + k * x, 35.4 - x * .16) for k in (-1, 1) for x in (4.4, 7.6, 10.8)]
        a.L(trim, 3, 31.7, 4.6, 31.7, 17, vol=1); a.l(m, 4, 1.3, 22, 13, 26, 8.4)
    return f
def hhood(m='white', trim='gold', hair='blond', glow=None, bearded=False):
    def f(a, p, u):
        a.S(m, 13, 37, 12.6, 21, 17, 9, 27, 3, 38, 3.4, 47, 11, 50, 22, 49, 36, 42, 41, 21, 41, vol=4); a.S(K, 18, 31, 19, 18.6, 25, 12.4, 32, 11, 40, 13, 45, 20, 45, 31, 40, 36, 23, 36, vol=0, ink=False)
        with a.at(1, 1):
            face(a, p, 'skin', hair, glow=glow); beard(a, hair) if bearded else a.S(hair, 21, 22, 23, 17, 32, 15.4, 42, 17.6, 44, 22, 38, 19.6, 33, 21.6, 28, 19.6, vol=2)
        a.L(trim, 2.4, 17.4, 31, 18.4, 18.4, 24.6, 12, 32, 10.4, 40.4, 12.6, 45.8, 20, 46, 30, vol=1)
    return f
def hbare(hair='blond', glow=None, bearded=True, long=0, scar=False):
    """без шлема: волосы до плеч"""
    def f(a, p, u):
        s = p.sway; a.S(hair, 15.6 - s * .4, 39, 16, 20, 21, 8, 32, 4, 42.6, 8.6, 46.6, 19, 47 - s * .4, 38, 40, 36, 22, 36, vol=3); face(a, p, 'skin', hair, glow=glow); beard(a, hair, long) if bearded else None
        a.S(hair, 18.6, 25, 19, 13, 26, 7, 36, 6.4, 43.6, 13, 44.6, 24, 40.4, 17.4, 35, 15.4, 29, 19, 23.6, 17, vol=3)
        if scar: a.l('ruby', 2, 1.3, 38, 19, 40, 29)
    return f
def hmask(m='gold', eye='white', hood='white', trim='gold'):
    """золотая маска в глубине капюшона: лоб и виски уходят под ткань, край капюшона лежит поверх маски"""
    def f(a, p, u):
        a.S(hood, 13, 38, 12.4, 21, 17, 8, 27, 1.6, 38, 2, 47, 10, 50, 22, 49.4, 37, 42, 42, 21, 42, vol=4); a.S(K, 17.4, 32, 18, 18, 24, 11, 32, 9, 40, 11, 45.6, 19, 45.6, 32, 40, 39, 23, 39, vol=0, ink=False)
        a.S(m, 19, 23, 20.6, 12, 31.4, 8, 42.4, 12, 44, 23, 40.8, 32.4, 32, 38, 22.6, 32.4, vol=4)
        for x in (26, 37.4): a.S(K, x - 3.8, 23, x, 20.6, x + 3.8, 23, x, 25.6, vol=0, ink=False); None if p.blink or p.hurt else a.E(eye, x, 23, 1.5, 1.5, vol=0, ink=False, lift=2)
        a.l(m, 0, 1.4, 31.8, 21, 32.6, 27.6, 30.6, 28.2); a.l(m, 0, 1.4, 28, 32, 32, 32.8, 36, 31.8); a.l(m, 4, 1.2, 23, 27.6, 25, 30.4); a.l(m, 1, 1.2, 22.4, 19.4, 29, 18.6); a.l(m, 1, 1.2, 34.6, 18.6, 41, 19.4)
        a.P(hood, 13, 30, 14, 15, 20, 5.6, 31.6, 1.4, 43, 5.6, 49.4, 16, 49.8, 30, 46, 34, 45, 23, 41, 16.6, 31.6, 13.4, 22, 16.6, 18, 23, 17.4, 34, vol=3); a.l(hood, 1, 1.2, 31.6, 3, 31.6, 11)
        a.L(trim, 2.2, 17.6, 33, 18.4, 23, 22.4, 16.8, 31.6, 13.8, 40.8, 16.8, 44.8, 23, 45.6, 33, vol=1); a.gem('ruby', 31.6, 13.6, 2.2)
    return f
def hvoin(m='hiron', trim='gold', eye='ruby'):
    """топхельм, как у Святого воителя: золотой крест личины, витой жгут вокруг темени. Жгут чёрно-алый, на темени раскрытая золотая ладонь, взгляд горит"""
    def f(a, p, u):
        s = p.sway; _coif3(a)
        a.S('blood', 22.6, 14, 15, 13, 9, 18, 3 - s, 16, 1 - s * 1.6, 23, 7 - s, 23, 5 - s * 1.4, 32, 13 - s, 28, 17, 33, 21, 24, vol=3); a.l('blood', 1, 1.2, 20, 17, 13, 21, 7 - s, 20)
        a.P(trim, 28, 9, 27, 1.6, 28.4, -.6, 29.6, 1.4, 29.8, -4.2, 31.4, -5.4, 32.4, -3, 32.8, .8, 34.2, -2.6, 35.6, -1.4, 35.2, 3.6, 36.6, 2.4, 37.4, 4, 35, 9, vol=2); a.gem(eye, 31.8, 4.4, 1.9)
        a.S(m, 19.6, 27, 19, 15.6, 23.6, 9.4, 31.6, 6.8, 40, 9.4, 44.4, 15.6, 43.8, 27, 41, 35, 31.6, 39.4, 22.4, 35, vol=4)
        a.P(trim, 20.2, 20, 43.4, 20, 43.4, 22.8, 20.2, 22.8, vol=1); [a.P(K, 31.7 + k * 2.4, 23.4, 31.7 + k * 11, 23.2, 31.7 + k * 10.6, 27.6, 31.7 + k * 3, 26.8, vol=0, ink=False) for k in (-1, 1)]
        if not (p.blink or p.hurt): [a.l(eye, 3, 2, x - 1.8, 24.8 + z, x + 1.8, 24.8 - z) or a.tone('white', 4, x, 24.6) for x, z in ((25.4, -.5), (38, .5))]
        a.P(trim, 29.8, 17.6, 33.6, 17.6, 33.8, 36.6, 31.7, 39, 29.6, 36.6, vol=1); [a.tone(K, 0, 31.7 + k * x, y) for k in (-1, 1) for x in (4, 6, 8) for y in (30, 32)]; [a.l(trim, 2, 1.3, 31.7 + k * 11, 29.6, 31.7 + k * 8.6, 34.4, 31.7 + k * 3, 37.4) for k in (-1, 1)]
        g = 3.3
        for i in range(8): x = 17 + i * g; v = -(1 - abs((i + .5) / 4 - 1)) * 2; a.S('blood' if i % 2 else 'black', x, 18.4 + v, x + 2.6, 13.6 + v, x + g + 2.2, 14.2 + v, x + g - .2, 19.6 + v, vol=1)
    return f
# ---- гребни поверх шлема
def crest(m='blue', L=13, ang=0, s=.92): return lambda a, p, u: _at(a, p, u, 29, 6, lambda a, p, u: feather(a, 0, 0, L + ang, m, s, p.sway)) and None
def brush(m='red'):
    """щётка поперёк шлема"""
    return lambda a, p, u: (a.S(m, 14 - p.sway, 16, 15, 3, 22, -6, 32, -9, 42, -6, 48, 2, 44, 5, 38, 1, 31, 0, 24, 2, 20, 8, vol=3), [a.l(m, 1, 1, 31 + x * .55, 0 + abs(x) * .16, 31 + x, -7 + abs(x) * .5) for x in (-12, -6, 0, 6, 11)]) and None
def hwings(m='white', s=.6, tip='silver', y=13):
    """крылья на шлеме, как у Святого воителя: три пера веером от виска вверх и назад, у основания бляха. Небольшие: не выше макушки"""
    def side(a, k):
        with a.at(31.4 + k * 14.4, y, 0, k * s, s):
            for u, v, w in ((14.6, -4, 5), (14, -12.4, 5.2), (7.4, -19.4, 5)): a.S(m, 0, 3, u * .55, v * .5 + w, u, v, u * .5 - w * .7, v * .6 - w * .4, vol=3)
            a.S(tip, -2, 3, -1.6, -5, 2.6, -7, 4.4, -2, 3, 3, vol=2)
    return lambda a, p, u: [side(a, k) for k in (-1, 1)] and None
def mane(m='ginger'): return lambda a, p, u: a.S(m, 9, 38, 11, 30, 7, 24, 11, 18, 9, 11, 16, 7, 18, 0, 25, 0, 31, -5, 37, 0, 45, 1, 47, 7, 54, 11, 51, 18, 55, 24, 51, 30, 53, 38, 44, 44, 31, 46, 18, 44, vol=3) and None
def hcrown(gem='aqua', m='gold', sp=THREE): return lambda a, p, u: _at(a, p, u, 0, -5, circlet(m, gem, sp))

# ---- щиты
def skite(m='blue', trim='gold', sign='cross', col='white', s=1.): return lambda a, p, u: kite(a, m, trim, sign, col, s)
def stower(m='blue', trim='steel', sign='tower', col='white', s=1.):
    def f(a, p, u):
        with a.at(1, 0, 0, s): a.P(trim, -11.6, -18, 0, -20.6, 11.6, -18, 11.6, 15, 0, 17.6, -11.6, 15, vol=2); a.P(m, -8.8, -15.6, 0, -17.8, 8.8, -15.6, 8.8, 12.8, 0, 15, -8.8, 12.8, vol=3); emblem(a, sign, col); [a.E(trim, x, y, 1.3, 1.3, vol=0, ink=False, lift=1) for x in (-10, 10) for y in (-13, 0, 12)]
    return f
def sround(m='blue', trim='gold', sign='sun', col='gold', r=12.4):
    def f(a, p, u):
        a.E(trim, 0, 0, r, r, vol=2); a.E(m, 0, 0, r - 2.8, r - 2.8, vol=3)
        with a.at(0, 2): emblem(a, sign, col)
    return f
def slantern(m='gold', fire_='dawnc'): return lambda a, p, u: (u.palm(a), chain(a, 0, 2, p.sway, 6, m), a.P(m, -5 + p.sway, 6, 5 + p.sway, 6, 6 + p.sway, 18, -6 + p.sway, 18, vol=1), a.P(fire_, -3.4 + p.sway, 8, 3.4 + p.sway, 8, 4 + p.sway, 16, -4 + p.sway, 16, vol=0, ink=False, lift=1), a.E('white', p.sway, 12.4, 1.6, 2.4, vol=0, ink=False)) and None
def schalice(m='gold', in_='ruby'): return lambda a, p, u: (u.palm(a), a.S(m, -6.4, -15, 6.4, -15, 5, -8, 1.6, -5, 1.6, -2, 4, 0, -4, 0, -1.6, -2, -1.6, -5, -5, -8, vol=2), a.E(in_, 0, -15, 5, 1.8, vol=0, ink=False, lift=1), a.star(0, -20 - p.sway, 'glow', 1)) and None

# ---- оружие
def wsword(L=26, w=3.2, m='steel', g='gold', gem='aqua', glow=None, gw=7.6): return lambda a, p, u: sword(a, L, w, m, g, gem, glow, gw)
def wmace(m='steel', trim='gold', L=24, r=6): return lambda a, p, u: (a.L('leath', 3.4, 0, 8, 0, -4, vol=1), a.L(trim, 3, 0, -4, 0, -L + 4, vol=1), a.E(m, 0, -L, r, r, vol=3), [a.P(m, d(q)[0] * r * .8 - d(q)[1] * 2, -L + d(q)[1] * r * .8 + d(q)[0] * 2, d(q)[0] * (r + 4.4), -L + d(q)[1] * (r + 4.4), d(q)[0] * r * .8 + d(q)[1] * 2, -L + d(q)[1] * r * .8 - d(q)[0] * 2, vol=1) for q in (-90, -45, 0, 45, 90)]) and None
def whammer(m='steel', trim='gold', L=26, s=1., glow=None):
    def f(a, p, u):
        a.L('wood', 3.4, 0, 10, 0, -L, vol=1)
        with a.at(0, -L, 0, s): a.P(m, -11, -6, 11, -6, 12.6, -2, 12.6, 4, 11, 6, -11, 6, -12.6, 4, -12.6, -2, vol=3); a.R(trim, -3, -7, 6, 14, vol=1); a.l(glow, 3, 1.6, -9, 0, -5, 0) if glow else 0; a.l(glow, 3, 1.6, 5, 0, 9, 0) if glow else 0
    return f
def waxe(m='steel', trim='gold', L=26, two=False, s=1.):
    def f(a, p, u):
        a.L('wood', 3.2, 0, 10, 0, -L - 5, vol=1)
        for k in ((1, -1) if two else (1,)):
            with a.at(0, -L, 0, k * s, s): a.S(m, 1, -5, 8, -9, 14, -10, 16, 0, 14, 10, 8, 7, 1, 4, vol=2); a.l('white', 4, 1.4, 14, -8, 15.4, 0, 14, 8)
        a.R(trim, -2.6, -L - 4, 5.2, 8, vol=1)
    return f
def wspear(m='steel', trim='gold', L=34, w=4, shaft_='wood', flag=None):
    def f(a, p, u):
        a.L(shaft_, 3, 0, 20, 0, -L + 8, vol=1)
        if flag: a.S(flag, 1, -L + 9, 9, -L + 10 + p.sway, 17, -L + 8 - p.sway, 13, -L + 13, 17, -L + 18 - p.sway, 9, -L + 19 + p.sway, 1, -L + 18, vol=2)
        a.P(m, 0, -L - 6, w, -L + 4, 1.6, -L + 8, -1.6, -L + 8, -w, -L + 4, vol=2); a.L(trim, 2.6, -3.4, -L + 9, 3.4, -L + 9, vol=1)
    return f
def wlance(m='white', trim='gold', stripe='red', L=36):
    def f(a, p, u): a.L('leath', 4, 0, 14, 0, -4, vol=1); a.P(m, -4.6, -6, 4.6, -6, .8, -L, -.8, -L, vol=2); [a.l(stripe, 2, 2.2, -3.6 + i * .8, -10 - i * 8, 3 - i * .7, -13 - i * 8) for i in range(3)]; a.S(trim, -8, -3, 0, -6, 8, -3, 5, -8, 0, -9.6, -5, -8, vol=1); a.P('steel', -1.6, -L + 2, 1.6, -L + 2, 0, -L - 7, vol=1)
    return f
def wbanner(m='blue', trim='gold', sign='cross', col='white', L=40, big=1.):
    def f(a, p, u):
        a.L('wood', 3, 0, 20, 0, -L, vol=1); a.P(trim, 0, -L - 8, 3.4, -L - 2, 0, -L + 2, -3.4, -L - 2, vol=1); s = p.sway
        with a.at(1, -L + 4, 0, big): a.P(m, 0, 0, 21, 1 + s, 22 + s, 22, 16 + s, 18, 11 + s, 24, 5, 19, 0, 23, vol=3); a.l(trim, 3, 1.8, 1, 1, 21, 2 + s); a.at(0, 0); _in(a, 11, 12, .72, sign, col)
    return f
def _in(a, x, y, s, sign, col):
    with a.at(x, y, 0, s): emblem(a, sign, col)

# ---- накидки
def tabard(m='white', sign='cross', col='blue', hem=None):
    def f(a, p, u):
        s = p.sway; a.S(m, 23, 34, 39, 34, 39.6, 46, 40 + s, 57, 31 + s, 59, 22 + s, 57, 22.6, 46, vol=3); _in(a, 31, 42, .62, sign, col); a.l(hem or col, 2, 1.8, 23 + s, 56, 31 + s, 57.8, 39 + s, 56)
    return f
def plates(m='steel', trim='gold', gem=None):
    """кираса и латная юбка"""
    def f(a, p, u):
        a.S(m, 20, 35, 31, 32.6, 42, 35, 41, 44, 31, 47, 21, 44, vol=4); a.l(trim, 3, 1.4, 31, 34, 31, 45); [a.S(m, x - 4, 48, x + 4, 48, x + 5, 56, x, 58, x - 5, 56, vol=2) for x in (24, 38, 31)]
        if gem: a.gem(gem, 31, 38, 2.8)
    return f

class Pal(Paladin):
    mat, trim, cape_, under, rag = 'steel', 'gold', 'blue', 'grey', False
    helm_ = staticmethod(hopen()); front = staticmethod(tabard()); top = backs = off_ = around = None; wpn = staticmethod(wsword()); pad = 1.1; padm = None; light_ = 'glow'; belt_ = True; pre = None; steed_ = None; haft = slip = 0
    def fist(self, a, p):
        self.palm(a)
        if self.haft:                                            # вторая рука на той же рукояти, пальцы поверх древка
            r = math.hypot(p.hand[0] - p.off[0], p.hand[1] - p.off[1]); x, y = d(p.wa); q = (p.hand[0] - p.off[0]) * x + (p.hand[1] - p.off[1]) * y
            if q > .93 * r:
                with a.at(0, r): self.palm(a)
    def legs(self, a, p):
        if self.steed_: self.steed_(a, p, self); return
        legs(a, p, self.mat, self.mat, wide=6, w=7.4, cuff=self.trim)
    def back(self, a, p):
        if self.backs: self.backs(a, p, self)
        if self.cape_: capes(self.cape_, self.trim if self.tier > 2 else None, self.rag, 19)(a, p, self)
    def body(self, a, p):
        torso(a, self.mat, 12); skirt(a, p, self.under, w=13, hem=54); self.front(a, p, self); belt(a, 47, 12, 'leath', self.trim) if self.belt_ else None; pads(a, self.padm or self.mat, self.trim, self.pad)
    def head(self, a, p):
        for f in (self.pre, self.helm_, self.top):
            if f: f(a, p, self)
    def offhand(self, a, p): self.off_(a, p, self) if self.off_ else self.palm(a)
    def weapon(self, a, p):
        with a.at(0, getattr(p, 'slide', 0)): self.wpn(a, p, self)
    def aura(self, a, p):
        if self.around: self.around(a, p, self)
        k = getattr(p, 'light', 0) or (p.pose == 'skill' and 2 <= p.f <= 8) * .8
        if k:
            for i in range(10): x, y = d(i * 36 + p.f * 9); a.l(self.light_, 3 if i % 2 else 4, 2.4 if i % 2 else 1.6, 31 + x * 17, 28 + y * 17, 31 + x * (19 + 17 * k), 28 + y * (19 + 17 * k))
            ring(a, 31, 28, 20 * k + 8, 20 * k + 8, self.light_, 3, 1.8)
    def fx(self, a, p):
        if 3 <= p.f <= 8: x, y = p.hand; burst(a, x, y - 24, 8 + p.f, self.light_, 8, p.f * 12); a.E('white', x, y - 24, 3, 3, vol=0, ink=False)

# ---- критические удары
C = ce.P
def held(q, fn):
    """второе оружие: пальцы лежат поверх рукояти"""
    return lambda a, p, u: (_turn(a, p, u, q, fn), u.palm(a)) and None
def spin(u):
    """полный оборот с оружием на вытянутой руке"""
    return C(u, dict(hand=(44, 38), wa=-30, lean=-4, bob=2), dict(hand=(32, 36), wa=-84, lean=-10, bob=4, dx=-4, stride=-.5, behind=True), dict(hand=(28, 36), wa=-100, lean=-13, bob=5, dx=-5, stride=-.6, behind=True, mouth=1), dict(hand=(52, 34), wa=88, lean=8, dx=4, smear=(-90, 88), stride=.6), dict(hand=(54, 37), wa=100, lean=12, dx=9, bob=2, smear=(-30, 104), stride=.9, mouth=1),
             dict(hand=(20, 40), wa=-96, lean=-6, dx=9, bob=2, smear=(100, 262), behind=True), dict(hand=(54, 36), wa=94, lean=9, dx=9, bob=1, smear=(-90, 94), mouth=1, stride=.7), dict(hand=(50, 41), wa=60, lean=4, dx=5, stride=.3), {})
def ram(u):
    """разбег: оружие вперёд, всем весом"""
    return C(u, dict(hand=(42, 42), wa=70, lean=2, dx=-4, bob=2, stride=-.4), dict(hand=(36, 43), wa=84, lean=8, dx=-12, bob=5, stride=-.8), dict(hand=(33, 43), wa=88, lean=14, dx=-16, bob=6, stride=-1, mouth=1), dict(hand=(44, 42), wa=92, lean=20, dx=4, bob=3, stride=1), dict(hand=(52, 40), wa=92, lean=22, dx=8, bob=3, stride=1, smear='line', mouth=1), dict(hand=(52, 40), wa=92, lean=20, dx=9, bob=3, stride=1), dict(hand=(52, 41), wa=70, lean=10, dx=7, stride=.6), dict(hand=(50, 42), wa=30, lean=3, dx=5, stride=.2), {})
def plant(u):
    """вбивает оружие в землю: свет бьёт кругом"""
    return C(u, dict(hand=(48, 32), wa=0, lean=-2), dict(hand=(47, 20), wa=-4, off=(10, 32), lean=-6, bob=-2, away=True, light=.2), dict(hand=(47, 14), wa=-4, off=(8, 24), lean=-8, bob=-2, dy=-5, away=True, light=.5, mouth=1), dict(hand=(51, 38), wa=6, off=(12, 38), lean=5, bob=4, light=.8), dict(hand=(51, 40), wa=6, off=(12, 40), lean=8, bob=6, light=1.2, mouth=1), dict(hand=(51, 40), wa=6, off=(12, 40), lean=8, bob=6, light=1), dict(hand=(50, 38), wa=8, lean=4, bob=3, light=.6), dict(hand=(49, 40), wa=10, bob=1, light=.2), {})
def ray(u):
    """клинок к небу, и свет падает на врага"""
    return C(u, dict(hand=(47, 32), wa=4, bob=2, light=.1), dict(hand=(46, 20), wa=0, off=(10, 34), lean=-5, away=True, light=.4), dict(hand=(46, 9), wa=0, off=(8, 28), lean=-8, bob=-2, dy=-2, away=True, light=.9, mouth=1), dict(hand=(48, 13), wa=24, lean=2, dx=3, light=1.1, smear=(-20, 24), away=True), dict(hand=(55, 36), wa=92, lean=13, dx=11, bob=2, stride=.9, light=1.2, smear=(0, 90), mouth=1), dict(hand=(55, 37), wa=94, lean=12, dx=11, bob=2, stride=.9, light=.9), dict(hand=(52, 40), wa=60, lean=6, dx=6, stride=.5, light=.5), dict(hand=(50, 42), wa=22, dx=2, light=.2), {})
def soar(u):
    """крылья поднимают его над землёй, клинок опускается остриём вниз, и он падает на врага вместе со светом"""
    return C(u, dict(hand=(47, 34), wa=6, off=(12, 40), lean=-2, bob=3, light=.1), dict(hand=(45, 22), wa=-4, off=(8, 30), lean=-4, dy=-9, away=True, light=.4), dict(hand=(42, 14), wa=-8, off=(6, 20), lean=-7, dy=-13, dx=-2, away=True, light=.9, mouth=1), dict(hand=(47, 14), wa=40, off=(6, 22), lean=6, dy=-12, dx=3, away=True, light=1.1, mouth=1, smear=(-10, 40)),
             dict(hand=(54, 40), wa=118, off=(9, 36), lean=17, dx=10, bob=4, light=1.3, smear=(20, 116), mouth=1, stride=1), dict(hand=(53, 42), wa=122, off=(9, 38), lean=16, dx=10, bob=5, light=1.1, stride=1), dict(hand=(51, 41), wa=80, off=(10, 40), lean=8, dx=6, bob=2, light=.6, stride=.5), dict(hand=(49, 41), wa=30, lean=2, dx=2, light=.2), {})
ALL = []; CRIT = {}
# тяжёлое оружие держит двумя руками наискось через грудь; n — расстояние между руками
BOTH = lambda n, **k: dict(dict(two=True, haft=n, slip=(n - 16) * 5, hand=(41, 38), wa=36, off=(41 - .588 * n, 38 + .809 * n)), **k)
def add(i, name, tier, look, crit, **k):
    k = arm_(k); k.setdefault('sleeve', k.get('mat', 'steel')); k.setdefault('cuff', k.get('trim', 'gold'))
    for q in ('helm_', 'front', 'top', 'backs', 'off_', 'around', 'wpn', 'pre'):
        if k.get(q): k[q] = staticmethod(k[q])
    i = 'hero_paladin_' + i; ALL.append(type(i, (Pal,), dict(id=i, name=name, tier=tier, look=look, **k))); CRIT[i] = (crit, 5 if crit is ce.leap or crit is ce.verdict else 4)

# ================================================================== щит
gu = dict(cape_='blue', smear='steel')
add('obet', 'Рыцарь обета', 1, 'Дал клятву и повязал синюю ленту на щит. Шлем с наносником, перо короче: в тесном строю мешает.', ce.bash, **gu, helm_=hopen('steel', 'gold', 'blond', True), top=crest('blue', 13, 0, .7), off_=skite('blue', 'gold', 'heart', 'white', 1.08), wpn=blade_('taper', 33, 3, 'steel', 'gold', 'aqua', 'cross'))
add('bastion', 'Живой бастион', 2, 'Щит в рост человека и глухой шлем. Когда он встаёт, строй считает его за стену.', ce.bash, **gu, helm_=hgreat('steel', 'gold'), off_=stower('blue', 'steel', 'tower', 'white'), pad=1.2, front=plates(), wpn=mace('flange', 27, 'steel', 'gold', 'aqua'))
add('nepreklonny', 'Непреклонный', 3, 'Щит утыкан шипами, в латах сидят обломки чужих стрел. Не отступал ни разу.', ce.bash, **{**gu, 'cape_': 'navy'}, helm_=hbarbute('steel', 'gold', 'aqua'), top=horned('bone', .4, 1, 13, 11), off_=SEQ(lambda a, p, u: [a.P('steel', x - 2.4, y, x - 7 * (x < 0) + 7 * (x > 0), y - 3, x + 2.4, y + 3, vol=1) for x, y in ((-10, -10), (-10, 6), (10, -10), (10, 6))] and None, stower('navy', 'steel', 'chevron', 'gold')), pad=1.3, front=plates(gem='aqua'), wpn=mace('star', 28, 'steel', 'gold', 'aqua', 1.04))
add('posledniy', 'Последний страж', 4, 'Крепость в человеческий рост: золочёные латы, шлем с башенными зубцами, щит как ворота замка.', ce.bash, **{**gu, 'cape_': 'navy', 'padm': 'gold'}, helm_=hgreat('steel', 'gold'), top=lambda a, p, u: (a.P('gold', 17, 10.6, 17, 4, 21, 3, 21, 6, 25.4, 5.4, 25.4, 1.4, 29.6, 1, 29.6, 4.6, 33.4, 4.6, 33.4, 1, 37.6, 1.4, 37.6, 5.4, 42, 6, 42, 3, 46, 4, 46, 10.6, 31.5, 8.4, vol=1), a.gem('aqua', 31.5, 6.6, 1.8)) and None, off_=stower('steel', 'gold', 'tower', 'blue', .94), pad=1.14, front=plates('steel', 'gold', 'aqua'), wpn=maul(30, 'steel', 'gold', 'cross', 'aqua', .92, 'face'))
add('styag', 'Хранитель стяга', 3, 'Несёт стяг обета и скорее умрёт, чем уронит. Поперёк шлема синяя щётка, чтобы свои видели издалека.', plant, **gu, helm_=hopen('steel', 'gold', 'blond', True, 'aqua'), top=brush('blue'), off_=skite('blue', 'gold', 'cross', 'white', .95), wpn=standard('blue', 'gold', 'cross', 'white', 32, .86))
add('znamya', 'Знамя Севера', 4, 'Великое знамя и медвежий мех на плечах. Там, где он стоит, Север ещё не проиграл.', plant, **{**gu, 'cape_': 'white'}, helm_=hbare('blond', 'aqua', True, 3), front=SEQ(plates('steel', 'gold', 'aqua'), nfur('fur')), belt_=True, off_=skite('white', 'gold', 'sun', 'blue', 1.05), wpn=standard('navy', 'gold', 'sun', 'gold', 33, .98, 'steel', 'gold'))
add('zastupnik', 'Заступник', 2, 'Лёгкие латы и короткий плащ, чтобы успеть. На щите сердце, уже один раз пробитое.', ram, cape_='teal', smear='aqua', helm_=hopen('steel', 'silver', 'ginger', False, 'aqua'), top=hwings('white', .56), trim='silver', off_=sround('teal', 'silver', 'heart', 'white', 11.6), front=tabard('teal', 'heart', 'white', 'silver'), wpn=blade_('leaf', 36, 3.4, 'steel', 'silver', 'aqua', 'wing'))
add('brat', 'Названый брат', 3, 'На поясе и на запястьях цепочки: по одной на каждого, с кем делит боль.', ce.bash, cape_='teal', smear='aqua', trim='gold', helm_=hbare('ginger', None, True, 1), top=lambda a, p, u: a.L('gold', 2.6, 17.6, 15, 24, 11.6, 32, 10.6, 40, 11.6, 45, 14.6, vol=1) and None, off_=skite('teal', 'gold', 'heart', 'gold', 1.05), front=SEQ(tabard('white', 'heart', 'teal', 'gold'), lambda a, p, u: [chain(a, 20, 35, 42, 45), chain(a, 42, 35, 20, 45), a.gem('ruby', 31, 40, 2.4)] and None), wpn=blade_('broad', 38, 3, 'steel', 'gold', 'ruby', 'heart'))
add('otets', 'Отец братства', 4, 'Седой, без шлема: братья должны видеть лицо. Плащ сшит из плащей тех, кого он пережил.', ce.leap, cape_='wine', smear='glow', helm_=hbare('white', None, True, 6), top=hcrown('ruby'), off_=skite('wine', 'gold', 'heart', 'gold', 1.12), front=SEQ(plates('steel', 'gold', 'ruby'), nfur('fur')), pad=1.25, padm='gold', wpn=blade_('taper', 43, 3.6, 'steel', 'gold', 'ruby', 'down'))
add('mstitel', 'Мститель за своих', 3, 'На клинке зарубки: по одной за каждого раненого товарища. Плащ порван, менять не стал.', ce.crosscut, cape_='wine', rag=True, smear='ruby', helm_=havenger(), off_=skite('wine', 'steel', 'bars', 'steel'), front=tabard('wine', 'bars', 'white', 'gold'), wpn=blade_('barbed', 39, 3, 'steel', 'gold', 'ruby', 'thorn', 'ruby'))
add('desnitsa', 'Десница возмездия', 4, 'Бросил щит и взял палаш обеими руками. Правая закована в красное железо, глаза горят из-под шлема.', ce.leap, cape_='blood', rag=True, smear='ruby', light_='ruby', mat='hiron', padm='blood', helm_=hvoin(), pad=1.3, front=plates('hiron', 'gold', 'ruby'), sleeve_r='blood', wpn=palash, own=staticmethod(palashed), hand=(50, 37), wa=-61, off=(14, 43), wlen=48)

# ================================================================== свет
li = dict(cape_='white', smear='glow')
add('svet', 'Рыцарь света', 1, 'Сменил синий плащ на белый. Клинок после молитвы чуть светится.', ray, **li, helm_=hopen('steel', 'gold', 'blond', False, 'amber'), top=crest('white', 13, 0, .8), off_=skite('white', 'gold', 'sun', 'gold'), front=tabard('white', 'sun', 'gold', 'gold'), wpn=blade_('taper', 34, 3, 'steel', 'gold', 'amber', 'cross', 'glow'))
add('vrachuyushchiy', 'Врачующий рыцарь', 2, 'Капюшон вместо шлема: раненые боятся забрала. В левой руке чаша с целебной водой.', ray, **li, helm_=hhood('white', 'gold', 'blond', None, True), off_=schalice('gold', 'aqua'), front=tabard('white', 'cross', 'red', 'gold'), wpn=mace('sun', 26, 'gold', 'gold', 'aqua', .82))
add('zhizn', 'Несущий жизнь', 3, 'По плащу вьётся живая зелень, из чаши пьют и свои, и чужие. На булаве распускаются листья.', ray, **{**li, 'cape_': 'emer', 'smear': 'lime', 'light_': 'lime'}, helm_=hhood('emer', 'gold', 'blond', None, True), top=lambda a, p, u: [a.S('lime', 31 + k * x, 9 - y, 31 + k * (x + 4), 4 - y, 31 + k * (x + 7), 9 - y, 31 + k * (x + 3), 12 - y, vol=1) for k in (-1, 1) for x, y in ((0, 2), (7, -1))] and None, off_=schalice('gold', 'lime'), front=tabard('white', 'heart', 'emer', 'gold'), wpn=mace('bloom', 27, 'gold', 'gold', 'lime'))
add('voskresenie', 'Возвращающий к жизни', 4, 'Простой белый плащ и чаша, от которой теплеют холодные руки. Он приходит туда, где уже перестали звать на помощь.', soar, **li, mat='silver', helm_=hbare('blond', None, False), off_=schalice('gold', 'glow'), front=tabard('white', 'sun', 'gold', 'gold'), padm='gold', pad=1.15, wpn=blade_('leaf', 40, 3.4, 'steel', 'gold', 'aqua', 'cross', 'aqua'))
add('svetoch', 'Светоч', 3, 'Несёт фонарь, который не гаснет. Рядом с ним даже ночью видно, куда идти.', plant, **{**li, 'cape_': 'dawnc', 'light_': 'dawnc'}, helm_=hopen('gold', 'gold', 'blond', False, 'ruby'), off_=slantern(), front=tabard('white', 'sun', 'dawnc', 'gold'), wpn=mace('sun', 28, 'gold', 'gold', 'dawnc', 1.))
add('solntse', 'Солнце Севера', 4, 'Золотая маска в глубине белого капюшона, на щите солнце. В полдень на него больно смотреть.', plant, **{**li, 'cape_': 'dawnc', 'light_': 'dawnc'}, mat='gold', helm_=hmask(), off_=sround('dawnc', 'gold', 'sun', 'gold', 13), front=tabard('white', 'sun', 'gold', 'gold'), pad=1.2, padm='gold', wpn=spear('sun', 38, 'gold', 'dawnc', None, 'white'))
add('svetonosets', 'Светоносец', 2, 'Щит отполирован как зеркало: ловит солнце и бьёт им в глаза.', ray, **li, helm_=hgreat('silver', 'gold', 'amber'), top=crest('white', 13, 0, .9), off_=sround('silver', 'gold', 'gem', 'glow', 12), front=tabard('white', 'sun', 'gold', 'gold'), wpn=blade_('broad', 36, 3, 'steel', 'gold', 'amber', 'sun', 'glow'))
add('zarya', 'Клинок зари', 3, 'Меч раскалён утренним светом, плащ цвета восхода, на шлеме встаёт солнце. Первый луч всегда его.', ray, **{**li, 'cape_': 'dawnc', 'smear': 'dawnc', 'light_': 'dawnc'}, helm_=hopen('silver', 'gold', 'blond', False, 'ruby', 'amber'), top=lambda a, p, u: [a.P('dawnc' if i % 2 else 'gold', 31.4 + d(q)[0] * 14 - d(q)[1] * 2.4, 17 + d(q)[1] * 14 + d(q)[0] * 2.4, 31.4 + d(q)[0] * (25 if i % 2 else 21), 17 + d(q)[1] * (25 if i % 2 else 21), 31.4 + d(q)[0] * 14 + d(q)[1] * 2.4, 17 + d(q)[1] * 14 - d(q)[0] * 2.4, vol=1) for i, q in enumerate(range(-72, 73, 24))] and None, off_=skite('white', 'gold', 'sun', 'dawnc'), front=tabard('dawnc', 'sun', 'white', 'gold'), wpn=blade_('flame', 40, 3.4, 'dawnc', 'gold', 'ruby', 'sun', 'white'))
add('rassvet', 'Повелитель рассвета', 4, 'Крылья шлема и плащ пылают зарёй, длинный меч режет ночь пополам.', ray, **{**li, 'cape_': 'dawnc', 'smear': 'dawnc', 'light_': 'dawnc'}, mat='silver', padm='gold', pad=1.3, helm_=hknight('gold', 'white', 'white'), top=hwings('dawnc', .6, 'gold'), off_=skite('dawnc', 'gold', 'sun', 'white', 1.05), front=tabard('white', 'sun', 'dawnc', 'gold'), wpn=blade_('fork', 44, 3.6, 'dawnc', 'gold', 'ruby', 'wing', 'white'))
add('nechist', 'Гроза нечисти', 3, 'Кожаный плащ поверх лат, связка серебряных кольев и широкополая шляпа поверх кольчуги. Нечисть узнаёт его по шагам.', ce.crosscut, cape_='leath', smear='silver', trim='silver', helm_=lambda a, p, u: (coif(a), face(a, p, 'skin', 'hair', True), beard(a, 'hair')) and None, top=lambda a, p, u: (a.S('leath', 20, 14, 22, 3, 31, 0, 41, 3, 43, 14, vol=3), a.S('leath', 9, 17, 20, 11, 31, 10, 42, 11, 54, 16, 44, 20, 31, 17.6, 18, 20.6, vol=3), a.L('silver', 2.6, 21, 11.4, 31, 9.6, 42.4, 11.4, vol=1), a.gem('amber', 31, 10, 2.2)) and None, off_=lambda a, p, u: (u.palm(a), a.P('silver', -3, 2, 3, 2, 0, -17, vol=1), a.L('leath', 3, -3.4, 0, 3.4, 0, vol=1)) and None, front=tabard('white', 'cross', 'amber', 'gold'), wpn=blade_('falch', 38, 2.8, 'silver', 'gold', 'amber', 'basket', 'glow', True))
add('gnev_nebes', 'Гнев небес', 4, 'Молот пробивает столбом света до самой земли. Белые крылья на шлеме, взгляд без жалости.', ce.leap, cape_='white', smear='glow', mat='white', padm='gold', pad=1.4, helm_=hgreat('white', 'gold', 'amber'), top=hwings('white', .62, 'gold'), off_=skite('white', 'gold', 'sun', 'gold', 1.05), front=plates('white', 'gold', 'amber'), wpn=maul(31, 'gold', 'white', 'cross', 'white', 1.02, 'face'))

# ================================================================== кара
wr = dict(cape_='red', smear='ruby', light_='ruby')
add('kara', 'Рыцарь кары', 1, 'Красный плащ, меч длиннее прежнего, щит оставил дома: обе руки заняты замахом.', ce.crosscut, **wr, helm_=hopen('steel', 'gold', 'hair', True), top=crest('red', 13, 0, .85), front=tabard('red', 'cross', 'white', 'gold'), two=True, wpn=blade_('taper', 38, 3.6, 'steel', 'gold', 'ruby', 'down', None, False, 1.1, 'leath', None, 4))
add('sokrushitel', 'Сокрушитель лат', 2, 'Молот с клювом: вскрывает панцири, как орехи. На поясе трофейные застёжки.', ce.lowmace, **wr, helm_=hgreat('steel', 'dgold', 'ruby'), front=plates('steel', 'dgold'), trim='dgold', pad=1.2, **BOTH(17), wpn=warpick(29, 'hiron', 'dgold', .84, 24))
add('rassekayushchiy', 'Рассекающий', 3, 'Двусторонняя секира и рваный красный плащ. Перед ним всегда пусто на три шага.', spin, **{**wr, 'cape_': 'blood', 'rag': True}, helm_=hbarbute('hiron', 'dgold', 'ruby'), top=brush('red'), front=plates('steel', 'dgold', 'ruby'), trim='dgold', pad=1.2, **BOTH(17), wpn=axe(33, 'steel', 'dgold', True, .92, 'ruby', 24))
add('vikhr', 'Стальной вихрь', 4, 'Чёрные латы в золоте, алый конский хвост на шлеме и багряный плащ до земли. Когда он крутится, видно только сталь.', spin, **{**wr, 'cape_': None, 'smear': 'steel', 'light_': 'steel'}, mat='hiron', backs=capes('blood', 'gold', False, 23), helm_=hstorm('steel', 'gold', 'ruby', 'red'), front=plates('hiron', 'gold', 'ruby'), padm='gold', pad=1.45, **BOTH(18, slip=13, hand=(43, 43), wa=68, off=(26.3, 49.7)), wpn=stormaxe(34, 'steel', 'gold', 'ruby', .9, 24))
def _turn(a, p, u, q, fn):
    with a.at(0, 0, q): fn(a, p, u)
add('vershitel', 'Вершитель', 3, 'Чёрный капюшон палача и широкий меч без острия: колоть он не собирается.', ce.lowmace, **{**wr, 'cape_': 'black'}, mat='hiron', helm_=lambda a, p, u: (a.S('black', 13, 40, 13, 20, 20, 7, 31, 1, 42, 7, 48.6, 20, 48, 40, 31, 44, vol=4), [a.S(K, x - 4, 23.6, x, 21, x + 4, 23.6, x, 26, vol=0, ink=False) for x in (26, 38)], None if p.blink or p.hurt else [a.tone('ruby', 4, x, 23, x + 1, 23) for x in (25.4, 37.6)], a.l('gold', 3, 1.8, 14, 37, 31, 41.6, 47.6, 37)) and None, front=tabard('black', 'gem', 'ruby', 'gold'), two=True, wpn=blade_('exec', 40, 4.8, 'steel', 'gold', 'ruby', 'cross', 'ruby', True, 1.05, 'leath', None, 4))
add('pravosudie', 'Рука правосудия', 4, 'На глазах повязка, на груди весы. Меч палача в правой руке, и он уже взвесил вину.', ce.leap, **{**wr, 'cape_': 'black', 'light_': 'glow'}, mat='gold', padm='gold', pad=1.3, helm_=SEQ(hbare('white', None, True, 2), lambda a, p, u: a.P('black', 20, 21, 31, 19.6, 43, 21, 43, 27, 31, 27, 20.6, 27, vol=1) and a.S('black', 44, 22, 53, 20 + p.sway, 56, 27 + p.sway * 2, 49, 26, vol=1) and None), front=plates('black', 'gold', 'ruby'), off_=lambda a, p, u: (u.palm(a), a.L('gold', 2.2, 0, 2, 0, -12, vol=1), a.L('gold', 2.2, -10, -10 + p.sway, 10, -10 - p.sway, vol=1), [(chain(a, k * 10, -9 - k * p.sway, k * 10, 0 - k * p.sway), a.S('gold', k * 10 - 5, -k * p.sway, k * 10 + 5, -k * p.sway, k * 10 + 2, 4 - k * p.sway, k * 10 - 2, 4 - k * p.sway, vol=1)) for k in (-1, 1)]) and None, wpn=blade_('exec', 43, 4.6, 'white', 'gold', 'ruby', 'moon', 'ruby', False, 1.05, 'leath', None, 2))
na = dict(cape_='navy', smear='ice', light_='ice')
add('natisk', 'Рыцарь натиска', 2, 'Гнедой конь под красной попоной и копьё, которое не успевают отвести. Плащ летит за хозяином.', riders.gallop, **{**na, 'cape_': 'red'}, helm_=hknight('steel', 'gold', 'amber'), top=crest('red', 13, 0, .9), front=tabard('red', 'chevron', 'white', 'gold'), wpn=lance(50, 'white', 'gold', 'red', 'steel', 'ruby', False, .95), **mounted(warhorse('hair', 'coal', 'red', 'gold', 'steel', 'red')))
add('stroy', 'Пробивающий строй', 3, 'Серый конь в стальном налобнике, копьё длиннее жерди. Через строй он не обходит.', riders.pierce, **{**na, 'cape_': 'white'}, helm_=hgreat('steel', 'gold', 'ice', False), top=brush('white'), front=plates('steel', 'gold', 'ice'), pad=1.35, wpn=lance(60, 'white', 'gold', 'navy', 'steel', 'ice', False, .72), **mounted(warhorse('grey', 'hiron', 'navy', 'gold', 'steel', 'white', 'silver')))
add('burya', 'Белая буря', 4, 'Белый конь с ледяным рогом, ледяное перо на шлеме и ледяное копьё. За ними остаётся снежная просека.', riders.bound, **{**na, 'cape_': 'white'}, mat='white', helm_=hknight('white', 'silver', 'ice'), trim='silver', top=crest('ice', 13, 0, .95), front=tabard('frost', 'chevron', 'white', 'silver'), padm='white', pad=1.15, wpn=lance(60, 'frost', 'silver', 'ice', 'ice', 'ice', True, .72), **mounted(warhorse('white', 'ice', 'frost', 'silver', 'silver', 'white', 'ice', True)))
add('poedinshchik', 'Поединщик', 3, 'Вороной конь, тонкое копьё и острый глаз. Перчатку под ноги врагу уже бросил.', riders.tilt, cape_='purp', smear='viol', helm_=hopen('steel', 'gold', 'coal', False, 'viol'), top=crest('purp', 13, 0, 1.05), front=tabard('purp', 'chevron', 'gold', 'gold'), wpn=lance(50, 'dusk', 'gold', 'viol', 'steel', 'viol', False, .9), **mounted(warhorse('coal', 'dusk', 'purp', 'gold', 'steel', 'purp')))
add('nepobezhdyonny', 'Непобеждённый', 4, 'Золотой шлем и лавровый венок. На попоне гербы всех, кто вызвал его первым.', riders.salute, cape_='purp', smear='glow', mat='gold', padm='gold', pad=1.3, helm_=hopen('gold', 'gold', 'ginger', False, 'viol', None, 2), top=lambda a, p, u: [a.S('lime', 31 + k * x, y, 31 + k * (x + 5), y - 5, 31 + k * (x + 5), y + 2, vol=1) for k in (-1, 1) for x, y in ((3, 9), (8, 11), (12, 15))] and None, front=plates('gold', 'gold', 'viol'), wpn=lance(52, 'gold', 'white', 'purp', 'silver', 'viol'), **mounted(warhorse('tan', 'white', 'purp', 'gold', 'gold', 'white', 'gold', True)))

# второй обычный удар: секирой или кинжалом из левой руки, у опытных мечников ещё и обратный удар
KICK = dict({U.id: (riders.stab, 4) for U in ALL if U.steed_}, **{U.id: (backhand, 4) for U in ALL if U.tier > 2 and getattr(U.wpn, 'how', '') == 'cut'})
