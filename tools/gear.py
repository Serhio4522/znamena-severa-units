"""Зелья вдвое подробнее остальных значков (x_, игра рисует их в половину) и новые вещи (i_it_).
Собирает их ui.py. Посмотреть: python -B gear.py out.png"""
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


# ---------------- новые вещи, 28x28 как прежние
def it_dagger(a):
    with a.at(-5, 6, 42): a.L('leath', 4, 0, 6, 0, -1, vol=1); a.P('steel', -3.4, -3, 3.4, -3, 3, -9, 0, -17, -3, -9, vol=1); a.l('white', 4, 1.2, -1.6, -4, -1.4, -10); a.L('dgold', 3.4, -6, -2.4, 6, -2.4, vol=1); a.E('dgold', 0, 7.6, 2.6, 2.6, vol=1)
def it_spear(a):
    with a.at(-1, 2, 42): a.L('wood', 3, 0, 15, 0, -6, vol=1); a.S('steel', -4, -6, 0, -17, 4, -6, 0, -3, vol=2); a.l('white', 4, 1, -1.4, -7, -.4, -12); a.L('red', 3.6, -2.4, -2, 2.4, -2, vol=1)
def it_mace(a):
    with a.at(-3, 5, 40):
        a.L('wood', 3.4, 0, 9, 0, -6, vol=1); a.L('leath', 3.8, 0, 9, 0, 4, vol=1)
        for q in range(0, 360, 45): x, y = d(q); a.P('steel', x * 5 - y * 2, -10 + y * 5 + x * 2, x * 10.4, -10 + y * 10.4, x * 5 + y * 2, -10 + y * 5 - x * 2, vol=0)
        a.E('iron', 0, -10, 6.4, 6.4, vol=3)
def it_great(a):
    with a.at(-5, 5, 42): a.L('leath', 3.4, 0, 9, 0, -2, vol=1); a.P('steel', -4.4, -3, 4.4, -3, 4.4, -15, 0, -21, -4.4, -15, vol=1); a.l('steel', 1, 1.4, 0, -5, 0, -15); a.l('white', 4, 1.2, -2.8, -4, -2.8, -14); a.L('gold', 3.4, -9, -2.6, 9, -2.6, vol=1); a.gem('ruby', 0, -2.6, 2); a.E('gold', 0, 10, 2.6, 2.6, vol=1)
def it_quilt(a):
    a.S('linen', -5, -11, 5, -11, 12, -8, 13, 1, 8, 2, 9, 12, -9, 12, -8, 2, -13, 1, -12, -8, vol=4); a.S('coal', -3.6, -12, 3.6, -12, 0, -7, vol=0)
    for q in ((-6, -8, 7, 5), (-7, -1, 6, 11), (6, -8, -7, 5), (7, -1, -6, 11)): a.l('linen', 1, 1.2, *q)
    a.L('leath', 3, -8, 5, 8, 5, vol=1)
def it_tower(a):
    a.S('blue', -9, -12, 0, -14, 9, -12, 9, 11, 0, 13, -9, 11, vol=3)
    for y in (-11, 10): a.L('iron', 2.6, -9, y, 9, y, vol=1)
    a.L('iron', 2.4, 0, -12, 0, 12, vol=1); a.E('gold', 0, -.6, 4, 4, vol=2)
def it_plate(a):
    a.S('coal', -4, -10, 4, -10, 3, -5, -3, -5, vol=0)
    a.S('steel', -6, -11, -2, -8, 2, -8, 6, -11, 11, -7, 8, 1, 7, 7, 0, 9, -7, 7, -8, 1, -11, -7, vol=4); a.l('steel', 1, 1.2, 0, -7, 0, 6); a.l('steel', 1, 1.4, -7, 1, -3, 3, 0, 1, 3, 3, 7, 1)
    a.P('steel', -7, 7, 0, 9, 7, 7, 10, 13, -10, 13, vol=2); a.L('gold', 2.2, -7, 7, 0, 9, 7, 7, vol=0); a.l('white', 4, 1.6, -6, -7, -6, -2)
