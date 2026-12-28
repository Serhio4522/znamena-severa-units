"""Картинки способностей и критов паладинов: python -B hero/props_pal.py -> props_pal.png и props_pal.json
Точка (0, 0) — земля под предметом; у вспышек, лучей и летящих вещей — их середина."""
import props
from props import *
from props import pic, main
from gearkit import ring, smallskull, flames
from heroes import emblem, feather, K, INK, M
from types import SimpleNamespace
M.setdefault('halo_', ramp('8a5a1c', 'd09a3c', 'f4d27a', 'fff0b8', 'ffffff'))
import looks_pal
from looks_pal import ALL as _L
props.P.clear(); props.SPEC.clear()
_p = SimpleNamespace(sway=0, t=0, pose='idle', f=0, blink=0, hurt=0, light=0)
# ---- щиты: у каждого героя его собственный
def shield(key, uid, s=1.35):
    U = next(u for u in _L if u.id == 'hero_paladin_' + uid)
    @pic('pal_sh_' + key)
    def _(a, i, t):
        with a.at(0, -26, 0, s): U.off_(a, _p, U())
for k in ('obet', 'bastion', 'nepreklonny', 'posledniy', 'zastupnik', 'brat', 'otets'): shield(k, k)
# ---- вспышки попадания: зубчатая звезда разлетается осколками, без колец
def star_(a, r, r2, m, n=8, q0=0, **k): a.P(m, *[v for j in range(2 * n) for v in ((r * (1 if j % 4 == 0 else .74) if j % 2 == 0 else r2) * d(q0 + j * 180 / n)[0], (r * (1 if j % 4 == 0 else .74) if j % 2 == 0 else r2) * d(q0 + j * 180 / n)[1])], **k)
def bits_(a, n, r, s, m, q0=0):
    for j in range(n):
        x, y = d(q0 + j * 360 / n); q = r * (1 + .22 * (j % 3 - 1)); a.P(m, x * (q + s * 2), y * (q + s * 2), x * q - y * s, y * q + x * s, x * (q - s), y * (q - s), x * q + y * s, y * q - x * s, vol=1)
class _up:
    """то же рисование, сдвинутое вверх: середина картинки выше точки опоры"""
    def __init__(s, a, y): s.a, s.y = a, y
    def P(s, m, *q, **k):
        with s.a.at(0, -s.y): s.a.P(m, *q, **k)
def hit(key, m, core='white', big=1.):
    @pic('pal_hit_' + key, 15, 6)
    def _(a, i, t):
        R = big * (12, 25, 33, 0, 0, 0)[i]
        if R: star_(a, R, R * .4, m, 8, i * 8, vol=1); star_(a, R * .56, R * .26, core, 8, i * 8 + 10, vol=0, ink=False, lift=1)
        if i == 2: bits_(a, 8, 34 * big, 2, m, 24)
        if i == 3: bits_(a, 8, 27 * big, 4.6, m, 16); star_(a, 13 * big, 5, core, 4, 0, vol=0)
        if i == 4: bits_(a, 8, 35 * big, 3.4, m, 20)
        if i == 5: bits_(a, 8, 40 * big, 2, m, 24)
hit('gold', 'gold'); hit('steel', 'steel'); hit('red', 'blood', 'ruby'); hit('dawn', 'dawnc'); hit('lime', 'lime')
@pic('pal_flash', 14, 6)
def _(a, i, t):
    """свет, отражённый щитом-зеркалом"""
    R = (24, 48, 70, 72, 0, 0)[i]; a = _up(a, 26)
    if R:
        star_(a, R, R * .3, 'dawnc', 12, i * 5, vol=0, lift=1); star_(a, R * .8, R * .27, 'gold', 12, i * 5, vol=0, ink=False, lift=1); star_(a, R * .56, R * .3, 'white', 12, i * 5 + 15, vol=0, ink=False, lift=1)
    if i >= 3: bits_(a, 12, (0, 0, 0, 50, 50, 56)[i], (0, 0, 0, 3, 5, 3)[i], 'gold', 15); bits_(a, 12, (0, 0, 0, 40, 40, 52)[i], (0, 0, 0, 2, 3.4, 2)[i], 'white', 0)
# ---- свет
@pic('pal_shaft', 9, 4)
def _(a, i, t):
    """столп света: ступенчатый, по нему сыплются искры"""
    for x, w, h, m, l in ((-19, 5, 62, 'dawnc', 1), (19, 5, 54, 'dawnc', 1), (-14, 6, 84, 'gold', 1), (14, 6, 76, 'gold', 1), (-8, 7, 95, 'glow', 0), (8, 7, 101, 'glow', 0), (0, 10, 105, 'white', 1)):
        h -= (0, 5, 2, 7)[(i + abs(x)) % 4]; a.P(m, x - w / 2 - .6, 3, x - w / 2 - .6, -h + 8, x - w / 2 + 1.4, -h + 8, x - w / 2 + 1.4, -h, x + w / 2 - 1, -h, x + w / 2 - 1, -h + 5, x + w / 2 + .6, -h + 5, x + w / 2 + .6, 3, vol=0, ink=False, lift=l)
    for j in range(10): x = (-19, 17, -11, 12, -6, 20, -15, 7, 15, -8)[j]; y = -100 + ((j * 23 + i * 24) % 96); a.star(x, y, 'white' if abs(x) > 9 else 'gold', 1 + (j % 3 == 0))
    a.S('gold', -30, 3, -14, -2, 0, -4, 14, -2, 30, 3, 14, 8, 0, 10, -14, 8, vol=1); a.S('white', -18, 3, 0, 0, 18, 3, 0, 6, vol=0, ink=False, lift=1)
