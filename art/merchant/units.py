"""Ветка Купца: 17 бойцов. Каждый нарисован отдельно: силуэт, оружие и умение свои."""
import math
from kit import d, M, INK

K = INK


# ------------------------------------------------------------------ общие детали
def legs(a, p, mat, boot, wide=6, w=7, cuff=None, trim=None):
    for k in (-1, 1):                       # дальняя нога, потом ближняя
        s = p.stride * k
        x = 30 + k * wide + s * 9
        y = 58 - max(0, p.lift * k) * 5 * (1 if p.pose == 'walk' else 0)
        a.L(mat, w, 30 + k * (wide - 1), 46 + p.bob, 30 + k * wide + s * 3, 52, x, y - 2)
        with a.at(x, y, -s * 14):
            a.S(boot, -4, -5, 3, -5, 4, -2, 8, -1, 8.5, 2, -4, 2)
            a.l(boot, 0, 1, -3, 1.5, 8, 1.5)
            if cuff:
                a.R(cuff, -4.5, -7, 8.5, 3, vol=1)
            if trim:
                a.gem(trim, 1, -3, 1.4)


def eye(a, x, ex, c, glow):
    """глаз бойца не в натуральную величину: ровно 3 на 4 точки и всегда на одном расстоянии от второго, иначе при дыхании точки округляются по-разному и глаза гуляют"""
    s = abs(a.mat[0]); n = -1 if a.mat[0] < 0 else 1; u, v = a.tr(27 + x + .5, 22.5); u = math.floor(u) + n * round((ex - 27 - x) * s); v = math.floor(v)
    def dot(i, j, q):
        if 0 <= u + n * i < a.img.shape[1] and 0 <= v + j < a.img.shape[0]: a.img[v + j, u + n * i] = tuple(q) + (255,)
    w, h = max(2, round(3 * s)), max(3, round(4 * s))
    for j in range(h):
        for i in range(w): dot(i, j, c)
    dot(0, 0, M['white'][4])
    if glow: dot(1, 1, M[glow][3]); dot(1, 2, M[glow][3])


def face(a, p, skin='skin', brow='hair', evil=False, glow=None, wink=False, x=0, smile=1):
    """лицо в три четверти, как у бойцов из игры"""
    a.S(skin, 22 + x, 20, 31 + x, 17, 40 + x, 19, 42 + x, 25, 40 + x, 31, 33 + x, 34, 25 + x, 32, 21 + x, 26, vol=2)
    a.E(skin, 21.5 + x, 26, 2, 2.6, vol=1)
    a.tone(skin, 1, 21 + x, 26)
    for i, ex in enumerate((27, 36)):
        ex += x
        if p.blink or p.hurt or (wink and i):
            a.l(K, 0, 1, ex - .5, 26, ex + 2.5, 26 if not p.hurt else 25)
        else:
            c = M[glow][1] if glow else K
            if a.mat[0] != 1 and abs(a.mat[1]) < .13: eye(a, x, ex, c, glow)
            else:
                for yy in range(22, 26):
                    a.tone(c, 0, ex, yy, ex + 1, yy, ex + 2, yy)
                a.tone('white', 4, ex, 22)
                if glow:
                    a.tone(glow, 3, ex + 1, 23, ex + 1, 24)
        dy = (1 if i == 0 else 0) if not evil else (-1 if i == 0 else 1)
        a.l(brow, 1, 1.5, ex - 1, 20.5 + (0 if not evil else -.5) + (dy if i else 0), ex + 3, 20.5 + (1.2 if (evil and not i) else -.6 if not evil else -.4))
    a.tone(skin, 1, 34 + x, 27, 35 + x, 27).tone(skin, 4, 34 + x, 25, 34 + x, 26)
    if p.mouth:
        a.flat('ruby', 0, 31 + x, 29, 36 + x, 29, 36 + x, 32, 31 + x, 32)
        a.l('white', 4, 1, 32 + x, 29.5, 35 + x, 29.5)
    else:
        a.l(skin, 0, 1, 31 + x, 30.5, 35 + x, 30.5)
        if smile:
            a.tone(skin, 0, 36 + x, 29)


def beard(a, mat, long=0, x=0):
    a.S(mat, 22 + x, 26, 26 + x, 28.5, 31 + x, 27.5, 34 + x, 28.3, 40 + x, 26.5, 41 + x, 32, 37 + x, 37 + long, 32 + x, 39 + long, 26 + x, 37 + long * .6, 22 + x, 31)
    a.l(mat, 1, 1, 28 + x, 33, 31 + x, 37 + long)
    a.l(mat, 1, 1, 35 + x, 33, 34 + x, 36 + long)
    a.l(mat, 4, 1.4, 27 + x, 29.5, 31.5 + x, 28.7)
    a.l(mat, 4, 1.4, 34 + x, 28.7, 38 + x, 28.5)


def lip(a, p, skin, x=0):
    if p.mouth:
        a.flat('ruby', 0, 31 + x, 30.5, 36 + x, 30.5, 35 + x, 33.5, 32 + x, 33.5); a.l('white', 4, 1, 32 + x, 31, 35 + x, 31)
    else:
        a.l(skin, 0, 1, 32 + x, 31, 35 + x, 31)


def torso(a, mat, w=11, belly=0, bottom=48):
    b = belly
    a.S(mat, 30 - w, 34, 27, 31.5, 34, 31.5, 30 + w, 34, 31 + w + b, 41, 29 + w + b * .8, bottom, 30, bottom + 1.5, 31 - w - b * .8, bottom, 29 - w - b, 41, vol=3)


def skirt(a, p, mat, w=13, hem=57, top=44, open_=0, trim=None, waist=11):
    s = p.sway * 1.2 - p.stride * 1.5
    if open_:
        for k in (-1, 1):
            pts = [30 + k * open_, top, 30 + k * waist, top, 30 + k * w + s, hem - 1, 30 + k * (open_ + 2) + s, hem]
            a.P(mat, *pts, vol=3)
            if trim:
                a.l(trim, 3, 1.6, 30 + k * w + s, hem - 1.6, 30 + k * (open_ + 2) + s, hem - .6)
                a.l(trim, 2, 1.4, 30 + k * open_, top, 30 + k * (open_ + 2) + s, hem - 1)
    else:
        a.P(mat, 30 - waist, top, 30 + waist, top, 30 + w + s, hem - 1, 30 + s, hem + .5, 30 - w + s, hem - 1, vol=3)
        if trim:
            a.l(trim, 3, 2, 30 - w + s + 1, hem - 1.8, 30 + s, hem - .6, 30 + w + s - 1, hem - 1.8)


def belt(a, y=45, w=11, mat='leath', buckle='gold', h=3.4):
    a.R(mat, 30 - w, y - h / 2, 2 * w, h, vol=1)
    a.R(buckle, 30, y - 2.4, 5, 4.8, vol=1)
    a.tone('leath', 0, 32, y - .5, 32, y - .4)


def cape(a, p, mat, w=17, hem=57, lining=None, trim=None, top=33):
    s = p.sway * 1.6
    w0 = 12
    a.S(mat, 30 - w0, top, 30 + w0, top, 30 + w * .9 + s, hem - 8, 30 + w + s * 1.6, hem, 30 + w * .4 + s, hem - 2, 30 - 2 + s, hem + 1,
        30 - w * .55 + s, hem - 2, 30 - w - 2 + s * 1.6, hem + 1, 30 - w + s, hem - 10, vol=3)
    if trim:
        a.l(trim, 3, 1.8, 30 - w - 1 + s * 1.6, hem, 30 - w * .55 + s, hem - 2.6, 30 - 2 + s, hem, 30 + w * .4 + s, hem - 2.6, 30 + w - .5 + s * 1.6, hem - .6)


def pads(a, mat, trim=None, s=1, y=35):
    im = a.img; 'pads' in a.order and a.use('pads')               # наплечник лежит поверх руки, рука выходит из-под него
    for k in (-1, 1):
        with a.at(30 + k * 11.5, y, 0, k * s, s):
            a.S(mat, -4, -3, 1, -5, 6, -3, 8, 2, 5, 4.5, -4, 3)
            if trim:
                a.l(trim, 3, 1.6, -3, 3, 4.5, 3.8, 7.3, 1.6)
    a.img = im


def furcollar(a, mat='fur', w=14, y=34, h=4):
    pts = []
    n = 9
    for i in range(n):
        x = 30 - w + 2 * w * i / (n - 1); pts += [x, y - h + abs(i - 4) * .55 + (i % 2) * .8]
    for i in range(n)[::-1]:
        x = 30 - w + 2 * w * i / (n - 1); pts += [x, y + h - abs(i - 4) * .5 + (i % 2) * 1.6]
    a.S(mat, *pts, vol=2)
    for i in range(5):
        x = 30 - w + 4 + i * (2 * w - 8) / 4
        a.tone(mat, 1, x, y + 1, x + 1, y + 2)


def pouch(a, x, y, s=1, mat='tan', mark=True):
    """мешочек с золотом"""
    with a.at(x, y, 0, s):
        a.S(mat, -2, -4, 2, -4, 5, 1, 4.5, 5, 0, 6.3, -4.5, 5, -5, 1)
        a.S(mat, -3, -7, 0, -6, 3, -7, 2, -4, -2, -4, vol=1)
        a.l('gold', 3, 1.4, -2, -4, 2, -4)
        if mark:
            a.E('gold', 0, 1.5, 2, 2, vol=1)


def fistshape(a, mat, s=1):
    with a.at(0, 0, 0, s):
        a.S(mat, -3.5, -3, 0, -3.8, 3.5, -3, 4, 1, 2.5, 3.5, -2.5, 3.5, -4, 1, vol=2)
        a.tone(mat, 1, 1, 0, 1, 1)


def chain(a, x0, y0, x1, y1, mat='gold'):
    n = max(2, int(math.hypot(x1 - x0, y1 - y0) / 2))
    a.l(K, 0, 2.6, x0, y0, x1, y1)
    for i in range(n + 1):
        t = i / n; a.tone(mat, 3 if i % 2 else 2, x0 + (x1 - x0) * t - .5, y0 + (y1 - y0) * t - .5)


def dice(a, x, y, s=7, face_=5, ang=0, mat='white', dot='ruby'):
    with a.at(x, y, ang):
        h = s / 2
        a.R(mat, -h, -h, s, s, vol=1)
        q = s * .27
        spots = {1: [(0, 0)], 2: [(-q, -q), (q, q)], 3: [(-q, -q), (0, 0), (q, q)], 4: [(-q, -q), (q, q), (-q, q), (q, -q)],
                 5: [(-q, -q), (q, q), (-q, q), (q, -q), (0, 0)], 6: [(-q, -q), (q, q), (-q, q), (q, -q), (-q, 0), (q, 0)]}[face_]
        for u, v in spots:
            r = max(1, s * .17)
            a.flat(dot, 1, u - r / 2, v - r / 2, u + r / 2, v - r / 2, u + r / 2, v + r / 2, u - r / 2, v + r / 2)


def card(a, x, y, ang, red=True, s=1):
    with a.at(x, y, ang, s):
        a.R('white', -3, -9, 6, 9, vol=0)
        c = ('ruby', 2) if red else ('black', 0)
        a.l(*c, 1.6, 0, -6, 0, -4); a.tone(*c, -1, -5, 1, -5) ; a.tone(*c, -3, -9, 2, -1)


def clover(a, x, y, s=1, ang=0, mat='lime', leaves=4):
    with a.at(x, y, ang, s):
        a.l('green', 1, 1.4, 0, 0, 1.5, 5)
        for i in range(leaves):
            u, v = d(45 + 360 / leaves * i)
            a.E(mat, u * 2.8, v * 2.8, 2.3, 2.3, vol=1)
        a.tone(mat, 1, 0, 0, -1, -1)


def horseshoe(a, x, y, ang=0, s=1, mat='steel', w=3.6):
    with a.at(x, y, ang, s):
        pts = [-3.4, 6, -5.6, 1, -5, -4, 0, -7, 5, -4, 5.6, 1, 3.4, 6]
        a.L(mat, w, *pts, vol=1)
        for u, v in ((-5.4, 1), (-4, -4.6), (4, -4.6), (5.4, 1)):
            a.tone(mat, 0, u - .5, v - .5)