def it_clover(a):
    a.L('green', 2.4, 0, 0, 2, 7, 5, 12, vol=1)
    for q in range(4): x, y = d(45 + 90 * q); a.S('lime', x, y - 2, x * 4 - y * 5, y * 4 + x * 5 - 2, x * 10 - y * 3.4, y * 10 + x * 3.4 - 2, x * 8, y * 8 - 2, x * 10 + y * 3.4, y * 10 - x * 3.4 - 2, x * 4 + y * 5, y * 4 - x * 5 - 2, vol=2)
    a.E('gold', 0, -2, 1.8, 1.8, vol=1)
def it_amulet(a):
    a.L('leath', 1.8, -9, -12, -7, -5, 0, -2, 7, -5, 9, -12, vol=0); a.S('grey', -7, 0, 0, -4, 7, 0, 7, 8, 0, 13, -7, 8, vol=3); a.l('aqua', 3, 1.8, 0, 0, 0, 9); a.l('aqua', 3, 1.8, 0, 1, 4, 4, 0, 6); a.l('aqua', 4, 1, 0, 1, 0, 4)
def it_horn(a):
    a.S('bone', -12, -9, -4, -11, 1, -4, 6, 3, 13, 5, 12, 8, 3, 9, -6, 4, vol=4); a.E('coal', -8.4, -9.6, 4.6, 2.6, vol=0); a.L('gold', 2.6, -11, -5, -2, -8, vol=1); a.L('gold', 2.6, 6, 9, 7, 3, vol=1); a.L('leath', 1.8, -6, 4, -4, 12, 6, 12, 8, 9, vol=0)
def it_plume(a):
    a.L('gold', 2, -9, 12, 3, -4, vol=0); a.S('flame', -7, 8, -9, 0, -4, -8, 5, -14, 11, -13, 10, -5, 4, 3, -3, 8, vol=3); a.l('gold', 3, 1.4, -6, 8, 7, -9)
    a.E('red', 6, -8, 4, 4, vol=1); a.E('gold', 6, -8, 2, 2, vol=1); [a.l('red', 2, 1.2, *q) for q in ((-7, 3, -3, 3), (-4, -3, 0, -2), (0, 5, -2, 2))]
# вещи со своей силой: у каждой яркая примета того, что она делает
def blade(a, mat, w=3.6, top=-18, grip='leath', guard='dgold', shine=4):
    a.L(grip, 3.6, 0, 8, 0, -1, vol=1); a.P(mat, -w, -3, w, -3, w * .9, top + 6, 0, top, -w * .9, top + 6, vol=1); a.l(mat, shine, 1.2, -w * .4, -4, -w * .4, top + 7); a.L(guard, 3.2, -6.6, -2.4, 6.6, -2.4, vol=1); a.E(guard, 0, 9, 2.4, 2.4, vol=1)
def flames(a, x, y, k=1.):
    a.S('flame', x - 4 * k, y, x - 5 * k, y - 5 * k, x - 1 * k, y - 8 * k, x, y - 13 * k, x + 3 * k, y - 7 * k, x + 5 * k, y - 4 * k, x + 4 * k, y, vol=3); a.S('gold', x - 1.8 * k, y, x - 1.6 * k, y - 3 * k, x + .4 * k, y - 7 * k, x + 2 * k, y - 3 * k, x + 1.6 * k, y, vol=0, ink=False)
def drop(a, mat, x, y, k=1.): a.S(mat, x, y - 4 * k, x + 2.6 * k, y, x + 1.6 * k, y + 2.6 * k, x - 1.6 * k, y + 2.6 * k, x - 2.6 * k, y, vol=2)
def flake(a, x, y, r):
    for q in range(0, 180, 60): u, v = d(q); a.L('ice', 1.8, x - u * r, y - v * r, x + u * r, y + v * r, vol=0)
    a.E('white', x, y, 1.5, 1.5, vol=0, ink=False)