@pic('pal_sunground')
def _(a, i, t):
    """знак солнца, проступивший на земле"""
    for j in range(16):
        x, y = d(j * 22.5); L = 72 if j % 2 == 0 else 58; w = 5.4 if j % 2 == 0 else 3.6
        with a.at(0, 0, 0, 1, .62): a.P('gold' if j % 2 == 0 else 'dawnc', x * 34 - y * w, y * 34 + x * w, x * L, y * L, x * 34 + y * w, y * 34 - x * w, vol=1)
    ring(a, 0, 0, 30, 18.6, 'gold', 2, 4); ring(a, 0, 0, 30, 18.6, 'gold', 3, 1.8); ring(a, 0, 0, 20, 12.4, 'dawnc', 2, 2.4)
@pic('pal_sun', 7, 4)
def _(a, i, t):
    """солнце с ликом золотой маски"""
    y = -26
    for j in range(16): u, v = d(j * 22.5 + i * 5.6); L = 35 if j % 2 == 0 else 29; w = 4.6 if j % 2 == 0 else 3.2; a.P('dawnc' if j % 2 else 'gold', u * 20 - v * w, y + v * 20 + u * w, u * L, y + v * L, u * 20 + v * w, y + v * 20 - u * w, vol=1)
    a.E('dawnc', 0, y, 22, 22, vol=2); a.E('gold', 0, y, 19, 19, vol=4)
    for k in (-1, 1): a.S('dgold', k * 3, y - 6, k * 8, y - 9, k * 13, y - 6, k * 8, y - 7, vol=0, ink=False, lift=-1); a.S(K, k * 4, y - 2, k * 8, y - 4.6, k * 12, y - 2, k * 8, y, vol=0, ink=False); a.E('white', k * 8, y - 2.4, 1.6, 1.3, vol=0, ink=False, lift=1)
    a.l('dgold', 1, 1.8, 0, y - 6, 1, y + 4, -2, y + 5); a.l('dgold', 0, 1.8, -6, y + 9, 0, y + 11, 6, y + 9); a.gem('ruby', 0, y - 13, 2.6)
@pic('pal_dawn', 6, 3)
def _(a, i, t):
    """солнце встаёт из-за края земли: половина диска и тяжёлые лучи"""
    for j in range(11): u, v = d(-90 + 18 * j); L = (70, 58)[j % 2] + (i + j) % 3 * 2; w = (6.4, 4.4)[j % 2]; a.P(('gold', 'dawnc')[j % 2], u * 34 - v * w, v * 34 + u * w, u * L, v * L, u * 34 + v * w, v * 34 - u * w, vol=1)
    a.P('dawnc', *[v for j in range(19) for v in (30 * d(-90 + j * 10)[0], 30 * d(-90 + j * 10)[1])], vol=3); a.P('gold', *[v for j in range(19) for v in (24 * d(-90 + j * 10)[0], 24 * d(-90 + j * 10)[1])], vol=2, ink=False, lift=1); a.P('white', *[v for j in range(19) for v in (14 * d(-90 + j * 10)[0], 14 * d(-90 + j * 10)[1])], vol=0, ink=False, lift=1)
    [a.S('white', x, y, x + 9, y - 3, x + 20, y, x + 9, y + 3, vol=1) for x, y in ((-44, -5), (22, -7), (-12, 1))]
def beam(key, m, h, core='white'):
    @pic('pal_beam_' + key, 16, 4)
    def _(a, i, t):
        """звено луча длиной 24 точки, края языками"""
        xs = [-12 + 3 * j for j in range(9)]; f = lambda x, k: h + (1.6 if h > 8 else 1) * math.sin((x + 12) / 24 * math.tau * 2 + k * t * math.tau)
        for q, M_, l in ((1, m, 0), (.68, m, 1), (.36, core, 1)): a.P(M_, *[v for x in xs for v in (x, -f(x, 1) * q)], *[v for x in xs[::-1] for v in (x, f(x, -1) * q)], vol=0, ink=False, lift=l)
        for s in (-1, 1): a.l(m, 0, 1.4, *[v for x in xs for v in (x, s * (f(x, s * -1) + .4))])
