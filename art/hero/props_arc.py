"""Картинки способностей и критов лучников: python -B hero/props_arc.py -> props_arc.png и props_arc.json
Точка (0, 0) — земля под предметом; у стрел, вспышек и летящих вещей — их середина. Стрелы смотрят вправо."""
import props
from props import *
from props import pic, main
from gearkit import ring, smallskull, flames
from heroes import K, INK, M
from kit import ramp
import numpy as np
YY, XX = np.mgrid[0:props.N, 0:props.N]
props.P.clear(); props.SPEC.clear()
M.update(acid=ramp('26301a', '4c5c1c', '86981e', 'c4cc3c', 'f2f08c'), smk=ramp('343a4c', '5a6276', '8a94a8', 'bcc6d4', 'eef4fa'), fog=ramp('48688c', '7ca4c4', 'b4d4e6', 'e0f4fc', 'ffffff'), shd=ramp('161026', '2a1c4a', '46307a', '7452b4', 'b490f0'))
def star_(a, r, r2, m, n=8, q0=0, **k): a.P(m, *[v for j in range(2 * n) for v in ((r * (1 if j % 4 == 0 else .74) if j % 2 == 0 else r2) * d(q0 + j * 180 / n)[0], (r * (1 if j % 4 == 0 else .74) if j % 2 == 0 else r2) * d(q0 + j * 180 / n)[1])], **k)
def bits_(a, n, r, s, m, q0=0, y0=0):
    for j in range(n):
        x, y = d(q0 + j * 360 / n); q = r * (1 + .22 * (j % 3 - 1)); a.P(m, x * (q + s * 2), y0 + y * (q + s * 2), x * q - y * s, y0 + y * q + x * s, x * (q - s), y0 + y * (q - s), x * q + y * s, y0 + y * q - x * s, vol=1)
# ---- попадание стрелы: узкая вспышка вдоль полёта и щепки, без колец
def hit(key, m, core='white', big=1.):
    @pic('arc_hit_' + key, 15, 6)
    def _(a, i, t):
        R = big * (10, 22, 29, 0, 0, 0)[i]
        if R: star_(a, R, R * .3, m, 6, 90 + i * 6, vol=1); star_(a, R * .55, R * .24, core, 6, 90 + i * 6, vol=0, ink=False, lift=1)
        if i > 1: bits_(a, 7, big * (0, 0, 27, 27, 34, 39)[i], (0, 0, 2, 4, 3, 1.8)[i], m, 14 + i * 3)
        if i == 3: star_(a, 11 * big, 4, core, 4, 0, vol=0)
for k_, m_ in dict(gold='gold', steel='steel', red='blood', fire='flame', ice='frost', moon='moonc', viol='shd', soul='emer', leaf='lime').items(): hit(k_, m_, 'ruby' if k_ == 'red' else 'white')
# ---- метки
@pic('arc_target', 8, 5)
def _(a, i, t):
    """прицел меткого стрелка: резной золотой круг с четырьмя остриями сходится на цели"""
    k = (1.5, 1.25, 1.05, .96, 1)[i]
    with a.at(0, 0, i * 9 - 36, k):
        for j in range(4): u, v = d(j * 90); a.P('gold', u * 9, v * 9, u * 22 - v * 5, v * 22 + u * 5, u * 34, v * 34, u * 22 + v * 5, v * 22 - u * 5, vol=2); a.l('red', 3, 1.6, u * 16, v * 16, u * 26, v * 26)
        for w, c, T in ((5.4, 'dgold', 0), (3.4, 'gold', 3)): [ring(a, 0, 0, 23, 23, c, T, w, (j * 90 + 18, j * 90 + 72)) for j in range(4)]
@pic('arc_wanted', 8, 5)
def _(a, i, t):
    """лист охотника за головами, приколотый ножом"""
    q = (-16, -6, 5, -2, 0)[i]
    with a.at(0, 0, q):
        a.S('paper', -15, -38, -5, -40, 6, -38, 15, -40, 16, -20, 14, 0, 6, -2, -4, 1, -14, -1, -16, -20, vol=3); a.l('leath', 1, 1.8, -10, -33, 10, -33); smallskull(a, 0, -20, 1.5, 0, 'bone', 'ruby'); [a.l('leath', 1, 1.2, -9, y, 9 - (y == -5) * 6, y) for y in (-8, -5)]
        if i > 1: a.l('red', 2, 3, -11, -30, 11, -10); a.l('red', 2, 3, 11, -30, -11, -10)
    a.P('steel', -2, -37, 2, -37, 0, -30, vol=1); a.L('gold', 2.4, -4, -38, 4, -38, vol=1); a.L('leath', 3, 0, -39, 0, -47, vol=1); a.E('gold', 0, -48, 2, 2, vol=1)
