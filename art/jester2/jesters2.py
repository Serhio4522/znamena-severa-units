"""Шут Сергея: 29 бойцов на общем движке (engine.py). Облик взят из его первой версии (история гита, коммит 5abb007), нарисован по общему стандарту.
Лежит рядом с art/jester и ему не мешает: id начинаются с s_shut_, правила, тексты и звуки общие, отличия дописаны рядом."""
import math, sys
from functools import lru_cache
from pathlib import Path
import numpy as np
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'skeleton'), str(_A / 'spirit')]
import engine, bows
from engine import Fighter
from kit import d, ramp, M, INK, N, OX, OY, XX, YY, smooth
from units import face as _face, belt, burst, ring, feather, furcollar, cape, tophat, pouch, chain, torso, skirt, crown
from units import legs as ulegs
from skeletons import blade, flames
K = INK


def look(p): return (-1.4, -3, -3, -1.4)[p.f] if p.pose == 'turn' else 0      # в середине разворота лицо смотрит прямо на нас, поэтому отражение не прыгает


def face(a, p, *q, **kw):
    with a.at(look(p), 0): _face(a, p, *q, **kw)


M.update(sun=ramp('7a3a1c', 'c07a20', 'f2aa43', 'ffda6d', 'fff6b8'), ltan=ramp('6e4a38', 'a8764c', 'deb884', 'fae0b8', 'fffbe6'), rose=ramp('5a1c34', 'a8324c', 'ee6a6c', 'ffa89a', 'ffe0d4'), plum=ramp('1c1030', '38205a', '5e3a92', '8a62c4', 'c4a4f0'), suit=ramp('0e0e1c', '20203a', '3a3a56', '5c5c80', '9494bc'))


# ------------------------------------------------------------------ ткань из двух цветов
def local(a):
    """координаты бойца для каждой точки кадра: узор едет вместе с телом"""
    p, q, r, h, e, f = a.mat; D = p * h - q * r; x, y = XX + .5 - e, YY + .5 - f; return (h * x - r * y) / D, (p * y - q * x) / D


def dye(a, src, dst, test, mask=None):
    """перекрасить ткань src в dst там, где test(x, y); светотень остаётся"""
    m = np.broadcast_to(test(*local(a)), (N, N)); m = m if mask is None else m & mask; im = a.img; hits = [m & (im[..., 3] > 0) & (im[..., :3] == np.array(M[src][i], np.uint8)).all(-1) for i in range(5)]
    for i, h in enumerate(hits): im[h, :3] = M[dst][i]


def motley(a, src, dst, test, *xy, vol=3, sm=True):
    pts = list(zip(xy[::2], xy[1::2])); m = a._poly(smooth(pts) if sm else pts); a.put(src, m, vol=vol); dye(a, src, dst, test, m)


half = lambda x0=31: lambda x, y: x > x0
rhomb = lambda n=4.6, ox=31, oy=33: lambda x, y: (np.floor((x - ox + (y - oy)) / n) + np.floor((x - ox - (y - oy)) / n)) % 2 == 0
check = lambda n=4, ox=31, oy=33: lambda x, y: (np.floor((x - ox) / n) + np.floor((y - oy) / n)) % 2 == 0
stripe = lambda n=3, oy=33: lambda x, y: np.floor((y - oy) / n) % 2 == 0
vstripe = lambda n=3, ox=31: lambda x, y: np.floor((x - ox) / n) % 2 == 0


# ------------------------------------------------------------------ детали костюма
def bell(a, x, y, r=2.4): a.E('gold', x, y, r, r, vol=1); a.tone('gold', 0, x - .4, y + r * .4); a.tone('gold', 4, x - r * .5, y - r * .5)


def jlegs(a, p, ml, mr, bl, br, wide=6, w=7, curl=True, cuff=None, only=(-1, 1)):
    """штанины разного цвета, носы башмаков загнуты, на них бубенцы"""
    for k in only:
        mat, boot = (ml, bl) if k < 0 else (mr, br); s = p.stride * k; x = 30 + k * wide + s * 9; y = 58 - max(0, p.lift * k) * 5 * (p.pose == 'walk')
        a.L(mat, w, 30 + k * (wide - 1), 46 + p.bob, 30 + k * wide + s * 3, 52, x, y - 2)
        with a.at(x, y, -s * 14):
            if curl: a.S(boot, 5, -1, 9, -2, 10, -5, 8, -6, 7.4, -4, 5, -3, vol=0)
            a.S(boot, -4, -5, 3, -5, 4, -2, 8, -1, 8.5, 2, -4, 2); a.l(boot, 0, 1, -3, 1.5, 8, 1.5)
            if cuff: a.R(cuff, -4.5, -7, 8.5, 3, vol=1)
            if curl: bell(a, 8.6, -6.4, 1.6)


def horned(a, p, k, mat, L=1, up=0):
    """рог колпака с бубенцом, качается от движения"""
    s = p.sway * 1.3 - p.stride * 1.6; x = lambda v: 31 + k * v * L
    a.S(mat, x(3), 9 - up, x(8), 0 - up, x(16), -3 - up, x(22) + s, 2 - up * .6, x(23.4) + s, 9 - up * .4, x(19) + s, 6 - up * .5, x(14), 6 - up * .4, x(12.4), 14, vol=2); bell(a, x(23) + s, 11 - up * .4, 2.5)


def cap(a, p, l, r, band='gold', horns=True, mid=None):
    if horns: horned(a, p, -1, l); horned(a, p, 1, r)
    if mid: s = p.sway; a.S(mid, 26, 8, 26.6, -1, 31 + s, -5, 36 + s, -2, 35, 8, vol=2); bell(a, 33 + s, -4.4, 2.4)
    motley(a, l, r, half(31), 17.6, 20, 18.6, 10, 25, 4.4, 36, 4.2, 43, 9, 44.8, 19.4, 38, 16, 31, 15.4, 24, 16.6)
    if band: a.L(band, 2.8, 17.6, 19.6, 24, 16.4, 31, 15.2, 38, 16, 44.8, 19.2, vol=1)


def hood(a, p, l, r, k=-1):
    """капюшон до плеч с одним рогом"""
    horned(a, p, k, l if k < 0 else r, .96, 2); motley(a, l, r, half(31), 14, 34, 13.6, 20, 18, 10, 26, 4, 37, 4, 45, 10, 48.4, 20, 48, 34, 40, 39, 22, 39, vol=4)


def hairdo(a, mat): a.S(mat, 18.6, 30, 18, 18, 25, 12, 37, 12, 43, 18, 43, 28, 40, 22, 24, 22, vol=2)
def fringe(a, mat, y=0): a.S(mat, 21, 23.4 + y, 22, 16.4 + y, 31, 14 + y, 40, 16 + y, 42, 22 + y, 38, 19.6 + y, 34, 21.4 + y, 30, 19 + y, 26, 21.6 + y, vol=1)
def cheeks(a): a.E('rose', 24.6, 28.4, 1.7, 1.2, vol=0, ink=False); a.E('rose', 39, 28, 1.6, 1.2, vol=0, ink=False)


def grin(a, p, big=0):
    """улыбка до ушей"""
    if p.hurt: return
    big = big if not look(p) else -2; m = 2 if p.mouth else 0; a.S(K, 26.6 - big, 28.4, 32, 30, 39.4 + big, 28, 37, 32 + m, 32, 33.6 + m, 28.4, 32 + m, vol=0, ink=False); a.S('white', 28.2 - big, 29.6, 32, 30.8, 38 + big, 29.4, 36.6, 31, 32, 32, 29, 31, vol=0, ink=False, lift=1); p.mouth and a.E('ruby', 32.4, 34, 2.4, 1, vol=0, ink=False)


def clown(a, p, lip='ruby', tuft='ginger', eye='blue'):
    """белое лицо, красный нос, рыжие вихры по бокам"""
    for k, x in ((-1, 18.6), (1, 43.4)):
        for u, v, r in ((k * 2.4, -2.6, 4.4), (k * 3.4, 3, 4.2), (0, 0, 4.6)): a.E(tuft, x + u, 22 + v + p.sway * .4 * k, r, r, vol=2)
    face(a, p, 'white', tuft, smile=0); m = 2 if p.mouth else 0
    if not (p.blink or p.hurt): a.l(eye, 2, 1.3, 28, 18.4, 28, 21); a.l(eye, 2, 1.3, 37, 18, 37, 21)
    a.S(lip, 24.6, 28, 32, 30.6, 40.6, 27.6, 38.4, 32.6 + m, 32, 35 + m, 26.8, 32.8 + m, vol=1, ink=False); a.S('white', 28, 30.2, 32, 31.6, 37.6, 30, 36, 32 + m, 32, 33 + m, 29, 32 + m, vol=0, ink=False, lift=1); a.E('ruby', 34, 26, 2.9, 2.7, vol=1); a.tone('white', 4, 33, 24.6)


def cone(a, p, mat, L=22, pom='gold', dots=None, brim='ginger'):
    s = p.sway * .8; a.P(mat, 21.6, 16, 32 + s, 16 - L, 41.4, 15.4, vol=3)
    if dots: [a.E(dots, x, y, 1.3, 1.3, vol=0, ink=False, lift=1) for x, y in ((28, 11), (34, 9), (31, 3))]
    a.S(brim, 18, 17, 24, 13.6, 31, 13, 39, 13.4, 45, 16.6, 39, 18.4, 31, 17.6, 24, 19, vol=1); a.E(pom, 32 + s, 14 - L, 3.6, 3.6, vol=2)


def ruff(a, w=15, y=35, h=4.4):
    """гофрированный воротник"""
    furcollar(a, 'white', w, y, h); [a.l('white', 1, 1, 31 + i * w * .19, y - 1, 31 + i * w * .22, y + 3) for i in range(-3, 4)]


def teeth(a, m1, m2, y=34, w=13, n=6):
    """воротник зубцами с бубенцами"""
    q = 2 * w / n
    for i in range(n): x = 31 - w + i * q; a.P(m1 if i % 2 else m2, x, y - 2, x + q, y - 2, x + q / 2, y + 6, vol=1); a.E('gold', x + q / 2, y + 6.4, 1.3, 1.3, vol=0)


def coat(a, p, mat, lin=None, w=14, hem=56, trim=None, open_=2.6, top=33):
    """распахнутый сюртук с фалдами"""
    s = p.sway * 1.2 - p.stride * 1.6
    for k in (-1, 1):
        a.S(mat, 31 + k * open_, top, 31 + k * 9, top - 1.6, 31 + k * 13.4, top + 3, 31 + k * 12.4, 45, 31 + k * w + s, hem - 2, 31 + k * (w - 4) + s, hem, 31 + k * (open_ + 3) + s * .6, hem - 5, 31 + k * open_, 44, vol=3)
        if trim: a.l(trim, 3, 1.5, 31 + k * (open_ + .8), top + 1, 31 + k * (open_ + .8), 44, 31 + k * (open_ + 3.4) + s * .6, hem - 5.4)


# ------------------------------------------------------------------ вещи (рука в точке 0, вещь вверх по -y)
def pin(a, y, s=1, m1='white', m2='red'):
    """булава жонглёра"""
    with a.at(0, y, 0, s): a.L(m1, 2.6, 0, 7, 0, -1, vol=1); a.S(m1, -1.6, 0, -3.8, -6, -2.6, -11.6, 0, -13, 2.6, -11.6, 3.8, -6, 1.6, 0, vol=2); a.L(m2, 2.2, -3.2, -7, 3.2, -7, vol=0); a.l(m2, 2, 1.6, -1.4, 0, 1.4, 0); a.E(m2, 0, 7.4, 1.8, 1.8, vol=1)


def kunai(a, y, s=1):
    with a.at(0, y, 0, s): a.L('dfur', 2.2, 0, 5, 0, 0, vol=1); a.E('gold', 0, 6.4, 1.9, 1.9, vol=1); a.L('gold', 2, -3, -.6, 3, -.6, vol=0); a.P('steel', -2.6, -1.6, 2.6, -1.6, 2.8, -7, 0, -14, -2.8, -7, vol=1); a.l('white', 4, 1, -.8, -3, -.8, -10)


def pcard(a, x, y, q, suit='heart', s=1):
    with a.at(x, y, q, s):
        a.P('white', -3.6, -5.4, 3.6, -5.4, 3.6, 5.4, -3.6, 5.4, vol=0); c = 'ruby' if suit in ('heart', 'dia') else 'black'; t = 2 if c == 'ruby' else 0
        a.flat(c, t, 0, -2.6, 2, 0, 0, 2.8, -2, 0); suit in ('heart', 'spade') and a.l(c, t, 1.2, -1.2, -1 if suit == 'heart' else 1, 1.2, -1 if suit == 'heart' else 1); a.tone(c, t, -3, -5, 2, 4)


def cardfan(a, n=4, s=1, spread=22, L=9):
    for i in range(n):
        q = (i - (n - 1) / 2) * spread; x, y = d(q); pcard(a, x * L, y * L, q, ('spade', 'heart', 'club', 'dia')[i % 4], s)


def pie(a, x, y, s=1, cherry=True):
    with a.at(x, y, 0, s): a.S('ltan', -7.6, -1, 7.6, -1, 5.6, 3.6, -5.6, 3.6, vol=1); a.S('white', -7.4, -1, -6, -4.6, -2.4, -5, 0, -7.4, 2.6, -5, 6, -4.6, 7.4, -1, 3.6, .6, 0, -.6, -3.6, .6, vol=2); cherry and a.E('ruby', 0, -8, 2, 2, vol=1)


def mask(a, x, y, s=1, mat='white', q=0, sad=False):
    with a.at(x, y, q, s):
        a.S(mat, -6.6, -6, 0, -8.4, 6.6, -6, 6.6, 1, 3.4, 7, 0, 8.6, -3.4, 7, -6.6, 1, vol=2); a.l(K, 0, 1.5, -4.6, -2, -3, -3.4, -1.4, -2); a.l(K, 0, 1.5, 1.4, -2, 3, -3.4, 4.6, -2)
        a.l('ruby', 2, 1.7, -4, 3 if not sad else 5, 0, 5 if not sad else 3, 4, 3 if not sad else 5); a.tone('rose', 2, -5, 1, 4, 1)


def doll(a, x, y, mat, s=1, hat='grey', sw=0):
    """маленькая марионетка: голова в точке x, y"""
    with a.at(x, y, sw, s): [a.L(mat, 2, k * 1.4, 9, k * 2.4 + sw * .05, 15, vol=0) for k in (-1, 1)]; a.S(mat, -3, 3, 3, 3, 3.6, 10, -3.6, 10, vol=1); [a.L(mat, 1.8, k * 3, 4, k * 6, 8 - k, vol=0) for k in (-1, 1)]; a.E('ltan', 0, 0, 3.4, 3.2, vol=1); a.S(hat, -3.6, -.6, 0, -5, 3.6, -.6, vol=1); a.tone(K, 0, -2, 0, 1, 0)


def cross(a, x, y, q=0, s=1):
    with a.at(x, y, q, s): a.L('wood', 2.4, -8, 0, 8, 0, vol=1); a.L('wood', 2.4, 0, -5, 0, 5, vol=1); a.tone('gold', 3, 0, 0)


# ------------------------------------------------------------------ эффекты
def X_(u): return bows.tx(u)


def ha(a, x, y, s=1, mat='ruby', q=0):
    """смех буквами: ХА"""
    with a.at(x, y, q, s):
        for w, (m, t) in ((3.6, (K, 0)), (1.7, (mat, 3))):
            a.l(m, t, w, -6, -4, -1, 4); a.l(m, t, w, -1, -4, -6, 4); a.l(m, t, w, 1.6, 4, 4, -4, 6.6, 4); a.l(m, t, w, 2.6, 1.4, 5.6, 1.4)


def laughs(a, p, x, y, n=3, r=18, mat='ruby', s=1):
    for i in range(n):
        t = (p.f - 2 - i * 1.4) / 3.4
        if 0 < t < 1: ha(a, x + (i - (n - 1) / 2) * r + 4 * math.sin(i * 2), y - 16 * t, s * (.6 + .5 * min(1, t * 2)), mat, (i - 1) * 12)


def vein(a, x, y, s=1):
    """сердитый знак над врагом"""
    for q in range(0, 360, 90):
        with a.at(x, y, q, s): a.l(K, 0, 3.4, 1.6, -6, 1.8, -1.8, 6, -1.6); a.l('ruby', 3, 1.8, 1.6, -6, 1.8, -1.8, 6, -1.6)


def rage(a, p, X, f0=3):
    """врага разозлили: пар из ушей, сердитый знак, красный круг"""
    f = p.f - f0
    if f < 0: return
    vein(a, X + 13, 2 - f % 2, min(1.15, .5 + f * .3)); ring(a, X, 60, 19 + f % 2 * 2, 6.4, 'ruby', 3, 2)
    for k in (-1, 1): t = (f * .3) % 1; a.E('white', X + k * (15 + 9 * t), 18 - 7 * t, 4 * (1 - t) + 1, 3.4 * (1 - t) + 1, vol=1, ink=False)