beam('zarya', 'dawnc', 8); beam('rassvet', 'gold', 13); beam('sun', 'gold', 6)
@pic('pal_beamhead', 14, 4)
def _(a, i, t): a.S('dawnc', -20, -11, -4, -14, 12, -9, 27 + 2 * (i % 2), 0, 12, 9, -4, 14, -20, 11, -12, 0, vol=2, lift=1); a.S('white', -14, -6, 2, -7, 17, 0, 2, 7, -14, 6, vol=0, ink=False, lift=1); [a.P('gold', x, s * 11, x - 13, s * (17 + (i + x) % 3), x + 7, s * 9, vol=1) for x in (-6, 6) for s in (-1, 1)]
@pic('pal_ray')
def _(a, i, t): a.P('dawnc', 22, 0, 0, -6, -22, -2, -22, 2, 0, 6, vol=1, lift=1); a.P('white', 15, 0, 0, -2.6, -16, 0, 0, 2.6, vol=0, ink=False, lift=1)
@pic('pal_mote', 10, 4)
def _(a, i, t): r = (7, 8, 7, 6)[i]; [a.E('gold', -8 - j * 7, 2 * math.sin(i + j), 5 - j * 1.4, 4 - j, vol=1) for j in (2, 1, 0)]; star_(a, r + 4, r * .55, 'gold', 4, 0, vol=1); a.E('white', 0, 0, r * .5, r * .5, vol=0, ink=False, lift=1)
@pic('pal_lifemote', 10, 4)
def _(a, i, t): [a.E('lime', -8 - j * 7, 2 * math.sin(i + j), 5 - j * 1.4, 4 - j, vol=1) for j in (2, 1, 0)]; a.S('lime', -7, 0, 0, -7, 9, 0, 0, 7, vol=2); a.E('white', 1, -1, 2.6, 2.6, vol=0, ink=False, lift=1)
@pic('pal_lantern', 7, 4)
def _(a, i, t):
    """негасимый фонарь Светоча"""
    y = -24; ring(a, 0, y - 24, 6, 6, 'gold', 1, 4); ring(a, 0, y - 24, 6, 6, 'gold', 3, 2); a.P('gold', -14, y - 12, 0, y - 21, 14, y - 12, vol=2); a.P('dawnc', -11, y - 11, 11, y - 11, 13, y + 13, -13, y + 13, vol=1, lift=1); flames(a, 0, y + 9, 1.3, 'dawnc', t, 3); a.E('white', 0, y + 3, 3.6, 5 + i % 2, vol=0, ink=False, lift=1)
    [a.L('gold', 3, x * .84, y - 12, x, y + 14, vol=1) for x in (-13, 13)]; a.l('dgold', 1, 1.6, 0, y - 12, 0, y + 13); a.P('gold', -16, y + 12, 16, y + 12, 12, y + 19, -12, y + 19, vol=2); a.gem('ruby', 0, y + 15.6, 2)
@pic('pal_hand', 9, 5)
def _(a, i, t):
    """ладонь света ложится сверху: пальцы вниз"""
    k = (.7, .9, 1, 1, 1)[i]
    with a.at(0, -4, 0, k):
        a.S('gold', -9, -40, 9, -40, 11, -28, -11, -28, vol=2); a.S('white', -13, -29, 13, -29, 14, -14, 9, -9, -10, -9, -14, -15, vol=3)
        for x, L, q in ((-10, 13, -6), (-3.6, 16, -2), (3.2, 16, 2), (9.6, 13, 6)): a.L('white', 5.4, x, -13, x + q * .3, -13 + L * .55, x + q * .6, -13 + L, vol=2); a.l('white', 1, 1, x - 1, -13 + L * .5, x + 2, -13 + L * .5)
        a.L('white', 5.4, 13, -25, 19, -18, 18, -9, vol=2); a.S('gold', 0, -26, 3, -21, 7, -19, 3, -17, 0, -12, -3, -17, -7, -19, -3, -21, vol=1); a.l('gold', 3, 1.6, -9, -36, 9, -36)
    if i > 1: [a.star(x, y + (i - 2) * 3, 'gold' if j % 2 else 'white', 2) for j, (x, y) in enumerate(((-18, 2), (18, 0), (-6, 7), (8, 6)))]
@pic('pal_lotus', 9, 6)
def _(a, i, t):
    """живой цветок раскрывается под раненым"""
    k = (.3, .55, .85, 1, 1, 1)[i]
    for s in (-1, 1): a.S('emer', 0, 3, s * 14 * k, -5, s * 31 * k, -3, s * 20 * k, 6, vol=2); a.l('emer', 3, 1.2, s * 4, 2, s * 24 * k, -1)
    for j, q in enumerate((-66, 66, -40, 40, -14, 14)):
        u, v = d(q * k); w = 5.6; L = 27 * k + 3; a.S('lime' if j < 2 else 'white', -v * 2, u * 2, u * L * .55 - v * w, v * L * .55 + u * w, u * L, v * L, u * L * .55 + v * w, v * L * .55 - u * w, v * 2, -u * 2, vol=2); a.l('lime', 2, 1, u * 5, v * 5, u * L * .7, v * L * .7)
    a.E('gold', 0, -5, 6, 4, vol=2)
    if i > 2: [a.star((-16, 12, -4, 20)[j], -18 - ((i * 7 + j * 11) % 30), 'lime' if j % 2 else 'white', 2) for j in range(4)]