def heart_(a, mat, x, y, k): a.S(mat, x, y + 8 * k, x - 8 * k, y, x - 7.4 * k, y - 5 * k, x - 3.4 * k, y - 6.4 * k, x, y - 3 * k, x + 3.4 * k, y - 6.4 * k, x + 7.4 * k, y - 5 * k, x + 8 * k, y, vol=4)
def cord(a): a.L('leath', 1.8, -9, -12, -7, -6, 0, -3, 7, -6, 9, -12, vol=0)
def skull_(a, x, y, k, mat='bone', eye='red'):
    a.S(mat, x - 7 * k, y + 1 * k, x - 6.4 * k, y - 6 * k, x, y - 9 * k, x + 6.4 * k, y - 6 * k, x + 7 * k, y + 1 * k, x + 4 * k, y + 4 * k, x + 3.6 * k, y + 8 * k, x - 3.6 * k, y + 8 * k, x - 4 * k, y + 4 * k, vol=3)
    for q in (-1, 1): a.E('coal', x + q * 3 * k, y - .5 * k, 2.2 * k, 2.4 * k, vol=0, ink=False); a.E(eye, x + q * 3 * k, y - .3 * k, 1 * k, 1 * k, vol=0, ink=False)
    [a.l('coal', 1, 1, x + q * k, y + 5 * k, x + q * k, y + 8 * k) for q in (-1.6, 0, 1.6)]
def it_venom(a):
    with a.at(-4, 6, 42): blade(a, 'steel', 3.4); a.P('lime', 0, -5, 3, -6, 2.8, -13, 0, -17.6, vol=0, ink=False)
    drop(a, 'lime', -8, -8); drop(a, 'lime', -11, 1, .7)
def it_stiletto(a):
    with a.at(-5, 6, 42): a.L('coal', 3.4, 0, 8, 0, 0, vol=1); a.P('white', -2, -2, 2, -2, 0, -20, vol=1); a.l('steel', 1, 1.2, .8, -4, .2, -16); a.L('steel', 2.6, -5, -1.4, 5, -1.4, vol=1); a.gem('aqua', 0, 8.6, 3)
    a.l('white', 4, 1.6, 7, 5, 11, 5); a.l('white', 4, 1.6, 9, 3, 9, 7)
def it_silver(a):
    with a.at(-5, 6, 42): blade(a, 'white', 4, -19, 'blue', 'steel'); a.l('aqua', 3, 1.4, 1, -5, 1, -12)
    for x, y, r in ((-7, -9, 3.6), (10, 3, 2.6)): a.L('white', 1.6, x - r, y, x + r, y, vol=0); a.L('white', 1.6, x, y - r, x, y + r, vol=0)
def it_fell(a):
    with a.at(-2, 2, 42): a.L('wood', 3, 0, 15, 0, -4, vol=1); a.S('bone', -5, -4, -6, -9, -2, -9, 0, -19, 2, -9, 6, -9, 5, -4, 0, -1, vol=3); a.l('bone', 1, 1.2, 0, -4, 0, -15); a.L('green', 4, -2.6, 0, 2.6, 0, vol=1); a.S('green', -2, 1, -6, 6, -4, 8, 0, 3, vol=1)
def it_frost(a):
    with a.at(-3, 6, 34): a.L('wood', 3.2, 0, 9, 0, -14, vol=1); a.S('ice', 1, -14, 8, -18, 13, -11, 11, -4, 6, -3, 1, -6, vol=3); a.S('ice', -1, -13, -6, -15, -8, -10, -5, -6, -1, -7, vol=2); a.l('white', 4, 1.4, 9, -15, 11, -9, 9, -5)
    flake(a, -7, -7, 4.6)
def it_vamp(a):
    with a.at(-5, 6, 42):
        a.L('coal', 3.4, 0, 8, 0, -1, vol=1); a.P('ruby', -3.6, -3, 3.6, -3, 4.6, -8, 3, -11, 3.4, -15, 0, -20, -3.4, -15, -3, -11, -4.6, -8, vol=2); a.l('coal', 1, 1.4, 0, -4, 0, -15)
        a.S('coal', 0, -1, -8, -6, -7, -1, -4, 1, 0, 0, 4, 1, 7, -1, 8, -6, vol=1); a.gem('ruby', 0, 9, 3)
    drop(a, 'red', 10, 6)
def it_flame(a):
    flames(a, 5, -1, 1.1)
    with a.at(-5, 6, 42): blade(a, 'flame', 3.8, -19, 'leath', 'gold'); a.l('gold', 4, 1.8, 0, -4, 0, -14)
