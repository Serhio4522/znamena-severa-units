"""Картинки способностей ветки времени: python -B hero/props_time.py -> hero/props_time.png и hero/props_time.json
Циферблат каждого героя (looks_time.py, CLOCK) стоит (d), лежит на земле (g) или лежит на две клетки (big). Стрелки отдельно: 24 кадра, кадр n смотрит на 15·n градусов от «вверх»."""
from props import *
from props import _at
import props, looks_time as T
P.clear(); SPEC.clear()
LOOKS = ('vremya', 'mgnoveniya', 'chasy', 'vspyat', 'minuvshee')
def hub(a, look, r, ky): a.E(T.CLOCK[look][0], 0, 0, max(1.6, r * .1), max(1.4, r * .1 * ky), vol=0, lift=1)
def clock(kind, look, r, ky, thick):
    pic(f'time_{kind}_{look}')(lambda a, i, t: T.clockface(a, 0, 0, r, look, ky, thick))
    pic(f'time_{kind}h_{look}', 1, 24)(lambda a, i, t: T.clockhand(a, 0, 0, r * .46, i * 15, look, max(2.2, r * .11), ky))
    pic(f'time_{kind}m_{look}', 1, 24)(lambda a, i, t: (T.clockhand(a, 0, 0, r * .74, i * 15, look, max(1.8, r * .085), ky), hub(a, look, r, ky)))
for L in LOOKS: clock('d', L, 23, 1, 0); clock('g', L, 31, .6, 4)
clock('big', 'minuvshee', 56, .6, 6); clock('d2', 'chasy', 36, 1, 0)

M.update(honey=ramp('5a2c14', 'a8641c', 'e8a834', 'ffd878', 'fff8d8'), azure=ramp('142c5c', '205c9c', '3c9cd8', '8cdcf4', 'e4ffff'))
def goo(a, i, t, m):
    """вязкое время: тягучие пряди, что держат ноги"""
    w = lambda k: math.sin(t * math.tau + k)
    for k, (x, h, lean) in enumerate(((-15, 20, 5), (-5, 13, -1), (6, 17, 2), (15, 23, -6))):
        h += 3 * w(k * 1.7); X = x + lean + w(k) * .8
        a.S(m, x - 6, 8, x - 2.4, 2, X - 1.6, -h * .6, X - 2.4, -h, X + .4, -h - 3, X + 2.6, -h, X + 1.6, -h * .6, x + 2.6, 2, x + 6, 8, x, 10, vol=1); a.l(m, 4, 1, X - .8, -h, X - .6, -h * .55)
    a.S(m, -20, 7, -9, 4, 2, 6 + w(1), 12, 4, 21, 7, 10, 12, -8, 12.6, vol=1)
    for k, x in enumerate((-10, 1, 11)): u = (t + k / 3) % 1; a.E(m, x, -4 - 20 * u, 2.2 - u, 2.4 - u, vol=0, lift=1)
for m in ('honey', 'azure'):
    pic('time_goo_' + m, 5, 6)(lambda a, i, t, m=m: goo(a, i, t, m))
@pic('time_rime')
def _(a, i, t):
    """ледяная оправа у ног замершего"""
    for x, h, w, q in ((-17, 17, 4, -10), (17, 19, 4, 11), (-9, 11, 3.6, -4), (10, 12, 3.6, 6), (0, 8, 3.4, 0)):
        with a.at(x, 8, q): a.P('ice', -w, 0, -w * .8, -h * .55, 0, -h, w * .8, -h * .55, w, 0, vol=1); a.l('white', 4, 1, -w * .3, -h * .6, -w * .3, -h * .15)
    a.S('frost', -24, 7, -12, 4, 0, 6, 12, 4, 24, 7, 12, 11.5, -12, 11.5, vol=1)
@pic('time_glass', 8, 4)
def _(a, i, t): T.hourglass(a, 0, 0, 1.25, (.1, .4, .7, .95)[i], 0, 'gold')
@pic('time_burst', 11, 6)
def _(a, i, t):
    """часы разбились: рама в стороны, песок фонтаном"""
    k = (.25, .55, .8, .95, 1, 1)[i]; g = i * i * 1.3
    for j in range(16): u, v = d(j * 137.5 % 150 - 75); r = 6 + 26 * k * (.5 + j % 4 * .17); x, y = u * r, v * r + g * (.5 + j % 3 * .2); s = max(1, 3.4 - i * .4); a.E('sand', x, y, s, s, vol=0, lift=j % 2)
    if i < 5:
        for x, y, q in ((-1, -.7, -40), (1, -.6, 35), (-.6, .4, 80), (.8, .5, -70)):
            with a.at(x * 24 * k, y * 20 * k + g * .7, q * (1 + k)): a.L('gold', 3.4, -6, 0, 6, 0, vol=1)
        for j in range(5): u, v = d(j * 72 + 20); a.P('ice', u * 26 * k - 2, v * 20 * k + g * .5, u * 26 * k + 2, v * 20 * k - 3 + g * .5, u * 26 * k + 1, v * 20 * k + 3 + g * .5, vol=0, lift=1)
@pic('time_cog', 12, 3)
def _(a, i, t): T.cog(a, 0, 0, 7, 'copper', i * 15)
@pic('time_spear')
def _(a, i, t):
    """стрелка, снятая с башенных часов: остриём вправо, (0, 0) у острия"""
    a.L('silver', 4, -44, 0, -10, 0, vol=1); T.ring(a, -20, 0, 6, 6, 'silver', 1, 4.6); T.ring(a, -20, 0, 6, 6, 'silver', 3, 2.2); a.P('silver', 2, 0, -13, -8.5, -10, -2, -10, 2, -13, 8.5, vol=2); a.P('silver', -40, 0, -46, -6, -52, -6, -47, 0, -52, 6, -46, 6, vol=1); a.l('ice', 3, 1.8, -10, 0, -2, 0); a.gem('ice', -20, 0, 2)
for n, m in (('gold', 'gold'), ('aqua', 'azure')):
    @pic('time_cut_' + n, 15, 4)
    def _(a, i, t, m=m):
        """удар минутной стрелкой: длинный росчерк с остриём"""
        L, w, s = ((20, 5, -26), (34, 7, -8), (36, 4, 4), (30, 1.8, 14))[i]; a.P(m, s - L, 0, s - L * .2, -w * .55, s + L * .35, -w, s + L, 0, s + L * .35, w, s - L * .2, w * .55, vol=0, lift=1); a.P('white', s - L * .6, 0, s + L * .3, -w * .45, s + L * .8, 0, s + L * .3, w * .45, vol=0, ink=False, lift=2)
if __name__ == '__main__': main('time')
