"""Бойцы четырёх веток, для которых ещё нет готовых спрайтов: Крестьянин, Ополченец, Церковь, Пастух.
Собраны из общих деталей по таблице F, пока бета. Картинки для unit_trees_v7 делает pics.py, в игру их переносит znamena-severa-game/tools/export.py."""
import math, sys
from pathlib import Path
ART = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ART), str(ART / 'skeleton'), str(ART / 'spirit'), str(ART / 'sorcerer'), str(ART / 'trapper')]
import numpy as np
import engine, rig, bows as bows_
from engine import Fighter
from kit import d, ramp, M, INK, OX as OX_, OY as OY_
from units import legs, face, beard, lip, torso, skirt, belt, cape, pads, furcollar, pouch, feather, ring, chain, crown
from holy import singer
from archers import scarf, hoodback, bow, shaft
K = INK


def cross(a, m, w, x, y0, y1, h, y, vol=1):
    """крест одним куском: стойка и перекладина под общей обводкой, без линии между ними"""
    a.put(m, a._line(w, [(x, y0), (x, y1)]) | a._line(w, [(x - h, y), (x + h, y)]), vol=vol)


# ---------------- оружие: рука в (0, 0), остриё вверх
def stick(a, L=26, m='wood', w=2.8, lo=6): a.L(m, w, 0, lo, 0, -L, vol=1)
BLADE = dict(                                                # лезвие вправо от древка: щека, острый верхний рог, дуга, нижний рог
    wood=((1, -3), (5, -3.8), (9.4, -6.8), (11, -3), (11.2, 1), (10, 5.6), (5.6, 3.4), (1, 3)), beard=((1, -3.2), (6, -3.8), (10.4, -7.2), (12.2, -2.6), (12.6, 2.6), (11, 9.6), (8.4, 6.6), (5.6, 3.2), (1, 3)),
    broad=((1, -2.6), (4, -3.2), (6.6, -6), (8.4, -11.4), (12, -6.4), (13.4, 0), (12, 6.4), (8.4, 11.4), (6.6, 6), (4, 3.2), (1, 2.6)))
EDGE = dict(wood=(2, 6), beard=(2, 6), broad=(3, 8))
def blade(a, m, y, s=1, kind='broad', k=1):
    q = BLADE[kind]; i, j = EDGE[kind]; a.P(m, *[c for u, v in q for c in (k * u * s, y + v * s)], vol=2)
    a.l(m, 1, 1.2, *[c for u, v in q[i:j] for c in (k * (u * .74) * s, y + v * .72 * s)]); a.l('white', 4, 1.6, *[c for u, v in q[i:j] for c in (k * (u * s - 1.3), y + v * .86 * s)])
def axe(a, m='steel', L=22, s=1, two=False, trim=None, kind='broad', spike=False):
    stick(a, L + 3, 'wood', 3 if s < 1.2 else 3.8, 8 if s < 1.2 else 13); y = -L + 3
    if spike: a.P(m, -2, y - 5, 0, y - 13 * min(1.2, s), 2, y - 5, vol=1)
    blade(a, m, y, s, kind)
    if two: blade(a, m, y, s, kind, -1)
    elif s > 1.2: a.P(m, -1, y - 2.6 * s, -8 * s, y - .4 * s, -1, y + 2.6 * s, vol=1)
    else: a.R(m, -5, y - 2.6, 4, 5.2, vol=1)
    a.R(trim or 'iron', -2.8, y - 3.6 * min(1.4, s), 5.6, 7.2 * min(1.4, s), vol=1); trim and a.E(m, 0, y, 1.2, 1.2, vol=0, ink=False, lift=1)
    if L > 24: [a.l('leath', 1, 1.4, -2, v, 2, v - 2) for v in (-8, -4, 0, 4)]; a.E(trim or 'iron', 0, 13, 2.8, 2.4, vol=1)
def club(a, L=26):
    a.S('wood', -2.4, 12, -2.6, -4, -6.6, -L + 6, -6.4, -L - 5, 0, -L - 9, 6.4, -L - 5, 6.6, -L + 6, 2.6, -4, 2.4, 12, vol=4); [a.L('iron', 3, -w, y, w, y, vol=1) for y, w in ((-L + 8, 5.8), (-L - 2, 6.6))]
    [a.P('steel', x, y - 2, x * 2, y - .6, x, y + 2, vol=1) for x in (-5.8, 5.8) for y in (-L - 2, -L + 3, -L + 8)]; a.P('steel', -2, -L - 8, 0, -L - 14, 2, -L - 8, vol=1); [a.E('steel', 0, y, 1.4, 1.4, vol=0) for y in (-L - 2, -L + 8)]; [a.l('leath', 1, 1.4, -2, v, 2, v - 2) for v in (-2, 2, 6)]
def hammer(a, m='iron', L=20, s=1, trim=None, spike=False):
    stick(a, L, 'wood', 3.2); a.R(m, -7 * s, -L - 6 * s, 14 * s, 9 * s, vol=2); a.l('white', 4, 1, -6 * s, -L - 5 * s, 5 * s, -L - 5 * s)
    if trim: a.R(trim, -2 * s, -L - 7 * s, 4 * s, 11 * s, vol=1)
    if spike: a.P('steel', 7 * s, -L - 4 * s, 13 * s, -L - 1.6 * s, 7 * s, -L + 1, vol=1)
def longhammer(a, m, L, tail, s=1, trim=None, spike=False):
    """молот на длинной рукояти"""
    a.L('wood', 3.4, 0, tail, 0, -L, vol=1); hammer(a, m, L, s, trim, spike); a.L('iron', 4.2, 0, tail - 1, 0, tail + 1, vol=1)
def sword(a, m='steel', L=22, w=2.8, g='gold', gem=None):
    a.L('leath', 3.2, 0, 5.6, 0, -3, vol=1); a.P(m, -w, -4, w, -4, w, -L + 3, 0, -L - 2, -w, -L + 3, vol=1); a.l('white', 4, 1, -w + 1, -5, -w + 1, -L + 4); a.L(g, 2.8, -5.6, -3.6, 5.6, -3.6, vol=1)
    a.gem(gem, 0, 7, 1.8) if gem else a.E(g, 0, 6.6, 2, 2, vol=1)
def sabre(a, m='steel', g='gold', L=22): a.L('leath', 3, 0, 5, 0, -3, vol=1); a.S(m, 2.4, -4, -1.6, -4, -2.4, -12, -8, -L - 1, -1, -L + 4, 3.4, -13, vol=2); a.l('white', 4, 1, 1.8, -5, 2.4, -13, -2, -L + 5); a.L(g, 2.4, -4, -3.4, 4, -3, vol=1)
def spear(a, m='steel', L=32, tail=14, head='leaf', trim=None):
    a.L('wood', 2.8, 0, tail, 0, -L, vol=1)
    if head == 'leaf': a.S(m, -3.4, -L + 2, 0, -L - 10, 3.4, -L + 2, 0, -L + 5, vol=2)
    elif head == 'pike': a.P(m, -2.2, -L + 2, 0, -L - 13, 2.2, -L + 2, vol=1)
    elif head == 'halberd': a.P(m, -2, -L, 0, -L - 14, 2, -L, vol=1); a.P(m, -1, -L + 2, -5, -L + 1, -9, -L + 5, -5, -L + 5.4, -1, -L + 7, vol=1); blade(a, m, -L + 5, 1.06); a.R('dgold', -2.4, -L, 4.8, 10, vol=1)
    elif head == 'berdysh':
        a.L('wood', 3, 0, -L + 8, 0, -L - 6, vol=1)      # древко доходит до верхней втулки, просвета под ней нет
        a.P(m, 0, -L - 8, 4, -L - 15, 8.6, -L - 11, 12, -L - 3, 12.6, -L + 5, 10.6, -L + 12, 6, -L + 18, 0, -L + 19, 0, -L + 16, 4.4, -L + 12, 6, -L + 5, 5, -L - 2, 0, -L - 5, vol=2); a.l('white', 4, 1.6, 7.4, -L - 10, 10.6, -L - 3, 11.2, -L + 5, 9.4, -L + 11, 5.4, -L + 16.4); a.l(m, 1, 1.2, 6, -L - 8, 8, -L - 2, 8.4, -L + 5, 7, -L + 11); [a.R('dgold', -2.2, -L + v, 4.4, 4, vol=1) for v in (-8, 15)]
    if trim: a.S(trim, -1, -L + 6, -8, -L + 9, -5, -L + 14, -1, -L + 12, vol=2)
def fork(a, L=27, tail=15):
    """простые крестьянские вилы: длинный черенок и три тонких зуба, крайние изогнуты"""
    a.L('wood', 3, 0, tail, 0, -L + 9, vol=1); [a.tone('wood', 1, -1, y) for y in (10, 3, -5, -11)]
    a.L('iron', 2.2, -6, -L - 7, -6.2, -L, -4.6, -L + 4.4, 0, -L + 6.4, 4.6, -L + 4.4, 6.2, -L, 6, -L - 7, vol=1); a.L('iron', 2.2, 0, -L + 7, 0, -L - 9, vol=1)
    [a.tone('steel', 4, x - .4, y) for x, y in ((-6, -L - 6), (0, -L - 8), (6, -L - 6), (-6, -L - 2), (0, -L - 3), (6, -L - 2))]
    a.R('iron', -2, -L + 6, 4, 5, vol=1)
def mace(a, m='gold', L=18, spikes=True):
    stick(a, L, 'wood', 3); a.E(m, 0, -L - 2, 5.6, 5.6, vol=3)
    if spikes:
        for q in range(0, 360, 60): x, y = d(q); a.P('steel', x * 5 - y * 1.6, -L - 2 + y * 5 + x * 1.6, x * 9, -L - 2 + y * 9, x * 5 + y * 1.6, -L - 2 + y * 5 - x * 1.6, vol=0)
def staff(a, top='gold', L=30, kind='cross'):
    a.L('wood', 2.8, 0, 14, 0, -L, vol=1)
    if kind == 'cross': cross(a, top, 3, 0, -L - 9, -L + 2, 5, -L - 4); a.gem('ruby', 0, -L - 4, 1.6)
    elif kind == 'crook': ring(a, 3, -L - 2, 5, 6, top, 3, 1.4, (-90, 170))
    elif kind == 'sun': a.E(top, 0, -L - 4, 5, 5, vol=2); [a.P(top, *[c for w, r in ((q - 14, 5), (q, 10), (q + 14, 5)) for c in (d(w)[0] * r, -L - 4 + d(w)[1] * r)], vol=0) for q in range(0, 360, 45)]; a.gem('ruby', 0, -L - 4, 1.6)
    elif kind == 'herb': [a.S('green', 0, -L + i * 3, k * 6, -L - 4 + i * 3, k * 5, -L + 1 + i * 3, vol=1) for i in range(3) for k in (-1, 1)]; a.S('red', -2, -L - 2, 0, -L - 6, 2, -L - 2, vol=1)
    elif kind == 'lamp': a.L(top, 2, 0, -L, 6, -L - 2, vol=1); a.S(top, 3, -L, 9, -L, 10, -L + 8, 2, -L + 8, vol=2); a.E('glow', 6, -L + 4, 2.4, 2.8, vol=0, ink=False)
def belly(a, s=1., m='gold', trim='dgold', swing=0):
    """колокол вниз раструбом: ушко в (0, 0), талия, широкий край, язык"""
    with a.at(1.6 * swing, 0, 0): a.L('iron', 1.6, 0, 9 * s, swing * 2, 16 * s, vol=0); a.E('iron', swing * 2, 17.6 * s, 2.6 * s, 2.6 * s, vol=1)
    ring(a, 0, .6 * s, 2.6 * s, 2.4 * s, trim, 3, 1.6)
    a.S(m, -3 * s, 2.4 * s, -5.4 * s, 4.6 * s, -5.8 * s, 10 * s, -9.6 * s, 15.6 * s, 0, 16.6 * s, 9.6 * s, 15.6 * s, 5.8 * s, 10 * s, 5.4 * s, 4.6 * s, 3 * s, 2.4 * s, vol=4)
    a.L(m, 2.6 * s, -9 * s, 15.4 * s, 9 * s, 15.4 * s, vol=1); a.l(trim, 1, 1.4, -5.6 * s, 6.6 * s, 5.6 * s, 6.6 * s); a.l(trim, 1, 1.4, -6.6 * s, 11.6 * s, 6.6 * s, 11.6 * s); a.l('white', 4, 1.3, -3 * s, 4.6 * s, -3.6 * s, 10 * s)
def handbell(a, s=.8, m='gold'):
    """ручной колокольчик: в покое висит раструбом вниз, на ударе летит раструбом вперёд"""
    a.L('wood', 3.4, 0, 6, 0, -5, vol=1); a.E('dgold', 0, 7, 2.2, 2.2, vol=1); a.L('dgold', 3.8, 0, -4.6, 0, -6, vol=0)
    with a.at(0, -6, 180): belly(a, s, m)
def banner(a, m, trim='gold', L=36, big=1, sway=0):
    a.L('wood', 2.8, 0, 16, 0, -L, vol=1); s = sway; a.S(m, 1, -L + 1, 18 * big, -L + 2 + s, 16 * big, -L + 10 + s, 20 * big, -L + 18 * big + s, 1, -L + 17 * big, vol=3); a.l(trim, 3, 1.4, 2, -L + 3, 16 * big, -L + 4 + s); a.gem(trim, 8 * big, -L + 9 * big, 2.6); a.P(trim, -2.4, -L, 0, -L - 8, 2.4, -L, vol=1)
def sling(a, L=16): a.l('rope', 1, 2.6, 0, 0, 2, -L); a.l('rope', 3, 1.2, 0, 0, 2, -L); a.S('leath', -2, -L - 1, 2, -L - 4, 6, -L - 1, 2, -L + 2, vol=1); a.E('grey', 2, -L - 2.4, 2.8, 2.6, vol=2)
def slingstaff(a, L=30, m='grey', trim=None, fire=False):
    a.L('wood', 3, 0, 14, 0, -L, vol=1); a.l('rope', 2, 1.6, 0, -L, 8, -L - 3); a.E('leath', 8, -L - 3, 4.6, 4.6, vol=1); a.E(m, 8, -L - 4, 4, 3.8, vol=2)
    if trim: a.L(trim, 3.8, 0, -L + 4, 0, -L + 8, vol=1)
    if fire: a.S('flame', 5, -L - 6, 8, -L - 15, 11, -L - 6, vol=1)
def rang(a, m, w, p0, c, p1, k=2.4):
    """изогнутая дощечка: плечо, крутой локоть, плечо; возвращает точки середины"""
    l = []
    for i in range(17): t = i / 16; q = (1 - t) ** 2, 2 * k * t * (1 - t), t * t; z = sum(q); l.append(tuple((q[0] * p0[n] + q[1] * c[n] + q[2] * p1[n]) / z for n in (0, 1)))
    A, B = [], []
    for i, (x, y) in enumerate(l):
        u, v = l[min(16, i + 1)][0] - l[max(0, i - 1)][0], l[min(16, i + 1)][1] - l[max(0, i - 1)][1]; z = math.hypot(u, v); h = w * (.62 + .5 * math.sin(math.pi * i / 16)) * (.6 if i in (0, 16) else 1); A += [x - v / z * h, y + u / z * h]; B = [x + v / z * h, y - u / z * h] + B
    a.P(m, *A, *B, vol=2); return l
def band(a, m, l, i, w):
    u, v = l[i + 1][0] - l[i - 1][0], l[i + 1][1] - l[i - 1][1]; z = math.hypot(u, v); x, y = l[i]; a.l(m, 3, 2, x - v / z * w, y + u / z * w, x + v / z * w, y - u / z * w)
def curve(pts, n=10):
    """плавная линия через точки"""
    P = [tuple(2 * a - b for a, b in zip(pts[0], pts[1])), *pts, tuple(2 * a - b for a, b in zip(pts[-1], pts[-2]))]; o = []
    for i in range(1, len(P) - 2):
        for j in range(n + (i == len(P) - 3)): t = j / n; o.append(tuple(.5 * (2 * b + (c - a) * t + (2 * a - 5 * b + 4 * c - e) * t * t + (3 * b - a - 3 * c + e) * t ** 3) for a, b, c, e in zip(*P[i - 1:i + 3])))
    return o
def bow_(a, m, w, pts, edge='silver', e=1.7, wrap='linen', at=(), tip=None, taper=.72):
    """цельный бумеранг: одна гладкая дуга со скруглёнными концами, по внешней кромке во всю длину металлический кант. at — места обмотки от 0 до 1, tip — накладки на концах"""
    l = curve(pts); n = len(l) - 1; g = [math.dist(l[i], l[i + 1]) for i in range(n)]; q = [sum(g[:i]) / sum(g) for i in range(n + 1)]; h = [w * (taper + (1 - taper) * math.sin(math.pi * t) ** .8) for t in q]; N_ = []
    for i in range(n + 1): (x0, y0), (x1, y1) = l[max(0, i - 1)], l[min(n, i + 1)]; z = math.hypot(x1 - x0, y1 - y0); N_.append(((y1 - y0) / z, (x0 - x1) / z))      # наружу дуги
    body = a._line(2 * h[0], [l[0], l[0]])
    for i in range(n): body = body | a._line(h[i] + h[i + 1], [l[i], l[i + 1]])
    off = lambda k: [(x + u * (r - k), y + v * (r - k)) for (x, y), (u, v), r in zip(l, N_, h)]
    a.put(m, body, vol=2); rim = body & a._line(e, [(l[0][0] - N_[0][1] * -h[0] * .5, l[0][1] + N_[0][0] * -h[0] * .5)] * 0 + off(e / 2 - .2)); a.put(edge, rim, vol=0, ink=False, lift=1)
    a.img[body & a._line(1.1, off(e + .5)) & ~rim] = (*M[m][1], 255)                                       # тонкая тень под кантом
    near = lambda t: min(range(n + 1), key=lambda i: abs(q[i] - t))
    if tip:
        for i, j in ((0, near(.10)), (near(.90), n)): c = body & a._line(2 * w + 4, l[i:j + 1] if j > i else l[i:i + 2]) & (a._line(2 * w, l[i:j + 1])); a.put(tip, c, vol=1, ink=False); k = j if i == 0 else i; (x, y), (u, v) = l[k], N_[k]; a.img[body & a._line(1, [(x + u * w * 1.3, y + v * w * 1.3), (x - u * w * 1.3, y - v * w * 1.3)])] = (*M[tip][0], 255)
    for t in at:
        i = near(t); (x, y), (u, v) = l[i], N_[i]; c = [(x + u * (h[i] + 1), y + v * (h[i] + 1)), (x - u * (h[i] + 1), y - v * (h[i] + 1))]; a.img[body & a._line(3.2, c)] = (*M[wrap][0], 255); b = body & a._line(1.9, c); a.put(wrap, b, vol=0, ink=False, lift=1 if t in at[::2] else 0)
    return l
def boom(a, m='wood', s=1, trim=None, kind='v', fire=False, edge='silver'):
    """бумеранги: v — обычный углом, hook — «семёрка», hawk и hawk2 — широкая дуга, war — тяжёлый боевой (эти со стальным кантом по внешней кромке), x — крест, tri — три лопасти. Рука держит конец плеча в (0, 0)"""
    t = trim or 'linen'
    if kind == 'x':
        with a.at(0, -11 * s, 45):
            for q in (0, 90): x, y = d(q); a.L(m, 5.4 * s, -x * 14 * s, -y * 14 * s, x * 14 * s, y * 14 * s, vol=2); [a.l(t, 3, 2, *(k * x * r * s - y * 2.4 * s for r in ()), *(k * x * 10 * s - y * 2.6 * s, k * y * 10 * s + x * 2.6 * s, k * x * 10 * s + y * 2.6 * s, k * y * 10 * s - x * 2.6 * s)) for k in (-1, 1)]
            a.gem(t, 0, 0, 2.4)
            if fire: [a.S('flame', x * 14 - 3, y * 14 + 1, x * 14, y * 14 - 8, x * 14 + 3, y * 14 + 1, vol=1) for x, y in map(d, (0, 90, 180, 270))]
    elif kind == 'tri':
        with a.at(0, -11 * s):
            for q in (180, 300, 60):
                with a.at(0, 0, q): a.S(m, -3 * s, 2, -3.6 * s, -8 * s, 1 * s, -16 * s, 5 * s, -14 * s, 2.6 * s, -7 * s, 3 * s, 2, vol=2); a.l(t, 3, 1.8, -2 * s, -10 * s, 3 * s, -9 * s)
            a.E(t, 0, 0, 3.4, 3.4, vol=2)
    elif kind == 'hook':                                      # «семёрка»: длинное плечо, крутой изгиб, короткое плечо
        z = lambda *q: [(x * s, y * s) for x, y in q]; bow_(a, m, 3.5 * s, z((0, 6), (-.2, -6), (-.2, -15.6), (2, -21), (7.4, -22.6), (15, -19.8), (21.4, -15.6)), edge, 1.8, t, (.07, .14, .21, .84, .91))
    elif kind in ('hawk', 'hawk2'):                           # широкая чистая дуга
        z = lambda *q: [(x * s, y * s) for x, y in q]; rich = kind == 'hawk2'; l = bow_(a, m, 3.7 * s, z((0, 6), (-.4, -4), (3, -13), (11, -19), (20, -20.4), (27, -18)), edge, 1.6, t, (.15, .22, .78, .85) if rich else (.08, .16, .84, .92), 'gold' if rich else None, .66)
        if rich: [a.tone('gold', 4, l[k][0] - .5 + .6, l[k][1] - .5 + .6) for k in (17, 21, 25, 29, 33)]           # золотая насечка по середине
    elif kind == 'war':                                       # тяжёлый, широкий, со сплошной стальной кромкой
        z = lambda *q: [(x * s, y * s) for x, y in q]; bow_(a, m, 4.7 * s, z((.4, 6), (.6, -5), (2.2, -14.6), (8.8, -21.4), (18, -22.4), (27, -17.4)), edge, 2.6, t, (.08, .15, .22, .78, .85), None, .74)
    else:
        l = rang(a, m, 3.6 * s, (0, 5), (0, -22 * s), (21 * s, -17 * s), 2.6); [band(a, t, l, i, 3 * s) for i in (3, 5, 11, 13)]; a.E(t, l[8][0], l[8][1], 1.6, 1.6, vol=0)
def lasso(a, s=1, m='rope'): [ring(a, 3, -9 * s, 8 * s, 6 * s, m, t, w) for t, w in ((1, 4), (3, 2))]; a.l(m, 2, 2, 0, 4, 0, -4)
def whip(a, m='leath'): a.L('wood', 3, 0, 4, 0, -5, vol=1); a.l(m, 1, 3, 0, -5, 6, -14, 0, -20, 7, -26); a.l(m, 3, 1.4, 0, -5, 6, -14, 0, -20, 7, -26)
def tool(a, m='steel'): stick(a, 16, 'iron', 3); a.S(m, -4, -14, -6, -20, -2, -22, -1, -18, 2, -18, 3, -22, 7, -20, 5, -14, 0, -12, vol=2)
def cbow(a, m='wood'): a.L(m, 4, 0, 5, 0, -15, vol=2); a.S('steel', -12, -9, -6, -14, 0, -15.6, 6, -14, 12, -9, 6, -12, 0, -13, -6, -12, vol=1); a.l('white', 3, 1, -11, -9, 0, -5, 11, -9)
def scroll(a): a.R('paper', -5, -16, 10, 13, vol=1); a.L('paper', 3, -6, -16, 6, -16, vol=1); a.L('paper', 3, -6, -3, 6, -3, vol=1); [a.l('leath', 1, 1, -3, y, 3, y) for y in (-12, -9, -6)]
def sheetmusic(a, k, q=0):
    """свиток с нотами: k — насколько развёрнут"""
    with a.at(0, 1, q):
        h = 9 + 5 * k; a.R('paper', -6, -5 - h, 12, h + 3, vol=1); [a.l('leath', 1, 1, -4.4, y, 4.4, y) for y in range(int(-2 - h), -4, 4)]; [a.E(K, x, y, 1.1, .9, vol=0, ink=False) for x, y in ((-2.6, -h + .4), (1.2, -h - 1), (3.4, -h + 3), (-1, -h + 5)) if y < -4]
        for y in (-5 - h, -2.6): a.L('paper', 3.4, -7.4, y, 7.4, y, vol=1); [a.E('gold', s * 8, y, 1.5, 1.9, vol=1) for s in (-1, 1)]
def key(a): a.L('steel', 2.6, 0, 2, 0, -14, vol=1); ring(a, 0, -17, 4, 4, 'steel', 3, 2); a.P('steel', 0, -2, 5, -2, 5, 1, 0, 1, vol=0); chain(a, 0, 2, 8, 9, 'silver')



# ---------------- праща, праща на шесте, кнут и аркан: гнутся и крутятся сами, поэтому рисуются по позе p. Кисть в (0, 0), верх листа всегда вверху
def flat(a, p): return a.at(0, 0, -p.wa)
def line(a, m, w, *q): a.l(m, 0, w + 1.6, *q); a.l(m, 3, w, *q)
def pouch_(a, x, y, q, r=3.4, m='grey', full=True, fire=False):
    """кожаная люлька пращи в точке (x, y), q — куда её тянет камень"""
    with a.at(x, y, q):
        if full and m == 'pot': a.E('rust', 0, -1, r + .6, r + .6, vol=3); a.L('leath', 2.4, -2, -r - 1.6, 2, -r - 1.6, vol=1)
        elif full: a.E(m, 0, -1, r, r, vol=3)
        a.S('leath', -r - 1, 1.6, -r - .4, -1, 0, -.4 if full else -2.6, r + .4, -1, r + 1, 1.6, 0, 4 if not full else 2.6, vol=1)
    if full and fire: a.S('flame', x - 3, y - 2, x - 1, y - 7, x, y - 12, x + 2, y - 7, x + 3.4, y - 2, vol=1)
