"""Зелья вдвое подробнее остальных значков (x_, игра рисует их в половину). Собирает ui.py. Вещи — в wares.py."""
import sys
from pathlib import Path
import numpy as np
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE)); sys.path.insert(0, str(HERE.parent.parent / 'znamena-severa-units' / 'art' / 'folk'))
from folk import *
from kit import Art, OX, OY, d
from units import feather, clover, ring

K3 = (16, 14, 32); GLASS = [(150, 176, 206), (206, 226, 242), (244, 250, 255)]


# ---------------- зелья: середина в (0, 0), поле 56x56
def cork(a, y, w=9):
    a.S('leath', -w / 2 - 1, y - 7, w / 2 + 1, y - 7, w / 2, y + 1, -w / 2, y + 1, vol=2); a.l('leath', 4, 1.4, -w / 2 + 1, y - 5, w / 2 - 2, y - 5)
def lip(a, y, w, mat='white'): a.R(mat, -w / 2, y, w, 4.4, vol=2)
def heal(a):
    """пузатая красная колба, внутри сердце"""
    cork(a, -21, 9); a.R('white', -5, -20, 10, 12, vol=2); lip(a, -20, 15)
    a.E('white', 0, 7, 20, 19, vol=4)
    a.S('ruby', -18, -3, -9, -5, 0, -2.6, 9, -5, 18, -3, 18, 11, 11, 21.6, 0, 24.4, -11, 21.6, -18, 11, vol=5, ink=False)
    a.l('ruby', 3, 1.8, -17, -2.6, -9, -4.4, 0, -2, 9, -4.4, 17, -2.6)
    a.S(M['ruby'][0], 0, 21.6, -12.4, 10.6, -12.6, 3.6, -6.4, -.6, 0, 3.6, 6.4, -.6, 12.6, 3.6, 12.4, 10.6, vol=0, ink=False)
    a.S('linen', 0, 19.6, -10.4, 9.8, -10.6, 4.4, -6, 1.2, 0, 6.2, 6, 1.2, 10.6, 4.4, 10.4, 9.8, vol=3, ink=False, lift=1)
    a.l('white', 4, 2.6, -15.4, -2.4, -11, -7.4); a.l('white', 4, 1.6, -4, -18, -4, -10)
def might(a):
    """гранёная оранжевая фляга с железными углами, на ней кулак"""
    cork(a, -21, 10); a.R('dgold', -6, -19, 12, 8, vol=2); a.R('gold', -9, -21, 18, 5, vol=2)
    a.P('ginger', -9, -12, 9, -12, 20, -2, 20, 15, 11, 25, -11, 25, -20, 15, -20, -2, vol=3)
    a.flat('ginger', 3, -8, -11, 0, -11, 0, -4, -11, 0, -19, -2); a.flat('ginger', 1, 19, 0, 19, 15, 11, 24, 7, 17, 11, 0); a.flat('ginger', 3, -19, 0, -12, 1, -8, 17, -11, 23, -19, 14)
    for x, y, u, v in ((-9, -12, -20, -2), (9, -12, 20, -2), (-20, 15, -11, 25), (20, 15, 11, 25)): a.L('gold', 4, x, y, u, v, vol=1)
    fist(a)
def fist(a):
    c = 'steel'
    a.P('gold', -8, 15, 8, 15, 9, 22, -9, 22, vol=2)                                          # наручь
    a.S(c, -10, -3, 9, -4, 10.6, 6, 7.4, 15, -7.4, 15, -10.6, 6, vol=3)
    for i in range(4): a.S(c, -10.6 + i * 5, -6, -5.8 + i * 5, -6.6, -5.4 + i * 5, 3, -10.4 + i * 5, 3.4, vol=2)
    a.S(c, 10.4, 2, 9.8, 7, 1, 9.6, -3, 8, -2.6, 4.6, 3, 4.6, vol=2)                            # большой палец