def it_thunder(a):
    with a.at(-3, 6, 34): a.L('leath', 3.6, 0, 9, 0, -8, vol=1); a.R('steel', -9, -18, 18, 11, vol=3); a.R('gold', -9, -18, 3.4, 11, vol=1); a.R('gold', 5.6, -18, 3.4, 11, vol=1); a.P('aqua', 1, -17, -3, -12, 0, -12, -1, -8, 3, -13, 0, -13, vol=0)
    a.P('gold', -8, -13, -12, -5, -9, -5, -11, 2, -5, -7, -8, -7, -5, -13, vol=0)
def it_jacket(a):
    a.S('green', -5, -11, 5, -11, 12, -8, 13, 1, 8, 2, 9, 12, -9, 12, -8, 2, -13, 1, -12, -8, vol=4); a.P('coal', -3.6, -12, 3.6, -12, 0, -4, vol=0); a.l('green', 0, 1.4, 0, -4, 0, 11); a.L('leath', 3, -8, 4, 8, 4, vol=1); a.E('gold', 0, 4, 2, 2, vol=1)
    [a.S('dfur', x, -10, x - 5, -7, x - 3, -4, x + 3, -6, vol=1) for x in (-7, 9)]
def it_robe(a):
    a.S('linen', -5, -11, 5, -11, 13, -5, 13, 4, 8, 3, 11, 13, -11, 13, -8, 3, -13, 4, -13, -5, vol=4); a.P('coal', -3, -12, 3, -12, 0, -7, vol=0); a.R('green', -2, -4, 4, 12, vol=1); a.R('green', -6, 0, 12, 4, vol=1); a.L('gold', 1.8, -10, 12, 10, 12, vol=0)
def it_mirror(a):
    a.E('gold', 0, 0, 12.4, 12.4, vol=2); a.E('ice', 0, 0, 9.4, 9.4, vol=2); a.P('white', -6, 2, 2, -8, 5, -7, -4, 6, vol=0, ink=False); a.P('white', 1, 6, 7, -2, 8, 0, 3, 7, vol=0, ink=False)
    for q in range(0, 360, 90): u, v = d(q); a.gem('aqua', u * 11, v * 11, 2.6)
def it_shadow(a):
    a.S('coal', -5, -8, 5, -8, 10, -3, 13, 12, 7, 9, 4, 14, 0, 10, -5, 14, -7, 9, -13, 12, -10, -3, vol=4); [a.l('viol', 2, 1.4, *q) for q in ((-6, -1, -8, 9), (6, -1, 8, 9), (0, 1, 0, 9))]; a.S('coal', -7, -4, -6, -10, 1, -15, 6, -10, 7, -4, 0, -1, vol=4)
    a.S(K3, -3.8, -4, -3, -8, 0, -9.6, 3, -8, 3.8, -4, 0, -3, vol=0); [a.E('viol', x, -6, 1.2, 1, vol=0, ink=False) for x in (-1.8, 1.8)]
def it_spikes(a):
    for x, y, u, v in ((-10, -7, -14, -14), (10, -7, 14, -14), (-8, 3, -14, 4), (8, 3, 14, 4), (-4, -9, -5, -15), (4, -9, 5, -15)): a.P('white', x - 2, y + 2, u, v, x + 2, y + 1, vol=0)
    a.S('iron', -6, -10, -2, -7, 2, -7, 6, -10, 12, -7, 9, 1, 8, 11, -8, 11, -9, 1, -12, -7, vol=4); [a.P('steel', x - 2, y + 1.6, x, y - 3.4, x + 2, y + 1.6, vol=0) for x, y in ((-4, 0), (4, 0), (0, 5))]; a.L('red', 2, -8, 10, 8, 10, vol=0)
def it_guard(a):
    a.S('gold', -11, -12, 0, -14, 11, -12, 11, 2, 7, 9, 0, 14, -7, 9, -11, 2, vol=2); a.S('blue', -8.4, -9.6, 0, -11, 8.4, -9.6, 8.4, 1, 5, 7, 0, 10.6, -5, 7, -8.4, 1, vol=3); a.S('white', -4, -5, 0, -7, 4, -5, 4, 0, 0, 5, -4, 0, vol=2); a.E('gold', 0, -2, 1.8, 1.8, vol=0)
