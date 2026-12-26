"""Пиксельные кнопки, рамки, вкладки и значки. python -B ui.py -> ../art/ui.png, ../data/ui.json"""
import sys, json, math
from pathlib import Path
import numpy as np
from PIL import Image
HERE = Path(__file__).resolve().parent; sys.path.insert(0, str(HERE))
sys.path.insert(0, str(HERE.parent.parent / 'znamena-severa-units' / 'art' / 'folk'))
import folk, pix
from folk import *
from kit import Art, OX, OY, N, M, INK, d, ramp
from units import crown, feather, clover, dice, pouch, scalepan
OUT = HERE.parent; P = {}; R = np.random.default_rng(7); K3 = (16, 14, 32)
WOOD = [(58, 31, 42), (84, 46, 42), (112, 66, 44), (142, 88, 52), (172, 114, 66), (208, 152, 92)]
DARK = [(26, 20, 38), (40, 30, 48), (54, 42, 58), (70, 56, 68), (90, 74, 82), (120, 102, 104)]
STONE = [(34, 38, 60), (58, 64, 88), (84, 92, 116), (112, 122, 146), (146, 158, 178), (192, 204, 216)]
PAPER = [(134, 104, 92), (178, 142, 108), (214, 184, 140), (232, 208, 164), (242, 224, 186), (252, 242, 214)]
RED = [(60, 18, 48), (110, 26, 54), (158, 38, 56), (196, 54, 62), (228, 92, 80), (255, 150, 120)]
GOLD = [(84, 40, 34), (138, 76, 36), (190, 120, 42), (232, 166, 58), (255, 212, 100), (255, 244, 190)]
BLUE = [(22, 28, 66), (32, 48, 100), (42, 74, 146), (58, 106, 190), (98, 156, 230), (170, 214, 250)]
GREEN = [(16, 42, 48), (26, 70, 60), (40, 104, 70), (62, 140, 78), (110, 182, 92), (180, 226, 130)]
IRON = [(28, 32, 54), (56, 64, 92), (92, 104, 136), (140, 156, 184), (200, 214, 230), (240, 246, 252)]


def box(w, h, c=(0, 0, 0, 0)): a = np.zeros((h, w, 4), np.uint8); a[:] = c; return a
def put(a, x, y, c): a[y, x] = (*c, 255)
def rect(a, x, y, w, h, c): a[y:y + h, x:x + w] = (*c, 255)
def cut(a, n=1):
    """срезанные уголки"""
    for i in range(n):
        for j in range(n - i):
            for y, x in ((i, j), (i, -1 - j), (-1 - i, j), (-1 - i, -1 - j)): a[y, x] = 0


