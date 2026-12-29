"""Свои значки способностей героев, клетка 16x16. icons.py кладёт их в общий ряд, rules.py берёт по имени способности (NAMES).
Значок показывает саму способность, а не похожую чужую. Смотреть: python -B hero/heroicons.py out.png"""
import math
from kit import M, INK, ramp, d
from skeletons import smallskull
from spirits import flake
K = INK
for n, r in dict(hi_time=('123a4a', '1f6478', '35a0b0', '74d8dc', 'd8ffff'), hi_vio=('2a1448', '4c2480', '7c44c4', 'b084f0', 'ecd8ff'), hi_blood=('3a0a18', '7a1428', 'c02c3c', 'f06a68', 'ffd0c8'), hi_dark=('140e1e', '261c38', '40325a', '6c5a90', 'a898cc'), hi_moon=('24305a', '46609c', '7ca0dc', 'b8d8ff', 'f4fbff')).items(): M.setdefault(n, ramp(*r))
S_ = {}


def at(f, x=0, y=0, q=0, k=1.):
    def g(a):
        with a.at(x, y, q, k): f(a)
    return g
def both(*l): return lambda a: [f(a) for f in l] and None
def arc(a, m, t, w, r, q0, q1, x=0, y=0, n=12): a.l(m, t, w, *[v for i in range(n + 1) for v in (x + d(q0 + (q1 - q0) * i / n)[0] * r, y + d(q0 + (q1 - q0) * i / n)[1] * r)])
# ---- заготовки
def clock(rim='gold', face='hi_time', h=(0, 90), r=6.4):
    def f(a):
        a.E(rim, 0, 0, r, r, vol=1); a.E(face, 0, 0, r - 1.8, r - 1.8, vol=0, ink=False)
        for q, l in zip(h, (r - 2.4, r - 3.6)): a.l('white', 4, 1.3, 0, 0, d(q)[0] * l, d(q)[1] * l)
    return f
def blade(m='steel', g='gold', q=40, edge=None):
    def f(a):
        with a.at(0, 0, q): a.S(m, -1.9, 2, 1.9, 2, 1.9, -5.4, 0, -8, -1.9, -5.4, vol=1); edge and a.l(edge, 4, 1.2, 1, 1, 1, -5); a.L(g, 2.2, -3.6, 3, 3.6, 3, vol=0); a.L('leath', 2, 0, 4, 0, 7, vol=0)
    return f
def shld(m='blue', t='gold', cross=True):
    def f(a): a.S(m, -5.6, -5.4, 0, -6.8, 5.6, -5.4, 5, 2, 0, 7, -5, 2, vol=2); cross and (a.l(t, 4, 1.6, 0, -4.6, 0, 4.4), a.l(t, 4, 1.6, -3.4, -1.4, 3.4, -1.4))
    return f
def hrt(m='red'): return lambda a: a.S(m, 0, 6, -6, 0, -6, -4, -3, -6, 0, -3.6, 3, -6, 6, -4, 6, 0, vol=2) and None
def drop(m='hi_blood'): return lambda a: a.S(m, 0, -7, 4.6, 1, 3.4, 5.4, 0, 6.6, -3.4, 5.4, -4.6, 1, vol=2) and None
def shaft(head='steel', q=45, tip=None, w=2):
    def f(a):
        with a.at(0, 0, q): a.L('wood', w, 0, 6, 0, -4, vol=0); a.P(head, -2.8, -3, 0, -8, 2.8, -3, vol=1); [a.l('white', 3, 1.5, 0, y, k * 2.6, y + 2.2) for y in (4, 6) for k in (-1, 1)]; tip and tip(a)
    return f
def portal(k=1.): return lambda a: (a.E('hi_vio', 0, 0, 4.6 * k, 6.8 * k, vol=1), a.E('hi_dark', 0, 0, 2.6 * k, 4.6 * k, vol=0, ink=False), arc(a, 'hi_vio', 4, 1.2, 2 * k, 200, 420)) and None
def hourglass(a): a.P('hi_time', -4, -5, 4, -5, 1, 0, 4, 5, -4, 5, -1, 0, vol=1); a.l('gold', 4, 1.6, -2, 3.6, 2, 3.6); a.l('gold', 4, 1.4, 0, 0, 0, 3); [a.L('gold', 2.4, -5, y, 5, y, vol=0) for y in (-6, 6)]
def back(m, r=6.2, w=2.4):      # стрелка по кругу назад
    def f(a): arc(a, K, 0, w + 1.8, r, 330, 60); arc(a, m, 3, w, r, 330, 60); x, y = d(330)[0] * r, d(330)[1] * r; a.P(m, x - 4, y + 1.4, x + 1, y - 4, x + 2.4, y + 3, vol=0)
    return f
def flag(m='blue', emb='gold'): return lambda a: (a.L('wood', 2, -5, 7, -5, -7, vol=0), a.S(m, -4, -6.4, 6.4, -6, 4.4, -2, 6.4, 2, -4, 1.6, vol=2), a.E(emb, .4, -2.2, 1.6, 1.6, vol=0, ink=False)) and None
def skull(m='bone', k=1.05, x=0, y=0): return lambda a: smallskull(a, x, y, k, 0, m) and None
def bone(q, x=0, y=0, L=5):
    def f(a):
        with a.at(x, y, q): a.L('bone', 2.2, 0, -L, 0, L, vol=1); [a.E('bone', k * 1.3, j * L, 1.5, 1.5, vol=0) for k in (-1, 1) for j in (-1, 1)]
    return f
def flame(m='flame', k=1.):
    def f(a): a.S(m, -4.6 * k, 5 * k, -5 * k, 0, -2 * k, -2 * k, -1 * k, -7 * k, 3 * k, -2 * k, 5 * k, 1 * k, 4 * k, 5.4 * k, 0, 6.6 * k, vol=2); a.E('glow', 0, 3 * k, 1.8 * k, 2 * k, vol=0, ink=False)
    return f