def it_scales(a):
    a.S('red', -6, -11, -2, -8, 2, -8, 6, -11, 12, -7, 9, 1, 8, 12, -8, 12, -9, 1, -12, -7, vol=4)
    for j, y in enumerate((-4, 0, 4, 8)): [a.S('flame', x - 2.4, y - 2, x + 2.4, y - 2, x, y + 2.6, vol=1) for x in ([-4.6, 0, 4.6] if j % 2 else [-2.3, 2.3])]
    a.L('gold', 2, -5, -9, 0, -7, 5, -9, vol=0)
def it_purse(a):
    a.S('leath', -4, -6, 4, -6, 11, 4, 9, 12, -9, 12, -11, 4, vol=5); a.S('leath', -6, -12, -2, -10, 0, -13, 2, -10, 6, -12, 4, -6, -4, -6, vol=2); a.L('gold', 2.4, -4.6, -6, 4.6, -6, vol=1); a.E('gold', 0, 4, 4.4, 4.4, vol=2); a.l('gold', 0, 1.2, 0, 2, 0, 6); a.E('gold', 10, 11, 3.4, 3, vol=1); a.E('gold', -11, 12, 3, 2.6, vol=1)
def it_badge(a):
    a.P('red', -6, -13, 6, -13, 4, 0, -4, 0, vol=1); a.P('gold', -1.6, -13, 1.6, -13, 1.4, 0, -1.4, 0, vol=0, ink=False)
    pts = [c for q in range(10) for c in (d(q * 36 - 90)[0] * (9.6 if q % 2 == 0 else 5), 5 + d(q * 36 - 90)[1] * (9.6 if q % 2 == 0 else 5))]; a.P('gold', *pts, vol=2); a.E('ruby', 0, 5, 2.6, 2.6, vol=1)
def it_rage(a): cord(a); skull_(a, 0, 4, 1.05); a.P('red', -7, -2, -4, -4, -5, 2, vol=0, ink=False); a.P('red', 7, -2, 4, -4, 5, 2, vol=0, ink=False)
def it_mark(a):
    a.E('red', 0, 1, 12, 12, vol=3); a.E('ruby', 0, 1, 8.6, 8.6, vol=1)
    for s in (-1, 1):
        with a.at(0, 1, 40 * s): a.L('gold', 2, 0, 7, 0, -5, vol=0); a.L('gold', 1.8, -2.6, 3.4, 2.6, 3.4, vol=0)
def it_eagle(a):
    a.S('white', -13, 0, -6, -7, 0, -9, 7, -7, 13, 0, 6, 7, 0, 8, -6, 7, vol=3); a.E('gold', 0, 0, 6.4, 6.8, vol=2); a.E('coal', 0, 0, 3, 4, vol=0); a.E('white', -1.4, -2, 1.2, 1.2, vol=0, ink=False); a.L('brown', 2.6, -13, -4, -5, -11, 6, -11, 13, -5, vol=1)
def it_troll(a):
    heart_(a, 'green', 0, 2, 1.4); [a.l('lime', 3, 1.6, *q) for q in ((-3, -4, -5, 1, -2, 5), (4, -4, 5, 1))]; a.L('red', 3, -2, -7, -4, -13, vol=1); a.L('red', 3, 3, -7, 5, -12, vol=1); a.l('red', 3, 1.4, 0, 0, 2, 4, 0, 8)
def it_phoenix(a):
    a.S('grey', -12, 10, -6, 4, 0, 6, 6, 4, 12, 10, 8, 13, -8, 13, vol=3); a.S('flame', -2, 7, -12, 0, -13, -9, -6, -5, -3, -8, 0, -14, 3, -8, 6, -5, 13, -9, 12, 0, 2, 7, vol=3); a.S('gold', -1, 5, -6, 0, -2, -3, 0, -9, 2, -3, 6, 0, 1, 5, vol=1, ink=False); a.E('white', 0, -5, 1.4, 1.4, vol=0, ink=False)