def puff(a, x, y, r, t, mat='white', n=8):
    """клуб дыма, t от 0 до 1"""
    if not 0 <= t < 1: return
    for i in range(n):
        u, v = d(i * 360 / n + 20); q = r * (.35 + .65 * t); z = r * .52 * (1 - t) + 1; a.E(mat, x + u * q, y + v * q * 1.15, z, z, vol=2, ink=t < .5)
    if t < .5: a.E(mat, x, y, r * .7, r * .8, vol=2, ink=False)


def shieldsign(a, x, y, s=1, crack=0, mat='blue'):
    with a.at(x, y, 0, s):
        a.S(mat, -8, -8, 0, -10, 8, -8, 7.4, 2, 0, 10, -7.4, 2, vol=2); a.P('gold', -1.4, -7, 1.4, -7, 1.4, 6, 0, 8, -1.4, 6, vol=0, ink=False)
        if crack: a.l(K, 0, 1.8, 2, -10, -2, -4, 3, 0, -2, 4, 1, 9)


def shards(a, x, y, t, mat='blue', n=7):
    for i in range(n):
        u, v = d(i * 360 / n + 15); r = 5 + 26 * t
        if t < 1:
            with a.at(x + u * r, y + v * r * .8 + 18 * t * t, i * 50 + t * 200, 1 - t * .5): a.P(mat, -3, -3, 4, -1, 0, 4, vol=1)


@lru_cache(None)
def shape(U, f=1):
    u = U(); im = engine.frame(u, engine.poses(u, 'idle')[f]).compose(); b = im.getbbox(); return np.array(im.crop(b)), b[0] - OX - 30, b[1] - OY - 60


def twin(a, u, x, y=60, al=1, tint=(150, 170, 255), k=.45):
    """двойник: точь-в-точь сам боец, полупрозрачный. al — плотность, k — сколько цвета миража"""
    m, dx, dy = shape(type(u)); px, py = a.tr(x, y); x0, y0 = round(px + dx), round(py + dy); H, W = m.shape[:2]; r0, r1, c0, c1 = max(0, -y0), min(H, N - y0), max(0, -x0), min(W, N - x0)
    if r1 <= r0 or c1 <= c0 or al <= .04: return
    q = m[r0:r1, c0:c1].copy(); t = q[..., 3] > 0; q[..., :3] = q[..., :3] * (1 - k) + np.array(tint) * k; q[..., 3] = 255 * al; a.img[y0 + r0:y0 + r1, x0 + c0:x0 + c1][t] = q[t]


def send(a, p, u, draw):
    """снаряд умения виден два кадра (5 и 6), на кадре LAND он уже в цели"""
    i = p.f - 5
    if not 0 <= i < 2 or p.cast == 1: return
    h, q = getattr(p, 'aim', (p.hand, p.wa))
    with a.at(*h, q): draw(a, -u.alen - 1 - (X_(u) - h[0] - u.alen) * .62 * i)


def coins(a, X, f, n=8, to=None):
    """золото вылетает из врага и летит к вору (to) или падает"""
    for i in range(n):
        t = (f + .5 - i % 4 * .5) / 4
        if 0 < t < 1:
            x = X - 4 + (i * 7 % 13 - 6); y = 36 + (i * 5 % 11 - 5)
            if to: a.coin(x + (to[0] - x) * t, y + (to[1] - y) * t - 24 * math.sin(3.14 * t) - i % 3 * 3, 3, math.cos(t * 9 + i))


class Jester(Fighter):
    dies = 'fall'; fat = 11; kind = 'swing'; size = .92; hand = (48, 42); wa = 10; off = (13, 47); aw = 7; offfree = True; glove = 'skin'; sleeve = 'red'; cuff = None; smear = 'white'; swidth = 9; wlen = 20; reach = 12
    sk = 'cast'; cast = dict(hand=(50, 28), wa=8, off=(9, 32), lean=-2, bob=-1)
    def tweak(self, k): pass


# ================================================================== тир 0
class Ulichny(Jester):
    id, name, tier, skill = 's_shut_ulichny_shut', 'Уличный шут', 0, ''
    size = .86; sleeve = 'skin'; aw = 6.4; wlen = 18; smear = 'blue'; swidth = 5; hand = (47, 41); cast = dict(hand=(46, 33), wa=60, off=(16, 33), lean=0, bob=0)
    look = 'Босоногое детство кончилось вчера: рубахи нет, зато колпак с бубенцом и три мячика. Палочкой с шаром дразнит собак.'

    def legs(self, a, p): jlegs(a, p, 'green', 'sun', 'green', 'sun')
    def body(self, a, p): a.S('skin', 20, 36, 25, 31, 37, 31, 42, 36, 40, 47, 31, 49, 22, 47, vol=3); a.l('skin', 1, 1.2, 25, 40, 29, 41); a.l('skin', 1, 1.2, 33, 41, 37, 40); a.tone('skin', 0, 31, 45); motley(a, 'green', 'sun', half(31), 20, 45, 42, 45, 43, 51, 35, 53, 31, 50, 27, 53, 19, 51, sm=False)
    def head(self, a, p): hood(a, p, 'green', 'sun'); face(a, p, 'skin', 'ginger', wink=False); cheeks(a); fringe(a, 'ginger'); grin(a, p, -1); teeth(a, 'sun', 'green', 37, 11, 5)
    def weapon(self, a, p):
        a.L('wood', 2.4, 0, 6, 0, -12, vol=1)
        if p.pose != 'skill': a.E('blue', 0, -15, 4.6, 4.6, vol=2); a.tone('white', 4, -2, -17)
    def fx(self, a, p):
        for i in range(3): q = (p.f / 9 * 2 + i / 3) % 1; x = 44 - 26 * q if q < .72 else 25 + 19 * (q - .72) / .28; y = 32 - 40 * math.sin(3.14 * q / .72) if q < .72 else 34; a.E(('blue', 'red', 'sun')[i], x, y, 4, 4, vol=2); a.tone('white', 4, x - 2, y - 2)


# ================================================================== линия «Насмешник»
class Nasmeshnik(Jester):
    id, name, tier, skill = 's_shut_nasmeshnik', 'Насмешник', 1, 'Насмешка'; far = (2,); land = 4
    ground = True; kind = 'punch'; size = .9; sleeve = 'plum'; sleeve_r = 'red'; glove = 'sun'; cuff = 'gold'; aw = 7; wlen = 5; hand = (47, 49); off = (14, 49); wa = 0; smear = 'rose'; cast = dict(hand=(42, -6), wa=0, off=(20, -6), lean=0, bob=0)
    look = 'Белёное лицо, трико в ромбах. Встаёт на руки, болтает ногами в воздухе и показывает язык, пока враг не забудет обо всех остальных.'

    def legs(self, a, p): jlegs(a, p, 'plum', 'red', 'red', 'plum', w=6.6)
    def body(self, a, p): motley(a, 'plum', 'red', half(31), 20, 34, 26, 31, 36, 31, 42, 34, 41, 48, 31, 50, 21, 48); a.flat('sun', 2, 31, 36, 34, 41, 31, 46, 28, 41); [bell(a, x, 48.6, 1.8) for x in (24, 31, 38)]; teeth(a, 'red', 'plum', 34, 12, 5)
    def head(self, a, p):
        hairdo(a, 'coal'); face(a, p, 'white', 'coal', smile=0); cheeks(a)
        if p.hurt or p.pose == 'skill' and 3 <= p.f <= 7: grin(a, p); p.hurt or a.S('ruby', 31, 32, 35, 32, 35.4, 37, 33, 39, 31, 37, vol=1)
        else: grin(a, p)
        a.flat('ruby', 2, 26.6, 26.6, 28.4, 26.6, 27.6, 30); cap(a, p, 'red', 'plum'); dye(a, 'red', 'coal', rhomb(4.4))
    def fist(self, a, p): self.openhand(a, p.fh - p.wa) if p.pose not in ('attack',) else self.palm(a)
    def tweak(self, k):
        if k['pose'] != 'skill' or type(self).kind != 'punch' or self.id != 's_shut_nasmeshnik': return
        f = k['f']; k['spin'] = (-14, -90, -170, 180, 172, 188, 176, 100, 20, 0)[f]; k['dy'] = (0, -9, -12, -9, -9, -9, -9, -11, -4, 0)[f]
        if 1 < f < 8: k.update(hand=(42, -6), off=(20, -6), stride=(0, 0, .3, .9, -.8, .9, -.8, .4, 0, 0)[f], away=True)
    def fx(self, a, p):
        if p.cast != 2: laughs(a, p, 46, -8, 3, 16)
        if p.cast != 1: rage(a, p, X_(self))


class Skomorokh(Jester):
    id, name, tier, skill = 's_shut_skomorokh', 'Скоморох', 2, 'Кривляние'
    size = .9; sleeve = 'sun'; sleeve_r = 'sun'; aw = 7; wlen = 19; smear = 'red'; hand = (49, 40); wa = 16; off = (12, 42); offfree = True; cast = dict(hand=(54, 30), wa=30, off=(6, 30), lean=0, bob=0)
    look = 'Не слезает с одноколёсного чуда даже в бою. Качается, корчит рожи, и меч проходит в пальце от него.'

    def legs(self, a, p):
        """ноги крутят педали, колесо катится"""
        q = p.t * 360 if p.pose == 'walk' else p.stride * 60 + p.sway * 8; y = 53
        for k in (-1, 1):
            u, v = d(q + 90 * k); fy = y + v * 2; X = 30 + k * 11; a.L('lilac', 5.6, 30 + k * 6, 46 + p.bob, X, 49 + v, vol=2); a.L('lilac', 4.6, X, 49 + v, X + k * .6, fy, vol=2); a.S('red', X - 4, fy - 1, X + 1, fy - 1.6, X + 6, fy + 1, X + 5, fy + 3, X - 4, fy + 3, vol=1)
        a.S('red', 22, 45 + p.bob, 38, 45 + p.bob, 35, 48.6 + p.bob, 25, 48.6 + p.bob, vol=1); a.E('black', 30, y, 8, 8, vol=1); a.E('silver', 30, y, 5.6, 5.6, vol=0, ink=False, lift=1)
        for i in range(3): u, v = d(q + i * 60); a.l('steel', 1, 1.1, 30 - u * 5, y - v * 5, 30 + u * 5, y + v * 5)
        a.E('gold', 30, y, 1.8, 1.8, vol=0)
    def body(self, a, p): motley(a, 'sun', 'blue', check(4), 19, 35, 25, 31, 37, 31, 43, 35, 41, 47, 31, 49, 21, 47); a.L('red', 3.4, 21, 46.6, 41, 46.6, vol=1); a.S('blue', 22, 34, 31, 31, 40, 34, 31, 37.6, vol=1)
    def head(self, a, p):
        hairdo(a, 'ginger'); face(a, p, 'skin', 'ginger', wink=p.pose == 'skill'); cheeks(a); fringe(a, 'ginger', -1); grin(a, p)
        if p.pose == 'skill' and 2 <= p.f <= 7: a.S('ruby', 32, 32, 36, 31.6, 37, 37, 34, 38.6, 32, 36, vol=1)
        s = p.sway * 1.6 - p.stride * 2; a.S('red', 18, 18, 18, 8, 26, 1, 37, 1, 44, 8, 45, 18, 31, 14.6, vol=4); a.S('red', 22, 7, 14, -1, 6 + s, 1, 3 + s, 8, 8 + s, 7, 14, 8, 19, 13, vol=2); bell(a, 4 + s, 10, 2.6); a.L('red', 4, 17.6, 18, 31, 14.6, 45, 17.6, vol=1)
    def weapon(self, a, p): pin(a, -6, 1.08)
    def tweak(self, k):
        if self.id == 's_shut_skomorokh' and k['pose'] == 'skill': f = k['f']; q = (0, -10, -20, -24, 8, 22, 24, -8, -4, 0)[f]; k.update(tilt=q, sway=q / 14)
    def fx(self, a, p):
        q = (0, 0, 1, 1, 0, -1, -1, 0, 0, 0)[p.f]
        if q:
            for i, y in enumerate((14, 26, 38)): a.l('white', 4 - i % 2, 1.8, 31 + q * 26, y, 31 + q * (38 + i * 3), y + 2)
        if p.f in (2, 3, 5, 6): x = 31 + (26 if q > 0 else -26); a.l('steel', 4, 2, x + 14, -2, x - 4, 44); a.star(x, 24, 'glow', 2)


class Provokator(Jester):
    id, name, tier, skill = 's_shut_provokator', 'Провокатор', 3, 'Провокация'
    kind = 'thrust'; size = .93; sleeve = 'suit'; cuff = 'white'; wlen = 24; smear = 'silver'; hand = (48, 43); wa = 40; off = (14, 40); aw = 7.6; offfree = True; cast = dict(hand=(48, 22), wa=0, off=(7, 30), lean=-4, bob=-1)
    look = 'Три рога, рапира и ни капли страха. Кланяется всему вражескому строю сразу, и весь строй бросается на него.'

    def legs(self, a, p): jlegs(a, p, 'blue', 'red', 'blue', 'red', wide=6.4, w=7.4)
    def back(self, a, p): cape(a, p, 'suit', 14, 52, trim='gold')
    def body(self, a, p): motley(a, 'red', 'blue', half(31), 19, 35, 25, 31, 37, 31, 43, 35, 41, 48, 31, 50, 21, 48); a.l('gold', 3, 1.6, 31, 36, 31, 46); belt(a, 47, 11, 'white', 'gold'); ruff(a, 14, 35, 4.6)
    def head(self, a, p): hairdo(a, 'hair'); face(a, p, 'skin', 'hair', evil=True); fringe(a, 'hair', -1); grin(a, p, -1); cap(a, p, 'red', 'blue', mid='red')
    def weapon(self, a, p): a.L('leath', 3, 0, 5, 0, -2, vol=1); a.gem('ruby', 0, 7, 1.7); a.S('gold', -6, -3, 0, -6, 6, -3, 4, -1, 0, -2.4, -4, -1, vol=1); a.P('steel', -1.5, -5, 1.5, -5, .7, -24, -.4, -26, -1, -22, vol=1); a.l('white', 4, 1, -.6, -7, -.4, -22)
    def fx(self, a, p):
        g = p.f - 3
        if p.f <= 3: a.star(p.hand[0], p.hand[1] - 24, 'glow', 2 + p.f % 2)
        if g >= 0:
            for i in range(2): r = min(68, 16 + (g + i * 1.4) * 15); r < 68 and ring(a, 31, 58, r, r * .62, 'ruby', 3, 2.6 - i * .8)
            for i, (x, y) in enumerate(((-6, 2), (31, -16), (68, 2))): t = g - i * .5; 0 < t < 5 and ha(a, x, y - t * 2, .8 + .1 * t, 'ruby', (i - 1) * 14)
        if 2 <= p.f <= 8: shieldsign(a, 8, 44, .62)