def sun(k=1., face=False):
    def f(a): [a.l('gold', 4, 1.7, d(q)[0] * 4.4 * k, d(q)[1] * 4.4 * k, d(q)[0] * 7.2 * k, d(q)[1] * 7.2 * k) for q in range(0, 360, 45)]; a.E('gold', 0, 0, 4 * k, 4 * k, vol=1); face and [a.R(K, x, -1.4, 1.2, 1.6, vol=0, ink=False) for x in (-2, 1)]
    return f
def moon(a): a.S('hi_moon', 1, -7, -4.6, -4.4, -6, 0, -4.6, 4.4, 1, 7, -1.6, 3.4, -2, 0, -1.6, -3.4, vol=1)
def eye(m='aqua'): return lambda a: (a.S('white', -6.8, 0, -3, -3.6, 0, -4.2, 3, -3.6, 6.8, 0, 3, 3.6, 0, 4.2, -3, 3.6, vol=1), a.E(m, 0, 0, 2.8, 2.8, vol=1), a.R(K, -.8, -1.6, 1.6, 3.2, vol=0, ink=False)) and None
def bird(m='brown', beak='gold'): return lambda a: (a.S(m, -1, 5, -5, 1, -7, -5.6, -3, -3.4, 0, -1, 3, -3.4, 7, -5.6, 5, 1, 1, 5, 0, 7, vol=2), a.E(m, 0, -2.6, 2.2, 2.4, vol=1), a.P(beak, -1, -1.8, 1, -1.8, 0, .8, vol=0)) and None
def rock(k=1.): return lambda a: a.S('grey', -6 * k, 3 * k, -5 * k, -3 * k, -1 * k, -5.6 * k, 4 * k, -4 * k, 6 * k, 1 * k, 3 * k, 5 * k, -3 * k, 5.4 * k, vol=3) and None
def boot(m='leath'): return lambda a: (a.S(m, -3, -6, 1.6, -6, 1.6, 0, 6.4, 2.4, 6, 5.4, -3, 5.4, vol=2), a.l('gold', 3, 1.4, -2.6, -3.4, 1.4, -3.4)) and None
def gas(m): return lambda a: ([a.E(m, x, y, r, r, vol=1) for x, y, r in ((-3.4, 1.6, 3.4), (3.4, 2, 3.2), (0, -2.4, 3.8))]) and None
def hand(m='skin', nail=None):
    def f(a): [a.L(m, 2.1, x, 0, x * 1.25, y, vol=0) for x, y in ((-3, -4.4), (-1, -6.4), (1.2, -6.4), (3.2, -4.6))]; a.L(m, 2.1, 3, 3, 6, 0, vol=0); a.S(m, -4, -1, 4, -1, 3.4, 5, 0, 7, -3.4, 5, vol=2)
    return f
def scythe(m='steel'): return lambda a: (a.L('wood', 2, -3, 7, 2.6, -6, vol=0), a.S(m, 3.4, -6.6, -2, -6.6, -6.8, -1, -2, -3.4, 2.4, -3.6, vol=1)) and None
def plus(m='lime', x=4, y=4): return lambda a: (a.l(K, 0, 4.4, x - 2.4, y, x + 2.4, y), a.l(K, 0, 4.4, x, y - 2.4, x, y + 2.4), a.l(m, 4, 2, x - 2, y, x + 2, y), a.l(m, 4, 2, x, y - 2, x, y + 2)) and None
def ribs(m='bone'): return lambda a: (a.L(m, 2, 0, -6.4, 0, 6, vol=0), [a.L(m, 1.9, k * .8, y, k * 5.4, y + 1, k * 5, y + 3.2, vol=0) for y in (-5, -1.2, 2.6) for k in (-1, 1)]) and None
def plate(a): a.S('steel', -5.6, -5.6, -2, -4, 2, -4, 5.6, -5.6, 5, 1, 3.4, 6, -3.4, 6, -5, 1, vol=2)
def ring(m, x): return lambda a: (a.l(K, 0, 4.4, *[v for i in range(13) for v in (x + d(i * 30)[0] * 3.6, d(i * 30)[1] * 3.6)]), a.l(m, 3, 2.2, *[v for i in range(13) for v in (x + d(i * 30)[0] * 3.6, d(i * 30)[1] * 3.6)])) and None
def rush(n):
    def f(a): [a.P('steel' if n < 3 else 'gold', x - 2, -5.6, x + 3.2, 0, x - 2, 5.6, x, 0, vol=1) for x in {1: (1,), 2: (-3, 3), 3: (-4.6, 0, 4.6)}[n]]; n == 1 and [a.l('white', 3, 1.6, -6.6, y, -2.6, y) for y in (-3, 0, 3)]
    return f
def swirl(m, n=3):
    def f(a): [arc(a, K, 0, 3.6, 5.4, i * 360 / n, i * 360 / n + 80) for i in range(n)]; [(arc(a, m, 3, 2, 5.4, i * 360 / n, i * 360 / n + 80), a.P(m, *[v for q, r in ((i * 360 / n + 78, 2.8), (i * 360 / n + 78, 8), (i * 360 / n + 112, 5.4)) for v in (d(q)[0] * r, d(q)[1] * r)], vol=0)) for i in range(n)]
    return f
