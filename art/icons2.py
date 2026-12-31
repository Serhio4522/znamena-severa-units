"""Значки, перерисованные заново: на каждом видно, что делает способность. Мерка 16x16, рисуется вдвое подробнее.
Посмотреть: python -B icons2.py out.png [имя …]. Перекрывают прежние с тем же именем (icons.py, hero/heroicons.py)."""
import math
import branch
from kit import INK, d
from skeletons import smallskull
import sys; from branch import ART; sys.path[:0] = [str(ART / 'hero')]
import heroicons
K = INK


def arr(a, x, y, q, L=11, head='steel', shaft='wood', fl='red', k=1.):
    """стрела остриём по углу q (0 — вверх), остриё в (x, y)"""
    with a.at(x, y, q, k):
        a.L(shaft, 1.3, 0, 3, 0, L, vol=0)
        for s in (-1, 1): a.P(fl, s * .4, L - 3.4, s * 2, L - 1.8, s * 2, L + 1, s * .4, L - .6, vol=0)
        a.P(head, 0, 0, 2.2, 4, 0, 3, -2.2, 4, vol=0); a.l('white', 4, .5, -.4, 1.2, -1.2, 3)
def bolt(a, m, *p, w=1.6): a.L(m, w + .8, *p, vol=0); a.l('white', 4, w * .55, *p)
def zag(a, x, y, u, v, n=4, k=1.1, w=1.1, m='aqua'):
    p = []; dx, dy = u - x, v - y; l = math.hypot(dx, dy)
    for i in range(n + 1): s = 0 if i in (0, n) else (k if i % 2 else -k); p += [x + dx * i / n - dy / l * s, y + dy * i / n + dx / l * s]
    bolt(a, m, *p, w=w)
def man(a, x, y, m='dusk', k=1., q=0):
    """фигурка-силуэт"""
    with a.at(x, y, q, k): a.S(m, -2.4, 4, -2.6, -.6, 0, -1.8, 2.6, -.6, 2.4, 4, vol=1); a.E(m, 0, -3.2, 1.8, 1.8, vol=1)
def shield_(a, x, y, k=1., m='blue', t='gold', cross=True):
    with a.at(x, y, 0, k):
        a.S(t, -5.6, -6, 0, -7, 5.6, -6, 5.4, 1.4, 0, 7, -5.4, 1.4, vol=1); a.S(m, -4.4, -4.8, 0, -5.6, 4.4, -4.8, 4.2, 1, 0, 5.4, -4.2, 1, vol=2, ink=False)
        if cross: a.l(t, 4, 1.3, 0, -4.2, 0, 3.8); a.l(t, 4, 1.3, -3.2, -1.4, 3.2, -1.4)
def arc(a, m, t, w, r, q0, q1, x=0, y=0, n=14, sq=1): a.l(m, t, w, *[v for i in range(n + 1) for v in (x + d(q0 + (q1 - q0) * i / n)[0] * r, y + d(q0 + (q1 - q0) * i / n)[1] * r * sq)])
def swoosh(a, r, q0, q1, m='white', w=2.2, x=0, y=0):
    """след взмаха: серп, к концу шире"""
    o = [(x + d(q0 + (q1 - q0) * i / 14)[0] * r, y + d(q0 + (q1 - q0) * i / 14)[1] * r) for i in range(15)]; n = [(x + d(q0 + (q1 - q0) * i / 14)[0] * (r - w * (i / 14) ** .7), y + d(q0 + (q1 - q0) * i / 14)[1] * (r - w * (i / 14) ** .7)) for i in range(14, -1, -1)]; a.P(m, *[c for p in o + n for c in p], vol=0)