class Korolevsky(Jester):
    id, name, tier, skill = 's_shut_korolevsky_shut', 'Королевский шут', 4, 'Правда в лицо'; far = (2,); land = 4
    size = .92; sleeve = 'blue'; sleeve_r = 'red'; cuff = 'gold'; aw = 8; wlen = 24; smear = 'gold'; swidth = 11; hand = (50, 42); wa = 6; off = (12, 46); cast = dict(hand=(54, 34), wa=70, off=(9, 30), lean=5, bob=0)
    look = 'Единственный при дворе, кто говорит королю правду. Плащ с королевского плеча, корона поверх колпака, на жезле смеётся его же голова.'

    def legs(self, a, p): jlegs(a, p, 'blue', 'red', 'red', 'blue', w=8, cuff='gold')
    def back(self, a, p): cape(a, p, 'wine', 19, 58, trim='gold')
    def body(self, a, p): motley(a, 'red', 'blue', rhomb(5.2), 18, 35, 24, 31, 38, 31, 44, 35, 43, 48, 31, 50.6, 19, 48, vol=4); a.L('gold', 3.6, 19, 48, 31, 50, 43, 48, vol=1); a.P('gold', 27.6, 33, 34.4, 33, 31, 45, vol=1); a.gem('ruby', 31, 38, 2.2); teeth(a, 'blue', 'red', 34, 16, 6)
    def head(self, a, p):
        for k, m in ((-1, 'blue'), (1, 'red')): s = p.sway; a.S(m, 31 + k * 4, 6, 31 + k * 5, -2, 31 + k * 11 + s, -6, 31 + k * 15 + s, -3, 31 + k * 11, 6, vol=2); bell(a, 31 + k * 15 + s, -4, 2.2)
        hairdo(a, 'hair'); face(a, p, 'skin', 'hair', evil=True); cheeks(a); grin(a, p); cap(a, p, 'red', 'blue', None); a.P('gold', 18.4, 18.6, 17.6, 8, 23, 12.6, 26.6, 5.6, 31, 11, 36, 5.6, 39.4, 12.4, 45, 8, 44.2, 18.6, 31, 15.4, vol=2); a.gem('ruby', 31, 13, 2.2); [a.gem('aqua', x, 14.4, 1.4) for x in (23.6, 39)]
    def weapon(self, a, p):
        a.L('gold', 3, 0, 17, 0, -15, vol=1); [a.L('red', 2.2, -1.6, y, 1.6, y + 1, vol=0) for y in (-8, 5, 11)]; a.S('white', -5, -14, 0, -12.4, 5, -14, 4, -17, -4, -17, vol=1); a.E('skin', 0, -20.4, 4.6, 4.4, vol=1); a.tone(K, 0, -2, -21, 1, -21); a.l('ruby', 1, 1.2, -2, -18.6, 0, -17.6, 2, -18.6)
        for k, m in ((-1, 'blue'), (1, 'red')): a.S(m, 0, -23, k * 3, -28, k * 8, -28, k * 9, -24, k * 5, -24, k * 4.6, -21.6, vol=1); a.E('gold', k * 9.4, -23, 1.6, 1.6, vol=0)
    def fx(self, a, p):
        X = X_(self); f = p.f
        if p.cast != 2 and 2 <= f <= 8: x, y = d(p.wa); h = p.hand; [a.l('glow', 3, 1.8, h[0] + x * 32 + q * 1, h[1] + y * 32 - q * 4, h[0] + x * 40, h[1] + y * 40 - q * 9) for q in (-1, 0, 1)]
        if p.cast == 1: return
        if f < 5: shieldsign(a, X, 30, .9 + .25 * min(1, f / 3), f >= 3); ring(a, X, 34, 21, 27, 'gold', 3, 1.6)
        else: shards(a, X, 30, (f - 4) / 5.5); shards(a, X, 34, (f - 4.5) / 6, 'gold', 6)
        if f in (4, 5): burst(a, X, 32, 20 + (f - 4) * 10, 'glow', 12, f * 9, 2.6)
        if f >= 6: a.S('white', X - 3, 26, X + 4, 26, X + 7, 36, X, 45, X - 6, 36, vol=0, ink=False) if f == 6 else vein(a, X + 12, 4, .9)


class Zadira(Jester):
    id, name, tier, skill = 's_shut_zadira', 'Задира', 3, 'Ответ на удар'
    kind = 'thrust'; size = .92; sleeve = 'green'; sleeve_r = 'sun'; cuff = 'white'; aw = 8.6; wlen = 9; smear = 'white'; hand = (49, 42); wa = 0; off = (13, 48); cast = dict(hand=(46, 36), wa=0, off=(12, 38), lean=-3, bob=0)
    look = 'Клоун, который первый не начинает. Но тронь его, и пирог прилетит в лицо раньше, чем опустится меч.'

    def legs(self, a, p): jlegs(a, p, 'green', 'sun', 'brown', 'brown', w=8.4, curl=False)
    def body(self, a, p): motley(a, 'green', 'sun', half(31), 17, 36, 24, 31, 38, 31, 45, 36, 44, 47, 31, 51, 18, 47, vol=4); [a.E('red', 31, y, 2.3, 2.3, vol=1) for y in (41, 46.4)]; ruff(a, 16, 35.6, 5)
    def head(self, a, p): clown(a, p); cone(a, p, 'red', 16.6, 'sun')
    def weapon(self, a, p):
        with a.at(0, -4, -p.wa * .55): pie(a, 0, 0, 1.05)
    def fx(self, a, p):
        f = p.f; x = 60
        if f in (1, 2): a.l('steel', 4, 2.6, x + 6, 8 + f * 6, x - 8, 30); burst(a, x - 9, 34, 9 + f * 3, 'ruby', 8, f * 14, 2)          # его ударили
        if 3 <= f <= 4: t = f - 3; pie(a, 50 + t * 12, 32 - t * 2, 1.2); [a.l('white', 4, 1.6, 40 + t * 9, y, 32 + t * 9, y) for y in (28, 34)]
        if f >= 5: q = (f - 5) / 5; a.S('white', x + 2 - 13 * (1 - q * .3), 22, x + 3, 16, x + 16, 24, x + 14, 40, x + 4, 46 + 6 * q, x - 8, 40, vol=2); burst(a, x + 3, 32, 17 + (f - 5) * 5, 'white', 10, 9, 2.2 - q * 1.6); a.E('ruby', x + 4, 28 + 10 * q, 2.4, 2.4, vol=1)
        ring(a, 31, 59, 24, 7, 'sun', 3, 1.8 if 1 <= f <= 7 else 1)


class Zuboskal(Zadira):
    id, name, tier, skill = 's_shut_zuboskal', 'Зубоскал', 4, 'Злая шутка'
    size = .93; sleeve = 'purp'; sleeve_r = 'sun'; cuff = 'gold'; aw = 9.4; wlen = 13; smear = 'rose'; hand = (51, 41); off = (11, 48); cast = dict(hand=(52, 34), wa=0, off=(7, 34), lean=0, bob=-1)
    look = 'Улыбка в тридцать два зуба, и ни одной доброй шутки. Торт в три яруса, а под ним банановая кожура для тех, кто промахнётся.'

    def legs(self, a, p): jlegs(a, p, 'sun', 'purp', 'red', 'red', wide=7, w=9, curl=True); dye(a, 'sun', 'purp', check(3.4));
    def back(self, a, p): s = p.sway; [a.S('red', 30 + k * 10, 34, 30 + k * 22 + s, 40, 30 + k * 20 + s, 54, 30 + k * 14 + s, 50, 30 + k * 10, 54, vol=2) for k in (-1, 1)]
    def body(self, a, p): motley(a, 'purp', 'sun', half(31), 15, 37, 23, 31, 39, 31, 47, 37, 45, 48, 31, 52, 17, 48, vol=4); [a.star(x, y, 'glow', 1) for x, y in ((21, 41), (25, 47))]; [a.star(x, y, 'purp', 1) for x, y in ((38, 46), (42, 41))]; [a.E('ruby', 31, y, 2.6, 2.6, vol=1) for y in (42, 48)]; ruff(a, 18, 36, 5.6)
    def head(self, a, p):
        clown(a, p, 'ruby', 'ginger', 'purp'); m = 2.4 if p.mouth or p.pose == 'skill' and 3 <= p.f <= 7 else 0
        if not p.hurt: a.S(K, 24, 27.6, 32, 30, 41.4, 27, 39, 33 + m, 32, 35.6 + m, 26, 33 + m, vol=0, ink=False); [a.P('white', 25.6 + i * 2.6, 29 + (1 - abs(i - 2.6) / 2.6), 27.8 + i * 2.6, 29 + (1 - abs(i - 2.6) / 2.6), 27.6 + i * 2.6, 32 + m * .4, 25.9 + i * 2.6, 32 + m * .4, vol=0, ink=False, lift=1) for i in range(6)]; m and a.E('ruby', 32, 34, 3, 1.4, vol=0, ink=False)
        cone(a, p, 'purp', 17, 'gold', 'glow'); [bell(a, x, 17.6, 1.7) for x in (21, 31, 41)]
    def weapon(self, a, p):
        with a.at(0, -4, -p.wa * .55): a.S('silver', -10, -1, 10, -1, 7, 2, -7, 2, vol=1); a.R('rose', -8, -6.4, 16, 5.6, vol=1); a.S('white', -8.4, -6, 8.4, -6, 7, -3.4, 4.4, -5, 2, -3, -1, -5, -4, -3, -7, -4.6, vol=0); a.R('ltan', -5.6, -11, 11, 5, vol=1); a.S('white', -6, -11, 0, -13.4, 6, -11, 4, -8.8, 1, -10, -3, -8.6, vol=1); a.E('ruby', 0, -15, 2.4, 2.4, vol=1)
    def tweak(self, k):
        if self.id == 's_shut_zuboskal' and k['pose'] == 'skill': f = k['f']; k.update(dx=(0, -4, -9, -9, -5, 0, 0, 0, 0, 0)[f], bob=k['bob'] + (1.6 if f > 4 and f % 2 else 0), lean=(0, -8, -14, -14, -4, 0, 0, 0, 0, 0)[f])
    def fx(self, a, p):
        f = p.f
        if f in (1, 2, 3): a.l('steel', 4, 2.4, 70, -2 + f * 8, 50, 26 + f * 7); [a.l('white', 3, 1.5, 46, y, 56, y) for y in (20, 30, 40)]
        if f >= 3: a.S('sun', 56, 60, 60, 55, 64, 60, 68, 58, 66, 62, 60, 60.6, 54, 63, vol=1)
        laughs(a, p, 32, -10, 4, 17, 'ruby', 1.2)
        if f >= 5: [a.star(64 + 11 * math.cos(f + i * 2.1), 14 + 4 * math.sin(f + i * 2.1), 'glow', 2) for i in range(3)]


class Peresmeshnik(Jester):
    id, name, tier, skill = 's_shut_peresmeshnik', 'Пересмешник', 2, 'Передразнить'; far = (2,); land = 4
    size = .92; sleeve = 'white'; sleeve_r = 'suit'; cuff = 'aqua'; wlen = 25; smear = 'aqua'; swidth = 12; hand = (49, 43); wa = 12; off = (13, 48); cast = dict(hand=(42, 34), wa=0, off=(9, 34), lean=0, bob=0)
    look = 'Маска на палочке умеет любое лицо. Заглянет во врага, запомнит и покажет его же фокус, только обиднее.'

    def legs(self, a, p): jlegs(a, p, 'suit', 'white', 'suit', 'white')
    def body(self, a, p): motley(a, 'white', 'suit', check(3.8), 19, 35, 25, 31, 37, 31, 43, 35, 42, 48, 31, 51, 20, 48); belt(a, 47, 11, 'teal', 'silver'); ruff(a, 15, 35, 4.8)
    def head(self, a, p): hairdo(a, 'hair'); face(a, p, 'skin', 'hair'); cheeks(a); fringe(a, 'hair', -1); grin(a, p, -1); cap(a, p, 'suit', 'teal', 'white')
    def weapon(self, a, p):
        a.L('wood', 2.6, 0, 7, 0, -12, vol=1); s = p.sway * 2; [a.L(m, 2, k * 6, -20, k * 9 + s, -12, k * 8 + s, -6, vol=0) for k, m in ((-1, 'red'), (1, 'teal'))]; mask(a, 0, -20, 1.05); a.l('gold', 3, 1.6, -6, -25, 0, -28, 6, -25)
    def fx(self, a, p):
        X = X_(self); f = p.f
        if p.cast != 2: [ring(a, 44, 14, 6 + (f + i * 3) % 9 * 2.4, 6 + (f + i * 3) % 9 * 2.4, 'aqua', 3, 1.7, (30, 150)) for i in range(3)] if 1 <= f <= 7 else 0
        if p.cast != 1 and f >= 2:
            s = min(1, (f - 1) / 3)
            for q in (0, 1, 2): v = math.sin(f * 1.3 + q * 2.1); mask(a, X + (q - 1) * 21, 4 + 3 * v - (q == 1) * 7, (.95 if q != 1 else 1.45) * s, ('teal', 'lilac', 'rose')[q], (q - 1) * 12 + 5 * v, q == 1)
            ring(a, X, 60, 20 * s, 6 * s, 'aqua', 3, 2); f in (4, 5) and burst(a, X, 34, 15 + (f - 4) * 8, 'aqua', 10, f * 9, 2)


def king(a, p, y=0, s=1, mouth=0, q=0):
    """кукла-король на руке"""
    with a.at(0, y, q, s):
        a.S('red', -6, 1, 0, -1, 6, 1, 7, 9, -7, 9, vol=2); a.l('gold', 3, 1.6, -6.4, 8, 6.4, 8); [a.E('white', k * 7, 4, 2, 2, vol=1) for k in (-1, 1)]; a.S('white', -5, 1, 0, 3, 5, 1, 4, -1.6, -4, -1.6, vol=0)
        a.S('ltan', -5.6, -9, 0, -11, 5.6, -9, 5.4, -3.6, 0, -.6, -5.4, -3.6, vol=2); [a.tone(K, 0, x, -7, x, -6) for x in (-3, 2)]; a.R('red', -2.6, -4.4, 5, 1.6 + mouth, vol=0, ink=False); [a.l('hair', 0, 1, k * 2.8, -5, k * 2.8, -1.6 + mouth) for k in (-1, 1)]; a.P('gold', -5.6, -9.4, -6, -15, -2.6, -12, 0, -16, 2.6, -12, 6, -15, 5.6, -9.4, vol=1)


class Chrevo(Jester):
    id, name, tier, skill = 's_shut_chrevoveshchatel', 'Чревовещатель', 3, 'Ложный приказ'; far = (2,); land = 4
    kind = 'thrust'; size = .93; sleeve = 'suit'; cuff = 'white'; glove = 'white'; aw = 8; wlen = 14; smear = 'red'; hand = (47, 44); wa = 0; off = (14, 47); cast = dict(hand=(48, 30), wa=0, off=(33, 24), lean=0, bob=0)
    look = 'Сам молчит, губы сжаты. Говорит кукла на руке, да голосом вражеского командира, и враг послушно шагает в капкан.'

    def legs(self, a, p): ulegs(a, p, 'suit', 'black', wide=6, w=7)
    def body(self, a, p): coat(a, p, 'suit', w=14, hem=56, trim='silver'); a.P('white', 27, 32, 35, 32, 34, 47, 28, 47, vol=1); [a.E('ruby', 31, y, 1.3, 1.3, vol=0, ink=False) for y in (40, 44)]; belt(a, 47.6, 10, 'black', 'silver'); ruff(a, 14, 34.6, 4.4)
    def head(self, a, p):
        hairdo(a, 'hair'); face(a, p, 'skin', 'hair', smile=0); fringe(a, 'hair', -1); a.l('skin', 1, 1.2, 29, 31, 37, 31); cap(a, p, 'suit', 'white')
    def fist(self, a, p): pass
    def weapon(self, a, p):
        with a.at(0, 0, -p.wa * .5): king(a, p, -2, 1.12, 2.6 if p.pose == 'skill' and p.f % 2 or p.mouth else 0)
    def fx(self, a, p):
        X = X_(self); f = p.f
        if p.cast != 2 and 1 <= f <= 7: [ring(a, 52, 18, 7 + ((f + i * 2) % 6) * 4, 7 + ((f + i * 2) % 6) * 4, 'viol', 3, 1.8, (40, 140)) for i in range(3)]
        if p.cast != 1 and f >= 2:                                             # кривой указатель над врагом и следы на земле
            s = min(1, (f - 1) / 3); b = 2 * math.sin(f * 1.6)
            with a.at(X, 0 + b, 0, s): a.S('white', -8, -7, 3, -8, 4, -5, 14, -5, 15, -1.4, 4, -1, 4, 4, -3, 6, -8, 3, vol=2); a.R('red', -14, -7, 6, 10, vol=1); a.l('white', 1, 1.2, -1, 0, 4, 0)
            [a.l('viol', 3, 1.6, X + k * 9, 14, X + k * 7 + b, 30) for k in (-1, 1)]; ring(a, X, 60, 20 * s, 6 * s, 'viol', 3, 2)
            for i in range(3): t = (f * .3 + i / 3) % 1; a.P('sun', X + 12 + 30 * t, 57, X + 18 + 30 * t, 60, X + 12 + 30 * t, 63, vol=0)