def wave(k): return lambda a: ([a.S('aqua', -7, 6, -6.4, 0 + y, -2, -5 + y, 3, -5.4 + y, 6.4, -1.4 + y, 3, -2 + y, 2, 1 + y, 4, 4, 7, 6, vol=2) for y in ((0,) if k < 2 else (-1,))], a.l('white', 4, 1.6, -3.4, -2.6, 1, -4, 4.6, -2.4), k > 1 and a.l('white', 4, 1.6, -4.6, 3, 0, 1.4, 1.4, 4)) and None
def golem(m='grey', eyes='glow', big=False): return lambda a: ([a.S(m, k * 3, -1.6, k * 6.4, -1.4, k * 7, 5, k * 4, 5.4, vol=2) for k in (-1, 1)], a.S(m, -4, -1.6, 4, -1.6, 3.4, 6.6, -3.4, 6.6, vol=2), a.S(m, -3, -6.4, 3, -6.4, 3.2, -1, -3.2, -1, vol=2), [a.R(eyes, x, -4.6, 1.8, 1.8, vol=0, ink=False) for x in (-2.4, .8)], big and [a.P(m, k * 3.4, -1.6, k * 5.4, -5.4, k * 6.6, -1, vol=0) for k in (-1, 1)], big and a.l(eyes, 3, 1.6, -1.6, 1, 0, 3.4, 1.6, 1)) and None
def demon(big): return lambda a: (a.S('hi_blood', -4.6, 3, -5, -2.6, 0, -4.4, 5, -2.6, 4.6, 3, 0, 7, vol=2), [a.S('bone', k * 3, -2.6, k * 6.6, -4, k * 5.4, -7.6, k * 4.6, -4.8, k * 2, -4.2, vol=0) for k in (-1, 1)], [a.l('glow', 4, 1.6, k * 3, .2, k * 1.2, 1.2) for k in (-1, 1)], big and at(flame('flame', .5), 0, -5)(a)) and None
def grave(m='grey', top=None): return lambda a: (a.S(m, -4.4, 6, -4.4, -2, -2.6, -5.4, 2.6, -5.4, 4.4, -2, 4.4, 6, vol=2), a.l(K, 0, 1.5, 0, -3.4, 0, 2.6), a.l(K, 0, 1.5, -2, -1.4, 2, -1.4), a.L('leath', 2.4, -6, 6, 6, 6, vol=0), top and top(a)) and None
def spike(m, l): return lambda a: [a.P(m, x - 1.9, y, x + 1.9, y, x + e, y2, vol=1) for x, y, e, y2 in l] and None
def scroll(a): a.R('paper', -4.4, -5, 8.8, 10, vol=1); [a.L('paper', 2.4, -5.4, y, 5.4, y, vol=0) for y in (-5.4, 5.4)]; [a.l('leath', 1, 1, -2.8, y, 2.8, y) for y in (-2, .4)]
def wolf(m='grey'): return lambda a: (a.S(m, -5.6, -6.6, -2, -4, 2, -4, 5.6, -6.6, 5.4, 0, 2.2, 3, 0, 6.8, -2.2, 3, -5.4, 0, vol=2), [a.R('glow', x, -1.4, 1.6, 1.4, vol=0, ink=False) for x in (-3.2, 1.6)], a.R(K, -1, 4.4, 2, 1.6, vol=0, ink=False)) and None
def chainl(m): return lambda a: ([a.l(K, 0, 4, *[v for i in range(9) for v in (x + d(i * 45)[0] * 2.6, y + d(i * 45)[1] * 2.6)]) for x, y in ((-4, 4), (0, 0), (4, -4))], [a.l(m, 3, 1.9, *[v for i in range(9) for v in (x + d(i * 45)[0] * 2.6, y + d(i * 45)[1] * 2.6)]) for x, y in ((-4, 4), (0, 0), (4, -4))]) and None
def tower(m='grey'): return lambda a: (a.R(m, -4, -3, 8, 10, vol=2), a.R(m, -5.6, -4.4, 11.2, 3, vol=1), [a.R(m, x, -7, 2.6, 3, vol=0) for x in (-5.6, -1.3, 3)], a.R(K, -1.2, 2.4, 2.4, 4.4, vol=0, ink=False)) and None


def zz(m='hi_time', x=0, y=0, k=1., q=0):
    def f(a):
        with a.at(x, y, q, k): a.P(m, 1.6, -7, -3.6, .8, -.4, .8, -2, 7, 4, -1.6, .8, -1.6, 3.6, -7, vol=1); a.l(m, 4, 1.2, 1.4, -5, -1.4, -.4, 1.4, -.4, -.4, 3.4)
    return f
def nimbus(y=0): return lambda a: ([a.E('grey', x, v + y, r, r * .8, vol=1) for x, v, r in ((-4, -2.4, 3), (4, -2.4, 3), (0, -4, 3.8))], a.R('grey', -6.6, -2.8 + y, 13.2, 3, vol=0, ink=False)) and None
def nag(m='bone', eye='lime', x=0, y=0, k=1., mane='hi_dark', jaw=1.):
    """мёртвый конь в профиль: рваная грива назад, злой раскосый глаз, оскал с отдельной нижней челюстью и ровным рядом зубов"""
    def f(a):
        with a.at(x, y, 0, k):
            if mane: a.P(mane, -1, -7, -4.6, -7.8, -4.4, -5.8, -8, -5.4, -6, -3, -8.6, -1, -6, .4, -8, 3.6, -4, 3.4, -1, 0, vol=2)
            a.P(m, -3.6, -4.4, -4.4, -8.4, -1.4, -5.4, vol=1)                                                             # ухо
            a.P(m, -4.8, 1.4, -2.4, 2.4, .4, 3.6 + jaw * .6, 6, 6.6 + jaw, 5, 8.2 + jaw, .4, 7 + jaw * .5, -3.4, 5.4, vol=2)     # нижняя челюсть
            a.P(K, -1.4, 2, 7.4, 4.4, 6, 7 + jaw, .4, 4.4 + jaw * .6, vol=0, ink=False)                                     # пасть
            a.P(m, -5.4, -1, -4.6, -4.4, -1.4, -5.8, 1.6, -4.4, 5, -.8, 8, 1.4, 8.4, 3.4, 7, 4.8, 3, 3.4, 0, 2.4, -2.6, 3, -5, 1.8, vol=3)      # череп
            a.P(K, -3.8, -3.2, -.8, -2.6, 1.2, -.6, -.6, .4, -3, -.4, vol=0, ink=False); a.P(eye, -2.6, -2.2, -.8, -1.8, .4, -.6, -1.4, -.6, vol=0, ink=False, lift=1)      # глазница клином
            a.l(m, 4, 1.2, -4, -4.2, -1.2, -4.6, 1.8, -2.4); a.P(K, 5.4, 1, 7, 1.8, 6.2, 2.8, vol=0, ink=False); a.l(K, 0, 1, 2, -.6, 4.2, 1.2)      # надбровье, ноздря, шов
            for i in range(4): a.R('white', 1 + i * 1.5, 2.8 + i * .5, 1, 1.7, vol=0, ink=False)
            for i in range(3): a.R('white', 1.4 + i * 1.4, 4.6 + jaw * .7 + i * .7, 1, 1.4, vol=0, ink=False)
            [(a.l(K, 0, 2.8, *q), a.l('red', 2, 1.4, *q)) for q in ((3.6, -1.8, 2, 2.6), (2.9, .3, -4.6, 1.2))]; a.E('gold', 2.7, .5, 1.1, 1.1, vol=0)      # уздечка
    return f