def eye(key, iris, lid, gem_):
    @pic('arc_eye_' + key, 11, 7)
    def _(a, i, t):
        """око: веки раскрываются, зрачок щурится"""
        h = (1.5, 6, 12, 15, 15, 14, 15)[i]
        a.S(lid, -36, 0, -18, -h - 5, 0, -h - 8, 18, -h - 5, 36, 0, 18, h + 4, 0, h + 7, -18, h + 4, vol=3); a.S('white', -28, 0, -14, -h, 0, -h - 1.6, 14, -h, 28, 0, 14, h, 0, h + 1.6, -14, h, vol=2)
        if i > 1: r = min(h - .4, 13); a.E(iris, 2, 0, r, r, vol=3); [a.l(iris, 4, 1.2, 2 + d(j * 45)[0] * r * .5, d(j * 45)[1] * r * .5, 2 + d(j * 45)[0] * r * .82, d(j * 45)[1] * r * .82) for j in range(8)]; w = (0, 0, 6, 5, 3, 2.4, 2.4)[i]; a.S(K, 2, -r * .78, 2 + w, 0, 2, r * .78, 2 - w, 0, vol=0, ink=False); a.E('white', -2.6, -r * .45, 2.4, 2, vol=0, ink=False, lift=1)
        for j, x in enumerate((-20, -10, 0, 10, 20)): a.P(lid, x - 3, -h - 4 + abs(x) * .16, x * 1.25, -h - 15 + abs(x) * .3, x + 3, -h - 4 + abs(x) * .16, vol=1)
        a.gem(gem_, 0, -h - 6, 2.4)
eye('north', 'ice', 'blue', 'aqua'); eye('watch', 'gold', 'shd', 'viol')
@pic('arc_owl', 11, 6)
def _(a, i, t):
    """сова стерегущего летит с раскрытыми когтями, смотрит вправо"""
    w = (-18, -8, 0, -10, 0, -8)[i]; dn = 1 if i in (2, 3, 4) else 0
    with a.at(0, 6 * dn, 0, 1, -.85 if dn else 1):
        for s, m in ((-1, 'brown'), (1, 'dfur')): a.S(m, -2 + s * 2, -4, -8 + s * 6, -10 + w, -22 + s * 8, -13 + w * 1.3, -30 + s * 8, -4 + w * 1.4, -24 + s * 7, 0 + w, -17 + s * 5, 2 + w * .7, -8 + s * 4, 6, vol=3); [a.l(m, 1, 1.2, -6 + s * 5, 1, -14 + s * 6 - j * 5, -4 + w * (.8 + j * .15)) for j in range(3)]
    a.S('dfur', -20, 3, -8, -5, 6, -7, 14, 0, 8, 9, -6, 10, vol=4); a.P('brown', -18, 2, -30, 1, -29, 9, -17, 8, vol=2); [a.tone('fur', 3, x, y) for x, y in ((-6, 3), (-2, 5), (2, 3), (-4, 7), (4, 6))]
    a.E('dfur', 14, -4, 9, 8.6, vol=3); a.P('dfur', 8, -10, 7, -17, 13, -12, vol=1); a.P('dfur', 16, -12, 21, -17, 20, -9, vol=1); a.E('fur', 17, -4, 6, 6, vol=1, ink=False); a.E('gold', 18, -5, 3, 3, vol=0); a.E(K, 18.6, -5, 1.3, 1.6, vol=0, ink=False); a.P('gold', 21, -3, 26, 0, 21, 1, vol=1); [a.P('gold', x, 8, x + 4, 15, x + 6, 8, vol=1) for x in (-2, 5)]
@pic('arc_fence', 12, 4)
def _(a, i, t):
    """частокол из стрел, воткнутых перед врагом"""
    for j, (x, y, q) in enumerate(((-22, 2, -14), (-11, 7, -6), (1, 9, 3), (12, 7, 9), (22, 1, 16))):
        up = max(0, (22, 10, 0, 0)[i] - 0) * (1 + j % 2 * .4)
        with a.at(x, y - up, q): a.L('wood', 2.6, 0, 0, 0, -27, vol=1); [a.P('red' if j % 2 else 'white', 0, -21, s * 5, -26, s * 5, -33, 0, -28, vol=1) for s in (-1, 1)]
        if not up: a.S('earth', x - 6, y + 1, x, y - 3, x + 6, y + 1, x, y + 3, vol=1)
@pic('arc_wheel', 8, 5)
def _(a, i, t):
    """колесо судьбы: обод, спицы и пять знаков"""
    k = (.35, .75, 1.05, 1, 1)[i]
    with a.at(0, 0, i * 7, k):
        for w, T, M_ in ((9, 0, 'dgold'), (6, 2, 'gold'), (2, 4, 'gold')): ring(a, 0, 0, 36, 36, M_, T, w)
        for j in range(10): u, v = d(j * 36); a.L('gold', 2.8, u * 9, v * 9, u * 32, v * 32, vol=1)
        ring(a, 0, 0, 22, 22, 'dgold', 2, 2.6); a.E('gold', 0, 0, 9, 9, vol=3); a.gem('ruby', 0, 0, 4)
        for j in range(5): u, v = d(j * 72); a.E('navy', u * 36, v * 36, 7.6, 7.6, vol=2); a.star(u * 36, v * 36, 'glow', 3)