class Kukolnik(Jester):
    id, name, tier, skill = 's_shut_kukolnik', 'Кукольник', 4, 'Марионетка'; far = (2,); land = 4
    size = .9; sleeve = 'suit'; cuff = 'red'; glove = 'white'; aw = 8.4; wlen = 25; swidth = 13; smear = 'red'; hand = (52, 34); wa = 0; off = (9, 34); offfree = False; reach = 11; cast = dict(hand=(54, 20), wa=0, off=(8, 20), lean=0, bob=-1)
    look = 'Высокий цилиндр, плащ на алой подкладке. На нитях два солдатика, но любимая кукла всегда та, что стоит напротив.'

    def legs(self, a, p): ulegs(a, p, 'suit', 'black', wide=6.4, w=8)
    def back(self, a, p): cape(a, p, 'suit', 19, 58, trim='red'); s = p.sway * 1.6; [a.P('red', 30 + k * 7, 36, 30 + k * 11 + s, 57, 30 + k * 15 + s, 55, 30 + k * 11, 36, vol=1, ink=False) for k in (-1, 1)]
    def body(self, a, p): coat(a, p, 'suit', w=11, hem=52, open_=3.4); motley(a, 'white', 'suit', check(3), 26.4, 32, 35.6, 32, 34.6, 48, 27.4, 48, vol=1, sm=False); belt(a, 48.6, 10, 'red', 'gold'); a.S('red', 24, 33, 31, 35.4, 38, 33, 38, 38, 31, 36.4, 24, 38, vol=1); a.gem('ruby', 31, 36, 1.8)
    def head(self, a, p): a.S('hair', 18, 32, 18, 19, 25, 13, 37, 13, 43.6, 19, 44, 31, 40, 22, 24, 22, vol=2); face(a, p, 'skin', 'hair', evil=True); a.l('hair', 1, 1.6, 28, 28.6, 32, 29.4, 37, 28.2); tophat(a, 31, 15, 'suit', 'gold', 19, 9.6, 16, -2 + p.sway * .5, 'ruby')
    def strings(self, a, h, mat, sw, hat):
        with a.at(0, 0, h): cross(a, 0, 0, 0); [a.l('white', 4, 1, x, 0, x * .6, 11) for x in (-7, 0, 7)]; doll(a, 0, 12, mat, 1.05, hat, sw)
    def weapon(self, a, p): h = (p.hang or 180) - p.wa - 180; p.drop or self.strings(a, h, 'green', p.sway * 4, 'green'); p.drop and self.strings(a, 0, 'green', 0, 'green')
    def offhand(self, a, p): self.strings(a, p.sway * 3, 'blue', -p.sway * 4, 'grey'); self.palm(a)
    def fx(self, a, p):
        X = X_(self); f = p.f
        if p.cast != 2 and f <= 7: [a.star(h[0] + 8 * math.cos(f + i * 2), h[1] - 6 + 6 * math.sin(f + i * 2), 'viol', 1) for h in (p.hand, p.off) for i in range(3)]
        if p.cast == 1 or f < 1: return
        s = min(1, f / 3); b = (0, 0, 0, 0, 3, -2, 3, -2, 1, 0)[f]; y = -30 + 18 * s
        cross(a, X, y + b, b * 5, 1.9)
        for x, tx_, ty in ((-14, -13, 34), (14, 13, 34), (-7, -6, 54), (7, 6, 54), (0, 0, 10)): a.l('white', 4, 1.3, X + x, y + b + x * b * .05, X + tx_ * s, y + (ty - y) * s)
        ring(a, X, 60, 20 * s, 6.4 * s, 'viol', 3, 2.2); f >= 4 and [a.star(X - 18 + i * 12, 48 - (f * 7 + i * 13) % 44, 'viol', 1) for i in range(4)]


# ================================================================== линия «Фокусник»
class Fokusnik(Jester):
    id, name, tier, skill = 's_shut_fokusnik', 'Фокусник', 1, 'Подмена'; far = (2,); land = 4; flies = False      # клуб дыма, а не снаряд, даже если умение досталось метателю
    size = .9; sleeve = 'navy'; cuff = 'white'; glove = 'white'; aw = 7.4; wlen = 19; swidth = 6; smear = 'glow'; hand = (48, 40); wa = 22; off = (12, 45); offfree = False; cast = dict(hand=(49, 22), wa=-6, off=(10, 40), lean=0, bob=-1)
    look = 'Вихор, синий фрак и цилиндр, из которого всё время кто-то смотрит. Взмах палочкой, и на его месте стоит уже другой.'

    def legs(self, a, p): ulegs(a, p, 'navy', 'black', wide=6, w=7)
    def body(self, a, p): a.P('white', 25, 32, 37, 32, 36, 50, 26, 50, vol=2); coat(a, p, 'navy', w=14, hem=55, open_=3.6, trim='blue'); [a.tone('gold', 3, x, y, x + 1, y) for y in (40, 44) for x in (24, 37)]; a.P('red', 25.6, 33, 31, 35.4, 36.4, 33, 36.4, 38.4, 31, 36, 25.6, 38.4, vol=1); belt(a, 48.6, 8, 'red', 'gold')
    def head(self, a, p): hairdo(a, 'hair'); face(a, p, 'skin', 'hair'); cheeks(a); a.S('hair', 18.6, 24, 17, 13, 24, 6, 33, 4, 38 + p.sway, -1, 41 + p.sway, 3, 45, 11, 44, 23, 40, 18, 34, 20, 30, 16, 25, 20, vol=3); a.l('hair', 4, 1.4, 24, 10, 32, 7.6)
    def offhand(self, a, p):
        a.S('navy', -11, -7, 0, -9, 11, -7, 10, -4.6, 0, -3, -10, -4.6, vol=1); a.P('navy', -7.6, -5, 7.6, -5, 6.4, 7, -6.4, 7, vol=2); a.R('red', -7, -3, 14, 3, vol=0); a.E(K, 0, -6.8, 7, 1.8, vol=0, ink=False)
        if p.pose == 'idle': [a.S('white', k * 2.4 - 1.6, -7, k * 3 - 1.4, -14, k * 3 + 1.4, -14, k * 2.4 + 1.6, -7, vol=1) for k in (-1, 1)]
        self.palm(a)
    def weapon(self, a, p):
        a.L('black', 2.8, 0, 6, 0, -16, vol=1); a.L('white', 2.8, 0, -14, 0, -18, vol=1)
        if p.pose in ('attack', 'skill') and p.f < 7: a.star(0, -21, 'glow', 2 + p.f % 2)
    def fx(self, a, p):
        f = p.f; X = X_(self)
        if p.cast != 2:
            if f < 4: [a.star(31 + (22 - f * 3) * math.cos(f + i * 1.26), 34 + (26 - f * 3) * math.sin(f + i * 1.26), 'glow', 1 + i % 2) for i in range(5)]
            puff(a, 31, 34, 24, (f - 2.4) / 5, 'lilac', 9); f in (5, 6) and [a.star(14 + i * 11, 8 + i % 2 * 44, 'glow', 2) for i in range(4)]
        if p.cast != 1: puff(a, X, 34, 24, (f - 2.4) / 5, 'lilac', 9); f in (5, 6) and [a.star(X - 17 + i * 11, 8 + i % 2 * 44, 'glow', 2) for i in range(4)]


class Illyuzionist(Jester):
    id, name, tier, skill = 's_shut_illyuzionist', 'Иллюзионист', 2, 'Двойник'; ghosts = 1; folk = True      # folk: есть вторая картинка без двойников, в бою игра ставит настоящих
    size = .91; sleeve = 'purp'; cuff = 'gold'; glove = 'white'; aw = 8; wlen = 25; swidth = 12; smear = 'aqua'; hand = (49, 42); wa = 12; off = (13, 48); cast = dict(hand=(44, 27), wa=0, off=(10, 38), lean=0, bob=0)
    look = 'Лиловый сюртук и зеркало в золотой раме. Отражение в нём живёт своей жизнью и охотно выходит погулять.'

    def legs(self, a, p): jlegs(a, p, 'suit', 'suit', 'purp', 'purp', w=7.4)
    def back(self, a, p): cape(a, p, 'purp', 15, 55, trim='sun')
    def body(self, a, p): motley(a, 'purp', 'navy', rhomb(4.8), 18, 35, 25, 31, 37, 31, 44, 35, 42, 49, 31, 52, 20, 49, vol=4); belt(a, 47, 11.4, 'gold', 'aqua'); a.S('sun', 25, 33, 31, 35, 37, 33, 34, 39, 31, 41, 28, 39, vol=1)
    def head(self, a, p): hairdo(a, 'hair'); face(a, p, 'skin', 'hair'); a.S('hair', 30, 30, 34, 28.4, 38, 29.8, 34, 30.4, vol=0, ink=False); tophat(a, 31, 16, 'suit', 'teal', 17, 9.6, 15.6, -3 + p.sway * .5, 'aqua')
    def glass(self, a, p): a.S('purp', -3, -20, 3, -20, 2.6, -26, -2.6, -26, vol=0, ink=False); a.E('skin', 0, -17.6, 2.8, 2.8, vol=0, ink=False, lift=1); a.tone(K, 0, -1, -18, 1, -18)
    def weapon(self, a, p): a.L('gold', 3, 0, 7, 0, -8, vol=1); a.E('gold', 0, -18, 8, 10, vol=2); a.E('teal', 0, -18, 5.8, 7.8, vol=0, ink=False); self.glass(a, p); a.l('white', 4, 1.4, -4, -20, -1.4, -24)
    def fx(self, a, p):
        f = p.f; n = self.ghosts; h = p.hand
        if f <= 4: [a.star(h[0] + 14 * math.cos(f + i * 1.57), h[1] - 18 + 14 * math.sin(f + i * 1.57), 'aqua', 1 + i % 2) for i in range(4)]; f in (2, 3) and burst(a, h[0], h[1] - 18, 13 + f * 3, 'aqua', 10, f * 9, 2)
        if f >= 2 and p.cast != 1:
            t = min(1, (f - 1) / 3); al = .75 if f < 8 else .45; a.use('fxback')
            for i in range(n): k = (1, -1, 1, -1)[i]; twin(a, self, 30 + k * 40 * t, 60, al); a.use('fx'); ring(a, 31 + k * 40 * t, 60, 15, 5, 'aqua', 3, 1.8); a.use('fxback')
            a.use('fx')


class Fantom(Illyuzionist):
    id, name, tier, skill = 's_shut_fantom', 'Фантом', 3, 'Два двойника'; ghosts = 2
    size = .93; sleeve = 'suit'; cuff = 'white'; glove = 'white'; aw = 8; wlen = 24; swidth = 7; smear = 'lilac'; hand = (49, 43); wa = 10; off = (13, 46); cast = dict(hand=(53, 26), wa=20, off=(8, 26), lean=0, bob=-1)
    look = 'Полумаска, белая манишка и плащ на алом шёлке. Их трое, и каждый уверяет, что настоящий именно он.'

    def legs(self, a, p): ulegs(a, p, 'suit', 'black', wide=6.4, w=7.6)
    def back(self, a, p):
        cape(a, p, 'suit', 19, 58, trim='wine'); s = p.sway * 1.6; a.S('red', 21, 36, 41, 36, 44 + s, 54, 36 + s, 57, 30 + s, 55, 22 + s, 57, 17 + s, 54, vol=3, ink=False)
        [a.S('suit', 31 + k * 6, 35, 31 + k * 16, 33, 31 + k * 19, 21, 31 + k * 14, 26, vol=2) for k in (-1, 1)]
    def body(self, a, p): a.S('suit', 19, 35, 25, 31, 37, 31, 43, 35, 41, 48, 31, 50.6, 21, 48, vol=3); a.P('white', 26, 32, 36, 32, 32.6, 48, 29.4, 48, vol=1); a.P('red', 26, 33, 31, 35, 36, 33, 36, 38, 31, 36, 26, 38, vol=1); [a.E('gold', 31, y, 1, 1, vol=0, ink=False) for y in (41, 45)]; belt(a, 48, 10, 'red', 'silver')
    def head(self, a, p):
        hairdo(a, 'coal'); face(a, p, 'pale' if 'pale' in M else 'skin', 'coal', evil=True); a.S('coal', 18, 23, 17.6, 12, 25, 6, 37, 6, 44, 12, 44, 23, 39, 16, 32, 19, 26, 15, vol=3); a.l('coal', 4, 1.6, 24, 9.6, 34, 8.6)
        m = a.at(look(p) * 1.9, 0); m.__enter__(); a.S('white', 32, 17, 41, 17, 43, 23, 41.6, 30, 36, 31, 33.4, 27, vol=2); p.hurt or a.S(K, 35, 22, 39, 21, 41, 23, 38, 25.4, 35.4, 24.8, vol=0, ink=False); p.hurt or p.blink or a.E('lilac', 38, 23.2, 1.3, 1.2, vol=0, ink=False, lift=1)
        m.__exit__(None, None, None)
    def weapon(self, a, p): a.L('black', 2.8, 0, 14, 0, -16, vol=1); a.L('silver', 3.4, 0, -13, 0, -17, vol=1); a.gem('lilac', 0, -20.6, 3.4); a.E('silver', 0, 14.6, 1.6, 1.6, vol=0)


class Mirazhi(Illyuzionist):
    id, name, tier, skill = 's_shut_master_mirazhey', 'Мастер миражей', 4, 'Мираж'; ghosts = 4
    size = .92; sleeve = 'teal'; cuff = 'gold'; glove = 'skin'; aw = 9; wlen = 25; swidth = 13; smear = 'aqua'; hand = (50, 41); wa = 8; off = (11, 42); offfree = False; cast = dict(hand=(54, 22), wa=6, off=(7, 24), lean=0, bob=-2)
    look = 'Тюрбан с рубином и пером, халат до пят, на посохе марево в хрустальном шаре. По его слову отряд множится, и врагу не сосчитать копий.'

    def legs(self, a, p): jlegs(a, p, 'sun', 'sun', 'red', 'red')
    def back(self, a, p): cape(a, p, 'plum', 18, 58, trim='gold')
    def body(self, a, p):
        s = p.sway - p.stride * 1.6; a.S('teal', 17, 35, 24, 31, 38, 31, 45, 35, 44, 46, 48 + s, 57, 31 + s, 59, 14 + s, 57, 18, 46, vol=4); a.P('sun', 27, 33, 35, 33, 35.6 + s * .5, 58, 26.4 + s * .5, 58, vol=2); a.l('gold', 3, 2.6, 14.4 + s, 56, 31 + s, 58, 47.6 + s, 56); [a.star(x, y, 'gold', 1) for x, y in ((21, 50), (41, 50), (22, 40), (40, 40))]; belt(a, 46, 12.4, 'red', 'gold', 4); ruff(a, 13, 34, 3.4)
        for k in (-1, 1): a.S('gold', 31 + k * 9, 35, 31 + k * 13, 29.6, 31 + k * 20, 31, 31 + k * 22, 37, 31 + k * 14, 38, vol=2)
    def head(self, a, p):
        face(a, p, 'tan', 'coal', evil=True); a.S('coal', 25, 29.6, 32, 28.4, 39.6, 29, 42, 26.6, 40, 31.4, 34, 31, 28, 32, 23, 28, vol=1); a.S('coal', 30, 33, 35, 32.6, 34 + p.sway * .5, 41, 32, 38, vol=1)
        a.S('white', 16, 19, 15, 9, 22, 1, 31, -3, 41, 1, 47, 9, 46, 19, 38, 15, 31, 17, 24, 16, vol=4); [a.l('white', 1, 1.5, *q) for q in ((18, 13, 27, 5, 36, 1), (44, 13, 36, 6, 27, 2), (22, 16, 31, 9, 41, 15))]; a.gem('ruby', 31, 10, 3); feather(a, 32, 7, 66, 'aqua', .62, p.sway); a.E('gold', 31, 6, 1.6, 1.6, vol=0)
    def offhand(self, a, p):
        b = math.sin(p.t * 6.28); a.S('gold', -8, -5, -3, -8, 4, -8, 7, -10, 9, -8, 6, -4, 2, -2, -5, -2, vol=2); a.L('gold', 1.8, -8, -6, -11, -8, -9, -10, vol=0); a.E('gold', 0, -9.4, 1.6, 1.6, vol=0); a.S('aqua', 8, -10, 10 + b, -14, 7 + b, -18, 11 + b, -22, 12, -16, 11, -11, vol=1, ink=False); self.palm(a)
    def weapon(self, a, p): a.L('gold', 3, 0, 17, 0, -12, vol=1); a.L('red', 3, 0, 4, 0, 8, vol=0); [a.S('gold', k, -11, k * 7, -14, k * 8, -21, k * 5, -26, k * 5, -20, k * 3, -16, vol=1) for k in (-1, 1)]; a.E('aqua', 0, -20.6, 5.4, 5.4, vol=2); a.S('sun', -4.6, -18.6, 0, -20, 4.6, -18.6, 2.6, -16, -2.6, -16, vol=0, ink=False); a.tone('white', 4, -2, -23, -1, -24)
    def fx(self, a, p):
        f = p.f; t = min(1, max(0, (f - 1) / 3)); al = .7 if f < 8 else .4; a.use('fxback')
        if f >= 2 and p.cast != 1: [twin(a, self, 30 + k * r * t, 60 + y * t, al * (1 if r < 40 else .65)) for k, r, y in ((1, 50, -14), (-1, 50, -14), (1, 34, 4), (-1, 34, 4))]
        a.use('fx')
        for i in range(5):                                                      # марево дрожит слоями
            y = 58 - i * 15 + 2 * math.sin(f + i); w = (34 + i % 2 * 18) * t
            if f >= 1 and w > 6: pts = [v for j in range(9) for v in (31 - w + j * w / 4, y + 2 * math.sin(f * 1.5 + j * 1.7 + i))]; a.l('sun' if i % 2 else 'aqua', 3, 1.5, *pts[:6]); a.l('sun' if i % 2 else 'aqua', 3, 1.5, *pts[-6:])
        ring(a, 31, 60, 24 + 40 * t, 7 + 8 * t, 'aqua', 3, 2.2)


