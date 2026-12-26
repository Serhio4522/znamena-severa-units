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
ITEMS = {k: v for k, v in globals().items() if k.startswith('it_')}


if __name__ == '__main__':
    import ui
    from PIL import Image
    S = Image.new('RGBA', (1160, 560), (58, 46, 64, 255)); x = 10
    for n, f in POTIONS.items():
        q = Image.fromarray(big(f)); print(n, q.size); q4 = q.resize((q.width * 4, q.height * 4), 0); S.alpha_composite(q4, (x, 10)); S.alpha_composite(q, (x, 250)); h = q.resize((q.width * 3 // 4, q.height * 3 // 4), Image.BOX); S.alpha_composite(h, (x + 70, 260)); x += 262
    x = 10
    for n, f in ITEMS.items(): q = Image.fromarray(ui.icon(f)); S.alpha_composite(q.resize((q.width * 3, q.height * 3), 0), (x, 330)); S.alpha_composite(q, (x, 440)); x += 98
    x = 10
    for n in [k for k in ui.I if k.startswith('it_') and k not in ITEMS]: q = Image.fromarray(ui.icon(ui.I[n])); S.alpha_composite(q, (x, 500)); x += 50
    S.save(sys.argv[1])