def sword_(a, x, y, q, k=1., m='steel', g='gold'):
    with a.at(x, y, q, k): a.P(m, -1.5, 2, -1.5, -7, 0, -9.4, 1.5, -7, 1.5, 2, vol=0); a.flat(m, 1, .2, 2, .2, -8, 1.2, -6.8, 1.2, 2); a.l('white', 4, .6, -.9, 1, -.9, -6.6); a.L(g, 1.7, -3.4, 2.4, 3.4, 2.4, vol=1); a.L('leath', 1.5, 0, 3.2, 0, 6.2, vol=0); a.E(g, 0, 6.8, 1.1, 1.1, vol=1)
def spark(a, x, y, r, m='white'): a.l(m, 4, .8, x - r, y, x + r, y); a.l(m, 4, .8, x, y - r, x, y + r)
def burst(a, x, y, r, m='gold', n=8, h=.45): a.P(m, *[c for i in range(n * 2) for c in (x + d(180 / n * i)[0] * (r if i % 2 == 0 else r * h), y + d(180 / n * i)[1] * (r if i % 2 == 0 else r * h))], vol=1)
def lines(a, *q): [a.l('white', 4, .9, *z) for z in q]
def crack(a, *p): a.l(K, 0, .9, *p)
def turnback(a, x, y, r, m='gold', q0=60, q1=330, w=1.6):
    arc(a, m, 3, w, r, q0, q1, x, y); u, v = d(q0); s, t = -v, u; hx, hy = x + u * r, y + v * r; a.P(m, hx - s * 2.6, hy - t * 2.6, hx + u * 2.2 + s, hy + v * 2.2 + t, hx - u * 2.2 + s, hy - v * 2.2 + t, vol=0)


# ---------------- стрелы и стрелки
def pierce(a):
    """болт пробил железную плиту"""
    a.P('steel', -1, -7.4, 3.6, -5.6, 3.6, 7.4, -1, 5.6, vol=2); a.E(K, 1.2, 0, 1.9, 3, vol=0, ink=False); [a.l('steel', 0, .8, *z) for z in ((1.2, -3, 0, -5), (2, 2.6, 3, 4.6), (.6, 2.6, -.4, 4))]; arr(a, 7.4, 0, 90, 13, 'gold', 'wood', 'gold', 1.05)
def through(a):
    """стрела прошла сквозь двоих и летит дальше"""
    man(a, -3.2, .4, 'red', 1.4); man(a, 3.2, .4, 'red', 1.4)
    for x in (-3.2, 3.2): burst(a, x + 1.6, .8, 2.6, 'gold', 6)
    arr(a, 8, .8, 90, 14, 'white', 'gold', 'gold', .95); lines(a, (-7.6, -2.4, -5.8, -2.4), (-7.6, 4, -5.8, 4))
def unavoid(a):
    """стрела сама заворачивает к цели"""
    a.E('ruby', 3.6, 3.4, 4, 4, vol=1); a.E('white', 3.6, 3.4, 2.6, 2.6, vol=0, ink=False); a.E('ruby', 3.6, 3.4, 1.3, 1.3, vol=0, ink=False); arc(a, 'aqua', 3, 1.4, 6.6, -80, 60, -1, 2.4); arc(a, 'white', 4, .6, 6.6, -80, 60, -1, 2.4); arr(a, 4, 3.6, 150, 7, 'white', 'gold', 'aqua', .9)
def rain(a): [arr(a, x, y, 180, 8, 'steel', 'wood', f, .86) for x, y, f in ((-5, 4, 'red'), (5, 3, 'red'), (0, 7.4, 'gold'))]
def meet(a):
    """глаз следит, стрела наготове: кто подошёл, тот получил"""
    a.S('white', -7.4, 2.4, -3, -1.4, 3, -1.4, 7.4, 2.4, 3, 6, -3, 6, vol=1); a.E('green', 0, 2.2, 3, 3.2, vol=1); a.E(K, 0, 2.2, 1.3, 1.8, vol=0, ink=False); a.tone('white', 4, -1, 1); arr(a, 7.2, -5, 90, 11, 'steel', 'wood', 'red', .95)