class Naperstochnik(Jester):
    id, name, tier, skill = 's_shut_naperstochnik', 'Напёрсточник', 3, 'Кручу-верчу'
    size = .92; sleeve = 'white'; sleeve_r = 'white'; cuff = 'red'; aw = 7.6; wlen = 14; swidth = 10; smear = 'rose'; hand = (49, 38); wa = 10; off = (13, 46); offfree = False; cast = dict(hand=(44, 32), wa=0, off=(17, 34), lean=2, bob=1)
    look = 'Лоток на ремнях, три красных стаканчика и быстрые пальцы. Где шарик? А где ваш лучник? Вот и враги не знают.'

    def legs(self, a, p): ulegs(a, p, 'grey', 'black', wide=6, w=7)
    def body(self, a, p):
        motley(a, 'white', 'red', stripe(3), 19, 35, 25, 31, 37, 31, 43, 35, 41, 48, 31, 50, 21, 48); [a.S('brown', 31 + k * 4, 32, 31 + k * 10, 32.6, 31 + k * 11, 47, 31 + k * 5, 47, vol=2) for k in (-1, 1)]; a.L('leath', 2, 23, 33, 17, 47, vol=0); a.L('leath', 2, 39, 33, 45, 47, vol=0)
        a.P('wood', 14, 46, 48, 46, 47, 55, 15, 55, vol=2); a.L('wood', 3, 13, 46, 49, 46, vol=1); a.l('wood', 1, 1, 16, 51, 46, 51)
        if p.pose != 'skill': [self.cup(a, x, 45) for x in ((22, 40) if p.pose == 'attack' else (22, 31, 40))]
    def cup(self, a, x, y, s=1, q=0):
        with a.at(x, y, q, s): a.P('red', -4, 0, -2.8, -8, 2.8, -8, 4, 0, vol=2); a.l('gold', 3, 1.4, -3.8, -1, 3.8, -1)
    def head(self, a, p): hairdo(a, 'hair'); face(a, p, 'skin', 'hair', evil=True); a.S('hair', 28, 29.8, 34, 28.2, 39.6, 29.4, 34, 30.8, vol=0, ink=False); a.S('grey', 15, 18, 17, 9, 26, 4, 38, 5, 46, 11, 49, 18, 40, 17, 31, 14.6, 23, 17, vol=3); a.S('grey', 36, 15, 46, 13.6, 52, 18, 44, 20, 37, 18, vol=1); a.E('grey', 31, 4.6, 1.8, 1.4, vol=0)
    def weapon(self, a, p): self.cup(a, 0, 0, 1.55); a.star(0, -15, 'glow', 1)
    def fx(self, a, p):
        f = p.f
        for i in range(3):                                                      # три стаканчика меняются местами
            q = (f / 9 * 2 + i / 3) * 6.283 if f < 8 else i / 3 * 6.283; x = 31 + 25 * math.cos(q); y = 2 + 9 * math.sin(q); self.cup(a, x, y + 6, 1.7 if math.sin(q) > 0 else 1.4, 10 * math.cos(q))
        [ring(a, 31, 4, 36, 14, 'glow', 3, 1.6, (f * 50 + i * 120, f * 50 + i * 120 + 70)) for i in range(3)] if f < 8 else [a.star(12 + i * 19, 16, 'glow', 2) for i in range(3)]
        if f < 7:
            for i in range(3):
                q = f * .9 + i * 2.094; u, v = math.cos(q), math.sin(q); X, Y = 31 + 56 * u, 58 + 15 * v; a.P('sun', X - v * 6, Y + u * 3, X + v * 1 + u * 5, Y - u * 1 + v * 2, X + v * 8 - u * 2, Y - u * 5, vol=0); a.l('sun', 3, 2, *[w for j in range(4) for w in (31 + 56 * math.cos(q + .15 + j * .16), 58 + 15 * math.sin(q + .15 + j * .16))])


# ================================================================== линия «Жонглёр»: бросают с трёх клеток
class Thrower(Jester): kind = 'throw'; muzzle = 0; alen = 14; far = (2,); sk = 'shot'


class Zhonglyor(Thrower):
    id, name, tier, skill = 's_shut_zhonglyor', 'Жонглёр', 2, 'Бросок ножа'
    size = .9; sleeve = 'red'; sleeve_r = 'sun'; aw = 7.4; wlen = 18; alen = 20; smear = 'white'; hand = (49, 38); wa = 14; off = (12, 38); offfree = False
    look = 'Красно-жёлтый от рога до башмаков. Две булавы в воздухе, третья уже летит вам в лоб. А под рубахой припрятан нож.'

    def legs(self, a, p): jlegs(a, p, 'red', 'sun', 'red', 'sun')
    def body(self, a, p): motley(a, 'red', 'sun', rhomb(4.4), 19, 35, 25, 31, 37, 31, 43, 35, 41, 48, 31, 50.4, 21, 48); a.L('sun', 3, 21, 47.6, 31, 49, 41, 47.6, vol=1)
    def head(self, a, p): hood(a, p, 'red', 'sun', 1); face(a, p, 'skin', 'ginger'); cheeks(a); fringe(a, 'ginger'); grin(a, p); teeth(a, 'sun', 'red', 37, 11, 5)
    def offhand(self, a, p):
        with a.at(0, 0, -14): pin(a, -6)
        self.palm(a)
    def weapon(self, a, p): kunai(a, -3, 1.05) if p.pose == 'skill' else pin(a, -6, 1.06)
    def arrow(self, a, y0, y1=None): pin(a, y0 + 13, 1.06)
    def fx(self, a, p):
        X = X_(self); f = p.f - 7
        if p.cast != 2 and 2 <= p.f <= 4: a.star(p.hand[0] + 6, p.hand[1] - 14, 'white', 2 + p.f % 2)
        send(a, p, self, lambda a, y: (kunai(a, y + 15, 1.15), [a.l('white', 3, 1.4, k * 3, y + 26, k * 3, y + 36) for k in (-1, 0, 1)]))
        if p.cast != 1 and f >= 0: burst(a, X, 35, (15, 20, 24)[f], 'white', 8, f * 14, (2.6, 1.8, 1)[f]); a.l('ruby', 3, 3 - f, X - 11, 25, X + 10, 45); f < 2 and a.l('white', 4, 1.4, X - 13, 23, X + 12, 47)


class Klinkov(Thrower):
    id, name, tier, skill = 's_shut_zhonglyor_klinkov', 'Жонглёр клинков', 3, 'Веер ножей'; spread_ = (-13, 0, 13)
    size = .92; sleeve = 'skin'; cuff = 'leath'; aw = 7.6; wlen = 16; alen = 20; smear = 'silver'; hand = (49, 42); wa = 18; off = (12, 40); offfree = False
    look = 'Тугой узел волос, шрамы от собственной учёбы, между пальцами веер ножей. Бросает три сразу, и все три в разные цели.'

    def legs(self, a, p): ulegs(a, p, 'navy', 'black', wide=6.6, w=7.6)
    def body(self, a, p): a.S('skin', 19, 35, 25, 31, 37, 31, 43, 35, 41, 47, 31, 49, 21, 47, vol=3); [a.S('red', 31 + k * 3.6, 32, 31 + k * 9, 31.6, 31 + k * 12, 35, 31 + k * 10.6, 47, 31 + k * 3.6, 47, vol=2) for k in (-1, 1)]; [a.l('gold', 3, 1.5, 31 + k * 4, 33, 31 + k * 4, 46) for k in (-1, 1)]; belt(a, 47.6, 11, 'red', 'gold', 4); [a.L('steel', 1.8, x, 49, x + 1, 54, vol=0) for x in (23, 26, 38)]
    def head(self, a, p): a.E('coal', 32, 1.6, 5, 4.6, vol=2); a.L('red', 2.4, 28, 5.6, 36, 5.6, vol=0); hairdo(a, 'coal'); face(a, p, 'skin', 'coal', evil=True); a.S('coal', 18, 24, 17.6, 12, 25, 5.4, 38, 5.4, 44.6, 12, 44, 23, 41, 16.6, 31, 14.6, 22, 17, vol=3); a.l('coal', 4, 1.4, 24, 9, 33, 7.4); a.l('skin', 1, 1.2, 25, 27, 28, 30)
    def offhand(self, a, p):
        for q in (-34, 0, 34):
            with a.at(0, 0, q): kunai(a, -4, .86)
        self.palm(a)
    def weapon(self, a, p): kunai(a, -3, 1.05)
    def arrow(self, a, y0, y1=None): kunai(a, y0 + 14, 1.02)
    def fx(self, a, p):
        X = X_(self); f = p.f - 7
        if p.cast != 2 and 1 <= p.f <= 4:
            for q in self.spread_:
                with a.at(*p.hand, p.wa + q * 1.6): kunai(a, -5, 1); a.star(0, -22, 'white', 1 + p.f % 2)
        send(a, p, self, lambda a, y: kunai(a, y + 14, 1.1))
        if p.cast != 1 and f >= 0: burst(a, X, 35, (13, 18, 22)[f], 'silver', 9, f * 14, (2.4, 1.7, 1)[f]); a.l('white', 4, 2.4 - f * .6, X - 12, 24, X + 11, 46); a.l('ruby', 3, 2.2 - f * .5, X - 10, 44, X + 11, 28)


class Shtorm(Klinkov):
    id, name, tier, skill = 's_shut_shtorm_klinkov', 'Шторм клинков', 4, 'Шторм клинков'; sk = 'cast'; far = ()
    size = .92; cuff = 'gold'; aw = 8.4; smear = 'silver'; hand = (51, 40); off = (11, 40); cast = dict(hand=(52, 24), wa=10, off=(9, 24), lean=0, bob=-3)
    look = 'Вокруг него сами собой кружат клинки, и ни один не задел своего. Стоит ему развести руки, как сталь летит на все шесть сторон.'

    def body(self, a, p):
        Klinkov.body(self, a, p); a.P('gold', 27.6, 34, 34.4, 34, 33, 46, 29, 46, vol=2); a.gem('ruby', 31, 39, 2.2)
        for k in (-1, 1): a.S('gold', 31 + k * 8, 35, 31 + k * 11, 28.6, 31 + k * 19, 29.6, 31 + k * 22, 37, 31 + k * 13, 38, vol=2); a.P('steel', 31 + k * 13, 29, 31 + k * 18, 30, 31 + k * 20, 22, vol=1)
    def back(self, a, p): s = p.sway * 1.6; [a.S('red', 29 - i * 3, 46, 33 - i * 3, 46, 30 - i * 8 + s, 60 - i * 2, 25 - i * 8 + s, 58 - i * 3, vol=2) for i in (0, 1)]
    def head(self, a, p):
        s = p.sway * 1.4 - p.stride * 2; [a.S('red', 20, 14 + i * 2, 12, 12 + i * 5, 5 + s, 16 + i * 6, 4 + s, 19 + i * 6, 12, 17 + i * 4, 20, 18, vol=1) for i in (1, 0)]
        Klinkov.head(self, a, p); a.L('red', 4, 18, 17.6, 24, 14.6, 31, 13.4, 38, 14, 44.4, 17, vol=1); a.gem('gold', 31, 13.4, 2.4); a.l('steel', 4, 1.6, 26, -1, 38, 3)
    def wind(self, k):
        """обе руки вверх, ножи встают веером за спиной, руки вперёд, и весь веер летит во врага"""
        f = k['f']; x, y = d(k['th'])
        if f in (1, 2, 3): e = (0, .7, 1, 1)[f]; k.update(hand=(50 - x * 3, 40 - 18 * e), off=(12 - x * 3, 40 - 18 * e), wa=k['th'] - 20 * (1 if x > 0 else -1), lean=-6 * x * e, bob=2 * e, dy=0, dx=-2 * x, behind=False)
        if f in (4, 5): k.update(hand=(41 + x * 15, 38 + y * 13), off=(13 - x * 3, 44), lean=9 * x, dx=5 * x, dy=3 * max(0, y), away=k['th'] < 0)
        if f in (3, 4, 5): k['mouth'] = 1
    def offhand(self, a, p): self.palm(a) if p.pose == 'attack' and 4 <= p.f <= 6 else Klinkov.offhand(self, a, p)
    def aura(self, a, p):
        f = getattr(p, 'f', 0)
        if p.pose == 'attack' and 1 <= f <= 6:
            if f > 3: return                                                    # веер уже в полёте, его рисует игра
            u, v = d(p.th); e = (0, .55, .9, 1)[f]
            for i in range(7):
                o = (i - 3) * 9.5 * e; b = 9 * e + abs(i - 3) * 2; a.use('fxback' if abs(i - 3) < 2 else 'fxfront')
                with a.at(30 - u * b - v * o, 32 - v * b + u * o, p.th): kunai(a, 4, .9); f == 3 and a.l('white', 4, 1.3, 0, 12, 0, 18)
            a.use('fxback'); return
        for i in range(6):                                                      # за цикл каждый клинок доходит до места следующего: круг без рывка
            q = 6.283 * (p.t + i) / 6; z = math.sin(q); a.use('fxfront' if z > 0 else 'fxback')
            with a.at(31 + 28 * math.cos(q), 40 + 11 * z, 90 + 60 * math.cos(q) * (-1 if z < 0 else 1) + (180 if z > 0 else 0)): kunai(a, 4, .66)
        a.use('fxback')
    def fx(self, a, p):
        f = p.f; t = min(1, f / 3); n = 12
        if f < 4:
            for i in range(n):
                q = i * 30 + f * 40; u, v = d(q); r = 14 + 14 * t
                with a.at(31 + u * r, 34 + v * r, q): kunai(a, -2, .9)
        else:
            g = f - 4
            for r, w in ((26 + g * 9, 2.6), (18 + g * 7, 1.6)): g < 4 and ring(a, 31, 36, r, r * .8, 'silver', 4, max(1, w - g * .4))
            g < 3 and burst(a, 31, 34, 26 + g * 10, 'white', 12, f * 11, 2.4 - g * .5)