def scalepan(a, p, x, y, ang, s=1, L=8, load=None):
    """чаша весов на трёх нитях, ang — куда висит"""
    ux, uy = d(ang)
    with a.at(x, y, ang - 180, s):
        for k in (-4.5, 0, 4.5):
            a.l('dgold', 1 if k else 2, 1, 0, 0, k, L)
        if load == 'gold':
            for q in (-2.5, 2.5, 0):
                a.coin(q, L - 1 - (q == 0) * 1.6, 2)
        a.S('gold', -6, L, 6, L, 4, L + 3.4, 0, L + 4.6, -4, L + 3.4, vol=1)


def tophat(a, x, y, mat, band, h=13, w=9, brim=15, tilt=0, gem=None):
    with a.at(x, y, tilt):
        a.P(mat, -w, 0, -w - .8, -h, w + .8, -h, w, 0, vol=2)
        a.E(mat, 0, -h, w + .8, 1.6, vol=0, lift=1)
        a.R(band, -w, -5, 2 * w, 3.6, ink=False, vol=1)
        a.S(mat, -brim, -1.5, 0, 1, brim, -1.5, brim - 1, 1.5, 0, 3.6, -brim + 1, 1.5, vol=1)
        if gem:
            a.gem(gem, 3, -3.4, 2.4)


def crown(a, x, y, s=1, stone='ruby', mat='gold'):
    with a.at(x, y, 0, s):
        a.P(mat, -12, -10, -6.5, -4, -1, -13, 5, -4, 11, -10, 10.5, 2, 0, 3.8, -11, 2, vol=2)
        for u, v in ((-12, -11), (-1, -14), (11, -11)):
            a.E(mat, u, v, 1.6, 1.6, vol=1)
        a.l('dgold', 1, 1.6, -10.5, .4, 0, 2, 10, .4)
        a.gem(stone, -.5, -3.2, 2.6); a.gem('aqua', -7, -1.6, 1.4); a.gem('aqua', 6, -1.6, 1.4)


def feather(a, x, y, ang, mat, s=1, sway=0):
    with a.at(x, y, ang + sway * 4, s):
        a.S(mat, 0, 1, -2, -4, -7, -9, -13, -12, -19, -11, -22, -7, -19, -5, -12, -4, -5, 0, vol=2)
        a.l(mat, 4, 1.2, -2, -2, -9, -7, -18, -9)
        for i in range(3):
            a.l(mat, 0, 1, -8 - i * 4, -5 + i * -.6, -10 - i * 4, -3.4 - i * .4)


def bill(a, x, y, ang):
    with a.at(x, y, ang):
        a.R('emer', -4, -2.2, 8, 4.4, vol=0); a.flat('lime', 4, -1, -1, 1, -1, 1, 1, -1, 1)


def burst(a, cx, cy, r, mat, n=8, ph=0, w=1.4, t=3, r0=.55):
    for i in range(n):
        x, y = d(360 / n * i + ph)
        a.l(mat, t, w, cx + x * r * r0, cy + y * r * r0, cx + x * r, cy + y * r)


def ring(a, cx, cy, rx, ry, mat, t=3, w=1.4, arc=(0, 360)):
    pts = []
    for q in range(arc[0], arc[1] + 1, 12):
        x, y = d(q); pts += [cx + x * rx, cy + y * ry]
    a.l(mat, t, w, *pts)


# ------------------------------------------------------------------ база
class Unit:
    tier = 0; size = 1.0; kind = 'swing'
    hand = (46, 42); wa = 8; off = (14, 43); aw = 7; reach = 12
    wlen = 22; swidth = 9; smear = 'linen'
    sleeve = 'linen'; cuff = None; glove = 'skin'
    cast = dict(hand=(49, 30), wa=-4, off=(10, 36), lean=-2, bob=-1)
    facing = 'right'

    def legs(self, a, p): legs(a, p, 'brown', 'leath')
    def back(self, a, p): pass
    def offhand(self, a, p): fistshape(a, self.glove)
    def fist(self, a, p): fistshape(a, self.glove)
    def fx(self, a, p): pass
    def aura(self, a, p): pass


# ================================================================== тир 0
class Kupets(Unit):
    id, name, tier, skill = 'kupets', 'Купец', 0, 'Сам себя кормит'
    size = 0.87; sleeve = 'linen'; glove = 'skin'; wlen = 24; swidth = 4; smear = 'linen'
    look = 'Молодой разносчик: холщовая рубаха, короб за спиной, посох-аршин.'

    def back(self, a, p):                                   # плетёный короб
        with a.at(14, 36, -5 + p.sway):
            a.R('wood', -8, -13, 14, 21, vol=2)
            for y in (-8, -3, 2):
                a.l('wood', 1, 1, -7, y, 5, y)
            for x in (-4, 1):
                a.l('wood', 3, 1, x, -11, x, 7)
            a.L('red', 5, -7, -14, 4, -14); a.l('red', 4, 1, -7, -15, 0, -15)

    def legs(self, a, p): legs(a, p, 'grey', 'leath', cuff='linen')

    def body(self, a, p):
        torso(a, 'linen', 10)
        skirt(a, p, 'linen', w=11, hem=52, waist=10)
        a.S('brown', 19, 33, 26, 32, 27, 48, 19, 47.5, vol=2); a.S('brown', 35, 32, 41, 33, 41.5, 47, 35, 48, vol=2)
        a.l('leath', 1, 2.4, 20, 33, 38, 46); a.l('leath', 3, 1, 20, 32, 38, 45)
        belt(a, 46, 10.5); pouch(a, 23, 49, .75)

    def head(self, a, p):
        a.S('hair', 18, 28, 18, 18, 26, 12, 36, 12, 42, 18, 41, 22, 24, 23, 23, 31, vol=2)
        face(a, p, brow='hair')
        a.S('hair', 21, 23, 25, 17, 33, 16, 40, 18, 35, 21, 28, 20, 24, 25, vol=1)
        a.S('brown', 16, 18, 18, 10, 28, 7, 38, 9, 42, 17, 30, 15, vol=2)
        a.S('dfur', 14, 18, 28, 14, 44, 18, 43, 21.5, 29, 18.5, 15, 22, vol=1)

    def weapon(self, a, p):
        a.L('wood', 3.6, 0, 15, 0, -23, vol=1)
        for y in range(-20, 12, 5):
            a.l('leath', 1, 1, -1, y, 1, y)
        a.E('dgold', 0, -24, 2.6, 2.6, vol=1)

    def fx(self, a, p):
        for i in range(3):                                   # 5 золота в день: монеты в кошель
            t = p.t * 1.5 - i * .18
            if 0 < t < 1:
                a.coin(-4 + 27 * t, 20 - 26 * math.sin(math.pi * t) + 27 * t, 3.8, math.cos(t * 9))
        if p.f > 5: a.star(24, 45, s=3)


# ================================================================== торговля
class Torgovets(Unit):
    id, name, tier, skill = 'torgovets', 'Торговец', 1, 'Торг'
    size = 0.91; sleeve = 'blue'; cuff = 'fur'; glove = 'skin'; wlen = 27; swidth = 11; smear = 'gold'; hand = (49, 43); wa = 12
    look = 'Синий кафтан с мехом, боевые весы: в бою чаши бьют как кистень.'

    def legs(self, a, p): legs(a, p, 'navy', 'leath', cuff='dfur')

    def back(self, a, p):
        a.L('red', 6, 11, 30, 26, 27, vol=2); a.L('emer', 6, 9, 35, 22, 33, vol=2); a.l('gold', 3, 1.4, 14, 26, 15, 38)

    def body(self, a, p):
        torso(a, 'blue', 11, 1)
        skirt(a, p, 'blue', w=14, hem=55, open_=2, trim='gold')
        a.P('linen', 28, 32, 35, 32, 34, 44, 29, 44, vol=1)
        for y in (35, 38, 41): a.tone('gold', 3, 26, y, 27, y).tone('gold', 3, 36, y, 37, y)
        belt(a, 45, 12, 'red'); furcollar(a, 'dfur', 11, 33, 2.6)
        pouch(a, 22, 49, .85)

    def head(self, a, p):
        a.S('hair', 18, 29, 18, 18, 41, 18, 41, 23, 24, 23, 24, 32, vol=1)
        face(a, p, brow='hair'); beard(a, 'hair', -2); lip(a, p, 'skin')
        a.S('blue', 17, 17, 20, 7, 30, 3, 39, 7, 42, 16, 30, 14, vol=2)
        a.S('dfur', 13, 19, 16, 13, 29, 12, 42, 13, 45, 18, 43, 21.5, 29, 18.5, 15, 22.5, vol=2)
        a.gem('gold', 31, 9, 2)

    def weapon(self, a, p):
        a.L('wood', 3.6, 0, 13, 0, -20, vol=1); a.l('gold', 3, 1.6, -1, 10, 1, 10)
        h = p.hang - p.wa
        a.L('gold', 3, -8, -23, 8, -23, vol=1); a.gem('ruby', 0, -24, 2.4)
        scalepan(a, p, -8, -22, h, .75, 6, 'gold'); scalepan(a, p, 8, -22, h, .75, 6)

    def fx(self, a, p):
        for i in range(6):
            t = p.t * 1.7 - i * .13
            if 0 < t < 1:
                x = -2 + i * 12
                a.coin(x + (36 - x) * t, 4 + 10 * i % 17 - 6 * math.sin(3.1 * t) + 8 * t, 2.8, math.cos(t * 8 + i))
        if 3 <= p.f <= 7:                                     # +10%
            burst(a, 48, 8, 9 + p.f % 2, 'glow', 8, p.f * 9)