def plank(a, x, y, w, h, C, seed):
    """доска: волокна, сучки, блик сверху, тень снизу"""
    r = np.random.default_rng(seed); rect(a, x, y, w, h, C[3]); rect(a, x, y, w, 1, C[5]); rect(a, x, y + 1, w, 1, C[4]); rect(a, x, y + h - 1, w, 1, C[1]); rect(a, x, y + h - 2, w, 1, C[2])
    for _ in range(max(2, w * h // 60)):
        q = r.integers(y + 2, max(y + 3, y + h - 2)); s = r.integers(x, x + w - 4); l = r.integers(4, 14); rect(a, s, q, min(l, x + w - s), 1, C[2] if r.random() < .6 else C[4])


def nail(a, x, y): rect(a, x, y, 3, 3, IRON[1]); put(a, x, y, IRON[4]); put(a, x + 1, y, IRON[3]); put(a, x, y + 1, IRON[3]); put(a, x + 2, y + 2, IRON[0])


def button(C, corner=None, down=False, planks=2, seed=1):
    w, h = 48, 30; a = box(w, h); y0 = 2 if down else 0; H = h - 3; rect(a, 0, y0, w, h - y0, K3); a[:, :][0:0] = 0
    if not down: rect(a, 1, H, w - 2, 2, C[0])                                  # торец: кнопка выпуклая
    top = 1 + y0; q = H - 2; ph = q // planks
    for i in range(planks): plank(a, 1, top + i * ph, w - 2, ph if i < planks - 1 else q - ph * (planks - 1), C if not down else [C[0], *C[:5]], seed + i)
    if corner:
        for sx in (0, 1):
            for sy in (0, 1):
                x = 1 if not sx else w - 8; y = top if not sy else top + q - 7
                for j in range(7):
                    for i in range(7):
                        u = i if not sx else 6 - i; v = j if not sy else 6 - j
                        if u + v < 7: put(a, x + i, y + j, corner[3] if u + v < 2 else corner[2] if u + v < 5 else corner[1] if u + v < 6 else corner[0])
                nail(a, x + (1 if not sx else 3), y + (1 if not sy else 3))
    if down: a[:y0] = 0
    b = a[y0:]; cut(b, 2); return a


def panel(C, edge, inner=None, seed=5, t=5):
    """рамка с фоном"""
    n = 48; a = box(n, n); rect(a, 0, 0, n, n, K3); rect(a, 1, 1, n - 2, n - 2, edge[2]); rect(a, 1, 1, n - 2, 1, edge[4]); rect(a, 1, 1, 1, n - 2, edge[4]); rect(a, 1, n - 2, n - 2, 1, edge[1]); rect(a, n - 2, 1, 1, n - 2, edge[1]); rect(a, t - 1, t - 1, n - 2 * t + 2, n - 2 * t + 2, edge[0]); rect(a, t, t, n - 2 * t, n - 2 * t, C[3])
    r = np.random.default_rng(seed)
    for _ in range(70): x, y = r.integers(t, n - t - 2, 2); rect(a, x, y, r.integers(1, 3), 1, C[2] if r.random() < .5 else C[4])
    rect(a, t, t, n - 2 * t, 1, C[2]); rect(a, t, t, 1, n - 2 * t, C[2])
    for x in (0, n - 8):
        for y in (0, n - 8):
            rect(a, x, y, 8, 8, K3); rect(a, x + 1, y + 1, 6, 6, (inner or GOLD)[2]); rect(a, x + 1, y + 1, 6, 1, (inner or GOLD)[4]); rect(a, x + 1, y + 1, 1, 6, (inner or GOLD)[4]); rect(a, x + 3, y + 3, 2, 2, (inner or GOLD)[5]); put(a, x + 5, y + 5, (inner or GOLD)[1])
    return a


def paper(seed=3):
    """пергамент с рваным краем"""
    n = 64; a = box(n, n); r = np.random.default_rng(seed)
    for y in range(n):
        for x in range(n):
            e = min(x, y, n - 1 - x, n - 1 - y); j = (hash((x // 3, y // 3, seed)) % 3 == 0) * 1
            if e < j: continue
            a[y, x] = (*(K3 if e == j else PAPER[1] if e == j + 1 else PAPER[2] if e < 5 else PAPER[4]), 255)
    for _ in range(60): x, y = r.integers(6, n - 9, 2); rect(a, x, y, r.integers(1, 4), 1, PAPER[3])
    return a


def tab(C, on):
    """вкладка: суконный вымпел на перекладине"""
    w, h = 40, 34; a = box(w, h); q = h - 1 if on else h - 6
    for x in range(2, w - 2):
        z = q - 5 + round(abs(x - (w - 1) / 2) / ((w - 4) / 2) * 5) if on else q - 3
        rect(a, x, 3, 1, z - 3, C[3] if (x // 3) % 4 != 1 else C[2]); a[3:5, x] = (*C[1], 255); put(a, x, z - 2, GOLD[3]); put(a, x, z - 1, GOLD[2]); put(a, x, min(h - 1, z), K3)
        if x in (2, w - 3): rect(a, x, 3, 1, z - 3, K3)
        elif x in (3,): rect(a, x, 5, 1, z - 7, C[4])
    rect(a, 0, 0, w, 5, K3); rect(a, 1, 1, w - 2, 3, WOOD[3]); rect(a, 1, 1, w - 2, 1, WOOD[5]); rect(a, 1, 3, w - 2, 1, WOOD[1])
    if not on:
        m = a[..., 3] > 0; a[m, :3] = (a[m, :3] * .72).astype(np.uint8)
    return a


def slot(C, fill=DARK):
    n = 36; a = box(n, n); rect(a, 0, 0, n, n, K3); rect(a, 1, 1, n - 2, n - 2, C[3]); rect(a, 1, 1, n - 2, 1, C[5]); rect(a, 1, 1, 1, n - 2, C[4]); rect(a, 1, n - 2, n - 2, 1, C[1]); rect(a, n - 2, 1, 1, n - 2, C[1]); rect(a, 3, 3, n - 6, n - 6, K3); rect(a, 4, 4, n - 8, n - 8, fill[2]); rect(a, 4, 4, n - 8, 2, fill[1]); rect(a, 4, 4, 2, n - 8, fill[1])
    for k in range(4): x, y = ((1, 1), (n - 4, 1), (1, n - 4), (n - 4, n - 4))[k]; rect(a, x, y, 3, 3, C[4])
    cut(a, 1); return a


def beam():
    """балка сверху и снизу экрана"""
    a = box(48, 24); rect(a, 0, 0, 48, 24, K3); plank(a, 0, 1, 48, 10, WOOD, 11); plank(a, 0, 11, 48, 11, WOOD, 12); rect(a, 0, 21, 48, 1, WOOD[0]); return a


def bar(C):
    a = box(12, 8); rect(a, 0, 0, 12, 8, C[3]); rect(a, 0, 0, 12, 2, C[5]); rect(a, 0, 2, 12, 1, C[4]); rect(a, 0, 6, 12, 2, C[2]); return a
def barbox(): a = box(16, 12); rect(a, 0, 0, 16, 12, K3); rect(a, 1, 1, 14, 10, IRON[1]); rect(a, 1, 1, 14, 1, IRON[3]); rect(a, 2, 2, 12, 8, K3); cut(a, 1); return a


def hexa(kind):
    """клетка поля 62x54: h — полуширина на строке y"""
    a = box(62, 72); H = 72
    for y in range(H):
        q = y if y < 18 else H - 1 - y if y >= H - 18 else 18; w = 31 if q >= 18 else int(q * 31 / 18) + 1; e = 2 if kind != 'thick' else 4
        for x in range(31 - w, 31 + w):
            if kind == 'fill': a[y, x] = 255; continue
            q2 = y - e if y - e < 18 else 18; q2 = min(q2, H - 1 - y - e); wi = 0 if q2 < 0 else 31 if q2 >= 18 else int(q2 * 31 / 18) + 1; wi = min(wi, 31 - (e - 1))
            if not 31 - wi <= x < 31 + wi: a[y, x] = 255
    return a


def smallhex(C):
    n, h = 26, 28; a = box(n, h)
    for y in range(h):
        q = min(y, h - 1 - y); w = 13 if q >= 7 else int(q * 13 / 7) + 1
        for x in range(13 - w, 13 + w):
            q2 = min(y - 2, h - 3 - y); w2 = 0 if q2 < 0 else 11 if q2 >= 6 else int(q2 * 11 / 6) + 1; i = 13 - w2 <= x < 13 + w2; put(a, x, y, (C[4] if y < 8 else C[3] if y < 20 else C[2]) if i else K3)
    return a


# ---------------- значки, середина в (0, 0), до 28x28
I = {}
def ic(f): I[f.__name__[2:]] = f; return f
@ic
def i_continue(a):
    a.S('blue', -11, -9, 0, -12, 11, -9, 10, 3, 0, 13, -10, 3, vol=4); a.L('gold', 2.4, 0, -10, 0, 10, vol=0); a.L('gold', 2.4, -9, -2, 9, -2, vol=0)
    with a.at(3, 1, 42): sword(a, 'steel', 14, 2.4)
@ic
def i_new(a): a.L('wood', 3, -7, 13, -7, -12, vol=1); a.S('red', -6, -12, 11, -11, 8, -5, 12, 2, -6, 2, vol=3); a.gem('gold', 2, -5, 3); a.P('gold', -9.6, -12, -7, -17, -4.4, -12, vol=1); a.S('green', -13, 13, -7, 9, 4, 10, 10, 14, vol=2)
@ic
def i_creative(a):
    with a.at(-3, 4, 38): a.L('wood', 3.4, 0, 9, 0, -6, vol=1); a.R('gold', -7, -13, 14, 8, vol=3); a.gem('ruby', 0, -9, 2)
    a.star(10, -8, 'glow', 4); a.star(10, 7, 'aqua', 3); a.star(-10, -10, 'glow', 2)
@ic
def i_battle(a):
    for q in (-42, 42):
        with a.at(-q / 9, 7, q): sword(a, 'steel', 18, 2.4)
@ic
def i_settings(a):
    for q in range(0, 360, 45):
        with a.at(0, 0, q): a.R('steel', -3, -13, 6, 6, vol=1)
    a.E('steel', 0, 0, 9.4, 9.4, vol=4); a.E('coal', 0, 0, 3.8, 3.8, vol=0); a.E('gold', 0, 0, 1.6, 1.6, vol=0, ink=False)
@ic
def i_about(a): a.R('paper', -8, -10, 16, 20, vol=1); a.L('paper', 5, -10, -10, 10, -10, vol=2); a.L('paper', 5, -10, 10, 10, 10, vol=2); [a.l('leath', 1, 1.4, -5, y, 5 - (y == 4) * 4, y) for y in (-5, -2, 1, 4)]; a.E('ruby', 6, 6, 3, 3, vol=1)
@ic
def i_squad(a):
    for x, y, m, s in ((-8, -2, 'iron', .8), (8, -2, 'iron', .8), (0, 3, 'steel', 1.05)):
        with a.at(x, y, 0, s): a.S('skin', -5, -1, 5, -1, 4, 7, 0, 8, -4, 7, vol=1); a.S(m, -8, 6, -8, -4, -4, -9, 4, -9, 8, -4, 8, 6, 5, 6, 5, 0, -5, 0, -5, 6, vol=3); a.L('gold', 2, -7, -1, 7, -1, vol=0); a.P('gold', -1.4, -1, 1.4, -1, 1, 5, -1, 5, vol=0)
@ic
def i_camp(a): a.P('linen', 0, -12, 13, 9, -13, 9, vol=4); a.P('coal', 0, -4, 4, 9, -4, 9, vol=0); a.L('wood', 2, -2, -15, 13, 10, vol=0); a.L('wood', 2, 2, -15, -13, 10, vol=0); a.S('flame', 5, 12, 8, 3, 9, 7, 12, 4, 13, 12, vol=2)
@ic
def i_map(a): a.P('paper', -13, -9, -5, -12, -5, 9, -13, 12, vol=1); a.P('linen', -5, -12, 4, -9, 4, 12, -5, 9, vol=1); a.P('paper', 4, -9, 13, -12, 13, 9, 4, 12, vol=1); a.l('red', 2, 1.8, -10, 6, -6, 1, 0, 2, 5, -3); a.l('red', 2, 2, 7, -8, 11, -3); a.l('red', 2, 2, 11, -8, 7, -3); a.S('aqua', -11, -6, -7, -8, -6, -4, -10, -3, vol=0, ink=False)
@ic
def i_bag(a): a.S('leath', -10, -5, 10, -5, 12, 10, -12, 10, vol=4); a.S('brown', -11, -6, 0, -10, 11, -6, 9, 3, 0, 5, -9, 3, vol=3); a.R('gold', -2.4, 1, 5, 5, vol=1); a.L('leath', 2.6, -4, -9, -3, -13, 3, -13, 4, -9, vol=1)
@ic
def i_moon(a): a.S('glow', 3, -12, -8, -7, -10, 4, -2, 12, 9, 9, 1, 5, -2, -3, vol=3); a.star(9, -6, 'glow', 2); a.star(6, 1, 'glow', 1)
@ic
def i_sun(a): [a.P('gold', *[c for w, r in ((q - 13, 8), (q, 14), (q + 13, 8)) for c in (d(w)[0] * r, d(w)[1] * r)], vol=0) for q in range(0, 360, 45)]; a.E('glow', 0, 0, 7.6, 7.6, vol=3)
@ic
def i_gold(a): a.E('gold', 0, 0, 7, 7, vol=3); a.l('dgold', 1, 1.6, 0, -4, 0, 4); a.l('white', 4, 1.4, -4, -3, -2, -5)
@ic
def i_coins(a): [a.E('gold', x, y, 7, 4, vol=2) for x, y in ((-4, 8), (6, 9), (-4, 4), (6, 5), (-4, 0), (6, 1), (-3, -4))]
@ic
def i_heart(a): a.S('ruby', 0, 8, -8, 0, -8, -5, -4, -8, 0, -5, 4, -8, 8, -5, 8, 0, vol=3); a.tone('white', 4, -5, -5, -4, -5, -5, -4)
@ic
def i_atk(a):
    with a.at(-2, 3, 42): sword(a, 'steel', 9, 2.2)
@ic
def i_def(a): a.S('blue', -7, -7, 0, -8.6, 7, -7, 6, 2, 0, 9, -6, 2, vol=3); a.l('gold', 3, 1.6, 0, -6, 0, 6); a.l('gold', 3, 1.6, -5, -1.6, 5, -1.6)
@ic
def i_ini(a): a.P('gold', 2, -9, -6, 1, -1, 1, -3, 9, 6, -2, 1, -2, vol=1)
@ic
def i_agi(a): feather(a, -5, 7, 38, 'white', .8)
@ic
def i_move(a): a.S('leath', -4, -8, 3, -8, 3, 0, 9, 2, 9, 7, -5, 7, vol=3); a.L('gold', 2, -4, -6, 3, -6, vol=0)
@ic
def i_range(a): a.L('wood', 2.6, -5, -8, 2, -5, 5, 0, 2, 5, -5, 8, vol=1); a.l('white', 3, 1, -5, -8, -5, 8); a.L('steel', 1.6, -8, 0, 7, 0, vol=0); a.P('steel', 5, -3, 10, 0, 5, 3, vol=0)
@ic
def i_xp(a): a.P('glow', *[c for i in range(10) for c in (d(i * 36)[0] * (9 if i % 2 == 0 else 4), d(i * 36)[1] * (9 if i % 2 == 0 else 4))], vol=2)
@ic
def i_skull(a): a.S('bone', -8, -2, -6, -9, 6, -9, 8, -2, 5, 4, 4, 8, -4, 8, -5, 4, vol=3); a.E(K, -3.4, -2, 2.4, 2.6, vol=0, ink=False); a.E(K, 3.4, -2, 2.4, 2.6, vol=0, ink=False); a.P(K, 0, 1, 1.4, 4, -1.4, 4, vol=0, ink=False); [a.l('bone', 0, 1, x, 5, x, 8) for x in (-2, 1)]
def flask(mat): return lambda a: (a.S('white', -3, -9, 3, -9, 3, -3, 8, 4, 6, 10, -6, 10, -8, 4, -3, -3, vol=1), a.S(mat, -5, 1, 5, 1, 7, 5, 5, 9, -5, 9, -7, 5, vol=2, ink=False), a.L('leath', 3.6, -2.6, -11, 2.6, -11, vol=1), a.l('white', 4, 1.6, -5, 3, -4, 7))
I.update(potion_heal=flask('ruby'), potion_might=flask('flame'), potion_rise=flask('glow'), potion_mana=flask('aqua'))
@ic
def i_lock(a): ring(a, 0, -4, 5, 6, 'iron', 3, 2.6); a.R('gold', -8, -3, 16, 12, vol=3); a.E(K, 0, 2, 1.8, 1.8, vol=0, ink=False); a.R(K, -.8, 2, 1.8, 4, vol=0, ink=False)
@ic
def i_quest(a): a.L('gold', 4.6, -5, -4, -4, -8, 1, -9, 5, -6, 4, -2, 0, 1, 0, 4, vol=2); a.E('gold', 0, 9, 2.6, 2.6, vol=1)
@ic
def i_up(a): a.P('lime', 0, -10, 9, 0, 4, 0, 4, 9, -4, 9, -4, 0, -9, 0, vol=2)
@ic
def i_back(a): a.P('gold', -11, 0, 0, -9, 0, -4, 10, -4, 10, 4, 0, 4, 0, 9, vol=2)
@ic
def i_yes(a): a.L('lime', 4.4, -8, 0, -2, 7, 9, -7, vol=1)
@ic
def i_no(a): a.L('red', 4.4, -7, -7, 7, 7, vol=1); a.L('red', 4.4, 7, -7, -7, 7, vol=1)
@ic
def i_plus(a): a.L('lime', 4.6, 0, -8, 0, 8, vol=1); a.L('lime', 4.6, -8, 0, 8, 0, vol=1)
@ic
def i_minus(a): a.L('red', 4.6, -8, 0, 8, 0, vol=1)
@ic
def i_dice(a): dice(a, 0, 0, 15, 5, 14)
@ic
def i_music(a): a.L('gold', 2.6, -4, 6, -4, -9, 8, -11, 8, 4, vol=1); a.E('gold', -7, 7, 4, 3, vol=1); a.E('gold', 5, 5, 4, 3, vol=1); a.L('gold', 3, -4, -6, 8, -8, vol=0)
@ic
def i_sound(a): a.P('steel', -10, -4, -5, -4, 2, -10, 2, 10, -5, 4, -10, 4, vol=2); ring(a, 3, 0, 5, 6, 'gold', 3, 2, (30, 150)); ring(a, 3, 0, 9, 11, 'gold', 3, 2, (30, 150))
@ic
def i_glass(a): a.R('wood', -8, -12, 16, 4, vol=1); a.R('wood', -8, 8, 16, 4, vol=1); a.S('ice', -6, -8, 6, -8, 1, 0, 6, 8, -6, 8, -1, 0, vol=1); a.P('gold', -4, 8, 0, 3, 4, 8, vol=0); a.P('gold', -3, -5, 3, -5, 0, -1, vol=0)
@ic
def i_auto(a):
    I['settings'](a)
    with a.at(5, 6, 0, .75): a.P('lime', -7, -9, 9, 0, -7, 9, vol=2)
@ic
def i_speed(a): [a.P('gold', x - 7, -9, x + 3, 0, x - 7, 9, vol=2) for x in (-3, 7)]
@ic
def i_play(a): a.P('lime', -7, -10, 10, 0, -7, 10, vol=3)
@ic
def i_crown(a): crown(a, 0, 5, 1)
@ic
def i_tree(a): a.L('wood', 5, 0, 13, 0, 0, vol=2); a.L('wood', 3, 0, 3, -7, -4, vol=0); a.L('wood', 3, 0, 3, 7, -4, vol=0); [a.E('green', x, y, 6.4, 5.6, vol=3) for x, y in ((-7, -4), (7, -4), (0, -9))]
@ic
def i_hire(a): I['squad'](a); [a.L('lime', 3.6, *q, vol=1) for q in ((9, 5, 9, 13), (5, 9, 13, 9))]
@ic
def i_shop(a): scalepan(a, NS_(), -7, 2, 0, 1); scalepan(a, NS_(), 7, 2, 0, 1); a.L('gold', 2.6, -9, -6, 9, -6, vol=1); a.L('gold', 3, 0, -11, 0, 11, vol=1); a.L('gold', 3, -5, 12, 5, 12, vol=1)
@ic
def i_bed(a): a.L('wood', 4, -12, -8, -12, 11, vol=1); a.L('wood', 4, 12, 0, 12, 11, vol=1); a.R('red', -10, 0, 21, 8, vol=2); a.S('white', -10, -4, -2, -4, -2, 1, -10, 1, vol=1)
@ic
def i_eye(a): a.S('white', -11, 0, 0, -7, 11, 0, 0, 7, vol=1); a.E('aqua', 0, 0, 4.4, 4.4, vol=2); a.E(K, 0, 0, 1.8, 1.8, vol=0, ink=False)
@ic
def i_flagme(a): a.L('wood', 2.4, -5, 11, -5, -11, vol=1); a.S('blue', -4, -11, 9, -9, 6, -5, 9, 0, -4, -1, vol=2)
@ic
def i_flagfoe(a): a.L('wood', 2.4, -5, 11, -5, -11, vol=1); a.S('red', -4, -11, 9, -9, 6, -5, 9, 0, -4, -1, vol=2)
@ic
def i_infinity(a): ring(a, -5.6, 0, 5, 5, 'gold', 3, 3.4); ring(a, 5.6, 0, 5, 5, 'gold', 3, 3.4)
@ic
def i_sword(a): sword(a, 'steel', 12, 2.4)
@ic
def i_smith(a): I['atk'](a); a.S('iron', -9, 3, 9, 3, 5, 7, 5, 11, -5, 11, -4, 7, vol=2)
from types import SimpleNamespace
def NS_(): return SimpleNamespace(sway=0, t=0, f=0)


def icon(f):
    a = Art(); a.layers.clear(); a.order.clear(); a.use('body')
    with a.at(80 - OX, 80 - OY): f(a)
    im = a.compose(); b = im.getbbox(); return np.array(im.crop(b))


def chainlink():
    a = box(5, 12); rect(a, 0, 0, 5, 7, K3); rect(a, 1, 1, 3, 5, IRON[3]); rect(a, 2, 2, 1, 3, K3); rect(a, 1, 6, 3, 6, K3); rect(a, 2, 7, 1, 4, IRON[4]); return a


def gem(): a = Art(); return icon(lambda a: a.gem('ruby', 0, 0, 5))


def flake():
    a = box(3, 3); put(a, 1, 0, (255,) * 3); put(a, 0, 1, (255,) * 3); put(a, 1, 1, (255,) * 3); put(a, 2, 1, (255,) * 3); put(a, 1, 2, (255,) * 3); return a


# ---------------- кнопки: кованая рама своей формы у каждого дела, середина тёмная и ровная, чтобы надпись читалась
STEEL = [(24, 26, 42), (46, 50, 72), (74, 80, 106), (108, 116, 142), (158, 168, 190), (222, 230, 240)]
BRASS = [(62, 30, 30), (108, 58, 34), (158, 98, 42), (206, 144, 56), (244, 196, 92), (255, 240, 176)]
OAK = [(40, 24, 30), (66, 38, 36), (92, 54, 42), (120, 74, 48), (152, 98, 60), (190, 134, 84)]
FELT = dict(red=[(52, 10, 26), (84, 16, 34), (118, 24, 42), (142, 34, 48), (172, 50, 56), (206, 80, 70)], green=[(10, 34, 34), (16, 52, 42), (24, 74, 50), (34, 92, 56), (54, 116, 66), (92, 152, 84)],
            blue=[(16, 20, 50), (22, 32, 76), (32, 48, 106), (42, 64, 134), (62, 92, 168), (108, 146, 210)], gold=[(58, 26, 24), (90, 44, 26), (128, 68, 30), (158, 90, 34), (190, 118, 44), (228, 164, 72)],
            wood=OAK, stone=[(30, 32, 50), (46, 50, 72), (62, 68, 92), (78, 86, 110), (100, 110, 134), (138, 150, 172)], dark=[(20, 18, 30), (28, 25, 40), (38, 34, 50), (46, 42, 58), (58, 54, 70), (78, 74, 90)])
CORNER = {  # насколько срезан ряд у самого угла: форма у каждого вида своя
    'cut': [5, 4, 3, 2, 1], 'notch': [4, 4, 4, 3, 0, 0], 'round': [4, 2, 1, 1], 'step': [3, 3, 3, 0], 'chip': [2, 1], 'horn': [0, 2, 3, 3, 2, 1]}
STAMP = {  # украшение угла: цифра это оттенок металла, «*» самоцвет, «+» его блик, «k» чёрный
    'plate': ['4443', '4k21', '4211', '311k'], 'rose': ['.443.', '45532', '45*31', '33321', '.211.'], 'leaf': ['5443..', '44332.', '4332..', '332...', '.2....'], 'star': ['..5..', '.454.', '54533', '.433.', '..3..'],
    'bolt': ['.44.', '4532', '4321', '.21.'], 'claw': ['555432', '5443..', '543...', '43....', '3.....', '2.....']}


def forge(face, metal, shape, stamp, down=False, gem=None, tex='felt', seed=1, w=64, h=34):
    """растяжимая кнопка: рама с фаской, внутри сукно, дуб или камень"""
    a = box(w, h); y0 = 2 if down else 0; H = h - 4; C = CORNER[shape]; r = np.random.default_rng(seed); F = FELT[face]
    m = np.zeros((h + 2, w + 2), bool); m[1:H + 1, 1:w + 1] = 1
    for j, n in enumerate(C):
        for y in (1 + j, H - j): m[y, 1:1 + n] = 0; m[y, w + 1 - n:w + 1] = 0
    if shape == 'horn': m[1, 1:4] = m[H, 1:4] = m[1, w - 2:w + 1] = m[H, w - 2:w + 1] = 1
    lev = np.full(m.shape, -1); q = m.copy()
    for k in range(6):
        e = q.copy(); e[1:] &= q[:-1]; e[:-1] &= q[1:]; e[:, 1:] &= q[:, :-1]; e[:, :-1] &= q[:, 1:]; lev[q & ~e] = k; q = e
    lev[q] = 9; T = F if not down else [F[0], *F[:5]]
    for y in range(H):
        for x in range(w):
            k = lev[y + 1, x + 1]
            if k < 0: continue
            if k in (0, 4): c = K3
            elif k <= 3:
                up, lf, dn = lev[y, x + 1] < k, lev[y + 1, x] < k, lev[y + 2, x + 1] < k
                c = metal[{1: 5 if up else 4 if lf else 1 if dn else 2, 2: 3 if up or lf else 2, 3: 1 if up or lf else 4 if dn else 3}[k]]
                if k == 1 and up and (x * 7) % 11 < 2: c = metal[4]
                if down: c = metal[max(0, metal.index(c) - 1)]
            else: c = T[1] if y <= 5 or k == 5 and x < 32 and not up_free(lev, y, x) else T[3] if y < H - 9 else T[2]
            a[y + y0, x] = (*c, 255)
    # что внутри рамы
    y1, y2 = 6, H - 6
    if tex == 'oak':
        for y in range(y1, y2):
            s = r.integers(0, 64)
            for x in range(6, w - 6):
                v = math.sin((x + s) / 5.1 * 2 * math.pi / (38 / 5.1) * 2 + y * 1.7) + math.sin(y * 2.3)
                a[y + y0, x, :3] = T[2] if v > .9 else T[4] if v < -1.5 else T[3]
    elif tex == 'stone':
        for _ in range(26): x, y = r.integers(6, w - 9), r.integers(y1, y2); a[y + y0, x:x + r.integers(1, 4), :3] = T[2] if r.random() < .6 else T[4]
        for x, y in ((17, y1), (18, y1 + 1), (18, y1 + 2), (19, y1 + 3), (45, y2 - 1), (44, y2 - 2), (44, y2 - 3)): a[y + y0, x, :3] = T[1]
    elif tex == 'felt':
        for y in range(y1, y2):
            for x in range(6, w - 6):
                if (x + y * 2) % 4 == 0 and (x // 2 + y) % 3: a[y + y0, x, :3] = T[2]
        for x in range(8, w - 8, 4): a[y1 + y0, x:x + 2, :3] = metal[3]; a[y2 - 1 + y0, x:x + 2, :3] = metal[2]     # стежки по краю
    for sx in (0, 1):
        for sy in (0, 1):
            t = STAMP[stamp]
            for j, row in enumerate(t):
                for i, c in enumerate(row):
                    if c == '.': continue
                    o = 1 if stamp in ('leaf', 'claw') else 2; x, y = o + i, o + j
                    if stamp in ('leaf', 'claw'): x += 4; y += 4
                    X = w - 1 - x if sx else x; Y = H - 1 - y if sy else y; v = (gem or RED)[4 if c == '+' else 3] if c in '*+' else K3 if c == 'k' else metal[max(0, int(c) - (1 if sx and sy or down else 0))]
                    if a[Y + y0, X, 3]: a[Y + y0, X, :3] = v
    if not down:                                                      # торец: кнопка выпуклая
        for x in range(w):
            z = np.nonzero(a[:H, x, 3])[0]
            if len(z): b = z[-1]; a[b + 1:b + 4, x] = (*metal[0], 255); a[b + 1, x, :3] = metal[1]; a[b + 4 if b + 4 < h else h - 1, x] = (*K3, 255); a[b, x, :3] = K3
            if x in (0, w - 1) and len(z): a[b:b + 4, x] = (*K3, 255)
    return a
def up_free(lev, y, x): return lev[y, x + 1] >= 5


def scroll(down=False, w=64, h=34):
    """свиток: пергамент на двух деревянных валиках"""
    a = box(w, h); y0 = 2 if down else 0; H = h - 4; Q = PAPER if not down else [PAPER[0], *PAPER[:5]]; r = np.random.default_rng(9)
    rect(a, 6, 3 + y0, w - 12, H - 6, K3); rect(a, 6, 4 + y0, w - 12, H - 8, Q[4]); rect(a, 6, 4 + y0, w - 12, 1, Q[5]); rect(a, 6, H - 6 + y0, w - 12, 2, Q[2]); rect(a, 6, H - 7 + y0, w - 12, 1, Q[3])
    for x in range(6, w - 6):
        if (x // 3) % 5 == 1: a[3 + y0, x, 3] = 0; a[4 + y0, x, :3] = K3
        if (x // 4) % 4 == 2: a[H - 4 + y0, x, 3] = 0; a[H - 5 + y0, x, :3] = K3
    for _ in range(20): x, y = r.integers(12, w - 14), r.integers(8, H - 8); a[y + y0, x:x + r.integers(1, 4), :3] = Q[3]
    for x in (0, w - 9):
        rect(a, x, y0, 9, H, K3); rect(a, x + 1, 4 + y0, 7, H - 8, OAK[3]); rect(a, x + 2, 4 + y0, 2, H - 8, OAK[5]); rect(a, x + 6, 4 + y0, 2, H - 8, OAK[1])
        for y in range(6, H - 6, 4): a[y + y0, x + 4:x + 6, :3] = OAK[2]
        for y in (1, H - 4): rect(a, x + 1, y + y0, 7, 3, BRASS[2]); rect(a, x + 1, y + y0, 6, 1, BRASS[4]); a[y + y0, x + 2, :3] = BRASS[5]
        for y in (0, H - 1):
            for i in (0, 8): a[y + y0, x + i, 3] = 0
    rect(a, 9, 4 + y0, 2, H - 8, Q[2]); rect(a, w - 11, 4 + y0, 2, H - 8, Q[3])
    if not down: b = a[H - 4:H].copy(); b[b[..., 3] > 0, :3] = K3; a[H:H + 3] = b[:3]
    return a


CAPS = dict(red=('''
....5....
...444...
..54443..
.5.444.2.
4..444..2
44.444.22
.4433322.
..4*+32..
.4433322.
44.333.22
4..333..2
.3.332.1.
..33222..
...322...
....2....''', BRASS), wood=('''
...4444...
..433332..
...4k21...
....42....
..444433..
.43kkkk32.
43k....k21
42......21
42......21
43k....k21
.42kkkk21.
..322211..''', STEEL), green=('''
......5..
....554..
..55443..
.544434..
.544343..
5443433..
5434332..
.343322..
..33221..
.2.111...
2........''', BRASS), blue=('''
.....5.....
.....4.....
....543....
....543....
.44554332..
544445333222
.44543322..
....432....
....432....
.....3.....
.....2.....''', STEEL), gold=('''
....5....
...543...
..54+32..
.54*+*32.
54**+**32
43**+**21
.43***21.
..43*21..
...321...
....2....''', BRASS), stone=('''
..4444..
.433332.
43k44k21
4k4333k1
4k4332k1
43k22k21
.322221.
..2111..''', STEEL))
def cap(t, M, gem=RED):
    L = [r for r in t.split('\n') if r]; w = max(map(len, L)); a = np.zeros((len(L), w, 4), np.uint8)
    for y, r in enumerate(L):
        for x, c in enumerate(r):
            if c != '.': a[y, x] = (*((gem[5] if c == '+' else gem[3]) if c in '*+' else K3 if c == 'k' else M[int(c)]), 255)
    return pix.outline(a)


def tag():
    """ценник: тёмная дощечка с латунным краем"""
    a = box(24, 16); rect(a, 0, 0, 24, 16, K3); rect(a, 1, 1, 22, 14, BRASS[2]); rect(a, 1, 1, 22, 1, BRASS[4]); rect(a, 1, 14, 22, 1, BRASS[1]); rect(a, 2, 2, 20, 12, K3); rect(a, 3, 3, 18, 10, (34, 24, 44)); rect(a, 3, 3, 18, 1, (22, 16, 32)); cut(a, 2)
    for x, y in ((1, 2), (2, 1)): a[y, x] = a[y, -1 - x] = a[-1 - y, x] = a[-1 - y, -1 - x] = (*BRASS[3], 255)
    return a
def cell():
    """ниша для вещи: дубовая полка с железным краем"""
    n = 36; a = box(n, n); rect(a, 0, 0, n, n, K3); rect(a, 1, 1, n - 2, n - 2, OAK[2]); rect(a, 1, 1, n - 2, 1, OAK[4]); rect(a, 1, 1, 1, n - 2, OAK[3]); rect(a, 1, n - 2, n - 2, 1, OAK[0]); rect(a, n - 2, 1, 1, n - 2, OAK[1]); rect(a, 3, 3, n - 6, n - 6, K3); rect(a, 4, 4, n - 8, n - 8, (44, 34, 52)); rect(a, 4, 4, n - 8, 3, (28, 20, 36)); rect(a, 4, 4, 2, n - 8, (32, 24, 42)); rect(a, 4, n - 6, n - 8, 2, (58, 46, 64))
    for x in (1, n - 4):
        for y in (1, n - 4): rect(a, x, y, 3, 3, BRASS[2]); put(a, x, y, BRASS[4]); put(a, x + 2, y + 2, BRASS[1])
    cut(a, 1); return a
def ribbon():
    """лента под заголовок окна: сукно с раздвоенными концами"""
    w, h = 72, 34; a = box(w, h); R5 = FELT['red']
    for sx in (0, 1):
        for y in range(8, 32):
            n = abs(y - 19.5); e = int(max(0, 7 - n * .6))
            for x in range(e, 14): X = w - 1 - x if sx else x; put(a, X, y, K3 if x == e or y in (8, 31) else R5[1] if x < 10 else R5[0])
    rect(a, 9, 1, w - 18, 27, K3); rect(a, 10, 2, w - 20, 25, R5[3]); rect(a, 10, 2, w - 20, 1, R5[5]); rect(a, 10, 26, w - 20, 1, R5[1])
    for y in (4, 24): rect(a, 10, y, w - 20, 1, BRASS[4 if y == 4 else 3]); rect(a, 10, y + 1, w - 20, 1, R5[1])
    for x in range(10, w - 10):
        for y in range(7, 23):
            if (x + y * 2) % 4 == 0 and (x // 2 + y) % 3: put(a, x, y, R5[2])
    for x in (10, w - 12): rect(a, x, 2, 2, 25, R5[2])
    return a


# ---------------- вещи: 28x28, как и остальные значки
@ic
def i_it_sword(a):
    with a.at(-6, 7, 42): sword(a, 'steel', 20, 3, 'gold', 'ruby')
@ic
def i_it_axe(a):
    with a.at(-3, 6, 34): axe(a, 'steel', 15, .95)
@ic
def i_it_shield(a): a.E('wood', 0, 0, 12, 12, vol=3); [a.l('brown', 1, 1.2, x, -9 + abs(x) * .5, x, 9 - abs(x) * .5) for x in (-6, 0, 6)]; ring(a, 0, 0, 11, 11, 'iron', 3, 2.6); a.E('steel', 0, 0, 4.4, 4.4, vol=3); [a.E('gold', d(q)[0] * 11, d(q)[1] * 11, 1.2, 1.2, vol=0) for q in range(45, 360, 90)]
@ic
def i_it_mail(a):
    a.S('iron', -5, -11, 5, -11, 12, -7, 13, 0, 8, 1, 8, 11, -8, 11, -8, 1, -13, 0, -12, -7, vol=3); a.S('coal', -4, -12, 4, -12, 0, -7, vol=0)
    [a.l('steel', 4, 1.1, x - 1, y, x + 1, y) for y in range(-5, 10, 3) for x in range(-6 + (y % 2) * 2, 8, 4)]; a.L('leath', 2.6, -8, 5, 8, 5, vol=1); a.E('gold', 0, 5, 2, 2, vol=1)
@ic
def i_it_helm(a): a.S('steel', -10, 4, -10, -4, -5, -11, 5, -11, 10, -4, 10, 4, vol=4); a.P('coal', -7, 3, -7, -1, 7, -1, 7, 3, vol=0); a.L('gold', 3, -10, -2, 10, -2, vol=1); a.P('gold', -1.8, -2, 1.8, -2, 1.4, 8, -1.4, 8, vol=1); a.S('iron', -10, 3, -6, 3, -5, 10, -8, 10, vol=1); a.S('iron', 10, 3, 6, 3, 5, 10, 8, 10, vol=1); a.P('steel', -2, -11, 0, -15, 2, -11, vol=1)
@ic
def i_it_ring(a): ring(a, 0, 4, 8, 7.4, 'gold', 2, 3.6); a.l('gold', 4, 1.2, -7, 1, -5, -2); a.S('gold', -5, -4, 5, -4, 3, 0, -3, 0, vol=1); a.gem('ruby', 0, -7, 5)
@ic
def i_it_gloves(a): a.S('leath', -6, 1, -7, -7, -4, -8, -3, -11, 0, -11, 1, -11, 4, -10, 5, -7, 7, -6, 7, 2, 5, 4, -5, 4, vol=3); a.S('leath', 5, 0, 10, -5, 12, -3, 7, 4, vol=2); [a.l('brown', 0, 1.2, x, -7, x, -2) for x in (-3, 1)]; a.S('brown', -7, 4, 6, 4, 8, 12, -9, 12, vol=2); a.L('gold', 2, -7, 5, 6, 5, vol=0); a.L('gold', 1.6, -8, 10, 7, 10, vol=0)
@ic
def i_it_boots(a):
    a.S('white', -4, -4, -12, -12, -13, -7, -10, -5, -12, -2, -7, -1, -9, 3, -4, 3, vol=2)
    a.S('leath', -4, -10, 5, -10, 5, 2, 12, 5, 12, 10, -5, 10, vol=3); a.L('gold', 2.6, -4, -9, 5, -9, vol=1); a.L('brown', 2.4, -5, 11, 12, 11, vol=0); a.L('gold', 1.8, -3, 3, 5, 3, vol=0)
@ic
def i_it_fang(a): a.L('leath', 1.8, -9, -12, -7, -5, 0, -1, 7, -5, 9, -12, vol=0); a.S('bone', -3.4, -2, 3.4, -2, 3, 5, -2, 13, -3, 6, vol=3); a.L('gold', 3.4, -3.4, -2, 3.4, -2, vol=1); a.E('red', -7, -4, 2, 2, vol=1); a.E('red', 7, -4, 2, 2, vol=1)
@ic
def i_it_cloak(a): a.S('green', -5, -8, 5, -8, 10, -3, 13, 12, 5, 13, 0, 11, -5, 13, -13, 12, -10, -3, vol=5); [a.l('green', 1, 1.6, *q) for q in ((-6, -1, -8, 11), (6, -1, 8, 11), (-1, 1, -2, 10), (2, 1, 3, 10))]; a.S('green', -7, -4, -6, -10, 1, -15, 6, -10, 7, -4, 0, -1, vol=4); a.S('coal', -3.4, -4, -3, -8, 0, -9.6, 3, -8, 3.4, -4, 0, -3, vol=0); a.L('gold', 1.8, -5, -1, 0, 1, 5, -1, vol=0); a.gem('ruby', 0, 1, 2.4)


# ---------------- шрифты: обычный с готовой обводкой (одно рисование вместо шести) и жирный для кнопок
def fonts():
    src = (HERE / 'font.py').read_text(encoding='utf8').rsplit('main()', 1)[0]; F = {'__file__': str(HERE / 'font.py')}; exec(src, F); G, bits = F['G'], F['bits']; T = {}; B = {}; P_ = {}; ink = (13, 8, 23, 240)
    def rim(m, extra):
        p = np.pad(m, 1); o = np.zeros_like(p); im = np.zeros((*p.shape, 4), np.uint8)
        for y, x in extra: o |= np.roll(np.roll(p, y, 0), x, 1)
        im[o] = ink; im[p] = 255; return im
    HAND = {'и': '##...## ##..### ##.#### ####.## ###..## ##...## ##...##', 'й': '.##.##. ..###.. ....... ##...## ##..### ##.#### ####.## ###..## ##...## ##...##', 'И': '##...## ##...## ##..### ##.#### ####.## ###..## ##...## ##...## ##...##', 'Й': '.##.##. ..###.. ....... ##...## ##..### ##.#### ####.## ###..## ##...## ##...## ##...## ##...##',
            'т': '###### ..##.. ..##.. ..##.. ..##.. ..##.. ..##..', 'н': '##..## ##..## ##..## ###### ##..## ##..## ##..##', 'м': '##...## ###.### ####### ##.#.## ##...## ##...## ##...##', 'ч': '##..## ##..## ##..## .##### ....## ....## ....##', '×': '##..## .####. ..##.. .####. ##..##', '%': '##...## ##..##. ...##.. ..##... .##.... ##..##. #...##.', '№': '##..#...... ###.#..##.. #####.#..#. ##.##.#..#. ##..#..##.. ##..#...... ##..#.####.'}
    for c, r in G.items():
        m, top = bits(r); T[c] = (rim(m, ((0, 1), (0, -1), (-1, 0), (1, 0), (1, 1))), top - 1, m.shape[1] + 1)
        dn = m.shape[0] + top; rows = list(range(m.shape[0])); base = -top; w = m.shape[1]                          # base: сколько строк над линией
        if base >= 7 and c not in '!i:;': o0 = base - 7; dup = {o0 + 1, o0 + 5}
        elif base == 5: dup = {1, 3}
        elif base == 4 and m.any(): dup = set()
        else: dup = {1, 5} if base >= 7 else set()
        rows = [y for y in rows for _ in range(2 if y in dup else 1)]; cols = list(range(w)); b = m[rows]
        if w >= 5:                                                     # узкие щели расходятся, чтобы жирные линии не слиплись
            gap = [x for x in range(1, w - 1) if any(b[y, x - 1] and not b[y, x] and b[y, x + 1] for y in range(b.shape[0]))]; b = b[:, [x for x in cols for _ in range(2 if x in gap else 1)]]
        elif w == 4: b = b[:, [0, 1, 1, 2, 3]] if not (b[:, 1] & b[:, 2]).sum() > 99 else b
        elif w == 3 and c not in '1': b = b[:, [0, 1, 1, 2]]
        q = np.zeros((b.shape[0], b.shape[1] + 1), bool); q[:, :-1] |= b; q[:, 1:] |= b; add = sum(1 for y in dup if y < base)
        if c in '«»…': q = m; add = 0
        if c in HAND: q = np.array([[v == '#' for v in z] for z in HAND[c].split()]); add = q.shape[0] + (c == '×'); top = 0
        P_[c] = (np.pad(q[..., None] * 255, ((1, 1), (1, 1), (0, 0))).repeat(4, 2).astype(np.uint8), top - add - 1, q.shape[1] + 1)
        B[c] = (rim(q, [(y, x) for y in (-1, 0, 1, 2) for x in (-1, 0, 1)][:12]), top - add - 1, q.shape[1] + 1)
    def write(name, size, L, base, line):
        for t in (L,): t[' '] = (np.zeros((1, 1, 4), np.uint8), -1, 3 if name == 'text' else 5); t['\u00a0'] = t[' ']
        save_font(name, size, L, base, line)
    write('text', 10, T, 9, 11); write('bold', 12, B, 11, 14); write('boldp', 12, P_, 11, 14)


def save_font(name, size, glyphs, base, line):
    W = 512; x = y = h = 0; pos = {}
    for c, (im, top, adv) in glyphs.items():
        q, w = im.shape[:2]
        if x + w + 1 > W: x = 0; y += h + 1; h = 0
        pos[c] = (x, y); x += w + 1; h = max(h, q)
    S = np.zeros((y + h + 1, W, 4), np.uint8); out = [f'info face="{name}" size={size} bold=0 italic=0 charset="" unicode=1 stretchH=100 smooth=0 aa=1 padding=0,0,0,0 spacing=0,0', f'common lineHeight={line} base={base} scaleW={W} scaleH={S.shape[0]} pages=1 packed=0 alphaChnl=0 redChnl=0 greenChnl=0 blueChnl=0', f'page id=0 file="{name}.png"', f'chars count={len(glyphs)}']
    for c, (im, top, adv) in glyphs.items():
        px, py = pos[c]; S[py:py + im.shape[0], px:px + im.shape[1]] = im; out.append(f'char id={ord(c)} x={px} y={py} width={im.shape[1]} height={im.shape[0]} xoffset=-1 yoffset={base + top} xadvance={adv} page=0 chnl=15')
    Image.fromarray(S).save(OUT / 'art' / f'{name}.png'); (OUT / 'art' / f'{name}.fnt').write_text('\n'.join(out), encoding='utf8')


def main():
    for n, M, sh, st, gem, tx in (('red', BRASS, 'notch', 'claw', RED, 'felt'), ('wood', STEEL, 'cut', 'plate', RED, 'oak'), ('stone', STONE, 'chip', 'bolt', BLUE, 'stone'), ('gold', GOLD, 'horn', 'rose', RED, 'felt'), ('green', BRASS, 'round', 'leaf', GREEN, 'felt'), ('blue', STEEL, 'step', 'star', BLUE, 'felt'), ('dark', [(20, 20, 32), (34, 34, 50), (50, 50, 68), (66, 66, 86), (88, 88, 108), (116, 116, 136)], 'cut', 'plate', RED, 'stone')):
        P['btn_' + n] = (forge(n, M, sh, st, False, gem, tx, len(n)), (13, 10, 13, 13)); P['btn_' + n + '_d'] = (forge(n, M, sh, st, True, gem, tx, len(n)), (13, 12, 13, 11))
    P['btn_scroll'] = (scroll(), (13, 9, 13, 13)); P['btn_scroll_d'] = (scroll(True), (13, 11, 13, 11)); P['tag'] = (tag(), (5, 5, 5, 5)); P['cell'] = (cell(), (7, 7, 7, 7)); P['ribbon'] = (ribbon(), (15, 14, 15, 14))
    for n, (t, M) in CAPS.items(): P['cap_' + n] = (cap(t, M), None)
    P['panel_dark'] = (panel(DARK, WOOD), (9, 9, 9, 9)); P['panel_wood'] = (panel(WOOD, DARK, IRON), (9, 9, 9, 9)); P['panel_stone'] = (panel(STONE, DARK, IRON), (9, 9, 9, 9)); P['paper'] = (paper(), (9, 9, 9, 9))
    for n, C in (('red', RED), ('blue', BLUE), ('green', GREEN)): P['tab_' + n] = (tab(C, True), (8, 7, 8, 12)); P['tab_' + n + '_off'] = (tab(C, False), (8, 7, 8, 12))
    for n, C in (('0', STONE), ('1', GREEN), ('2', BLUE), ('3', [(44, 20, 72), (74, 38, 116), (112, 62, 168), (146, 92, 206), (186, 138, 236), (226, 196, 255)]), ('4', GOLD), ('red', RED)): P['slot_' + n] = (slot(C), (6, 6, 6, 6))
    P['beam'] = (beam(), (4, 11, 4, 11)); P['barbox'] = (barbox(), (3, 3, 3, 3))
    for n, C in (('hp', RED), ('ok', GREEN), ('xp', GOLD), ('mp', BLUE)): P['bar_' + n] = (bar(C), (1, 3, 1, 3))
    for k in ('fill', 'line', 'thick'): P['hex_' + k] = (hexa(k), None)
    for n, C in (('gold', GOLD), ('grey', STONE), ('blue', BLUE)): P['shex_' + n] = (smallhex(C), None)
    P['chain'] = (chainlink(), None); P['flake'] = (flake(), None)
    import gear
    I.update(gear.ITEMS); big, small = pix.all_()
    for n, f in gear.POTIONS.items(): P['x_' + n] = (gear.big(f), None)                      # вдвое подробнее, игра рисует в половину
    small.update({n: pix.draw(t) for n, t in gear.SMALL.items()})
    for n, f in I.items(): P['i_' + n] = (icon(f), None)
    for n, a in big.items(): P['i_' + n] = (a, None)
    for n, a in small.items(): P['s_' + n] = (a, None)
    order = sorted(P, key=lambda k: -P[k][0].shape[0]); W = 512; x = y = h = 0; J = {}
    for k in order:
        a, nine = P[k]; q, w = a.shape[:2]
        if x + w + 2 > W: x = 0; y += h; h = 0
        J[k] = [x + 1, y + 1, w, q] + (list(nine) if nine else []); x += w + 2; h = max(h, q + 2)
    S = np.zeros((y + h, W, 4), np.uint8)
    for k in P: x, y, w, q = J[k][:4]; S[y:y + q, x:x + w] = P[k][0]
    (OUT / 'art').mkdir(exist_ok=True); Image.fromarray(S).save(OUT / 'art' / 'ui.png'); (OUT / 'data' / 'ui.json').write_text(json.dumps(J), encoding='utf8'); print('картинок', len(P), S.shape); fonts()
if __name__ == '__main__': main()