class Ogneglotatel(Thrower):
    id, name, tier, skill = 's_shut_ogneglotatel', 'Огнеглотатель', 3, 'Огненный плевок'
    size = .92; sleeve = 'skin'; cuff = 'red'; aw = 8; wlen = 18; alen = 15; smear = 'flame'; hand = (49, 40); wa = 12; off = (13, 48)
    look = 'Пьёт керосин, закусывает факелом. Щёки надуты, усы подпалены, сапоги держит подальше от собственного рта.'

    def legs(self, a, p): jlegs(a, p, 'ginger', 'ginger', 'red', 'red', w=8.6)
    def body(self, a, p): a.S('skin', 18, 35, 24, 31, 38, 31, 44, 35, 43, 46, 31, 50, 19, 46, vol=4); a.l('skin', 1, 1.3, 23, 39.6, 29, 41); a.l('skin', 1, 1.3, 33, 41, 39, 39.6); a.tone('skin', 0, 31, 45); a.S('red', 20, 45, 42, 45, 43, 50, 31, 52, 19, 50, vol=2); a.S('red', 20, 48, 24, 49, 20 + p.sway, 58, 16 + p.sway, 56, vol=1); a.l('ember_', 3, 1.4, 36, 34, 40, 38, 37, 41)
    def head(self, a, p):
        q = p.pose == 'skill' and p.f in (2, 3, 4) or p.pose == 'attack' and p.f in (2, 3); a.S('hair', 19, 30, 19, 18, 31, 14, 43, 18, 43, 28, 40, 22, 23, 22, vol=2); face(a, p, 'skin', 'coal', smile=0)
        if q: a.E('skin', 26, 30, 4.4, 4, vol=2, ink=False); a.E('skin', 39, 29.6, 4.6, 4, vol=2); a.E('ruby', 36, 31, 1.6, 1.4, vol=0, ink=False)
        else: a.S('coal', 25, 30, 33, 27.8, 41, 29.6, 43, 27, 40, 32, 33, 30.6, 27, 32, 22, 28, vol=1)
        s = p.sway * 1.3 - p.stride; a.S('red', 18, 18, 19, 8, 28, 3, 38, 5, 44, 12, 44.4, 18.6, 31, 15, vol=3); a.S('red', 20, 12, 12, 13, 9 + s, 20, 11 + s, 25, 15, 19, 20, 18, vol=1); a.L('sun', 3, 18, 19, 31, 15.4, 44.4, 18.6, vol=1); a.gem('gold', 31, 15, 1.8)
    def weapon(self, a, p):
        """факел; когда дует, огонь бьёт изо рта сквозь него. Рот в точке (0, -15), враг в другую сторону, вниз по y"""
        j = self.stage(p.pose, p.f); a.L('wood', 3, 0, 8, 0, -9, vol=1); a.L('coal', 4.6, 0, -8, 0, -12, vol=1)
        if j in (4, 5):
            for m, w in ((0, 9.5), (1, 6.5), (2, 3)): a.S('flame', 0, -17, w * .45, -10, w, 4, w * .8, 15 - m * 3, 0, 20 - m * 4, -w * .8, 14 - m * 3, -w, 4, -w * .45, -10, vol=0, ink=False, lift=m)
        else: flames(a, 0, -14, 1.05 if j not in (2, 3) else .8, 'flame', p.t, 4)
    @staticmethod
    def stage(pose, f): return f if pose == 'attack' else (0, 1, 2, 3, 3, 4, 5, 5, 6, 7)[f] if pose == 'skill' else -1
    def breathe(self, k):
        """поднёс факел ко рту, набрал воздуха, выдул огонь во врага"""
        j = self.stage(k['pose'], k['f']); th = k['th']; x, y = d(th); e = (.25, .7, 1, 1, 1, 1, .5, 0)[j]; k['gone'] = False; w = th + 180
        while w - self.wa > 180: w -= 360
        while w - self.wa < -180: w += 360
        r = 15 + (3 if j in (4, 5) else 0); h = (37 + x * r, 31 + y * r); k.update(hand=(self.hand[0] + (h[0] - self.hand[0]) * e, self.hand[1] + (h[1] - self.hand[1]) * e), wa=self.wa + (w - self.wa) * e, off=self.off, smear=None, behind=False, away=False, headx=0, mouth=int(j in (4, 5)))
        k.update(lean=(-3, -5, -8, -9, 9, 7, 3, 0)[j] * x, dx=(0, -1, -2, -3, 4, 3, 1, 0)[j] * x, bob=(0, .5, 1, 1.6, .5, .5, 0, 0)[j])
        if 'aim' in k: k['aim'] = (h, th)
    def wind(self, k): self.breathe(k)
    def arrow(self, a, y0, y1=None): L = 15; a.S('flame', 0, y0, 4.8, y0 + 5, 3, y0 + 10, 1, y0 + L, -1, y0 + L, -3, y0 + 10, -4.8, y0 + 5, vol=1, ink=False); a.E('white', 0, y0 + 5, 2, 2.6, vol=0, ink=False, lift=2)
    def tweak(self, k): self.breathe(k)
    def fx(self, a, p):
        X = X_(self); f = p.f - 7
        def gob(a, y):
            for w, t in ((15, 0), (10, 1), (5, 2)): a.S('flame', 0, y + 2 + t * 4, w, y + 8 + t * 3, w * .9, y + 18, w * .4, y + 38 - t * 7, -w * .4, y + 38 - t * 7, -w * .9, y + 18, -w, y + 8 + t * 3, vol=0, ink=False, lift=t)
        if p.cast != 2 and 2 <= p.f <= 4: [a.l('white', 3, 1.4, 40 + d(q)[0] * (24 - p.f * 3), 31 + d(q)[1] * (24 - p.f * 3), 40 + d(q)[0] * (17 - p.f * 3), 31 + d(q)[1] * (17 - p.f * 3)) for q in (-30, 10, 170, 215)]      # втягивает воздух
        send(a, p, self, gob)
        if p.cast != 1 and f >= 0: burst(a, X, 36, (18, 25, 30)[f], 'flame', 11, f * 13, (3.4, 2.4, 1.3)[f]); a.E('flame', X, 38, 13 - f * 3, 14 - f * 3, vol=0, ink=False, lift=1); f < 2 and a.E('white', X, 38, 6 - f * 2, 7 - f * 2, vol=0, ink=False, lift=2); flames(a, X, 58, 1.7, 'flame', p.f / 4, 5)


def rocket(a, y, s=1):
    """ракета, нос в y"""
    with a.at(0, y, 0, s): a.L('wood', 1.6, 2.6, 6, 2.6, 21, vol=0); a.R('red', -3.6, 5, 7.2, 10, vol=2); a.l('white', 4, 1.6, -3, 12, 3, 8); a.P('gold', -4.6, 5, 0, -1, 4.6, 5, vol=1)


def salute(a, x, y, r, mat, f, n=10):
    """цветок салюта"""
    for i in range(n):
        u, v = d(i * 360 / n + f * 6)
        for j, t in ((.55, 3), (.8, 3), (1, 4)): a.E(mat, x + u * r * j, y + v * r * j, 2.2 * (1.2 - j * .4), 2.2 * (1.2 - j * .4), vol=0, ink=False, lift=t - 2)
    f % 2 and [a.star(x + d(i * 360 / n + 18)[0] * r, y + d(i * 360 / n + 18)[1] * r, 'white', 1) for i in range(n)]


class Feyerverker(Ogneglotatel):
    id, name, tier, skill = 's_shut_feyerverker', 'Фейерверкер', 4, 'Салют'
    size = .93; sleeve = 'navy'; cuff = 'red'; glove = 'white'; aw = 8.8; wlen = 18; alen = 22; smear = 'flame'; hand = (51, 40); wa = 8; off = (11, 43); offfree = False
    look = 'Широкая шляпа, прожжённая в трёх местах, полная перевязь ракет и фитиль наготове. Любит, когда громко и красиво.'

    def legs(self, a, p): ulegs(a, p, 'suit', 'brown', wide=6.6, w=8, cuff='sun')
    def back(self, a, p):
        for i, (x, q) in enumerate(((17, -16), (23, -7), (41, 12))):
            with a.at(x, 30, q): rocket(a, -20, 1)
        cape(a, p, 'navy', 18, 57, trim='gold')
    def body(self, a, p):
        coat(a, p, 'navy', w=15, hem=56, trim='gold', open_=1.4); a.S('red', 26, 33, 31, 35.6, 37, 33, 35, 38, 31, 39.6, 28, 38, vol=1); a.L('leath', 4.4, 20, 34, 41, 48, vol=1)
        for i, m in enumerate(('red', 'sun', 'aqua', 'red')): x = 22.6 + i * 5; a.L(m, 2.6, x + 1, 32.6 + i * 3.4, x - 1, 37.6 + i * 3.4, vol=1)
        belt(a, 48, 11.6, 'leath', 'gold', 4)
    def head(self, a, p):
        face(a, p, 'skin', 'silver', evil=True); a.S('silver', 20, 21, 23, 22, 23, 29, 20, 28, vol=1); a.S('silver', 24, 30, 33, 27.6, 42, 29.6, 45 + p.sway * .4, 26.6, 42, 32.6, 34, 31, 27, 32.6, 20 + p.sway * .4, 29, vol=1); a.S('silver', 31, 33, 35, 33, 33, 40, vol=1)
        s = p.sway; a.S('suit', 8, 18, 18, 14, 22, 5, 33, 0, 42, 5, 45, 13, 56, 17, 46, 20.4, 31, 18, 17, 21, vol=4); a.L('gold', 2.4, 10, 18.6, 20, 18.6, 31, 17, 43, 19, 54, 17.6, vol=0); a.L('red', 3, 20.6, 11.6, 31, 9.4, 43.4, 11, vol=0); a.S('red', 24, 7, 16, -2, 6 + s, -3, 2 + s, 1, 9 + s, 3, 15, 5, 21, 12, vol=2); a.E('flame', 3 + s, 0, 2.4, 2.4, vol=1); [a.S(K, x, y, x + 2.6, y - 1, x + 2, y + 2, vol=0, ink=False) for x, y in ((38, 6), (49, 17))]
    def offhand(self, a, p): a.L('wood', 2.4, 0, 6, 0, -8, vol=1); a.E('flame', 0, -10, 2.6, 2.8, vol=1); a.tone('white', 4, 0, -11); a.star(-1, -15 + p.sway, 'glow', 1); self.palm(a)
    def weapon(self, a, p): rocket(a, -17, 1.2)
    def wind(self, k): pass
    def tweak(self, k): pass
    def arrow(self, a, y0, y1=None): rocket(a, y0, 1); flames(a, 0, y0 + 18, .5, 'flame', 0, 3)
    def fx(self, a, p):
        X = X_(self); f = p.f - 7
        if p.cast != 2 and p.f <= 4: a.star(p.hand[0] + 2, p.hand[1] + 8, 'glow', 2 + p.f % 2); [a.star(p.hand[0] - 3 + i * 4, p.hand[1] + 13 + (p.f + i) % 3 * 3, 'flame', 1) for i in range(3)]
        def three(a, y):
            for i in (-1, 1, 0):
                with a.at(i * 9, abs(i) * 7, i * 5): rocket(a, y, 1.15); flames(a, 0, y + 24, .8, 'flame', p.f / 3 + i, 3)
        send(a, p, self, three)
        if p.cast != 1 and f >= 0:
            for x, y, m, k in ((0, 26, 'ruby', 1.25), (-34, 8, 'aqua', .9), (34, 10, 'glow', .9), (-24, 50, 'viol', .8), (26, 52, 'lime', .8)): salute(a, X + x, y, (12, 19, 24)[f] * k, m, f, 10 if k > 1 else 8)
            f == 0 and (a.E('white', X, 32, 13, 13, vol=0, ink=False, lift=2), burst(a, X, 32, 30, 'glow', 14, 5, 3)); flames(a, X, 60, 1.3, 'flame', f / 3, 5)


# ================================================================== линия «Карманник»
def reach(u, k, key, wkey=None):
    """умение вплотную: рука тянется прямо к врагу, в какой бы стороне он ни стоял"""
    if k['pose'] != 'skill' or 'th' not in k: return
    x, y = d(k['th']); e = (0, .1, .2, .3, .7, 1, 1, .9, .45, 0)[k['f']]; h = getattr(u, key); k.update(hand=u.hand, wa=u.wa, off=u.off, smear=None, behind=False, away=False)
    k[key] = (h[0] + (33 + x * 19 - h[0]) * e, h[1] + (41 + y * 17 - h[1]) * e)
    if wkey: k[wkey] = u.wa + (k['th'] - u.wa) * e


class Karmannik(Jester):
    id, name, tier, skill = 's_shut_karmannik', 'Карманник', 1, 'Ловкие руки'; sk = 'blow'; far = (1,); land = 5
    kind = 'thrust'; size = .89; sleeve = 'brown'; aw = 7; wlen = 17; smear = 'silver'; hand = (47, 44); wa = 34; off = (13, 47); offfree = False
    look = 'Кепка на глазах, куртка с десятком потайных карманов. Пока вы смотрите на нож, другая рука уже у вас за пазухой.'

    def legs(self, a, p): ulegs(a, p, 'grey', 'black', wide=6, w=6.6)
    def body(self, a, p): a.P('white', 27, 32, 35, 32, 34, 48, 28, 48, vol=1); coat(a, p, 'brown', w=12.6, hem=54, open_=3, trim='tan'); [a.R('dfur', x, y, 5, 4, vol=0) for x, y in ((21, 47), (37, 47))]; a.S('red', 24, 33, 31, 35.6, 38, 33, 36, 37, 32, 39, 34 + p.sway, 45, 30 + p.sway, 44, 29, 38, 26, 37, vol=1); belt(a, 46, 6, 'leath', 'silver')
    def head(self, a, p): hairdo(a, 'ginger'); face(a, p, 'skin', 'ginger', wink=p.t > .9); cheeks(a); fringe(a, 'ginger', 1); a.S('grey', 15, 17, 16, 8, 25, 3.6, 37, 4, 45, 9, 48, 16, 39, 16, 31, 13.6, 23, 16.6, vol=3); a.S('grey', 36, 14, 45, 12.6, 51, 17.6, 43, 19, 36, 17, vol=1); [a.l('grey', 1, 1, x, 7, x + 1, 13) for x in (24, 31, 38)]
    def offhand(self, a, p): pouch(a, 0, 4, .9, 'purp'); self.palm(a)
    def weapon(self, a, p): blade(a, 'steel', 17, 2.1, 'dgold', 'leath', gw=3.8)
    def fx(self, a, p):
        f = p.f - 5; X = 30 + 62 / self.size
        if p.cast != 1 and f >= 0: f < 2 and burst(a, X - 6, 34, 13 + f * 6, 'glow', 9, f * 14, 2.2 - f * .7); coins(a, X, f, 8, (X - 46, 34)); f < 3 and a.l('ruby', 3, 2.4 - f * .6, X - 12, 28, X + 4, 40)
        if p.cast != 2 and p.f >= 7: [a.star(p.off[0] - 4 + i * 6, p.off[1] - 8 - i % 2 * 5, 'glow', 1 + i % 2) for i in range(3)]


class Plut(Jester):
    id, name, tier, skill = 's_shut_plut', 'Плут', 2, 'Украсть усиление'; far = (2,); land = 4
    kind = 'thrust'; size = .91; sleeve = 'purp'; cuff = 'sun'; aw = 7.6; wlen = 20; smear = 'viol'; hand = (47, 44); wa = 34; off = (13, 47); cast = dict(hand=(44, 48), wa=70, off=(40, 26), lean=4, bob=0)
    look = 'Полумаска, шляпа с пером и улыбка честного человека. Поманит пальцем, и чужой щит сам прыгает к нему в ладонь.'

    def legs(self, a, p): ulegs(a, p, 'suit', 'black', wide=6, w=7, cuff='purp')
    def back(self, a, p): cape(a, p, 'plum', 14, 52, trim='viol')
    def body(self, a, p): a.S('purp', 19, 35, 25, 31, 37, 31, 43, 35, 41, 48, 31, 51, 21, 48, vol=3); a.P('sun', 27, 32, 35, 32, 33.6, 47, 28.6, 47, vol=2); [a.tone('purp', 1, 31, y) for y in (37, 41, 45)]; belt(a, 47, 11, 'suit', 'gold'); a.S('white', 25, 32.6, 31, 35, 37, 32.6, 35, 38, 31, 36.6, 27, 38, vol=1)
    def head(self, a, p):
        hairdo(a, 'hair'); face(a, p, 'skin', 'hair'); grin(a, p, -1.4)
        a.S('suit', 20.6, 20, 31, 21, 42.4, 19, 42.4, 26, 37, 28, 32.4, 25.4, 27, 28.4, 21, 26, vol=1)
        for x in (26, 36): a.flat('white' if not (p.hurt or p.blink) else 'suit', 4 if not (p.hurt or p.blink) else 1, x, 22, x + 4, 22.4, x + 3.6, 25.4, x, 25.4); p.hurt or p.blink or a.tone(K, 0, x + 2, 23, x + 2, 24)
        a.S('purp', 12, 19, 20, 14, 21, 6, 30, 2.6, 41, 5, 43, 13, 51, 16, 44, 20, 31, 16.4, 20, 19.6, vol=3); a.L('sun', 2.8, 20.6, 13, 31, 10.6, 43, 12.4, vol=0); feather(a, 40, 10, 78, 'red', .8, p.sway)
    def weapon(self, a, p): blade(a, 'steel', 20, 2.2, 'gold', 'purp', gw=4.4, pommel='viol')
    def fx(self, a, p):
        X = X_(self); f = p.f
        if p.cast != 1:
            if f < 5: s = 1 + .08 * (f % 2); ring(a, X, 34, 20 * s, 26 * s, 'aqua', 3, 2.2); shieldsign(a, X, 28 - f, .8 * s, 0, 'aqua')
            else: t = (f - 4) / 4; t < 1 and (shieldsign(a, X - 46 * t, 24 - 14 * math.sin(3.14 * t), .8 * (1 - t * .3), 0, 'aqua'), [a.l('aqua', 3, 1.8, X - 46 * t + 10 + i * 6, 22 + i * 3 - 14 * math.sin(3.14 * t), X - 46 * t + 18 + i * 6, 22 + i * 3 - 10 * math.sin(3.14 * t)) for i in range(2)]); f < 8 and shards(a, X, 34, (f - 4.6) / 4, 'aqua', 6)
        if p.cast != 2:
            h = p.off
            if 1 <= f <= 6: [ring(a, h[0] + 6, h[1], 5 + (f + i * 2) % 5 * 3, 5 + (f + i * 2) % 5 * 3, 'viol', 3, 1.6, (30, 150)) for i in range(2)]
            if f >= 7: shieldsign(a, h[0] + 2, h[1] - 12, .6, 0, 'aqua'); burst(a, h[0] + 2, h[1] - 12, 12 + (f - 7) * 3, 'aqua', 8, f * 11, 1.6)