# ---- ангел
@pic('pal_angel', 8, 6)
def _(a, i, t):
    """светлый воин с крыльями протягивает руку вниз"""
    w = (0, 5, 9, 6, 1, -3)[i]; y = -30
    with a.at(-31, y - 6 - w * .3): looks_pal.wings('white', 1.22 + w * .012, 2, 'feather', 'gold')(a, SimpleNamespace(sway=w * .7), None)
    a.S('white', -9, y - 6, 9, y - 6, 12, y + 14, 16, y + 30 + w * .3, 6, y + 27, 0, y + 33, -7, y + 27, -16, y + 30 - w * .3, -12, y + 14, vol=4); a.L('gold', 3, -10, y + 7, 10, y + 7, vol=1); [a.l('white', 1, 1.2, x, y + 12, x * 1.4, y + 25) for x in (-6, 0, 6)]
    a.L('white', 6, 7, y - 3, 14, y + 7, 21, y + 14, vol=2); a.E('skin', 23, y + 16, 3.2, 3, vol=1); a.L('white', 6, -7, y - 3, -13, y + 6, vol=2); a.E('skin', -13, y + 8, 3, 3, vol=1); a.P('steel', -15, y + 8, -11, y + 8, -11.6, y + 33, -13, y + 37, -14.4, y + 33, vol=1); a.L('gold', 2.8, -18, y + 9, -8, y + 9, vol=1)
    a.E('blond', 0, y - 17, 9.6, 10, vol=3); a.E('skin', 1, y - 15, 7, 7, vol=2); a.S('blond', -8, y - 16, -7, y - 25, 2, y - 28, 9, y - 23, 8, y - 18, 2, y - 21, -4, y - 19, vol=2); [a.tone(K, 0, x, y - 15, x, y - 14) for x in (-2, 4)]; ring(a, 0, y - 31, 9, 3, 'gold', 1, 3.4); ring(a, 0, y - 31, 9, 3, 'gold', 4, 1.6)
# ---- клятвы
def gaunt(a, m, trim, s, flip=1):
    a.S(m, -34 * flip, -8, -20 * flip, -9, -20 * flip, 9, -34 * flip, 8, vol=3); a.L(trim, 3.4, -20 * flip, -10, -20 * flip, 10, vol=1)
@pic('pal_soul', 8, 4)
def _(a, i, t):
    """дух павшего рыцаря из света: стоит с поднятым мечом, рубит, опускает. Кадры: 0 замах, 1-2 удар, 3 после"""
    m = 'halo_'; q = (-38, 40, 104, 118)[i]; hx, hy = ((9, -40), (17, -33), (18, -24), (15, -21))[i]; ln = (-3, 1, 4, 3)[i]
    for j in range(5): x = -8 + 4 * j; a.S(m, x - 3, -12, x + 3, -12, x + 1.5 + math.sin(j * 2 + i), 1 - (j % 2) * 4, x, 4 - (j % 2) * 5, vol=1, ink=False, lift=-1)
    a.S(m, -10 + ln, -31, 10 + ln, -31, 11, -10, 0, -6, -11, -10, vol=3); a.L('glow', 1.8, ln * .6, -28, 0, -14, vol=0, ink=False, lift=1); a.L('glow', 1.8, -5 + ln * .6, -23, 5 + ln * .6, -23, vol=0, ink=False, lift=1)
    a.L(m, 6, 8 + ln, -28, hx, hy, vol=2)
    with a.at(hx, hy, q): a.L('gold', 2, -5, -3, 5, -3, vol=1); a.P('white', -2.2, -4, 2.2, -4, 1.6, -22, 0, -27, -1.6, -22, vol=1); a.l('glow', 4, 1.2, 0, -6, 0, -22)
    a.S(m, -8 + ln, -32, -9 + ln, -42, -4 + ln, -49, 4 + ln, -49, 9 + ln, -42, 8 + ln, -32, ln, -29, vol=3); a.P(K, -4 + ln, -40, 7.6 + ln, -40, 7 + ln, -37, -3 + ln, -37, vol=0, ink=False); a.l('white', 4, 1.6, 0 + ln, -38.6, 5.6 + ln, -38.6); a.L('gold', 2, -8.6 + ln, -42, 8.6 + ln, -42, vol=0)
    a.S(m, -7 + ln * .4, -24, -15, -25, -16, -14, -10, -8, -5, -13, vol=2); a.P('gold', -11.4, -22, -9.6, -22, -9.6, -12, -11.4, -12, vol=0, ink=False); a.P('gold', -14, -18.6, -7, -18.6, -7, -16.8, -14, -16.8, vol=0, ink=False)