# ---- стрелы: остриё вправо, середина в (0, 0)
def arrow_(a, L, sh, head, fl, w=3, hw=6, hl=13):
    a.L(sh, w, -L, 0, L - 6, 0, vol=1); a.P(head, L - 8, -hw, L + hl - 6, 0, L - 8, hw, L - 4, 0, vol=2); [a.P(fl, -L + 9, 0, -L - 1, s * hw * 1.1, -L - 8, s * hw * 1.1, -L, 0, vol=1) for s in (-1, 1)]
@pic('arc_bolt', 14, 3)
def _(a, i, t):
    """пробивающая стрела: гранёное жало и рассечённый воздух"""
    for s in (-1, 1): a.S('white', 25, s * 3, 4, s * (9 + i), -22 - i * 5, s * (12 + i), -8, s * (6 + i), vol=1); a.S('steel', 0, s * 11, -20, s * (17 + i), -38 - i * 3, s * (17 + i), -18, s * 13, vol=1)
    arrow_(a, 23, 'hiron', 'steel', 'blue', 4, 7, 17); a.l('white', 4, 1.2, 18, -2, 30, 0); a.L('gold', 3.4, 13, -3, 13, 3, vol=1)
@pic('arc_fate', 12, 4)
def _(a, i, t):
    """неотвратимая: большая золотая стрела с крылатым остриём и огненным шлейфом"""
    for j in range(3): z = 6 * math.sin(i * 1.57 + j * 2); a.S(('dawnc', 'gold', 'white')[j], 12, -6 + j * 2, -20, -9 + j * 2.4 + z * .3, -60 + j * 13 - (i + j) % 3 * 4, z * .5, -20, 9 - j * 2.4 + z * .3, 12, 6 - j * 2, vol=1, ink=j == 0, lift=1)
    arrow_(a, 28, 'gold', 'gold', 'red', 4.4, 9, 20); [a.S('gold', 18, s * 4, 14, s * 13, 3, s * 17, 8, s * 9, 9, s * 4, vol=2) for s in (-1, 1)]; a.gem('ruby', 21, 0, 3); a.l('white', 4, 1.2, -18, -1, 14, -1)
@pic('arc_rain')
def _(a, i, t):
    with a.at(0, -16, 90, .82): arrow_(a, 17, 'wood', 'steel', 'blue', 3, 6, 13); a.L('gold', 3, 8, -2.4, 8, 2.4, vol=1)
@pic('arc_shot')
def _(a, i, t): arrow_(a, 15, 'wood', 'steel', 'blue', 2.8, 5.4, 12); a.L('gold', 3, 7, -2.4, 7, 2.4, vol=1)
@pic('arc_firearrow', 13, 4)
def _(a, i, t):
    for j in range(4): z = 3 * math.sin(i * 1.57 + j * 1.9); a.S(('red', 'flame', 'gold', 'white')[j], 22 - j * 2, 0, 8, -10 + j * 2.4 + z * .3, -14, -7 + j * 1.7 + z, -36 + j * 9 - (i + j) % 2 * 4, z, -14, 7 - j * 1.7 + z * .6, 8, 10 - j * 2.4, vol=1, ink=j == 0, lift=j > 0)
    a.L('wood', 2.6, -14, 0, 14, 0, vol=1); a.P('steel', 13, -5, 28, 0, 13, 5, 17, 0, vol=1)
@pic('arc_icearrow', 10, 3)
def _(a, i, t):
    a.P('frost', -14, -7, 6, -9, 14, -6, 33, 0, 14, 6, 6, 9, -14, 7, -8, 0, vol=2); a.P('ice', -2, -4, 12, -4, 24, 0, 12, 4, -2, 4, vol=1, ink=False); a.l('white', 4, 1.6, 0, -5, 16, -3); [a.P('frost', x, s * 6, x - 13, s * (15 - x * .2), x + 5, s * 8, vol=1) for x in (-8, 4) for s in (-1, 1)]; a.L('wood', 2.6, -28, 0, -10, 0, vol=1)
    [a.P('white', -30 - j * 8, y - 3, -27 - j * 8, y, -30 - j * 8, y + 3, -33 - j * 8, y, vol=0) for j, y in enumerate(((-6, 5, -2), (4, -5, 3), (-2, 7, -6))[i])]
@pic('arc_moonarrow', 11, 3)
def _(a, i, t):
    """лунная стрела: остриё — серебряный полумесяц"""
    a.S('moonc', -6, -5, -26, -3 + i, -44 - i * 4, 0, -26, 4 - i, -6, 5, vol=1, lift=1); a.l('white', 4, 1.8, -34, 0, -8, 0); a.L('silver', 3, -18, 0, 14, 0, vol=1); a.S('pearl', 10, -16, 24, -12, 32, 0, 24, 12, 10, 16, 18, 7, 20, 0, 18, -7, vol=3); a.l('white', 4, 1.4, 22, -10, 28, 0); a.gem('ice', 14, 0, 2.6); a.star(-24 - i * 5, -9, 'white', 2); a.star(-14 - i * 4, 9, 'white', 1)