def warhorn(a):
    """рог на просвет сбоку: узкий мундштук слева внизу, золотой раструб справа сверху, из него идёт звук"""
    a.S('bone', -7.4, 3.4, -4.4, 5, -.6, 4.2, 1.8, 1, 2.4, -3.4, 6.4, -.4, 5.4, 4, 1.8, 7, -3.4, 7.4, -7, 5.4, vol=2)
    a.L('gold', 2, -3.4, 4.6, -4, 7.4, vol=0); a.L('gold', 2, .8, 2.8, 3.4, 5.6, vol=0); a.L('gold', 2.6, 1.4, -3.8, 7, .2, vol=1)
    for r in (3.4, 6.4): arc(a, K, 0, 3, r, -42, 72, 4.2, -2); arc(a, 'hi_vio', 4, 1.5, r, -36, 66, 4.2, -2)
def stag(a):
    [(a.L('grey', 1.7, k * 2, -2, k * 4.6, -4.6, k * 5, -7.4, vol=0), a.L('grey', 1.5, k * 4.4, -4.4, k * 7.2, -5.2, vol=0)) for k in (-1, 1)]
    a.S('bone', -4, -2.4, 0, -4, 4, -2.4, 3.4, 1.4, 1.9, 6.6, 0, 7.4, -1.9, 6.6, -3.4, 1.4, vol=2); [a.R('hi_vio', x, -.8, 1.9, 1.9, vol=0, ink=False) for x in (-2.9, 1)]; [a.R(K, x, 4.8, 1, 1.3, vol=0, ink=False) for x in (-1.3, .4)]