@pic('pal_vow', 7, 3)
def _(a, i, t):
    """рукопожатие в латах: клятва братьев"""
    with a.at(0, -20):
        gaunt(a, 'steel', 'gold', 1, 1); gaunt(a, 'leath', 'gold', 1, -1); a.S('leath', 20, -8, 6, -9, -6, -5, -7, 4, 6, 9, 20, 8, vol=3); a.S('steel', -20, -8, -6, -10, 5, -8, 8, -2, 5, 5, -6, 8, -20, 8, vol=3)
        for j in range(4): a.L('steel', 4.2, 1 + j * .4, -6 + j * 4, 9 + (j in (1, 2)) * 2, -5.4 + j * 4, vol=1)
        a.L('leath', 4.6, -2, -9, -8, -13, vol=1)
        for j in range(6): x, y = d(-75 + 30 * j); L = 25 + (i + j) % 2 * 3; a.P('gold', x * 19 - 1.8, y * 16 - 3, x * L, y * L - 3, x * 19 + 1.8, y * 16 - 3, vol=1)
def heartsign(key, m, trim):
    @pic('pal_heart_' + key, 6, 4)
    def _(a, i, t): s = (1, 1.08, 1.04, 1)[i]; [a.S(M_, 0, -18 * s * k + (1 - k) * -11, 6 * s * k, -26 * s * k + (1 - k) * -11, 14 * s * k, -21 * s * k + (1 - k) * -11, 12 * s * k, -11 * s * k + (1 - k) * -11, 0, 1 * k + (1 - k) * -11, -12 * s * k, -11 * s * k + (1 - k) * -11, -14 * s * k, -21 * s * k + (1 - k) * -11, -6 * s * k, -26 * s * k + (1 - k) * -11, vol=3, ink=k == 1) for M_, k in ((trim, 1), (m, .76))]; a.E('white', -5, -18, 2, 1.6, vol=0, ink=False, lift=1)
heartsign('brat', 'emer', 'gold'); heartsign('otets', 'blood', 'gold'); heartsign('obet', 'blue', 'white')
@pic('pal_fort', 9, 5)
def _(a, i, t):
    """крепость из золотого света поднимается вокруг последнего стража: стена перед ним, башни по бокам"""
    k = (.3, .62, 1.06, 1, 1)[i]
    with a.at(0, 9, 0, 1, k):
        for x in (-31, 31):
            a.P('gold', x - 9, 0, x - 8, -44, x + 8, -44, x + 9, 0, vol=4); a.P('gold', x - 11, -44, x - 11, -56, x - 6, -56, x - 6, -51, x - 2.6, -51, x - 2.6, -56, x + 2.6, -56, x + 2.6, -51, x + 6, -51, x + 6, -56, x + 11, -56, x + 11, -44, vol=2); a.P(K, x - 2.4, -24, x - 2.4, -33, x, -36, x + 2.4, -33, x + 2.4, -24, vol=0, ink=False); a.tone('aqua', 3, x, -26, x, -32)
            [a.l('dgold', 1, 1, x + u, v, x + u + 5, v) for u, v in ((-7, -9), (1, -14), (-6, -20), (2, -38), (-6, -40), (1, -5))]
        a.P('gold', -23, 0, -23, -17, -18, -17, -18, -12, -12, -12, -12, -17, -6, -17, -6, -12, 6, -12, 6, -17, 12, -17, 12, -12, 18, -12, 18, -17, 23, -17, 23, 0, vol=3); [a.l('dgold', 1, 1, u, v, u + 7, v) for u, v in ((-20, -5), (-9, -8), (3, -4), (12, -8))]
# ---- знамёна
def banner(key, m, trim, sign, col, L, w, rag):
    @pic('pal_' + key, 7, 6)
    def _(a, i, t):
        q = lambda x: 3 * math.sin(t * math.tau + x * .17) * x / w; h = L * .5; top = -L + 7
        [a.E('hstone', x, y, r, r * .6, vol=2) for x, y, r in ((-7, 2, 4.6), (6, 3, 5), (0, 5, 4))]; a.L('wood', 4, 0, 3, 0, -L, vol=2); [a.L(trim, 4.4, 0, y, 0, y - 2, vol=1) for y in (-L * .3, -L * .36)]
        xs = [w * j / 6 for j in range(7)]; tail = [(h + 9, h + 2, h - 8, h - 1, h - 8, h + 2, h + 9), (h, h + 9, h, h + 9, h, h + 9, h)][rag]
        a.P(trim, *[v for x in xs for v in (x + 1, top + q(x) * .3)], *[v for j, x in reversed(list(enumerate(xs))) for v in (x + 1, top + tail[j] + 3 + q(x))], vol=1); a.P(m, *[v for x in xs for v in (x + 1, top + q(x) * .3 + .4)], *[v for j, x in reversed(list(enumerate(xs))) for v in (x + (1 if j else 1) - (1.4 if j == 6 else 0), top + tail[j] - 1 + q(x))], vol=4, ink=False); a.l(trim, 3, 1.6, *[v for x in xs[:-1] for v in (x + 2, top + 4 + q(x) * .4)])
        with a.at(w * .5, top + h * .5 + q(w * .5) * .6, 0, w / 19): emblem(a, sign, col)
        a.L(trim, 3, -4, top - 1, w + 4, top - 2, vol=1); a.E(trim, w + 4, top - 2, 2.4, 2.4, vol=1)
        if rag: a.P(trim, -7, -L - 1, -8, -L - 10, -3.6, -L - 6, 0, -L - 13, 3.6, -L - 6, 8, -L - 10, 7, -L - 1, vol=2); a.gem('aqua', 0, -L - 3.6, 2)
        else: a.P('steel', 0, -L - 13, 4.6, -L - 4, 0, -L + 1, -4.6, -L - 4, vol=2)