@pic('arc_bomb', 14, 4)
def _(a, i, t):
    """стрела с пороховой бочкой и горящим фитилём"""
    a.L('wood', 3, -24, 0, 16, 0, vol=1); a.P('steel', 16, -5, 29, 0, 16, 5, vol=1); [a.P('red', -20, 0, -28, s * 6, -32, s * 6, -26, 0, vol=1) for s in (-1, 1)]; a.S('leath', -5, -9, 5, -10.4, 14, -9, 15, 0, 14, 9, 5, 10.4, -5, 9, -6, 0, vol=4); [a.L('hiron', 2.6, x, -9.6, x, 9.6, vol=1) for x in (0, 10)]
    a.L('linen', 2, 4, -10, 1, -16, -5, -18, vol=1); star_(a, 9 + i % 2 * 2, 4, 'flame', 6, i * 20, vol=0) if 0 else None
    with a.at(-7, -19): star_(a, 8 + i % 2 * 3, 3.4, 'flame', 6, i * 24, vol=1); a.E('white', 0, 0, 2.4, 2.4, vol=0, ink=False, lift=1)
@pic('arc_nail', 8, 1)
def _(a, i, t):
    """тёмная стрела, вбитая в тень"""
    with a.at(0, 0, 16): a.L('shd', 3.4, 0, -4, 0, -34, vol=1); a.P('viol', -4, -6, 0, 2, 4, -6, vol=1); [a.P('dusk', 0, -28, s * 6, -34, s * 6, -42, 0, -35, vol=1) for s in (-1, 1)]; [a.l('viol', 3, 1.4, -1.6, y, 1.6, y - 2) for y in (-12, -18, -24)]
    [a.P('viol', x, y, x - 4 * k, y - 2, x - 13 * k, y + 2 * e, x - 4 * k, y + 1.6, vol=0) for x, y, k, e in ((-2, 1, 1, 1), (3, 1, -1, 1), (0, 3, 1, 2.4), (2, 3, -1, 2))]
@pic('arc_webball', 10, 4)
def _(a, i, t):
    [a.l('white', 4, 1.4, -8, y, -34, y * 1.6 + 2 * math.sin(i * 1.57 + y)) for y in (-6, 0, 6)]; a.E('silver', 0, 0, 12, 11, vol=4)
    for j in range(4): q = j * 45 + i * 15; a.l('white', 4, 1.3, *[v for z in (-10, 0, 10) for v in (d(q)[0] * z + d(q)[1] * 3 * (z == 0), d(q)[1] * z - d(q)[0] * 3 * (z == 0))])
    a.S('moonc', -3, -6, 5, -4, 6, 4, -2, 6, 2, 0, vol=1, lift=1)
# ---- дым и туман: плотные пиксельные клубы
def cloud(key, m, dark, extra=None):
    @pic('arc_smoke_' + key, 5, 4)
    def _(a, i, t):
        q = t * math.tau; B = ((-20, 2, 11), (18, 4, 12), (-7, -8, 14), (10, -10, 13), (0, 5, 13), (-26, -4, 7), (27, -5, 7), (2, -20, 8))
        for x, y, r in B: a.E(m, x + 1.6 * math.sin(q + x), y + 1.4 * math.cos(q + x * 1.7), r, r * .82, vol=3)
        for x, y, r in B[:5]: a.E(m, x + 1.6 * math.sin(q + x) - r * .1, y + 1.4 * math.cos(q + x * 1.7) - r * .1, r * .8, r * .62, vol=3, ink=False, lift=1 if y < 0 else 0)
        for j in range(3): x, y = (-13, 9, -2)[j], (-3, -6, 6)[j]; z = q + j * 2; a.l(m, 1, 1.3, *[v for e in range(7) for v in (x + (1 + e * .8) * math.cos(z + e * .9), y + (1 + e * .6) * math.sin(z + e * .9))])
        if extra: extra(a, i, t)