def ropes(a, x0, y0, x, y, q, r):
    """две верёвки от (x0, y0) к краям люльки"""
    u, v = d(q + 90)
    for k in (-1, 1): line(a, 'rope', 1, x0, y0, x + u * k * r, y + v * k * r)
def trail(a, rx, ry, q, n=130, m='white'):
    """след раскрученного камня: дуга тоньше к хвосту"""
    for i in range(6):
        l = [c for j in range(4) for c in (d(q - 14 - (i + j / 3) * n / 6)[0] * rx, d(q - 14 - (i + j / 3) * n / 6)[1] * ry)]; a.l(m, 3 if i < 2 else 2 if i < 4 else 1, 2.2 - i * .3, *l)
def side_(a, q): a.use('wback' if d(q)[1] < 0 else 'weapon')
def slinger(a, p, u, L=15, r=3.2, m='grey'):
    """ручная праща: висит с камнем, крутится над головой, после броска хлещет пустой"""
    with flat(a, p):
        if p.orb is not None:
            side_(a, p.orb); x, y = d(p.orb); R = L + 5; trail(a, R, R * .42, p.orb); x, y = x * R, y * R * .42; ropes(a, 0, 0, x, y, p.orb, r); pouch_(a, x, y, p.orb, r, m)
        elif p.loose: x, y = d(p.th + p.loose); line(a, 'rope', 1, 0, 0, x * L * .5 - y * 3, y * L * .5 + x * 3, x * L, y * L); line(a, 'rope', 1, 0, 0, x * 6 + y * 3, y * 6 - x * 3, x * (L + 4), y * (L + 4)); pouch_(a, x * L, y * L, p.th + p.loose, 2.6, m, False)
        else: s = p.sway * .8; ropes(a, 0, 1, s, L, 180, r); pouch_(a, s, L, 0, r, m)
def poleman(a, p, u, L=44, r=3.6, m='grey', trim=None, wood='wood', fire=False):
    """праща на длинном шесте: на плече, над головой по кругу, бросок концом шеста вперёд"""
    def pole(x0, y0, x1, y1):
        a.L(wood, 3.2, x0, y0, x1, y1, vol=1)
        if trim: q = math.hypot(x1 - x0, y1 - y0); i, j = (x1 - x0) / q, (y1 - y0) / q; [a.L(trim, 4.2, x1 - i * k, y1 - j * k, x1 - i * (k + 3), y1 - j * (k + 3), vol=1) for k in (1, 9)]
    with flat(a, p):
        if p.orb is not None:
            side_(a, p.orb); x, y = d(p.orb); R = L * .72; e = .36; trail(a, R + 10, (R + 10) * e, p.orb - 14, 140); x, y = x * R, y * R * e; i, j = d(p.orb - 16); i, j = i * (R + 11), j * (R + 11) * e
            ropes(a, x, y, i, j, p.orb, r); pouch_(a, i, j, p.orb, r, m, True, fire); pole(-x * .3, -y * .3, x, y)
        else:
            x, y = d(p.wa); R = L * (.8 if p.loose else 1) + 5 * laid(p); X, Y = x * R, y * R
            if laid(p):
                with a.at(0, 0, p.wa): rested(a, p)
            elif not p.loose and not p.drop: a.use('wback')
            if p.loose: i, j = d(p.wa + p.loose); ropes(a, X, Y, X + i * 10, Y + j * 10, p.wa + p.loose, 1.6); pouch_(a, X + i * 11, Y + j * 11, p.wa + p.loose, 2.8, m, False)
            else: s = p.sway; ropes(a, X, Y, X + s, Y + 10, 180, r); pouch_(a, X + s, Y + 11, 0, r, m, True, fire)
            pole(-x * 9, -y * 9, X, Y)
def lash(a, p, u, m='leath', grip='wood', loop=0):
    """кнут: в покое смотан кольцами, на замахе стелется за спиной; сам удар до цели рисует игра"""
    a.L(grip, 3.2, 0, 4, 0, -7, vol=1); a.L('dgold', 3.4, 0, -5.6, 0, -6.6, vol=0); x, y = d(p.wa); x, y = x * 7, y * 7
    with flat(a, p):
        k = 1 if d(p.th)[0] >= 0 else -1; w = p.whip
        if w == 0: ring(a, 1, 9, 6, 8, m, 0, 3.4); ring(a, 1, 9, 6, 8, m, 3, 1.6); ring(a, 2, 8, 4, 6, m, 0, 3); ring(a, 2, 8, 4, 6, m, 2, 1.4); line(a, m, 1.2, x, y, 6, -3, 6, 4)
        elif w < 4: q = {1: (-12, -6, -22, 4, -24, 18), 2: (-14, -12, -30, -8, -38, 6, -36, 18), 3: (-8, -16, -26, -24, -42, -14, -46, 2)}[w]; line(a, m, 1.8, x, y, *[c * (k if i % 2 == 0 else 1) for i, c in enumerate(q)])
        elif w == 5: line(a, m, 1.8, x, y, x + 9 * k, y + 5, x + 13 * k, 12, x + 24 * k, 17)
def noose(a, p, u, m='rope', s=1.):
    """аркан: моток в руке, раскрученная петля над головой; летящую петлю рисует игра"""
    with flat(a, p):
        if p.orb is not None:
            side_(a, p.orb); x, y = d(p.orb); R = 17 * s; x, y = x * R, y * R * .4; line(a, m, 1.4, 0, 0, x * .5, y * .5 - 1, x, y); trail(a, R + 9, (R + 9) * .4, p.orb, 120)
            for t, w in ((0, 3.4), (3, 1.8)): ring(a, x * 1.3, y * 1.3 - 1, 11 * s, 5 * s, m, t, w)
        elif p.whip < 4: [ring(a, 1 + i, 8 * s, 6 * s - i, 8 * s - i, m, t, w) for i in (0, 2) for t, w in ((0, 3.2), (3, 1.5))]
        elif p.whip == 5: line(a, m, 1.4, 0, 0, 8, 6, 12, 16)


def laid(p): return not p.drop and not p.behind and p.pose != 'turn' and -85 < p.wa < -35 and p.hand[0] > 38 and p.hand[1] > 30      # оружие лежит на плече у держащей руки
def rested(a, p, y0=-3, y1=-16):
    """оружие лежит на плече: слой между плечом и головой, под ним на плече тень. Линия идёт над плечом и за щекой, шею не пересекает"""
    a.use('wmid'); im = a.img; a.img = np.zeros_like(im); a.l((9, 9, 9), 0, 3, -2.4, y0, -2.4, y1); k = a.img[..., 3] > 0; a.img = im
    for n in ('body', 'armR'): q = a.layers[n]; m = k & (q[..., 3] > 0) & (q[..., :3].astype(int).sum(-1) > 200); q[m, :3] = (q[m, :3] * .55).astype(np.uint8)
def greatsword(a, p, u, L=52, w=2.7, m='steel', g='gold', gem='ruby', core=None):
    """длинный тонкий двуручный меч. В покое лежит на плече: одна рука держит рукоять перед плечом, клинок опирается на наплечник и уходит назад и вверх за шлемом"""
    if p.pose == 'turn' and not getattr(p, 'up_', 0):         # разворот: клинок снимается с плеча и проходит над головой на другое плечо, лица не закрывает
        p.up_ = 1
        with a.at(0, 0, (-52, -26, -26, -52)[p.f] - p.wa): greatsword(a, p, u, L, w, m, g, gem, core)
        return
    x, y = d(p.wa); past = p.pose == 'turn' or not p.drop and not p.behind and x < .12 and y < -.3 and p.hand[0] > 26      # клинок прошёл бы поперёк шлема: он сзади, рукоять спереди
    if past: a.use('wback')
    if laid(p): rested(a, p); L += 11 * (p.pose != 'attack')
    a.P(m, -w - 1.4, -9, -w, -11, -w, -L + 7, 0, -L - 2, w, -L + 7, w, -11, w + 1.4, -9, w, -4, -w, -4, vol=1)      # у гарды два коротких уса, дальше ровный узкий клинок
    a.l('white' if not core else 'steel', 4, 1.2, -w + .9, -6, -w + .9, -L + 7, 0, -L); a.l(core or m, 3 if core else 1, 1.8 if core else 1.2, .5, -9, .5, -L + 14)
    if core: a.l('steel', 2, 1.1, w - .7, -9, w - .7, -L + 8)
    if past or laid(p): a.use('weapon')
    a.L('leath', 3, 0, 11, 0, -3, vol=1); [a.l('gold', 2, 1, -1.4, v + 1, 1.4, v) for v in (1, 4.6, 8.2)]; a.gem(gem, 0, 13.4, 2.2)
    a.L(g, 3, -7, -3, -5.6, -4, 5.6, -4, 7, -3, vol=1); [a.E(g, k * 7.4, -2.8, 1.7, 1.7, vol=1) for k in (-1, 1)]


def pole(a, m, L, tail, head, k=1.2, trim='gold', wood='wood'):
    """длинное древковое: окованное древко выше бойца, крупная голова"""
    a.L(wood, 3, 0, tail, 0, -L, vol=1); a.P('steel', -1.8, tail - 1, 1.8, tail - 1, 0, tail + 4, vol=1); a.L('leath', 3.8, 0, 6, 0, -6, vol=1); [a.l(trim, 3, 1, -1.8, y + 1, 1.8, y - .4) for y in (-5, 0, 5)]; a.L(trim, 3.8, 0, -L + 21, 0, -L + 22.6, vol=1)
    with a.at(0, -L, 0, k): spear(a, m, 0, 0, head)
def greataxe(a, m, L, tail, s=1.4, trim=None, two=False):
    """огромный топор палача на длинном топорище"""
    a.L('wood', 3.8, 0, tail, 0, -L - 2, vol=1); a.L(trim or 'iron', 4.6, 0, tail - 1, 0, tail + 1.4, vol=1); a.L('leath', 4.4, 0, 6, 0, -6, vol=1); [a.l(trim or 'grey', 3, 1, -2, y + 1, 2, y - .4) for y in (-5, -1, 3)]; y = -L + 4
    a.P(m, -2.2, y - 6, 0, y - 15, 2.2, y - 6, vol=1); blade(a, m, y, s, 'broad'); two and blade(a, m, y, s, 'broad', -1); two or a.P(m, -1, y - 3.4, -9 * s, y - .4 * s, -1, y + 3.4, vol=1)
    a.R(trim or 'iron', -3, y - 5, 6, 10, vol=1); a.gem('ruby', 0, y, 1.9)
def carried(a, p, u, fn, L, far=0):
    """тяжёлое древковое в две руки. В покое лежит на плече лезвием за спину: рука держит ближе к концу топорища, поэтому голова видна за шлемом. fn(a, L, tail)"""
    if p.pose == 'turn' and not getattr(p, 'up_', 0):
        p.up_ = 1
        with a.at(0, 0, (-52, -26, -26, -52)[p.f] - p.wa): carried(a, p, u, fn, L, far)
        return
    x, y = d(p.wa); past = p.pose == 'turn' or not p.drop and not p.behind and x < .12 and y < -.3 and p.hand[0] > 26; q = laid(p); e = far * (.5 if p.pose == 'attack' and p.f == 0 else 1) if q else 0
    if past: a.use('wback')
    if q: rested(a, p, -4, -18)
    fn(a, L + e, 13 - e * .5)
    if past or q: a.use('weapon'); a.L('leath', 4.2, 0, 6, 0, -4, vol=1); [a.l('dgold', 3, 1, -2, y + 1, 2, y - .4) for y in (-2, 3)]
def shouldered(u, way):
    """удар с плеча двумя руками: топор снимается с плеча, замах из-за головы (тот же, что у палаша Святого воителя, но тяжелее)"""
    ks = cleaved(u, way)
    for i in (4, 5): ks[i]['bob'] += 1
    return ks


# ---------------- замахи этих бойцов: 10 кадров, раскрутка на 1–5, бросок на 6
def cleaved(u, way):
    """палаш двумя руками: замах из-за головы, шаг и полная дуга (позы те же, что у мечей героев, hero/arms.py)"""
    import arms; ks = arms._pose(u, way, arms.CUT[way]); r = rig.rest(u)
    for i, k in enumerate(ks[:7]):
        k['dx'] *= .6; k['hand'] = (k['hand'][0] - (0, 0, 0, 3, 7, 6, 4)[i] * (way in ('side', 'up')), k['hand'][1])
        if way == 'side' and i in (1, 2): k['bob'] += 1
    if way in ('side', 'down', 'up'): ks[0] = {**rig.mix(r, ks[1], .55), **{n: ks[0][n] for n in ('th', 't', 'f', 'pose')}, 'smear': None, 'stride': 0, 'away': 1, 'behind': 0}
    return arms.gripped(u, ks)
def spun(u, way):
    th, sgn = rig.DIRS[way]; ks = rig.swing_keys(u, th, sgn); r = rig.rest(u); fx = d(th)[0]; top = u.top; out = []
    def add(k, **kw): k = dict(k); k.update(kw); out.append(k)
    up = dict(r); up.update(hand=top, wa=0, away=True, off=u.topoff or (u.off[0] - 3, u.off[1] - 4)); mid = rig.mix(r, up, .55); mid.update(away=True)
    add(mid, wa=u.wa * .5, orb=None if u.topoff else th - 760)
    for i in range(1, 6): q = th - 128 * (6 - i) - (6 - i) ** 2 * 3; add(up, orb=q, bob=1 + (i % 2), lean=3 * d(q)[0], dx=d(q)[0], hand=(top[0] + 1.5 * d(q)[0], top[1] + d(q)[1]), mouth=int(i > 3))
    for i, j in ((6, 4), (7, 5)): add(ks[j], loose=1 if i == 6 else 38 * sgn, wa=th + (4 if i == 6 else 26) * sgn)
    add(rig.mix(ks[5], r, .5), loose=70 * sgn, wa=th + 50 * sgn if not u.topoff else r['wa'] * .5); add(rig.mix(ks[5], r, .85))
    if way == 'upl':
        for i, k in enumerate(out):
            if i in (6, 7): k.update(hand=(k['hand'][0] - 3, k['hand'][1] - 13), away=True, headx=1.5)
            if i == 8: rig.clear(u, k)
    for i, k in enumerate(out): k.update(th=th, t=i / 9, f=i, smear=None, pose='attack', shot=int(i == 6), stride=0)
    return out
def cracked(u, way):
    """удар кнутом: рука назад, через верх вперёд, щелчок на кадре 5"""
    th, sgn = rig.DIRS[way]; ks = rig.swing_keys(u, th, sgn); r = rig.rest(u); out = [dict(ks[j]) for j in (0, 1, 2, 2, 3, 4, 5, 6, 7)]
    for i, k in enumerate(out):
        k.update(th=th, t=i / 8, f=i, smear=None, pose='attack', shot=0, stride=0, whip=(0, 1, 2, 3, 3, 4, 4, 5, 0)[i], behind=way == 'side' and i in (1, 2, 3))
        if way == 'upl' and 4 <= i <= 6: k.update(hand=(k['hand'][0] - 3, k['hand'][1] - 12), away=True, headx=1.5)
        if way == 'upl' and i == 7: rig.clear(u, k)
    out[3]['bob'] += 1; return out
def belfry(a, p, u, L=26, s=.75, m='gold', big=False):
    """колокол на шесте: висит на крюке, качается, на замахе отлетает"""
    a.L('wood', 3.2 + .6 * big, 0, 14, 0, -L, vol=1); a.L('dgold', 4.2, 0, 4, 0, 6, vol=0)
    if big: cross(a, 'gold', 2.6, 0, -L - 11, -L, 4, -L - 7)
    ring(a, 5 + big, -L + 3, 6 + big, 6, 'iron', 0, 4, (-90, 60)); ring(a, 5 + big, -L + 3, 6 + big, 6, 'iron', 3, 2, (-90, 60))
    q = (p.hang - 180) * .8 + p.ring_ * 34
    with a.at(9 + big * 2.4, -L + 1, q - p.wa): belly(a, s, m, swing=-p.ring_ * 1.4)
def horsebow(a, p, u, L=16, D=8, mat='leath', tip='bone', grip='red'): bow(a, p, L, D, mat, 3.4, 3.4, grip, tip)
def horseshot(u, way):
    """конный выстрел. Вверх: конь привстаёт, всадник откидывается, лук уходит вбок от головы и не ложится на шапку; тянет к щеке"""
    import bows
    if way not in ('up', 'upl'): return bows.attack(u, way)
    th, sgn = rig.DIRS[way]; k = 1 if way == 'up' else -1; ks = bows.bow_keys(u, th, (11, 3) if k > 0 else (-19, 3)); T = (6, 12, 15, 16, 13, 8, 3, 0)
    for i, q in enumerate(ks):
        t = T[i]; lean = q.get('lean', 0) * .5 + t * .85; q.update(th=th, t=i / 7, f=i, smear=None, stride=0, shot=int(i == engine.HIT), tilt=-t, dy=-12 * math.sin(math.radians(t)), dx=26 * math.sin(math.radians(t)), lean=lean, steed=dict(legs='rear') if t > 5 else {}, away=False, headx=-k)
        if 0 < i < 6: q['wa'] = q['hang'] = th + t - lean * .8
    return ks
def waves(a, x, y, th, k, m='glow', n=3, w=38):
    """звук расходится дугами"""
    for i in range(n):
        r = 9 + i * 8 + k * 7; l = [c for q in range(-w, w + 1, 9) for c in (x + d(th + q)[0] * r, y + d(th + q)[1] * r)]; a.l(m, 3 if i < n - 1 else 2, 2.2 - i * .4, *l)
def note(a, x, y, m='gold'): a.E(m, x, y, 2.6, 2.1, vol=1); a.L(m, 1.4, x + 2, y, x + 2, y - 8, vol=0); a.L(m, 1.8, x + 2, y - 8, x + 5.4, y - 6, vol=0)
def hurled(u, way):
    """бросок бумеранга: замах, бросок на кадре 4, ждёт с поднятой рукой (кадр 6 игра держит, пока он летит назад) и ловит"""
    th, sgn = rig.DIRS[way]; ks = rig.swing_keys(u, th, sgn); r = rig.rest(u); wait = dict(r); wait.update(hand=(50, 27), wa=20, lean=1, bob=.4); got = dict(r); got.update(hand=(46, 25), wa=-24, lean=-3, bob=1.4, dx=-1); out = [dict(k) for k in (*ks[:6], wait, got, rig.mix(got, r, .6), r)]
    for i, k in enumerate(out):
        k.update(th=th, t=i / 9, f=i, smear=None, pose='attack', behind=way == 'side' and i in (1, 2), gone=4 <= i < 7, shot=int(i == 4), stride=0)
        if way == 'upl' and i < 6: q = rig.OVER['swing'][i]; k.update(hand=(k['hand'][0] + q[0], k['hand'][1] + q[1]), away=i >= 3, headx=1.5 if i >= 3 else 0)
    return out
def warmace(a, L, tail):
    import arms; arms.warmace(a, L, tail)
def smashed(u, way):
    """огромная булава двумя руками: висит за головой и падает отвесно (позы молотов героев)"""
    import arms; ks = arms.smash(u, way)
    if way == 'side': ks[4].update(hand=(47, 37), wa=84, dx=4); ks[5].update(hand=(47, 38), wa=88, dx=4); ks[6].update(hand=(47, 42), wa=66, dx=2)
    if way in ('side', 'down', 'up'): r = rig.rest(u); ks[0] = {**rig.mix(r, ks[1], .55), **{n: ks[0][n] for n in ('th', 't', 'f', 'pose')}, 'smear': None, 'stride': 0, 'away': 1, 'behind': 0}
    if way in ('down', 'downl'):
        for i in (4, 5): x, y = ks[i]['hand']; ks[i].update(hand=(x, y - 13), dy=ks[i].get('dy', 0) - 2)
    return arms.gripped(u, ks, 11)
def heavy(u, way):
    """двуручный удар: обе руки на древке, замах из-за головы"""
    ks = rig.attack(u, way); r = rig.rest(u)
    if way in ('side', 'down'):
        w = dict(ks[1]); w.update(hand=(36, 9), wa=-38, away=True, lean=-6, bob=1, dx=-2, behind=True); w2 = dict(w, hand=(33, 7), wa=-52, lean=-8, bob=2); m = dict(ks[3], hand=(44, 13), wa=24, away=True); f = [w, w2, w2, m]
        for i, k in zip((0, 1, 2, 3), (rig.mix(r, w, .55), w, w2, m)): k = dict(k); k.update(th=ks[i]['th'], t=i / 7, f=i, pose='attack', smear=ks[i].get('smear'), stride=ks[i]['stride'], away=i > 0, behind=i in (1, 2)); ks[i] = k
    for i, k in enumerate(ks):
        x, y = d(k['wa']); t = (.6, 1, 1, 1, 1, 1, .5, 0)[i]; o = (k['hand'][0] - x * 9, k['hand'][1] - y * 9); k['off'] = rig.lerp(u.off, o, t)
    return ks
def twin(u, way):
    """два топора: правый рубит на кадре 4, левый висит над плечом и падает только на кадре 7. twice — кадр второго удара"""
    ks = rig.attack(u, way); th = rig.DIRS[way][0]; x, y = d(th); up = way in ('up', 'upl')
    hold = dict(rig.mix(ks[5], ks[6], .45), th=th, pose='attack', smear=None, stride=.6 * abs(x), away=ks[5].get('away', 0), behind=0)
    ks = [ks[0], ks[1], ks[2], ks[3], ks[4], ks[5], hold, dict(ks[6]), dict(ks[6]), ks[7]]; ks = [dict(k) for k in ks]
    pts = [((13, 34), -20), ((13, 23), -30), ((12, 21), -36), ((12, 19), -40), ((12, 17), -44), ((12, 14), -52), ((21, 14), -8), ((31 + x * 17, 40 + y * 12), th + 8), ((30 + x * 14, 44 + y * 9), th + 28), (u.off, 0)]
    for i, (k, (o, g)) in enumerate(zip(ks, pts)): k.update(off=o, oa=g, t=i / 9, f=i if i < 5 else i + 10)
    ks[7].update(lean=11 * x, dx=8 * x, dy=4 * max(0, y) * .5, bob=1.4, stride=.9 * abs(x), mouth=1, away=up, arcs=[(u.smear if u.smear != 'linen' else 'steel', 26, 38, 40, th - 118, th + 8, 10)]); ks[8].update(lean=9 * x, dx=6 * x, bob=1.4, stride=.8 * abs(x), away=up); ks[6].update(lean=2 * x, dx=4 * x)
    return ks
SWEEP = (120, 60, 0, -60, -120, -180)                      # по часовой стрелке через шесть соседних клеток, по кадру на клетку
def whirl(u):
    """огромный топор на вытянутых руках проходит по всем шести соседним клеткам, боец поворачивается вслед за ним.
    Кадры 2–7 — ровно по клетке на кадр (игра бьёт врага в этот миг), от спины через правый бок к левому"""
    r = rig.rest(u); out = []
    for i, (t, q) in enumerate([(196, .5), (172, .8), *[(t, 1) for t in SWEEP], (-222, .8)]):
        left = 2 <= i <= 7 and math.cos(math.radians(t)) < -.1 or i == 8; v = 180 - t if left else t; c, s_ = math.cos(math.radians(v)), math.sin(math.radians(v))
        up = s_ > .4 and i > 1; e = 1.7 if up else 1; h = (31 + 14 * c * e, 40 - 9 * s_ * e * 1.3); g = 90 - v; k = dict(r)
        k.update(hand=h, wa=g, off=(h[0] - c * 9, h[1] + s_ * 9), hang=g, lean=6 * c, dx=5 * c, dy=(-3 * s_ if i > 1 else 0), headx=2.6 * c, bob=1.6, behind=up, away=up, rear=int(up), mir=int(left), stride=.8 * c, mouth=int(1 < i < 8), turn_=v, sgn_=-1 if left else 1, sway=-3 * c, long_=q if i < 2 else 1)
        out.append(k)
    out[0] = dict(rig.mix(r, out[0], .6), mir=0, turn_=0, sgn_=1); out.append(dict(rig.mix(r, out[1], .2), mir=0, turn_=0, sgn_=1))
    for i, k in enumerate(out): k.update(pose='skill', f=i, t=i / 9, k=1, charge=0, smear=None, shot=0)
    return out
def slam(u):
    """молотом о землю: раз вполсилы, второй раз с прыжка изо всех сил (кадр 6), и земля вокруг встаёт дыбом"""
    r = rig.rest(u); up = dict(r); up.update(hand=(36, 9), wa=-38, away=True, lean=-6, bob=1, dx=-2, behind=True, off=(30, 14)); top = dict(up, hand=(34, 5), wa=-54, lean=-9, off=(27, 11), dy=-9, bob=-1, mouth=1)
    a = dict(r); a.update(hand=(45, 40), wa=103, off=(37, 38), lean=6, bob=3, dx=3); b = dict(a, hand=(46, 42), wa=101, off=(38, 40), lean=10, bob=5, dx=5, mouth=1)
    out = [rig.mix(r, up, .6), up, a, rig.mix(a, up, .7), up, top, b, b, rig.mix(b, r, .5), r]; out = [dict(k) for k in out]
    for i, k in enumerate(out): k.update(pose='skill', f=i, t=i / 9, k=1, charge=0, smear=None, shot=0, away=i in (0, 1, 3, 4, 5), behind=i in (1, 4, 5))
    return out