banner('styag', 'blue', 'gold', 'heart', 'white', 64, 27, 0); banner('znamya', 'navy', 'gold', 'sun', 'gold', 86, 36, 1)
@pic('pal_pennon', 6, 4)
def _(a, i, t): s = 1.6 * math.sin(t * math.tau); a.E('hstone', 0, 1, 3.4, 2, vol=1); a.L('wood', 2.2, 0, 1, 0, -20, vol=1); a.P('blue', 1, -20, 13, -16 + s, 1, -11, vol=2); a.E('gold', 0, -21, 1.8, 1.8, vol=1)
# ---- месть
@pic('pal_wrath', 11, 4)
def _(a, i, t): [a.S('blood', -7 - j * 7, -3 + j * .6 + math.sin(i + j), -16 - j * 7, math.sin(i * 2 + j) * 2, -7 - j * 7, 3 - j * .6, vol=1) for j in (2, 1, 0)]; a.S('blood', 11, 0, 3, -7, -8, -5, -11, 0, -8, 5, 3, 7, vol=3); a.S('ruby', 7, 0, 1, -3.4, -5, 0, 1, 3.4, vol=0, ink=False, lift=1)
def redblade(a, x, y, q, s):
    with a.at(x, y, q, s): a.P('steel', -3, -5, -2.6, -24, 0, -30, 2.6, -24, 3, -5, vol=1); a.l('ruby', 2, 1.6, 0, -7, 0, -24); a.L('gold', 3, -6, -4, 6, -4, vol=1); a.L('leath', 3, 0, -3, 0, 3, vol=1); a.gem('ruby', 0, 5, 1.8)
for n in (1, 2, 3):
    @pic('pal_tally%d' % n, 7, 2)
    def _(a, i, t, n=n):
        """зарубки мести: по клинку за каждого раненого"""
        for q in ((0,), (-24, 24), (-44, 0, 44))[n - 1]: redblade(a, q * .12, 0, q, .95 + .05 * i)
@pic('pal_fallen')
def _(a, i, t):
    """шлем павшего на его же мече"""
    a.S('earth', -19, 5, -12, -2, 0, -4, 13, -2, 19, 5, 0, 9, vol=2); a.P('steel', -3, 0, -3, -24, 3, -24, 3, 0, vol=1); a.l('white', 4, 1.2, -1, -3, -1, -22); a.L('gold', 3.4, -10, -25, 10, -25, vol=1); a.L('leath', 3.4, 0, -26, 0, -33, vol=1)
    with a.at(0, -36, -7): a.S('steel', -10, 7, -10.6, -3, -6, -10, 1, -12, 8, -9, 11, -2, 10, 7, 4, 9, -4, 9, vol=4); a.P(K, -7, -1, 9, -1, 9, 2.4, -7, 2.4, vol=0, ink=False); a.L('gold', 2.4, 1, -11, 1, 8, vol=1); a.S('red', -2, -11, -8, -18, -17, -17, -21, -9, -15, -11, -9, -11, -4, -8, vol=2)
    a.S('blue', -10, -22, -16, -14, -14, -6, -10, -10, -7, -20, vol=2); [a.E('hstone', x, y, 2.6, 1.8, vol=1) for x, y in ((-15, 5), (13, 6))]
@pic('pal_fist', 10, 2)
def _(a, i, t):
    """десница: рука в красном железе, кулак вниз"""
    a.S('blood', -13, -66, 13, -66, 15, -42, -15, -42, vol=4); [a.L('hiron', 4, -15, y, 0, y + 3, 15, y, vol=1) for y in (-62, -52)]; a.S('gold', -17, -44, 17, -44, 18, -37, -18, -37, vol=2); a.S('blood', -17, -38, 17, -38, 20, -24, 17, -11, -17, -11, -20, -24, vol=5)
    for x in (-13, -4.4, 4.4, 13): a.S('hiron', x - 4.4, -17, x + 4.4, -17, x + 4, -4, x, -1, x - 4, -4, vol=2); a.P('gold', x - 2, -16, x, -11, x + 2, -16, vol=0)
    a.S('blood', 14, -30, 22, -26, 21, -14, 10, -13, 9, -19, 15, -20, vol=2); a.gem('ruby', 0, -27, 4.4); a.l('flame', 3, 1.6, -10, -33, -6, -29, -9, -24); a.l('flame', 3, 1.6, 10, -34, 7, -29)