def skulls_(a, i, t): [a.E('acid', x, y - (i * 5 + j * 6) % 20, 2.4, 2.4, vol=1, lift=1) for j, (x, y) in enumerate(((-14, -10), (4, -14), (19, -6)))]; smallskull(a, 1, -4, 1.2, 4 * math.sin(t * math.tau), 'acid', 'black')
cloud('grey', 'smk', 0); cloud('acid', 'acid', 0, skulls_); cloud('fog', 'fog', 0, lambda a, i, t: [a.l('white', 4, 1.6, x, y, x + 8 + i, y - 1, x + 16, y) for x, y in ((-24, 9), (6, 10), (-12, -16))])
@pic('arc_puff_viol', 11, 6)
def _(a, i, t):
    """плащ-невидимка: вихрь смыкается вокруг стрелка и тает"""
    k = (.7, 1, 1.08, 1, .8, .55)[i]
    for j in range(9 if i < 4 else 6): q = math.radians(j * 40 + i * 28); r = 23 * k; x, y = r * math.cos(q), -26 + 24 * k * math.sin(q); s = (9 - j % 3 * 1.4) * (1 if i < 4 else .66); a.E('shd', x, y, s, s * .9, vol=3)
    for j in range(3): q0 = j * 120 + i * 40; a.l('viol', 2, 2, *[v for e in range(7) for v in ((9 + e * 2) * k * d(q0 + e * 18)[0], -26 + (9 + e * 2) * k * d(q0 + e * 18)[1])])
@pic('arc_leaves', 11, 6)
def _(a, i, t):
    """вихрь листьев"""
    for j in range(11):
        q = j * 137 + i * 34; y = 2 - j * 5.4; r = 17 + 11 * math.sin(j * 1.3 + 1); u, v = d(q); x = u * r; y += v * 5
        with a.at(x, y, q + 60, 1 if v > -.4 else .8): a.S(('green', 'lime', 'moss', 'ginger')[j % 4 if j % 7 else 3], -7, 0, -1, -4.4, 7, 0, -1, 4.4, vol=1); a.l('lime', 4, 1, -5, 0, 5, 0)
@pic('arc_roots', 11, 5)
def _(a, i, t):
    """корни с листьями оплетают ноги"""
    k = (.3, .65, 1.06, 1, 1)[i]
    for x, h, q in ((-25, 24, 13), (25, 26, -13), (-13, 30, 8), (14, 28, -9), (0, 19, 4)): a.L('bark', 4.6, x, 6, x + q * .2, 4 - h * .5 * k, x + q, 4 - h * k, vol=2); a.L('bark', 2.8, x + q, 4 - h * k, x + q * 1.9, 1 - h * k * .8, vol=1); [a.S('lime', x + q * e, 4 - h * k * e, x + q * e + s * 6, -h * k * e - 1, x + q * e + s * 9, 4 - h * k * e, x + q * e + s * 5, 7 - h * k * e, vol=1) for e, s in ((.6, 1), (1, -1))]
    [a.S('bark', x - 9, 8, x, 3, x + 9, 8, x, 11, vol=2) for x in (-18, 0, 18)]
# ---- огонь, взрыв, звёзды
@pic('arc_boom', 13, 7)
def _(a, i, t):
    """взрыв бочки: огонь, потом дым; без красных клякс"""
    R = (12, 27, 36, 34, 0, 0, 0)[i]; y0 = -14
    P_ = ((-22, 6), (20, 8), (-14, -15), (15, -17), (0, 8), (2, -26), (-29, -6), (29, -7), (0, -6))
    if i >= 2:
        s = (0, 0, .8, .95, 1.05, 1.12, 1.15)[i]
        for x, y in P_[:8]: r = (0, 0, 13, 15, 14, 10, 6)[i]; a.E('coal' if i < 4 else 'smk', x * s, y0 + y * s - (i - 2) * 4, r, r * .86, vol=4, lift=1 if i < 4 else 0)
    if R:
        with a.at(0, y0): star_(a, R + 5, R * .66, 'flame', 9, i * 9, vol=2); star_(a, R * .8, R * .5, 'gold', 9, i * 9 + 8, vol=0, ink=False, lift=1); (star_(a, R * .56, R * .34, 'white', 8, i * 13, vol=0, ink=False, lift=1) if i < 3 else None)
    if i >= 3: [a.P('wood', x * k, y0 + y * k + 5 * (i - 3), x * k + 7, y0 + y * k - 3 + 5 * (i - 3), x * k + 8, y0 + y * k + 5 * (i - 3), x * k + 1, y0 + y * k + 3 + 5 * (i - 3), vol=1) for x, y in ((-30, -20), (26, -28), (34, 2), (-36, 6)) for k in ((0, 0, 0, 1, 1.15, 1.25, 1.3)[i],)]
@pic('arc_star', 10, 4)
def _(a, i, t):
    """падающая звезда смотрит вправо, за ней хвост"""
    for j in range(3): a.S(('navy', 'blue', 'glow')[j], 4, -9 + j * 3, -20 + j * 2, -6 + j * 2, -46 + j * 9 - (i + j) % 2 * 5, 0, -20 + j * 2, 6 - j * 2, 4, 9 - j * 3, vol=1, ink=j == 0, lift=1)
    a.P('gold', *[v for j in range(10) for v in ((15 if j % 2 == 0 else 6.4) * d(90 + j * 36 + i * 18)[0], (15 if j % 2 == 0 else 6.4) * d(90 + j * 36 + i * 18)[1])], vol=2); a.E('white', 0, 0, 5, 5, vol=0, ink=False); [a.star(-22 - j * 9, (-1) ** (i + j) * 10, 'white', 2 - j % 2) for j in range(2)]