class Schetovod(Unit):
    id, name, tier, skill = 'schetovod', 'Счетовод', 2, 'Уход от налогов'
    size = 0.94; sleeve = 'navy'; cuff = 'white'; glove = 'skin'; kind = 'swing'; wlen = 31; swidth = 13; smear = 'gold'
    hand = (48, 44); wa = 6; off = (13, 42)
    look = 'Считает чужие деньги на счётах ростом с себя и ими же выбивает долги. За ухом перо, под мышкой долговая книга.'

    def legs(self, a, p): legs(a, p, 'black', 'black', wide=5)

    def body(self, a, p):
        torso(a, 'navy', 11.4, 1); skirt(a, p, 'navy', w=13, hem=57, trim='gold')
        a.P('black', 27, 32, 36, 32, 35, 46, 28, 46, vol=2); [a.tone('gold', 4, 31, y, 32, y) for y in (36, 39.5, 43)]
        a.S('white', 23, 32, 31.4, 38, 40, 32, 37, 40, 31.4, 38.6, 26, 40, vol=1)                      # отложной белый воротник
        belt(a, 46.6, 11.6, 'leath', 'gold', 3.4); a.L('leath', 1.6, 22, 47, 21, 51, vol=0); a.R('coal', 18, 50, 6, 6, vol=1); a.R('gold', 18.6, 49, 4.8, 2, vol=0)      # чернильница
        a.l('gold', 3, 1.4, 38, 48, 39, 53); a.E('gold', 39.4, 54.6, 2, 2, vol=0); a.l('gold', 3, 1.4, 41, 48, 42.4, 52)      # ключи от сундуков

    def head(self, a, p):
        a.S('grey', 18, 31, 17, 20, 22, 15, 39, 15, 43, 21, 40.4, 25, 24, 24, 23.6, 33, vol=2)
        face(a, p, brow='grey', smile=0); a.S('grey', 28, 31, 33, 29.6, 38.6, 31, 36, 34.6, 33, 41, 30, 35, vol=2); lip(a, p, 'skin')
        a.S('black', 17.4, 19.4, 18, 11, 25, 6.6, 35, 6.6, 42, 11, 43, 19, 31, 16.4, vol=4); a.L('gold', 2.2, 17.6, 19, 31, 16.2, 43, 18.6, vol=1); a.E('gold', 31, 6.6, 1.8, 1.6, vol=1)      # чёрная шапочка с золотым кантом
        for x in (28, 37.6): ring(a, x, 24.4, 4.4, 4.2, 'gold', 3, 1.5)
        a.l('gold', 3, 1.2, 32, 24, 33.6, 24); a.l('gold', 2, 1.2, 19, 23, 23.8, 24); a.tone('white', 4, 25, 22, 26, 21, 34.6, 22, 35.6, 21)
        with a.at(20, 21, -34 + p.sway): a.S('white', 0, 4, -3.4, -4, -2.4, -13, 2, -18, 3.4, -9, 2, 1, vol=2); a.l('grey', 2, 1, 0, 3, .6, -14)      # перо за ухом

    def offhand(self, a, p):
        op = p.pose == 'skill' and p.f > 1
        with a.at(-1, 0, -8):
            if op:
                a.P('leath', -11, -8, 0, -5, 11, -8, 11, 7, 0, 10, -11, 7); a.P('paper', -10, -9, 0, -6, 0, 8, -10, 5, vol=1); a.P('paper', 10, -9, 0, -6, 0, 8, 10, 5, vol=1)
                for y in (-5, -2, 1): a.l('navy', 2, 1, -8, y, -2, y + 1.4); a.l('navy', 2, 1, 2, y + 1.4, 8, y)
            else:
                a.R('paper', -7, -9, 14, 18, vol=0); a.R('wine', -8, -10, 13, 19, vol=3); a.E('gold', -1.5, -.6, 4.2, 4.2, vol=2); a.l('dgold', 0, 1.3, -1.5, -3, -1.5, 2)      # долговая книга с монетой на обложке
                for u, v in ((-8, -10), (3, -10), (-8, 7), (3, 7)): a.flat('gold', 3, u, v, u + 2, v, u + 2, v + 2, u, v + 2)
        with a.at(3, 5): fistshape(a, self.glove, .85)

    def weapon(self, a, p):                                    # счёты на рукояти: рама, спицы, костяшки
        a.L('wood', 3.4, 0, 9, 0, -10, vol=1); a.L('gold', 4.4, 0, -8.6, 0, -10, vol=1)
        a.R('wood', -10, -33, 20, 23.6, vol=3); a.flat(K, 0, -7.4, -30.4, 7.4, -30.4, 7.4, -12.8, -7.4, -12.8)
        for i, (m, l, r) in enumerate((('ruby', 3, 1), ('gold', 1, 3), ('aqua', 2, 2), ('ruby', 1, 2))):
            y = -28 + i * 4.5; a.l('gold', 2, 1, -7.4, y, 7.4, y)
            for q in range(l): a.E(m, -5.8 + q * 2.9, y, 1.7, 1.9, vol=1, ink=False, lift=0)
            for q in range(r): a.E(m, 5.8 - q * 2.9, y, 1.7, 1.9, vol=1, ink=False, lift=0)
        for u in (-10, 10):
            for v in (-33, -10): a.E('gold', u, v, 2, 2, vol=1)

    def fx(self, a, p):
        for i in range(5):                                      # листы кружат, цифры вычёркиваются
            t = p.t * 1.5 - i * .1
            if 0 < t < 1:
                x, y = d(i * 72 + t * 260)
                with a.at(12 + x * 20 * t + 8, 26 + y * 16 * t - 10 * t, t * 300 + i * 50):
                    a.R('paper', -3, -4, 6, 8, vol=0); a.l('ruby', 2, 1, -2, 2, 2, -2)
        if 4 <= p.f <= 7: ring(a, 30, 54, 26, 6, 'gold', 3, 1.6); a.star(8, 20, 'gold', 3); a.star(54, 14, 'gold', 2)


class Investor(Unit):
    id, name, tier, skill = 'investor', 'Инвестор', 3, 'Вложения'
    size = 0.97; sleeve = 'navy'; cuff = 'gold'; glove = 'white'; wlen = 26; swidth = 8; smear = 'ice'; hand = (47, 42); wa = 6; off = (12, 42)
    look = 'Цилиндр, фрак с золотом, монокль. Трость с сапфиром и росток, на котором зреют монеты.'

    def legs(self, a, p): legs(a, p, 'grey', 'black', wide=5, trim='gold')
    def back(self, a, p): cape(a, p, 'blue', 16, 57, trim='gold')

    def body(self, a, p):
        torso(a, 'navy', 12)
        skirt(a, p, 'navy', w=15, hem=57, open_=4, trim='gold')
        a.P('gold', 26, 33, 36, 33, 36, 46, 31, 48, 26, 46, vol=2)
        for y in (37, 40, 43): a.tone('navy', 1, 31, y)
        a.P('white', 28, 31, 35, 31, 33, 38, 31, 38, vol=1); a.gem('ice', 32, 34, 1.8)
        a.P('navy', 19, 32, 27, 31, 28, 41, 24, 45, vol=2); a.P('navy', 41, 32, 36, 31, 35, 41, 38, 45, vol=2)
        a.l('gold', 3, 1.3, 27, 33, 28, 41, 25, 45); a.l('gold', 3, 1.3, 36, 33, 35, 41, 38, 45)
        chain(a, 28, 42, 36, 44); pads(a, 'navy', 'gold', .85)

    def head(self, a, p):
        a.S('silver', 18, 30, 17, 20, 22, 15, 40, 15, 42, 22, 24, 23, 24, 32, vol=1)
        face(a, p, brow='grey', smile=0)
        a.S('silver', 26, 30, 30, 27, 33.5, 28.5, 37, 27, 42, 29, 38, 31, 33.5, 30.5, 29, 31.5, vol=1); lip(a, p, 'skin')
        ring(a, 37.5, 24.5, 4, 4, 'gold', 4, 1.4); a.l('gold', 2, 1, 41, 27, 42, 35)
        a.tone('ice', 4, 35, 22, 36, 23)
        tophat(a, 30, 17, 'navy', 'gold', 14, 9.5, 16, 3, 'ice')

    def offhand(self, a, p):                                     # росток вложений
        g = 1 + .5 * p.charge
        a.P('dgold', -5, -4, 5, -4, 3.6, 4, -3.6, 4, vol=1); a.R('gold', -6, -6, 12, 3, vol=1)
        with a.at(0, -6, p.sway * 2, g):
            a.L('emer', 1.8, 0, 0, 0, -7, vol=0)
            a.S('emer', 0, -3, -4, -8, -7, -7, -5, -3, vol=1); a.S('emer', 0, -4, 4, -9, 7, -8, 5, -4, vol=1)
            a.coin(0, -9.5, 2.8); 
            if p.charge > .4: a.coin(-6, -11, 2); a.coin(6, -12, 2)
        with a.at(0, 4): fistshape(a, self.glove, .8)

    def weapon(self, a, p):
        a.L('black', 3.4, 0, 17, 0, -18, vol=1); a.l('gold', 3, 1.5, -1, 15, 1, 15); a.R('gold', -2.5, -7, 5, 3, vol=1)
        a.S('gold', -5, -15, -3, -20, 3, -20, 5, -15, 0, -13, vol=1); a.gem('ice', 0, -23, 4.4); a.l('white', 4, 1, -2, -24, 0, -26)

    def fx(self, a, p):
        h = min(1, p.t * 1.6)                                     # растущий график из монет
        for i in range(5):
            n = int((i + 1) * h + .3)
            for j in range(n): a.E('gold', -4 + i * 6, 58 - j * 3, 3, 1.8, vol=1)
        if p.f >= 3: a.l('emer', 4, 2, -6, 50, 4, 44, 12, 40, 24, 24); a.l('emer', 4, 2, 24, 24, 18, 25); a.l('emer', 4, 2, 24, 24, 24, 30)
        if p.f >= 4: burst(a, p.hand[0], p.hand[1] - 23, 10, 'ice', 8, p.f * 12)


class GlavnyInvestor(Unit):
    id, name, tier, skill = 'glavny_investor', 'Главный инвестор', 4, 'Доля в каждом деле'
    size = .98; sleeve = 'white'; cuff = 'gold'; glove = 'gold'; aw = 8; wlen = 30; swidth = 14; smear = 'gold'; hand = (49, 43); wa = 5; off = (12, 42)
    look = 'Белая шинель, горностаевая мантия, венец на цилиндре. Скипетр-весы и вокруг орбита монет.'

    def legs(self, a, p): legs(a, p, 'navy', 'gold', wide=6, trim='ice')

    def back(self, a, p):
        cape(a, p, 'blue', 21, 60, trim='gold')
        for x, y in ((14, 50), (20, 54), (42, 52), (47, 56)): a.tone('gold', 3, x, y, x + 1, y, x, y + 1)

    def body(self, a, p):
        torso(a, 'white', 13)
        skirt(a, p, 'white', w=17, hem=59, open_=4, trim='gold', waist=12)
        a.P('navy', 25, 33, 37, 33, 36, 47, 31, 50, 26, 47, vol=2)
        a.l('gold', 3, 1.4, 31, 38, 31, 49)
        for y in (39, 42): a.l('gold', 2, 1, 27, y, 35, y)
        belt(a, 46, 13, 'gold', 'ice', 3.6); a.gem('ice', 32.5, 46, 2.6)
        furcollar(a, 'white', 17, 35, 4.6)
        for x in (16, 21, 40, 45): a.l(K, 0, 1.3, x, 35, x, 37)
        a.gem('ice', 31, 38, 3.4); chain(a, 23, 36, 28, 38); chain(a, 34, 38, 39, 36)

    def head(self, a, p):
        a.S('white', 16, 32, 16, 19, 22, 14, 40, 14, 43, 22, 24, 23, 24, 34, vol=2)
        face(a, p, brow='grey', smile=0); beard(a, 'white', 2); lip(a, p, 'skin')
        ring(a, 37.5, 24.5, 4, 4, 'gold', 4, 1.4); a.tone('ice', 4, 35, 22, 36, 23)
        tophat(a, 30, 18, 'navy', 'gold', 17, 9.5, 16, 0)
        crown(a, 30.5, 13.5, .92, 'ice')

    def offhand(self, a, p):                                      # держава-монета
        r = 6 + 1.5 * p.charge
        with a.at(0, -8 - 3 * p.charge):
            a.E('gold', 0, 0, r + 1, r + 1); a.E('dgold', 0, 0, r - 1.4, r - 1.4, ink=False, vol=1, lift=1)
            a.l('glow', 4, 1.6, 0, -3, 0, 3); a.l('glow', 4, 1.4, -2, -1.6, 2, -1.6); a.l('glow', 4, 1.4, -2, 1.6, 2, 1.6)
        fistshape(a, self.glove)

    def weapon(self, a, p):
        a.L('gold', 4, 0, 17, 0, -22, vol=1); a.l('navy', 1, 1.4, -1, 6, 1, 6); a.gem('ice', 0, 17, 2)
        h = p.hang - p.wa
        a.S('gold', -10, -24, -5, -21, 0, -23, 5, -21, 10, -24, 9, -19.5, 0, -18, -9, -19.5, vol=1)
        a.S('white', -2, -23, -8, -27, -11, -34, -4, -30, 0, -26, 4, -30, 11, -34, 8, -27, 2, -23, vol=1)
        a.gem('ice', 0, -26, 4)
        scalepan(a, p, -9, -21, h, .8, 6, 'gold'); scalepan(a, p, 9, -21, h, .8, 6, 'gold')

    def fx(self, a, p):
        if p.f >= 2:
            ring(a, 30, 55, 30, 8, 'gold', 3, 2); ring(a, 30, 55, 24, 6, 'ice', 3, 1.2)
        for i in range(8):
            t = (p.t * 1.6 - i * .06)
            if 0 < t < 1.1:
                x, y = d(i * 45 + t * 90); r = 10 + 24 * t
                a.coin(30 + x * r, 32 + y * r * .8, 3, math.cos(t * 10 + i))
        if 3 <= p.f <= 7: burst(a, p.off[0], p.off[1] - 11, 15, 'glow', 12, p.f * 7)