# звери
def it_b_claws(a):
    a.S('leath', -11, 4, -9, -2, 9, -2, 11, 4, 8, 12, -8, 12, vol=4); a.L('iron', 3, -9, 1, 9, 1, vol=1)
    for x in (-8, -2.8, 2.8, 8): a.S('steel', x - 2.4, 0, x + 2.2, 0, x + 2.6, -7, x - .6, -14, x - .4, -7, vol=1)
def it_b_tusk(a):
    a.S('bone', -11, 11, -13, 2, -7, -8, 6, -14, 0, -5, -1, 2, -3, 9, vol=4); a.L('iron', 3.4, -13, 5, -2, 8, vol=1); a.L('iron', 3, -10, -4, -1, 0, vol=1); a.P('white', 6, 2, 13, -1, 9, 3, 14, 6, 8, 6, 9, 12, 5, 7, vol=0)
def it_b_venom(a):
    a.S('red', -11, -8, 0, -12, 11, -8, 9, -2, 0, -4, -9, -2, vol=2)
    for s in (-1, 1): a.S('bone', s * 9, -5, s * 3, -5, s * 3.4, 1, s * 6, 10, s * 8.6, 2, vol=3); drop(a, 'lime', s * 6, 12, .8)
    a.P('bone', -2, -4.6, 2, -4.6, 0, 0, vol=0)
def it_b_blood(a): cord(a); a.S('bone', -4.4, -3, 4.4, -3, 4, 5, -2, 14, -4, 6, vol=3); a.S('red', -3.4, 4, 3.6, 3.4, 2.6, 7, -2, 14, -3.4, 8, vol=1, ink=False); a.L('iron', 3.4, -4.4, -3, 4.4, -3, vol=1); drop(a, 'red', 8, 7)
def it_b_barding(a):
    a.S('leath', -13, -6, -4, -10, 6, -9, 13, -5, 13, 9, 7, 7, 3, 11, -4, 8, -8, 11, -13, 8, vol=4); a.S('brown', -5, -11, 5, -11, 6, -4, -6, -4, vol=2); [a.l('gold', 3, 1.2, x, 2, x + 2, 2) for x in range(-10, 11, 4)]; a.L('gold', 1.8, -13, 7, -8, 10, -4, 7, 3, 10, 7, 6, 13, 8, vol=0)
def it_b_plates(a):
    for i, x in enumerate((8, 3, -2, -7)): a.S('steel', x - 5, -8 - i % 2, x + 4, -9, x + 6, 0, x + 3, 9, x - 4, 9, x - 3, 0, vol=3); a.E('gold', x + 1, -5, 1, 1, vol=0, ink=False)
    a.L('leath', 2, -11, 9, 11, 9, vol=0)
def it_b_spikes(a):
    for x, k in ((-9, .8), (-3, 1.1), (3, 1.1), (9, .8)): a.P('white', x - 3, 2, x, 2 - 15 * k, x + 3, 2, vol=1)
    a.S('iron', -13, 3, -8, -1, 8, -1, 13, 3, 11, 9, -11, 9, vol=3); a.L('red', 2, -11, 5, 11, 5, vol=0)
def it_b_hide(a):
    a.S('brown', -5, -5, -13, -8, -14, -2, -8, 2, -9, 8, -13, 12, -6, 12, 0, 10, 6, 12, 13, 12, 9, 8, 8, 2, 14, -2, 13, -8, 5, -5, vol=5); a.S('brown', -5, -5, -6, -11, -3, -10, 3, -10, 6, -11, 5, -5, 0, 0, vol=3); [a.E('gold', x, -7, 1, 1, vol=0, ink=False) for x in (-2, 2)]; a.E('coal', 0, -3, 1.4, 1, vol=0, ink=False); a.l('lime', 3, 1.8, -3, 5, 3, 5); a.l('lime', 3, 1.8, 0, 2, 0, 8)
def it_b_collar(a):
    ring(a, 0, -1, 11, 8, 'red', 2, 4.4)
    for q in (20, 55, 125, 160): u, v = d(q); a.P('steel', u * 10 - 2, v * 7 - 1, u * 14, v * 11 + 1, u * 10 + 2, v * 7 - 1, vol=0)
    a.E('gold', 0, 9, 4.6, 4.6, vol=2); a.l('gold', 0, 1.2, 0, 7, 0, 11)