def palisade(a):
    """частокол стрел перед собой"""
    [arr(a, x, y, q, 8, 'steel', 'wood', 'red', .8) for x, y, q in ((-6, -5.6, -14), (0, -7.4, 0), (6, -5.6, 14))]; a.S('leath', -7.6, 7, -6, 3.4, 0, 2.2, 6, 3.4, 7.6, 7, vol=2)
def bowstep(a):
    """выстрел на ходу: сапог и стрела"""
    a.S('leath', -4, -3.4, .6, -3.4, .8, 3, 5, 4.6, 5.2, 7.2, -4.4, 7.2, vol=2); a.L('dfur', 1.6, -4.4, -3.4, 1, -3.4, vol=0); a.L('brown', 1.2, -4.4, 7.2, 5.2, 7.2, vol=0); arr(a, 7.4, -5.2, 90, 11, 'steel', 'wood', 'red', .9); lines(a, (-7.6, 1, -5.6, 1), (-7.6, 4, -5.6, 4))
def pinned(a):
    """стрела прибила тень к земле"""
    a.S('viol', -7.4, 5, -4, 2, 1, 3, 5, 1.6, 7.4, 5, 3, 7.4, -4, 7.4, vol=1); a.E(K, 0, 4.8, 2.6, 1.1, vol=0, ink=False); arr(a, 0, 5.2, 205, 12, 'steel', 'wood', 'red', .95)
def scope3(a):
    a.E('red', 0, 0, 6.6, 6.6, vol=1); a.E('white', 0, 0, 4.8, 4.8, vol=0, ink=False); a.E('red', 0, 0, 3, 3, vol=0, ink=False); a.E('white', 0, 0, 1.2, 1.2, vol=0, ink=False); arr(a, 0, 0, 225, 9, 'steel', 'wood', 'gold', .95)
def far(a):
    """далёкая цель и длинный перелёт"""
    [a.l('white', 4, .9, *z) for z in ((-6.4, 1.6, -4.8, -1.4), (-3.6, -3.2, -1.4, -4.4), (.4, -4.6, 2.2, -3.6))]; a.E('ruby', 5.2, 3.4, 2.8, 2.8, vol=1); a.E('white', 5.2, 3.4, 1.2, 1.2, vol=0, ink=False); arr(a, 5, 2.4, 145, 6, 'steel', 'wood', 'red', .7); a.L('wood', 1.4, -7, -1.4, -4.2, 2.6, -6.4, 7, vol=0); a.l('white', 4, .6, -7, -1.4, -6.4, 7)
# ---------------- молнии
def orb(a, x, y, r=1.9): a.E('blue', x, y, r, r, vol=1); a.tone('white', 4, x - .4, y - .4)
def chain3(a): zag(a, -5.4, -4.8, 4.8, -1.6); zag(a, 4.8, -1.6, -3.2, 5.6); [orb(a, *q) for q in ((-5.4, -4.8), (4.8, -1.6), (-3.2, 5.6))]
def chain5(a): [zag(a, 0, 0, x, y, 3, .9, 1) for x, y in ((-5.6, -5), (5.6, -5), (6, 4.4), (-6, 4.4))]; [orb(a, x, y, 1.6) for x, y in ((-5.6, -5), (5.6, -5), (6, 4.4), (-6, 4.4))]; a.E('white', 0, 0, 2.4, 2.4, vol=1)
def strike(a): a.S('rock', -7, 6.8, -4.4, 4.8, 0, 5.6, 4.4, 4.8, 7, 6.8, vol=1); a.P('aqua', 2.6, -7.8, -3.6, .4, -.4, .4, -1.8, 6.4, 4.4, -1.8, 1, -1.8, 4.6, -7.8, vol=0); a.l('white', 4, .9, 2.8, -6.6, -1.6, -.4); [a.l('white', 4, .8, *z) for z in ((-3.4, 3.4, -5.4, 2), (1.6, 3.8, 4, 2.6))]
# ---------------- ближний бой
def rush(n):
    def f(a):
        """щит несётся вперёд"""
        lines(a, (-7.8, -3.6, -4, -3.6), (-7.8, 0, -5, 0), (-7.8, 3.6, -4, 3.6)); shield_(a, 2, 0, .95)
    def g(a):
        """проходит между двумя врагами"""
        man(a, 0, -4.4, 'red', .85); man(a, 0, 5, 'red', .85); a.P('gold', -7.6, -1.5, 2.2, -1.5, 2.2, -3.6, 7.6, 0, 2.2, 3.6, 2.2, 1.5, -7.6, 1.5, vol=1); a.l('white', 4, .7, -7, -.8, 2.6, -.8)
    def h(a):
        """трое идут стеной"""
        [shield_(a, x, y, .6) for x, y in ((-2, -4), (-2, 4.4), (3.4, .2))]; lines(a, (-8, -4, -6, -4), (-8, 0, -3, 0), (-8, 4.4, -6, 4.4))
    return (f, g, h)[n]