# ================================================================== ставки
class LyubitelStavok(Unit):
    id, name, tier, skill = 'lyubitel_stavok', 'Любитель ставок', 2, 'Ставка'
    size = .96; sleeve = 'white'; cuff = 'gold'; glove = 'skin'; wlen = 22; swidth = 9; smear = 'red'; hand = (46, 42); wa = 14; off = (13, 41)
    look = 'Алый фрак с золотом, карты за лентой цилиндра. Огромная игральная кость на цепи.'

    def legs(self, a, p): legs(a, p, 'coal', 'leath', wide=6, cuff='gold')
    def back(self, a, p):
        s = p.sway * 1.5
        for k in (-1, 1): a.P('wine', 30, 42, 30 + k * 13, 42, 30 + k * 18 + s, 57, 30 + k * 9 + s, 58, vol=3); a.l('gold', 3, 1.6, 30 + k * 17 + s, 56.4, 30 + k * 9 + s, 57.2)

    def body(self, a, p):
        torso(a, 'white', 11)
        a.S('red', 20, 33, 27, 32, 31, 42, 31, 50, 20, 48, vol=2); a.S('red', 41, 33, 36, 32, 32, 42, 33, 50, 41, 48, vol=2)
        for y in (41, 44, 47): a.tone('gold', 3, 33, y, 34, y)
        a.P('black', 27, 32, 32, 34, 27, 36, vol=0); a.P('black', 37, 32, 32, 34, 37, 36, vol=0); a.tone('ruby', 3, 32, 33)
        for k in (-1, 1): a.S('red', 30 + k * 5, 32, 30 + k * 12, 33, 30 + k * 13, 48, 30 + k * 8, 50, 30 + k * 7, 40, vol=2); a.l('gold', 3, 1.4, 30 + k * 5.4, 33, 30 + k * 7.6, 41, 30 + k * 8, 49)
        pads(a, 'red', 'gold', .9)
        belt(a, 48, 10.5, 'black'); chain(a, 23, 44, 29, 45)
        card(a, 22, 43, -14, True, .8)

    def head(self, a, p):
        a.S('hair', 18, 29, 18, 18, 41, 17, 42, 23, 24, 23, 24, 31, vol=1)
        face(a, p, brow='hair', wink=p.pose == 'skill' and p.f > 3); beard(a, 'hair', -2); lip(a, p, 'skin')
        a.S('hair', 27, 29.4, 30, 27.6, 33.6, 28.6, 37, 27.4, 41, 28.4, 37, 30.2, 33.6, 29.8, 30, 30.6, vol=0, ink=False, lift=1)
        a.S('hair', 20, 24, 24, 18, 31, 17, 27, 21, 24, 28, vol=1)
        a.S('black', 12, 19, 19, 16, 30, 15, 43, 16, 48, 19, 40, 20.5, 29, 19, 19, 21.5, vol=1)
        a.P('black', 19, 17, 17.5, 3, 41, 2, 41, 16, 30, 15, vol=2); a.l('red', 2, 3.6, 20, 13.6, 30, 12.2, 40, 13.6); a.l('gold', 3, 1.2, 20, 11.4, 30, 10, 40, 11.4); a.gem('gold', 34, 12.6, 2)
        card(a, 24, 13, 8, False, 1.1); card(a, 20, 14, -20, True, 1.1)

    def offhand(self, a, p):                                       # стакан для костей
        with a.at(0, -2, 10 + (18 * math.sin(p.f * 2.4) if p.pose == 'skill' else 0)):
            a.P('leath', -5, -7, 5, -7, 4, 5, -4, 5, vol=2); a.E('leath', 0, -7, 5, 1.6, vol=0); a.l('gold', 3, 1.4, -4.4, 2, 4.4, 2)
            a.tone('white', 3, -1, -8, 0, -8, 2, -8)
        fistshape(a, self.glove, .9)

    def weapon(self, a, p):
        a.L('wood', 3.6, 0, 6, 0, -9, vol=1); a.R('gold', -2.6, -11, 5.2, 3, vol=1)
        h = p.hang - p.wa; x, y = d(h)
        chain(a, 0, -11, x * 9, -11 + y * 9, 'steel')
        dice(a, x * 15, -11 + y * 15, 12, 5, h)

    def fx(self, a, p):
        f = p.f
        if f >= 2:
            t = min(1, (f - 2) / 4)
            for k, (x1, n) in enumerate(((2, 6), (54, 5))):
                x = 14 + (x1 - 14) * t; y = 40 + 16 * t - 26 * math.sin(math.pi * t)
                dice(a, x, y, 8, n if t == 1 else 1 + (f + k) % 6, 0 if t == 1 else f * 50)
        if f >= 6: burst(a, 2, 56, 9, 'glow', 8, 0); burst(a, 54, 56, 9, 'glow', 8, 20); a.coin(28, 4, 3); a.coin(36, 0, 3); a.coin(20, 1, 3)


class AzartnyIgrok(Unit):
    id, name, tier, skill = 'azartny_igrok', 'Азартный игрок', 3, 'Крупная ставка'
    size = 0.97; sleeve = 'wine'; cuff = 'gold'; glove = 'black'; wlen = 30; swidth = 13; smear = 'ruby'; hand = (47, 42); wa = 10; off = (12, 44)
    look = 'Широкополая шляпа с пером, плащ, щит-рулетка и моргенштерн из двух костей.'

    def legs(self, a, p): legs(a, p, 'black', 'wine', wide=6, cuff='gold')
    def back(self, a, p): cape(a, p, 'black', 18, 58, trim='ruby')

    def body(self, a, p):
        torso(a, 'wine', 12)
        skirt(a, p, 'wine', w=16, hem=57, open_=4, trim='gold')
        a.P('black', 26, 32, 37, 32, 36, 46, 31, 49, 26, 46, vol=2)
        for y in (37, 40, 43): a.gem('gold', 31.5, y, 1)
        a.S('white', 27, 31, 36, 31, 35, 36, 32, 39, 28, 36, vol=1); a.gem('ruby', 32, 34, 2)
        belt(a, 46, 12, 'black', 'gold'); pads(a, 'wine', 'gold', .95)

    def head(self, a, p):
        a.S('coal', 17, 32, 17, 18, 42, 17, 42, 23, 24, 23, 24, 34, vol=2)
        face(a, p, brow='coal', evil=True, smile=1)
        a.S('coal', 28, 29.4, 33.5, 27.6, 39.5, 29, 34, 29.6, vol=0); a.S('coal', 31, 32, 36, 32, 34, 37, vol=1)
        a.S('black', 8, 21, 14, 15, 28, 14, 44, 14, 52, 18, 44, 20.5, 30, 18.5, 18, 21, 11, 24, vol=2)
        a.S('black', 18, 16, 21, 6, 30, 8, 38, 5, 42, 15, 30, 14.5, vol=2)
        a.l('ruby', 2, 3, 19, 14, 30, 12.8, 41, 13.6); a.gem('gold', 35, 13, 2)
        feather(a, 24, 13, 6, 'red', .95, p.sway)

    def offhand(self, a, p):                                        # рулетка
        r = 11.5; spin = (p.f * 40 if p.pose == 'skill' else 0)
        a.E('gold', 0, 0, r + 1, r + 1, vol=2)
        for i in range(12):
            x0, y0 = d(i * 30 + spin); x1, y1 = d(i * 30 + 30 + spin); q = r - 1.6
            a.flat('ruby' if i % 2 else 'black', 2 if i % 2 else 1, 0, 0, x0 * q, y0 * q, x1 * q, y1 * q)
        a.tone('emer', 3, *[v for q in (0, 1) for v in (d(15 + spin)[0] * (7 + q) - .5, d(15 + spin)[1] * (7 + q) - .5)])
        ring(a, 0, 0, r - 4.4, r - 4.4, 'gold', 2, 1); a.E('gold', 0, 0, 3.4, 3.4, vol=1); a.gem('ruby', 0, 0, 1.4)
        x, y = d(-spin * 1.7 - 40); a.E('white', x * 8, y * 8, 1.3, 1.3, vol=0)

    def weapon(self, a, p):
        a.L('black', 4, 0, 8, 0, -13, vol=1); a.l('gold', 3, 1.4, -1, 5, 1, 5); a.R('gold', -3, -15, 6, 3.4, vol=1); a.gem('ruby', 0, 9, 1.8)
        for k, L, n in ((-16, 13, 6), (16, 10, 3)):
            h = p.hang - p.wa + k; x, y = d(h)
            chain(a, 0, -15, x * L, -15 + y * L)
            u, v = x * (L + 5), -15 + y * (L + 5)
            for q in range(0, 360, 90):
                sx, sy = d(q + h); a.L('steel', 2, u, v, u + sx * 7, v + sy * 7, vol=0)
            dice(a, u, v, 9, n, h, 'ruby', 'white')

    def fx(self, a, p):
        for i in range(7):
            t = p.t * 1.5 - i * .05
            if t > .05:
                x, y = d(-90 + i * 30); r = min(1, t) * 30
                card(a, 30 + x * r, 26 + y * r, -90 + i * 30 + 90 * min(1, t), i % 2, 1)
        if p.f >= 5:
            for i in range(6): a.coin(6 + i * 10, (p.f * 9 + i * 23) % 50, 3, math.cos(p.f + i))


# ================================================================== удача
class Vezunchik(Unit):
    id, name, tier, skill = 'vezunchik', 'Везунчик', 1, 'Удача'
    size = 0.91; sleeve = 'green'; cuff = 'lime'; glove = 'skin'; wlen = 21; swidth = 9; smear = 'lime'; hand = (46, 42); wa = 18
    look = 'Рыжий парень в зелёной куртке. Подкова на рукояти и клевер на шапке.'

    def legs(self, a, p): legs(a, p, 'brown', 'leath', cuff='green')

    def body(self, a, p):
        torso(a, 'green', 10.5)
        skirt(a, p, 'green', w=12, hem=52, trim='lime', waist=10)
        a.P('linen', 28, 31, 35, 31, 32, 38, vol=1); a.l('lime', 3, 1.4, 32, 38, 32, 45)
        belt(a, 45.5, 10.5); clover(a, 24, 39, .72)
        a.S('red', 21, 32, 31, 34, 40, 32, 38, 36, 31, 37.5, 23, 36, vol=1)

    def head(self, a, p):
        a.S('ginger', 16, 29, 16, 18, 24, 12, 38, 12, 44, 19, 43, 26, 40, 23, 24, 23, 24, 32, 19, 33, vol=2)
        face(a, p, brow='ginger', wink=p.pose == 'skill' and p.f > 2)
        a.tone('skin', 1, 25, 28, 27, 29, 39, 27, 38, 29)
        a.S('ginger', 20, 24, 23, 16, 31, 15, 41, 17, 39, 21, 35, 18, 31, 22, 28, 19, 24, 27, vol=1)
        a.S('green', 15, 17, 18, 8, 29, 5, 40, 8, 43, 15, 30, 14, vol=2); a.S('lime', 14, 18, 29, 13.6, 45, 16, 44, 19, 29, 17, 15, 21.5, vol=1)
        clover(a, 19, 9, 1.05, -20)

    def weapon(self, a, p):
        a.L('wood', 3.6, 0, 8, 0, -11, vol=1); a.l('leath', 1, 1.2, -1, -6, 1, -4); a.l('leath', 1, 1.2, -1, -9, 1, -7)
        horseshoe(a, 0, -16, 180, 1.05)

    def fx(self, a, p):
        t = p.t
        y = 38 - 44 * math.sin(math.pi * min(1, t * 1.15))
        a.coin(12, y, 3.6, math.cos(t * 26))
        if p.f >= 4:
            for i in range(5): x, z = d(i * 72 + p.f * 12); clover(a, 30 + x * 27, 26 + z * 24, .8, i * 30 + p.f * 10)