def it_b_bell(a):
    a.L('leath', 2.4, -9, -12, 0, -8, 9, -12, vol=0); a.S('gold', -3, -9, 3, -9, 8, 0, 9, 7, -9, 7, -8, 0, vol=4); a.L('gold', 3, -10, 7, 10, 7, vol=1); a.E('iron', 0, 10.6, 3, 2.6, vol=1); a.l('white', 4, 1.6, -4, -4, -5, 3)
def it_b_paw(a):
    cord(a); a.S('ginger', -6, -3, 6, -3, 8, 5, 5, 11, -5, 11, -8, 5, vol=4); [a.P('white', x - 1.4, 9, x + 1.4, 9, x, 14, vol=0) for x in (-5, 0, 5)]; [a.l('brown', 1, 1.4, x, 0, x, 3) for x in (-4, 0, 4)]; a.L('gold', 3, -6, -3, 6, -3, vol=1)
def it_b_moon(a): cord(a); a.E('navy', 0, 5, 9.6, 9.6, vol=2); a.S('white', 2, -2, -4, 0, -6, 5, -4, 10, 2, 12, -1, 9, -2, 5, -1, 1, vol=1); a.E('white', 5, 3, 1.2, 1.2, vol=0); a.E('white', 4, 8, 1, 1, vol=0)
# духи
def it_g_chain(a):
    for i in range(4): x, y = -10 + i * 6.4, -10 + i * 6; a.L('iron', 2.4, *[c for q in range(0, 361, 30) for c in (x + d(q)[0] * 4.2, y + d(q)[1] * 3)], vol=1)
    a.E('coal', 11, 11, 3, 3, vol=1); [a.l('aqua', 3, 1.6, *q) for q in ((-12, 2, -9, 5), (3, -9, 6, -7))]
def it_g_frost(a):
    a.S('grey', -9, 12, -9, -5, -5, -11, 0, -13, 5, -11, 9, -5, 9, 12, vol=3); a.L('ice', 2, 0, -8, 0, 0, vol=0); a.L('ice', 2, -3, -5, 3, -5, vol=0); [a.P('ice', x - 2.4, 12, x, 12 - h, x + 2.4, 12, vol=1) for x, h in ((-10, 9), (-5, 6), (5, 7), (10, 11))]
def it_g_grief(a):
    a.S('viol', -10, -8, 10, -8, 8, 0, 3, 4, -3, 4, -8, 0, vol=3); a.E('aqua', 0, -8, 9.6, 3, vol=1); a.L('viol', 3.4, 0, 4, 0, 9, vol=1); a.S('viol', -7, 13, -5, 10, 5, 10, 7, 13, vol=1); a.S('aqua', -4, -8, -6, -12, -2, -11, 0, -15, 2, -11, 5, -13, 4, -8, vol=1, ink=False); a.gem('aqua', 0, -1, 3)
def it_g_shroud(a):
    a.S('white', -5, -12, 5, -12, 9, -4, 11, 8, 8, 13, 5, 9, 2, 14, -2, 10, -5, 14, -8, 9, -11, 12, -9, -4, vol=5); [a.l('grey', 2, 1.4, *q) for q in ((-5, -2, -7, 8), (5, -2, 7, 8), (0, 2, 0, 9))]; [a.E('coal', x, -5, 1.8, 2.4, vol=0, ink=False) for x in (-3, 3)]
def it_g_veil(a):
    for i, (y, w) in enumerate(((-9, 7), (-3, 11), (3, 12), (9, 8))): a.L('aqua' if i % 2 else 'white', 4.6, -w, y, -w / 3, y - 2.6, w / 3, y + 2, w, y - 1, vol=2)
    a.gem('viol', 0, 0, 4)
def it_g_seal(a):
    a.E('viol', 0, 0, 12, 12, vol=3); ring(a, 0, 0, 8.6, 8.6, 'gold', 2, 1.8); a.L('gold', 2, 0, -6, 0, 6, vol=0); a.L('gold', 2, -4, -2, 4, -2, vol=0); a.L('gold', 1.6, -4, 5, 0, 2, 4, 5, vol=0)