# ---- кара
@pic('pal_execsword')
def _(a, i, t):
    """меч палача остриём вниз: тёмный клинок с красной надписью"""
    a.P('hiron', -8, -4, -8, -56, 8, -56, 8, -4, 4, 0, -4, 0, vol=3); a.l('grey', 4, 1.4, -6.4, -6, -6.4, -54); a.l('blood', 0, 3.4, 1, -10, 1, -50)
    for j in range(6): y = -12 - j * 7; a.l('ruby', 3, 1.5, -1, y, 3, y - 2, -1, y - 4)
    a.S('dgold', -16, -57, -9, -61, 9, -61, 16, -57, 9, -54, -9, -54, vol=2); a.L('leath', 4.6, 0, -61, 0, -76, vol=2); [a.l('leath', 3, 1, -2, y, 2, y - 1) for y in (-64, -68, -72)]; a.E('dgold', 0, -79, 4.4, 4, vol=2); smallskull(a, 0, -57, .9, 0, 'bone', 'ruby')
@pic('pal_scales', 8, 6)
def _(a, i, t):
    """весы правосудия: чаша с виной перевешивает"""
    q = (0, 5, 12, 17, 15, 16)[i]; u, v = d(90 + q); y = -44
    a.L('gold', 3.4, 0, y, 0, y - 13, vol=1); ring(a, 0, y - 17, 4, 4, 'gold', 3, 2.4); a.L('gold', 4, -u * 25, y - v * 25, u * 25, y + v * 25, vol=2); a.E('gold', 0, y, 4.4, 4.4, vol=2)
    for s, m in ((-1, 'white'), (1, 'blood')):
        x, z = s * u * 25, y + s * v * 25; [a.l('gold', 2, 1.4, x, z, x + e, z + 19) for e in (-9, 9)]; a.S('gold', x - 12, z + 18, x + 12, z + 18, x + 6, z + 26, x - 6, z + 26, vol=2)
        if s > 0: smallskull(a, x, z + 12, 1.1, 0, 'bone', 'ruby')
        else: feather(a, x - 3, z + 17, 14, 'white', .6, 0)
@pic('pal_plates', 13, 6)
def _(a, i, t):
    """латы раскалываются: две половины кирасы и заклёпки в стороны"""
    g = (2, 8, 15, 22, 28, 32)[i]; f = (0, -5, -9, -8, -4, 2)[i]
    for s in (-1, 1):
        with a.at(s * g * .8, f, s * g * 1.7): a.S('steel', s * 1, -17, s * 8, -20, s * 15, -14, s * 13, 2, s * 9, 14, s * 1, 16, s * 4, 8, s * -1, 3, s * 4, -5, s * -1, -10, vol=4); a.l('white', 4, 1.6, s * 10, -13, s * 10, -2); a.l('gold', 3, 1.6, s * 3, -15, s * 12, -15); a.E('gold', s * 8, 6, 1.6, 1.6, vol=1)
    for j in range(7): x, y = d(j * 51 + 12); r = g * 1.15 + j % 3 * 3; a.P('steel' if j % 2 else 'hiron', x * r - 4, y * r + f, x * r, y * r - 4 + f, x * r + 4, y * r + f, x * r + 1, y * r + 4 + f, vol=1)
@pic('pal_bladestorm', 14, 6)
def _(a, i, t):
    """четыре секиры кружат вокруг цели, за ними полосы стали"""
    for k in sorted(range(4), key=lambda k: math.sin(math.radians(k * 90 + t * 90))):
        q = math.radians(k * 90 + t * 90); x, y = 33 * math.cos(q), 13 * math.sin(q) - 24; pts = [v for e in range(6) for v in (33 * math.cos(q - .2 - e * .16), 13 * math.sin(q - .2 - e * .16) - 24)]; a.l('steel', 2, 4, *pts); a.l('white', 4, 1.6, *pts)
        with a.at(x, y, 20 * math.cos(q), .8): a.L('wood', 3, 0, 13, 0, -13, vol=1); [a.S('steel', e, -13, e * 9, -17, e * 12, -8, e * 9, 0, e, -4, vol=2) for e in (-1, 1)]; a.R('gold', -2, -13, 4, 9, vol=1)
@pic('pal_glove')
def _(a, i, t):
    """брошенная перчатка"""
    a.S('purp', -14, 6, -13, -7, -2, -7, -1, 6, vol=3); a.L('gold', 2.6, -13, 6, -13, -7, vol=1); a.S('leath', -2, -7, 8, -7, 10, 0, 8, 6, -2, 6, vol=3); [a.L('leath', 3.6, 8, y, 16 - abs(y) * .4, y * 1.3, vol=1) for y in (-5, -1.2, 2.6)]; a.L('leath', 3.6, 3, 5, 9, 11, vol=1); a.gem('viol', -8, 0, 1.8)