@pic('arc_starhit', 13, 7)
def _(a, i, t):
    """звезда разбилась: осколки-звёздочки и ночной свет, без огня"""
    R = (12, 28, 34, 20, 0, 0, 0)[i]; y0 = -16
    with a.at(0, y0):
        if R: star_(a, R, R * .36, 'gold', 5, i * 12, vol=1); star_(a, R * .6, R * .26, 'white', 5, i * 12, vol=0, ink=False, lift=1)
        if i > 1:
            for j in range(6): u, v = d(j * 60 + 20); r = (0, 0, 27, 32, 36, 38, 39)[i]; s = (0, 0, 5, 7, 6, 4.4, 3)[i]; a.P('gold' if j % 2 else 'ice', *[w for e in range(10) for w in (u * r + (s if e % 2 == 0 else s * .42) * d(e * 36 + i * 20)[0], v * r * .86 + (i - 2) ** 2 * .7 + (s if e % 2 == 0 else s * .42) * d(e * 36 + i * 20)[1])], vol=1)
@pic('arc_phoenix', 13, 8)
def _(a, i, t):
    """феникс летит вправо: взмах настоящих перьевых крыльев, кончики горят; длинный хвост из трёх перьев с огненными глазками, хохолок, изогнутая шея"""
    from gearkit import plume
    import fire as F
    q0, k = ((18, 1.), (6, 1.02), (-34, .9), (-96, .8), (-150, .92), (-172, 1.), (-140, .86), (-40, .84))[i]; b = (3, 2, 0, -2, -3, -3, -1, 1)[i]; W = math.sin(t * math.tau)
    def wing(x, y, s, m, n, tip, lift):
        g = lambda e: q0 + (-88 - q0) * e
        for j in range(8):
            e = j / 7; L = (41 - 17 * e) * s * k; u, v = d(g(e)); F.fire(a, x - 9 * e + u * L * .92, y + v * L * .92 + 5, 8 * s, 11 * s, (t + j * .27) % 1, 'flame', 30 + j, cup=True) if j % 2 == 0 else 0
        for j in range(8): e = 1 - j / 7; plume(a, m, x - 9 * e, y, g(e), (41 - 17 * e) * s * k, 8.4 * s, tip, lift)
        for j in range(6): e = 1 - j / 5; plume(a, n, x - 7 * e, y, g(e * .94), (23 - 8 * e) * s * k, 7.4 * s, None, 1 + lift)
        for j in range(4): e = 1 - j / 3; u, v = d(g(e * .7)); a.E('gold', x - 4 * e + u * 6 * s, y + v * 6 * s, 3.8 * s, 3.4 * s, vol=1, lift=1)
    for j, (y, L, m) in enumerate(((-4, 40, 'red'), (8, 42, 'red'), (2, 54, 'flame'))):                      # хвост: длинные горящие перья, на конце каждого язык пламени
        z = 4 * math.sin(t * math.tau - 1.2 + j); q = -90 + (y - 2) * -1.5 - z; u, v = d(q); X, Y = -10 + u * L, y * .5 + b + v * L
        for e in (.72, .98): F.fire(a, -10 + u * L * e, y * .5 + b + v * L * e + 6, 11, 14, (t + j * .3 + e) % 1, 'flame', 50 + j, cup=True)
        plume(a, m, -9, y * .5 + b, q, L, 10, 'gold'); a.E('gold', X + 6, Y - v * 6, 3, 2.4, vol=0, ink=False, lift=1); a.E('red', X + 6, Y - v * 6, 1.5, 1.2, vol=0, ink=False)
    with a.at(7, b - 3): wing(0, 0, .84, 'red', 'red', 'flame', -1)
    a.S('flame', -14, 1 + b, -4, -6 + b, 7, -8 + b, 15, -11 + b * .6, 20, -18 + b * .3, 27, -21 + b * .3, 33, -17 + b * .3, 31, -11 + b * .4, 25, -6 + b * .6, 18, 1 + b, 8, 6 + b, -4, 5 + b, vol=4); a.S('gold', 2, 3.4 + b, 10, 3 + b, 18, -3 + b, 24, -10 + b * .5, 20, -9 + b * .5, 11, -2 + b, vol=1, ink=False, lift=1)
    y = -15.6 + b * .3
    for j in range(4): a.S(('gold', 'flame', 'red', 'red')[j], 28 - j * 2, y - 4, 22 - j * 5, y - 15 + j * 3 + W, 14 - j * 4, y - 16 + j * 6 + W * 2, 17 - j * 2, y - 9 + j * 4, 24 - j * 2, y - 1, vol=2)
    a.S('dgold', 31, y - 3.4, 36, y - 3, 39.4, y + 1, 38.4, y + 5, 35.6, y + 2, 31.4, y + 2.6, vol=2); a.P('red', 24, y - 3.4, 32, y - 1.2, 25, y + .6, vol=0, ink=False); a.E('white', 29, y - 1.2, 2, 1.7, vol=0, ink=False); a.tone(K, 0, 29.4, y - 1.2)
    with a.at(2, b - 2): wing(0, 0, 1.08, 'red', 'flame', 'gold', 0)