def hoofs(n): return lambda a: [a.l('white', 3, 1.6, -7.4, y, -4.6, y) for y in ((0, 3.4) if n < 2 else (-2.4, 1, 4.4))] and None
ICONS = dict(
    # маги молнии
    h_thunder=both(nimbus(0), zz(y=3.4, k=.62), lambda a: [a.l('hi_time', 3, 1.4, x, 2.4, x - 1.6, 6.4) for x in (-3.6, 5.4)] and None), h_boltdown=both(lambda a: a.E('hi_time', 0, 6, 6.6, 2, vol=0) and None, zz(y=-.6)),
    h_fork=lambda a: ([(a.l(K, 0, 4, *p), a.l('hi_time', 3, 2.2, *p), a.l('hi_time', 4, 1, *p)) for p in ((-7, 1, -3, -1.4, -1, 1, 1, 0, 3.4, -5, 6.6, -6), (1, 0, 3.4, 4.4, 6.6, 5.6))], a.E('hi_time', .6, 0, 2.2, 2.2, vol=1)) and None,
    h_fork3=lambda a: ([(a.l(K, 0, 4, *p), a.l('hi_time', 3, 2.2, *p), a.l('hi_time', 4, 1, *p)) for p in ((-7, 0, -4, -2, -2.4, .6, 0, 0, 2, -5, 5.4, -6.6), (0, 0, 3, 1.4, 4.4, -1.4, 7.2, 0), (0, 0, 2, 5, 5.4, 6.6))], a.E('gold', -.4, 0, 2.6, 2.6, vol=1)) and None,
    h_cloud=both(nimbus(1), zz('hi_time', -3.4, 4, .5), zz('hi_time', 3.4, 4, .5)), h_tempest=both(lambda a: (a.E('grey', 0, -3.4, 7, 3.6, vol=1), arc(a, 'white', 3, 1.3, 4.4, 150, 330, 0, -3.4), a.E(K, 0, -3.4, 2, 1, vol=0, ink=False)) and None, zz('hi_time', -4.4, 3.2, .5), zz('hi_time', 0, 4, .62), zz('hi_time', 4.4, 3.2, .5)),
    # кнопка «Пропустить ход»
    h_skip=lambda a: ([a.P('hi_moon', x, -5.4, x + 5, 0, x, 5.4, vol=1) for x in (-6.4, -1)], a.R('hi_moon', 4.4, -5.4, 2.2, 10.8, vol=0)) and None,
    # маги
    h_portal=portal(), h_gates=both(at(portal(.72), -4, 0), at(portal(.72), 4, 0)), h_portals=both(at(portal(.8), 0, -1.4), lambda a: [a.E('hi_vio', x, 6, 1.7, 1.7, vol=0) for x in (-4.6, 0, 4.6)] and None),
    h_boulder=both(at(rock(.9), 0, 2), lambda a: a.P('hi_vio', -3, -3.6, 0, -7.6, 3, -3.6, vol=0) and None), h_hexup=lambda a: (a.P('brown', -5.6, 0, 5.6, 0, 5.6, 4, 0, 7, -5.6, 4, vol=1), a.P('green', 0, -5.4, 5.6, -2.4, 5.6, 1, 0, 4, -5.6, 1, -5.6, -2.4, vol=1), a.P('gold', -2.6, 0, 0, -4.4, 2.6, 0, vol=0)) and None,
    h_hole=lambda a: (a.E('hi_vio', 0, 0, 7, 3, vol=1), a.E(K, 0, 0, 3.6, 3.6, vol=0), arc(a, 'hi_vio', 4, 1.4, 4.4, 60, 240)) and None, h_chain=chainl('steel'), h_lock=lambda a: (arc(a, K, 0, 4.4, 3.4, -90, 90, 0, -2.6), arc(a, 'gold', 3, 2.2, 3.4, -90, 90, 0, -2.6), a.R('gold', -5, -1.6, 10, 8, vol=2), a.R(K, -1, .8, 2, 3.4, vol=0, ink=False)) and None,
    h_wave=wave(1), h_wave2=wave(2), h_tide=both(at(drop('aqua'), 0, -1.4, 0, .86), lambda a: [a.l('white', 4, 1.5, -6.4, y, -3, y - 1.4, 0, y, 3, y - 1.4, 6.4, y) for y in (4.4, 7)] and None), h_ocean=both(at(wave(2), 0, 1, 0, .9), lambda a: a.P('gold', -4.6, -3.4, -5, -7.6, -2.2, -5.6, 0, -8, 2.2, -5.6, 5, -7.6, 4.6, -3.4, vol=0) and None),
    h_flood=lambda a: (a.S('aqua', -7, 6.4, -7, -.6, -4.4, -2.6, -2, -.4, .6, -2.8, 3, -.4, 5.2, -2.4, 7, -.6, 7, 6.4, vol=2), a.l('white', 4, 1.5, -5.6, 2.4, -2, 1.2, 2, 2.4, 5.6, 1.2), [(a.l(K, 0, 3.2, x, -2.6, x, -6.4), a.P('white', x - 2, -5, x + 2, -5, x, -8, vol=0)) for x in (-4, 0, 4)]) and None, h_iceblock=both(lambda a: a.P('ice', -5.6, -4, -3, -6.6, 5.8, -5.4, 5.6, 5, 2, 6.6, -5.6, 5, vol=2) and None, skull('hi_moon', .6)), h_coldsword=blade('ice', 'silver', 40, 'white'), h_coldwound=both(blade('ice', 'silver', 40, 'white'), at(drop(), 4.4, 4, 0, .5)),
    h_graveice=grave('ice'), h_icicles=spike('ice', [(-4.6, -6, 0, 1.4), (0, -6, 0, 6.8), (4.6, -6, 0, 3)]), h_shards=spike('ice', [(-3.4, 5.6, -2.4, -3.6), (0, 6, 0, -7.4), (3.6, 5.6, 2.4, -4.6)]), h_icefist=both(at(hand('ice'), 0, 0), lambda a: None), h_water=both(drop('aqua'), plus()),
    h_slow=both(clock('copper' if 'copper' in M else 'gold', 'hi_time', (30, 110), 5.8), lambda a: [a.L('gold', 2, x, 4, x, y, vol=0) for x, y in ((-3, 7), (.4, 7.6), (3.6, 6))] and None), h_stop=both(clock('silver', 'navy', (0, 0), 6.6), lambda a: [a.R('ice', x, -3, 2, 6.4, vol=0) for x in (-3, 1)] and None), h_gift=hourglass,
    h_step=both(at(boot('hi_time'), 1.6, 1, 0, .86), lambda a: a.P('gold', -7.4, -2, -3, -5.6, -3, 1.6, vol=0) and None), h_rewind=both(at(clock('gold', 'hi_time', (0, 90), 6.2), 0, -1.6), lambda a: [(a.l(K, 0, 1.6, x, .6, x - 4.8, 4, x, 7.4, x, .6), a.P('white', x, .6, x - 4.8, 4, x, 7.4, vol=0)) for x in (6.4, 0)] and None), h_flow=both(at(drop('hi_time'), -3.6, 1.4, 0, .66), at(drop('hi_time'), 3.6, 1.4, 0, .66), lambda a: (a.l(K, 0, 3.4, -5, -4.6, 5, -4.6), a.l('hi_moon', 3, 1.6, -5, -4.6, 5, -4.6), a.P('hi_moon', 3.6, -7.2, 7, -4.6, 3.6, -2, vol=0), a.P('hi_moon', -3.6, -7.2, -7, -4.6, -3.6, -2, vol=0)) and None),
    h_skin=shld('grey', 'white'), h_golem=golem(), h_ispolin=golem('grey', 'hi_time', True), h_pact=both(scroll, at(drop(), 2.4, 2.6, 0, .62)), h_pact2=both(scroll, at(skull('hi_vio', .56), 2, 2.4)), h_soulfull=both(hrt('hi_vio'), skull('bone', .52, 0, -.6)),
    h_soulburst=both(lambda a: [a.l('lime', 4, 2, d(q)[0] * 3, d(q)[1] * 3, d(q)[0] * 7.4, d(q)[1] * 7.4) for q in range(0, 360, 45)] and None, skull('bone', .74)), h_grave=grave(), h_gravesoul=grave('grey', at(lambda a: a.S('ice', -2.6, 2, -2.6, -2, 0, -4, 2.6, -2, 2.6, 2, 1, .8, 0, 2.2, -1, .8, vol=1), 4, -4)), h_hexeye=both(lambda a: a.P('hi_dark', 0, -7.4, 7, 0, 0, 7.4, -7, 0, vol=1) and None, at(eye('hi_vio'), 0, 0, 0, .66)), h_demon=demon(False), h_demon2=demon(True),
    # паладины
    h_oath=both(shld('blue', cross=False), at(hrt(), 0, -.6, 0, .55)), h_stand=lambda a: (a.R('blue', -5, -7, 10, 14, vol=2), a.l('gold', 4, 1.4, -4, -5.6, 4, -5.6), a.l('gold', 4, 1.4, -4, 5.4, 4, 5.4), a.E('gold', 0, 0, 2, 2, vol=1)) and None, h_answer=both(at(shld('blue'), -1.6, 0, 0, .84), lambda a: a.P('red', 3, -3.6, 7.6, 0, 3, 3.6, vol=0) and None), h_fort=tower(), h_banner=flag(), h_banner2=both(flag('red'), at(lambda a: a.star(0, 0, 'glow', 3), 1, -2.2)),
    h_rescue=both(at(lambda a: (a.E('blue', 0, 0, 4.8, 4.8, vol=2), a.E('gold', 0, 0, 1.6, 1.6, vol=1)) and None, 2, 0), lambda a: [a.l('white', 4, 1.6, -7, y, -4, y) for y in (-3, 0, 3)] and None), h_rings=both(ring('gold', -2.6), ring('silver', 2.6)), h_rings3=both(at(ring('gold', -3), 0, 1.6), at(ring('silver', 3), 0, 1.6), at(ring('red', 0), 0, -2.4)),
    h_payback=both(at(blade(q=0), -4.2, 0, 0, .8), at(blade(q=0), 4.2, 0, 0, .8), at(blade('gold', 'red', 0), 0, 0, 0, .96)), h_avenge=both(blade(), at(drop(), 4, 3.4, 0, .6)), h_lightsword=both(blade('pearl' if 'pearl' in M else 'white', 'gold', 40, 'gold'), plus('lime', -4, -4)), h_palm=both(hand(), at(plus('lime', 0, 0), 0, 2.6)), h_lotus=lambda a: ([a.S('white', 0, 5, x * .8 - 1.6, 1, x, -6 + abs(x) * .7, x * .8 + 1.6, 1, vol=1) for x in (-5.4, 5.4, -2.6, 2.6, 0)], a.L('green', 2.4, -5, 5.8, 5, 5.8, vol=0)) and None,
    h_rise=lambda a: ([a.S('white', k * 1.4, 3, k * 3, -4.6, k * 7.2, -6.6, k * 6.4, -1, k * 3.4, 3.4, vol=1) for k in (-1, 1)], a.L('gold', 2.2, 0, -5.4, 0, 6.4, vol=0), a.L('gold', 2.2, -2.8, -1.6, 2.8, -1.6, vol=0)) and None, h_lantern=lambda a: (arc(a, 'iron', 2, 1.6, 2.6, -90, 90, 0, -4.4), a.R('gold', -4, -4.4, 8, 2, vol=0), a.R('glow', -3.2, -2.4, 6.4, 7, vol=1), a.R('gold', -4.4, 4.6, 8.8, 2, vol=0), a.l('flame', 2, 2, 0, 3, 0, -.4)) and None, h_noon=sun(1., True),
    h_flash=lambda a: a.P('glow', *[v for i in range(16) for v in (d(i * 22.5)[0] * (7.4 if i % 2 == 0 else 3.6), d(i * 22.5)[1] * (7.4 if i % 2 == 0 else 3.6))], vol=1) and None, h_ray=both(at(sun(.62), -3.6, -3.6), lambda a: (a.l(K, 0, 4.6, 0, 0, 7, 7), a.l('glow', 4, 2.6, 0, 0, 7, 7)) and None), h_dawn=both(at(sun(.96), 0, 2), lambda a: a.R('blue', -7, 3, 14, 4, vol=1) and None), h_pillar=lambda a: (a.R('glow', -2.6, -7.4, 5.2, 12, vol=1), a.E('gold', 0, 5, 6.4, 2.4, vol=1), a.l('white', 4, 1.6, 0, -7, 0, 3)) and None,
    h_seal=lambda a: (a.E('silver', 0, 0, 6.6, 6.6, vol=1), a.L('hi_time', 2, 0, -4.4, 0, 4.4, vol=0, ink=False), a.L('hi_time', 2, -3.4, -1, 3.4, -1, vol=0, ink=False)) and None, h_maul=lambda a: (a.L('wood', 2.2, -5, 6.4, 1.6, -1, vol=0), at(lambda b: b.R('steel', -5, -3.4, 10, 6.8, vol=2) and None, 2.4, -2.6, 38)(a)) and None, h_rush=rush(1), h_rush2=rush(2), h_rush3=rush(3), h_plate=both(plate, lambda a: a.l(K, 0, 1.8, 1, -4, -1.6, -1, 1.6, 1.4, -.6, 6) and None),
    h_glove=lambda a: (at(hand('steel'), 0, -1, 24, .9)(a), a.L('gold', 2.6, -5, 5, 1, 7, vol=0)) and None, h_axe=lambda a: (a.L('wood', 2.2, 0, 7.4, 0, -7, vol=0), [a.S('steel', k * 1, -5, k * 5.6, -7, k * 6.8, -2, k * 5.6, 2.4, k * 1, 0, vol=1) for k in (-1, 1)]) and None, h_scales=lambda a: (a.L('gold', 1.8, 0, -6.6, 0, 5.6, vol=0), a.L('gold', 1.8, -5.4, -5, 5.4, -5, vol=0), a.L('gold', 2.2, -2.6, 6.4, 2.6, 6.4, vol=0), [a.l('white', 3, 1, x, -4, x + k * 2, .6) for x in (-5, 5) for k in (-1, 1)], [a.S('gold', x - 2.8, .8, x + 2.8, .8, x, 3.8, vol=0) for x in (-5, 5)]) and None,
    h_laurel=lambda a: ([a.E('green', d(q)[0] * 5, d(q)[1] * 5, 2, 2, vol=1) for q in (-150, -115, -80, -45, 45, 80, 115, 150)], a.star(0, 0, 'glow', 3)) and None, h_arc=lambda a: (a.S('steel', -6.6, -4.6, -1, -7, 5, -4, 7, 2, 4.4, 6.8, 4.4, 1.6, 1.4, -2.4, -2.6, -4, vol=1), at(blade(), -2.4, 3, -40, .6)(a)) and None, h_whirl=swirl('steel'),
    # лучники
    h_scope=lambda a: (arc(a, K, 0, 3.6, 5, 0, 360), arc(a, 'gold', 3, 1.8, 5, 0, 360), [a.l('red', 3, 1.6, d(q)[0] * 3, d(q)[1] * 3, d(q)[0] * 7.4, d(q)[1] * 7.4) for q in (0, 90, 180, 270)], a.R('red', -.9, -.9, 1.8, 1.8, vol=0, ink=False)) and None, h_spyglass=lambda a: at(lambda b: (b.R('gold', -2, 0, 4, 7, vol=1), b.R('leath', -2.8, -4, 5.6, 5, vol=1), b.R('gold', -3.6, -7, 7.2, 3.4, vol=1)) and None, 0, 0, 45)(a),
    h_wanted=lambda a: (a.R('paper', -5, -6, 10, 13, vol=1), smallskull(a, 0, .6, .6), a.L('steel', 2, 0, -7.4, 0, -4.4, vol=0)) and None, h_iceeye=eye('blue'), h_arrowwing=shaft('gold', 45, lambda a: [a.S('white', k * 1, 1, k * 5.4, -2, k * 4.6, 2, k * 1, 4, vol=0) for k in (-1, 1)]), h_arrowsteel=shaft('steel', 45, None, 3), h_rain=both(*[at(shaft(q=180), x, y, 0, .74) for x, y in ((-4.6, -1.6), (0, 1.6), (4.6, -1.6))]), h_watch=both(at(eye('green'), 0, 2.4, 0, .86), at(shaft(q=90), 0, -4.6, 0, .76)),
    h_palisade=both(*[at(shaft(q=0), x, 0, 0, .86) for x in (-4.8, 0, 4.8)]), h_skirm=both(at(boot(), 1.4, 0, 0, .9), lambda a: [a.l('aqua', 4, 1.6, -7, y, -3.4, y) for y in (-2, 1, 4)] and None), h_smoke=gas('grey'), h_acid=gas('lime'), h_fog=lambda a: ([a.L('white', 2.4, x, y, x + 8.6, y, vol=0) for x, y in ((-6, -5), (-3, -1.4), (-6.4, 2.2), (-2.6, 5.8))]) and None, h_leafstep=both(at(boot('green'), 1, 0, 0, .86), lambda a: [a.S('lime', x, y, x + 1.6, y - 2.4, x + 3.6, y - 2.4, x + 2, y + .4, vol=0) for x, y in ((-7.4, 0), (-6.6, 6.4), (3, -4))] and None),
    h_firearrow=shaft('steel', 45, at(flame('flame', .66), 0, -5)), h_icearrow=shaft('ice', 45, at(lambda a: flake(a, 0, 0, 3.6, 0, 'ice', 1.6) and None, 0, -4)), h_moonarrow=both(at(moon, -2, -1.6, 0, .8), shaft('hi_moon', 45)), h_bombarrow=shaft('steel', 45, lambda a: (a.R('leath', -2.6, -4, 5.2, 5.4, vol=1), a.l('steel', 4, 1, -2.4, -2.4, 2.4, -2.4)) and None), h_mooncold=both(moon, at(lambda a: flake(a, 0, 0, 4, 0, 'ice', 1.6) and None, 3.4, .6)), h_stars=lambda a: ([a.L(m, w, 6.8, -6.8, x, y, vol=0) for m, w, x, y in (('hi_moon', 3.4, 0, 0), ('white', 1.6, 1, -1))], a.P('gold', *[v for i in range(10) for v in (-1.6 + d(i * 36)[0] * (5.8 if i % 2 == 0 else 2.6), 1.6 + d(i * 36)[1] * (5.8 if i % 2 == 0 else 2.6))], vol=1), a.E('glow', -1.6, 1.4, 1.4, 1.4, vol=0, ink=False)) and None,
    h_phoenix=bird('flame'), h_phoenix2=both(at(bird('flame'), 0, 1.4, 0, .72), back('gold', 6.6, 1.8)), h_falcon=bird('brown'), h_falconeye=both(at(bird('brown'), 0, -2, 0, .8), at(eye('red'), 0, 4.6, 0, .5)), h_eagle=both(bird('gold', 'white'), lambda a: a.E('white', 0, -3, 1.8, 1.8, vol=0) and None), h_wolf=wolf(), h_wolves=both(at(wolf('white'), -3.4, -1.6, 0, .74), at(wolf(), 3, 1.4, 0, .82)), h_pin=both(lambda a: a.S('hi_dark', -6, 6, -4.4, 3, -5, 0, -2, -2, 1, 0, 0, 3, 3, 6, vol=1) and None, at(shaft(q=200), 1.6, -1, 0, .9)),
    h_moonweb=lambda a: ([(a.l(K, 0, 2.8, 0, 0, d(q)[0] * 7, d(q)[1] * 7)) for q in range(0, 360, 60)], arc(a, K, 0, 3, 5, 0, 360, n=6), [(a.l('hi_moon', 3, 1.2, 0, 0, d(q)[0] * 7, d(q)[1] * 7)) for q in range(0, 360, 60)], arc(a, 'hi_moon', 4, 1.3, 5, 0, 360, n=6), a.E('white', 0, 0, 1.8, 1.8, vol=1)) and None,
    # скелеты
    h_bloodshield=both(shld('hi_blood', cross=False), at(drop('red'), 0, 0, 0, .56)), h_fangs=lambda a: (a.S('hi_blood', -6, -4, 0, -5.4, 6, -4, 5, 0, -5, 0, vol=1), [a.P('white', x - 1.6, -1, x + 1.6, -1, x, 5.4, vol=0) for x in (-3.2, 3.2)], a.E('red', 3.2, 6.4, 1.2, 1.4, vol=0, ink=False)) and None, h_reform=both(bone(45, 0, 2, 4.4), bone(-45, 0, 2, 4.4), skull('bone', .7, 0, -3)), h_notyet=both(hrt('lime'), skull('bone', .56, 0, -.6)), h_refuse=both(at(flame('green', 1.05), 0, 0), skull('bone', .66, 0, 2)),
    h_raise=both(at(grave(), -2, 0, 0, .82), at(hand('bone'), 4, 2.6, 14, .6)), h_forever=both(at(skull('bone', .9), 0, 1.6), lambda a: a.P('gold', -4.4, -2.6, -4.8, -7, -2, -5, 0, -7.6, 2, -5, 4.8, -7, 4.4, -2.6, vol=0) and None), h_skulls=both(skull('bone', .62, -3.6, 2.6), skull('bone', .62, 3.6, 2.6), skull('bone', .62, 0, -3.4)), h_bonefort=tower('bone'), h_dragon=lambda a: (a.S('bone', -6.4, 4, -5.4, -1.6, -1, -4, 6.8, -.6, 6, 2, 1.4, 2.6, 0, 5.4, vol=2), a.P('bone', -3.4, -2.6, -6.6, -7, -.6, -4, vol=0), a.R('flame', -.8, -2, 2, 1.8, vol=0, ink=False), [a.P('white', x, 2, x + 1.6, 2, x + .8, 4.4, vol=0) for x in (2.4, 4.6)]) and None,
    h_ribs=ribs(), h_ribspike=both(ribs(), lambda a: [a.P('hi_blood', k * 4.6, y, k * 7.6, y - 1.4, k * 4.8, y + 2, vol=0) for y in (-4, 0, 4) for k in (-1, 1)] and None), h_shed=both(bone(45, 0, 0, 5), bone(-45, 0, 0, 5)), h_petrify=both(eye('lime'), lambda a: a.S('grey', -7, 7, -5, 3.4, 0, 5, 5, 3.4, 7, 7, vol=1) and None), h_gaze=eye('hi_vio'), h_fear=skull('hi_vio', 1.05), h_dread=both(at(skull('hi_vio', .8), 0, -2), lambda a: [a.L('hi_dark', 1.9, x, 7, x * .8, 2.6, vol=0) for x in (-6, -3, 3, 6)] and None),
    h_horn=warhorn, h_stag=stag, h_nag=nag(x=.2, y=-.4, k=.86), h_nags=both(at(nag('grey', 'lime', mane=None), -2, -3, 0, .74), at(nag(mane=None), 1.4, 1.6, 0, .8)), h_wildhunt=nag('white', 'red', .2, -.4, .86, 'ice', 1.6), h_hunt=both(at(blade('steel', 'grey', 45), 1, -1), at(drop('red'), -3.6, 3, 0, .62)), h_doom=lambda a: (a.S('hi_dark', -6, 7, -6.4, 0, -4, -5.4, 0, -7.4, 4, -5.4, 6.4, 0, 6, 7, vol=2), a.S(K, -3.8, 4, -4, -1, 0, -4.4, 4, -1, 3.8, 4, vol=0, ink=False), [a.R('red', x, -1, 2.2, 1.7, vol=0, ink=False) for x in (-3, .8)], a.P('steel', -4.6, -4.4, -4.6, -7.8, -2, -6, 0, -8.4, 2, -6, 4.6, -7.8, 4.6, -4.4, vol=1)) and None, h_nighthand=both(hand('hi_vio'), lambda a: a.S('hi_dark', -7, 7, -4, 4.4, 0, 5.4, 4, 4.4, 7, 7, vol=1) and None), h_reap=scythe(), h_reap2=both(scythe('hi_blood'), lambda a: a.E('red', 4, 4, 1.6, 2, vol=0) and None), h_king=both(lambda a: a.P('gold', -6, 4, -6.4, -4, -3, -.6, 0, -6, 3, -.6, 6.4, -4, 6, 4, vol=1) and None, at(skull('bone', .4), 0, 2)), h_tusker=both(skull('bone', 1.), lambda a: [a.S('white', k * 3, 2, k * 7, 1, k * 7, -4, k * 5, -1, vol=0) for k in (-1, 1)] and None))