def wide(a): swoosh(a, 7.6, -80, 85, 'white', 3.2, 0, 2.6); swoosh(a, 6.4, -50, 80, 'ice', 1.6, 0, 2.6); sword_(a, .6, 4.4, 62, .82)
def whirl(a): swoosh(a, 7.6, 100, 330, 'white', 2.4); swoosh(a, 7.6, -80, 60, 'ice', 2.4); sword_(a, 0, .4, 42, .7)
def breakplate(a):
    a.S('steel', -4.4, -6.6, -1.6, -4.6, 1.6, -4.6, 4.4, -6.6, 7, -4, 5.6, 1, 4.6, 6.6, -4.6, 6.6, -5.6, 1, -7, -4, vol=3); a.l('gold', 3, .9, -4.4, -6.4, -1.6, -4.4, 1.6, -4.4, 4.4, -6.4); a.P(K, .6, -4.6, 2.2, -1, -.4, .8, 1.6, 6.6, 0, 6.6, -2.2, 1, .2, -1, -1, -4.6, vol=0, ink=False); burst(a, 5.4, -5, 3, 'gold', 6)
def falling(a):
    """сбит с ног: лежит, над ним звёзды"""
    with a.at(1, 3.6, 78): a.S('dusk', -2.4, 5, -2.6, -.6, 0, -1.8, 2.6, -.6, 2.4, 5, vol=1); a.E('skin', 0, -3.4, 2.2, 2.2, vol=1)
    a.L('rock', 1.4, -7.4, 7, 7.4, 7, vol=0); [a.star(x, y, 'gold', 2) for x, y in ((3.4, -4), (6.6, -1.4), (0, -2.2))]; arc(a, 'white', 4, 1, 5.6, 280, 350, -1, 1)
def weak(a):
    """сломанный меч и стрелка вниз"""
    with a.at(-1.6, 1, 0): a.P('steel', -1.6, 2, -1.6, -2.4, -.4, -1.4, .4, -3, 1.6, -1.8, 1.6, 2, vol=0); a.L('gold', 1.7, -3.6, 2.6, 3.6, 2.6, vol=1); a.L('leath', 1.6, 0, 3.4, 0, 6, vol=0)
    with a.at(-3.6, -4.6, -28): a.P('steel', -1.5, 2, -.4, .8, .6, 2.2, 1.5, .8, 1.5, -1.4, 0, -3.2, -1.5, -1.4, vol=0)
    a.P('red', 3.4, -4.6, 6, -4.6, 6, .6, 7.8, .6, 4.7, 4.6, 1.6, .6, 3.4, .6, vol=1)