class Perekupshchik(Unit):
    id, name, tier, skill = 'perekupshchik', 'Перекупщик', 2, 'Ограниченное предложение'
    size = 0.94; sleeve = 'dgold'; cuff = 'green'; glove = 'leath'; kind = 'thrust'; wlen = 25; smear = 'lime'; hand = (46, 43); wa = 8; off = (13, 38)
    look = 'Плащ нараспашку, под полой ряды зелий. Гора товара за спиной и багор с ценником.'
    cast = dict(hand=(50, 38), wa=14, off=(8, 33), lean=0, bob=-1)

    def legs(self, a, p): legs(a, p, 'grey', 'leath', cuff='dgold')

    def back(self, a, p):                                         # гора товара
        with a.at(13, 34, -7 + p.sway):
            a.S('leath', -11, -6, -6, -17, 5, -18, 9, -8, 8, 10, -9, 10, vol=3)
            a.L('emer', 6, -9, -19, 7, -20, vol=2); a.l('lime', 3, 1.4, -4, -22, -4, -17)
            a.L('steel', 2.4, 4, -16, 9, -29, vol=0); a.P('steel', 7, -26, 12, -30, 13, -25, 9, -23, vol=1)
            a.E('gold', -10, -9, 4, 4, vol=1); a.l('gold', 3, 1.4, -10, 1, 8, 0)
            a.L('purp', 4, -7, -25, -7, -21, vol=1)

    def body(self, a, p):
        torso(a, 'green', 10)
        belt(a, 46, 10, 'leath')
        op = 2.2 * p.charge
        for k in (-1, 1):                                         # полы с зельями
            pts = [30 + k * 5, 32, 30 + k * 12, 33, 30 + k * (15 + op * 2) + p.sway, 55, 30 + k * (6 + op) + p.sway, 57]
            a.P('dgold', *pts, vol=3)
        for i, (x, y, m) in enumerate(((21, 40, 'ruby'), (20, 46, 'aqua'), (40, 40, 'viol'), (41, 46, 'lime'))):
            a.S(m, x - 2, y, x + 2, y, x + 2.4, y + 3.4, x - 2.4, y + 3.4, vol=1); a.tone('white', 4, x - 1, y - 1, x, y - 1)
        a.S('lime', 21, 32, 31, 34, 41, 32, 39, 36, 31, 38, 23, 36, vol=1)

    def head(self, a, p):
        a.S('hair', 17, 31, 17, 18, 42, 17, 42, 23, 24, 23, 24, 33, vol=1)
        face(a, p, 'tan', brow='hair', evil=True)
        a.S('hair', 24, 28, 29, 31, 34, 31.5, 40, 28, 39, 33, 33, 35.5, 26, 33, vol=1); lip(a, p, 'tan')
        ring(a, 37.5, 24.5, 3.8, 3.8, 'steel', 3, 1.4); a.tone('lime', 3, 37, 24, 38, 24, 37, 25, 38, 25)      # окуляр оценщика
        a.S('green', 15, 20, 17, 9, 29, 4, 40, 8, 44, 17, 30, 15.6, vol=2)
        a.S('green', 16, 10, 10, 12, 6, 19, 10, 21, 17, 17, vol=2); a.coin(7, 21, 2.4)
        a.S('dgold', 14, 21, 29, 15, 45, 18, 44, 21.5, 29, 18.8, 16, 24, vol=1)

    def offhand(self, a, p):
        a.E('lime', 0, -7, 5, 5, vol=2); a.R('silver', -1.8, -15, 3.6, 5, vol=1); a.R('wood', -1.6, -17, 3.2, 2.6, vol=1)
        a.l('white', 4, 1.4, -2.5, -9, -2.5, -7); a.tone('lime', 4, 1, -6, 2, -8)
        fistshape(a, self.glove, .95)

    def weapon(self, a, p):
        a.L('wood', 3.6, 0, 17, 0, -17, vol=1)
        a.P('steel', -2.4, -15, 2.4, -15, 1.6, -21, 0, -27, -1.6, -21, vol=1); a.L('steel', 2.6, 1, -16, 7, -18, 8, -13, vol=1)
        h = p.hang - p.wa
        with a.at(-2, -12, h - 180):                                # ценник
            a.l('linen', 3, 1, 0, 0, 0, 4); a.P('paper', -3.6, 6, 0, 3.4, 3.6, 6, 3.6, 14, -3.6, 14, vol=0); a.l('ruby', 2, 1.4, -2, 12, 2, 8); a.tone('ruby', 2, -2, 8, 1, 11)

    def fx(self, a, p):
        its = [('ruby', -4, 8), ('steel', 64, 10), ('aqua', -2, 34), ('viol', 62, 32), ('gold', 30, -8)]
        for i, (m, x, y) in enumerate(its):
            t = min(1, max(0, p.t * 2 - i * .12))
            if t > 0:
                u, v = 30 + (x - 30) * t, 36 + (y - 36) * t
                burst(a, u, v, 8, 'lime', 6, p.f * 10, 1.2)
                if m == 'gold': a.coin(u, v, 4)
                elif m == 'steel': a.S('steel', u - 4, v - 4, u + 4, v - 4, u + 3, v + 3, u, v + 5, u - 3, v + 3); a.l('gold', 3, 1.4, u, v - 3, u, v + 3)
                else: a.E(m, u, v + 1, 3.6, 3.6); a.R('white', u - 1.4, v - 5, 2.8, 3, vol=0)


class Schastlivchik(Unit):
    id, name, tier, skill = 'schastlivchik', 'Счастливчик', 3, 'Большая удача'
    size = 0.97; sleeve = 'emer'; cuff = 'gold'; glove = 'white'; wlen = 26; swidth = 14; smear = 'gold'; hand = (48, 43); wa = 13; off = (12, 44)
    look = 'Изумрудный камзол, шляпа с огромным клевером. Молот из золотой подковы и щит — колесо фортуны.'

    def legs(self, a, p): legs(a, p, 'white', 'emer', cuff='gold')
    def back(self, a, p): cape(a, p, 'green', 17, 58, trim='lime')

    def body(self, a, p):
        torso(a, 'emer', 12)
        skirt(a, p, 'emer', w=16, hem=56, open_=3, trim='gold')
        a.P('gold', 27, 33, 36, 33, 36, 46, 31, 48, 27, 46, vol=2)
        a.S('white', 28, 31, 36, 31, 35, 36, 32, 40, 28, 36, vol=1); clover(a, 32, 34, .6)
        for y in (41, 44): a.tone('emer', 1, 31, y)
        belt(a, 46, 12, 'emer', 'gold'); pads(a, 'gold', 'lime', .95)

    def head(self, a, p):
        a.S('ginger', 15, 32, 16, 18, 42, 16, 43, 26, 24, 23, 24, 34, 19, 35, vol=2)
        face(a, p, brow='ginger'); beard(a, 'ginger', -3); lip(a, p, 'skin')
        a.S('emer', 11, 20, 19, 16, 30, 15, 43, 16, 49, 19, 41, 21, 29, 19, 19, 22, vol=1)
        a.P('emer', 19, 17, 18, 3, 40, 2, 41, 16, 30, 15, vol=2); a.l('gold', 3, 3.4, 20, 14, 30, 12.6, 40, 13.6); a.R('gold', 28, 10, 6, 5.4, vol=1)
        clover(a, 20, 5, 1.6, -15)

    def offhand(self, a, p):
        s = p.f * 36 if p.pose == 'skill' else 0; r = 11
        a.E('gold', 0, 0, r + 1.4, r + 1.4, vol=2); cs = [('emer', 2), ('white', 3), ('lime', 2), ('gold', 1)]
        for i in range(8):
            x0, y0 = d(i * 45 + s); x1, y1 = d(i * 45 + 45 + s); q = r - 1.4
            a.flat(*cs[i % 4], 0, 0, x0 * q, y0 * q, x1 * q, y1 * q)
        for i in range(8):
            x0, y0 = d(i * 45 + s); a.tone('dgold', 0, x0 * r - .5, y0 * r - .5)
        a.E('gold', 0, 0, 3.2, 3.2, vol=1); a.P('ruby', -2, -r - 3, 2, -r - 3, 0, -r + 2, vol=0)

    def weapon(self, a, p):
        a.L('white', 4, 0, 11, 0, -13, vol=1)
        for y in (6, 0, -8): a.l('emer', 2, 1.4, -1.4, y + 1, 1.4, y - 1)
        a.gem('emer', 0, 12, 2); a.R('gold', -4, -14, 8, 4, vol=1); horseshoe(a, 0, -20, 180, 1.45, 'gold', 4.4); a.gem('emer', 0, -14, 2)

    def fx(self, a, p):
        if p.f >= 3:
            burst(a, p.off[0], p.off[1], 22, 'glow', 12, p.f * 11, 1.8)
            for i in range(6): x, y = d(i * 60 + p.f * 14); clover(a, 30 + x * 32, 26 + y * 28, 1, i * 40)
        for i in range(4):
            t = p.t * 1.5 - i * .14
            if 0 < t < 1: a.coin(8 + i * 15, -6 + 62 * t, 3.2, math.cos(t * 9 + i))


class GlavaGildii(Unit):
    id, name, tier, skill = 'glava_gildii', 'Глава гильдии', 4, 'Редкий товар'
    size = .98; sleeve = 'emer'; cuff = 'gold'; glove = 'gold'; aw = 8.5; wlen = 31; swidth = 15; smear = 'lime'; hand = (48, 43); wa = 4; off = (13, 46)
    look = 'Изумрудные латы под медвежьей шубой, знамя гильдии за спиной. Алебарда-ключ и ларец редкостей.'

    def legs(self, a, p): legs(a, p, 'steel', 'emer', wide=7, w=8, cuff='gold', trim='gold')

    def back(self, a, p):
        a.L('wood', 3, 14, 50, 11, 3, vol=1); a.gem('gold', 11, 2, 2.4)
        s = p.sway * 1.5                                              # знамя с весами
        a.P('emer', 11, 5, -1 + s, 8, -2 + s, 26, 1 + s, 22, 4 + s * .6, 28, 7, 23, 12, 26, vol=3); a.l('gold', 3, 1.6, 11, 6.5, 0 + s, 8.8); 
        a.l('gold', 4, 1.4, 0 + s, 14, 8, 13); a.l('gold', 4, 1.4, 3.5, 11, 3.5, 20); a.l('gold', 3, 2, 0 + s, 17, 1.4 + s, 17); a.l('gold', 3, 2, 6, 17, 9, 17)
        cape(a, p, 'dfur', 21, 60)
        for x, y in ((12, 48), (17, 53), (44, 50), (48, 55), (14, 42)): a.l('dfur', 0, 1, x, y, x + 1, y + 2)

    def body(self, a, p):
        torso(a, 'emer', 13, 1)
        for k in (-1, 1): a.P('emer', 30, 45, 30 + k * 13, 45, 30 + k * 15, 55, 30 + k * 4, 57, vol=2); a.l('gold', 3, 1.6, 30 + k * 14.4, 54, 30 + k * 4, 56)
        a.l('gold', 3, 1.5, 21, 38, 31, 43, 41, 38); a.l('gold', 3, 1.5, 31, 43, 31, 48)
        belt(a, 46.5, 13, 'leath', 'gold', 4); a.gem('emer', 32.5, 46.5, 2.4)
        furcollar(a, 'dfur', 18, 35, 5.2); a.gem('gold', 31, 40, 3.6); a.gem('emer', 31, 40, 1.8); chain(a, 22, 38, 28, 40); chain(a, 34, 40, 40, 38)

    def head(self, a, p):
        a.S('hair', 15, 33, 15, 18, 42, 16, 44, 26, 24, 23, 24, 35, 19, 37, vol=2)
        face(a, p, brow='hair', evil=True, smile=0); beard(a, 'hair', 5); lip(a, p, 'skin'); a.R('gold', 30, 41, 4.4, 2.6, vol=1)
        a.S('emer', 10, 15, 14, 5, 26, 0, 40, 3, 47, 11, 44, 17, 30, 14, 15, 20, vol=3)               # берет мастера
        crown(a, 30, 16.4, .98, 'emer')
        feather(a, 20, 12, 8, 'white', .62, p.sway); feather(a, 21, 10, 26, 'lime', .56, p.sway)

    def offhand(self, a, p):                                            # ларец
        op = p.charge
        if op > .3:
            a.P('glow', -9, -7, 9, -7, 15, -24, -15, -24, ink=False, vol=0); a.P('glow', -7, -7, 7, -7, 10, -22, -10, -22, ink=False, vol=0, lift=1)
        a.R('wood', -10, -6, 20, 13, vol=2)
        with a.at(0, -6 - 5 * op, 0, 1, 1 - .5 * op): a.S('wood', -10.5, 0, -9, -6, 0, -8, 9, -6, 10.5, 0, vol=2); a.l('gold', 3, 1.8, -10, -.6, 10, -.6)
        for x in (-7, 6): a.l('gold', 2, 2.2, x, -5, x, 6)
        a.R('gold', -2.5, -5, 5, 6, vol=1); a.tone(K, 0, -1, -2, 0, -2, 0, -1)
        with a.at(6, 7): fistshape(a, self.glove, .9)

    def weapon(self, a, p):                                              # алебарда-ключ
        a.L('gold', 4.4, 0, 17, 0, -22, vol=1); a.R('emer', -2.6, 6, 5.2, 4, vol=1)
        a.R('emer', -2.6, -9, 5.2, 4, vol=1)
        for k in (0, 1): a.R('steel', 2, -13 - k * 8, 8 - k * 1, 5, vol=1)
        a.P('steel', 7, -25, 11, -24, 13, -16, 11, -7, 7, -8, vol=2)
        ring(a, 0, -28, 6, 6, 'dgold', 0, 5.6); ring(a, 0, -28, 5.6, 5.6, 'gold', 2, 3.6); ring(a, 0, -28, 5.6, 5.6, 'gold', 4, 1.2, (270, 400)); a.gem('emer', 0, -28, 2.6); a.P('gold', -2, -34, 2, -34, 0, -39, vol=0)

    def aura(self, a, p):
        for i in range(4):
            t = (p.t + i / 4) % 1; a.star(4 + i * 17, 56 - 50 * t, 'lime', 1 + i % 2)

    def fx(self, a, p):
        if p.f >= 2:
            its = ['ruby', 'steel', 'viol', 'gold', 'aqua']
            for i, m in enumerate(its):
                t = min(1, max(0, p.t * 1.9 - .3 - i * .08)); x, y = d(-80 + i * 40)
                if t:
                    u, v = 14 + (30 + x * 36 - 14) * t, 36 + (16 + y * 22 - 36) * t
                    burst(a, u, v, 8, 'glow', 8, p.f * 9, 1.2)
                    a.gem(m, u, v, 4.4) if m != 'gold' else crown(a, u, v + 3, .4)