class Shuler(Jester):
    id, name, tier, skill = 's_shut_shuler', 'Шулер', 3, 'Краплёная карта'; far = (2,); land = 4; big = 1
    size = .92; sleeve = 'white'; cuff = 'black'; aw = 8; wlen = 17; swidth = 12; smear = 'white'; hand = (49, 41); wa = 10; off = (13, 48); cast = dict(hand=(55, 30), wa=60, off=(10, 42), lean=4, bob=0)
    look = 'Зелёный козырёк, красный жилет, в рукаве всегда на одну карту больше. Сдаёт так, что враг ходит последним.'

    def legs(self, a, p): ulegs(a, p, 'suit', 'black', wide=6, w=7.4)
    def body(self, a, p): a.S('white', 18, 35, 25, 31, 37, 31, 44, 35, 42, 48, 31, 50, 20, 48, vol=3); [a.S('red', 31 + k * 2.4, 40, 31 + k * 7, 32, 31 + k * 11, 34, 31 + k * 10.6, 48, 31 + k * 4, 51, 31 + k * .4, 46, vol=2) for k in (-1, 1)]; a.P('coal', 27, 33, 31, 35, 35, 33, 35, 37.6, 31, 36, 27, 37.6, vol=0); [a.E('gold', 31, y, 1, 1, vol=0, ink=False) for y in (43, 46)]; chain(a, 34, 46, 40, 44)
    def head(self, a, p):
        hairdo(a, 'hair'); face(a, p, 'skin', 'hair', evil=True); a.S('hair', 28, 29.6, 34, 28, 40, 29.4, 34, 30.6, vol=0, ink=False); a.S('hair', 18.6, 20, 18, 10, 26, 5, 37, 5, 44, 11, 44, 20, 31, 15, vol=3)
        a.L('black', 2.6, 18, 15, 31, 12, 44, 15, vol=0); a.S('emer', 17, 19, 24, 14.4, 33, 13, 43, 14.4, 50, 20.6, 41, 20, 31, 17.6, 23, 20, vol=2); a.l('emer', 4, 1.4, 25, 16, 38, 15.4)
    def weapon(self, a, p): cardfan(a, 4, 1.1, 24, 10)
    def fx(self, a, p):
        X = X_(self); f = p.f
        if p.cast != 2 and f in (2, 3, 4): t = (f - 1) / 3; pcard(a, 56 + 20 * t, 26 - 10 * t, 50 + f * 60, 'dia', 1); a.l('white', 3, 1.6, 48 + 16 * t, 28 - 6 * t, 38 + 16 * t, 31 - 5 * t)
        if p.cast != 1 and f >= 2:
            s = min(1, (f - 1) / 3); w = abs(math.cos((f - 2) * 1.05)) if f < 6 else 1; y = -2 - 3 * math.sin(f)
            with a.at(X, y, 0, max(.16, w) * 1.9 * s, 1.9 * s): a.P('white', -6, -9, 6, -9, 6, 9, -6, 9, vol=0); a.E('sun', 0, 0, 4.4, 4.4, vol=1); a.E('white', 0, 0, 3, 3, vol=0, ink=False, lift=1); a.l(K, 0, 1, 0, 0, 0, -2.4); a.l(K, 0, 1, 0, 0, 2 * math.cos(f), 2 * math.sin(f)); a.tone('ruby', 2, -5, -8, 4, 7)
            ring(a, X, 60, 20 * s, 6 * s, 'sun', 3, 2.2); [ring(a, X, 34, 25, 26, 'sun', 3, 1.8, (-(f * 40) % 360 + i * 180, -(f * 40) % 360 + i * 180 + 70)) for i in range(2)]


class KorolShulerov(Shuler):
    id, name, tier, skill = 's_shut_korol_shulerov', 'Король шулеров', 4, 'Козырь в рукаве'
    size = .93; sleeve = 'suit'; cuff = 'gold'; glove = 'white'; aw = 8.8; wlen = 22; swidth = 13; smear = 'gold'; hand = (51, 41); wa = 8; off = (11, 47); cast = dict(hand=(54, 18), wa=0, off=(9, 34), lean=-2, bob=-1)
    look = 'Мантия из колоды, корона с четырьмя мастями, в руке туз размером со щит. Вытягивает карту прямо из очереди ходов: враг пропускает, а король ходит дважды.'

    def legs(self, a, p): ulegs(a, p, 'suit', 'black', wide=6.6, w=8, cuff='gold')
    def back(self, a, p):
        cape(a, p, 'emer', 20, 58, trim='gold'); s = p.sway
        for i in range(7): q = -72 + i * 24; u, v = d(q); pcard(a, 31 + u * 21 + s * .3, 27 + v * 19, q, ('spade', 'heart', 'club', 'dia')[i % 4], 1.25)      # колода веером за плечами
    def body(self, a, p): coat(a, p, 'suit', w=13, hem=55, trim='gold', open_=3); a.S('emer', 25, 32, 37, 32, 36, 48, 31, 51, 26, 48, vol=2); a.P('white', 28, 32, 34, 32, 31, 43, vol=1); a.P('red', 27, 33, 31, 35, 35, 33, 35, 38, 31, 36, 27, 38, vol=1); a.gem('ruby', 31, 35.6, 1.7); belt(a, 48, 10.6, 'gold', 'ruby'); chain(a, 34, 45, 39, 46)
    def head(self, a, p):
        hairdo(a, 'hair'); face(a, p, 'skin', 'hair', evil=True); a.S('hair', 25, 30, 33, 27.8, 41, 29.4, 43, 27, 40, 31.6, 33, 30.4, 27, 31.6, 22.6, 28, vol=1); a.P('hair', 31, 33, 35, 33, 33, 38.6, vol=0); fringe(a, 'hair', -1.4)
        a.P('gold', 18, 18.6, 16.6, 5, 22.6, 11, 26.4, 1.6, 31, 9, 36.4, 1.6, 40, 11, 46, 5, 44.6, 18.6, 31, 15.4, vol=3); a.gem('ruby', 31, 12.6, 2.6); [a.E(m, x, 14.4, 1.7, 1.7, vol=1) for x, m in ((23, 'black'), (39, 'black'))]; [a.E('ruby', x, y, 1.6, 1.6, vol=0) for x, y in ((26.4, 1), (36.4, 1))]
    def weapon(self, a, p):
        a.L('gold', 2.6, 0, 6, 0, -5, vol=1); a.P('white', -7.4, -24, 7.4, -24, 7.4, -4, -7.4, -4, vol=1); a.l('gold', 3, 1.3, -6, -22.6, 6, -22.6, 6, -5.4, -6, -5.4, -6, -22.6); a.S('black', 0, -20, 4, -15, 4.6, -12, 1.4, -11.4, 0, -12, -1.4, -11.4, -4.6, -12, -4, -15, vol=1); a.P('black', 0, -12, 1.8, -8, -1.8, -8, vol=0)
    def fx(self, a, p):
        X = X_(self); f = p.f
        if p.cast != 2:
            burst(a, p.hand[0], p.hand[1] - 14, 16 + f % 2 * 4, 'glow', 10, f * 9, 1.8) if f >= 5 else [a.l('glow', 3, 1.6, p.hand[0] + k * 5, p.hand[1] - 30 - (f + abs(k)) % 3 * 5, p.hand[0] + k * 5, p.hand[1] - 38 - (f + abs(k)) % 3 * 5) for k in (-1, 0, 1)]      # манит карту сверху, из очереди ходов
        if p.cast == 1: return
        ring(a, X, 60, 20, 6.4, 'gold', 3, 2.2); g = f - 3
        if f < 3: [ring(a, X, 34, 23 - f * 3, 28 - f * 3, 'gold', 3, 1.8, (f * 40 + i * 180, f * 40 + i * 180 + 80)) for i in range(2)]
        elif g < 6:                                                             # из врага вылетает карта его хода с его портретом
            with a.at(X + 2 * math.sin(g), 22 - g * 11, 8 * math.sin(g * 1.4), (abs(math.cos(g * .7)) * .8 + .2) * 1.7, 1.7): a.P('white', -7, -9, 7, -9, 7, 9, -7, 9, vol=1); a.P('wine', -5.6, -7.6, 5.6, -7.6, 5.6, 7.6, -5.6, 7.6, vol=0, ink=False); a.E('white', 0, -2, 2.8, 2.8, vol=0, ink=False); a.S('white', -4.6, 7, -3, 2, 3, 2, 4.6, 7, vol=0, ink=False)
            burst(a, X, 32, 18 + g * 6, 'glow', 12, f * 8, max(.8, 3 - g * .5)); [a.l('glow', 3, 1.5, X + k * 7, 44 - g * 9, X + k * 7, 56 - g * 8) for k in (-1, 0, 1)]


class Akrobat(Jester):
    id, name, tier, skill = 's_shut_akrobat', 'Акробат', 2, 'Прыжок'
    kind = 'punch'; size = .9; sleeve = 'teal'; cuff = 'sun'; ground = True; aw = 7; wlen = 20; reach = 13; smear = 'aqua'; hand = (48, 49); off = (13, 49); wa = 0; cast = dict(hand=(48, 24), wa=0, off=(13, 24), lean=0, bob=0)
    flip = (0, 0, -60, -150, -240, -320, -360, 0, 0, 0); jump = (4, 6, -16, -26, -30, -24, -8, 3, 1, 0)
    look = 'Трико в клетку, красная повязка, босые пятки в мозолях от каната. Сквозь строй не пробивается, а перелетает над ним.'

    def legs(self, a, p): jlegs(a, p, 'teal', 'teal', 'sun', 'sun', w=6.4, curl=False, only=(-1,) if self.kicks(p) else (-1, 1))
    @staticmethod
    def kicks(p): return p.pose == 'attack' and 2 <= p.f <= 5
    def wind(self, k):
        """удар ногой: поджал колено, выбросил ногу во врага, корпус откинулся назад"""
        f = k['f']; th = k['th']; x, y = d(th); e = (0, 0, .35, .75, 1, .92, 0, 0)[f]; s = 1 if x > 0 else -1
        if 2 <= f <= 5: k.update(hand=(33 + x * 6 * e, 47 + y * 6 * e), wa=th - s * (1 - e) * 80, off=(17 - 5 * e * s, 33), lean=-9 * x * e, dx=6 * x * e, dy=-3 * e, bob=0, smear=None, stride=0, away=False)
        elif f == 1: k.update(hand=(43, 42), off=(18, 40), bob=3, lean=-3 * x, smear=None, stride=0)
        elif f in (0, 6): k.update(hand=(46, 45), off=(15, 45), smear=None, stride=0)
    def weapon(self, a, p):
        if not self.kicks(p): return
        L = (0, 0, 7, 13, 20, 19)[p.f]
        if p.f in (4, 5): [a.l('aqua' if i % 2 else 'white', 3, 1.7, -5 - i * 4, -L + 3 + i * 3, -9 - i * 4, -L + 11 + i * 5) for i in range(3)]
        a.L('teal', 7, 0, 7, 0, -L + 3, vol=2); a.L('sun', 6.4, 0, -L + 6, 0, -L + 2, vol=1); a.S('sun', -3.6, -L + 3, -3.6, -L - 2, 0, -L - 4, 7, -L - 4, 8, -L, 3.6, -L + 3, vol=2)
    def body(self, a, p): motley(a, 'teal', 'sun', check(4.2), 20, 35, 25, 31, 37, 31, 42, 35, 40, 48, 31, 50, 22, 48); a.L('red', 3.4, 21, 47, 31, 48.6, 41, 47, vol=1); a.S('red', 22, 47, 25, 48, 22 + p.sway, 56, 18 + p.sway, 54, vol=0)
    def head(self, a, p): s = p.sway * 1.6 - p.stride * 2; [a.S('red', 20, 16, 13, 16 + i * 4, 6 + s, 20 + i * 5, 6 + s, 23 + i * 5, 13, 21 + i * 3, 20, 20, vol=1) for i in (1, 0)]; hairdo(a, 'hair'); face(a, p, 'skin', 'hair'); cheeks(a); grin(a, p, -1); a.S('hair', 18.6, 19, 18, 9, 26, 4, 37, 4, 44, 10, 44, 19, 31, 14, vol=3); a.L('red', 4, 18.6, 18.6, 31, 15, 44, 18.4, vol=1)
    def fist(self, a, p): None if self.kicks(p) else self.palm(a) if p.pose == 'attack' else self.openhand(a, p.fh - p.wa)
    def tweak(self, k):
        if k['pose'] != 'skill' or self.sk != 'cast' or not hasattr(self, 'flip') or self.id not in ('s_shut_akrobat', 's_shut_kanatokhodets'): return
        f = k['f']; k.update(spin=-self.flip[f], dy=self.jump[f]); k['bob'] = 3 if f in (0, 1, 7) else 0
        if 2 <= f <= 5: k.update(hand=(44, 46), off=(18, 46), stride=.5)       # сгруппировался
    def fx(self, a, p):
        f = p.f; J = self.jump[f] / self.size
        if f in (2, 3, 4, 5) and not self.far: a.S(K, 21, 60, 31, 57.6, 41, 60, 31, 62.4, vol=0, ink=False)
        if 2 <= f <= 6: q = 40 + f * 62; ring(a, 31, 34 + J, 31, 31, 'aqua', 3, 2.2, (q, q + 80)); ring(a, 31, 34 + J, 36, 36, 'white', 3, 1.4, (q + 180, q + 240))
        if f in (7, 8): [a.E('white', 31 + k * (14 + (f - 7) * 6), 60, 4 - (f - 7) * 1.4, 2.6, vol=1, ink=False) for k in (-1, 1)]


class Kanatokhodets(Akrobat):
    id, name, tier, skill = 's_shut_kanatokhodets', 'Канатоходец', 3, 'Сальто'; far = (1,); land = 5
    kind = 'swing'; size = .91; sleeve = 'red'; cuff = 'white'; aw = 7.4; wlen = 25; swidth = 8; smear = 'rose'; hand = (42, 42); wa = 76; off = (20, 42); offfree = False; cast = dict(hand=(42, 30), wa=80, off=(20, 30), lean=0, bob=0)
    flip = (0, 0, -70, -170, -270, -360, -480, -620, -720, 0); jump = (4, 6, -18, -30, -28, -20, -28, -18, 3, 0)
    look = 'Полосатое трико и шест, без которого он не ходит даже в трактир. Перескочит через врага, а по дороге приложит обеими ногами.'

    def legs(self, a, p): jlegs(a, p, 'white', 'white', 'red', 'red', w=6.4, curl=True)
    def body(self, a, p): motley(a, 'white', 'red', vstripe(3.4), 20, 35, 25, 31, 37, 31, 42, 35, 41, 47, 44, 52, 31, 54, 18, 52, 21, 47); belt(a, 47, 10.6, 'gold', 'ruby'); teeth(a, 'red', 'sun', 34, 12, 5)
    def head(self, a, p): a.E('coal', 32, 1.4, 5, 4.6, vol=2); a.L('sun', 2.4, 28, 5.4, 36, 5.4, vol=0); hairdo(a, 'coal'); face(a, p, 'skin', 'coal'); cheeks(a); grin(a, p, -1.4); a.S('coal', 18, 22, 17.6, 12, 25, 5.6, 38, 5.6, 44.6, 12, 44, 21, 40, 16, 31, 14.6, 23, 17, vol=3); a.L('red', 3, 18.4, 17.6, 31, 13.8, 44, 17, vol=1)
    def weapon(self, a, p):
        a.L('wood', 2.8, 0, 28 if p.pose != 'attack' else 14, 0, -20, vol=1)
        for y in (-21, 28 if p.pose != 'attack' else 14): a.E('red', 0, y, 3, 3, vol=1)
        [a.L('red', 2.8, 0, y, 0, y + 1.6, vol=0) for y in (-11, -5, 8)]
    def fist(self, a, p): self.palm(a)
    def wind(self, k): pass
    def fx(self, a, p):
        f = p.f; X = X_(self)
        if p.cast != 2: Akrobat.fx(self, a, p)
        if p.cast != 1 and f >= 5:
            g = f - 5; g < 3 and burst(a, X, 12, 15 + g * 6, 'glow', 10, f * 13, 2.8 - g * .8); g < 4 and [a.star(X + 13 * math.cos(g + i * 2.1), 4 + 4 * math.sin(g + i * 2.1), 'glow', 1 + i % 2) for i in range(3)]


def padlock(a, x, y, s=1, open_=0, mat='gold'):
    with a.at(x, y, 0, s): a.L('steel', 3, -4.6, 0, -4.6, -6 - open_ * 3, 0, -10 - open_ * 3, 4.6, -6 - open_ * 3, *((4.6, 0) if not open_ else (4.6, -7)), vol=1); a.R(mat, -8, -1, 16, 12, vol=2); a.E(K, 0, 3.6, 2, 2, vol=0, ink=False); a.l(K, 0, 1.6, 0, 4, 0, 8)