def rise(a):
    """светлая склянка с крыльями и нимбом"""
    for s in (-1, 1):
        with a.at(0, 0, 0, s * .88, 1):
            for x, y, u, v, w in ((9, 12, 20, 13, 5), (9, 8, 24, 5, 5.6), (9, 3, 26, -4, 6), (8, -1, 25, -13, 6.4)): a.L('white', w, x, y, u, v, vol=2)
            a.S('white', 7, -4, 14, -9, 24, -17, 25, -12, 17, 0, 8, 10, vol=3)
            for q in ((12, 3, 21, -5), (12, 7, 20, 2)): a.l('white', 1, 1.2, *q)
    a.S('glow', -6, -13, 6, -13, 8, -2, 10.6, 8, 8, 20, 0, 25, -8, 20, -10.6, 8, -8, -2, vol=4)
    a.S('white', -4, -10, 4, -10, 5.4, -3, -5.4, -3, vol=2, ink=False)
    a.R('gold', -7.6, -15, 15.2, 5, vol=2); a.L('gold', 3.4, -8.6, 17, 0, 22, 8.6, 17, vol=1)
    a.S('bone', -6, 5, -5, -.6, 0, -2.4, 5, -.6, 6, 5, 3.6, 8.6, 3.4, 12.4, -3.4, 12.4, -3.6, 8.6, vol=2, lift=1)
    [a.E(K, x, 5.2, 1.7, 2, vol=0, ink=False) for x in (-2.8, 2.8)]; a.P(K, 0, 7.4, 1, 9.4, -1, 9.4, vol=0, ink=False); [a.l(K, 0, 1, x, 11, x, 13) for x in (-1.2, 1.2)]
    a.l('white', 4, 1.6, -7, 1, -8.6, 8)
    pts = [c for q in range(0, 361, 12) for c in (d(q)[0] * 10, -21.5 + d(q)[1] * 3.8)]; a.L('gold', 3, *pts, vol=1)
def mana(a):
    cork(a, -21, 9); a.R('white', -5, -20, 10, 12, vol=2); lip(a, -20, 15); a.P('white', -5, -10, 5, -10, 18, 21, 14, 25, -14, 25, -18, 21, vol=4)
    a.P('aqua', -8, 2, 8, 2, 16, 21, 13, 23.4, -13, 23.4, -16, 21, vol=4, ink=False); a.l('white', 4, 2.4, -5, 2, -11, 17); [a.E('white', x, y, r, r, vol=0, ink=False) for x, y, r in ((3, 8, 2), (7, 16, 2.4), (-1, 17, 1.6))]
POTIONS = dict(potion_heal=heal, potion_might=might, potion_rise=rise, potion_mana=mana)


# ---------------- совсем маленькие, точка в точку: их игра не сжимает
SMALL = dict(potion_heal='''
...LLM...
...SWs...
..SRRRr..
.SRRRRRr.
SRWWRWWRr
SRWWWWWRr
SRRWWWRrr
.rRRWRrr.
..rrrrr..
''', potion_might='''
...LLM...
..YGGGg..
.GOOOOOg.
GOSWSWsOg
OOSWSWsgq
OOSSSSsgq
GOOsssgqg
.GOYGggg.
..ggggg..
'''.replace('q', 'n'), potion_rise='''
...YYYYY...
...YGGGg...
W...YWG...W
WWS.WYY.SWW
WWWSWYGSWWW
.SWSWYGSWS.
..SSWYGSS..
....YGg....
.....g.....
''')


def big(f):
    """значок двойной подробности: контур в две точки, на экране это одна"""
    a = Art(); a.layers.clear(); a.order.clear(); a.use('body')
    with a.at(80 - OX, 80 - OY): f(a)
    q = np.pad(np.array(a.compose()), ((2, 2), (2, 2), (0, 0))); m = q[..., 3] > 0; g = m.copy()
    g[1:] |= m[:-1]; g[:-1] |= m[1:]; g[:, 1:] |= m[:, :-1]; g[:, :-1] |= m[:, 1:]; q[g & ~m] = (*K3, 255)
    y, x = np.where(g); q = q[y.min():y.max() + 1, x.min():x.max() + 1]
    return np.pad(q, ((0, q.shape[0] % 2), (0, q.shape[1] % 2), (0, 0)))                         # чётный размер: половина ложится точно


def heart_(a, mat, x, y, k): a.S(mat, x, y + 8 * k, x - 8 * k, y, x - 7.4 * k, y - 5 * k, x - 3.4 * k, y - 6.4 * k, x, y - 3 * k, x + 3.4 * k, y - 6.4 * k, x + 7.4 * k, y - 5 * k, x + 8 * k, y, vol=4)