@pic('pal_duel', 6, 2)
def _(a, i, t):
    """скрещённые шпаги и лента: поединок"""
    for s in (-1, 1):
        with a.at(0, -14, s * 42): a.P('steel', -1.8, -4, 1.8, -4, 1, -22, 0, -26, -1, -22, vol=1); a.l('white', 4, 1, -.4, -6, -.4, -22); ring(a, 0, 0, 5, 3.6, 'gold', 1, 3); ring(a, 0, 0, 5, 3.6, 'gold', 3, 1.6); a.L('leath', 2.8, 0, 1, 0, 9, vol=1); a.E('gold', 0, 10, 2, 2, vol=1)
    a.S('purp', -11, -9 + i, 0, -13, 11, -9 - i, 9, -4, 0, -8, -9, -4, vol=2); a.gem('ruby', 0, -14, 2.6)
def wreath(n):
    @pic('pal_laurel%d' % n, 7, 2)
    def _(a, i, t):
        """лавровый венок победы: с каждой победой пышнее"""
        k = 1 if n < 3 else 1.1
        for s in (-1, 1):
            for j in range(4 + n): q = s * (172 - j * (150 / (3 + n))); u, v = d(q); x, y = u * 15 * k, -17 + v * 15 * k; e = d(q - s * 62); a.S('gold' if n == 3 or n == 2 and j % 2 else 'green', x, y, x + e[0] * 6 - e[1] * 3, y + e[1] * 6 + e[0] * 3, x + e[0] * 11, y + e[1] * 11, x + e[0] * 6 + e[1] * 3, y + e[1] * 6 - e[0] * 3, vol=2)
        a.S('red', -6, -1, 0, -4, 6, -1, 9, 6, 4, 4, 0, 1, -4, 4, -9, 6, vol=1)
        for j in range(n): redblade(a, (j - (n - 1) / 2) * 7, -11, 0, .5)
for n in (1, 2, 3): wreath(n)
@pic('pal_seal', 9, 5)
def _(a, i, t):
    """серебряный знак охотника: круг с кольями, жжёт нечисть"""
    k = (.4, .8, 1.1, 1, 1)[i]
    with a.at(0, 0, i * 4, k):
        for j in range(8): u, v = d(j * 45); L = 34 if j % 2 == 0 else 25; a.P('silver', u * 13 - v * 3, v * 13 + u * 3, u * L, v * L, u * 13 + v * 3, v * 13 - u * 3, vol=2)
        a.E('silver', 0, 0, 16, 16, vol=3); a.E('dusk', 0, 0, 11.6, 11.6, vol=0, ink=False); a.L('silver', 4, 0, -10, 0, 10, vol=1); a.L('silver', 4, -7, -3, 7, -3, vol=1); a.gem('amber', 0, -3, 2.6)
@pic('pal_wraith', 9, 4)
def _(a, i, t):
    """тёмный дух, которого вырвало из тела"""
    s = 3 * math.sin(t * math.tau); a.S('viol', 0, -46, 11, -41, 14, -30, 12, -18, 16 + s, -4, 8, -9, 4 - s, 5, -1, -8, -9 - s, 2, -9, -10, -17 + s, -7, -12, -20, -14, -31, -10, -41, vol=4, lift=-1); [a.L('viol', 4, k * 11, -30, k * 21, -40 + s, k * 25, -36 + s, vol=1, lift=-1) for k in (-1, 1)]
    for x in (-5, 5): a.E(K, x, -34, 3, 4, vol=0, ink=False); a.E('white', x, -34, 1.3, 1.6, vol=0, ink=False, lift=1)
    a.E(K, 0, -24, 4, 5 + i % 2, vol=0, ink=False)
@pic('pal_arrow')
def _(a, i, t): a.L('wood', 2.6, -17, 0, 11, 0, vol=1); a.P('steel', 10, -4.4, 20, 0, 10, 4.4, 12, 0, vol=1); [a.P('red', -18, 0, -23, s * 5, -15, s * 4.4, -11, 0, vol=1) for s in (-1, 1)]
def cell(key, col, col2):
    """освещённая клетка: редкая шахматка точек, к краю реже"""
    im = np.zeros((N, N, 4), np.uint8)
    for y in range(-35, 36):
        for x in range(-31, 32):
            e = max(abs(x) / 31, (abs(y) + abs(x) * .577) / 35.8)
            if e > .97: continue
            if e > .88 and (x + y) % 2 == 0 or e <= .88 and x % 4 == 0 and (y + x // 4 * 2) % 4 == 0: im[OY + 60 + y, OX + 31 + x] = (*(col if e > .88 else col2), 255)
    P[key] = [Image.fromarray(im)]; SPEC[key] = 8
cell('pal_litcell', (255, 216, 102), (255, 246, 192))
if __name__ == '__main__': main('pal')