def blest(u, way):
    """посох вверх, на кадре 5 удар им о землю (low) или воздетые руки: само чудо у цели рисует игра"""
    r = rig.rest(u); th = rig.DIRS[way][0]; k = d(th)[0]; a = dict(r); a.update(hand=(47, 30), wa=2, off=(14, 32), bob=1, lean=-2 * k, charge=.5); b = dict(a); b.update(hand=(47, 21), wa=-2, off=(12, 22), bob=-1, charge=1, lean=-3 * k)
    h = dict(b, bob=-2, mouth=1, charge=1.4) if not u.low else dict(r, hand=(50, 45), wa=6, bob=2.4, lean=4, mouth=1, off=(12, 38), charge=1.2)
    out = [dict(q) for q in (rig.mix(r, a, .6), a, b, b, b, h, h, rig.mix(h, r, .5), r)]
    for i, q in enumerate(out): q.update(th=th, t=i / 8, f=i, smear=None, pose='attack', shot=0, stride=0)
    out[3]['bob'] -= .6; out[8]['charge'] = 0; return out
def judge(u, way):
    """священный суд: раскрывает книгу, поднимает знак, на знаке вспыхивает огонь; на кадре 5 приговор: знак и книга к врагу. Клеймо у цели рисует игра (art/brand.py)"""
    r = rig.rest(u); th = rig.DIRS[way][0]; k = d(th)[0]; x, y, g = dict(side=(51, 27, 22), up=(50, 19, 9), down=(50, 31, 30), upl=(46, 18, -9), downl=(47, 23, -5))[way]; y += 3 * (u.tier > 3 and way in ('up', 'upl')); left = way in ('upl', 'downl')
    a = dict(r); a.update(hand=(47, 37), wa=8, off=(12, 38), lean=-2 * k, bob=1.4, open_=1, fire=.35); b = dict(a); b.update(hand=(47, 23), wa=0, off=(12, 34), lean=-4 * k, bob=-.6, fire=1)
    h = dict(b, hand=(x, y), wa=g, off=dict(upl=(7, 27), downl=(5, 37)).get(way, (14, 32)), lean=5 * k, dx=2 * k, bob=.4, mouth=1, fire=1.5, headx=1.2 * k); m = dict(rig.mix(a, b, .6), fire=.7)
    out = [dict(q) for q in (dict(rig.mix(r, a, .6), open_=.5, fire=0), a, m, b, b, h, h, dict(rig.mix(h, r, .55), open_=.5, fire=.4, mouth=0), r)]
    for i, q in enumerate(out): q.update(th=th, t=i / 8, f=i, smear=None, pose='attack', shot=0, stride=0, away=3 <= i <= 6 and way in ('up', 'upl'))
    out[4].update(bob=-1.2, fire=1.2); out[6].update(fire=1.1, bob=.8); return out
def openbook(a, m, k, hot, f=0):
    """раскрытая книга на ладони: k — насколько раскрыта, hot — страницы светятся"""
    w = 5 + 6 * k; a.P(m, -w, -10.4, 0, -8.4, w, -10.4, w, 1, 0, 3, -w, 1, vol=1)
    for s in (-1, 1): a.S('glow' if hot else 'paper', s * (w - 1.4), -11.4, s * w * .5, -12, s * .5, -9.6, s * .5, .8, s * w * .5, -.8, s * (w - 1.4), -.8, vol=1, ink=False)
    a.l('leath', 1, 1, 0, -9, 0, 1)
    if k > .8: [a.l('gold' if hot else 'brown', 2, 1, s * 2.6, y, s * (w - 3.4), y - .8) for s in (-1, 1) for y in (-8, -5.6, -3.2)]
def blaze(a, x, y, w, h, f=0):
    """язык огня на знаке: красный край, золотая середина, белое сердце; f качает кончики"""
    j = (0, 2.4, -1.8, 1.2, -2.6, 1.6, -1, 2, 0)[f % 9] * w / 7
    a.S('flame', x - w * .8, y + 4, x - w * 1.15, y - 2, x - w * .8 + j * .5, y - h * .62, x - w * .42, y - h * .36, x + j, y - h, x + w * .44, y - h * .4, x + w * .92 + j * .4, y - h * .7, x + w * 1.15, y - 1, x + w * .8, y + 4, x, y + 6.4, vol=2, lift=-1)
    a.S('flame', x - w * .55, y + 3, x - w * .7, y - 2, x + j * .7, y - h * .66, x + w * .7, y - 1, x + w * .55, y + 3, x, y + 5, vol=1, ink=False, lift=1)
def pitch(u, way):
    """Травник достаёт из сумки грибочек, замахивается левой рукой и кидает на кадре 4"""
    r = rig.rest(u); th = rig.DIRS[way][0]; k = d(th)[0]; out = []
    K_ = (((16, 43), 0, 0, 1), ((10, 27), -5, 0, 1), ((8, 17), -8, 1.4, 1), ((17, 11), -2, 0, 1), ((37 + 5 * k, 24), 7, .6, 0), ((39 + 5 * k, 32), 8, 1.6, 0), ((28, 40), 4, .8, 0), (u.off, 0, 0, 0))
    for i, (o, g, b, has) in enumerate(K_): q = dict(r); q.update(off=o, lean=g * (k if abs(k) > .3 else .4), bob=b, dx=g * .3 * k, shroom=has, away=i in (2, 3), th=th, t=i / 7, f=i, smear=None, pose='attack', shot=0, stride=0, mouth=int(i in (4, 5))); out.append(q)
    return out
def toll(u):
    """набат: изо всех сил бьёт в колокол деревянной колотушкой, три удара (кадры 2, 4, 6), колокол мотает"""
    r = rig.rest(u); out = []; h = (r['hand'][0] + 1, r['hand'][1] - 7)
    K_ = (((10, 26), -50, 0, 1), ((6, 17), -64, -.4, 1), ((37, 9), 74, 1.5, -1), ((15, 11), -20, -1.2, 1), ((38, 9), 80, 2, -1.6), ((12, 12), -30, -1.5, 1), ((38, 9), 80, 2.1, -1.6), ((22, 14), 20, -1.2, 0), ((12, 30), -10, .7, 0), (u.off, 0, 0, 0))
    for i, (o, g, z, b) in enumerate(K_): q = dict(r); q.update(hand=h if i < 8 else rig.lerp(h, r['hand'], (i - 7) / 2), off=o, oa=g, ring_=z, bob=b + .6, lean=(-4, -6, 5, -2, 7, -3, 7, 1, 0, 0)[i], dx=(0, -1, 1, 0, 2, 0, 2, 0, 0, 0)[i], mallet=int(i < 9), away=2 <= i <= 7, mouth=int(i in (2, 4, 6)), pose='skill', f=i, t=i / 9, k=1, charge=0, smear=None, shot=0); out.append(q)
    return out
def peal(u):
    """ручной колокольчик над головой: раскачивает из стороны в сторону"""
    r = rig.rest(u); out = []; up = dict(r); up.update(hand=(45, 13), wa=0, off=(12, 34), bob=-.6)
    for i, g in enumerate((0, -30, 38, -44, 48, -44, 40, -26, 0, 0)): q = dict(up) if 0 < i < 8 else rig.mix(r, dict(up, wa=r['wa']), .5 if i == 0 else .4 if i == 8 else 0); q = dict(q); 0 < i < 8 and q.update(wa=g, hand=(45 + g * .1, 13 + abs(g) * .04), lean=g * .1); q.update(away=0 < i < 8, mouth=int(0 < i < 8), pose='skill', f=i, t=i / 9, k=1, charge=0, smear=None, shot=0); out.append(q)
    return out
def shroom(a, s=1):
    """мухомор: ножка, юбочка, шляпка в крапинку"""
    a.S('bone', -2.4 * s, 0, 2.4 * s, 0, 3.4 * s, 8 * s, 0, 9.4 * s, -3.4 * s, 8 * s, vol=2); a.S('red', -8 * s, 1 * s, -7 * s, -5 * s, 0, -9 * s, 7 * s, -5 * s, 8 * s, 1 * s, 0, 2.6 * s, vol=4); [a.E('white', x * s, y * s, z * s, z * .8 * s, vol=0, ink=False) for x, y, z in ((-4, -2.4, 1.6), (.6, -5.6, 1.7), (4.6, -1.8, 1.4))]
def sung(u, way):
    """голос или колокол: на кадрах 4–6 к врагу идут звуковые волны (beatfx)"""
    r = rig.rest(u); th = rig.DIRS[way][0]; k = d(th)[0]; a = dict(r); a.update(hand=(r['hand'][0] + 1, r['hand'][1] - 7), lean=-4 * k, bob=1, off=(12, 38)); h = dict(r); h.update(hand=(r['hand'][0] + 3, r['hand'][1] - 3), lean=5 * k, bob=.4, mouth=1, off=(10, 33), dx=2 * k)
    out = [dict(q) for q in (rig.mix(r, a, .6), a, a, rig.mix(a, h, .6), h, h, h, rig.mix(h, r, .6), r)]
    for i, q in enumerate(out): q.update(th=th, t=i / 8, f=i, smear=None, pose='attack', shot=0, stride=0, ring_=(0, -.6, -1, .3, 1, -.5, .7, -.3, 0)[i], wa=r['wa'] + (0, -4, -6, 2, 8, 6, 3, 1, 0)[i])
    out[2]['bob'] += .8; return out
def hymn(u, way):
    """пение: вдох полной грудью, потом рот открывается и закрывается в такт, рука ведёт мелодию, волны голоса идут к врагу (voice). На кадре 6 ноты бьют цель"""
    r = rig.rest(u); th = rig.DIRS[way][0]; k = d(th)[0]; out = []; led = bool(u.off_)      # led — регент: правой машет посохом, в левой раскрытые ноты
    S_ = (0, .12, .2, 1, .4, 1.1, .5, 1, .35, 0); W_ = (-1.5, -4, -6, 5, 3, 6.5, 4, 6, 2, 0); B_ = (0, -1, -1.6, .8, 0, 1, .2, .8, .4, 0); G_ = (.4, .8, 1, .6, .9, .5, .9, .5, .3, 0)      # рот, наклон, грудь, рука
    beat_ = ((47, 34), (48, 28), (48, 24), (53, 33), (49, 25), (48, 38), (49, 25), (53, 33), (48, 35), r['hand']) if led else ((12, 38), (8, 31), (7, 26), (4, 35), (8, 25), (14, 35), (8, 24), (3, 34), (10, 38), r['off'])
    for i in range(10):
        q = dict(r); q.update(lean=W_[i] * (k if abs(k) > .3 else .45), bob=B_[i], sv=1 + .035 * G_[i] * (i < 4), dx=(0, -1, -1.6, 1.4, 1, 1.8, 1, 1.6, .6, 0)[i] * k, mouth=0, sing=S_[i], song_=max(0, i - 2) if i < 9 else 0, choir=(0, .25, .6, 1, 1, 1, 1, 1, .5, 0)[i] * (u.song == 'regent'))
        if led: q.update(hand=beat_[i], wa=(6, 0, -8, 34, 4, 16, 4, 34, 10, r['wa'])[i], off=rig.lerp(r['off'], (17, 39), min(1, i / 2, (9 - i) / 2)), open_=min(1, i / 2, (9 - i) / 2), fire=0)
        else: q.update(off=beat_[i], oa=0, hand=rig.lerp(r['hand'], (46, 45), min(1, i / 2, (9 - i) / 2)), wa=rig.lerp(r['wa'], -4, min(1, i / 2, (9 - i) / 2)), long_note=min(1, i / 2, (9 - i) / 2))
        q.update(th=th, t=i / 9, f=i, smear=None, pose='attack', shot=0, stride=0); out.append(q)
    return out
def hymnall(u):
    """умение поющего: поёт на все стороны, руки раскрыты"""
    out = hymn(u, 'side')
    for i, q in enumerate(out): q.update(pose='skill', k=1, charge=0, lean=q['lean'] * .3, dx=0, round_=1)
    return out
def ghosted(a, al, fn):
    """нарисовать полупрозрачным то, что рисует fn"""
    keep = a.img; a.img = np.zeros_like(keep); fn(); m = (a.img[..., 3] > 0) & (keep[..., 3] == 0); a.img[..., 3] = (a.img[..., 3] * al).astype(np.uint8); keep[m] = a.img[m]; a.img = keep
def voice(a, x, y, th, n, m, all_=False):
    """голос виден: дуги волн одна за другой бегут от рта к врагу, у рта ярче, вдали шире. n — который кадр поёт"""
    for i in range(7):
        r = i * 11 - 2 + n * 5.5
        if r < 7 or r > min(62, 8 + n * 14): continue
        t = 4 if r < 24 else 3 if r < 44 else 2; w = 2.8 if r < 24 else 2.2
        for z in ((0, 180) if all_ else (0,)):
            l = [c for q in range(-34, 35, 8) for c in (x + d(th + z + q)[0] * r, y + d(th + z + q)[1] * r)]; a.l(m, 0, w + 1.8, *l); a.l(m, t, w, *l)
def kicked(a, p, u):
    """удар ногой: p.foot — (x, y) стопы, опорная нога на земле. Бьющая нога рисуется поверх подола"""
    y = 46 + p.bob; a.L(u.leg, 6.8, 25, y, 25.4, 52, 25, 56, vol=1)
    with a.at(25, 58): a.S(u.boot, -4, -5, 3, -5, 4, -2, 8, -1, 8.5, 2, -4, 2); a.l(u.boot, 0, 1, -3, 1.5, 8, 1.5)
    a.use('wmid'); X, Y = p.foot[:2]; h = (36, y - 1); L = math.dist(h, (X, Y)); b = max(0, 13 - L * .42); kx, ky = (h[0] + X) / 2 + b * .5, (h[1] + Y) / 2 - b
    a.L(u.leg, 7.6, *h, kx, ky, vol=2); a.L(u.leg, 6.8, kx, ky, X, Y, vol=2); a.L('iron', 4, kx - 1.4, ky - 2.4, kx + 2.4, ky - .4, vol=1); g = p.foot[2] if len(p.foot) > 2 else 0
    with a.at(X, Y, g): a.S(u.boot, -4.4, -5, 3, -5, 4, -2.4, 8.4, -1.4, 9, 2.4, -4.4, 2.6, vol=2); a.l(u.boot, 0, 1.2, -4, 2.2, 8.6, 2.2)
    a.use('legs')
def levelled(u, way):
    """выстрел из арбалета: навёл, выстрелил, отдача"""
    th, sgn = rig.DIRS[way]; r = rig.rest(u); x, y = d(th); out = []
    for i, (e, g) in enumerate(((.5, 0), (1, 0), (1, 0), (1, 0), (1, -4), (1, -2), (.6, 0), (0, 0))):
        k = rig.mix(r, dict(r, hand=(38 + x * (12 + g), 37 + y * (11 + g)), wa=th - g * 2 * sgn, lean=2 * x + g * x, off=(33 + x * 14, 40 + y * 12), hang=180), e); k.update(th=th, t=i / 7, f=i, smear=None, pose='attack', shot=int(i == 4), stride=0, away=way in ('up', 'upl') and 0 < i < 7); out.append(k)
    return out


# ---------------- щит в левой руке
def shield(a, kind, m, trim):
    if kind == 'round': a.E(m, 0, 0, 10, 10, vol=3); ring(a, 0, 0, 9.4, 9.4, trim, 2, 2); a.E(trim, 0, 0, 3.2, 3.2, vol=2)
    elif kind == 'kite': a.S(m, -9, -11, 0, -13, 9, -11, 8, 4, 0, 16, -8, 4, vol=3); a.l(trim, 3, 2, 0, -11, 0, 13); a.l(trim, 3, 2, -8, -3, 8, -3)
    elif kind == 'tower': a.S(m, -10, -16, 0, -18, 10, -16, 10, 16, 0, 18, -10, 16, vol=3); a.L(trim, 2.6, -10, -15, 10, -15, vol=1); a.L(trim, 2.6, -10, 15, 10, 15, vol=1); a.E(trim, 0, 0, 4, 4, vol=2)
    elif kind == 'bastion':                                   # Бастион: щит-стена с золотым краем и башней на гербе
        a.S(trim, -12, -14, 0, -19, 12, -14, 12, 9, 7, 16, 0, 20, -7, 16, -12, 9, vol=3); a.S(m, -9.4, -12, 0, -16, 9.4, -12, 9.4, 8, 5.4, 13.6, 0, 17, -5.4, 13.6, -9.4, 8, vol=2, ink=False)
        a.P('silver', -5.4, 7, -4.4, -4, -5.8, -4, -5.8, -9, -3.4, -9, -3.4, -7, -1.2, -7, -1.2, -9, 1.2, -9, 1.2, -7, 3.4, -7, 3.4, -9, 5.8, -9, 5.8, -4, 4.4, -4, 5.4, 7, vol=1); a.S(K, -1.8, 7, -1.8, 2, 0, .4, 1.8, 2, 1.8, 7, vol=0, ink=False); a.R(K, -.8, -4, 1.6, 2.4, vol=0, ink=False)
        [a.E('white', x, y, 1, 1, vol=0, ink=False) for x, y in ((-10.6, -11), (10.6, -11), (-10.6, 7), (10.6, 7))]
    elif kind == 'crusader':                                  # Паладин: белое поле, золотой край, красный крест
        a.S('gold', -10, -12, 0, -14.4, 10, -12, 9, 5, 0, 17.6, -9, 5, vol=3); a.S(m, -7.8, -10, 0, -12, 7.8, -10, 6.8, 4, 0, 14.4, -6.8, 4, vol=2, ink=False)
        cross(a, trim, 3.4, 0, -9.6, 11, 5.8, -3, vol=1); [a.E('white', x, y, .9, .9, vol=0, ink=False) for x, y in ((-8.6, -10.4), (8.6, -10.4), (0, 15.6))]
    elif kind == 'heater': a.S(m, -9, -11, 9, -11, 9, 1, 0, 12, -9, 1, vol=3); cross(a, trim, 2.2, 0, -8, 7, 5, -3, vol=0)
    elif kind == 'spike': a.S(m, -10, -14, 10, -14, 11, 6, 0, 15, -11, 6, vol=3); [a.P('steel', x - 3, y - 2, x - 1, y - 9, x + 2, y - 2, vol=1) for x, y in ((-5, -5), (6, -5), (0, 6))]; a.L(trim, 2, -10, -13, 10, -13, vol=1)
    elif kind == 'book': a.R(m, -6, -8, 12, 14, vol=2); a.R('paper', -5, 5, 10, 2, vol=0); a.gem(trim, 0, -1, 2.4)
    elif kind == 'crook': staff(a, m, 24, 'crook')
    elif kind == 'sun': staff(a, m, 28, 'sun')
    elif kind == 'axe': pass
    elif kind == 'bag': pouch(a, 0, 4, 1.1, m, False)
    elif kind == 'lamp': staff(a, trim, 4, 'lamp')
    elif kind == 'anvil': a.S('iron', -9, -5, 9, -5, 5, 0, 5, 5, -5, 5, -4, 0, vol=2)


# ---------------- ручные звери на плече: ястребы Дрессировщика, Пугача и Ястребника, дракончик Хозяина чудовищ. Лапы в (0, 0), смотрят вправо
def wings_(a, k, z, m, m2, s=1.):
    """птичье крыло: k сторона, z от -1 (вниз) до 1 (вверх)"""
    T_ = [(k * x * s, (y - q * z) * s) for x, y, q in ((3, -9, 0), (10, -11.6, 5), (17, -10, 11), (20.4, -5, 13), (17, -3.4, 9), (15.4, -.6, 8), (12, -1, 5), (9.6, 1.2, 3), (4, -3, 0))]
    a.P(m, *[c for q in T_ for c in q], vol=2); a.l(m2, 3, 1.4, *T_[0], *T_[1], T_[2][0], T_[2][1] + 1)
    for i, j in ((3, 2), (5, 2), (7, 1)): a.l(m, 0, 1, *T_[i], T_[j][0] * .8 + T_[0][0] * .2, T_[j][1] * .8 + T_[0][1] * .2 + 1.6)
def owl(a, wing=None, look=0, shut=False, cry=0, bow=0):
    """филин: ушки, круглые янтарные глаза, крапчатая грудь. wing — None сложены, иначе взмах от -1 до 1"""
    if wing is not None: a.use('wmid'); [wings_(a, k, wing, 'dfur', 'fur') for k in (-1, 1)]; a.use('off')
    a.P('dfur', -5, -2, -1.4, -1, -3, 5.4, -6.4, 4.4, vol=1); [a.l('dgold', 3, 1.4, x, -.6, x + .6, 1.4) for x in (-1.4, 2.6)]
    a.S('dfur', -6.2, -3, -6.2, -10, 0, -12, 6.2, -10, 6, -3, .4, .8, vol=3); a.S('fur', -2.6, -3, -2.6, -8, 1.4, -9.6, 5, -8, 4.6, -2.6, 1.4, -.6, vol=2, ink=False); [a.tone('dfur', 1, x, y, x, y + 1) for x, y in ((-1, -7), (2, -6), (4, -4), (0, -4), (2, -2.4))]
    if wing is None: a.S('dfur', -6.8, -10, -3.4, -9, -2.8, -4, -5.2, 2.4, -7.6, -2, vol=2); [a.l('fur', 2, 1, -5.8, y, -3.8, y + 1) for y in (-7, -4.4)]
    with a.at(look * 1.6, -9 + bow, bow * 7):
        a.P('dfur', -6.8, -4, -7.8, -12.4, -3.4, -9.4, 3.6, -9.4, 7.8, -12.4, 6.8, -4, 4, .4, -4, .4, vol=3); [a.E('fur', k * 3 + look * .8, -4.4, 3.3, 3.4, vol=0, ink=False, lift=1) for k in (-1, 1)]
        for k in (-1, 1):
            x = k * 3 + look * .8
            if shut: a.l(K, 0, 1.2, x - 2, -4, x + 2, -4)
            else: a.E('amber', x, -4.6, 2.3, 2.3, vol=0, ink=False, lift=0); a.E('amber', x - .3, -5, 1.4, 1.4, vol=0, ink=False, lift=1); a.E(K, x + .4, -4.5, 1.2, 1.3, vol=0, ink=False)
        a.l('dfur', 0, 1.2, look, -8, look, -5.6); a.P('dgold', look - 1.4, -3.4, look + 1.6, -3.4, look + .4, -.4 + cry * .6, vol=1)
        if cry: a.l('ruby', 1, 1.2, look, -1, look + .4, 1.4)
M['hawk'] = ramp('17131f', '332c36', '5a4c50', '86746e', 'b8a698'); M['hbar'] = ramp('5c4a4c', '96806e', 'd8c4a0', 'f0e2c2', 'fffaea')      # тёмный ястреб: спина и пёстрая грудь
M['lhawk'] = ramp('3a2028', '74402e', 'b26c36', 'e0a050', 'ffdc94'); M['lbar'] = ramp('8a7468', 'c0a890', 'f0e6d4', 'fffaf0', 'ffffff'); M['claw'] = ramp('5a3010', 'a86414', 'f0b428', 'ffdc50', 'fff4a0')      # светлый ястреб Ястребника; лапы и восковица
HW = dict(hawk='hbar', lhawk='lbar')
def hawkhead(a, m, shut=False, cry=0, small=False):
    """голова ястреба в профиль: плоское темя, нависшая бровь, жёлтый глаз, загнутый тёмный клюв. Затылок около (-4, -1)"""
    b = HW[m]
    if cry: a.P('ruby', 4, -.4, 7, 0, 6.4, 2, 3.6, 2, vol=0); a.P('iron', 3.6, 1.6, 6.8, 1.6 + cry, 3.6, 3, vol=0)      # нижняя половина клюва и язык
    a.P('iron', 4.6, -3.8, 7.4, -3.8, 9, -2, 9, 1.2, 8, 1.2, 7.4, -.4, 4.6, -.4, vol=0); a.l('iron', 4, 1, 6.8, -3.2, 8, -2.2); a.tone('iron', 0, 8, .2)
    a.S(m, -5.4, 2, -5.6, -2.4, -4, -5.6, .6, -6.6, 4.4, -5.6, 5.6, -2.8, 4.4, .8, 1.6, 3.2, vol=3); a.S(b, -.6, 1.6, 1.4, -.2, 4.8, -.6, 4, 1.8, 1.4, 3, vol=1, ink=False); a.tone('claw', 3, 5, -3, 5, -2)
    if shut: a.l(K, 0, 1.1, 1, -1.6, 4, -1.6)
    else: a.tone(K, 0, 0, -3, 0, -2, 1, -1, 2, -1); a.tone('claw', 3, 1, -3, 2, -3, 1, -2); a.tone('claw', 4, 1, -3); a.tone(K, 0, 2, -2, 3, -2)
    a.l(b, 3, 1, -3.6, -4, -1, -4.8); a.l(K, 0, 1.2, -.4, -4.4, 4.6, -3)                                    # светлая полоса и злая бровь
def talons(a, x, y, q=0, s=1., open_=False):
    """жёлтая лапа с чёрными когтями"""
    with a.at(x, y, q, s):
        for k in ((-2.6, .6, 3) if open_ else (-1.8, .4, 2.6)): a.l(K, 0, 3, 0, -1, k, 2); a.l('claw', 3, 1.5, 0, -1, k, 1.4); a.tone(K, 0, k - .4, 2.6)