class Medvezhatnik(Jester):
    id, name, tier, skill = 's_shut_medvezhatnik', 'Медвежатник', 2, 'Вскрыть замок'; sk = 'blow'; far = (1,); land = 5
    size = .92; sleeve = 'brown'; cuff = 'leath'; aw = 8; wlen = 24; swidth = 9; smear = 'gold'; hand = (49, 43); wa = 10; off = (13, 45); offfree = False; cast = dict(hand=(55, 36), wa=88, off=(12, 42), lean=7, bob=0)
    look = 'Лупа в глазу, фартук с отмычками и ключ, которым можно открыть ворота или голову. Щит для него тоже замок.'

    def legs(self, a, p): ulegs(a, p, 'brown', 'black', wide=6.4, w=7.6)
    def body(self, a, p): a.S('brown', 18, 35, 24, 31, 38, 31, 44, 35, 42, 49, 31, 51, 20, 49, vol=4); s = p.sway * .6; a.S('tan', 23, 37, 39, 37, 41 + s, 54, 31 + s, 56, 21 + s, 54, vol=2); a.l('leath', 1, 2, 24, 37, 21, 32); a.l('leath', 1, 2, 38, 37, 41, 32); a.R('leath', 24, 44, 14, 7, vol=1); [a.L('silver', 1.6, x, 45, x, 40 - i % 2, vol=0) for i, x in enumerate((26.4, 29.6, 32.6, 35.8))]; belt(a, 42.6, 9, 'leath', 'dgold', 2.4)
    def head(self, a, p):
        hairdo(a, 'silver'); face(a, p, 'skin', 'silver', evil=True); a.S('silver', 25, 30.4, 33, 28, 41, 29.8, 38, 32.6, 33, 31, 28, 33, vol=1); a.S('grey', 16, 18, 17, 9, 25, 4, 38, 4, 45, 10, 46, 18, 31, 14.6, vol=4); a.L('grey', 3.6, 16, 18.4, 31, 14.6, 46.4, 18, vol=1)
        a.L('gold', 1.6, 42, 22, 46, 18, vol=0); a.E('gold', 38, 24, 5.4, 5.4, vol=1); a.E('glow', 38, 24, 3.6, 3.6, vol=0, ink=False, lift=1); p.blink or p.hurt or a.E(K, 38.4, 24, 1.8, 2, vol=0, ink=False); a.tone('white', 4, 36, 22)
    def offhand(self, a, p):
        s = p.sway * 4
        with a.at(0, 1, s): ring(a, 0, 3, 4.6, 4.6, 'gold', 2, 2.2); [(a.L('gold', 1.8, *(v * 4 + (0, 3)[i] for i, v in enumerate(d(q))), *(v * 12 + (0, 3)[i] for i, v in enumerate(d(q))), vol=1), a.E('gold', *(v * 7 + (0, 3)[i] for i, v in enumerate(d(q))), 1.4, 1.4, vol=0)) for q in (150, 180, 212)]
        self.palm(a)
    def weapon(self, a, p): a.L('gold', 3.4, 0, 8, 0, -20, vol=1); a.E('gold', 0, 11, 5, 5, vol=2); a.E(K, 0, 11, 2.2, 2.2, vol=0, ink=False); [a.P('gold', 0, y, 7, y, 7, y + 3.4, 0, y + 3.4, vol=1) for y in (-20, -14.6)]; a.L('dgold', 3.6, -1.6, 3, 1.6, 3, vol=0)
    def tweak(self, k): reach(self, k, 'hand', 'wa')
    def fx(self, a, p):
        X = X_(self); f = max(0, p.f - 1)
        if p.cast == 1: return
        if f < 5: shieldsign(a, X, 30, 1.05 + .06 * (f % 2), 0); padlock(a, X, 30, 1.1, int(f == 4))
        else: t = (f - 4) / 5; shards(a, X, 30, t); padlock(a, X, 30 + 26 * t * t, 1.1 * (1 - t * .3), 1)
        f in (4, 5) and burst(a, X, 32, 20 + (f - 4) * 9, 'glow', 11, f * 12, 2.6)
        if 1 <= f <= 3: [ring(a, X, 34, 16, 16, 'gold', 3, 1.8, (f * 40 + i * 180, f * 40 + i * 180 + 70)) for i in range(2)]


class MasterVor(Jester):
    id, name, tier, skill = 's_shut_master_vor', 'Мастер-вор', 3, 'Обчистить'; sk = 'blow'; far = (1,); land = 5
    kind = 'thrust'; size = .93; sleeve = 'black'; cuff = 'leath'; glove = 'black'; aw = 8; wlen = 23; smear = 'glow'; hand = (47, 44); wa = 30; off = (13, 45); offfree = False; cast = dict(hand=(44, 48), wa=80, off=(52, 34), lean=8, bob=1)
    look = 'Чёрный с головы до пят, видны одни глаза. За плечом мешок с чужим добром, на пальце чужое ожерелье, а вы ещё ничего не заметили.'

    def legs(self, a, p): ulegs(a, p, 'black', 'black', wide=6.4, w=7.4, cuff='leath')
    def back(self, a, p):
        with a.at(14, 32, -8 + p.sway): a.S('tan', -3, -10, 4, -10, 11, 0, 11, 11, 2, 16, -9, 12, -10, 1, vol=4); a.S('tan', -4, -16, 0, -13, 5, -16, 4, -10, -3, -10, vol=1); a.L('red', 2.4, -3.6, -10, 4.4, -10, vol=0); a.star(0, 3, 'gold', 2); [a.coin(x, -16 - i % 2 * 2, 2.6) for i, x in enumerate((-3, 1, 5))]
    def body(self, a, p): a.S('black', 18, 35, 24, 31, 38, 31, 44, 35, 42, 49, 31, 51, 20, 49, vol=4); a.L('leath', 3.6, 20, 34, 42, 47, vol=1); [a.E(m, x, y, 2, 2.4, vol=1) for x, y, m in ((26, 38, 'aqua'), (31, 41, 'ruby'), (36, 44, 'lime'))]; belt(a, 48, 11, 'leath', 'gold'); a.S('coal', 21, 34, 31, 37, 41, 34, 38, 31, 24, 31, vol=1)
    def head(self, a, p):
        s = p.sway * 1.4 - p.stride * 2; [a.S('black', 20, 13 + i * 3, 12, 12 + i * 5, 6 + s, 17 + i * 6, 6 + s, 20 + i * 6, 14, 18 + i * 4, 20, 18, vol=1) for i in (1, 0)]
        face(a, p, 'skin', 'coal', evil=True, glow=None); a.S('black', 17, 21, 17, 11, 25, 4.6, 37, 4.6, 44.6, 11, 45.6, 21, 38, 18.6, 31, 19.6, 24, 18.6, vol=4); a.S('black', 18, 26, 26, 28.6, 32, 27, 38, 28.6, 45, 25.6, 44, 34, 37, 39, 27, 39, 19, 34, vol=3); a.l('gold', 3, 1.4, 19, 15, 31, 11.6, 44, 15); a.gem('ruby', 31, 12.4, 1.7)
    def offhand(self, a, p): s = p.sway * 1.6; ring(a, s * .5, 6, 4.4, 7.4, 'gold', 3, 2.2); a.gem('ruby', s, 14, 2.8); self.palm(a)
    def weapon(self, a, p): blade(a, 'steel', 23, 2.3, 'gold', 'leath', gw=5, pommel='ruby', glow=None)
    def loot(self, a, i, x, y, q):
        with a.at(x, y, q):
            if i == 0: shieldsign(a, 0, 0, .72)
            elif i == 1: a.S('ruby', -2, -4, -1.6, -8, 1.6, -8, 2, -4, 5, 1, 3.6, 6, -3.6, 6, -5, 1, vol=2); a.L('wood', 2.6, 0, -8, 0, -10, vol=0)
            else: pouch(a, 0, 0, .9)
    def tweak(self, k): reach(self, k, 'off')
    def fx(self, a, p):
        X = X_(self); f = max(0, p.f - 1)
        if p.cast != 2 and 2 <= f <= 6: h = p.off; [a.l('white', 3, 1.7, h[0] - 14 - i * 3, h[1] - 5 + i * 5, h[0] - 24 - i * 3, h[1] - 5 + i * 5) for i in range(3)]
        if p.cast != 2 and f >= 8: [a.star(8 + i * 7, 12 + i % 2 * 8, 'glow', 2) for i in range(3)]
        if p.cast == 1: return
        if f < 4: [ring(a, X, 36, 17 - f, 20 - f, 'glow', 3, 1.8, (f * 60 + i * 120, f * 60 + i * 120 + 60)) for i in range(3)]
        for i in range(3):
            t = (f - 3 - i * .6) / 4.6
            if 0 < t < 1: self.loot(a, i, X - 4 - 46 * t, 30 + i * 6 - (34 - i * 8) * math.sin(3.14 * t), t * 200 * (1 if i % 2 else -1))
        f in (4, 5) and burst(a, X, 34, 15 + (f - 4) * 8, 'glow', 9, f * 13, 2.2)


class KorolVorov(MasterVor):
    id, name, tier, skill = 's_shut_korol_vorov', 'Король воров', 4, 'Воровская гильдия'; sk = 'cast'; far = ()
    kind = 'swing'; size = .93; sleeve = 'green'; cuff = 'gold'; glove = 'leath'; aw = 9; wlen = 25; swidth = 10; smear = 'glow'; hand = (50, 43); wa = 10; off = (11, 43); cast = dict(hand=(53, 26), wa=10, off=(8, 24), lean=0, bob=-1)
    look = 'Под капюшоном корона, украденная прямо с коронации. На плече ворон-наводчик, в руке фонарь: по нему гильдия узнаёт своего короля.'

    def legs(self, a, p): ulegs(a, p, 'suit', 'brown', wide=6.6, w=8, cuff='gold')
    def back(self, a, p): cape(a, p, 'green', 21, 59, trim='gold')
    def body(self, a, p):
        s = p.sway - p.stride * 1.4; a.S('green', 17, 35, 24, 31, 38, 31, 45, 35, 44, 47, 46 + s, 55, 31 + s, 57, 16 + s, 55, 18, 47, vol=4); a.E('gold', 31, 41, 5, 5, vol=2); a.E('dgold', 31, 41, 3.2, 3.2, vol=0, ink=False); a.l(K, 0, 1.4, 31, 38.6, 31, 43.4); belt(a, 48.6, 12, 'leath', 'gold', 4); pouch(a, 22, 53, .8); [a.L('gold', 1.6, x, 50, x, 55, vol=0) for x in (38, 41)]
        for k in (-1, 1): a.S('emer', 31 + k * 7, 35, 31 + k * 11, 29.6, 31 + k * 20, 31, 31 + k * 22, 38, 31 + k * 13, 39, vol=2); a.l('gold', 3, 1.5, 31 + k * 13, 38.6, 31 + k * 21.4, 37.4)
    def tweak(self, k): pass
    def raven(self, a, p, x, y, wing=0):
        with a.at(x, y, 0): a.S('coal', -6, 2, -2, -5, 3, -7, 6, -3, 4, 3, -2, 6, -9, 7, vol=2); a.P('gold', 5.4, -5, 10, -3.4, 5.4, -2, vol=0); a.tone('white', 4, 3, -5); wing and a.S('coal', -3, -2, -8, -13, -14, -15, -12, -6, -5, 2, vol=1)
    def head(self, a, p):
        a.S('green', 13, 35, 12.6, 20, 17, 9, 26, 3, 37, 3, 46, 9.6, 49.4, 20, 48.6, 35, 40, 39.6, 22, 39.6, vol=4); a.S(K, 19, 30, 19.6, 18, 28, 13, 38, 14, 43, 20, 43, 31, 37, 36, 25, 36, vol=0, ink=False); face(a, p, 'skin', 'coal', evil=True); a.S('coal', 25, 30.4, 32, 28.4, 40, 29.8, 41, 33, 33, 38.6, 26, 34, vol=1); a.l('coal', 0, 1.1, 31, 31.4, 36, 31.2)
        a.S('green', 18.6, 20, 23, 13, 31, 10.6, 39.6, 13, 44.4, 20, 38, 18, 31, 18.6, 24, 18, vol=2, ink=False); a.l('gold', 3, 1.5, 16, 34, 16, 20, 21, 11.6, 30, 8, 39, 9, 45, 16, 46.4, 32); a.P('gold', 19, 8.6, 18, -4, 23.4, 1.4, 26.6, -7, 31, .4, 35.6, -7, 39, 1.4, 44.4, -4, 43.4, 8.6, 31, 5.6, vol=3); a.gem('ruby', 31, 3.4, 2.2)
        p.pose != 'skill' and self.raven(a, p, 9, 26)
    def offhand(self, a, p):
        with a.at(0, 1, p.sway * 5): a.l('gold', 2, 1.6, 0, 0, 0, 3); a.P('gold', -4.6, 3, 4.6, 3, 5.6, 5.4, -5.6, 5.4, vol=1); a.R('glow', -4, 5, 8, 8.4, vol=1); a.E('white', 0, 9.4, 1.8, 2.6, vol=0, ink=False); a.R('gold', -5.6, 13, 11, 2.2, vol=1)
        self.palm(a)
    def weapon(self, a, p): blade(a, 'steel', 25, 2.6, 'gold', 'leath', gw=6, pommel='ruby', glow='glow')
    def fx(self, a, p):
        f = p.f; t = min(1, f / 3); self.raven(a, p, 9 - 6 * math.sin(f * .5), 26 - 24 * math.sin(3.14 * min(1, f / 9)), f % 2 + 1)
        for i in range(12): x = -2 + i * 6; u = (f / 7 + i * .37) % 1; f < 9 and a.coin(x + 3 * math.sin(i), -24 + 84 * u, 2.8, math.cos(u * 9 + i))
        h = p.off; burst(a, h[0], h[1] + 10, 13 + f % 2 * 3, 'glow', 9, f * 11, 1.8); ring(a, 31, 60, 14 + 22 * t, 4 + 6 * t, 'gold', 3, 2.4)
        if f >= 4: g = min(1, (f - 3) / 3); [a.S('dusk', 31 + k * 40 - 8, 60, 31 + k * 40 - 7, 60 - 24 * g, 31 + k * 40, 60 - 36 * g, 31 + k * 40 + 7, 60 - 24 * g, 31 + k * 40 + 8, 60, vol=2) for k in (-1, 1)]; [a.tone('glow', 4, 31 + k * 40 + q, 60 - 27 * g) for k in (-1, 1) for q in (-2, 2)]


M['ember_'] = M['flame']
ALL = [Ulichny, Nasmeshnik, Skomorokh, Provokator, Korolevsky, Zadira, Zuboskal, Peresmeshnik, Chrevo, Kukolnik, Fokusnik, Illyuzionist, Fantom, Mirazhi, Naperstochnik, Zhonglyor, Klinkov, Shtorm, Ogneglotatel, Feyerverker, Karmannik, Plut, Shuler, KorolShulerov, Akrobat, Kanatokhodets, Medvezhatnik, MasterVor, KorolVorov]
_P = 'nasmeshnik:ulichny_shut skomorokh:nasmeshnik provokator:skomorokh korolevsky_shut:provokator zadira:skomorokh zuboskal:zadira peresmeshnik:nasmeshnik chrevoveshchatel:peresmeshnik kukolnik:chrevoveshchatel fokusnik:ulichny_shut illyuzionist:fokusnik fantom:illyuzionist master_mirazhey:fantom naperstochnik:illyuzionist zhonglyor:fokusnik zhonglyor_klinkov:zhonglyor shtorm_klinkov:zhonglyor_klinkov ogneglotatel:zhonglyor feyerverker:ogneglotatel karmannik:ulichny_shut plut:karmannik shuler:plut korol_shulerov:shuler akrobat:karmannik kanatokhodets:akrobat medvezhatnik:karmannik master_vor:medvezhatnik korol_vorov:master_vor'
PARENT = {'s_shut_' + k: 's_shut_' + v for k, v in (x.split(':') for x in _P.split())}
TITLE = 'Шут Сергея'
_l = lambda s: ' '.join('s_shut_' + x for x in s.split())
LINES = [('Насмешки', _l('ulichny_shut nasmeshnik skomorokh provokator korolevsky_shut')), ('Клоуны', _l('zadira zuboskal')), ('Голоса и куклы', _l('peresmeshnik chrevoveshchatel kukolnik')), ('Иллюзии', _l('fokusnik illyuzionist fantom master_mirazhey naperstochnik')),
         ('Ножи и огонь', _l('zhonglyor zhonglyor_klinkov shtorm_klinkov ogneglotatel feyerverker')), ('Карты', _l('karmannik plut shuler korol_shulerov')), ('Прыжки', _l('akrobat kanatokhodets')), ('Замки', _l('medvezhatnik master_vor korol_vorov'))]
START = 's_shut_ulichny_shut'