def scrap(a):
    """вихрь несёт доску, камень и гвозди"""
    [arc(a, m, t, w, r, q, q + 200, sq=.8) for m, t, w, r, q in (('ice', 3, 1.2, 7, 200), ('white', 4, .9, 4.6, 20))]
    with a.at(-2.4, -2.4, 34): a.R('wood', -4, -1.4, 8, 2.8, vol=1); a.l('wood', 1, .6, -3, 0, 3, 0)
    a.P('rock', 1.4, 1, 4.4, 0, 6, 2.6, 4, 5, 1.4, 4, vol=2); a.L('steel', 1, -5, 4.6, -2, 5.6, vol=0); a.L('steel', 1, 3, -6, 5.6, -4, vol=0)
# ---------------- птицы и звери
def bird(a, m, belly, beak='gold', eye=False, x=0, y=0, k=1.):
    """птица грудью к нам, крылья вразлёт"""
    with a.at(x, y, 0, k):
        for s in (-1, 1): a.S(m, s * 1, -1.6, s * 4, -4.8, s * 8, -6.6, s * 7.6, -2.6, s * 6.4, -1.8, s * 6.4, .6, s * 5, .4, s * 4.6, 2.6, s * 1.6, 2.6, vol=2); [a.l(m, 1, .7, s * 2.4, z, s * 6.6, z - 2.6) for z in (.4, -1.4)]
        a.P(m, -2, 3, 2, 3, 3, 7.6, 0, 6.6, -3, 7.6, vol=1); a.S(m, -2.4, 3.6, -2.6, -1, 0, -2.6, 2.6, -1, 2.4, 3.6, 0, 5, vol=2); a.S(belly, -1.4, 3, -1.4, 0, 0, -.6, 1.4, 0, 1.4, 3, 0, 4, vol=1, ink=False); a.E(m, 0, -4, 2.5, 2.5, vol=2)
        a.P(beak, -.9, -3.8, .9, -3.8, 0, -1.6, vol=0); [a.tone('red' if eye else 'white', 4, s * 1.1, -4.6) for s in (-1, 1)]
def phoenix(a): [a.P('flame', x - 1.2, 6, x, 8, x + 1.2, 6, vol=0) for x in (-2.4, 2.4)]; bird(a, 'flame', 'gold'); [a.l('gold', 4, .8, 0, -6, x, -8) for x in (-1.4, 0, 1.4)]
def phoenixback(a): bird(a, 'flame', 'gold', k=.72, y=.4); turnback(a, 0, 0, 7, 'gold', 200, 420, 1.3)
def eyes_out(a): bird(a, 'brown', 'bone', k=.86, y=-1.2); [a.l('red', 3, 1.2, x, 4.4, x - .6, 7.6) for x in (-2.6, 0, 2.6)]
def wolf(a, x=0, y=0, k=1., m='grey'):
    with a.at(x, y, 0, k):
        [a.P(m, s * 1.6, -3.6, s * 5.4, -7.6, s * 5.8, -1, vol=1) for s in (-1, 1)]; a.S(m, -5.6, -2, 0, -4.6, 5.6, -2, 6.8, 2, 3.4, 3.4, 2, 7, -2, 7, -3.4, 3.4, -6.8, 2, vol=2); a.S('white', -2, 2, 0, .4, 2, 2, 1.6, 6.4, -1.6, 6.4, vol=1, ink=False); a.E(K, 0, 5, 1.4, 1, vol=0, ink=False); [a.P('gold', s * 1.4, .6, s * 4, -1, s * 3.6, .9, vol=0, ink=False) for s in (-1, 1)]
def wolves(a): wolf(a, 3, -2, .68, 'dfur'); wolf(a, -2.4, 1.6, .78)
# ---------------- магия и чудеса
def pillars(a):
    """камни встают из земли по кругу"""
    pts = [c for q in range(30, 390, 60) for c in (d(q)[0] * 7.4, 3 + d(q)[1] * 4.4)]; a.P('green', *pts, vol=1); a.P('rock', -3.4, 3, -3.4, -4, 0, -5.4, 3.4, -4, 3.4, 3, 0, 4.4, vol=2); a.P('lime', -3.4, -4, 0, -5.4, 3.4, -4, 0, -2.6, vol=0); a.P('gold', 6.2, -7.4, 8, -4.4, 4.4, -4.4, vol=0); a.L('gold', 1.2, 6.2, -4.4, 6.2, -1.6, vol=0)