@pic('arc_feather', 7, 4)
def _(a, i, t):
    with a.at(0, 0, (-24, 0, 24, 0)[i]): a.S('red', 0, -11, 6, -3, 3, 7, 0, 10, -4, 6, -5, -4, vol=2); a.S('gold', 0, -6, 3, 0, 0, 6, -2, 0, vol=0, ink=False, lift=1); a.l('dgold', 1, 1.2, 0, -8, 0, 13)
# ---- луна, мороз
@pic('arc_moon', 5, 4)
def _(a, i, t):
    """серебряный месяц с ликом и подвесками из инея"""
    y = -26; a.S('pearl', *[v for j in range(13) for v in (25 * d(200 - j * 27.5)[0], y + 25 * d(200 - j * 27.5)[1])], *[v for j in range(9) for v in (9 + 18 * d(-120 + j * 37)[0], y - 3 + 18 * d(-120 + j * 37)[1])], vol=5) if 0 else None
    a.E('pearl', 0, y, 25, 25, vol=5); a.E('white', -12, y - 10, 5, 4, vol=0, ink=False, lift=1); [a.E('pearl', x, y + v, r, r * .86, vol=1, ink=False, lift=-1) for x, v, r in ((-14, 5, 4), (-4, 15, 3.4), (-18, -5, 2.6))]
    im = a.img; q = (XX - (OX + 31 + 10)) ** 2 + (YY - (OY + 60 + y - 4)) ** 2; im[q < 19.4 ** 2] = 0; e = (q >= 19.4 ** 2) & (q < 20.8 ** 2) & (im[..., 3] > 0); im[e] = (*INK, 255)
    for j, (x, L) in enumerate(((-9, 9), (0, 13), (9, 8))): z = math.sin(t * math.tau + j); a.l('silver', 3, 1, x, y + 24, x + z, y + 25 + L); a.P('ice', x + z, y + 25 + L, x + z + 3, y + 29 + L, x + z, y + 35 + L, x + z - 3, y + 29 + L, vol=1)
    a.star(15, y - 6, 'white', 3 if i % 2 else 2); a.star(6, y + 3, 'white', 1)
@pic('arc_moonblade')
def _(a, i, t): a.S('pearl', -20, -22, -4, -26, 12, -20, 22, -6, 23, 9, 15, 23, 17, 6, 10, -7, -2, -15, vol=4); a.l('white', 4, 1.8, -8, -22, 10, -17, 19, -4, 20, 8); a.l('ice', 2, 1.4, -10, -18, 4, -11, 13, 0, 15, 12)
@pic('arc_gust', 12, 5)
def _(a, i, t):
    """порыв стужи: завитки ветра со снежинками, вправо"""
    for j, (y, L, m) in enumerate(((-17, 30, 'ice'), (-4, 40, 'white'), (10, 34, 'ice'))):
        x = -26 + (i * 5 + j * 4) % 12; pts = [v for e in range(8) for v in (x - 10 + L * e / 7, y + 3 * math.sin(e * .9 + i))]; q = [v for e in range(8) for v in (x - 10 + L + 7 * math.sin(e * .68), y - 7 + 7 * math.cos(e * .68) + 3 * math.sin(6.3 + i) * (e == 0))]; a.L(m, 4, *pts, *q, vol=1)
    for j in range(7): x, y = -30 + (j * 19 + i * 13) % 68, -24 + (j * 17) % 46; a.star(x, y, 'white', 2 + j % 2)
# ---- тень, путы, паутина
@pic('arc_shadow', 6, 4)
def _(a, i, t):
    """тень врага, распластанная по земле, бьётся под стрелой"""
    s = 2 * math.sin(t * math.tau); a.S('shd', -4, -5, 10, -10, 22, -9 + s, 31, -15 + s, 36, -9, 45, -9, 51, -2, 45, 5, 36, 5, 32, 12 - s, 22, 7, 10, 8, -4, 5, vol=0, lift=-1); [a.L('shd', 3.6, 30, k * 7, 37 + s, k * 15, 45, k * (17 - s * .5), vol=0, lift=-1) for k in (-1, 1)]; [a.E('viol', 44, y, 1.8, 1.4, vol=0, ink=False, lift=1) for y in (-4, 1)]
def rope(a, x0, y0, x1, y1, n=8, sag=5):
    for j in range(n): u = (j + .5) / n; x = x0 + (x1 - x0) * u; y = y0 + (y1 - y0) * u + sag * math.sin(u * math.pi); a.E('wood', x, y, abs(x1 - x0) / n * .66, 2.8, vol=2); a.l('wood', 4, 1.1, x - 1.4, y + 1, x + 1.4, y - 1.4)