# ================================================================== богатство
class Bogach(Unit):
    id, name, tier, skill = 'bogach', 'Богач', 1, 'Тугой кошель'
    size = 0.91; sleeve = 'purp'; cuff = 'gold'; glove = 'skin'; aw = 7.5; wlen = 24; swidth = 12; smear = 'gold'; hand = (47, 42); wa = 12; off = (13, 44)
    look = 'Дородный, в пурпурном кафтане, перстни и цепь. Бьёт тугим кошелём на цепи.'

    def legs(self, a, p): legs(a, p, 'wine', 'leath', wide=7, w=8, cuff='gold')

    def body(self, a, p):
        torso(a, 'purp', 12, 4, 50)
        skirt(a, p, 'purp', w=16, hem=55, trim='gold', top=47, waist=14)
        a.S('linen', 26, 33, 37, 33, 41, 42, 37, 49, 27, 49, 23, 42, vol=3)
        for y in (38, 42): a.tone('gold', 3, 32, y, 33, y)
        belt(a, 47.5, 15, 'leath', 'gold', 3.8)
        pts = [22, 35, 25, 41, 31, 44, 37, 41, 40, 35]; a.l(K, 0, 3.4, *pts); a.l('gold', 3, 1.8, *pts); a.coin(31, 44.5, 3.2)

    def head(self, a, p):
        a.S('blond', 18, 30, 18, 18, 42, 17, 42, 23, 24, 23, 24, 32, vol=1)
        face(a, p, brow='blond', smile=1); a.S('skin', 25, 32, 33, 34, 40, 31, 38, 36, 31, 37.5, 26, 35, vol=1)
        a.S('blond', 26, 29.6, 30, 27, 33.5, 28.6, 37, 27, 42, 28.4, 37, 30, 33.5, 29.8, 30, 30.6, vol=0)
        a.S('purp', 11, 16, 15, 7, 27, 4, 41, 7, 45, 15, 30, 14, 16, 20, vol=2); a.S('gold', 15, 20, 29, 14, 44, 16, 43, 19, 29, 17.4, 16, 23, vol=1)
        feather(a, 24, 10, 24, 'white', .75, p.sway); a.gem('ruby', 27, 14, 2)

    def offhand(self, a, p):
        fistshape(a, self.glove); a.tone('gold', 3, -2, 1, -1, 1).tone('ruby', 3, 1, 1)

    def weapon(self, a, p):
        a.L('leath', 3.6, 0, 6, 0, -8, vol=1); a.R('gold', -2.6, -10, 5.2, 3, vol=1)
        h = p.hang - p.wa; x, y = d(h); chain(a, 0, -10, x * 7, -10 + y * 7)
        with a.at(x * 7, -10 + y * 7, h - 180, 1.35): pouch(a, 0, 7, 1)

    def fx(self, a, p):
        if p.f >= 2:                                                    # золото складывается в броню
            n = min(10, (p.f - 1) * 2)
            for i in range(n):
                x, y = d(-100 + i * 200 / 9); a.coin(30 + x * 25, 40 + y * 26, 3.4)
        if 4 <= p.f <= 7: ring(a, 30, 36, 29, 28, 'glow', 4, 1.2)


class Podkupshchik(Unit):
    id, name, tier, skill = 'podkupshchik', 'Подкупщик', 2, 'Подкуп'
    size = 0.94; sleeve = 'dusk'; cuff = 'purp'; glove = 'black'; kind = 'thrust'; wlen = 19; smear = 'viol'; hand = (46, 44); wa = 24; off = (12, 41)
    look = 'Капюшон и полумаска. В одной руке звонкий кошель, в другой кинжал.'
    cast = dict(hand=(47, 50), wa=70, off=(39, 40), lean=6, bob=1); far = (2,); toss = True

    def legs(self, a, p): legs(a, p, 'coal', 'black', wide=6, cuff='purp')
    def back(self, a, p): cape(a, p, 'dusk', 16, 57, trim='purp')

    def body(self, a, p):
        torso(a, 'dusk', 10.5)
        skirt(a, p, 'dusk', w=13, hem=54, open_=2, trim='purp')
        a.l('leath', 2, 3, 20, 34, 40, 46); a.l('leath', 4, 1, 20, 33, 40, 45)
        for t in (.25, .5, .75): a.L('steel', 2, 20 + 20 * t - 1, 34 + 12 * t - 3, 20 + 20 * t + 1, 34 + 12 * t + 1, vol=0)
        belt(a, 46, 10.5, 'leath', 'silver'); pouch(a, 21, 50, .8, 'purp'); pouch(a, 38, 50, .7, 'purp')
        a.S('purp', 19, 34, 24, 31, 38, 31, 42, 34, 36, 38, 31, 39, 25, 38, vol=2)

    def head(self, a, p):
        a.S('dusk', 13, 33, 13, 20, 19, 11, 28, 7, 38, 9, 44, 18, 45, 30, 40, 36, 22, 36, vol=3)
        a.S('dusk', 18, 12, 10, 10, 5, 14, 9, 17, 16, 18, vol=1)
        a.S(K, 21, 25, 26, 18, 35, 16, 42, 20, 43, 29, 37, 34, 26, 34, vol=0, ink=False)
        face(a, p, 'skin', brow='coal', evil=True)
        if not (p.hurt or p.blink):                                       # полумаска
            pass
        a.S('silver', 22, 20, 31, 21, 41, 19, 42, 25, 37, 28, 32, 25.4, 27, 28, 22, 25.4, vol=1)
        for x in (26, 36): a.flat('viol', 4 if not p.hurt else 0, x, 22.5, x + 3, 23, x + 3, 25, x, 25)
        a.l('purp', 3, 1.6, 15, 29, 17, 20, 23, 13, 34, 11, 41, 16)

    def offhand(self, a, p):
        if not (p.pose == 'skill' and 4 <= p.f <= 8):                        # кошель брошен врагу
            with a.at(0, -4): pouch(a, 0, -2, 1.1, 'purp')
            a.coin(-4, -13, 2); a.coin(4, -12, 2)
        fistshape(a, self.glove)

    def weapon(self, a, p):
        a.L('black', 3.4, 0, 5, 0, -3, vol=0); a.gem('viol', 0, 6, 1.8); a.L('gold', 2.6, -5, -4, 5, -4, vol=1)
        a.S('steel', -2.4, -5, 2.4, -5, 3, -11, 1.4, -17, -2, -21, -1.6, -13, vol=1); a.l('white', 4, 1, -1, -7, 0, -15)

    def fx(self, a, p):
        X = 30 + 62 * self.far[0] / self.size; f = p.f                       # тяжёлый кошель летит врагу под ноги, золото рассыпается, враг уходит
        if f in (4, 5, 6):
            t = (f - 3) / 4; x = 44 + (X - 52) * t
            with a.at(x, 40 - 16 * math.sin(math.pi * t), 0 if getattr(p, 'cast', 0) else f * 40): pouch(a, 0, 0, 1.25, 'purp')
        if f >= 7:
            q = f - 7; q < 2 and burst(a, X, 46, 17 + q * 7, 'glow', 10, f * 14, 2 - q * .6)
            with a.at(X, 55, 12): pouch(a, 0, 0, 1.25, 'purp')
            for i in range(9): k = (i * .618) % 1 - .5; h = (i * .414) % 1; a.coin(X + k * (30 + q * 14), min(60, 40 - 10 * h + q * q * 6 + q * 4) + h * 3, 3, 1 if i % 2 else .55)
            bill(a, X - 15, 40 - q * 4, -20 + q * 14); bill(a, X + 14, 36 - q * 3, 24 - q * 12)