def it_g_lamp(a):
    ring(a, 0, -11, 4, 3.4, 'iron', 2, 1.8); a.P('iron', -6, -8, 6, -8, 8, -4, -8, -4, vol=1); a.R('aqua', -6, -4, 12, 12, vol=3); a.E('white', 0, 2, 3, 4, vol=0, ink=False); [a.L('iron', 1.8, x, -4, x, 8, vol=0) for x in (-6.4, 6.4)]; a.R('iron', -8, 8, 16, 4, vol=1)
def it_g_candle(a):
    a.S('linen', -4, -3, 4, -3, 5, 10, -5, 10, vol=3); a.L('linen', 2, 4, 0, 5, 5, vol=1); a.S('aqua', -3, -4, -3.6, -8, 0, -15, 3.6, -8, 3, -4, vol=2); a.E('white', 0, -6.6, 1.4, 2, vol=0, ink=False); a.S('iron', -10, 9, 10, 9, 7, 13, -7, 13, vol=2)
def it_g_glass(a):
    a.S('viol', -9, -6, 0, -14, 9, -6, 8, 5, 0, 9, -8, 5, vol=2); a.S('ice', -6, -5, 0, -11, 6, -5, 5.4, 3.6, 0, 6, -5.4, 3.6, vol=1); a.l('coal', 0, 1.2, -4, -7, 0, -2, -2, 1, 2, 5); a.l('coal', 0, 1.2, 0, -2, 5, -4); a.L('viol', 3.4, 0, 9, 0, 14, vol=1)
# машины
def it_m_stone(a):
    for x, y, r in ((-6, 6, 7), (7, 6, 6.6), (0, -5, 7.4)): a.E('iron', x, y, r, r, vol=4); a.L('steel', 1.8, x - r * .9, y, x, y + r * .25, x + r * .9, y, vol=0); a.E('white', x - r * .4, y - r * .45, 1.2, 1, vol=0, ink=False)
def it_m_pitch(a):
    flames(a, 0, -5, .9); a.S('brown', -5, -5, 5, -5, 11, 3, 8, 12, -8, 12, -11, 3, vol=5); a.L('leath', 3, -6, -5, 6, -5, vol=1); a.S('coal', 1, -4, 6, -3, 7, 4, 5, 7, 4, 2, vol=0, ink=False)
def it_m_plates(a):
    a.R('wood', -12, -11, 24, 23, vol=2); [a.l('wood', 1, 1.4, -12, y, 12, y) for y in (-3, 4)]
    a.P('iron', -12, -11, 0, -11, -12, 4, vol=2); a.P('iron', 12, 12, 0, 12, 12, -3, vol=2); a.L('iron', 3.4, -11, 11, 11, -10, vol=1); [a.E('steel', x, y, 1.4, 1.4, vol=0) for x, y in ((-9, -8), (9, 9), (-9, 9), (9, -8), (0, 0))]
def it_m_gear(a):
    for q in range(0, 360, 45): u, v = d(q); a.P('dgold', u * 7 - v * 2.6, v * 7 + u * 2.6, u * 12.4 - v * 1.8, v * 12.4 + u * 1.8, u * 12.4 + v * 1.8, v * 12.4 - u * 1.8, u * 7 + v * 2.6, v * 7 - u * 2.6, vol=0)
    a.E('gold', 0, 0, 8.6, 8.6, vol=3); a.E('coal', 0, 0, 3.4, 3.4, vol=0); a.E('steel', 0, 0, 1.8, 1.8, vol=0)
ITEMS = {k: v for k, v in globals().items() if k.startswith('it_')}


if __name__ == '__main__':
    import ui
    from PIL import Image
    L = [ui.icon(f) for f in ITEMS.values()]; N = 12; S = Image.new('RGBA', (N * 98, (len(L) + N - 1) // N * 100), (58, 46, 64, 255))
    for i, q in enumerate(map(Image.fromarray, L)): S.alpha_composite(q.resize((q.width * 3, q.height * 3), 0), (i % N * 98 + 4, i // N * 100 + 4))
    S.save(sys.argv[1])
