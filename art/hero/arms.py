"""Оружие обликов героев и замахи под него. Рука — в точке (0, 0), остриё смотрит вверх (y меньше нуля).
Каждая вещь — рисовальщик f(a, p, u) с пометками: f.L — докуда достаёт, f.how — как ею бьют ('cut' рубят, 'smash' бьют молотом, 'lunge' колют)."""
from gearkit import *
from gearkit import _at
import rig


def tag(L, how):
    def w(f): f.L, f.how = L, how; return f
    return w
def both(f, *more):
    """оружие и украшения к нему"""
    g = SEQ(f, *more); g.L, g.how = f.L, f.how; return g

# ================================================================== клинки
def outline(shape, L, w):
    """край клинка справа снизу вверх и слева обратно: список точек"""
    y0 = -5
    if shape == 'flame':                                       # пламенеющий: волна по обоим краям
        n = 6; r = [(w * (1.12 if i % 2 else .74), y0 - (L - 11) * i / n) for i in range(n + 1)]; l = [(-w * (.74 if i % 2 else 1.12), y0 - (L - 11) * i / n) for i in range(n + 1)]; return [*r, (0, -L - 1), *l[::-1]]
    if shape == 'leaf': r = [(w * .8, y0), (w * .66, -L * .3), (w * 1.18, -L * .66), (w * .8, -L * .84)]; return [*r, (0, -L - 1), *[(-x, y) for x, y in r[::-1]]]
    if shape == 'taper': r = [(w, y0), (w * .56, -L + 6)]; return [*r, (0, -L - 1), *[(-x, y) for x, y in r[::-1]]]
    if shape == 'falch': return [(w * .8, y0), (w * 1.02, -L * .5), (w * 1.7, -L * .8), (w * 1.1, -L * .94), (-w * .5, -L - 1), (-w * .84, -L * .8), (-w * .8, y0)]
    if shape == 'barbed': return [(w, y0), (w * .8, -L * .3), (w * 2, -L * .4), (w * .8, -L * .46), (w * .72, -L * .8), (0, -L - 1), (-w * .8, -L * .78), (-w * .84, -L * .6), (-w * 2, -L * .54), (-w * .84, -L * .47), (-w, y0)]
    if shape == 'shard': return [(w * .8, y0), (w * 1.2, -L * .3), (w * .84, -L * .42), (w * 1.24, -L * .62), (w * .5, -L * .82), (w * .3, -L - 1), (-w * .5, -L * .84), (-w * .8, -L * .7), (-w * 1.24, -L * .5), (-w * .8, -L * .36), (-w * 1.1, -L * .2), (-w * .8, y0)]
    if shape == 'exec': return [(w * .92, y0), (w, -L + 3), (w * .7, -L), (-w * .7, -L), (-w, -L + 3), (-w * .92, y0)]
    if shape == 'fork': r = [(w, y0), (w * .8, -L * .6), (w * 1.1, -L * .84), (w * .9, -L - 1), (0, -L * .84)]; return [*r, *[(-x, y) for x, y in r[-2::-1]]]
    return [(w + 1.2, -9), (w, -11), (w * .94, -L + 7), (0, -L - 2), (-w * .94, -L + 7), (-w, -11), (-w - 1.2, -9), (-w, y0), (w, y0)]      # 'broad': палаш, у гарды два коротких уса
def guard_(a, k, m, gem, s, p, u):
    """гарда: поперечина с навершием по виду"""
    G = 7.6 * s
    if k == 'wing':
        for z in (-1, 1): [a.S(m, z * 1, -2, z * (5 + i), -5 - i * 2.4, z * (G + 3.4 - i * 1.6), -6 - i * 3, z * (G - i), -3 - i * 1.6, z * 3, -1, vol=1) for i in range(2)]
    elif k == 'sun':
        for q in (-80, -48, 48, 80): x, y = d(q); a.P(m, x * 3 - y * 1.8, -4 + y * 3 + x * 1.8, x * (G + 2), -4 + y * (G + 1), x * 3 + y * 1.8, -4 + y * 3 - x * 1.8, vol=1)
        a.E(m, 0, -4, 4.4, 4, vol=1)
    elif k == 'down':                                          # клеймор: плечи к клинку, на концах кольца
        for z in (-1, 1): a.L(m, 2.8, 0, -3, z * G, -7, vol=1); a.E(m, z * (G + 1), -7.6, 2, 2, vol=1); a.tone('black', 0, z * (G + 1) - .5, -8)
    elif k == 'basket':
        a.L(m, 2.8, -G, -4, G * .8, -4, vol=1); ring(a, 2.4, 1.6, 4.6, 5.4, m, 1, 2.8, (10, 190)); ring(a, 2.4, 1.6, 4.6, 5.4, m, 3, 1.4, (10, 190)); a.E(m, -G, -4, 1.7, 1.7, vol=1)
    elif k == 'thorn':
        for z in (-1, 1): a.P(m, 0, -5.4, z * 5, -6, z * (G + 2), -11, z * (G - .6), -3.6, z * 3, -1.6, 0, -1.6, vol=1)
    elif k == 'moon': a.S(m, -G - 1, -10, -G * .7, -4.4, 0, -2.2, G * .7, -4.4, G + 1, -10, G * .8, -2, 0, .8, -G * .8, -2, vol=1)
    elif k == 'skull':
        for z in (-1, 1): a.L(m, 2.8, 0, -3.4, z * G, -4.6, vol=1); a.E(m, z * (G + .4), -4.8, 1.8, 1.8, vol=1)
        smallskull(a, 0, -4.4, .82, 0, 'bone', gem or 'soul'); return
    elif k == 'heart': a.L(m, 3, -G, -3.4, G, -3.4, vol=1); [a.E(m, z * G, -3.6, 2.2, 2.4, vol=1) for z in (-1, 1)]; a.S(m, 0, .4, -4.6, -4, -2.6, -7.4, 0, -5.8, 2.6, -7.4, 4.6, -4, vol=1)
    else: a.L(m, 3, -G, -3, -G * .8, -4, G * .8, -4, G, -3, vol=1); [a.E(m, z * (G + .3), -2.8, 1.8, 1.8, vol=1) for z in (-1, 1)]
    if gem: a.gem(gem, 0, -3.8, 1.7)