def boulder(a): a.S('rock', -6, -1, -4.6, -6, 1, -7.4, 6, -4.4, 6, 1.4, 2, 4, -4, 3.4, vol=4); [a.l('rock', 0, .9, *z) for z in ((-3, -5, 0, -2, -1, 2), (0, -2, 4, -3))]; a.l('white', 4, .9, -4, -4.4, -2, -6); a.L('dusk', 1.5, -5.6, 7, 5.6, 7, vol=0); lines(a, (-7.4, 4.6, -7.4, 1.8), (7.6, 5, 7.6, 2.4))
def hole(a):
    """всё затягивает в чёрную воронку"""
    [arc(a, m, t, w, r, q, q + 150) for m, t, w, r, q in (('viol', 3, 1.6, 6.8, 0), ('viol', 3, 1.6, 6.8, 180), ('white', 4, .8, 5.2, 70), ('white', 4, .8, 5.2, 250))]; a.E('viol', 0, 0, 3.9, 3.9, vol=0); a.E(K, 0, 0, 3, 3, vol=0, ink=False); [a.R('rock', x, y, 1.8, 1.8, vol=0) for x, y in ((-7.6, -5), (6, 4.6))]
def stepback(a):
    """часы, стрелка назад и сапог"""
    turnback(a, 0, -.4, 6.8, 'gold', 300, 580, 1.4); a.S('aqua', -2.6, -4, 1, -4, 1.2, 1, 4.2, 2.2, 4.2, 4.4, -2.8, 4.4, vol=2); a.l('white', 4, .8, -1.6, -3, -1.6, 2)
def share(a):
    """одно ускорение на двоих"""
    [man(a, x, 2.6, 'aqua', 1.05) for x in (-4.6, 4.6)]; a.E('gold', 0, -4, 3.4, 3.4, vol=1); a.E('white', 0, -4, 2.2, 2.2, vol=0, ink=False); a.l(K, 0, .8, 0, -5.6, 0, -4, 1.4, -4); [a.l('white', 4, .8, s * 3.8, -4.4, s * 6, -3.6, s * 6.2, -2) for s in (-1, 1)]
def melt(a):
    """часы текут: время вязнет"""
    a.S('gold', -6.4, -3, -3, -7, 3, -7, 6.4, -3, 6, 2, 4.4, 3, 4, 7.4, 2.4, 7.4, 2, 4, 0, 4, -.6, 6, -2.4, 6, -3, 3.4, -6, 2, vol=2); a.E('white', 0, -2, 4, 3.8, vol=0, ink=False); a.l(K, 0, .9, 0, -4.8, 0, -2, 2.2, -1)
def handlight(a):
    """ладонь лечит светом"""
    burst(a, 0, -3.4, 5.6, 'gold', 8, .5); a.E('white', 0, -3.4, 2, 2, vol=0, ink=False); a.S('skin', -6.6, 1, -4, 2.6, 4, 2.4, 6.8, .6, 6, 4, 2, 6.2, -3, 6.4, vol=2); a.R('blue', -7.4, 4.4, 4.4, 3.2, vol=1)