class TaynySovetnik(Unit):
    id, name, tier, skill = 'tayny_sovetnik', 'Тайный советник', 4, 'Измена'
    size = .98; sleeve = 'dusk'; cuff = 'gold'; glove = 'gold'; aw = 8; wlen = 31; swidth = 12; smear = 'viol'; hand = (48, 43); wa = 4; off = (11, 40)
    far = (2,)
    look = 'Золотая маска в глубине капюшона, высокий ворот, посох-змея. Вражеские воины у него на нитях.'
    cast = dict(hand=(50, 33), wa=4, off=(8, 26), lean=0, bob=-2)

    def legs(self, a, p): legs(a, p, 'black', 'black', wide=5, trim='gold')
    def back(self, a, p):
        cape(a, p, 'dusk', 22, 60, trim='gold')
        for k in (-1, 1):                                                   # ворот-крылья
            with a.at(30, 34, 0, k, 1): a.S('purp', 6, 2, 12, 4, 19, -3, 23, -16, 25, -27, 17, -20, 11, -12, vol=2); a.l('gold', 3, 1.8, 14, 3, 20, -5, 24, -24)

    def body(self, a, p):
        torso(a, 'dusk', 12.5)
        skirt(a, p, 'dusk', w=17, hem=60, trim='gold')
        a.P('purp', 26, 34, 36, 34, 38 + p.sway, 58, 24 + p.sway, 58, vol=3); a.l('gold', 3, 1.5, 26, 34, 24 + p.sway, 58); a.l('gold', 3, 1.5, 36, 34, 38 + p.sway, 58)
        S = 31 + p.sway * .5
        a.S('gold', S - 5, 51, S, 48.5, S + 5, 51, S, 53.5, vol=1); a.flat('viol', 1, S - 1, 49.5, S + 1, 49.5, S + 1, 52.5, S - 1, 52.5)     # всевидящее око
        belt(a, 45, 12, 'gold', 'viol', 3); a.gem('viol', 32.5, 45, 2.4)
        pads(a, 'purp', 'gold', 1.15); a.gem('viol', 31, 38, 3); chain(a, 21, 35, 28, 38); chain(a, 34, 38, 41, 35)

    def head(self, a, p):
        a.S('dusk', 12, 35, 12, 19, 19, 8, 29, 2, 39, 6, 46, 18, 47, 32, 40, 38, 21, 38, vol=3)
        a.l('gold', 3, 1.8, 17, 33, 18, 21, 23, 13, 33, 9, 42, 15, 44, 27)
        a.S(K, 20, 27, 24, 17, 33, 13, 42, 19, 43, 29, 37, 36, 26, 36, vol=0, ink=False)
        a.S('gold', 23, 20, 32, 18, 41, 20, 42, 27, 38, 33, 33, 36, 27, 33, 23, 27, vol=2)
        for x in (26, 35):
            a.flat(K, 0, x - 1, 23, x + 4, 22.4, x + 4, 26, x, 26)
            a.flat('viol', 3 if not p.hurt else 1, x, 23.6, x + 3, 23.4, x + 3, 25.4, x, 25.4); a.tone('white', 4, x + 1, 24)
        a.l('dgold', 0, 1, 33, 24, 33, 29); a.l('dgold', 0, 1.2, 30, 32, 36, 32); a.l('viol', 2, 1.4, 27, 28, 27, 31); a.l('viol', 2, 1.4, 38, 28, 38, 30)
        a.gem('viol', 31.5, 14.5, 3)
        for k in (-1, 1): a.P('gold', 31 + k * 4, 13, 31 + k * 9, 14, 31 + k * 11, 5, vol=1)
        a.P('gold', 29, 10, 34, 10, 31.5, 1, vol=1)

    def offhand(self, a, p):                                                # марионетка на нитях
        a.L('gold', 2.4, -7, -3, 7, -3, vol=1); sw = p.sway * 1.5
        y = 12
        for x in (-6, 0, 6): a.l('viol', 4, 1.2, x, -3, x * .8 + sw, y - 4)
        with a.at(sw, y - 1.5, 0, .95):
            a.E('steel', 0, 0, 4, 3.8, vol=1); a.tone('viol', 4, 0, 0, 2, 0); a.R('red', -3, 3, 6, 6, vol=1)
            a.L('steel', 1.8, 4, 4, 7, 1 - 2 * p.charge, vol=0); a.L('steel', 1.8, -4, 4, -6, 7, vol=0); a.L('coal', 2, -1.6, 9, -2.4, 13, vol=0); a.L('coal', 2, 1.6, 9, 2.4, 13, vol=0)
        fistshape(a, self.glove, .9)

    def weapon(self, a, p):
        a.L('black', 3.8, 0, 17, 0, -18, vol=1)
        pts = []
        for i in range(16):
            t = i / 15; pts += [3 * math.sin(t * 12), 12 - 30 * t]
        a.L('gold', 2.4, *pts, vol=1)
        a.L('gold', 3.6, 0, -18, -5, -22, -4, -28, 2, -30, 7, -27, vol=1); a.P('gold', 5, -30, 12, -27, 11, -24, 5, -24, vol=1); a.tone('viol', 4, 8, -28); a.l('ruby', 2, 1, 12, -25, 15, -24)
        a.gem('viol', 1.4, -23.6, 3)

    def aura(self, a, p):
        for i in range(7):
            t = (p.t + i / 7) % 1; x = 2 + (i * 29) % 58
            a.E('viol' if i % 3 == 0 else 'purp', x + 3 * math.sin(t * 6 + i), 60 - 34 * t, 2.2 * (1 - t) + .5, 2.2 * (1 - t) + .5, ink=False, vol=0)

    def fx(self, a, p):
        """у себя: всевидящее око. Над врагом: призрачная рука кукольника с вагой, нити к голове, рукам и ногам, враг дёргается как кукла"""
        part = getattr(p, 'cast', 0)                                         # 1 — только у себя, 2 — только у цели
        if part != 2:
            if p.f >= 2: ring(a, 30, 57, 29, 6, 'viol', 3, 2)
            if 3 <= p.f <= 7: a.S('viol', 12, 2, 30, -9, 48, 2, 30, 9, vol=1); a.E(K, 30, 0, 5, 6, vol=0); a.E('viol', 30, 0, 2, 4.4, vol=0, ink=False, lift=2)
        if part == 1 or p.f < 1: return
        X = 30 + 62 * self.far[0] / self.size; f = p.f; q = min(1, f / 3); y = -26 + 8 * q; w = (0, 0, 0, 0, -13, 12, -10, 9, -4, 0)[f]; r = math.radians(w)      # вага опускается, потом качается
        ring(a, X, 60, 25 * q, 6 * q, 'viol', 3, 2.2); ring(a, X, 60, 18 * q, 4 * q, 'viol', 4, 1.2)
        if f >= 3:                                                           # нити: толстые и светлые, видно, кого держат
            for x, ey, bar in ((-23, 21, -21), (23, 21, 21), (0, 5, 0), (-8, 52, -11), (8, 52, 11)):
                bx, by = X + bar * math.cos(r), y + 8 + bar * math.sin(r); lift = -3 * math.sin(f * 1.9 + x)
                a.l('purp', 0, 2.8, bx, by, X + x, ey + lift); a.l('viol', 4, 1.4, bx, by, X + x, ey + lift); a.E('viol', X + x, ey + lift, 2.4, 2.4, vol=1)
        with a.at(X, y + 6, w):                                              # вага-крестовина
            a.L('gold', 4.4, -23, 1, 23, 1, vol=2); a.L('gold', 4, -12, 5, 12, -3, vol=1); [a.E('ruby', k * 23, 1, 2.4, 2.4, vol=1) for k in (-1, 1)]
        with a.at(X, y - 1, w * .4, 1.25):                                   # перчатка кукольника держит вагу сверху
            a.S('purp', -9, -17, 9, -17, 12, -11, -12, -11, vol=2); a.L('gold', 2.4, -11, -11, 11, -11, vol=1)
            a.S('viol', -10, -9, 10, -9, 12, 0, 8, 5, -8, 5, -12, 0, vol=3)
            for k in (-8, -2.8, 2.8, 8): a.L('viol', 4.6, k, 1, k * 1.08, 8, vol=2)
            a.E('gold', 0, -4, 3, 2.6, vol=1); a.E(K, 0, -4, 1, 1.8, vol=0, ink=False)
        if f >= 4:                                                           # знак ока на лбу: враг теперь ваш
            a.S('viol', X - 7, 11, X, 7, X + 7, 11, X, 15, vol=0); a.E(K, X, 11, 1.6, 2.2, vol=0, ink=False)


def goldblow(a, p, u, n, r=1, wave=False):
    """золотой удар: монеты фонтаном летят из места удара и остаются кучкой у ног врага. n — сколько монет"""
    f = p.f - 5; X = 30 + 62 / u.size
    if f < 0 or getattr(p, 'cast', 0) == 1: return
    if f < 3: burst(a, X - 6, 34, (15, 21, 25)[f] * r, 'glow', 12, f * 14, (2.6, 2, 1.2)[f]); f == 0 and a.E('glow', X - 6, 34, 9 * r, 9 * r, vol=1, ink=False, lift=2)
    if wave and f < 4: ring(a, X - 4, 60, 12 + 7 * f, 3 + 1.8 * f, 'gold', 4, 2.4 - .4 * f)
    rnd = lambda i, k: math.sin(i * 12.9898 + k * 78.233) * 43758.5453 % 1
    for i in sorted(range(n), key=lambda i: rnd(i, 3)):                    # полёт по дуге во все стороны, потом кучка на земле
        vx = (rnd(i, 1) - .5) * 24; vy = -9 - rnd(i, 2) * 10; t = f + .6; ground = 53 + rnd(i, 3) * 13 - abs(vx) * .2; g = 5.4
        b = (-vy + math.sqrt(vy * vy + 4 * g * (ground - 32))) / 2 / g; q = min(t, b); a.coin(X - 2 + vx * q * .55, 32 + vy * q + g * q * q, 3.2, math.cos(t * 2.6 + i * 1.7) if t < b else (1, .6, .85)[i % 3])


class Tolstosum(Unit):
    id, name, tier, skill = 'tolstosum', 'Толстосум', 2, 'Золотая рука'; sk = 'blow'; far = (1,); land = 5
    size = 0.94; sleeve = 'dgold'; sleeve_r = 'gold'; cuff = 'gold'; glove = 'skin'; kind = 'punch'; heavy = 1; aw = 8; wlen = 5; smear = 'gold'; hand = (47, 44); wa = 0; off = (12, 45)
    look = 'Пузо, сигара, шуба с мехом. Правая рука до плеча из чистого золота.'
    cast = dict(hand=(48, 26), wa=0, off=(12, 40), lean=-3, bob=0)

    def legs(self, a, p): legs(a, p, 'brown', 'black', wide=7, w=9, cuff='gold')
    def back(self, a, p): cape(a, p, 'leath', 19, 57, trim='gold')

    def body(self, a, p):
        torso(a, 'white', 12.5, 6, 51)
        a.S('dgold', 17, 33, 25, 32, 27, 42, 28, 51, 17, 50, 12, 42, vol=3); a.S('dgold', 43, 33, 38, 32, 37, 42, 36, 51, 43, 50, 48, 42, vol=3)
        for y in (38, 42, 46): a.tone('brown', 1, 31, y, 32, y)
        a.P('ruby', 28, 32, 32, 34, 28, 36.5, vol=0); a.P('ruby', 37, 32, 33, 34, 37, 36.5, vol=0)
        belt(a, 50, 15, 'leath', 'gold', 4.4); chain(a, 18, 44, 26, 46); chain(a, 38, 46, 46, 43)
        furcollar(a, 'fur', 16, 34.4, 4)
        with a.at(42.5, 34, 0, 1.3): a.S('gold', -5, -3, 1, -6, 6, -4, 8, 2, 5, 5, -4, 3, vol=2); a.l('dgold', 0, 1, -3, 2, 4, 3); a.gem('ruby', 1.4, -1, 1.8)

    def head(self, a, p):
        a.S('coal', 19, 28, 18, 19, 25, 14, 37, 14, 42, 19, 40, 22, 24, 23, 23, 30, vol=1)
        face(a, p, brow='coal', evil=True, smile=0); a.S('skin', 23, 31, 33, 33.5, 42, 30, 40, 36, 32, 38.4, 25, 36, vol=2)
        a.S('coal', 28, 30, 33, 27.8, 39.5, 29.4, 34, 30.4, vol=0)
        a.L('leath', 2.8, 37, 31.5, 43, 32.5, vol=0); a.tone('glow', 1, 44, 32, 45, 32)
        a.l('grey', 4, 1, 45, 30, 44 + p.sway, 27, 46, 24)
        a.S('leath', 11, 19, 29, 14.5, 48, 17, 47, 20, 29, 18.4, 13, 22, vol=1); a.S('leath', 17, 17, 18, 6, 30, 3, 41, 6, 43, 16, 30, 14.6, vol=2); a.l('gold', 3, 3.2, 18, 15, 30, 12.6, 42, 14); a.gem('ruby', 33, 12.6, 2.2)

    def fist(self, a, p):                                                    # золотая рука
        s = 1 + .22 * p.charge
        if p.charge > .5: burst(a, 0, 0, 14, 'glow', 10, p.f * 13, 1.5)
        with a.at(0, 0, 0, s):
            a.S('gold', -6, -5, 0, -6.6, 6, -5, 7, 1, 5, 6, -4, 6.4, -7, 2, vol=2)
            for x in (-3, 0, 3): a.l('dgold', 1, 1, x, 2, x, 5)
            a.tone('white', 4, -4, -4, -3, -4, -4, -3)
            a.gem('ruby', 0, -2, 1.7)

    def weapon(self, a, p): a.R('gold', -5, 5, 10, 6, vol=1); a.l('dgold', 1, 1, -5, 8, 5, 8)

    def fx(self, a, p):
        if p.f < 5 and getattr(p, 'cast', 0) != 2:                           # кулак наливается золотом
            for i in range(5):
                t = p.t * 2.6 - i * .1
                if 0 < t < 1: x, y = d(i * 72 + 20); q = 24 * (1 - t); a.coin(p.hand[0] + x * q, p.hand[1] + y * q, 2.6, math.cos(t * 9 + i))
            if p.f >= 2: burst(a, p.hand[0], p.hand[1], 9 + p.f * 2, 'glow', 8, p.f * 12, 1.6)
        goldblow(a, p, self, 9, .85)