def hawkwing(a, k, z, m, s=1., under=False):
    """длинное острое крыло; k — сторона, z от -1 (вниз) до 1 (вверх), under — видна светлая полосатая изнанка"""
    b = HW[m]; T_ = [(k * x * s, (y - q * z) * s) for x, y, q in ((2, -9.6, 0), (8.6, -13, 7), (16, -11, 14), (24, -6, 20), (19.4, -4.4, 13.4), (18, -2.4, 11), (14.4, -1.6, 8), (12.6, .2, 6), (9, .2, 3.4), (3, -3, 0))]
    a.P(m, *[c for q in T_ for c in q], vol=2)
    if under: a.P(b, *[c for q in (T_[0], T_[1], T_[2], T_[4], T_[6], T_[8], T_[9]) for c in (q[0] * .94, q[1] + .8)], vol=1, ink=False)
    a.l(m, 3, 1.5, *T_[0], *T_[1], *T_[2], (T_[2][0] + T_[3][0]) / 2, (T_[2][1] + T_[3][1]) / 2)
    for i, j in ((4, 2), (6, 2), (8, 1)): a.l(m, 0, 1, *T_[i], T_[j][0] * .75 + T_[0][0] * .25, T_[j][1] * .75 + T_[0][1] * .25 + 1.6)
def hawk(a, wing=None, look=0, shut=False, cry=0, bow=0, m='hawk'):
    """злой ястреб-тетеревятник в профиль: плоская голова, нависшая бровь, загнутый клюв, пёстрая грудь, полосатый хвост. wing — None сложены, иначе взмах от -1 до 1"""
    b = HW[m]
    if wing is not None: a.use('wmid'); [hawkwing(a, k, wing, m) for k in (1, -1)]; a.use('off')
    a.P(m, -5.4, -4, -1.6, -2, -5, 9.4, -9.6, 8, vol=1); [a.l(b, 1, 1.2, -8 + i * .9, 6.6 - i * 3, -4 + i * .7, 7.8 - i * 3) for i in (0, 1)]                      # хвост с полосами
    a.S(m, -5.6, -4, -6, -11, -2, -14, 3.6, -13, 6, -8, 4.6, -3, 1, -.4, -3, -.6, vol=3); a.S(b, -1.4, -4, -.6, -11, 3.4, -12.4, 5.6, -8, 4.2, -3, 1, -1, vol=2, ink=False)
    [a.l(m, 2, 1, x, y, x + 1, y + .6) for x, y in ((0, -10), (3, -9.4), (1.6, -7.6), (4.6, -7), (0, -5.8), (3, -5.2), (1.4, -3.6))]                             # рябь на груди
    [talons(a, x, 0) for x in (-1.6, 2.6)]
    if m == 'lhawk': a.l('red', 3, 1.2, -1.6, -1, -2, 4.6); a.tone('gold', 4, -2, 5, -3, 5); a.tone('gold', 2, -2, 6, -3, 6)                                # опутенки с бубенчиком
    if wing is None: a.S(m, -5.4, -12.6, -1.8, -10.6, -1.6, -5.4, -4, .4, -8.6, 6.4, -7.8, -3, vol=2); a.l(m, 3, 1.2, -4, -11, -6, -5, -7, 1); a.l(m, 0, 1, -3, -6, -5.6, 1); a.l(m, 0, 1, -4.6, -4.6, -7, 3.4)
    with a.at(look * 1.4 - .4, -14 + bow, bow * 9 - cry * 8): hawkhead(a, m, shut, cry)
def hawkfly(a, z=1., m='lhawk', dive=False, strike=False, cry=0, far=None):
    """ястреб в полёте сбоку, смотрит вправо, середина тела в (0, 0). z — взмах от -1 (вниз) до 1 (вверх); dive — пике: крылья сложены, лапы вперёд; strike — удар когтями"""
    b = HW[m]
    def side(x, y, z, near):                                   # крыло сбоку: вверху видна светлая изнанка, внизу тёмный верх
        up = z > 0; L_ = 22.6 * abs(z) + 2.4; j = -1 if up else 1; e = 1 - abs(z)
        T_ = ((5, 0), (6 - e * 1, .46), (.6 - e * 4, .80), (-8.6 - e * 6, 1.04), (-8 - e * 5, .80), (-6.4 - e * 4, .70), (-8 - e * 3, .56), (-6.6 - e * 2, .46), (-8 - e, .32), (-6, 0)); T_ = [(x + u, y + j * v * L_) for u, v in T_]
        a.P(m, *[c for q in T_ for c in q], vol=2, lift=0 if near else -1)
        if up and near and z > .3: a.P(b, *[c for q in (T_[0], T_[1], T_[2], T_[5], T_[7], T_[9]) for c in (q[0] - .6, q[1] + 1)], vol=1, ink=False); [a.l(m, 2, 1, x - 4.6 - e * k, y - L_ * v, x + 3.4 - e * 2, y - L_ * (v + .02)) for v, k in ((.22, 1), (.40, 2), (.58, 3))]
        if near: a.l(m, 3 if up else 4, 1.4, *T_[0], *T_[1], *T_[2], (T_[2][0] + T_[3][0]) / 2, (T_[2][1] + T_[3][1]) / 2)
        if near and abs(z) > .3: a.P(m, *T_[3], *T_[4], (T_[4][0] + T_[2][0]) / 2, (T_[4][1] + T_[2][1]) / 2, (T_[2][0] + T_[3][0]) / 2, (T_[2][1] + T_[3][1]) / 2, vol=0, ink=False, lift=-1)      # тёмный кончик
        if near and abs(z) > .3: [a.l(m, 0, 1, *T_[i], T_[i][0] * .55 + T_[1][0] * .45, T_[i][1] * .8 + T_[1][1] * .2) for i in (4, 6, 8)]
    if dive:
        with a.at(0, 0, 24):
            a.P(m, 1, -4, -6, -8.6, -19, -7.6, -12, -4.4, -6, -1, vol=2, lift=-1); a.P(m, -6, -2.4, -19, -2.6, -20, 1.6, -7, 3, vol=1); [a.l(b, 1, 1.2, x, -2, x - .4, 1.6) for x in (-17, -13.6)]
            a.S(m, -9, 0, -4, -4.6, 5, -4.4, 9, -1, 6, 3.4, -2, 4, vol=3); a.S(b, -5, 2, 2, .2, 8, 0, 5.6, 3.2, -1, 3.8, vol=1, ink=False)
            for x in (3, 7): a.L(b, 2.6, x - 2, 2.6, x + 1, 5.6, vol=0); talons(a, x + 2.2, 6.6, -40, 1, True)
            a.P(m, 5, -3.4, 0, -5.6, -9, -5.4, -21, -1, -14, .6, -9, 1.6, -2, 2.6, 4, 1, vol=2); a.l(m, 3, 1.4, 4, -3, 0, -4.6, -8, -4.4, -17, -1.6); a.l(m, 0, 1, -14, .2, -5, -1.6); a.l(m, 0, 1, -9, 1.4, -1, -.6)
            with a.at(9.6, -2, -12): hawkhead(a, m, False, cry)
        return
    if strike:
        with a.at(0, 1, -34):
            for x, q in ((5, 0),): side(x, -3, 1, False)
            a.P(m, -6, -1.6, -16, -3.6, -18, 3, -7, 3.4, vol=1); [a.l(b, 1, 1.2, x, -2.4, x - .4, 2.6) for x in (-15, -11.6)]
            a.S(m, -8, 0, -4, -4.6, 5, -4.4, 9, -1, 6, 3.6, -2, 4, vol=3); a.S(b, -5, 2, 2, .2, 8, 0, 5.6, 3.4, -1, 3.8, vol=1, ink=False); [a.l(m, 2, 1, x, y, x + .6, y + 1) for x, y in ((-1, 2), (2, 1.6), (5, 1.2))]
            side(-1, -2.6, 1, True)
        for x, y in ((6, 9), (10.6, 5.4)): a.L(b, 3, x - 5, y - 4, x, y, vol=1); a.L('claw', 1.8, x, y, x + 3, y + 1.4, vol=0); talons(a, x + 4.6, y + 1.6, -72, 1.25, True)
        with a.at(6.4, -8.6, 4): hawkhead(a, m, False, 1)
        return
    side(3.4, -2.4, z if far is None else far, False)
    a.P(m, -6, -1.8, -18, -3, -19.4, 2, -7, 2.2, vol=1); [a.l(b, 1, 1.2, x, -1.6, x - .4, 1.6) for x in (-15.4, -12)]
    a.S(m, -10, 0, -4, -3.8, 5, -4, 9, -1.6, 7, 2.2, -2, 3, vol=3); a.S(b, -6, 1.4, 2, .2, 8, -.2, 6, 2.2, -1, 2.8, vol=1, ink=False); [a.l(m, 2, 1, x, y, x + 1, y + .6) for x, y in ((-1, 2), (2, 1.4), (4.6, 1.8))]
    talons(a, -5.4, 3, 60, .7)
    side(-.6, -2.2, z, True)
    with a.at(10.4, -2.8, 0, .88): hawkhead(a, m, False, cry)
def batwing(a, k, z, m, bone, s=1.):
    """крыло дракончика: пальцы, между ними перепонка дугами"""
    q = [(k * x * s, (y - w * z) * s) for x, y, w in ((2, -9, 0), (8, -15, 6), (18, -13, 12), (15, -6, 8), (12.4, -3, 5), (8.4, -3.4, 3), (5.4, -1.4, 1))]
    a.P(m, *q[0], *q[1], *q[2], *[(q[2][i] + 2 * q[3][i]) / 3 - (0, 1)[i] * 2 for i in (0, 1)], *q[3], *[(q[3][i] + q[5][i]) / 2 - (0, 1)[i] * 2 for i in (0, 1)], *q[4], *[(q[4][i] + q[6][i]) / 2 - (0, 1)[i] * 2 for i in (0, 1)], *q[6], vol=2)
    a.L(bone, 1.7, *q[0], *q[1], *q[2], vol=0, ink=False); [a.l(bone, 1, 1.1, *q[1], *q[i]) for i in (3, 4)]; a.P('bone', q[1][0] - 1, q[1][1], q[1][0] + k * .6, q[1][1] - 3.4, q[1][0] + 1.2, q[1][1], vol=0)
def drakehead(a, m='red', roar=0, shut=False):
    """голова дракончика: рожки, морда, янтарный глаз; roar открывает пасть"""
    for z in (-1.4, 1.4): a.S('bone', -2 + z, -5, -5 + z, -7, -9 + z, -11.4, -5.6 + z, -9.4, -.4 + z, -7, vol=1)
    a.P(m, -3.6, -2, -7.4, -2.6, -4, 1.4, vol=1)
    if roar: a.S(m, -1, 0, 4, 1.4, 9, 4.4, 5, 5, 0, 3, vol=1); a.P('ruby', 1, -1, 9, -1, 8, 3.4, 3, 2, vol=0, ink=False)
    a.S(m, -4, 1, -4.4, -4, -.6, -7, 3.6, -6.4, 7, -4.4, 11, -4, 11.6, -1, 7, .6 - roar, 2, 1.6, vol=3); [a.P('white', v, -.4, v + 1.6, -.4, v + .8, 1.8, vol=0, ink=False) for v in ((6, 9) if roar else (8,))]
    a.tone(K, 0, 10, -3.4)
    if shut: a.l(K, 0, 1.2, 1, -3, 4, -3)
    else: a.E('amber', 2.4, -3.4, 2, 1.9, vol=0, ink=False, lift=1); a.l(K, 0, 1.2, 2.8, -4.4, 2.8, -2.6)
    a.l(m, 0, 1.2, .4, -6, 4.8, -4.8)
def drakelet(a, p, wing=None, look=0, shut=False, roar=0, sway=0, bow=0, m='red', mem='rust'):
    """дракончик: длинная шея, рожки, ошейник с шипами, хвост обвивает плечо"""
    a.use('wmid'); w = wing if wing is not None else None
    if w is not None: [batwing(a, k, w, mem, m, 1.12) for k in (1, -1)]
    a.use('off'); a.L(m, 3.4, -4, -3, -9, 0, -11 + sway, 6, -8 + sway, 11, vol=2); a.L(m, 2.2, -8 + sway, 11, -4 + sway, 12.6, vol=1); a.P('gold', -5 + sway, 10, .6 + sway, 12.4, -5 + sway, 15, vol=1)
    if w is None: a.S(mem, -2, -10, -7, -17, -13, -12, -13, -3, -9, 1.6, -7, -3, -4.4, -2, vol=2); a.l(m, 3, 1.3, -2.6, -9.6, -7, -16, -12, -11); a.l(mem, 0, 1, -7, -14, -9, -1)
    a.S(m, -6, -1, -6.6, -7, -2.4, -11, 3, -10, 5, -5, 3.4, -.6, vol=3); a.S('gold', 0, -9, 3.4, -9.4, 5, -5, 3.4, -.8, 1, -1, vol=1, ink=False); [a.l('dgold', 1, 1, 1, y, 4.4, y) for y in (-7, -4.6, -2.4)]
    a.S(m, -5, -.4, -4.4, -5, 0, -4.6, 1, 0, 2.4, 1.6, -3, 1.6, vol=2); [a.l('bone', 3, 1.2, x, 1, x + .4, 2.2) for x in (-1.4, .6, 2.6)]
    x, y = .6 + look, -16 + bow; a.L(m, 4.8, 0, -8, 2 + look * .4, -12 + bow * .4, x, y, vol=2); a.l('gold', 2, 1.6, 2.6, -8.6, 3.6 + look * .4, -12 + bow * .4, x + 1.6, y + 1)
    a.L('leath', 2.6, .4 + look * .3, -11 + bow * .3, 5.4 + look * .3, -11.6 + bow * .3, vol=1); [a.tone('silver', 4, v + look * .3, -11.6 + bow * .3) for v in (1, 3, 5)]      # ошейник
    with a.at(x, y, bow * 5 - roar * 9):
        drakehead(a, m, roar, shut)
    if roar > .9:                                              # огонёк из пасти
        with a.at(x + 11, y + 1, 0): j = p.f % 2 * 2; a.S('flame', 0, -2, 7, -5, 16 + j, -2, 11, 1, 17 - j, 3.4, 7, 4, 0, 1.6, vol=2); a.S('flame', 1, -1, 6, -2.4, 11, 0, 6, 1.6, vol=0, ink=False, lift=2)
LOOP = ((0, 0), (-1, -7), (2, -16), (8, -24), (15, -29), (19, -29), (14, -25), (7, -16), (1, -6), (0, 0))      # облёт над головой в умении
def pet(a, u, p):
    """питомец живёт своей жизнью: вертит головой, моргает, на замахе раскрывает крылья, в умении взлетает и кричит, при гибели хозяина слетает и садится рядом"""
    x, y = u.perch; kw = dict(shut=bool(p.blink or p.hurt and p.pose != 'death')); w = None; look = 0; cry = 0; bow = 0; f = p.f; mat = a.mat; a.mat = p.base
    if p.pose == 'idle': i = round(p.t * 6); look = (0, 0, 1, 1, 0, 0)[i]; y += .5 * math.sin(i)
    elif p.pose == 'walk': i = round(p.t * 8); y += .8 * math.sin(i * math.tau / 4); w = (None, None, -.3, -.1)[i % 4]
    elif p.pose == 'attack': k = d(p.th)[0]; w = (.2, .8, 1, .7, -.7, .3, -.2, None, None)[min(8, f)]; cry = int(3 < f < 7); q = (0, -1, -1, -2, 3, 3, 2, 1, 0)[min(8, f)]; x += q * (k if abs(k) > .3 else .3); y -= (0, 0, 1, 3, 5, 3, 1, 0, 0)[min(8, f)]; look = 1 if k > 0 else -1; look *= f < 8
    elif p.pose == 'skill' and u.circle: w = (.3, .8, 1, .6, 1, .6, 1, .5, None, None)[f]; cry = int(1 < f < 8); y -= (0, 1, 2, 2, 2, 2, 2, 1, 0, 0)[f]      # остаётся на плече и кричит, летает второй
    elif p.pose == 'skill': q = LOOP[f]; x += q[0]; y += q[1]; w = (.4, 1, -.8, .8, -.7, .7, -.7, .8, .3, None)[f]; cry = int(3 < f < 7); look = int(2 < f < 8)
    elif p.pose == 'turn': q = ((7, -7), (31 - x, -29), (31 - x, -29), (7, -7))[f]; x += q[0]; y += q[1]; w = (.7, -.6, .8, -.4)[f]
    elif p.pose == 'hurt': i = round(p.t * 4); x -= (3, 5, 3, 1)[i]; y -= (3, 5, 2, 0)[i]; w = (1, -.6, .7, None)[i]; cry = int(i < 2)
    elif p.pose == 'death':                                    # падает только хозяин
        i = round(p.t * 7); a.mat = (u.size, 0, 0, u.size, OX_ + 30 - 30 * u.size, OY_ + 60 - 60 * u.size); q = ((x, y), (x - 1, y - 5), (x - 2, y - 14), (x - 3, y - 20), (x - 2, y - 17), (x + 2, y - 5), u.rest_, u.rest_)[i]; x, y = q; w = (.5, 1, -.7, .8, -.6, .7, -.2, None)[i]; cry = int(1 < i < 5); bow = (0, 0, 0, 0, 0, 0, 1, 2)[i]; kw['shut'] = i > 6
    a.use('off')
    with a.at(x, y):
        if u.pet == 'owl': owl(a, w, look, cry=cry, bow=bow, **kw)
        elif u.pet == 'hawk': hawk(a, w, look, cry=cry, bow=bow, m=u.bird, **kw)
        else:
            if p.pose not in ('skill', 'turn', 'death') and u.hold:      # цепь от ошейника к руке
                h = p.off[0] - x, p.off[1] - y; a.use('wmid'); z = [c for j in range(7) for c in (2 + (h[0] - 2) * j / 6 - 5 * math.sin(math.pi * j / 6), -10 + (h[1] + 9) * j / 6)]; a.l('grey', 0, 2.8, *z); [a.tone('silver', 3 if j % 2 else 4, z[2 * j], z[2 * j + 1], (z[2 * j] + z[(2 * j + 2) % 14]) / 2, (z[2 * j + 1] + z[(2 * j + 3) % 14]) / 2) for j in range(6)]; a.use('off')
            drakelet(a, p, w, look, roar=cry * (1 if p.pose == 'skill' else .8), sway=p.sway * .5 if p.pose != 'death' else 0, bow=bow * 2, **kw)
    if u.circle: circling(a, u, p)
    a.mat = mat
def circling(a, u, p):
    """второй ястреб Ястребника: кружит над головой. Ближняя половина круга идёт выше шляпы, дальняя уходит за шляпу, лицо открыто всегда"""
    a.mat = (u.size, 0, 0, u.size, OX_ + 30 - 30 * u.size, OY_ + 60 - 60 * u.size); f = p.f; m = u.bird; Z = (.75, .5, .55, 1, -.6, .8, .55, .5, 1, -.6)
    if p.pose == 'death':                                      # снижается и садится рядом с первым
        i = round(p.t * 7); x, y, z = ((22, -8, .8), (30, -10, -.5), (37, -8, .4), (43, -3, .3), (45, 5, .9), (44, 14, -.4), (41, 24, .9), (39, 33, None))[i]; a.use('fxfront' if i > 4 else 'fxback')
        with a.at(x, y, 0, .9 if z is None else .74): hawk(a, None, 0, m=m) if z is None else hawkfly(a, z, m)
    elif p.pose == 'walk':
        w = p.t * math.tau; a.use('fxback')
        with a.at(12 + 2 * math.sin(w), -7 + 1.6 * math.cos(w), -4, .74): hawkfly(a, math.cos(w + .4) * .8 + .1, m)
    else:
        q = math.tau / 4 if p.pose == 'turn' else math.tau * ((round(p.t * 10) if p.pose == 'idle' else f) + .5) / 10; s = math.sin(q); n = s > 0; e = .74 + .26 * abs(s); k = .80 + .06 * s; a.use('fxfront' if n else 'fxback')
        with a.at(31 - 25 * math.cos(q), -3 - 7 * s if p.pose != 'turn' else -25, 0, k * e * (1 if n else -1), k): hawkfly(a, .35 if p.pose == 'turn' else Z[(round(p.t * 10) if p.pose == 'idle' else f) % 10], m, cry=int(p.pose == 'skill' and 3 < f < 8))
def slow(u):
    """спокойная стойка на 10 кадров вместо 6: за это время ястреб успевает неспешно облететь круг"""
    out = []
    for i in range(10): w = math.sin(i / 10 * math.tau); v = math.sin(i / 10 * math.tau - .7); r = rig.rest(u); r.update(bob=.7 + .7 * w, hand=(u.hand[0], u.hand[1] + .8 * v), wa=u.wa + 1.5 * w, off=(u.off[0], u.off[1] + .8 * v), sway=w, hang=180 + 5 * w, blink=False, t=i / 10, f=i); out.append(r)
    return out


def torse(a, x0, x1, y, n, w):
    """красно-белый жгут вокруг шлема, как у Рыцаря ордена: наклонные витки, посередине выше"""
    g = (x1 - x0 - 2.6) / n
    for i in range(n): x = x0 + i * g; v = -(1 - abs((i + .5) / n * 2 - 1)) * 2; a.S('red' if i % 2 else 'white', x, y + 1.4 + v, x + 2.6, y + 1.4 - w * .72 + v, x + g + 2.2, y + 2 - w * .72 + v, x + g - .2, y + 2.6 + v, vol=1)
def mantle(a, s):
    """намёт: красные и белые полосы ткани из-под жгута, развеваются за спиной"""
    for k in (-1,):
        z = .82; X = lambda x: 31.6 + k * x * (1 if k < 0 else .92)
        a.S('white', X(9), 17, X(15), 17, X(19 * z), 23, X(24 * z), 22 + s, X(25 * z), 30 + s, X(21 * z), 28 + s, X(22 * z), 38 + s, X(15), 31, X(11), 30, vol=3)
        a.S('red', X(9), 14, X(16), 13, X(21 * z), 18, X(27 * z), 15 + s, X(28 * z), 22 + s, X(23 * z), 22 + s, X(20 * z), 28 + s, X(14), 23, X(10), 22, vol=3); a.l('red', 1, 1.2, X(12), 17, X(18 * z), 21, X(23 * z), 19 + s)
def redscarf(a, s):
    """красный шарф вокруг ворота, узел у плеча и два конца на ветру"""
    a.S('red', 19, 35, 14, 38 + s * .4, 5 + s, 36 + s, -3 + s * 2, 39 + s * 1.6, 4 + s, 41 + s, 13, 42, 20, 39, vol=2); a.S('red', 19, 40, 13, 46, 8 + s, 51 + s, 5 + s * 1.6, 57 + s, 11 + s, 54.6, 16, 49, 21, 43, vol=2)
    a.S('red', 17.6, 34, 24, 38.4, 31.6, 40.4, 39.6, 38.4, 45.8, 34, 46.8, 37.6, 41, 42, 31.6, 44, 22.4, 42, 16.6, 37.6, vol=3); a.l('red', 1, 1, 21, 39, 31.6, 42.2, 42, 39); a.E('red', 18.4, 38, 3, 2.8, vol=1)
def plumewing(a, k, x, y, s=1., tip=None):
    """крыло на шлеме: три ряда длинных перьев вверх и назад"""
    with a.at(x, y, 0, k * s, s):
        for i, (u, v, w) in enumerate(((13, -4, 3), (14.6, -10, 3.4), (12, -16, 3.6), (6.4, -20, 3.4))): a.S('white', 0, 2, u * .5 + v * .06, v * .5 + w, u, v, u * .5 - w * .7, v * .56 - w * .5, vol=2); tip and a.l(tip, 3, 1.6, u * .86, v * .84, u, v)
        a.S(tip or 'silver', -2, 3, -1.6, -5, 2.6, -7, 4.4, -2, 3, 3, vol=2)