def fogs(a): [a.L(m, w, *z, vol=1) for m, w, z in (('white', 3, (-6, -4, -1, -5.4, 4, -4)), ('ice', 3, (-4, -.2, 1, .8, 6, -.4)), ('white', 3, (-6, 4, 0, 3, 4.6, 4.4)))]
def rise_hand(a):
    """костяная рука лезет из могилы"""
    a.S('brown', -7.4, 7.2, -5, 3.6, 0, 2.8, 5, 3.6, 7.4, 7.2, vol=2); a.L('bone', 2.2, 0, 4, 0, -.6, vol=1); a.S('bone', -2.6, -.6, 2.6, -.6, 2.4, -3, -2.4, -3, vol=1); [a.L('bone', 1.2, x * .6, -3, x, -7, vol=0) for x in (-2.8, -1, 1, 2.8)]; a.L('bone', 1.2, 2.4, -1.4, 5, -3, vol=0); [a.l('lime', 4, .9, *z) for z in ((-6, 2, -6, -1), (6, 1.4, 6, -.6))]
def again(a): smallskull(a, 0, .4, .72); turnback(a, 0, 0, 6.8, 'lime', 60, 340, 1.5)
def shedbones(a): [a.L('bone', 1.6, *z, vol=0) for z in ((-1.4, -1.4, -6, -6), (1.4, -1.4, 6, -6), (-1.4, 1.6, -6, 6.4), (1.4, 1.6, 6, 6.4))]; [a.E('bone', x, y, 1.4, 1.4, vol=1) for x, y in ((-6, -6), (6, -6), (-6, 6.2), (6, 6.2))]; burst(a, 0, 0, 3.6, 'gold', 8)
def wall3(a): [shield_(a, x, y, k) for x, y, k in ((-4.6, .8, .74), (4.6, .8, .74), (0, 0, .92))]
def lift(a):
    """врага подняло над землёй"""
    man(a, 0, -2.6, 'red', 1.15); [a.L('gold', 1.2, *z, vol=0) for z in ((-4, -4.4, 4, .2), (4, -4.4, -4, .2))]; a.E('viol', 0, 6.2, 6.4, 1.6, vol=0); [a.P('white', x - 1.4, 4.4, x, 2.2, x + 1.4, 4.4, vol=0) for x in (-5.4, 5.4)]
def haythrow(a):
    """охапка сена на вилах"""
    a.L('wood', 1.8, -6.6, 6.8, -.6, .8, vol=1); a.L('steel', 1.3, -3, -1.4, 2.4, 3.6, vol=0); [a.L('steel', 1.3, x, y, x + 3.6, y - 3.6, vol=0) for x, y in ((-3, -1.4), (-.4, 1), (2.4, 3.6))]
    a.S('gold', -3.4, -3, -1.6, -5.4, 1.6, -5.6, 3, -7.4, 6, -5.8, 6.4, -2.6, 7.4, 0, 4.6, 2, 2, .8, -.6, .4, vol=2, lift=-1)
    for i in range(16): q = i * 2.4; r = 1.4 + 3.6 * ((i * .618) % 1); x, y = 2 + math.cos(q) * r, -2.6 + math.sin(q) * r; a.l('gold', (1, 3, 2, 4)[i % 4], .8, x, y, x + math.cos(q + .5) * 3, y + math.sin(q + .5) * 3)
ICONS = dict(hay=haythrow, pierce=pierce, weak=weak, knock=falling, debris=scrap, h_arrowsteel=through, h_arrowwing=unavoid, h_rain=rain, h_watch=meet, h_palisade=palisade, h_skirm=bowstep, h_pin=pinned, h_scope=scope3, h_spyglass=far, h_fork=chain3, h_fork3=chain5, h_boltdown=strike,
             h_rush=rush(0), h_rush2=rush(1), h_rush3=rush(2), h_arc=wide, h_whirl=whirl, h_plate=breakplate, h_falcon=lambda a: bird(a, 'brown', 'bone'), h_eagle=lambda a: bird(a, 'dfur', 'white'), h_phoenix=phoenix, h_phoenix2=phoenixback, h_falconeye=eyes_out, h_wolf=wolf, h_wolves=wolves,
             h_hexup=pillars, h_boulder=boulder, h_hole=hole, h_step=stepback, h_flow=share, h_slow=melt, h_palm=handlight, h_fog=fogs, h_raise=rise_hand, h_reform=again, h_shed=shedbones, h_stand=wall3, h_lift=lift)