@pic('arc_rope', 12, 5)
def _(a, i, t):
    """верёвка обматывает врага, спереди узел"""
    for k, (y, w) in enumerate(((-13, 19), (-25, 19), (-37, 15))):
        if k <= i: rope(a, -w, y, w, y - 2, 8, 5)
    if i > 2: a.S('wood', -6, -23, 0, -27, 6, -23, 5, -16, -5, -16, vol=3); a.L('wood', 3.4, -3, -17, -8, -8, -7, -2, vol=1); a.L('wood', 3.4, 3, -17, 8, -9, 10, -3, vol=1)
@pic('arc_ropeseg')
def _(a, i, t): a.E('wood', 0, 0, 5, 2.6, vol=2); a.l('wood', 4, 1, -1.6, 1, 1.6, -1.4)
@pic('arc_cocoon', 10, 6)
def _(a, i, t):
    """нити луны стягивают врага коконом до груди"""
    h = (6, 14, 24, 33, 36, 36)[i]
    a.S('pearl', -17, 6, -20, -h * .45, -15, -h * .9, -5, -h - 1, 7, -h, 16, -h * .85, 20, -h * .4, 17, 6, 0, 10, vol=4)
    for j in range(5):
        y = 4 - j * 8
        if -y < h - 1: a.l('white', 4, 1.7, -19 + j, y, -6, y + 4, 7, y + 3, 19 - j, y - 2); a.l('moonc', 2, 1.2, -18 + j, y + 3, -5, y + 7, 8, y + 6, 18 - j, y + 1)
    a.l('white', 4, 1.4, -12, 5, 8, -h + 3); a.l('white', 4, 1.4, 12, 5, -8, -h + 3); [a.L('white', 1.6, k * 17, 4, k * 33, 13, vol=0) for k in (-1, 1)]
# ---- чары на луке
def rune(key, m, f):
    @pic('arc_rune_' + key, 8, 4)
    def _(a, i, t):
        a.P('gold', *[v for j in range(8) for v in (12 * d(j * 45 + 22)[0], 12 * d(j * 45 + 22)[1])], vol=1); a.P('dusk', *[v for j in range(8) for v in (9.4 * d(j * 45 + 22)[0], 9.4 * d(j * 45 + 22)[1])], vol=0, ink=False); f(a, i, t)
rune('fire', 'flame', lambda a, i, t: flames(a, 0, 5, .72, 'flame', t, 3)); rune('ice', 'ice', lambda a, i, t: [a.l('white' if j else 'ice', 4, 1.8, -6.4 * d(j * 60)[0], -6.4 * d(j * 60)[1], 6.4 * d(j * 60)[0], 6.4 * d(j * 60)[1]) for j in range(3)])
rune('moon', 'viol', lambda a, i, t: (a.E('viol', -1, 0, 6.4, 6.4, vol=1, lift=1), a.E('dusk', 2, -1.4, 5, 5, vol=0, ink=False)))
@pic('arc_storm', 6, 4)
def _(a, i, t):
    q = t * math.tau
    for x, y, r in ((-26, 2, 10), (24, 3, 11), (-13, -7, 13), (9, -9, 14), (0, 4, 12), (-37, 5, 7), (37, 5, 7)): a.E('storm', x + 1.4 * math.sin(q + x), y + 1.2 * math.cos(q + x), r, r * .8, vol=3)
    if i % 2: a.P('gold', -4, 8, 4, 8, 0, 14, 5, 14, -5, 25, -2, 17, -7, 17, vol=0, lift=1)
@pic('arc_zap', 14, 3)
def _(a, i, t):
    s = (1, -1, 1)[i]; w = (7, 6, 3)[i]; q = [(12, -104), (-6, -72), (8, -66), (-10, -34), (5, -29), (0, 0)]
    for m, k in (('gold', 1), ('white', .5)): a.P(m, *[v for x, y in q for v in (x * s - w * k * (y < -1), y)], *[v for x, y in q[-2::-1] for v in (x * s + w * k, y - 2)], vol=0, ink=k == 1, lift=1)
def acell(key, col, col2):
    im = np.zeros((N, N, 4), np.uint8)
    for y in range(-35, 36):
        for x in range(-31, 32):
            e = max(abs(x) / 31, (abs(y) + abs(x) * .577) / 35.8)
            if e <= .97 and (e > .88 and (x + y) % 2 == 0 or e <= .88 and x % 5 == 0 and (y + x // 5 * 3) % 6 == 0): im[OY + 60 + y, OX + 31 + x] = (*(col if e > .88 else col2), 255)
    P[key] = [Image.fromarray(im)]; SPEC[key] = 8
acell('arc_cell_amber', (255, 190, 92), (255, 226, 160)); acell('arc_cell_blue', (140, 196, 236), (223, 242, 255))
if __name__ == '__main__': main('arc')