# ---------------- головы
def hat(a, p, u):
    h, m, t = u.hat, u.hm, u.ht; s = p.sway
    if h == 'tamer':                                          # Дрессировщик: кожаная шляпа с широкими полями, лента из клыков, перо филина
        feather(a, 21, 9, 38, 'fur', .72, s); a.S(m, 19, 16, 20.6, 7, 25, 3, 31, 4.6, 37, 2.6, 42, 7, 44, 16, 31, 14, vol=4); a.l(m, 1, 1.4, 31, 5, 30.6, 9)
        a.S(m, 8, 16.4, 15, 14.6, 20, 15.4, 31, 13.4, 43, 15, 48.6, 13.4, 55, 14.6, 50, 19.6, 43, 20.6, 31, 18, 19, 21, 12, 20, vol=3); a.L(t, 2.6, 20, 13.4, 31, 11.2, 43, 13, vol=1); [a.P('bone', x - 1.4, y, x + 1.4, y, x, y + 4.4, vol=0) for x, y in ((24, 12.8), (29, 12), (34, 12), (39, 12.8))]
        return
    if h == 'skull':                                          # Хозяин чудовищ: череп чудища вместо шлема, в глазницах тлеет изумруд, верхние клыки надо лбом
        for k in (-1, 1): a.S('obone', 31 + k * 11, 9, 31 + k * 16, 6, 31 + k * 20, -2, 31 + k * 19, -10, 31 + k * 24.6, -3, 31 + k * 23.6, 7, 31 + k * 15, 15, vol=3); [a.l('obone', 1, 1.2, 31 + k * x, y, 31 + k * (x + 3.4), y + 2.6) for x, y in ((15.6, 5), (18.4, 1))]
        a.S(m, 14.6, 23, 15, 12, 20, 4, 31, .4, 42, 4, 47.4, 12, 47.6, 23, 43, 25, 42, 18, 31, 16, 21, 18, 19.6, 25, vol=4)
        a.S(m, 23.6, 13, 26, 5, 31, 3, 36.4, 5, 39, 13, 37.4, 18, 31, 19.4, 25, 18, vol=3); [a.S(K, 31 + k * 2.4, 15.4, 31 + k * 4, 13.6, 31 + k * 4.4, 16.6, vol=0, ink=False) for k in (-1, 1)]
        for k in (-1, 1): a.S(K, 31 + k * 7, 10.6, 31 + k * 12.6, 7.6, 31 + k * 13.4, 12.6, 31 + k * 8.6, 14, vol=0, ink=False); a.E(t, 31 + k * 10.6, 11, 1.8, 1.4, vol=0, ink=False, lift=1)
        a.l(m, 1, 1, 31, 1.6, 30.4, 5, 31.6, 8); [a.P('white', x - w, y, x + w, y, x + (x > 31) * -.4, y + l, vol=0) for x, y, w, l in ((21.6, 18.6, 1.9, 6.4), (26, 18.8, 1.5, 4), (31, 19.2, 1.4, 3.4), (36, 18.8, 1.5, 4), (41, 18.6, 1.9, 6.4))]
        return
    if h == 'cap': a.S(m, 17, 20, 19, 9, 30, 5, 42, 8, 46, 18, 50, 20, 40, 19.6, 30, 17.6, vol=3); a.l(t, 2, 2.2, 18, 18, 30, 15, 44, 17.6)
    elif h == 'shlyk':                                        # папаха набекрень: косматый мех, красный верх свисает набок и кончается золотой кистью
        a.S(m, 19, 11, 24, 2, 35, -1, 45, 3, 51, 11 + s * .4, 54, 20 + s, 49, 22 + s, 46, 14, 34, 9, vol=3); a.l(m, 1, 1.2, 30, 2, 40, 5, 47, 13); a.L('gold', 2, 51.4, 21 + s, 52, 25 + s * 1.3, vol=1); a.S('gold', 49.8, 25 + s * 1.3, 54.2, 25 + s * 1.3, 55, 31 + s * 1.5, 49.4, 31 + s * 1.5, vol=1)
        a.S(t, 14.6, 21, 14, 13, 20, 7.6, 31, 5.6, 42, 8, 48, 14, 47.4, 21.6, 40, 18.6, 31, 17, 22, 19, vol=4); [a.l(t, (4, 1)[i % 2], 1.3, 16.6 + i * 3.4, 10.6 + abs(i - 4) * .8, 15.6 + i * 3.7, 15.4 + abs(i - 4) * .6) for i in range(9)]; a.gem('gold', 24, 12.6, 1.9)
    elif h == 'kalpak':                                       # степной войлочный колпак: высокий, с отворотом и вышивкой
        a.S(m, 18.6, 15, 24, 4, 30, -4, 33, -5, 37, 1, 43, 9, 45, 16, 31, 13, vol=4); a.l(t, 3, 1.4, 31.6, -3, 31, 5, 31, 12); a.E('gold', 32, -5.6, 2, 2, vol=1); a.S(t, 14.6, 20.6, 17, 13.4, 31, 10.6, 45, 13.4, 48, 20.6, 40, 18.4, 31, 17, 22, 18.4, vol=3); a.l('gold', 3, 1.3, 18, 17, 31, 14, 44.6, 17)
    elif h == 'straw': a.S(m, 7, 19, 20, 14, 31, 13, 43, 14, 55, 18, 44, 21, 31, 19, 18, 22, vol=2); a.S(m, 20, 16, 23, 6, 31, 4, 39, 6, 42, 15, 31, 14, vol=3); a.l(t, 2, 2.6, 21, 14.8, 31, 12.6, 41, 14)
    elif h == 'hood': a.S(m, 14, 36, 14, 18, 21, 7, 32, 3, 43, 9, 48, 20, 46, 33, 43, 28, 41, 19, 32, 15, 22, 19, 20, 29, 22, 37, vol=4); t and a.l(t, 3, 1.4, 21, 28, 23, 19.6, 32, 16, 41, 20, 43, 28)
    elif h == 'cowl':                                         # небольшой капюшон по голове: лицо открыто, плечи и грудь не закрыты
        a.S(m, 16.4, 31, 15.8, 18, 21, 9, 29, 4.6, 36, 4.4, 43, 9.6, 46.6, 18, 46, 30, 43, 27, 41.6, 19.4, 32, 16, 22, 19.4, 20, 29, vol=4); a.l(m, 1, 1.3, 34, 6.4, 40, 10, 43.6, 17)
        if t: a.l(t, 3, 1.6, 21, 27, 22.6, 20, 32, 16.6, 41, 20, 42.6, 26)
    elif h == 'coif':                                         # Целитель: белый платок по голове, зелёная лента с крестиком, сзади короткий узелок
        a.S(m, 17.4, 24, 13, 25 + s * .5, 11.6, 29 + s, 15, 29.4 + s, 19.6, 27, vol=2); a.S(m, 17, 23, 17, 14, 22, 7.6, 30, 5, 38, 6.6, 43.6, 12, 45.6, 20, 44, 24, 42, 18.6, 32, 15.4, 22, 18.4, 20, 24, vol=4)
        a.L(t, 2.8, 18.4, 18.6, 31.6, 14.6, 44.6, 18.2, vol=1); a.E('gold', 31.8, 13.8, 3, 3, vol=1); a.L('white', 1.2, 31.8, 12.4, 31.8, 15.4, vol=0, ink=False); a.L('white', 1.2, 30.4, 13.8, 33.2, 13.8, vol=0, ink=False)
    elif h == 'kettle': a.S(m, 10, 19, 20, 14, 31, 13, 43, 14, 52, 18, 44, 21, 31, 19, 18, 22, vol=2); a.S(m, 19, 16, 22, 6, 31, 3, 40, 6, 43, 15, 31, 14, vol=3); a.L(t, 2.2, 31, 4, 31, 14, vol=0)
    elif h == 'helm': a.S(m, 16, 26, 16, 12, 24, 4, 38, 4, 46, 12, 46, 26, 43, 26, 42, 18, 31, 15.6, 21, 18, 20, 27, vol=4); a.L(t, 2.6, 17, 19, 31, 15, 45, 18.6, vol=1); a.P(t, 32, 15, 35, 15, 34, 26, vol=1)
    elif h == 'spikehelm': a.S(m, 16, 28, 17, 13, 25, 6, 31, 0, 37, 6, 45, 13, 46, 27, 42, 24, 41, 18, 31, 15.6, 21, 18, 20, 28, vol=4); a.L(t, 2.6, 17, 19, 31, 15, 45, 18.6, vol=1); a.P(t, 29.6, 2, 31, -7, 32.4, 2, vol=1)
    elif h in ('horned', 'bighorn'):
        b = h == 'bighorn'
        for k in (-1, 1): a.S('bone', 31 + k * 13, 12, 31 + k * 20, 11, 31 + k * (25 if b else 22), 2 - 4 * b, 31 + k * (22 if b else 20), 1 - 7 * b, 31 + k * 27 * (1 if b else .95), 4 - 3 * b, 31 + k * 25, 15, 31 + k * 14, 18, vol=3)
        a.S(m, 16, 22, 17, 11, 25, 4, 37, 4, 45, 11, 46, 21, 31, 15.6, vol=4); a.L(t, 3, 17, 20, 31, 15, 45, 19, vol=1); a.P(t, 32, 15, 35, 15, 34, 25, vol=1)
    elif h == 'winged':
        for k in (-1, 1): a.S('white', 31 + k * 13, 18, 31 + k * 22, 10, 31 + k * 26, -2, 31 + k * 18, 4, 31 + k * 12, 8, vol=3)
        a.S(m, 16, 26, 16, 12, 24, 4, 38, 4, 46, 12, 46, 26, 42, 18, 31, 15.6, 20, 19, vol=4); a.L(t, 2.6, 17, 19, 31, 15, 45, 18.6, vol=1)
    elif h == 'great': a.S(m, 19, 34, 18.6, 15, 25, 8, 37, 8, 44, 15, 44, 33, 38, 36, 25, 36, vol=4); a.R(K, 22, 22, 20, 3.2, vol=0, ink=False); a.L(t, 2.2, 32, 10, 32, 34, vol=1); a.L(t, 2.2, 20, 21, 43, 21, vol=0); [a.tone(K, 0, x, y) for x in (25, 28, 36, 39) for y in (29, 32)]
    elif h == 'crest':                                        # Защитник веры: гребень, золотая бровь, прорезь буквой Т, в ней горят глаза
        a.S(u.main, 18, 25, 9, 27 + s, 7, 13 + s, 13, 1, 26, -6, 38, -4, 43, 3, 34, 3, 24, 7, 19, 14, vol=4); [a.l(u.main, 1, 1.3, *q) for q in ((11, 20 + s, 17, 8), (17, 4, 24, 3), (27, -3, 30, 2))]
        a.S('steel', 18.6, 34, 18, 15, 24, 7, 38, 7, 44.4, 15, 44.4, 33, 40, 38, 34, 35, 30, 35, 24, 38, vol=4)
        a.S(K, 21.6, 21, 31, 22.6, 42.4, 21, 42, 26, 34.6, 27.4, 34, 35, 30, 35, 29.4, 27.4, 22, 26, vol=0, ink=False); [a.E('glow', x, 24.2, 1.8, 1.1, vol=0, ink=False) for x in (26.4, 37.6)]
        a.S(m, 18, 21, 24, 17, 31.8, 19.6, 40, 17, 45, 21, 40, 21, 31.8, 23.4, 23, 21, vol=1); a.L(m, 2.6, 31.8, 5, 31.8, 19, vol=1); a.gem('ruby', 31.8, 14, 2.2); a.L(m, 1.8, 19.6, 33, 24, 37, vol=0); a.L(m, 1.8, 43.6, 32, 40, 37, vol=0)
    elif h == 'crownhelm': a.S(u.main if u.main != 'white' else 'blue', 20, 13, 21.6, 5, 27, .6, 35, .4, 41, 5, 43, 13, 31, 14, vol=3); crown(a, 31.6, 12.4, 1.12)      # корона прямо на волосах, внутри бархат
    elif h == 'nasal':                                        # Щитник: острый шлем с наносником, под ним кольчужный капюшон
        [a.S('grey', 31 + k * 15.6, 19, 31 + k * 16.4, 28, 31 + k * 15, 37, 31 + k * 9, 40, 31 + k * 10.6, 30, 31 + k * 10.8, 18, vol=2) for k in (-1, 1)]; [a.tone('silver', 3, x, y) for y in range(21, 38, 3) for x in (17 + y % 2, 43 + y % 2)]
        a.S(m, 16.6, 20, 18, 12, 24, 5, 31, -1, 38, 5, 44, 12, 45.4, 20, 31, 16, vol=4); a.L(t, 2.8, 17, 19.4, 31, 15.4, 45, 19, vol=1); a.P(t, 32, 15, 35.4, 15, 34.4, 27, 32.6, 27, vol=1); a.l(m, 1, 1.2, 31, 1, 31, 14)
    elif h == 'order':                                        # Рыцарь ордена: небольшой топхельм, красно-белый жгут, цельный крест на темени; из-под шлема выходит кольчужный капюшон
        a.S('grey', 21, 30, 42.4, 30, 44.6, 36, 40, 40.6, 31.6, 42.4, 23.4, 40.6, 18.6, 36, vol=3); [a.tone('silver', 3, x, y) for y in (36, 38, 40) for x in range(23 + (y // 2) % 2 + (y - 36) // 2, 41 - (y - 36) // 2, 3)]
        cross(a, t, 2.2, 31.6, 1.2, 10, 3.2, 4.2)
        a.S(m, 21.2, 27, 20.8, 17, 24.6, 11.6, 31.6, 9.4, 38.8, 11.6, 42.6, 17, 42.2, 27, 39.6, 33.6, 31.6, 37, 23.8, 33.6, vol=4)
        a.P(t, 22, 21.4, 41.6, 21.4, 41.6, 23.4, 22, 23.4, vol=1); a.P(t, 30.4, 19, 33.2, 19, 33.2, 35, 31.8, 36.2, 30.4, 35, vol=1); [a.R(K, x, 23.6, 6.4, 3, vol=0, ink=False) for x in (23, 34.2)]
        [a.tone(K, 0, x, y) for x in (25, 28, 35, 38) for y in (29, 32)]
        for i in range(7): x = 19.8 + i * 3.1; y = -(3 - abs(i - 3)) * .5; a.S('red' if i % 2 else 'white', x, 18.6 + y, x + 2.6, 14.8 + y, x + 5, 15.8 + y, x + 2.4, 20 + y, vol=1)
    elif h == 'order2':                                       # Паладин: тот же топхельм с золотой личиной, жгут толще, с самоцветом, из-под него намёт
        mantle(a, s)
        a.S('grey', 20.6, 30, 42.8, 30, 45, 36.4, 40.4, 41, 31.6, 43, 23, 41, 18.2, 36.4, vol=3); [a.tone('silver', 3, x, y) for y in (36, 38, 40) for x in range(22 + (y // 2) % 2 + (y - 36) // 2, 42 - (y - 36) // 2, 3)]; a.l('gold', 3, 1.4, 19.4, 37, 23.6, 41, 31.6, 42.6, 39.8, 41, 44, 37)
        cross(a, 'gold', 2.6, 31.6, -4.4, 9, 4.2, -.6); a.gem('ruby', 31.6, -.6, 1.6)
        a.S(m, 20.6, 27, 20.2, 16.4, 24.2, 10.4, 31.6, 7.8, 39.2, 10.4, 43.2, 16.4, 42.8, 27, 40, 34, 31.6, 37.6, 23.4, 34, vol=4)
        a.P(t, 21.4, 20.6, 42.2, 20.6, 42.2, 23.2, 21.4, 23.2, vol=1); a.P(t, 29.8, 18, 33.6, 18, 33.6, 35.4, 31.7, 37, 29.8, 35.4, vol=1); [a.R(K, x, 23.4, 6.4, 3, vol=0, ink=False) for x in (22.8, 34.4)]
        a.L(t, 1.8, 22.2, 29.6, 24.4, 33.8, 30, 36.6, vol=0); a.L(t, 1.8, 41.4, 29.6, 39.2, 33.8, 33.4, 36.6, vol=0); [a.tone(K, 0, x, y) for x in (25, 27, 36, 38) for y in (29, 31)]
        torse(a, 18.6, 45, 17.2, 8, 5.6); a.gem('aqua', 31.8, 13.6, 2.4)
    elif h == 'order3':                                       # Святой воитель: строгий серый топхельм, белый крест личины, самый толстый жгут, простой крест на темени
        mantle(a, s)
        a.S('grey', 20.2, 30, 43.2, 30, 45.4, 36.6, 40.8, 41.4, 31.6, 43.4, 22.6, 41.4, 17.8, 36.6, vol=3); [a.tone('silver', 3, x, y) for y in (36, 38, 40) for x in range(22 + (y // 2) % 2 + (y - 36) // 2, 42 - (y - 36) // 2, 3)]
        redscarf(a, s); cross(a, 'gold', 3, 31.6, -4.6, 9, 4.8, 0); a.gem('ruby', 31.6, 0, 2.2)
        a.S(m, 20.4, 27, 20, 16.2, 24.1, 10.2, 31.6, 7.6, 39.3, 10.2, 43.4, 16.2, 43, 27, 40.2, 34.2, 31.6, 38, 23.2, 34.2, vol=4)
        a.P(t, 21.2, 20.6, 42.4, 20.6, 42.4, 23.2, 21.2, 23.2, vol=1); a.P(t, 29.8, 18, 33.6, 18, 33.6, 35.6, 31.7, 37.4, 29.8, 35.6, vol=1); [a.R(K, x, 23.4, 6.4, 3.2, vol=0, ink=False) for x in (22.8, 34.4)]
        [a.tone(K, 0, x, y) for x in (24, 26, 28, 36, 38, 40) for y in (29, 31)]
        torse(a, 17.6, 46, 17, 8, 6.4)
    elif h == 'keep':                                         # Бастион: плоский шлем-башня с зубцами
        a.S('grey', 21, 31, 42.4, 31, 44.4, 37, 39.6, 41, 31.6, 42.4, 23.6, 41, 18.8, 37, vol=3); [a.tone('silver', 3, x, y) for y in (38, 40) for x in range(23 + (y - 38) // 2, 42 - (y - 38) // 2, 3)]
        [a.R(m, x, 9.4, 4.8, 5.4, vol=1) for x in (20.6, 29.2, 37.8)]; a.P(m, 20.2, 13.6, 43, 13.6, 43.6, 31, 38.6, 37, 31.8, 38.6, 25, 37, 19.6, 31, vol=4); a.L(t, 2.4, 20.2, 15, 43, 15, vol=1); a.R(K, 22.4, 21.4, 18.6, 4, vol=0, ink=False); [a.E('glow', x, 23.4, 1.6, 1.1, vol=0, ink=False) for x in (27, 36.4)]
        a.L(t, 1.8, 21, 20, 42.4, 20, vol=0); a.L(t, 2.4, 31.8, 26, 31.8, 37, vol=1); [a.tone(K, 0, x, y) for x in (25, 28, 36, 39) for y in (29, 33)]; [a.E('silver', x, 17.8, .9, .9, vol=0, ink=False, lift=1) for x in (23.4, 31.8, 40.2)]
    elif h == 'shishak':                                      # Богатырь: высокий шлем, бармица, алый флажок
        [a.S('grey', 31 + k * 13.4, 17, 31 + k * 15.6, 17, 31 + k * 16.4, 26, 31 + k * 18.6, 33, 31 + k * 21, 38.4, 31 + k * 14, 41, 31 + k * 8.6, 41.6, 31 + k * 11.4, 36, 31 + k * 13, 28, vol=2) for k in (-1, 1)]; [a.tone('silver', 3, 31 + k * x, y) for k in (-1, 1) for x, y in ((15, 21), (14.6, 25), (15.6, 28), (14.6, 31), (17, 32), (13.6, 35), (16.4, 35), (18.6, 37), (12, 38.6), (15, 38.6))]; [a.l('gold', 3, 1.4, 31 + k * 20.6, 38.8, 31 + k * 14, 41.4, 31 + k * 8.8, 42) for k in (-1, 1)]
        a.P('red', 31, -13, 21, -11 + s, 25, -8.6 + s, 20, -6 + s, 31, -6.6, vol=1); a.L('gold', 1.8, 31.4, -13, 31.4, 0, vol=1); a.S(m, 16.4, 20, 17, 12, 24, 5, 29.4, -1, 31.4, -6, 33.4, -1, 39, 5, 45, 12, 46, 20, 31, 15.6, vol=4); [a.l(m, 1, 1.2, 31.4, -2, x, 14) for x in (24, 38)]; a.L(t, 3.2, 17, 19, 31, 14.6, 45.6, 18.6, vol=1); a.gem('ruby', 31.4, 13.6, 2.4)
    elif h == 'plume': a.S(m, 16, 26, 16, 12, 24, 5, 38, 5, 46, 12, 46, 26, 42, 18, 31, 15.6, 20, 19, vol=4); a.L('gold', 2.6, 17, 19, 31, 15, 45, 18.6, vol=1); a.S(t, 28, 6, 32, -4, 22, -7 + s, 10, -1 + s, 7, 12 + s, 14, 6, 22, 4, vol=3)
    elif h == 'monk': a.S(u.hair, 16, 29, 16, 15, 23, 7, 39, 7, 46, 15, 46, 28, 42, 26, 42, 20, 31, 17.6, 20, 20, 20, 28, vol=3); a.E(u.skin, 31, 8.6, 9.4, 4.6, vol=3); a.l('white', 4, 1.2, 27, 7, 31, 6)
    elif h == 'bishop': a.S(m, 17, 18, 19, 5, 31, -8, 43, 5, 45, 18, 31, 14, vol=3); a.L(t, 2.6, 17, 17, 31, 13, 45, 17, vol=1); cross(a, t, 2.4, 31, -3, 11, 4, 4, vol=0)
    elif h == 'skuf': a.S(m, 18, 17, 20, 5, 31, 2, 42, 5, 44, 16, 31, 13, vol=3); a.gem(t, 31, 9, 2)
    elif h == 'veil': a.S(m, 13, 42, 14, 18, 21, 8, 32, 4, 43, 9, 48, 20, 48, 40, 43, 30, 41, 19, 32, 15, 22, 19, 20, 31, vol=4); a.L(t, 2.4, 20, 18, 32, 14, 42, 18, vol=0)
    elif h == 'exec':                                         # мешок палача сидит по голове: в прорези свои глаза, внизу шов и оплечье
        a.S(m, 13, 42, 17, 34, 31, 32, 45, 34, 49.6, 42, 41, 44.6, 31, 47, 21, 44.6, vol=3); a.S(m, 17.4, 27, 24, 29, 31, 29.6, 38, 29, 45, 27, 44, 35, 38, 40.6, 31, 42, 24, 40.6, 18.4, 35, vol=3)
        a.S(m, 17, 23.4, 17, 14, 21.6, 6.6, 28, 2.6, 35, 2.4, 42, 7, 45.8, 14.6, 45.6, 23.4, 39, 20.4, 31, 19.8, 23.6, 20.6, vol=4); a.P(m, 16.8, 20, 21, 20, 21.4, 30, 17.4, 30, vol=1); a.P(m, 42.2, 20, 45.8, 20, 45.4, 30, 42, 30, vol=1)
        a.l(m, 0, 1, 31, 4, 31.8, 18); a.l(m, 0, 1, 31.8, 31, 31.8, 40); [a.l(m, 4, 1, 30.2, y, 33.4, y - .6) for y in (32.6, 35.4, 38.2)]
        if t: a.l(t, 3, 2, 18, 19.6, 24, 17.2, 31.6, 16.4, 39, 17.2, 45, 19.6); a.gem('ruby', 31.6, 15.6, 2.2); a.l(t, 3, 1.6, 15, 41.6, 22, 43.6, 31, 45.6, 40, 43.6, 48, 41.6)
    elif h == 'fur': a.S(m, 14, 22, 16, 8, 31, 2, 45, 8, 48, 22, 40, 17, 31, 15.6, 22, 18, vol=4); a.S(t, 20, 10, 24, 3, 31, 0, 38, 3, 42, 9, 31, 7, vol=3)
    elif h == 'turban': a.S(m, 15, 19, 16, 9, 26, 3, 38, 3, 47, 10, 47, 19, 31, 14, vol=4); [a.l(m, 1, 1.2, *q) for q in ((17, 13, 34, 5), (20, 17, 42, 6))]; a.gem(t, 31, 11, 2.4); feather(a, 33, 8, 20, 'white', .8, s)
    elif h == 'bandana': a.S(m, 17, 19, 19, 10, 31, 6, 42, 9, 45, 18, 31, 14.6, vol=2); a.S(m, 18, 17, 9, 19 + s, 7, 25 + s, 13, 22, 11, 28 + s, 18, 21, vol=2)
    elif h == 'goggles': a.S(m, 17, 19, 19, 9, 31, 5, 42, 9, 45, 18, 31, 14.6, vol=2); [a.E('dgold', x, 16, 4.4, 4.2, vol=1) for x in (27, 37)]; [a.E(t, x, 16, 2.6, 2.4, vol=0) for x in (27, 37)]
    elif h == 'feather': a.S(m, 14, 20, 21, 13, 31, 10, 43, 12, 50, 18, 44, 20, 31, 17, 20, 21, vol=3); feather(a, 40, 13, 30, t, 1.1, s)
    elif h == 'hawk': a.S(m, 15, 22, 17, 9, 28, 3, 40, 5, 50, 14, 55, 22, 48, 20, 44, 19, 31, 15.6, vol=4); a.P('gold', 48, 13, 57, 20, 50, 21, vol=1); a.E('ruby', 43, 11, 2, 2, vol=0); [feather(a, 22 + i * 3, 9 - i, -50 + i * 14, t, .8, s) for i in range(3)]
    elif h == 'wolf':                                         # волчья шкура: морда надо лбом, клыки над глазами, мех по плечам
        a.S(m, 11, 42, 12, 20, 18, 9, 31, 5, 44, 9, 50, 20, 51, 42, 46, 37, 44, 41, 42, 30, 41, 19, 31, 16, 21, 19, 20, 31, 18, 41, 15.6, 37, vol=4); [a.l(m, 1, 1.2, x, y, x + .6, y + 5) for x, y in ((14, 24), (15, 31), (47, 24), (47, 31))]
        for k in (-1, 1): a.P(m, 31 + k * 14.6, 10, 31 + k * 13.6, -5, 31 + k * 5, 4, vol=2); a.P('coal', 31 + k * 12, 6, 31 + k * 12, -.6, 31 + k * 8, 4, vol=0, ink=False)
        a.S(m, 14.6, 19, 17, 8, 25, 2, 37, 2, 45, 8, 47.6, 19, 40, 17, 31, 15, 22, 17, vol=4); a.S(t, 24, 11.4, 28, 7.6, 34, 7.6, 38, 11.4, 40, 17.4, 31, 20, 22, 17.4, vol=3); a.S('coal', 27.8, 8.6, 34.2, 8.6, 33, 12, 31, 13.4, 29, 12, vol=1); a.l(t, 0, 1, 31, 13, 31, 18)
        for k in (-1, 1): a.P(K, 31 + k * 5.6, 8.4, 31 + k * 12, 5.6, 31 + k * 11, 10.4, 31 + k * 7, 10.8, vol=0, ink=False); a.E('amber', 31 + k * 9, 8.6, 1.7, 1.3, vol=0, ink=False, lift=1)
        [a.P('white', x - 1.8, 17.6, x + 1.8, 17.6, x, 23, vol=0) for x in (23.6, 38.4)]; [a.P('white', x - 1.3, 18.8, x + 1.3, 18.8, x, 21.4, vol=0) for x in (28, 34)]
    elif h == 'crown': crown(a, 31, 11, 1.1)
    elif h == 'headband': a.L(m, 3, 18, 17, 31, 13.6, 44, 17, vol=1); a.S(m, 18, 16, 10, 20 + s, 9, 27 + s, 17, 20, vol=1)


def horse(a, p, m, mane, cloth):
    """конь под всадником: круп слева, голова справа"""
    y = 40 + p.bob * .4; w = p.pose == 'walk'
    for i, x in enumerate((13, 21, 40, 47)):
        q = math.sin(p.t * math.tau + (0, 3.4, 2.2, 5.4)[i]) * (6 if w else 0) + p.stride * (0 if w else 3); up = max(0, math.cos(p.t * math.tau + (0, 3.4, 2.2, 5.4)[i])) * (3 if w else 0)
        a.L(m, 4.6, x, y + 6, x + q * .4, 52, x + q, 58 - up, vol=1); a.S(mane, x + q - 3, 57 - up, x + q + 3, 57 - up, x + q + 4, 61 - up, x + q - 3, 61 - up, vol=1)
    s = p.sway; a.S(mane, 9, y - 4, 1, y + 2 + s, 0, y + 14 + s, 5, y + 12 + s, 9, y + 3, vol=3)
    a.S(m, 7, y - 2, 12, y - 8, 28, y - 6, 46, y - 9, 51, y, 47, y + 9, 30, y + 10, 12, y + 9, vol=4)
    a.S(m, 42, y - 4, 47, y - 17, 55, y - 23, 65, y - 15, 66, y - 10, 60, y - 10, 55, y - 9, 51, y + 3, vol=4); a.P(m, 53, y - 21, 54, y - 28, 58, y - 21, vol=1); a.S(mane, 42, y - 6, 45, y - 19, 53, y - 25, 51, y - 15, 47, y - 4, vol=2); a.E(K, 58, y - 16, 1.4, 1.6, vol=0, ink=False); a.l('leath', 2, 1.6, 57, y - 20, 60, y - 10); a.l('leath', 2, 1.4, 59, y - 13, 38, y - 9)
    a.S(cloth, 20, y - 8, 40, y - 8, 42, y + 5, 31, y + 8, 18, y + 5, vol=3); a.l('gold', 3, 1.6, 19, y + 3, 31, y + 6, 41, y + 3)


class Folk(Fighter):
    dies = 'fall'; fat = 10; aw = 7.4; sleeve = 'linen'; cuff = 'leath'; glove = 'skin'; smear = 'linen'
    main = 'brown'; trim = 'leath'; body_ = 'tunic'; skin = 'skin'; hair = 'hair'; brd = None; hat = None; hm = 'brown'; ht = 'leath'; pad = None; cloak = None; collar = None; boot = 'leath'; leg = 'brown'; arm_ = None; off_ = None; om = 'red'; ot = 'gold'; evil = False; steed = None; pet = None; bird = 'hawk'; circle = False; mid = (-9, 11); perch = (6, 34); rest_ = (10, 45); hold = False; scar = False; fangs = None; leash = False; gaunt = None; skill = ''; look = ''; apron = None; sash = None; stole = None; quiver = False; ammo = 'stone'
    wp = staticmethod(lambda a: None); arms = None; own = None; act = None; round = None; act_hit = None; hit = engine.HIT; top = (43, 6); topoff = None; tether = None; song = None; low = False; miracle = None; book = None
    def aura(self, a, p):
        if getattr(p, 'choir', 0):                               # за спиной проступают призрачные певцы и поют вместе с ним
            a.use('fxback'); o = lambda i: abs(math.sin((p.f + i) * 1.57)) * .8 + .2 if p.choir > .7 else .2; big = getattr(p, 'saints', 0)
            for i, (x, y, s) in enumerate((((10, 6, 1.02), (52, 6, 1.02), (31, -12, 1.1)) if not big else ((3, 4, 1.04), (59, 4, 1.04)))): ghosted(a, .68 * min(1, p.choir), lambda: singer(a, x, y + 6 * (1 - min(1, p.choir)), s, o(i)))
        if getattr(p, 'light', 0):                               # крылья света за спиной
            import angel
            a.use('fxback'); ghosted(a, .7 * min(1, p.light), lambda: [angel.wing(a, k, min(1, p.light), 34 + p.dy, 18 * p.light) for k in (-1, 1)])
    def legs(self, a, p):
        if getattr(p, 'foot', None): kicked(a, p, self); return
        if self.steed:
            # Включая разворот на скаку, удар копытами и выстрел с дыб.
            from steppe import horse_rig
            horse_rig(a, p, self)
        else: legs(a, p, self.leg, self.boot, wide=5.8, w=6.8)
    def back(self, a, p):
        if self.cloak: cape(a, p, self.cloak, 19, 59 if self.tier > 2 else 55, trim='gold' if self.tier > 3 else None)
        if self.quiver: a.L('leath', 7, 14, 26, 22, 46, vol=2); [a.l('white', 3, 1.6, 11 + i * 3, 22 - i, 13 + i * 3, 27 - i) for i in range(3)]
        if self.hat == 'hood': hoodback(a, p, self.hm) if False else None
    def body(self, a, p):
        b, m, t = self.body_, self.main, self.trim; w = (10 if b == 'robe' else 11) + self.tier * (.2 if b == 'robe' else .4)
        if b == 'robe': torso(a, m, w); skirt(a, p, m, w=11.8, hem=60, trim=t, waist=9.6); [a.l(m, 1, 1.2, x, 50, x + (x - 31) * .12, 57) for x in (25.4, 31, 36.6)]
        elif b == 'bare': torso(a, self.skin, w + 1); a.l(self.skin, 1, 1.4, 24, 41, 30, 42, 38, 41); a.l(self.skin, 1, 1.2, 31, 36, 31, 47); a.L('leath', 3, 22, 34, 39, 47, vol=1); skirt(a, p, m, w=13, hem=55, trim=t)
        elif b == 'mail': torso(a, 'grey', w); [a.tone('silver', 3, x, y) for y in range(36, 48, 3) for x in range(22 + y % 2, 41, 3)]; a.S(m, 24, 34, 38, 34, 38, 54, 31, 57, 24, 54, vol=3); a.gem(t, 31, 41, 2.6); skirt(a, p, 'grey', w=13, hem=54); a.S(m, 25, 46, 37, 46, 38, 56, 31, 58, 24, 56, vol=2)
        elif b == 'plate': a_ = self.arm_ or 'steel'; torso(a, a_, w + 1); a.l('white', 4, 1.2, 25, 37, 25, 43); a.L(t, 2.2, 31, 34, 31, 46, vol=1); a.l(a_, 1, 1.4, 22, 43, 40, 43); skirt(a, p, m, w=14, hem=56, trim=t)
        elif b == 'leather': torso(a, m, w); a.S('leath', 21, 34, 41, 34, 39, 48, 23, 48, vol=3); [a.tone('dgold', 3, x, y) for x in (25, 31, 37) for y in (38, 43)]; skirt(a, p, m, w=13, hem=54, trim=t)
        else: torso(a, m, w); skirt(a, p, m, w=13, hem=54, trim=t if self.tier else None); a.l(t, 2, 1.6, 31, 34, 31, 42)
        if self.apron: a.S(self.apron, 23, 38, 39, 38, 41, 55, 31, 57, 21, 55, vol=3); a.l(self.apron, 1, 1.4, 24, 47, 38, 47)
        if self.stole: [a.S(self.stole, 31 + k * 4, 33, 31 + k * 8, 34, 31 + k * 7, 55, 31 + k * 3, 55, vol=2) for k in (-1, 1)]; [a.gem('gold', 31 + k * 5, 51, 1.6) for k in (-1, 1)]
        if self.sash: a.L(self.sash, 4, 22, 34, 40, 47, vol=2)
        belt(a, 47, w, 'leath', 'gold' if self.tier > 2 else 'dgold')
        if self.pad: pads(a, self.pad, 'gold' if self.tier > 2 else None, 1 + self.tier * .05)
        if self.book and not getattr(p, 'open_', 0): a.l('leath', 1, 1.6, 24, 47, 23, 51); a.R(self.book, 18.4, 49, 9.6, 10.4, vol=2); a.R('paper', 26.6, 50, 1.8, 8.4, vol=0, ink=False); a.l('gold', 3, 1.4, 19, 51, 26, 51); a.l('gold', 3, 1.4, 19, 57.4, 26, 57.4); a.L('gold', 1.4, 22.8, 52.4, 22.8, 56, vol=0, ink=False); a.L('gold', 1.4, 21.2, 53.6, 24.4, 53.6, vol=0, ink=False)
        if self.fangs:                                           # ожерелье из клыков
            a.l('leath', 0, 1.6, 22.6, 35, 26, 39, 31, 40.6, 36.4, 39, 39.6, 35); [a.P(self.fangs, x - 1.6, y, x + 1.6, y - .2, x + .2, y + l, vol=0) for x, y, l in ((25.4, 38.6, 4), (29, 40.2, 4.6), (33, 40.2, 4.6), (36.8, 38.6, 4))]
        if self.leash:                                           # на поясе цепь-поводок и когти пойманных зверей
            z = [(19.6 + 1.5 * i, 49.4 + 5.2 * math.sin(math.pi * i / 8)) for i in range(9)]; a.l('grey', 0, 3, *[c for q in z for c in q]); [a.tone('silver', 4 - i % 2, x, y, x + 1, y) for i, (x, y) in enumerate(z) if i % 2 == 0 or i % 4 == 1]
            for x, y, l in ((22, 53.6, 5.4), (27.6, 54, 5.4)): a.S('bone', x - 1.8, y, x + 1.6, y, x + 1.4, y + 2.6, x - 1.4, y + l, x - .6, y + 2.6, vol=1); a.l('dgold', 3, 1.2, x - 1.4, y + .2, x + 1.2, y + .2)
        p.base = a.mat
        if getattr(p, 'rear', 0) and self.cloak: cape(a, p, self.cloak, 16, 57, trim='gold' if self.tier > 3 else None)
        if self.collar: furcollar(a, self.collar, 14, 34, 4.4)
    def head(self, a, p):
        if getattr(p, 'rear', 0):                                # боец стоит к нам спиной: затылок вместо лица
            m = self.hm if self.hat else self.hair; self.hat and hat(a, p, self); a.S(self.hair or m, 19, 30, 18, 20, 44, 20, 43, 30, 38, 35, 31, 36, 24, 35, vol=3); a.S(m, 16, 25, 16.6, 12, 24, 5, 38, 5, 45.6, 12, 46, 25, 40, 28, 31, 29, 22, 28, vol=4)
            if self.hat: a.L(self.ht or 'iron', 2.6, 17, 23, 31, 26.4, 45, 23, vol=1); a.l(m, 1, 1.4, 31, 7, 31, 24)
            return
        if self.hat not in ('great', 'crest', 'keep', 'order', 'order2', 'order3'):
            if self.hair and self.hat not in ('hood', 'cowl', 'veil', 'monk', 'exec'): a.S(self.hair, 17, 31, 17, 15, 24, 8, 38, 8, 44, 15, 44, 29, vol=2)
            if self.hat in ('hood', 'veil'): a.S(self.hm, 15, 36, 15, 18, 22, 8, 42, 9, 47, 20, 45, 35, vol=1)
            face(a, p, self.skin, self.hair or 'brown', evil=self.evil)
            if self.hat == 'crownhelm': a.S(self.hair, 18, 22, 19, 12, 31, 9, 43, 12, 45, 21, 41, 17.6, 31, 16, 22, 17.6, vol=2)
            if self.hair and not self.hat: a.S(self.hair, 17, 24, 18, 12, 28, 6, 40, 8, 45, 17, 43, 21, 36, 15, 27, 16, 21, 19, vol=3)
            if self.brd is not None: beard(a, self.hair or 'white', self.brd); lip(a, p, self.skin)
        if self.scar: a.l(self.skin, 0, 1, 24.6, 17.6, 26.4, 21); a.l(self.skin, 0, 1, 25.4, 27, 24.2, 30.4)
        if getattr(p, 'sing', 0) and not getattr(p, 'rear', 0):  # поёт: рот круглится и закрывается в такт
            z = min(1.3, p.sing); y = 30 + .5 * z + (1.2 if self.brd is not None else 0); a.E(K, 33.4, y, 1.7 + 1.1 * z, .9 + 3 * z, vol=0, ink=False)
            if z > .3: a.E('ruby', 33.4, y + .6 * z, 1 + 1 * z, .4 + 1.9 * z, vol=0, ink=False, lift=-1); z > .7 and (a.l('white', 4, 1.2, 32, y - 1.9 * z, 34.8, y - 1.9 * z), a.l('ruby', 3, 1.2, 32.4, y + 1.8 * z, 34.4, y + 1.8 * z))
        if self.hat: hat(a, p, self)
        if self.pet: pet(a, self, p)
    def weapon(self, a, p):
        if self.arms: type(self).arms(a, p, self); return
        if self.kind == 'throw' and self.ammo in ('boom', 'axe') and p.pose == 'attack' and p.f in (4, 5, 6): return
        if getattr(p, 'long_note', 0): sheetmusic(a, p.long_note, -p.wa); return
        if getattr(p, 'long_', 1) < 1:
            with a.at(0, 0, 0, 1, p.long_): type(self).wp(a)
            return
        if self.wp is banner_: banner(a, self.om, self.ot, 32 + self.tier, .8 + self.tier * .06, p.sway); return
        type(self).wp(a)
        if getattr(p, 'hay', 0): import hay; hay.bundle(a, p.hay)      # охапка сена на вилах
    def fx(self, a, p):
        if getattr(p, 'song_', 0): voice(a, 33, 32, 90, p.song_, 'ice' if self.song == 'choir' else 'glow', True)
        if self.round == 'sweep' and 2 <= p.f <= 8:               # след топора серпом по пройденным клеткам
            R = self.wlen + 12; cx, cy = 31 + p.dx, 38 + p.dy; at = lambda q, R: (cx + math.cos(math.radians(p.turn_ + p.sgn_ * q)) * R, cy - math.sin(math.radians(p.turn_ + p.sgn_ * q)) * R)
            a.use('fxback' if getattr(p, 'rear', 0) else 'fx'); n = 100 if p.f > 2 else 45
            for m, w0, l in (('silver', 11, 2), ('white', 6, 4)): a.P(m, *[v for q in range(6, n, 8) for v in at(q, R + 4)], *[v for q in range(n, 5, -8) for v in at(q, R + 4 - w0 * (1 - (q - 6) / n))], vol=0, ink=False)
            a.use('fx')
        if self.round == 'quake' and p.f in (2, 6, 7):            # искры и пыль из-под молота
            x, y, n = 31 + 42, 59, 5 if p.f == 2 else 9
            for q in range(n): u, v = d(-80 + 160 * q / (n - 1)); r = (9, 0, 0, 0, 12, 20)[p.f - 2]; a.l('white' if q % 2 else 'glow', 4, 2, x + u * r * .5, y + v * r * .5, x + u * (r + 6), y + v * (r + 6))
    def beatfx(self, a, p):
        th = bows_.DIRS[{100: 'side', 22: 'up', 157: 'down', -24: 'upl', 205: 'downl'}[p.th]]
        if self.song in ('choir', 'regent'):
            if getattr(p, 'song_', 0): voice(a, 36 + p.dx, 30 + p.bob * .3, th, p.song_, 'ice' if self.song == 'choir' else 'glow', getattr(p, 'round_', 0))
        elif self.song and 4 <= p.f <= 6: waves(a, p.hand[0] + 8, p.hand[1] - 18, th, p.f - 4, 'glow', 3)
        elif self.miracle == 'brand':
            z = getattr(p, 'fire', 0); big = self.tier > 3
            if z > .1:
                u, v = d(p.wa); L = 34.4 if big else 32.4; x, y = p.hand[0] + u * L, p.hand[1] + v * L
                a.use('fxback'); blaze(a, x, y + 2, (5.4 + 1.8 * big) * min(1.2, .5 + .6 * z), (17 + 4 * big) * min(1.2, z + .1), p.f); a.use('fx')
                for i in range(3 + big): q = (p.f * .29 + i / (3 + big)) % 1; a.l('flame', 3 if q < .5 else 2, 1.6 - q * .6, x + (i * 5 % 9 - 4) * (1 + q), y - 6 - (10 if big else 13) * q * min(1.2, z), x + (i * 5 % 9 - 4) * (1 + q), y - 7 - (10 if big else 13) * q * min(1.2, z))      # искры
                if p.f in (4, 5, 6):                                  # знак раскалён добела
                    if big: a.E('glow', x, y, 4.4, 4.4, vol=1, ink=False)
                    else: a.l('glow', 3, 2.4, x - u * 5, y - v * 5, x + u * 5, y + v * 5); a.l('glow', 3, 2.4, x + v * 5, y - u * 5, x - v * 5, y + u * 5)
                    a.gem('ruby', x, y, 1.6)
                if p.f in (5, 6):                                     # приговор: лучи от знака, жар уходит к врагу
                    c = p.f - 5
                    for q in range(0, 360, 45): i, j = d(q + 22); e = 1.35 if q % 90 else 1; a.l('glow', 4 - c, 1.6 - .4 * c, x + i * (8 + 5 * c), y + j * (8 + 5 * c), x + i * (8 + 5 * c + 6 * e), y + j * (8 + 5 * c + 6 * e))
                    i, j = d(th)
                    if p.th == 205: x, y = p.off[0] - 2, p.off[1] - 2                # влево вниз жар идёт от книги, а не через лицо
                    for n in range(5 + 2 * big): e = 10 + n * (2.4 if big else 3.6) + (4 if big else 6) * c; o = (n * 7 % 11 - 5) * .8; a.l('flame', 4 - n % 3, 2.2 - .5 * c, x + i * e - j * o, y + j * e + i * o, x + i * (e + 3) - j * o, y + j * (e + 3) + i * o)
        elif self.own and not self.song and p.charge > .3:
            u, v = d(p.wa); x, y = p.hand[0] + u * self.wlen, p.hand[1] + v * self.wlen; r = 5 * p.charge; m = 'lime' if self.low else 'glow'
            for q in range(0, 360, 45): i, j = d(q + p.f * 14); a.l(m, 4 if q % 90 == 0 else 3, 1.4, x + i * r, y + j * r, x + i * (r + 3 + 2 * (p.f % 2)), y + j * (r + 3 + 2 * (p.f % 2)))
    def fly(self):
        """что игра рисует между бойцом и целью"""
        if self.tether: m = M[self.tether[0]]; h = lambda c: '%02x%02x%02x' % tuple(int(v) for v in c[:3]); return dict(t='rope', c=[h(m[1]), h(m[3])], loop=self.tether[1])
        if self.arms and self.own and self.hit == 6: return dict(t='sling', **(dict(pole=1) if self.topoff else {}))
        if self.own and self.ammo == 'boom': return dict(t='back', wait=6)
        if self.ammo == 'axe': return dict(t='spin')
        if self.miracle: return dict(t=self.miracle)
        if self.song or self.name in ('Звонарь', 'Набатчик'): return dict(t='song' if self.song in ('choir', 'regent') else 'bell')
        if self.kind == 'bow': return dict(t='bow')
        return dict(t='xbow') if self.own and self.ammo == 'bolt' else None
    def offhand(self, a, p):
        if getattr(p, 'open_', 0):
            with a.at(0, -1, -p.oa - p.lean * .5): openbook(a, self.book or self.om, p.open_, p.fire >= 1, p.f)
            self.palm(a); return
        if getattr(p, 'stake', 0):                               # серебряный кол Охотника на ведьм
            a.L('wood', 3.2, 0, 6, 0, -9, vol=1); a.L('silver', 4.4, 0, -8, 0, -10, vol=1); a.P('silver', -2.4, -10, 0, -20, 2.4, -10, vol=1); a.l('white', 4, 1, -.6, -11, 0, -18); self.palm(a); return
        if getattr(p, 'mallet', 0): a.L('wood', 3, 0, 6, 0, -15, vol=1); a.R('wood', -4.6, -22, 9.2, 9, vol=3); a.L('iron', 1.6, -4.8, -20, 4.8, -20, vol=0); a.L('iron', 1.6, -4.8, -15.4, 4.8, -15.4, vol=0); self.palm(a); return
        if self.ammo == 'shroom' and p.pose == 'attack' and p.f < 7:
            if getattr(p, 'shroom', 0):
                with a.at(0, -7, -10): shroom(a, .9)
            self.palm(a); return
        if self.off_ == 'axe':
            with a.at(0, 0, -14 if p.oa < 40 else 0, -1 if p.oa < 40 else 1, 1): type(self).wp(a)
            self.palm(a)
        elif self.off_: shield(a, self.off_, self.om, self.ot)
        elif self.gaunt:                                         # толстая перчатка дрессировщика: широкий раструб, швы, следы когтей
            with a.at(0, 0, math.degrees(math.atan2(p.off[0] - 21, 33 - p.off[1])) - p.oa): a.P(self.gaunt, -4, 2, 4, 2, 5.6, 8, -5.6, 8, vol=2); a.l('gold' if self.tier > 2 else 'dgold', 2, 1.4, -5, 7.2, 5, 7.2); a.S(self.gaunt, -4.6, -3, 0, -4.8, 4.6, -3, 4.8, 1.4, 3, 4, -3, 4, -4.8, 1.4, vol=2); [a.l(self.gaunt, 0, 1, x, -2.6, x + 1, 1) for x in (-1.8, 1)]
        else: self.palm(a)
    def arrow(self, a, y0, y1=None):
        if self.ammo == 'shaft': shaft(a, y0, y1, self.alen, 'wood', 'steel', 'white', self.trim if self.trim != 'gold' else 'red'); return
        with a.at(0, y0 + 6):
            if self.ammo == 'stone': a.E('grey', 0, 0, 3.4 + self.tier * .5, 3.2 + self.tier * .5, vol=3)
            elif self.ammo == 'fire': a.E('leath', 0, 0, 5, 5, vol=2); a.S('flame', -5, 2, 0, 16, 5, 2, vol=2)
            elif self.ammo == 'boom':
                with a.at(*self.mid): type(self).wp(a)
            elif self.ammo == 'axe':
                with a.at(0, 8): type(self).wp(a)
            elif self.ammo == 'ray': a.l('glow', 2, 5, 0, 12, 0, -10); a.l('glow', 3, 3, 0, 14, 0, -13); a.l('white', 4, 1.4, 0, 12, 0, -14); [a.star(x, y, 'glow', 2) for x, y in ((-5, 6), (5, 0), (-4, -7))]
            elif self.ammo == 'cross': a.l('glow', 2, 6, 0, -9, 0, 9); a.l('glow', 2, 6, -7, -3, 7, -3); cross(a, 'gold', 3.4, 0, -10, 10, 7, -3); a.gem('ruby', 0, -3, 1.6)
            elif self.ammo == 'shroom': shroom(a, 1)
            elif self.ammo == 'holy': a.E('glow', 0, 0, 5, 5, vol=1, ink=False); a.star(0, 0, 'glow', 5)
            elif self.ammo == 'shaft': pass
            else: a.L('wood', 2, 0, 14, 0, -6, vol=1); a.P('steel', -3, -5, 0, -13, 3, -5, vol=1); [a.P('white', k * 3, 15, 0, 10, 0, 14, vol=0) for k in (-1, 1)]
def flagpole(a, m, trim, L, big):
    """высокое знамя: в покое древко стоит почти у земли, а в ударе боец перехватывает его ближе к середине, чтобы достать остриём"""
    p = getattr(a, 'pose_', None); g = 0
    if p is not None and p.pose in ('attack', 'crit', 'skill'): g = 17 * min(1, 4.5 * p.t, 4.5 * (1 - p.t) + .15) * min(1, abs(p.wa) / 70) + max(0, -p.dy)      # стоймя воткнутое древко под землю не уходит
    s = 0 if p is None else p.sway
    with a.at(0, g):
        a.L('wood', 3, 0, 17, 0, -L, vol=1); a.P(trim, -2, 16, 2, 16, 0, 21, vol=1); y = -L + 2
        a.S(m, 1, y, 11 * big, y + 1.6 + s, 21 * big, y - 1 + s, 19 * big, y + 9 * big + s, 23 * big, y + 19 * big + s, 12 * big, y + 16 * big + s, 1, y + 19 * big, vol=3)
        a.l(trim, 3, 1.6, 2, y + 1, 11 * big, y + 3 + s, 20 * big, y + .6 + s); a.l(trim, 2, 1.4, 21 * big, y + 17.4 * big + s, 12 * big, y + 14.6 * big + s, 2, y + 17.4 * big); a.gem(trim, 10 * big, y + 9 * big + s * .6, 3)
        a.L(trim, 2.6, -4.6, -L, 4.6, -L, vol=1); a.P('steel', 0, -L - 13, 3.6, -L - 5, 1.6, -L, -1.6, -L, -3.6, -L - 5, vol=1); a.l('white', 4, 1, -1, -L - 9, -1.6, -L - 4)
def banner_(a): flagpole(a, 'red', 'gold', 49, .95)
def prince_(a): flagpole(a, 'red', 'gold', 53, 1.1)


def f(name, tier, parent, wp, **k): return dict(name=name, tier=tier, parent=parent, wp=wp, **k)
L = lambda fn, *a, **k: (lambda c: fn(c, *a, **k))
TH = dict(kind='throw', wa=10, alen=10, muzzle=2, offfree=True)
A_ = lambda fn, **k: staticmethod(lambda a, p, u: fn(a, p, u, **k))
def AR(n, *q, **k):
    """клинок, булава или секира из hero/arms.py: образец — меч Святого воителя"""
    c = []
    def w(a, p=None, u=None):
        if not c: import arms; c.append(getattr(arms, n)(*q, **k))
        c[0](a, p, u)
    return w
SLING = lambda **k: dict(kind='throw', arms=A_(slinger, **k), own=staticmethod(spun), hit=6, hand=(47, 39), wa=0, alen=6, muzzle=12, offfree=True)
POLE = lambda **k: dict(kind='throw', arms=A_(poleman, **k), own=staticmethod(spun), hit=6, hand=(50, 37), wa=-61, alen=6, muzzle=k.get('L', 44) * .8 + 6, offfree=True, top=(40, 5), topoff=(33, 10), cast=dict(hand=(46, 32), wa=-58, off=(10, 36), lean=-2, bob=-1), lie=88)
WHIP = lambda m='leath', **k: dict(kind='throw', arms=A_(lash, m=m), own=staticmethod(cracked), hit=5, wa=16, hand=(47, 40), alen=6, muzzle=6, tether=[m, 0], **k)
ROPE = lambda m='rope', s=1.: dict(kind='throw', arms=A_(noose, m=m, s=s), own=staticmethod(spun), hit=6, wa=0, hand=(47, 39), alen=6, muzzle=6, offfree=True, tether=[m, 1])
BOOM = dict(kind='throw', own=staticmethod(hurled), hit=4, wa=10, hand=(46, 41), alen=8, muzzle=8, offfree=True, ammo='boom')
HBOW = lambda **k: dict(kind='bow', sk='cast', own=staticmethod(horseshot), arms=A_(horsebow, **{**dict(L=19, D=9), **k}), hand=(54, 33), wa=66, off=(15, 42), reach=15, bd=7, pull=15, alen=24, muzzle=4, ammo='shaft')
MAG = dict(kind='magic', wa=8, wlen=36, smear='glow', alen=10, muzzle=2)
JUDGE = dict(kind='beat', own=staticmethod(judge), hit=5, wa=14, wlen=36, hand=(46, 43), smear='glow', miracle='brand')
BLEST = dict(kind='beat', own=staticmethod(blest), hit=5, wa=8, smear='glow')
HEAVY = dict(own=staticmethod(heavy), hand=(44, 38), wa=34, off=(38, 47.4))
STAND = dict(HEAVY, hand=(49, 39), wa=3, off=(14, 43))       # древко стоит на земле, вторая рука свободна
SHOULDER = dict(own=staticmethod(shouldered), hand=(50, 37), wa=-52, off=(14, 43), steel_=True)
CARRY = lambda fn, L, far=0: dict(SHOULDER, arms=staticmethod(lambda a, p, u: carried(a, p, u, fn, L, far)))
WHIRL = dict(HEAVY, act=staticmethod(whirl), act_hit=2, round='sweep')
SLAM = dict(HEAVY, act=staticmethod(slam), act_hit=6, round='quake')
TWIN = dict(own=staticmethod(twin), twice=7, pace=11,  off_='axe', off=(14, 42), wa=14)
SONG = dict(kind='beat', own=staticmethod(sung), hit=4)
CHOIR = dict(kind='beat', own=staticmethod(hymn), act=staticmethod(hymnall), hit=6)
TOLL = dict(act=staticmethod(toll), act_hit=6)
HERB = dict(kind='throw', own=staticmethod(pitch), hit=4, ammo='shroom', wa=8, alen=8, muzzle=4, offfree=True, start_=[14, -38])
BOLT = dict(kind='throw', own=staticmethod(levelled), hit=4, wa=20, alen=10, muzzle=10)
THR = dict(kind='thrust', wa=14, wlen=36, hand=(46, 43))
H = lambda m, mane, cloth, **k: dict(steed=(m, mane, cloth), long=30, size=.84, fat=12, skin='tan', hair='coal', leg='brown', **k)
F = dict(
 peasant=[
  f('Оборванец', -1, None, L(stick, 18), main='rag', trim='rag', sleeve='rag', leg='rag', boot='brown', hair='hair', size=.9),
  f('Крестьянин', 0, 'Оборванец', L(fork, 27, 15), kind='thrust', wlen=34, hand=(48, 42), wa=10, main='linen', trim='brown', sleeve='linen', hat='straw', hm='blond', ht='red', size=.92),
  f('Дровосек', 1, 'Крестьянин', L(axe, 'steel', 20, 1, kind='wood'), main='red', trim='leath', sleeve='red', hair='ginger', hat='cap', hm='brown', ht='red', size=.95),
  f('Юный викинг', 2, 'Дровосек', L(axe, 'steel', 21, 1, kind='beard'), main='blue', trim='fur', sleeve='tan', collar='fur', hair='blond', hat='horned', hm='iron', ht='dgold', off_='round', om='blue', ot='dgold', size=.97),
  f('Викинг', 3, 'Юный викинг', L(axe, 'steel', 20, 1.02, trim='gold', kind='beard'), **TWIN, body_='mail', main='red', trim='gold', sleeve='grey', collar='dfur', hair='ginger', brd=4, hat='horned', hm='steel', ht='gold', cloak='wine'),
  f('Берсерк', 4, 'Викинг', L(axe, 'steel', 21, 1.16, trim='ruby', kind='beard'), **TWIN, body_='bare', main='dfur', trim='fur', sleeve='skin', glove='leath', hair='ginger', brd=6, hat='wolf', hm='grey', ht='fur', collar='dfur', cloak='dfur', evil=True, aw=9, size=1.03),
  f('Двуручник', 3, 'Юный викинг', L(axe, 'steel', 30, 1.34, trim='gold'), **{**WHIRL, **CARRY(lambda a, L, tail: axe(a, 'steel', L, 1.4, trim='gold'), 33, 13)}, body_='mail', main='navy', trim='gold', sleeve='grey', hair='blond', brd=3, hat='helm', hm='steel', ht='gold', pad='steel', wlen=34),
  f('Хускарл', 4, 'Двуручник', L(axe, 'steel', 31, 1.42, True, 'gold', spike=True), **{**WHIRL, **CARRY(lambda a, L, tail: axe(a, 'steel', L, 1.46, True, 'gold', spike=True), 34, 14)}, body_='plate', main='blue', trim='gold', sleeve='steel', glove='steel', hair='blond', brd=6, hat='winged', hm='gold', ht='steel', pad='gold', cloak='navy', wlen=34, size=1.05),
  f('Рубака', 2, 'Дровосек', L(axe, 'steel', 18, .92, kind='wood'), main='green', trim='leath', sleeve='green', body_='leather', hair='hair', brd=1, hat='bandana', hm='red', size=.96),
  f('Метатель топоров', 3, 'Рубака', L(axe, 'steel', 15, .96, trim='red', kind='beard'), **TH, ammo='axe', body_='leather', main='emer', trim='gold', sleeve='tan', hair='ginger', brd=2, hat='headband', hm='red', quiver=True, sash='leath'),
  f('Вышибала', 3, 'Рубака', L(hammer, 'wood', 18, 1.1), main='wine', trim='gold', sleeve='skin', body_='leather', hair='coal', brd=1, hat='bandana', hm='wine', aw=10, size=1.02),
  f('Богатырь', 4, 'Вышибала', L(club, 27), **dict(HEAVY, hand=(47, 40), wa=38, off=(39, 47.6)), body_='mail', main='wine', trim='gold', sleeve='grey', glove='leath', hair='hair', brd=7, hat='shishak', hm='steel', ht='gold', pad='steel', cloak='red', aw=10.4, size=1.1, wlen=30),
  f('Кузнец', 1, 'Крестьянин', L(hammer, 'grey', 16, .85), main='linen', trim='leath', apron='leath', sleeve='tan', hair='coal', size=.96),
  f('Подмастерье', 2, 'Кузнец', L(hammer, 'steel', 15, .8), main='olive', trim='leath', apron='leath', sleeve='linen', hair='hair', hat='goggles', hm='leath', ht='aqua', off_='anvil', size=.95),
  f('Оружейник', 3, 'Подмастерье', L(hammer, 'steel', 18, .95, 'gold'), main='blue', trim='gold', apron='leath', sleeve='white', hair='grey', brd=3, hat='cap', hm='leath', ht='gold', pad='leath', off_='anvil'),
  f('Мастер-оружейник', 4, 'Оружейник', L(hammer, 'gold', 20, 1.05, 'ruby'), body_='plate', arm_='dgold', main='red', trim='gold', sleeve='red', apron='leath', hair='white', brd=7, hat='goggles', hm='dgold', ht='flame', pad='gold', cloak='wine', size=1.02),
  f('Бронник', 4, 'Оружейник', L(hammer, 'steel', 20, 1), body_='plate', main='navy', trim='gold', sleeve='steel', glove='steel', hair='white', brd=5, hat='helm', hm='steel', ht='gold', pad='steel', off_='heater', om='steel', ot='gold', size=1.03),
  f('Механик', 3, 'Подмастерье', L(cbow), **BOLT, ammo='bolt', main='teal', trim='gold', apron='leath', sleeve='white', hair='ginger', hat='goggles', hm='leath', ht='glow', quiver=True),
  f('Инженер', 4, 'Механик', L(cbow, 'gold'), **BOLT, ammo='bolt', body_='leather', main='navy', trim='gold', sleeve='white', hair='grey', brd=2, hat='goggles', hm='dgold', ht='aqua', quiver=True, cloak='navy', pad='dgold', size=1.02),
  f('Молотобоец', 2, 'Кузнец', L(hammer, 'grey', 24, 1.2), **CARRY(lambda a, L, tail: longhammer(a, 'grey', L, tail, 1.25), 27, 15), body_='bare', main='brown', trim='leath', sleeve='skin', hair='coal', brd=2, wlen=28, aw=9),
  f('Щитолом', 3, 'Молотобоец', L(hammer, 'steel', 25, 1.3, 'dgold', True), **CARRY(lambda a, L, tail: longhammer(a, 'steel', L, tail, 1.35, 'dgold', True), 28, 15), body_='leather', main='rust', trim='gold', sleeve='skin', glove='leath', hair='coal', brd=4, hat='helm', hm='iron', ht='rust', pad='iron', wlen=30, aw=9),
  f('Стенолом', 4, 'Щитолом', L(hammer, 'iron', 27, 1.7, 'gold', True), **{**SLAM, **CARRY(lambda a, L, tail: longhammer(a, 'iron', L, tail, 1.7, 'gold', True), 29, 16)}, body_='plate', arm_='iron', main='rust', trim='gold', sleeve='iron', glove='iron', hair='ginger', brd=7, hat='bighorn', hm='iron', ht='gold', pad='iron', cloak='dfur', wlen=32, aw=10, size=1.06)],
 militia=[
  f('Ополченец', 0, None, L(spear, 'steel', 30, 16), **dict(THR, wlen=36), main='linen', trim='blue', sleeve='blue', hat='kettle', hm='iron', ht='iron', off_='round', om='wood', ot='iron', size=.93),
  f('Копейщик', 1, 'Ополченец', L(pole, 'steel', 34, 17, 'leaf', 1.15, 'iron'), **dict(THR, wlen=44), body_='leather', main='blue', trim='leath', sleeve='blue', hat='kettle', hm='steel', ht='steel', size=.96),
  f('Алебардист', 2, 'Копейщик', L(pole, 'steel', 37, 18, 'halberd', 1.16), **STAND, wlen=44, body_='mail', main='blue', trim='gold', sleeve='grey', hat='kettle', hm='steel', ht='gold'),
  f('Бердышник', 3, 'Алебардист', None, **CARRY(lambda a, l, t: pole(a, 'steel', l, t, 'berdysh', 1.2), 34, 14), wlen=42, body_='mail', main='red', trim='gold', sleeve='red', hair='hair', brd=3, hat='fur', hm='dfur', ht='red', pad='steel'),
  f('Сотник', 4, 'Бердышник', L(pole, 'gold', 36, 18, 'berdysh', 1.28, 'ruby'), **STAND, wlen=46, body_='plate', main='red', trim='gold', sleeve='steel', glove='steel', hair='coal', brd=5, hat='plume', hm='steel', ht='red', pad='gold', cloak='red', size=1.04),
  f('Пикинёр', 2, 'Копейщик', L(pole, 'steel', 44, 18, 'pike', 1.1, 'iron'), **dict(THR, wlen=54, wa=6, hand=(48, 41)), body_='mail', main='green', trim='gold', sleeve='grey', hat='helm', hm='steel', ht='steel', reach_=9),
  f('Мастер пик', 3, 'Пикинёр', L(pole, 'gold', 45, 18, 'pike', 1.3, 'emer'), **dict(THR, wlen=56, wa=9, hand=(48, 41)), body_='plate', main='emer', trim='gold', sleeve='steel', glove='steel', hair='blond', brd=2, hat='plume', hm='steel', ht='emer', pad='steel', cloak='green', reach_=10),
  f('Стражник', 1, 'Ополченец', AR('blade_', 'broad', 29, 3.2, 'steel', 'dgold', None, 'cross'), wa=16, wlen=29, steel_=True, body_='leather', main='navy', trim='leath', sleeve='navy', hat='helm', hm='iron', ht='iron', off_='heater', om='navy', ot='silver', size=.96),
  f('Гвардеец', 2, 'Стражник', AR('blade_', 'broad', 33, 3.4, 'steel', 'gold', 'aqua', 'wing'), hand=(49, 27), wa=178, planted=True, wlen=33, steel_=True, body_='mail', main='navy', trim='gold', sleeve='grey', hat='helm', hm='steel', ht='gold', off_='heater', om='blue', ot='gold', cloak='navy'),
  f('Гридень', 3, 'Гвардеец', AR('blade_', 'broad', 35, 3.8, 'steel', 'gold', 'ruby', 'down'), wa=9, hand=(48, 43), wlen=35, steel_=True, body_='plate', main='wine', trim='gold', sleeve='steel', hair='hair', brd=4, hat='spikehelm', hm='steel', ht='gold', off_='kite', om='wine', ot='gold', pad='steel', cloak='wine'),
  f('Княжий гридень', 4, 'Гридень', AR('blade_', 'leaf', 39, 4, 'silver', 'gold', 'ruby', 'sun'), wa=18, hand=(48, 42), wlen=39, steel_=True, swidth=15, body_='plate', arm_='gold', main='purp', trim='white', sleeve='steel', glove='gold', hair='blond', brd=5, hat='crownhelm', hm='steel', ht='gold', off_='kite', om='purp', ot='gold', pad='gold', cloak='purp', size=1.05),
  f('Тюремщик', 2, 'Стражник', AR('mace', 'star', 24, 'iron', 'grey', None, .8), wa=24, body_='leather', main='grey', trim='iron', sleeve='grey', hair='coal', brd=1, hat='cap', hm='coal', ht='iron', sash='silver', evil=True),
  f('Палач', 3, 'Тюремщик', None, **CARRY(lambda a, l, t: greataxe(a, 'steel', l, t, 1.4), 33, 13), body_='bare', main='coal', trim='red', sleeve='skin', glove='leath', hat='exec', hm='coal', ht=None, wlen=36, aw=9.4),
  f('Верховный палач', 4, 'Палач', None, **CARRY(lambda a, l, t: greataxe(a, 'steel', l, t, 1.62, 'gold'), 36, 13), body_='plate', arm_='black', main='red', trim='gold', sleeve='black', glove='black', hat='exec', hm='red', ht='gold', evil=True, pad='gold', cloak='red', wlen=40, aw=10, size=1.06, reach_=6),
  f('Щитник', 1, 'Ополченец', AR('blade_', 'falch', 28, 3.2, 'steel', 'iron', None, 'cross'), wa=24, wlen=28, steel_=True, body_='leather', main='olive', trim='leath', sleeve='olive', hair='hair', hat='nasal', hm='iron', ht='steel', off_='tower', om='wood', ot='iron', size=.96),
  f('Латник', 2, 'Щитник', AR('blade_', 'broad', 32, 3.6, 'steel', 'dgold', 'emer', 'cross'), hand=(49, 28), wa=178, planted=True, wlen=32, steel_=True, body_='plate', main='olive', trim='gold', sleeve='steel', hat='great', hm='steel', ht='iron', off_='tower', om='green', ot='steel'),
  f('Бастион', 3, 'Латник', AR('mace', 'flange', 25, 'steel', 'gold', 'aqua', 1), wa=22, wlen=28, body_='plate', arm_='iron', main='green', trim='gold', sleeve='iron', glove='iron', hat='keep', hm='iron', ht='gold', off_='bastion', om='navy', ot='gold', pad='iron', aw=10, size=1.05),
  f('Таранщик', 2, 'Щитник', AR('mace', 'star', 22, 'iron', 'dgold', None, .8), wa=26, wlen=25, body_='plate', arm_='rust', main='brown', trim='gold', sleeve='iron', hat='horned', hm='iron', ht='rust', off_='spike', om='rust', ot='iron', aw=9),
  f('Знаменосец', 3, 'Латник', banner_, **dict(THR, wlen=42), body_='mail', main='blue', trim='gold', sleeve='steel', hair='blond', hat='helm', hm='steel', ht='gold', om='blue', ot='gold', off_=None, pad='steel'),
  f('Княжий знаменосец', 4, 'Знаменосец', prince_, **dict(THR, wlen=49), body_='plate', arm_='gold', main='red', trim='gold', sleeve='gold', glove='steel', hair='ginger', brd=4, hat='winged', hm='gold', ht='steel', om='red', ot='gold', pad='gold', cloak='red', size=1.05, reach_=2)],
 church=[
  f('Послушник', 0, None, L(stick, 24), body_='robe', main='brown', trim='leath', sleeve='brown', cuff=None, hair='hair', hat='monk', size=.92),
  f('Храмовник', 1, 'Послушник', AR('mace', 'flange', 23, 'steel', 'dgold', None, .92), wa=26, hand=(47, 42), body_='mail', main='white', trim='ruby', sleeve='grey', hat='kettle', hm='steel', ht='steel', off_='heater', om='white', ot='red', size=.97),
  f('Рыцарь ордена', 2, 'Храмовник', AR('blade_', 'broad', 33, 3.4, 'steel', 'gold', 'ruby', 'cross'), hand=(49, 27), wa=178, planted=True, wlen=33, steel_=True, swidth=14, body_='mail', main='white', trim='ruby', sleeve='steel', hat='order', hm='steel', ht='gold', off_='heater', om='white', ot='red', cloak='white'),
  f('Паладин', 3, 'Рыцарь ордена', AR('blade_', 'broad', 36, 3.6, 'silver', 'gold', 'aqua', 'wing'), wa=10, hand=(48, 43), wlen=36, steel_=True, swidth=15, body_='plate', arm_='silver', main='blue', trim='gold', sleeve='steel', glove='steel', hair='blond', hat='order2', hm='steel', ht='gold', off_='crusader', om='white', ot='red', pad='gold', cloak='blue'),
  f('Святой воитель', 4, 'Паладин', None, **{**HEAVY, 'hand': (50, 37), 'wa': -61, 'off': (14, 43), 'own': staticmethod(cleaved)}, arms=A_(greatsword), wlen=48, steel_=True, swidth=17, body_='plate', arm_='silver', main='white', trim='gold', sleeve='steel', glove='steel', hair='blond', hat='order3', hm='steel', ht='gold', pad='silver', cloak='white', size=1.05),
  f('Защитник веры', 3, 'Рыцарь ордена', AR('mace', 'flange', 27, 'gold', 'steel', 'ruby', 1.12), wa=20, hand=(48, 42), wlen=30, body_='plate', main='red', trim='gold', sleeve='steel', glove='steel', hair='hair', brd=3, hat='crest', hm='gold', ht='red', off_='tower', om='white', ot='gold', pad='steel', cloak='red'),
  f('Магистр ордена', 4, 'Защитник веры', None, **{**CARRY(warmace, 31, 13), 'own': staticmethod(smashed)}, wlen=44, swidth=19, body_='plate', arm_='white', main='red', trim='gold', sleeve='white', glove='gold', hair='white', brd=7, hat='crownhelm', hm='white', ht='gold', pad='gold', cloak='red', size=1.05),
  f('Охотник на ведьм', 2, 'Храмовник', AR('saber', 33, 'silver', 'silver', 'ruby'), wa=20, hand=(48, 42), wlen=33, steel_=True, body_='leather', main='coal', trim='silver', sleeve='white', hair='coal', hat='feather', hm='coal', ht='red', cloak='coal', evil=True),
  f('Инквизитор', 3, 'Охотник на ведьм', L(staff, 'gold', 28, 'cross'), **JUDGE, book='coal', body_='robe', main='wine', trim='gold', sleeve='wine', hair='grey', hat='hood', hm='wine', ht='gold', stole='coal', evil=True),
  f('Великий инквизитор', 4, 'Инквизитор', L(staff, 'gold', 30, 'sun'), **JUDGE, book='coal', body_='robe', main='red', trim='gold', sleeve='coal', cuff='gold', hair='white', brd=5, hat='bishop', hm='red', ht='gold', stole='gold', pad='coal', cloak='coal', evil=True, size=1.05),
  f('Лекарь', 1, 'Послушник', L(staff, 'silver', 24, 'crook'), body_='robe', main='linen', trim='green', sleeve='linen', hair='hair', hat='cap', hm='white', ht='red', off_='bag', om='tan', size=.95),
  f('Целитель', 2, 'Лекарь', L(staff, 'gold', 26, 'cross'), **MAG, ammo='ray', body_='robe', main='white', trim='emer', sleeve='white', hair='blond', hat='coif', hm='white', ht='emer', stole='emer'),
  f('Священник', 3, 'Целитель', L(staff, 'gold', 28, 'cross'), **MAG, ammo='cross', book='wine', body_='robe', main='white', trim='gold', sleeve='white', hair='grey', brd=4, hat='skuf', hm='purp', ht='gold', stole='purp'),
  f('Святитель', 4, 'Священник', L(staff, 'gold', 30, 'sun'), **BLEST, wlen=34, miracle='angel', book='blue', body_='robe', main='white', trim='gold', sleeve='gold', hair='white', brd=9, hat='bishop', hm='white', ht='gold', stole='gold', cloak='white', size=1.05),
  f('Травник', 3, 'Целитель', L(staff, 'green', 28, 'herb'), **HERB, wlen=30, miracle='shroom', body_='robe', main='green', trim='lime', sleeve='olive', hair='grey', brd=5, hat='cowl', hm='green', ht='lime', off_='bag', om='tan'),
  f('Звонарь', 1, 'Послушник', L(handbell, .78), act=staticmethod(peal), act_hit=6, wa=164, hand=(48, 36), wlen=20, body_='robe', main='grey', trim='dgold', sleeve='grey', hair='hair', hat='skuf', hm='coal', ht='dgold', size=.95),
  f('Набатчик', 2, 'Звонарь', None, **TOLL, arms=A_(belfry), wlen=27, wa=4, body_='robe', main='red', trim='gold', sleeve='linen', hair='ginger', brd=2, hat='skuf', hm='red', ht='gold', sash='gold'),
  f('Мастер колоколов', 3, 'Набатчик', None, **SONG, **TOLL, arms=A_(belfry, L=30, s=1., big=True), song='bell', wa=4, body_='robe', main='navy', trim='gold', sleeve='navy', cuff='gold', hair='white', brd=6, hat='skuf', hm='navy', ht='gold', stole='gold', cloak='navy', size=1.03),
  f('Певчий', 2, 'Звонарь', L(scroll), **CHOIR, song='choir', body_='robe', main='ice', trim='white', sleeve='white', hair='blond', stole='white'),
  f('Регент хора', 3, 'Певчий', L(staff, 'gold', 24, 'crook'), **CHOIR, song='regent', body_='robe', main='purp', trim='gold', sleeve='white', hair='grey', brd=2, hat='skuf', hm='white', ht='gold', stole='white', off_='book', om='wine', ot='gold', cloak='purp')],
 shepherd=[
  f('Пастух', 0, 'Оборванец', None, **WHIP(), off_='crook', om='wood', main='olive', trim='leath', sleeve='linen', hair='hair', hat='straw', hm='blond', ht='green', size=.92),
  f('Пращник', 1, 'Пастух', None, **SLING(), main='tan', trim='red', sleeve='tan', hair='hair', hat='headband', hm='red', off_='bag', om='leath', size=.94),
  f('Шестовик', 2, 'Пращник', None, **POLE(r=3.6), body_='leather', main='olive', trim='leath', sleeve='olive', hair='hair', hat='cowl', hm='olive', ht=None),
  f('Камнемёт', 3, 'Шестовик', None, **POLE(L=45, r=5, trim='iron'), body_='leather', main='grey', trim='iron', sleeve='tan', hair='coal', brd=4, hat='cap', hm='iron', ht='iron', pad='iron', aw=9, size=1.02),
  f('Камнебой', 4, 'Камнемёт', None, **POLE(L=46, r=6, trim='gold'), body_='plate', arm_='iron', main='navy', trim='gold', sleeve='iron', hair='coal', brd=6, hat='horned', hm='iron', ht='gold', pad='iron', cloak='dfur', aw=10, size=1.06),
  f('Поджигатель', 4, 'Камнемёт', None, **POLE(L=46, r=4.4, m='pot', trim='gold', fire=True), ammo='fire', body_='leather', main='rust', trim='gold', sleeve='coal', hair='ginger', brd=3, hat='cowl', hm='rust', ht='flame', pad='coal', cloak='coal', evil=True, size=1.04),
  f('Градобой', 3, 'Шестовик', None, **POLE(L=45, r=4, trim='silver'), body_='leather', main='blue', trim='silver', sleeve='blue', hair='grey', hat='cowl', hm='blue', ht='silver', off_='bag', om='navy'),
  f('Мастер града', 4, 'Градобой', None, **POLE(L=47, r=4.4, trim='gold'), body_='robe', main='navy', trim='gold', sleeve='ice', hair='white', brd=6, hat='fur', hm='white', ht='blue', cloak='blue', pad='silver', size=1.04),
  f('Меткий пращник', 3, 'Шестовик', None, **POLE(L=45, r=3.4, trim='red'), body_='leather', main='red', trim='gold', sleeve='linen', hair='blond', hat='feather', hm='green', ht='white'),
  f('Мастер пращи', 4, 'Меткий пращник', None, **POLE(L=47, r=3.6, trim='gold'), body_='mail', main='red', trim='gold', sleeve='red', hair='blond', brd=1, hat='plume', hm='gold', ht='red', cloak='red', pad='gold', size=1.03),
  f('Метатель бумеранга', 2, 'Пращник', L(boom, 'wood', 0.64, 'linen'), **BOOM, body_='leather', main='teal', trim='leath', sleeve='tan', hair='coal', hat='headband', hm='teal'),
  f('Крючник', 3, 'Метатель бумеранга', L(boom, 'brown', 0.64, 'red', 'hook'), **BOOM, mid=(-6.6, 7.2), body_='leather', main='navy', trim='red', sleeve='tan', hair='coal', brd=1, hat='bandana', hm='navy', pad='leath'),
  f('Мастер крюка', 4, 'Крючник', L(boom, 'grey', 0.7, 'gold', 'hook'), **BOOM, mid=(-7.3, 7.2), body_='mail', main='navy', trim='gold', sleeve='grey', hair='grey', brd=4, hat='bandana', hm='red', pad='steel', cloak='navy', size=1.04),
  f('Срыватель', 4, 'Крючник', L(boom, 'dgold', 0.7, 'aqua', 'hook'), **BOOM, mid=(-7.3, 7.2), body_='leather', main='wine', trim='gold', sleeve='wine', hair='coal', brd=3, hat='cowl', hm='wine', ht='gold', pad='dgold', cloak='wine', off_='round', om='wine', ot='gold', evil=True, size=1.03),
  f('Вихревик', 3, 'Метатель бумеранга', L(boom, 'aqua', 0.58, 'gold', 'x'), **BOOM, body_='leather', main='aqua', trim='white', sleeve='white', hair='white', hat='headband', hm='aqua', sash='white'),
  f('Мастер вихря', 4, 'Вихревик', L(boom, 'steel', 0.7, 'aqua', 'tri'), **BOOM, body_='mail', main='teal', trim='gold', sleeve='aqua', hair='white', brd=5, hat='winged', hm='steel', ht='aqua', cloak='teal', pad='steel', size=1.04),
  f('Огнекрут', 4, 'Вихревик', L(boom, 'rust', 0.64, 'gold', 'x', True), **BOOM, body_='bare', main='red', trim='gold', sleeve='tan', skin='tan', hair='white', brd=3, hat='turban', hm='red', ht='ruby', cloak='red', size=1.03),
  f('Пугач', 3, 'Метатель бумеранга', L(boom, 'wood', 0.64, 'linen', 'hawk'), **BOOM, mid=(-7.9, 6.5), pet='hawk', rest_=(29, 32), body_='leather', main='brown', trim='fur', sleeve='olive', hair='hair', hat='hawk', hm='brown', ht='white', collar='fur'),
  f('Ястребник', 4, 'Пугач', L(boom, 'dgold', 0.7, 'white', 'hawk2'), **BOOM, mid=(-8.9, 6.9), pet='hawk', rest_=(22, 32), bird='lhawk', circle=True, still=slow, body_='leather', main='dfur', trim='gold', sleeve='brown', hair='grey', brd=3, hat='hawk', hm='dgold', ht='red', collar='white', cloak='brown', pad='dgold', size=1.04),
  f('Боевой метатель', 4, 'Пугач', L(boom, 'iron', 0.7, 'ruby', 'war'), **BOOM, mid=(-9.2, 7.2), body_='plate', arm_='iron', main='red', trim='gold', sleeve='tan', skin='tan', hair='coal', brd=2, hat='horned', hm='iron', ht='red', pad='iron', cloak='wine', aw=9.4, size=1.06),
  f('Укротитель', 2, 'Зверолов', None, **WHIP(), body_='leather', main='green', trim='dfur', sleeve='linen', hair='hair', brd=1, hat='cap', hm='dfur', ht='fur', fangs='bone', leash=True, gaunt='leath'),
  f('Псарь', 3, 'Укротитель', None, **WHIP('red'), body_='leather', main='brown', trim='gold', sleeve='green', hair='ginger', brd=2, hat='fur', hm='dfur', ht='green', collar='dfur'),
  f('Повелитель стаи', 4, 'Псарь', None, **WHIP('grey'), off_='crook', om='bone', body_='leather', main='grey', trim='fur', sleeve='grey', hair='white', brd=5, hat='wolf', hm='grey', ht='fur', collar='fur', cloak='grey', size=1.04),
  f('Дрессировщик', 3, 'Укротитель', None, **WHIP('coal'), body_='leather', main='red', trim='gold', sleeve='red', cuff='gold', hair='coal', brd=3, hat='tamer', hm='brown', ht='red', collar='dfur', fangs='bone', leash=True, gaunt='leath', scar=True, pet='hawk', rest_=(29, 33)),
  f('Хозяин чудовищ', 4, 'Дрессировщик', None, **WHIP('emer'), body_='plate', arm_='emer', main='emer', trim='gold', sleeve='green', cuff='gold', skin='tan', hair='coal', brd=4, hat='skull', hm='bone', ht='emer', pad='emer', cloak='green', evil=True, size=1.05, fangs='white', leash=True, gaunt='leath', scar=True, pet='drake', hold=True, perch=(6, 33)),
  f('Кочевник', 1, 'Пастух', AR('saber', 27, 'steel', 'dgold', None, None, 2.7, 7), wlen=27, wa=24, **H('brown', 'coal', 'red'), main='tan', trim='red', sleeve='tan', hat='fur', hm='dfur', ht='red'),
  f('Конный лучник', 2, 'Кочевник', None, **{**HBOW(mat='wood', grip='green'), **H('dfur', 'coal', 'green')}, main='green', trim='gold', sleeve='green', hat='fur', hm='dfur', ht='green', quiver=True),
  f('Налётчик', 3, 'Конный лучник', None, **{**HBOW(L=20, D=10, mat='coal', tip='gold', grip='purp'), **H('coal', 'grey', 'purp')}, body_='leather', main='purp', trim='gold', sleeve='purp', hat='turban', hm='purp', ht='gold', quiver=True, cloak='purp'),
  f('Арканщик', 2, 'Кочевник', None, **{**ROPE(), **H('hair', 'dfur', 'teal')}, ammo='bolt', main='teal', trim='gold', sleeve='linen', hat='kalpak', hm='teal', ht='linen'),
  f('Конный загонщик', 3, 'Арканщик', None, **{**ROPE(s=1.1), **H('grey', 'coal', 'blue')}, ammo='bolt', body_='leather', main='blue', trim='gold', sleeve='blue', brd=1, hat='fur', hm='dfur', ht='blue', collar='dfur'),
  f('Мастер аркана', 4, 'Конный загонщик', None, **{**ROPE('gold', 1.2), **H('white', 'grey', 'navy')}, ammo='bolt', body_='plate', arm_='dgold', main='navy', trim='gold', sleeve='navy', brd=3, hat='turban', hm='white', ht='aqua', cloak='navy', pad='gold'),
  f('Лихач', 2, 'Кочевник', AR('saber', 30, 'silver', 'gold', 'ruby', None, 2.9, 9), wlen=30, wa=24, **H('ginger', 'coal', 'red'), main='red', trim='gold', sleeve='red', hat='shlyk', hm='red', ht='dfur'),
  f('Сабельник', 3, 'Лихач', AR('saber', 33, 'steel', 'gold', 'ruby', None, 3.3, 10), wlen=33, wa=24, **H('dfur', 'coal', 'wine'), body_='mail', main='wine', trim='gold', sleeve='grey', brd=2, hat='spikehelm', hm='steel', ht='gold', pad='steel', cloak='wine'),
  f('Буря степи', 4, 'Сабельник', AR('saber', 36, 'silver', 'gold', 'ruby', 'ruby', 3.6, 11), wlen=36, wa=24, **H('black', 'red', 'gold'), body_='plate', arm_='gold', main='red', trim='gold', sleeve='gold', brd=4, hat='plume', hm='gold', ht='red', pad='gold', cloak='red', evil=True)])

M.setdefault('rope', ramp('4a3024', '86603c', 'c49a5e', 'e8c888', 'fff0c0')); M.setdefault('iron', ramp('1c2036', '363e5a', '5c6888', '8c9cb8', 'c8d8ea')); M.setdefault('olive', ramp('28281c', '484a26', '76783a', 'a4a656', 'd4d48c'))
T_ = str.maketrans(dict(zip('абвгдеёжзийклмнопрстуфхцчшщъыьэюя', 'a b v g d e yo zh z i y k l m n o p r s t u f kh ts ch sh shch _ y _ e yu ya'.split())))
PRE = dict(peasant='kr_', militia='op_', church='ce_', shepherd='pa_')
def tid(b, n): return PRE[b] + n.lower().translate(T_).replace('_', '').replace(' ', '_').replace('-', '_')
BR = {}
for b_, l_ in F.items():
    BR[b_] = [type('F_' + tid(b_, q['name']), (Folk,), dict(q, id=tid(b_, q['name']), wp=staticmethod(q['wp'] or (lambda a: None)) if q['wp'] is not banner_ else banner_)) for q in l_]
for l_ in BR.values():
    for U_ in l_:
        if U_.wp is banner_ or getattr(U_, 'name', '').lower().endswith('знаменосец'): U_.wp = banner_


def fling(u, way):
    """катапульта: рычаг тянут назад и вниз, он срывается (кадр 4), бьёт в перекладину, и с кадра 5 камень летит из ковша"""
    r = rig.rest(u); out = []; v = d(rig.DIRS[way][0])[0]
    for i, (al, sm) in enumerate(((64, 0), (74, 0), (82, 0), (84, 0), (26, 58), (-9, 34), (4, 0), (-4, 0), (26, 0), (52, 0))):
        k = dict(r); k.update(th=rig.DIRS[way][0], t=i / 9, f=i, pose="attack", smear=None, shot=0, stride=0, al=al, sm=sm, bob=0, dy=(0, .5, 1, 1, 0, -3, 0, -1, 0, 0)[i], dx=(0, -.5, -1, -1.6, 1, 3, 1, 1, 0, 0)[i], rock=(0, 0, 1, 1.4, -1, -3, 1.4, -.8, 0, 0)[i]); out.append(k)
    return out


class Kata(Fighter):
    """катапульта Инженера в три четверти: повёрнута вправо, как все бойцы. Видны передняя рама и ближняя боковина. Детали стоят в пространстве (x поперёк, y вверх, z к нам), pt ставит их на экран"""
    id, name, tier, skill, look = 'katapulta', 'Катапульта', 2, '', 'Деревянная машина на колёсах, кидает камни.'; kind = 'throw'; alen = 6; muzzle = 0; size = 1.0; arm = 'none'; aw = .1; sleeve = 'wood'; glove = 'wood'; own = staticmethod(fling); hit = 4; start_ = [3, -61]; round = 'boulder'; act_hit = None; dies = 'break'
    YAW = 31
    def fly(self): return dict(t='sling', pole=1)
    def pt(self, x, y, z): c, s = math.cos(math.radians(self.yaw)), math.sin(math.radians(self.yaw)); return 30.5 + x * c + z * s, 53 - y * .93 + (z * c - x * s) * .37
    def poly(self, a, m, *q, **k): a.P(m, *[c for v in q for c in self.pt(*v)], **k)
    def beam(self, a, m, x0, x1, y0, y1, z0, z1, lift=(1, 0, -1)):
        """брус: верх светлый, ближний бок средний, торец темнее; общая обводка одна"""
        F = (((x0, y1, z0), (x1, y1, z0), (x1, y1, z1), (x0, y1, z1)), ((x0, y0, z0), (x0, y1, z0), (x0, y1, z1), (x0, y0, z1)), ((x0, y0, z1), (x0, y1, z1), (x1, y1, z1), (x1, y0, z1)))
        q = [a._poly([self.pt(*v) for v in f]) for f in F]; a.put(m, q[0] | q[1] | q[2], vol=0)
        for w, l in zip(q, lift): a.put(m, w, vol=0, lift=l, ink=False)
        a.l(m, 4, 1, *self.pt(x0, y1, z0), *self.pt(x0, y1, z1)); a.l(m, 4 if lift[0] > 0 else 3, 1, *self.pt(x0, y1, z1), *self.pt(x1, y1, z1))
    def post(self, a, m, w, p0, p1, lift=0):
        """косой брус из точки в точку: ближняя грань и тёмный торец справа"""
        (x0, y0), (x1, y1) = self.pt(*p0), self.pt(*p1); a.L(m, w, x0, y0, x1, y1, vol=0, lift=lift); a.l(m, 1 + max(0, lift), 1.6, x0 + w * .28, y0, x1 + w * .28, y1); a.l(m, 3 + lift, 1.2, x0 - w * .32, y0, x1 - w * .32, y1)
    def wheel(self, a, x, z, r=9.2, spin=0, far=False, flat=0):
        """колесо на оси поперёк машины: обод толщиной 3, спицы, железная втулка. flat — упало набок"""
        disc = lambda x, r, n=26: [self.pt(x + r * flat * math.cos(i / n * math.tau), 9 * (1 - flat) + 1.4 * flat + r * math.sin(i / n * math.tau) * (1 - flat), z + r * math.cos(i / n * math.tau) * (1 - flat) + r * flat * math.sin(i / n * math.tau)) for i in range(n)]
        o = -3.2 if not far else 3.2; q0, q1 = a._poly(disc(x, r)), a._poly(disc(x + o, r)); a.put('wood', q0 | q1 | a._poly([(u + (v - u) * k, w + (e - w) * k) for k in (.33, .66) for (u, w), (v, e) in zip(disc(x, r), disc(x + o, r))][:26]), vol=0, lift=-1)
        face = q1 if not far else q0; a.put('wood', face, vol=2, ink=False); a.put('leath', a._poly(disc(x + o if not far else x, r * .72)), vol=0, ink=False, lift=-2)
        X = x + o if not far else x; [a.l('wood', 3 if j < 2 else 2, 1.3, *disc(X, r * .8, 12)[(j + spin) % 12], *disc(X, r * .8, 12)[(j + spin + 6) % 12]) for j in (0, 2, 4)]
        u, v = self.pt(X, 9 * (1 - flat) + 1.4 * flat, z); a.E('iron', u, v, 2, 2.6 * (1 - .5 * flat), vol=1); a.tone('white', 4, u - 1, v - 1)
    def legs(self, a, p):
        c = p.diss; self.yaw = self.YAW if p.pose != 'turn' else (16, 2, 2, 16)[p.f]; al = getattr(p, 'al', 56 + 1.5 * math.sin(p.t * math.tau) if p.pose == 'idle' else 56); spin = round(p.t * 12) if p.pose == 'walk' else 0
        with a.at(30, 60, -16 * c * (1 - c) + getattr(p, 'rock', 0) + (p.lean * .35 if p.pose == 'hurt' else 0)), a.at(-30, -60): self.build(a, p, al, spin, c)
    def build(self, a, p, al, spin, c):
        h = 1 - .82 * c; fall = 1 - c; B = self.beam; W = 13.6; T = 37 * h                                          # c — машина разваливается: рама оседает, колёса откатываются
        L = 35; P = (0, 13 * (1 - .5 * c), 1); g = math.radians(al + (88 - al) * c); arm = lambda l, g=g: (P[0], max(2, P[1] + l * math.cos(g)), P[2] - l * math.sin(g))
        load = p.pose != 'attack' or p.f < 5 or p.f > 8
        self.wheel(a, W + 2 + 12 * c, -14, spin=spin, far=True, flat=c); self.wheel(a, W + 2 + 5 * c, 13, spin=spin, far=True, flat=c)                    # дальние колёса
        B(a, 'wood', -W, W, 7, 11, -23, -19); B(a, 'wood', W - 3, W + 2, 7, 12, -23, 19)                                # задний и дальний брус
        self.post(a, 'wood', 3.6, (W - .6, 11, -17), (W - .6, T - 7 * h, 3), -1); self.post(a, 'wood', 5, (W - .4, 11, 5), (W - .4 + 8 * c, T, 5))      # дальняя стойка с подкосом
        back = math.sin(g) > .25                                                                              # рычаг лежит за рамой
        def lever():
            if getattr(p, 'sm', 0):                                                                            # след рычага
                n = 9; o = [self.pt(*arm(L + 11, math.radians(al + p.sm * i / n))) for i in range(n + 1)]; q = [self.pt(*arm(L + 11 - 13 * (1 - i / n), math.radians(al + p.sm * i / n))) for i in range(n + 1)]; a.flat('linen', 3, *[v for e in o + q[::-1] for v in e]); a.l('white', 4, 1.4, *[v for e in o for v in e])
            x0, y0 = self.pt(*arm(-5)); x1, y1 = self.pt(*arm(L)); a.L('wood', 5, x0, y0, x1, y1, vol=2); [a.l('dfur', 1, 1.8, self.pt(*arm(l))[0] - 2.4, self.pt(*arm(l))[1], self.pt(*arm(l))[0] + 2.4, self.pt(*arm(l))[1] - .6) for l in (11, 14, 26)]
            x, y = self.pt(*arm(L + 3)); u, v = x1 - x0, y1 - y0; k = math.degrees(math.atan2(u, -v)) * .62       # ковш и камень
            with a.at(x, y, k):
                a.S('iron', -8, -2, -5, -4, 5, -4, 8, -2, 6.4, 4, 0, 7, -6.4, 4, vol=2, lift=-1)
                if load and c < .3: a.E('grey', 0, -4.6, 6.6, 6.3, vol=3); a.l('grey', 1, 1.2, -2, -7, 1, -4, 0, -2); a.l('grey', 1, 1, 3, -6, 4, -3)
                a.S('iron', -8.6, -1.4, 0, 1.6, 8.6, -1.4, 7, 4.6, 0, 7.6, -7, 4.6, vol=2); [a.tone('silver', 4, q, 2.4) for q in (-5, 0, 4)]
        x0, y0 = self.pt(-W + 2, 14, -20); x1, y1 = self.pt(W - 2, 14, -20)
        if not c: a.L('wood', 5, x0, y0, x1, y1, vol=2); q = self.pt(*arm(L - 8)); r = self.pt(0, 15, -20); p.pose == 'attack' and 4 <= p.f <= 7 or a.l('rope', 0, 2.8, *q, *r) or a.l('rope', 3, 1.3, *q, *r)      # ворот и верёвка к рычагу
        if back: lever()
        a.L('rope', 7, *self.pt(-W + 1, 13 - 5 * c, 1), *self.pt(W - 1, 13 - 5 * c, 1), vol=2); [a.l('rope', 1, 1.2, self.pt(x, 13 - 5 * c, 1)[0] - 1, self.pt(x, 13 - 5 * c, 1)[1] - 3, self.pt(x, 13 - 5 * c, 1)[0] + 1, self.pt(x, 13 - 5 * c, 1)[1] + 3) for x in range(-9, 11, 3)]      # скрученные жилы
        if not back: lever()
        B(a, 'wood', -W - 2, -W + 3, 7, 12, -23, 19)                                                              # ближняя боковина
        self.wheel(a, -W - 2 - 5 * c, -15, spin=spin, flat=c)                                                        # ближнее заднее колесо
        if not c:                                                                                             # рукоять ворота
            q = self.pt(-W - 3, 14, -20); a.L('iron', 2, q[0], q[1], q[0] - 1.4, q[1] - 6, vol=0); a.E('wood', q[0] - 1.6, q[1] - 7, 1.7, 1.7, vol=1); a.E('iron', *q, 2.2, 2.4, vol=1)
        self.post(a, 'wood', 4, (-W + .6, 11, -17), (-W + .6 - 4 * c, T - 7 * h, 3)); self.post(a, 'wood', 5.6, (-W + .4, 11, 5), (-W + .4 - 6 * c, T * (1 - .3 * c), 5))              # ближняя стойка с подкосом
        z = [self.pt(-W - 1 - 6 * c, T * (1 - .3 * c) + 1, 5), self.pt(W + 1 + 8 * c, T + 1, 5)]; a.L('wood', 6, *z[0], *z[1], vol=2)                     # перекладина с красной подушкой
        m = lambda k: (z[0][0] + (z[1][0] - z[0][0]) * k, z[0][1] + (z[1][1] - z[0][1]) * k); a.L('red', 8, *m(.32), *m(.68), vol=3); [a.l('leath', 1, 1.4, m(k)[0], m(k)[1] - 4, m(k)[0], m(k)[1] + 4) for k in (.38, .62)]
        for k in (.06, .94): x, y = m(k); a.R('iron', x - 2.8, y - 3.6, 5.6, 7.2, vol=1); a.P('iron', x - 2.2, y - 4, x, y - 10, x + 2.2, y - 4, vol=1); a.tone('white', 4, x - 1, y - 1)
        for x in (-W + .4, W - .4): u, v = self.pt(x, 14, 6); a.R('iron', u - 3.4, v - 2, 6.8, 4, vol=1); a.tone('white', 4, u - 2, v)
        B(a, 'wood', -W - 4, W + 4, 6.4, 12.4, 18, 23)                                                            # передний брус с бараньим черепом
        for x in (-W + 1.6, W - 1.6): self.poly(a, 'iron', (x - 1.8, 6, 23.2), (x - 1.8, 12.8, 23.2), (x + 1.8, 12.8, 23.2), (x + 1.8, 6, 23.2), vol=1); a.tone('white', 4, *self.pt(x - .6, 10, 23.2))
        self.wheel(a, -W - 2 - 11 * c, 13, spin=spin, flat=c)                                                       # ближнее переднее колесо
        x, y = self.pt(0, 10, 24)
        with a.at(x, y + 2 * c, 4):
            [a.S('bone', k * 4, -2.4, k * 9, -5, k * 11.6, -1, k * 9.6, 1.6, k * 8.4, -1.6, k * 5, 0, vol=1) for k in (-1, 1)]; a.S('bone', -5, -2, -3, -4.6, 3, -4.6, 5, -2, 4, 2.6, 2.4, 7, -1.6, 7, -4, 2.6, vol=2); [a.E(K, q, .4, 1.4, 1.6, vol=0, ink=False) for q in (-2, 2.6)]; a.tone(K, 0, 0, 4)
        if c > .1:                                                                                            # щепки и камень, скатившийся из ковша
            for i in range(7): q = min(1, c * 1.15); x, y = 31 + (i - 3) * (5 + 6 * q) + i % 2 * 3, 57 - i % 3 * 2 - 30 * (4 * q * (1 - q)) * (.5 + i % 3 * .3) - 18 * (1 - q); u, v = d(i * 47 + q * 150); u *= 3.6; v *= 3.6 - 2 * q; a.L('wood', 2.6, x - u, y - v, x + u, y + v, vol=1)
            if c >= .3: q = min(1, (c - .3) / .5); x, y = 14 - 14 * q, 18 + 36 * q * q; a.E('grey', x, y, 6.6, 6.3, vol=3); a.l('grey', 1, 1.2, x - 2, y - 2, x + 1, y + 1, x, y + 3)
        if getattr(p, 'f', 0) == 5 and p.pose == 'attack': [a.E('fur', self.pt(x, 0, z_)[0] - 2, self.pt(x, 0, z_)[1] + 3, r, r * .6, vol=1) for x, z_, r in ((-18, 14, 3), (-17, -12, 2.4), (15, 22, 2.6))]      # пыль из-под колёс
    def body(self, a, p): pass
    def head(self, a, p): pass
    def palm(self, a): pass
    def arrow(self, a, y0, y1=None): a.E('grey', 0, y0, 6.6, 6.3, vol=3); a.l('grey', 1, 1.2, -2, y0 - 2, 1, y0 + 1, 0, y0 + 3)


# для branch.py: все бойцы одной папкой
NAMES = dict(peasant='Крестьянин', militia='Ополченец', church='Церковь', shepherd='Пастух')
ALL = [U for l in BR.values() for U in l] + [Kata]
import horse
for U in ALL:
    if getattr(U, 'steed', None): horse.saddle(U, {'bow': (9, 40), 'throw': (11, 42)}.get(U.kind, (11, 41)), {'bow': -72, 'throw': 0}.get(U.kind, -10))
PARENT = {U.id: next((P.id for P in l if P.name == U.parent), None) for l in BR.values() for U in l}


def lines(b):
    """строки списка: от корня до каждого последнего бойца, называется по последнему"""
    ids = {U.id: U for U in BR[b]}; up = {PARENT[i] for i in ids}; out = []
    for i, U in ids.items():
        if i in up: continue
        way = [i]
        while PARENT.get(way[0]) in ids: way.insert(0, PARENT[way[0]])
        out.append([U.name, ' '.join(way)])
    return out + ([['Машина', 'katapulta']] if b == 'peasant' else [])