def blade_(shape='broad', L=38, w=3, m='steel', g='gold', gem='ruby', guard='cross', glow=None, runes=False, s=1., grip='leath', knob=None, long=0):
    """меч. shape — вид клинка, guard — вид гарды, glow — цвет дола, runes — светящиеся знаки вместо сплошной полосы, long — рукоять под две руки"""
    @tag(L, 'cut')
    def f(a, p, u):
        q = [v for c in outline(shape, L, w) for v in c]; a.P(m, *q, vol=1); e = {'taper': .3, 'exec': .74, 'leaf': .4}.get(shape, .56)
        if shape == 'falch': a.l('white', 4, 1.2, w * .5, -8, w * .7, -L * .5, w * 1.2, -L * .8); a.l(m, 1, 1.2, -w * .4, -8, -w * .4, -L * .84)
        elif shape == 'shard': a.l('white', 4, 1.2, -w * .3, -8, w * .4, -L * .4, -w * .2, -L * .72, w * .1, -L); a.l(m, 1, 1, w * .5, -L * .34, w * .7, -L * .58)
        else: a.l('white', 4, 1.2, -w * e, -8, -w * e, -L * (.6 if shape in ('leaf', 'fork') else .8)); a.l(m, 1, 1.2, w * .14, -9, w * .14, -L * .74)
        if glow and runes:
            for i in range(int((L - 16) // 5)): y = -11 - i * 5; a.tone(glow, 3, 0, y, 0, y - 1, (-1, 1)[i % 2], y - 2); a.tone(glow, 4, 0, y)
        elif glow: a.l(glow, 3, 1.7, .2, -8, .2, -L * .82); a.l(glow, 4, 1, .2, -9, .2, -L * .5)
        if shape == 'exec': [a.E(K, x, -L + 5.6, .9, .9, vol=0, ink=False) for x in (-w * .4, w * .4)]
        z = 7 + long; a.L(grip, 3.2, 0, z, 0, -3, vol=1); [a.l('dgold', 3, 1, -1.4, v + 1, 1.4, v) for v in range(1, int(z), 3)]
        if knob == 'ring': ring(a, 0, z + 3, 2.8, 2.8, g, 1, 2.8); ring(a, 0, z + 3, 2.8, 2.8, g, 3, 1.2)
        elif knob == 'skull': smallskull(a, 0, z + 2.6, .74, 0, 'bone', glow or 'soul')
        else: a.E(g, 0, z + 1.6, 2.6, 2.4, vol=1); a.tone(knob or gem or g, 3, -1, z + 1, 0, z + 1)
        guard_(a, guard, g, gem, s, p, u)
    return f
def saber(L=38, m='steel', g='gold', gem='ruby', glow=None, w=2.9, bend=9):
    """изогнутая сабля с дужкой: выпуклое лезвие и дужка смотрят на врага, остриё загнуто назад"""
    def g_(a, p, u):
        c = lambda t, o: (o - bend * (4 * t * (1 - t)) * .55 + bend * .5 * t, -5 - (L - 4) * t)
        r = [c(t / 8, w * (1.02 if t < 6 else 1.02 - (t - 5) * .3)) for t in range(8)]; l = [c(t / 8, -w * (.8 if t < 6 else .8 - (t - 5) * .2)) for t in range(8)]; tip = c(1, w * .4)
        a.P(m, *[v for q in (*r, tip, *l[::-1]) for v in q], vol=1); a.l('white', 4, 1.2, *[v for t in range(1, 8) for v in c(t / 8, w * .55)]); a.l(glow or m, 3 if glow else 1, 1.3, *[v for t in range(0, 7) for v in c(t / 8, -w * .2)])
        a.L('leath', 3.2, 0, 7, 0, -3, vol=1); [a.l('dgold', 3, 1, -1.4, v + 1, 1.4, v) for v in (1, 4)]; a.L(g, 2.2, 6, -3.6, 6.4, 3, 2, 8, vol=1); a.S(g, -7, -5, 0, -4.8, 7, -5.4, 6.6, -2, 0, -1.6, -8, -2.4, vol=1); a.E(g, 0, 8, 2.4, 2.2, vol=1)
        if gem: a.gem(gem, 0, -3.6, 1.7)
    @tag(L, 'cut')
    def f(a, p, u):
        with a.at(0, 0, 0, -1, 1): g_(a, p, u)
    return f

# ================================================================== молоты, булавы, секиры
def shaft_(a, L, wood='wood', trim='gold', w=3.4, tail=11):
    a.L(wood, w, 0, tail, 0, -L, vol=1); a.L(trim, w + .8, 0, tail - 1, 0, tail + 1.4, vol=1); a.L('leath', w + .6, 0, 5, 0, -5, vol=1); [a.l(trim, 3, 1, -1.8, y + 1, 1.8, y - .4) for y in (-4, 0, 4)]; a.L(trim, w + .8, 0, -L + 9, 0, -L + 10.6, vol=1)
def maul(L=31, m='steel', trim='gold', sign='cross', glow=None, s=1., back='spike', wood='wood'):
    """боевой молот: огранённая голова, рельеф на бойке, сзади клюв или второй боёк"""
    @tag(L + 5, 'smash')
    def f(a, p, u):
        shaft_(a, L, wood, trim)
        with a.at(0, -L, 0, s):
            if back == 'spike': a.P(m, -5, -5, -12, -3.6, -19, 1, -12, 2.8, -5, 4, vol=1); a.l('white', 4, 1, -7, -3, -15, -.4)
            else: a.P(m, -6, -7, -13.6, -8.4, -15, -5, -15, 5, -13.6, 8.4, -6, 7, vol=2); a.L(trim, 2, -10.4, -7.4, -10.4, 7.4, vol=1)
            a.P(m, 5, -6, 11, -8.8, 14.6, -8.4, 16, -5, 16, 5, 14.6, 8.4, 11, 8.8, 5, 6, vol=2); a.l('white', 4, 1.2, 12, -6.6, 14, -6); a.L(trim, 2.2, 10.8, -7.8, 10.8, 7.8, vol=1)
            a.P(trim, -6, -7, 0, -9.4, 6, -7, 6, 7, 0, 9.4, -6, 7, vol=2)
            if sign == 'cross': a.P(glow or 'white', -1, -6, 1, -6, 1, -2.4, 4, -2.4, 4, -.4, 1, -.4, 1, 6, -1, 6, -1, -.4, -4, -.4, -4, -2.4, -1, -2.4, vol=0)
            elif sign == 'skull': smallskull(a, 0, 0, .95, 0, 'bone', glow or 'soul')
            elif sign: a.gem(sign, 0, 0, 3.2)
            if glow: a.l(glow, 3, 1.4, 13.6, -4, 13.6, 4)
            a.P(trim, -2.4, -9, 0, -15, 2.4, -9, vol=1)
    return f
def warpick(L=30, m='hiron', trim='dgold', s=1., tail=11):
    """клевец: спереди четырёхгранный боёк, сзади длинный клюв"""
    @tag(L + 4, 'smash')
    def f(a, p, u):
        shaft_(a, L, 'wood', trim, 3.4 + (s > 1.1), tail)
        with a.at(0, -L, 0, s): a.P(m, 3, -5, 15, -4, 24, 5, 13, 2.4, 3, 4, vol=1); a.l('white', 4, 1.2, 5, -3, 14, -2.4, 21, 2.6); a.P(m, -3, -6, -9, -7, -11.4, -4, -11.4, 4, -9, 7, -3, 6, vol=2); [a.l(m, 0, 1, -11, y, -8, y) for y in (-2, 2)]; a.P(trim, -4, -6.4, 4, -6.4, 4, 5.6, -4, 5.6, vol=1); a.gem('ruby', 0, -.4, 2); a.P(m, -2, -6, 0, -14, 2, -6, vol=1)
    return f
def mace(kind='flange', L=28, m='steel', trim='gold', gem=None, s=1., wood='leath'):
    """булава: flange — шесть перьев, star — шар с шипами, sun — солнце на рукояти, bloom — цветок"""
    @tag(L + 5, 'smash')
    def f(a, p, u):
        shaft_(a, L, wood, trim, 3.2, 9)
        with a.at(0, -L, 0, s):
            if kind == 'flange':
                for z in (-1, 1): a.P(m, z * 1, -9, z * 6.4, -7, z * 9, -1, z * 6, 4.6, z * 1, 7, vol=1); a.l('white' if z < 0 else m, 4 if z < 0 else 1, 1.2, z * 5.4, -5, z * 7.4, -1, z * 5, 3)
                a.P(m, -2.8, -9.6, 2.8, -9.6, 3.4, -1, 2.4, 7.4, -2.4, 7.4, -3.4, -1, vol=1); a.L(trim, 2, -5.6, 5.6, 5.6, 5.6, vol=1); a.P(trim, -2.4, -9, 0, -15, 2.4, -9, vol=1); gem and a.gem(gem, 0, -1.6, 2)
            elif kind == 'star':
                for q in range(-135, 136, 45): x, y = d(q); a.P(m, x * 5 - y * 2.2, y * 5 + x * 2.2, x * 12.6, y * 12.6, x * 5 + y * 2.2, y * 5 - x * 2.2, vol=1)
                a.E(m, 0, 0, 7, 7, vol=3); a.L(trim, 2, -6.4, 1, 0, 2.6, 6.4, 1, vol=1); a.P(m, -2, -3, 0, -6, 2, -3, 0, -.6, vol=1); gem and a.gem(gem, 0, -2.6, 2)
            elif kind == 'sun':
                for i in range(8): x, y = d(i * 45); r = 13 if i % 2 == 0 else 10; a.P(m, x * 4 - y * 2.2, y * 4 + x * 2.2, x * r, y * r, x * 4 + y * 2.2, y * 4 - x * 2.2, vol=1)
                a.E(trim, 0, 0, 6, 6, vol=1); a.E(gem or 'glow', 0, 0, 3.6, 3.6, vol=0, ink=False, lift=1); a.tone('white', 4, -1.4, -1.4)
            else:
                for z in (-1, 1): a.S('lime', z * 1, 6, z * 9, 3, z * 12, -4, z * 5, -1, vol=1); a.S(m, z * 1, 3, z * 7.6, -2, z * 7.4, -10, z * 2, -6, vol=1)
                a.S(m, 0, 3, -4, -4, 0, -13, 4, -4, vol=1); a.gem(gem or 'lime', 0, -2, 2.4)
    return f
def warmace(a, L, tail, m='steel', trim='gold', gem='ruby', s=1.34):
    """огромная двуручная булава: шесть толстых перьев, золотые обручи, крест ордена на лице. Для carried() в folk.py: fn(a, L, tail)"""
    a.L('wine', 4.2, 0, tail, 0, -L, vol=1); a.E(trim, 0, tail + 1, 3, 3, vol=2); a.L(trim, 5.4, 0, -L + 14, 0, -L + 16.4, vol=1)
    with a.at(0, -L, 0, s):
        for z in (-1, 1):
            a.P(m, z * 2, -10, z * 7.4, -9.4, z * 11, -4, z * 11, 2, z * 7.4, 7.4, z * 2, 8, vol=2); a.P(m, z * 1, -9.4, z * 5.6, -8, z * 6.6, -1, z * 5.6, 5.6, z * 1, 7, vol=1)
            a.l('white' if z < 0 else m, 4 if z < 0 else 1, 1.2, z * 7, -8, z * 9.8, -3.6, z * 9.8, 1.4)
        a.P(m, -3.4, -10.4, 3.4, -10.4, 4.2, -1, 3.2, 8, -3.2, 8, -4.2, -1, vol=2)
        for y in (-9.4, 7): a.L(trim, 2.4, -6.4, y, 6.4, y, vol=1)
        a.P(trim, -2.6, -10, 0, -16, 2.6, -10, vol=1); a.P(trim, -1.1, -7.4, 1.1, -7.4, 1.1, -3.5, 4.4, -3.5, 4.4, -1.3, 1.1, -1.3, 1.1, 5.4, -1.1, 5.4, -1.1, -1.3, -4.4, -1.3, -4.4, -3.5, -1.1, -3.5, vol=0); a.gem(gem, 0, -2.4, 1.6)
def axe(L=32, m='steel', trim='gold', two=False, s=1., gem='ruby', tail=11):
    """секира с бородой; two — две лопасти"""
    @tag(L + 5, 'cut')
    def f(a, p, u):
        shaft_(a, L + 6, 'wood', trim, 3.2, tail)
        for z in ((-1, 1) if two else (1,)):
            with a.at(0, -L, 0, z * s, s):
                a.S(m, 1, -5, 6, -6.4, 12, -13, 15.4, -14, 18.4, -5, 18, 5, 13.4, 14, 11, 7, 6.4, 3.6, 1, 4, vol=2); a.l('white', 4, 1.6, 14.4, -11.6, 16.6, -4.4, 16.2, 4, 13.2, 11); a.l(m, 1, 1.2, 11, -8, 12.6, -2, 11.4, 5); a.gem(trim, 7, -1.4, 1.6)
        if not two: a.P(m, -1, -L - 4 * s, -9 * s, -L - 1, -1, -L + 3 * s, vol=1)
        a.P(trim, -3, -L - 7, 3, -L - 7, 3, -L + 6, -3, -L + 6, vol=1); gem and a.gem(gem, 0, -L - .6, 2); a.P(m, -2, -L - 7, 0, -L - 13, 2, -L - 7, vol=1)
    return f
def stormaxe(L=36, m='steel', trim='gold', gem='ruby', s=1., tail=24):
    """великая секира: два лезвия полумесяцем больше шлема хозяина, прорези насквозь, зубья по внутренней кромке, золотая оковка и копейное перо сверху"""
    @tag(L + 7, 'cut')
    def f(a, p, u):
        a.L('hiron', 4.6, 0, tail, 0, -L - 4, vol=1); a.P(trim, -3, tail - 1, 3, tail - 1, 1.8, tail + 3, 0, tail + 8, -1.8, tail + 3, vol=1); [a.L(trim, 5.4, 0, y, 0, y + 1.6, vol=1) for y in (-L + 11, 7, tail - 6)]; [a.l(trim, 3, 1.1, -2, y + 1.2, 2, y - .8) for y in range(-L + 16, 5, 4)]
        for z in (-1, 1):
            with a.at(0, -L, 0, z * s, s):
                a.S(m, 2, -6, 7, -8, 11, -15, 15, -21, 21.4, -15, 24.6, -4, 24, 7, 19, 16, 12.6, 19, 10.6, 12, 7, 5, 2, 4.6, vol=3)
                a.S(K, 9, -5, 13, -9.4, 16.4, -4, 15.6, 5, 12.4, 9, 9.4, 3, vol=0, ink=False); [a.P(m, 16.4, y - 2, 12.6, y, 16.4, y + 2, vol=0, ink=False, lift=1) for y in (-4.6, -.4, 3.8)]
                a.l('white', 4, 1.9, 16.4, -18.4, 21, -11.4, 22.8, -3.4, 22, 6, 17.4, 14.6); a.l(trim, 3, 1.5, 8, -8, 13, -13.4, 18.4, -5, 17.4, 6, 12.6, 13); a.L(trim, 2.6, 2, -1, 9, -1, vol=1)
        a.P(trim, -4.4, -L - 8, 4.4, -L - 8, 5.4, -L, 3.6, -L + 8, -3.6, -L + 8, -5.4, -L, vol=2); a.gem(gem, 0, -L - .4, 3); a.P(m, -3, -L - 8, 0, -L - 19, 3, -L - 8, vol=1); a.l('white', 4, 1, -.8, -L - 15, -1.6, -L - 9)
    return f
def boneclub(L=28, spikes_=True):
    """берцовая кость великана, обмотанная ремнём, с вбитыми клыками"""
    @tag(L + 4, 'smash')
    def f(a, p, u):
        if spikes_: [a.P('white', z * 2, -L + 3 + y, z * 9.6, -L + y - 1.6, z * 2, -L + y - 2, vol=1) for z, y in ((-1, 4), (1, 6), (-1, 11), (1, 13))]
        a.L('bone', 4.2, 0, 9, 0, -6, vol=1); a.P('bone', -2.2, -4, 2.2, -4, 3.6, -L + 2, -3.6, -L + 2, vol=1); [a.E('bone', z * 3.8, -L - 1.6, 4.6, 4.4, vol=2) for z in (-1, 1)]; [a.E('bone', z * 2.4, 10, 2.8, 2.6, vol=1) for z in (-1, 1)]
        [a.L('leath', 2, -2.4, y + 1, 2.4, y - .6, vol=1) for y in (-3, 1, 5)]; a.L('hiron', 2.6, -3.6, -L * .58, 3.6, -L * .58, vol=1); a.l('dbone' if 'dbone' in M else 'bone', 1, 1, -.6, -L + 1, .6, -L + 6, -.4, -L + 9)
    return f

# ================================================================== древковое
def spear(kind='wing', L=38, m='steel', trim='gold', gem=None, wood='wood', glow=None, flag=None, s=1.):
    """копьё: wing — рогатина с крылышками, partisan — широкое перо с полумесяцем, sun — перо на солнце, ice — ледяная игла, snake — змеи по древку, bone — клык дракона"""
    @tag(L + 5, 'lunge')
    def f(a, p, u):
        a.L(wood, 3, 0, 21, 0, -L + 9, vol=1); a.P(trim, -1.8, 20, 1.8, 20, 0, 25, vol=1); [a.l(trim, 3, 1, -1.6, y + 1, 1.6, y) for y in (-6, 5)]
        with a.at(0, -L + 8, 0, s):
            if flag: q = p.sway; a.S(flag, 1, 2, 9, 1 + q, 20, 4 - q, 14, 6.6, 20, 11 - q, 9, 10 + q, 1, 11, vol=2); a.l('gold', 3, 1.2, 2, 3, 9, 2.4 + q, 17, 4.8 - q)
            if kind == 'wing': [a.P(trim, 0, 1, z * 7.4, -4, z * 5, 1.4, 0, 4, vol=1) for z in (-1, 1)]; a.S(m, 0, -17, 4.4, -7, 2, 0, -2, 0, -4.4, -7, vol=1)
            elif kind == 'partisan': [a.S(trim, 0, 3, z * 6, 1, z * 9.6, -8, z * 5, -3, 0, -2, vol=1) for z in (-1, 1)]; a.P(m, 0, -20, 4.6, -7, 3, 0, -3, 0, -4.6, -7, vol=1)
            elif kind == 'sun':
                for q in range(0, 360, 45): x, y = d(q + 22); a.P(m, x * 4 - y * 1.6, -2 + y * 4 + x * 1.6, x * 10, -2 + y * 10, x * 4 + y * 1.6, -2 + y * 4 - x * 1.6, vol=1)
                a.E(trim, 0, -2, 5.4, 5.4, vol=1); a.S(m, 0, -23, 4, -13, 2.4, -6, -2.4, -6, -4, -13, vol=1); a.E('glow', 0, -2, 2.6, 2.6, vol=0, ink=False, lift=1)
            elif kind == 'ice': [a.P(m, z * 1, 3, z * 8, -7, z * 3, -4, vol=1) for z in (-1, 1)]; [a.P(m, z * 1, -2, z * 6.4, -14, z * 2, -8, vol=1) for z in (-1, 1)]; a.P(m, 0, -23, 4.2, -8, 2.4, 2, -2.4, 2, -4.2, -8, vol=1)
            elif kind == 'snake':
                for z in (-1, 1): a.L('moss', 3, z * 1, 10, z * 5, 4, z * 2, -2, z * 7, -8, vol=1); a.S('moss', z * 5, -7, z * 6, -12, z * 10, -12, z * 10.4, -7, vol=1); a.tone('ruby', 4, z * 8, -10)
                a.P(m, 0, -20, 4, -8, 2.4, 0, -2.4, 0, -4, -8, vol=1)
            else: [a.S('bone', 0, 4, z * 6, 0, z * 9, -9, z * 4, -3, 0, -1, vol=1) for z in (-1, 1)]; a.S(m, -2.6, 2, -3.4, -10, 2, -22, 3.6, -9, 2.6, 2, vol=1)
            if kind != 'bone': a.l('white', 4, 1.2, -1.2, -15, -2.2, -7.4, -1.2, -2)
            a.l(glow or m, 3 if glow else 1, 1.2, .8, -13, .8, -2); a.L(trim, 3.4, 0, 1.4, 0, 4.6, vol=1); gem and a.gem(gem, 0, 1.6, 2)
    return f
def lance(L=40, m='white', trim='gold', stripe='red', tip='steel', gem=None, ice=False, t_=1.):
    """турнирное копьё: щиток над рукой, витая полоса, коронка на конце. t_ — размер наконечника"""
    @tag(L + 5, 'lunge')
    def f(a, p, u):
        a.L('leath', 3.8, 0, 15, 0, -3, vol=1); a.P(m, -3, 13, 3, 13, 4, 19, 0, 21, -4, 19, vol=1); a.P(m, -4.8, -7, 4.8, -7, 1.4, -L + 2, -1.4, -L + 2, vol=2)
        nn = max(4, round(L / 9))
        for i in range(nn): t = i / (nn + .6); h = 4.6 - 3 * t; y = -12 - (L - 18) * t; a.l(stripe, 2, 2.4, -h + .8, y + 1.6, h - .8, y - 1.8); a.l(stripe, 3, 1, -h + .8, y + .6, 0, y - .8)
        a.S(trim, -9.4, -2, 0, -4.6, 9.4, -2, 6.4, -8.6, 0, -10.6, -6.4, -8.6, vol=2); a.l('white', 4, 1.2, -6, -5.6, 0, -8, 4, -7); gem and a.gem(gem, 0, -6.4, 2)
        if ice: [a.P(tip, z * .8, -L + 10 * t_ + 2, z * 6 * t_, -L + 2, z * 1, -L + 6, vol=1) for z in (-1, 1)]
        a.L(trim, 3.4, 0, -L + 2.6, 0, -L + .6, vol=1); a.P(tip, -2.6 * t_, -L + 1, 2.6 * t_, -L + 1, 0, -L - 8 * t_, vol=1)
    return f
def standard(m='blue', trim='gold', sign='cross', col='white', L=41, big=1., tip='steel', fringe=None):
    """боевое знамя: полотнище с каймой и кистями, наверху настоящее копейное перо, им и колют"""
    @tag(L + 7, 'lunge')
    def f(a, p, u):
        s = p.sway; a.L('wood', 3, 0, 21, 0, -L, vol=1); a.P(trim, -1.8, 20, 1.8, 20, 0, 25, vol=1)
        with a.at(1, -L + 5, 0, big):
            a.P(m, 0, 0, 12, .6 + s * .6, 24, -1 + s, 25 + s, 15, 27 + s, 24, 18, 19 + s, 12, 25 + s * .5, 7, 19.6, 0, 22, vol=3); c = fringe or trim
            a.l(c, 3, 2, 1, 1.4, 12, 2 + s * .6, 24, .4 + s); a.l(c, 2, 1.4, 25 + s, 23, 18, 18 + s, 12, 23.6 + s * .5, 7, 18.4, 1, 20.6); a.l(m, 1, 1.2, 16, 4 + s, 17, 16 + s)
            with a.at(12, 12.4, 0, .82): emblem(a, sign, col)
            [a.E(c, x, y, 1.5, 1.7, vol=1) for x, y in ((27 + s, 25), (12, 26.4 + s * .5))]
        a.L(trim, 2.6, -5, -L + 1, 5, -L + 1, vol=1); [a.E(trim, z * 5.4, -L + 1, 1.6, 1.6, vol=1) for z in (-1, 1)]; a.P(tip, 0, -L - 14, 3.8, -L - 5, 1.8, -L, -1.8, -L, -3.8, -L - 5, vol=1); a.l('white', 4, 1.1, -1, -L - 9, -1.6, -L - 4)
    return f

# ================================================================== замахи. Кадр 4 — удар
def _pose(u, way, ks):
    r = rig.rest(u); th = rig.DIRS[way][0] if way != 'side' else 96; out = []
    for i, k in enumerate(ks):
        q = dict(r); q.update(pose='attack', smear=None, stride=0); q.update(k); q.update(th=th, t=i / 7, f=i, hang=q['wa']); out.append(q)
    return out
def _h(x, y, wa, **k): return dict(hand=(x, y), wa=wa, **k)
CUT = dict(
    side=[_h(45, 28, -14, lean=-3, bob=1, away=1), _h(39, 14, -48, lean=-8, dx=-3, bob=1, away=1, behind=1), _h(36, 11, -70, lean=-12, dx=-5, bob=2, away=1, behind=1, stride=-.4), _h(50, 14, 22, lean=3, dx=4, smear=(-76, 24), away=1, stride=.5),
          _h(54, 38, 100, lean=13, dx=9, bob=2, smear=(-24, 102), mouth=1, stride=.95), _h(49, 48, 140, lean=14, dx=9, bob=3, smear=(66, 142), mouth=1, stride=.95), _h(51, 45, 92, lean=6, dx=4, bob=1, stride=.4), {}],
    down=[_h(46, 28, -8, lean=-3, bob=1, away=1), _h(41, 13, -40, lean=-7, dy=-1, bob=1, away=1, behind=1), _h(38, 10, -58, lean=-9, dy=-2, bob=2, away=1, behind=1), _h(53, 20, 52, lean=4, dx=2, dy=1, smear=(-62, 54)),
          _h(50, 45, 154, lean=9, dx=4, dy=5, bob=3, smear=(24, 156), mouth=1, stride=.5), _h(42, 49, 188, lean=8, dx=3, dy=5, bob=4, smear=(112, 190), mouth=1, stride=.5), _h(50, 46, 116, lean=4, dx=2, dy=2, bob=2), {}],
    up=[_h(42, 34, -36, lean=-3, bob=1), _h(34, 24, -74, lean=-7, dx=-2, bob=2, behind=1, away=1), _h(31, 21, -92, lean=-10, dx=-3, bob=3, behind=1, away=1), _h(40, 12, -36, lean=-2, dy=-2, smear=(-94, -34), away=1),
        _h(50, 14, 24, lean=6, dx=3, dy=-4, bob=-1, smear=(-66, 26), away=1, mouth=1), _h(55, 22, 60, lean=8, dx=4, dy=-4, smear=(-6, 62), away=1, mouth=1), _h(52, 34, 34, lean=3, dx=2, dy=-1), {}],
    upl=[_h(51, 34, 40, lean=3, bob=1), _h(54, 29, 68, lean=6, dx=2, bob=2), _h(55, 28, 82, lean=8, dx=3, bob=3), _h(48, 12, 18, lean=1, dy=-2, smear=(84, 16), away=1),
         _h(35, 8, -26, lean=-6, dx=-4, dy=-4, bob=-1, smear=(56, -28), away=1, headx=1.5, mouth=1), _h(26, 13, -60, lean=-8, dx=-5, dy=-4, smear=(4, -62), away=1, headx=1.5, mouth=1), _h(50, 31, 6, dx=-1), {}],
    downl=[_h(50, 28, 24, lean=2, bob=1), _h(51, 16, 0, lean=4, bob=1, away=1), _h(50, 12, -12, lean=5, dy=-2, bob=2, away=1), _h(55, 34, 92, lean=2, dy=1, smear=(-14, 94)),
           _h(32, 48, 206, lean=-7, dx=-4, dy=5, bob=3, smear=(80, 208), mouth=1, stride=-.5), _h(23, 45, 238, lean=-9, dx=-5, dy=5, bob=3, smear=(156, 240), mouth=1, stride=-.5), _h(43, 48, 150, lean=-3, dx=-2, dy=2, bob=2), {}])
def gripped(u, ks, near=9):
    """вторая рука держит ту же рукоять"""
    for i, k in enumerate(ks):
        x, y = d(k['wa']); t = (.6, 1, 1, 1, 1, 1, .6, 0)[i] if len(ks) == 8 else k.get('two_', 1); o = (k['hand'][0] - x * near, k['hand'][1] - y * near); k['off'] = rig.lerp(k['off'], o, t)
    return ks
def cut(u, way):
    """рубящий удар: клинок уходит за голову, широкий шаг, полная дуга и пронос мимо"""
    ks = _pose(u, way, CUT[way])
    for i, k in enumerate(ks):
        if 2 < i < 6: k['off'] = (u.off[0] - 3, u.off[1] + 1)
        elif i: k['off'] = (u.off[0] + 3, u.off[1] - 2) if i < 3 else k['off']
    return gripped(u, ks) if getattr(u, 'two', 0) else ks
def smash(u, way):
    """молот тяжёлый: дольше висит за спиной, падает отвесно и продавливает"""
    ks = cut(u, way)
    for i in (1, 2): ks[i]['lean'] *= 1.25; ks[i]['bob'] += 1
    for i in (4, 5): ks[i]['bob'] += 2; ks[i]['lean'] *= 1.1
    ks[5].update(hand=ks[4]['hand'], wa=ks[4]['wa'] + 4 * (1 if way != 'upl' else -1), smear=None); return gripped(u, ks) if getattr(u, 'two', 0) else ks
def lunge(u, way):
    """колющий удар древковым: наклонил остриё на врага, отвёл руку, выпад всем телом"""
    th = rig.DIRS[way][0]; x, y = d(th); r = rig.rest(u); up = way in ('up', 'upl'); q = lambda m: (39 + x * m + (2 if way == 'up' else 0), 41 + y * m * (.95 if y < 0 else .55)); fy = min(y, .5)
    B = dict(th=th, wa=th); hold = [(-6, -4, -2, 1), (-11, -8, -5, 2), (-13, -10, -7, 3), (7, 6, 5, 1), (18, 13, 11, 1), (16, 12, 10, 2)]; ks = []
    for i, (m, le, dx, bob) in enumerate(hold): ks.append(dict(B, hand=q(m), lean=le * x, dx=dx * x, dy=dx * fy * .5, bob=bob, stride=(-.2, -.4, -.6, .5, 1, 1)[i] * abs(x), smear='line' if i in (3, 4) else None, mouth=int(i in (4, 5)), away=int(up and i > 2)))
    ks[0] = {**rig.mix(r, {**r, **ks[0]}, .7), 'away': 0}; back = rig.mix({**r, **ks[5]}, r, .55); ks += [dict(back, mouth=0, smear=None, stride=.4 * abs(x), away=0), {}]
    if way == 'upl':
        for i in range(6): s = rig.OVER['thrust'][i]; ks[i] = dict(ks[i], hand=(ks[i]['hand'][0] + s[0], ks[i]['hand'][1] + s[1]), headx=1.5 if i > 2 else 0, behind=int(i < 3))
        rig.clear(u, ks[6])
    ks = _pose(u, way, ks)
    for i in (3, 4, 5): ks[i]['off'] = (u.off[0] - 3, u.off[1] + 1)
    for k in ks[:6]: k['wa'] -= k['lean'] * .8       # корпус наклонён, а остриё смотрит точно на врага
    if way == 'side':
        for i in range(1, 6): ks[i]['hand'] = (ks[i]['hand'][0], ks[i]['hand'][1] - 2)
    return ks
HOW = dict(cut=cut, smash=smash, lunge=lunge)
def arm(k):
    """по пометкам на оружии выбрать замах и длину; звать из add() веток"""
    w = k.get('wpn'); how = getattr(w, 'how', None)
    if not how: return k
    k.setdefault('own', staticmethod(HOW[how])); k.setdefault('steel_', True); k['wlen'] = w.L; k.setdefault('swidth', 13 + w.L * .06); how == 'lunge' and k.update(kind='thrust'); return k

# ---- второй обычный удар (строка kick)
def C_(u, *ks):
    r = rig.rest(u); out = []
    for i, k in enumerate(ks): q = dict(r); q.update(th=96, smear=None, pose='crit', shot=0, stride=0, k=1); q.update(k); q.update(hang=q['wa'], f=i, t=i / 9); out.append(q)
    return out
def backhand(u):
    """обратный удар: клинок от левого бока поперёк, слева направо"""
    ks = C_(u, _h(38, 40, -50, lean=-2, bob=1), _h(27, 40, -86, lean=-7, dx=-3, bob=2, behind=1), _h(23, 41, -100, lean=-10, dx=-5, bob=3, behind=1, stride=-.4), _h(44, 40, 20, lean=2, dx=3, smear=(-100, 22), stride=.5), _h(55, 37, 94, lean=10, dx=9, bob=1, smear=(-20, 96), mouth=1, stride=.9), _h(54, 34, 118, lean=9, dx=9, smear=(60, 120), mouth=1, stride=.9), _h(51, 40, 60, lean=4, dx=4, stride=.4), {})
    return gripped(u, ks) if getattr(u, 'two', 0) else ks
def offaxe(u):
    """второй секирой: правая ушла за спину, левая рубит сверху"""
    r = dict(behind=1)
    return C_(u, dict(off=(11, 34), oa=-14, lean=-3, bob=1), dict(r, off=(9, 20), oa=-34, lean=-8, dx=-3, bob=2, hand=(45, 45), wa=30), dict(r, off=(12, 14), oa=-50, lean=-11, dx=-5, bob=2, hand=(42, 46), wa=50, away=1, stride=-.4), dict(r, off=(36, 13), oa=44, lean=5, dx=5, hand=(38, 45), wa=70, away=1, stride=.5), dict(r, off=(56, 37), oa=116, lean=14, dx=12, bob=2, hand=(34, 44), wa=-110, stride=1, mouth=1),
              dict(r, off=(54, 44), oa=140, lean=14, dx=12, bob=3, hand=(34, 44), wa=-110, stride=1, mouth=1), dict(off=(32, 44), oa=60, lean=7, dx=6, hand=(43, 44), wa=-20, stride=.5), dict(off=(16, 45), oa=8, lean=1, dx=2))
def dagger(u):
    """кинжалом: шпага отводит чужой клинок, левая рука быстро колет"""
    return C_(u, _h(50, 34, 40, lean=2, off=(13, 42)), _h(49, 26, 4, lean=-4, dx=-2, off=(10, 41), oa=60, bob=1, smear=(60, 6)), _h(47, 23, -18, lean=-9, dx=-4, off=(7, 42), oa=104, bob=2, stride=-.4), _h(42, 28, -44, lean=6, dx=6, off=(34, 40), oa=112, behind=1, stride=.6), _h(38, 32, -62, lean=15, dx=15, off=(59, 38), oa=114, behind=1, bob=1, stride=1, mouth=1),
              _h(38, 33, -62, lean=14, dx=15, off=(58, 39), oa=114, behind=1, bob=2, stride=1, mouth=1), _h(45, 38, -20, lean=6, dx=8, off=(32, 42), oa=80, stride=.5), dict(lean=1, dx=2, off=(16, 44), oa=10))