NAMES = {k.strip(): 'h_' + v for k, v in (z.split('=') for z in '''Скачок=portal;Поднять врага=lift;Врата=gates;Массовый скачок=portals;Огромная глыба=boulder;Перестройка поля=hexup;Тяготение=hole;Крепкие цепи=chain;Нерушимые оковы=lock;Водяной вал=wave;Великая волна=wave2;Ледяной плен=iceblock;Холодный клинок=coldsword;Стылая рана=coldwound;Могильный холод=graveice;Мерзлота=icicles;Ледяные осколки=shards;Удар инея=icefist;Живая вода=water;Сила прилива=tide;Воля океана=ocean;Разлив=flood;
Вязкое время=slow;Застывший миг=stop;Лишний миг=gift;Шаг в прошлое=step;Откат времени=rewind;Общий поток=flow;Сила грозы=thunder;Удар молнии=boltdown;Цепной разряд=fork;Цепная гроза=fork3;Грозовая туча=cloud;Великая буря=tempest;Кровавая сделка=pact;Сытость=soulfull;Взрыв душ=soulburst;Голос с того света=grave;Душа с того света=gravesoul;Чёрная метка=hexeye;Облик демона=demon;Истинный облик=demon2;
Клятва щита=oath;Живая стена=stand;Ответ щитом=answer;Последний рубеж=fort;Стяг обета=banner;Великое знамя=banner2;На помощь=rescue;Общая клятва=rings;Нерушимое братство=rings3;Расплата=payback;Кровь за кровь=avenge;Светлый клинок=lightsword;Возложение рук=palm;Чистый свет=lotus;Встань и сражайся=rise;Тёплый свет=lantern;Полдень=noon;Вспышка=flash;Луч зари=ray;Рассвет=dawn;Столп света=pillar;Изгнание нечисти=seal;Тяжёлый замах=maul;Натиск=rush;Сквозь строй=rush2;Лавина=rush3;Раскол доспеха=plate;Вызов на поединок=glove;Приговор=axe;Без пощады=scales;Слава победителя=laurel;Широкий взмах=arc;Вихрь стали=whirl;
Точный выстрел=scope;Дальний выстрел=spyglass;Метка добычи=wanted;Никуда не уйдёт=iceeye;Стрела насквозь=arrowsteel;Неотвратимая=arrowwing;Ливень стрел=rain;Стрела навстречу=watch;Никто не подойдёт=palisade;Шаг и выстрел=skirm;Дымная стрела=smoke;Едкий дым=acid;Туман=fog;Без следа=leafstep;Горящая стрела=firearrow;Стрела мороза=icearrow;Лунная стрела=moonarrow;Взрывная стрела=bombarrow;Лунная стужа=mooncold;Звездопад=stars;Огненная птица=phoenix;Туда и обратно=phoenix2;Сокол=falcon;В глаза=falconeye;Орёл=eagle;Верный волк=wolf;Два волка=wolves;Прибитая тень=pin;Лунная паутина=moonweb;
Кровавый щит=bloodshield;Ненасытность=fangs;Собраться заново=reform;Не время умирать=notyet;Смерть отказалась=refuse;Вставай=raise;Вечная служба=forever;Стая черепов=skulls;Костяной дракон=dragon;Костяное чудище=tusker;Окаменение=petrify;Взгляд=gaze;Страх=fear;Дурная слава=dread;Вопль=horn;Кошмар наяву=stag;Погоня=nag;Мёртвая скачка=nags;Дикая охота=wildhunt;Гон=hunt;Печать гибели=doom;Круговой взмах=reap;Последний взмах=reap2;Воля короля=king'''.replace('\n', '').split(';'))}
assert set(NAMES.values()) - {'h_lift'} <= set(ICONS), set(NAMES.values()) - set(ICONS)                         # h_lift нарисован в icons2.py