if __name__ == '__main__':
    import icons; icons.build()


# ---- Долина великанов: шаман и мамонт (31.12)
def _pebble(a, x=0, y=0, k=1.):
    with a.at(x, y, 0, k): a.P('iron', -5.4, -2, -2.4, -6.4, 3.4, -5.8, 6, -.6, 4, 5.2, -2.6, 5.8, -6, 2, vol=2); a.l(K, 0, 2.6, -2.2, 3, 0, -3.2, 2.2, 3); a.l('aqua', 3, 1.5, -2.2, 3, 0, -3.2, 2.2, 3)
def ward(a): _pebble(a, 0, 1, .98); [a.l('aqua', 4, 1, x, y, x * 1.25, y * 1.25) for x, y in ((-5.6, -5.4), (5.8, -5), (0, -7))]
def herbs(a):
    for q in (-32, 0, 32):
        with a.at(0, 5, q): a.l('green', 1, 1.6, 0, 0, 0, -10); [a.S('lime', 0, y, k * 3.4, y - 2.6, k * 3, y + .8, vol=1) for y in (-3, -6.4) for k in (-1, 1)]; a.S('lime', -1.6, -9, 0, -12.4, 1.6, -9, vol=1)
    a.L('leath', 2.2, -2.6, 4.4, 2.6, 4.4, vol=0)
def cauldron(a): [a.E('lime', x, y, r, r, vol=1) for x, y, r in ((-2.6, -4.6, 1.7), (1.4, -6.4, 2), (3.6, -3.6, 1.3))]; a.S('iron', -5.8, -1, -6.4, 3, -3.4, 7, 3.4, 7, 6.4, 3, 5.8, -1, vol=3); a.E('lime', 0, -1, 5.2, 1.5, vol=0); a.L('iron', 1.8, -6.2, -1.2, 6.2, -1.2, vol=1)
def drum(a): a.L('wood', 1.8, 2.6, -2.6, 7, -7, vol=0); a.E('leath', -1, 1, 6.2, 6.2, vol=2); a.E('tan', -1, 1, 4.8, 4.8, vol=2); a.l('red', 2, 1.6, -3.4, 2.8, -1, -1.6, 1.4, 2.8); a.E('red', 2.6, -2.6, 2, 2, vol=1)
def encore(a): arc(a, K, 0, 3.6, 5.2, 40, 330); arc(a, 'gold', 3, 1.9, 5.2, 40, 330); a.P('gold', 0, -8.4, 5.4, -5.6, 1, -2, vol=1); a.l('red', 3, 2, 0, -2, 0, 1.4); a.E('red', 0, 3.8, 1.1, 1.1, vol=0)
def _tusk(a, q=0, x=0, y=0, k=1.):
    with a.at(x, y, q, k): a.S('bone', -6, -1, -5.4, 3, 0, 5.4, 5, 2.6, 7, -5, 3.6, .2, 0, 1.8, -3, .2, -3.4, -2.4, vol=2); a.L('gold', 2, -6, -1.4, -3, -2.6, vol=0)
def tuskrush(a): _tusk(a, 0, 1.4, -1.4, .96); lines(a, (-7, 4.6, -2.6, 6.2), (-7.4, -5, -3, -5.4), (-5, 7.4, 1, 7.4))
def tuskflip(a): _tusk(a, -8, -1, 2.4, .9); man(a, 1, -4.6, 'red', .62, 120); arc(a, 'white', 4, 1.1, 6.6, -10, 80, 0, -1)
ICONS.update(ward=ward, herbs=herbs, cauldron=cauldron, drum=drum, encore=encore, tuskrush=tuskrush, tuskflip=tuskflip)