class DenezhnyMeshok(Unit):
    id, name, tier, skill = 'denezhny_meshok', 'Денежный мешок', 3, 'Золотой удар'; sk = 'blow'; far = (1,); land = 5
    size = 0.97; sleeve = 'wine'; cuff = 'gold'; glove = 'skin'; aw = 8; wlen = 27; swidth = 17; smear = 'gold'; hand = (48, 36); wa = 176; off = (13, 45)
    look = 'Ростовщик в бархатном кафтане. Казну никому не доверяет и носит с собой в мешке: держит за горловину, а кто просит в долг, получает этим мешком.'
    cast = dict(hand=(44, 25), wa=-8, off=(24, 30), lean=-4, bob=1)

    def legs(self, a, p): legs(a, p, 'black', 'leath', wide=6.4, w=8, cuff='gold')

    def body(self, a, p):
        torso(a, 'wine', 12.4, 5, 50); skirt(a, p, 'wine', w=14.6, hem=56, trim='gold')
        a.S('black', 26, 33, 36.6, 33, 38, 42, 36, 51, 27, 51, 25, 42, vol=3); a.l('gold', 3, 1.6, 26, 33, 25, 42, 27, 51); a.l('gold', 3, 1.6, 36.6, 33, 38, 42, 36, 51); [a.E('gold', 31.4, y, 1.4, 1.4, vol=0, ink=False, lift=1) for y in (38, 42, 46)]
        belt(a, 49.6, 15, 'leath', 'gold', 4.4); a.E('gold', 31.6, 49.8, 3.8, 3.8, vol=2); a.l('dgold', 0, 1.3, 31.6, 48, 31.6, 51.6)
        furcollar(a, 'dfur', 15.4, 34.4, 4.4); a.L('gold', 2, 22, 36, 26, 42, 31.4, 44, 37, 42, 41, 36, vol=1); a.gem('ruby', 31.4, 44.4, 2.4)

    def head(self, a, p):
        a.S('coal', 18, 30, 17, 20, 23, 14, 38, 14, 43, 20, 41, 25, 24, 24, 23, 32, vol=2)
        face(a, p, brow='coal', evil=True, smile=0); a.S('skin', 23, 31, 33, 34, 42, 30, 40, 36.4, 32, 39, 25, 36.6, vol=2)                                    # второй подбородок
        a.S('coal', 27, 30.4, 33, 28, 39.6, 29.6, 42, 27.4, 40, 31.4, 33.6, 30.8, 28, 32.4, 25, 29.4, vol=1); lip(a, p, 'skin')
        a.S('dfur', 15.6, 20.4, 16, 14.6, 24, 12, 38, 12, 45, 14.6, 45, 20.4, 31, 17.6, vol=3); a.S('wine', 18, 14, 19, 6, 26, 1.6, 36, 2, 42, 7, 42.6, 14, 31, 11.6, vol=4); a.E('gold', 31, 10.4, 4.2, 4.2, vol=2); a.l('dgold', 0, 1.3, 31, 8.4, 31, 12.4)      # меховая шапка с монетой

    def fist(self, a, p): fistshape(a, 'skin', 1.08)
    def offhand(self, a, p): fistshape(a, 'skin', 1.08); a.gem('ruby', 0, -2.6, 1.6)

    def weapon(self, a, p):
        """мешок держат за горловину: в стойке он висит до земли, в ударе летит по дуге"""
        g = p.charge; h = p.sway * 2 if p.pose in ('idle', 'walk') else 0
        with a.at(0, 0, h, .84 + .08 * g):
            a.S('linen', -2.5, -2, 2.5, -2, 4, -7, 10.5, -11, 14.5, -18, 13.5, -26, 7, -30.5, -1, -31.5, -8, -30, -13.5, -26, -14.5, -18, -10.5, -11, -4, -7, vol=4); a.l('linen', 1, 1.2, -9, -27, -11, -21); a.l('linen', 1, 1.2, 8, -14, 11, -19)
            a.L('gold', 3, -4, -6, 4, -6, vol=1); a.S('linen', -5.6, 7, -2, 0, 2, 0, 5.6, 7, 0, 5.4, vol=1)
            a.l('linen', 1, 1.2, -4, -10, -8, -14); a.l('linen', 1, 1.2, 4, -10, 7, -13)
            a.E('gold', -1, -20, 6.4, 6.4, vol=2); a.E('dgold', -1, -20, 4.4, 4.4, ink=False, vol=0, lift=1); a.l('glow', 3, 1.8, -1, -23, -1, -17)
            if g > .5: burst(a, 0, -16, 21, 'glow', 12, p.f * 11, 1.8)

    def fx(self, a, p):
        if p.f < 5 and getattr(p, 'cast', 0) != 2:                           # золото из казны само летит в мешок
            q = p.wa; ux, uy = d(q); tx, ty = p.hand[0] + ux * 20, p.hand[1] + uy * 20
            for i in range(9):
                t = p.t * 3 - i * .09
                if 0 < t < 1: x = -8 + i * 9; a.coin(x + (tx - x) * t, 58 + (ty - 58) * t * t, 3, math.cos(t * 9 + i))
            if p.f >= 2: burst(a, tx, ty, 17 + p.f, 'glow', 10, p.f * 12, 1.6)
        goldblow(a, p, self, 34, 1.15)


class ZolotoyBaron(Unit):
    id, name, tier, skill = 'zolotoy_baron', 'Золотой барон', 4, 'Золотой скипетр'; sk = 'blow'; far = (1,); land = 5
    size = 1.0; sleeve = 'wine'; cuff = 'gold'; glove = 'gold'; aw = 9.4; wlen = 27; swidth = 18; smear = 'gold'; hand = (49, 44); wa = 8; off = (10, 44)
    look = 'Купил корону, которой ему никто не давал. В одной руке держава, в другой литой скипетр: им он и правит, и бьёт.'
    cast = dict(hand=(50, 28), wa=-6, off=(10, 38), lean=0, bob=1)

    def legs(self, a, p): legs(a, p, 'dgold', 'gold', wide=8, w=10, cuff='red', trim='ruby')

    def back(self, a, p):
        cape(a, p, 'red', 23, 60, trim='gold'); 

    def body(self, a, p):
        torso(a, 'gold', 15, 2, 49)
        a.S('dgold', 22, 38, 31, 42, 41, 38, 40, 48, 31, 50, 23, 48, vol=2)
        for y in (42.5, 45.5): a.l('gold', 3, 1.5, 24, y, 31, y + 2, 39, y)
        for k in (-1, 1): a.P('gold', 30 + k * 2, 49, 30 + k * 14, 48, 30 + k * 16, 56, 30 + k * 5, 58, vol=2); a.l('ruby', 2, 1.4, 30 + k * 15, 55, 30 + k * 5, 56.6)
        a.P('red', 27, 50, 36, 50, 37 + p.sway, 59, 31.5 + p.sway, 57, 26 + p.sway, 59, vol=2)
        belt(a, 49, 14.5, 'red', 'gold', 4); a.gem('ruby', 32.5, 49, 2.8)
        furcollar(a, 'white', 15, 34.4, 3.8)
        for x in (18, 23, 39, 44): a.l(K, 0, 1.3, x, 34, x, 36)
        for k in (-1, 1):
            with a.at(30 + k * 15, 34, 0, k * 1.35, 1.35): a.S('gold', -5, -3, 1, -6, 6, -4, 8, 2, 5, 5, -4, 3, vol=2); a.l('dgold', 0, 1, -3, 2, 4, 3); a.P('gold', 2, -5, 6, -11, 6, -3, vol=1); a.gem('ruby', 1.4, -1, 1.7)
        a.gem('ruby', 31, 40, 3)

    def head(self, a, p):
        a.S('blond', 16, 33, 16, 18, 42, 16, 43, 25, 24, 23, 24, 35, 20, 37, vol=2)
        face(a, p, 'skin', brow='dgold', evil=True, glow='ruby', smile=0); beard(a, 'gold', 4); lip(a, p, 'skin')
        a.R('ruby', 30, 41, 4, 2.4, vol=0)
        a.S('red', 18, 15, 22, 6, 31, 2.6, 39, 6, 43, 14, 30, 13, vol=2)
        crown(a, 30.4, 17, 1.18, 'ruby')

    def fist(self, a, p): fistshape(a, 'gold', 1.2)
    def offhand(self, a, p):
        """держава: золотой шар с поясом и крестом лежит на ладони"""
        a.E('gold', 0, -7, 7, 7, vol=4); a.L('ruby', 2, -6.8, -7, 0, -5.4, 6.8, -7, vol=1); a.L('dgold', 2, 0, -14, 0, -20, vol=1); a.L('dgold', 2, -2.8, -17.6, 2.8, -17.6, vol=1); a.tone('white', 4, -3, -10); fistshape(a, 'gold', 1.15)

    def weapon(self, a, p):
        """скипетр: витая рукоять, четыре золотых лапы держат рубин с голову, сверху маленькая корона"""
        a.L('gold', 3.4, 0, 12, 0, -16, vol=2); [a.l('dgold', 0, 1.2, -1.7, y + 1.2, 1.7, y - 1.2) for y in (9, 5, -5, -9, -12)]; a.E('gold', 0, 12.6, 2.6, 2.6, vol=2)
        a.S('gold', -3.6, -15, 3.6, -15, 5, -17.4, 0, -19, -5, -17.4, vol=2)
        a.P('ruby', 0, -17, 4.6, -20.6, 4, -25.4, 0, -28.6, -4, -25.4, -4.6, -20.6, vol=3); a.l('white', 4, 1.3, -2.4, -24, -1, -25.6)
        for k in (-1, 1): a.S('gold', k * 2, -17, k * 6.6, -19.4, k * 7.2, -24.6, k * 4.6, -28, k * 5.2, -23.6, k * 4, -20, vol=1)
        a.P('gold', -3.2, -28, -3.8, -32.4, -1.4, -30.6, 0, -34, 1.4, -30.6, 3.8, -32.4, 3.2, -28, vol=1)

    def fx(self, a, p):
        if p.f < 5 and getattr(p, 'cast', 0) != 2:
            v, w = d(p.wa); x, y = p.hand[0] + v * 22, p.hand[1] + w * 22      # только монеты стекаются к рубину: два вида эффектов на бойца, не больше
            for i in range(8): t = (p.t * 2.2 + i * .125) % 1; u, v = d(i * 45); a.coin(x + u * 26 * (1 - t), y + v * 26 * (1 - t), 2.8, math.cos(t * 9 + i))
        goldblow(a, p, self, 26, .95)


ALL = [Kupets, Torgovets, Schetovod, Investor, GlavnyInvestor, LyubitelStavok, AzartnyIgrok, Vezunchik, Perekupshchik, Schastlivchik, GlavaGildii,
       Bogach, Podkupshchik, TaynySovetnik, Tolstosum, DenezhnyMeshok, ZolotoyBaron]
PARENT = dict(torgovets='kupets', schetovod='torgovets', investor='schetovod', glavny_investor='investor', lyubitel_stavok='torgovets', azartny_igrok='lyubitel_stavok',
              vezunchik='kupets', perekupshchik='vezunchik', schastlivchik='perekupshchik', glava_gildii='schastlivchik',
              bogach='kupets', podkupshchik='bogach', tayny_sovetnik='podkupshchik', tolstosum='bogach', denezhny_meshok='tolstosum', zolotoy_baron='denezhny_meshok')
TITLE = 'Ветка Купца'; START = 'zolotoy_baron'
LINES = [['Торговля', 'kupets torgovets schetovod investor glavny_investor'], ['Ставки', 'kupets torgovets lyubitel_stavok azartny_igrok'], ['Удача', 'kupets vezunchik perekupshchik schastlivchik glava_gildii'], ['Подкуп', 'kupets bogach podkupshchik - tayny_sovetnik'], ['Золото', 'kupets bogach tolstosum denezhny_meshok zolotoy_baron']]
