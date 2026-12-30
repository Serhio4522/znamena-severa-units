"""Картинки критов Ополчения, Церкви и Пастуха: python -B hero/props_folk.py -> props_folk.png/json. Точка (0, 0) — земля под предметом"""
import random
import props
from props import pic, d
props.P.clear(); props.SPEC.clear(); props.M.update(crag=props.ramp('23222f', '474657', '74737f', 'a09fa5', 'd2d0cc'), snow_=props.ramp('4a5a7c', '8fa4c4', 'c2d2e4', 'eaf2f8', 'ffffff'), sandrock=props.ramp('34283a', '6c5454', 'a08a78', 'ccb898', 'f0e2c0'), iron=props.ramp('1c2030', '343a50', '565e78', '8088a2', 'b4bcd0'), hay_=props.ramp('3e2a16', '745022', 'a47c36', 'cba655', 'ead28c'))


@pic('bell_s', fps=12, n=3)
def bell_s(a, i, t):
    """колокол по росту врага: 0 падает, 1–2 дрожит от звона"""
    with a.at(0, 0, (0, -6, 5)[i], 1.18, 1.18):
        a.S('gold', -17, 0, -16.4, -5, -12.8, -11, -11, -21, -9.4, -29, -5.8, -34, 0, -35.6, 5.8, -34, 9.4, -29, 11, -21, 12.8, -11, 16.4, -5, 17, 0, 0, 2.6, vol=5)
        for y, w in ((-6, 14.6), (-23, 10.4)): a.l('gold', 0, 2, -w, y + .8, 0, y + 2.8, w, y + .8); a.l('gold', 4, 1, -w, y - .6, 0, y + 1.4, w, y - .6)
        a.l('gold', 4, 2, -8.4, -27, -9.4, -20, -11, -11); a.l('gold', 0, 1.8, 12, -10, 10.4, -20, 8.8, -28)
        a.P('gold', -1.6, -20, 1.6, -20, 1.4, -16.6, 5, -17.2, 5, -13.4, 1.4, -14, 1.8, -8, -1.8, -8, -1.4, -14, -5, -13.4, -5, -17.2, -1.4, -16.6, vol=1, lift=2)
        a.L('gold', 2.6, -4.6, -34, -4.6, -39, 0, -41.4, 4.6, -39, 4.6, -34, vol=1)
@pic('tower')
def tower(a, i, t):
    """каменная башня Бастиона"""
    a.S('grey', -16, 2, -14, -40, 14, -40, 16, 2, vol=5)
    for y in range(-36, 0, 7):
        a.l('grey', 1, 1.2, -14 - (y + 40) * .05, y, 14 + (y + 40) * .05, y); [a.l('grey', 1, 1.2, x, y, x, y + 7) for x in ((-9, 0, 9) if (y // 7) % 2 else (-5, 5))]
    a.R('grey', -18, -47, 36, 8, vol=2); [a.R('grey', x, -54, 7, 8, vol=2) for x in (-18, -9, 2, 11)]; a.l('white', 3, 1.2, -17, -46, 17, -46)
    a.S('iron', -3, -22, -3, -29, 0, -32, 3, -29, 3, -22, vol=0)
    [a.E('grey', x, y, r, r * .8, vol=1) for x, y, r in ((-18, 2, 4), (-9, 4, 3), (17, 3, 4.4), (8, 5, 3))]
@pic('axefall')
def axefall(a, i, t):
    """лезвие приговора: больше самого врага, остриём вниз"""
    a.L('wood', 5, 0, -44, 0, -92, vol=2); [a.L('gold', 6.4, 0, y, 0, y - 3, vol=1) for y in (-46, -62, -78)]; a.S('gold', -4, -92, 0, -98, 4, -92, vol=1)
    a.S('steel', -5, -46, -12, -34, -27, -22, -25, -9, -13, -1, 0, 2, 13, -1, 25, -9, 27, -22, 12, -34, 5, -46, vol=4); a.l('white', 4, 2.2, -25.6, -13, -14, -3.4, 0, -.6, 14, -3.4, 25.6, -13)
    a.S('ruby', -4, -33, 0, -39, 4, -33, 0, -25, vol=1); a.l('steel', 1, 1.4, -9, -31, -16, -21, -14, -13); a.l('steel', 1, 1.4, 9, -31, 16, -21, 14, -13)
@pic('chainring', fps=8)
def chainring(a, i, t):
    """кандалы с цепью"""
    for x in (-13, 13): [a.l('iron', c, w, *[v for q in range(0, 361, 30) for v in (x + d(q)[0] * 7, -10 + d(q)[1] * 6)]) for c, w in ((0, 5.4), (3, 3))]
    [a.E('iron', x, -8 + abs(x) * -.2, 2.4, 1.6, vol=1) for x in (-5, 0, 5)]


@pic('hail', fps=1, n=4)
def hail(a, i, t):
    """градины: небольшие камни в ледяной корке, четыре разных"""
    r = (7, 5.4, 4.6, 6)[i]
    with a.at(0, -r * .7, i * 50): a.S('grey', -r, 1, -r * .8, -r * .7, -1, -r, r * .8, -r * .6, r, r * .3, r * .3, r * .9, -r * .6, r * .8, vol=3); a.l('ice' if 'ice' in props.M else 'white', 4, 1.5, -r * .6, -r * .3, 0, -r * .7, r * .5, -r * .4)
@pic('goldstone', fps=1)
def goldstone(a, i, t):
    """золотой камень Мастера пращи"""
    a.S('gold', -8.4, 1, -7, -6, -1, -8.6, 6, -6.4, 8.4, 0, 5, 6.6, -3, 7.6, vol=4); a.l('white', 4, 1.6, -5, -3, -1, -5.8, 3, -5)



# гадюка Гадюки: ползёт по земле, у врага встаёт, кусает и держит. Смотрит вправо, (0, 0) — земля под головой
import math, archers
def _trail(ph, x0, x1, y=0, amp=6.6, n=20):
    """спина ползущей змеи: волна бежит от головы к хвосту, лежит на земле"""
    out = []
    for i in range(n + 1): t = i / n; out += [x0 + (x1 - x0) * t, y + amp * min(1, t * 3) * math.sin(ph - t * 9.2) * .62]
    return out
@pic('snake', fps=14, n=6)
def snake(a, i, t):
    p = _trail(t * math.tau, -4, -50); archers.coil(a, p, 6); archers.serpent(a, 1, -3.4 + .7 * math.sin(t * math.tau), -8, 0, 1.35)
@pic('snake_bite', fps=11, n=5)
def snake_bite(a, i, t):
    """0 встала и отвела голову, 1 бросок, 2–3 вцепилась, 4 отпустила"""
    x, y, q, j = ((-20, -25, -16, .5), (-2, -20, 12, 1.3), (3, -17, 16, .7), (3, -16, 14, .5), (-13, -17, 0, 0))[i]
    b = [-30, 0, -24, 2, -16, 1, -14, -4]; archers.coil(a, [x - 3, y + 1, (x - 16) / 2 - (5 if i in (0, 4) else 0), y / 2 - 3, *b[::-1][1::-1], *[v for k in (2, 1, 0) for v in b[2 * k:2 * k + 2]], -40, -1 + math.sin(i * 2), -47, 1], 6)
    archers.serpent(a, x, y, q, j, 1.4)
    if i in (1, 2):
        for k in range(6): u, w = d(k * 60 + 20 * i); a.E('lime', 10 + u * (5 + 4 * (i - 1)), y + w * (4 + 4 * (i - 1)), 2 - .5 * (i - 1), 2 - .5 * (i - 1), ink=False, vol=0)

@pic('owlfly', fps=14, n=6)
def owlfly(a, i, t):
    """белая сова Егеря, лицом к нам: 0-3 машет, 4 падает с поднятыми крыльями и выпущенными когтями, 5 бьёт"""
    y = (-26, -28, -27, -24, -26, -24)[i]; w = (-20, -6, 10, 3, -24, -13)[i]; low = i > 3
    for s_ in (-1, 1):                                         # крылья: плечо, маховые перья веером
        X = lambda x: s_ * x
        a.S('white', X(5), y - 4, X(14), y - 6 + w * .5, X(25), y - 2 + w, X(29), y + 3 + w, X(22), y + 6 + w * .8, X(12), y + 7 + w * .35, X(5), y + 6, vol=3, lift=-1)
        for j in range(4): x = 27 - j * 5; a.P('ice' if j % 2 else 'white', X(x + 2.6), y + (2 + w) * (1 - j * .1), X(x + 3), y + 11 + w * (1 - j * .14), X(x - 2.4), y + 5 + w * (1 - j * .16), vol=1, lift=-1)
        a.l('grey', 2, 1.2, X(9), y + 1 + w * .3, X(18), y + 1 + w * .7)
    a.S('white', -8, y - 4, -8.6, y + 6, -4, y + 13, 4, y + 13, 8.6, y + 6, 8, y - 4, 0, y - 9, vol=4); [a.l('grey', 3, 1.2, x, y + v, x + 1.4, y + v + 2) for x, v in ((-4, 3), (0, 5), (3, 2), (-1, 9), (3, 8), (-4, 8))]
    a.S('white', -8.6, y - 8, -8, y - 15, -4, y - 18, 0, y - 17, 4, y - 18, 8, y - 15, 8.6, y - 8, 0, y - 3.6, vol=4)
    for s_ in (-1, 1): a.E('grey', s_ * 3.6, y - 10.4, 3.7, 3.9, vol=0, ink=False, lift=2); a.E('aqua', s_ * 3.6, y - 10.6, 2.5, 2.6, vol=0, lift=1); a.tone(props.K, 0, s_ * 3.6, y - 10.6)
    a.P('amber', -1.6, y - 8.6, 1.6, y - 8.6, 0, y - 5, vol=0)
    for s_ in (-1, 1): L = 8 if low else 3; [a.L('amber', 1.8, s_ * 3.6, y + 12, s_ * 3.6 + q, y + 12 + L, vol=0) for q in (-2, .4, 2.6)]

@pic('haystack', fps=1, n=4)
def haystack(a, i, t):
    """стог сена, как на поле боя в игре (tools/fields.py, hay). 0 полный, дальше его растащили вилами: ниже и с ямкой сбоку"""
    H = (45, 38, 31, 23)[i]; W = (27, 28, 29, 30)[i]; g = random.Random(5); top = lambda x: -H * (1 - abs((x + 2) / W) ** 2.3) - (0 if abs(x + 8 - 2 * i) > 9 or not i else -4 * i * (1 - abs(x + 8 - 2 * i) / 9))
    xs = [W * (n / 12 - 1) for n in range(25)]; a.S('hay_', *[v for x in xs for v in (x, top(x) + 1.4 * math.sin(x * 1.7))], W + 1, 3, 10, 6, -10, 6, -W - 1, 3, vol=2)
    for n in range(210):                                      # солома лежит прядями от макушки вниз, слева светлее
        x = g.uniform(-W + 1, W - 1); h = -top(x); y = -h * g.random() ** .8 + 2; u = (x + W) / (2 * W); v = 1 + y / H
        t_ = 3.5 - 2.4 * u - 1.5 * max(0, 1 + y / max(h, 1) - .35) + g.uniform(-.9, .9); L = g.uniform(5, 9); q = x / W * .9 + g.uniform(-.25, .25)
        a.l('hay_', max(0, min(4, round(t_))), 1.2, x, y, x + L * math.sin(q), min(5, y + L * math.cos(q)))
    for n in range(22): x = g.uniform(-W, W); y = top(x); q = x / W * 1.1 + g.uniform(-.6, .6); a.l('hay_', 3 if x < 4 else 1, 1.2, x, y + 2, x + 6 * math.sin(q), y + 2 - 5 * math.cos(q))      # торчит по краю
    X, Y, dx, dy = 13, 7 - H, .5, -.87; a.L('wood', 3, X, Y, X + dx * 26, Y + dy * 26, vol=1); a.L('iron', 2.2, X + dy * 6, Y - dx * 6, X - dy * 6, Y + dx * 6, vol=0)
    for q in (-5, 0, 5): a.L('iron', 1.8, X - dy * q, Y + dx * q, X - dy * q - dx * 6, Y + dx * q - dy * 6, vol=0)
    for n in range(26): x = g.uniform(3, 23); y = max(top(x), 8 - H) + g.uniform(5, 9); a.l('hay_', g.choice((1, 2, 2, 3)), 1.2, x, y, x + g.uniform(-1, 3), y + g.uniform(4, 7))      # зубья ушли в сено
    for n in range(8 + 7 * i): q = n * 2.4; r = 25 + 12 * g.random(); x, y = r * math.cos(q), 3 + 6 * math.sin(q); a.l('hay_', 1 + n % 3, 1.2, x - 3, y, x + 3, y + g.uniform(-2, 2))      # растрёпанная солома вокруг

# что остаётся на клетке после великанов (правило block): гора Сына гор и завал Скалолома
def _peak(a, x, y, w, h, snow=.42, lean=0, seed=1):
    """вершина: левый склон на свету, правый в тени, между ними ломаный гребень, сверху снежная шапка зубцами"""
    g = random.Random(seed); t = x + lean; j = lambda v: g.uniform(-v, v)
    L = [(x - w, y), (x - w * .72, y - h * .3), (x - w * .5, y - h * .42), (x - w * .27 + lean * .6, y - h * .74), (t, y - h)]; R = [(t, y - h), (x + w * .24 + lean * .6, y - h * .7), (x + w * .5, y - h * .46), (x + w * .7, y - h * .24), (x + w, y)]
    C = [(t, y - h), (t + 3, y - h * .72), (x - 1, y - h * .5), (x + 5, y - h * .26), (x + 1, y + 2)]; f = lambda l: [v for p in l for v in p]
    a.P('crag', *f(L), *f(C[1:]), vol=0, lift=1); a.P('crag', *f(C), *f(R[::-1][:-1]), vol=0, lift=-1)
    for k in range(3): u = .3 + k * .2; a.l('crag', 4, 1.3, x - w * (1 - u) * .8, y - h * u * .72, x - w * (1 - u) * .5, y - h * u * .5, x - w * (1 - u) * .56, y - h * u * .2)      # рёбра на свету
    for k in range(3): u = .24 + k * .2; a.l('crag', 0, 1.6, x + w * (1 - u) * .72, y - h * u * .8, x + w * (1 - u) * .46, y - h * u * .5, x + w * (1 - u) * .56, y - h * u * .14)
    if snow:
        b = y - h * (1 - snow); q = snow
        a.P('snow_', t, y - h - .6, t - w * q * .62, b - 2, t - w * q * .4, b - 5, t - w * q * .26, b + 4, t - 1, b - 3, t + 3, b + 5, t + 4, y - h * .8, vol=0, lift=1)
        a.P('snow_', t, y - h - .6, t + 4, y - h * .8, t + 3, b + 5, t + w * q * .3, b - 3, t + w * q * .44, b + 2, t + w * q * .62, b - 3, vol=0, lift=-1)
def _fir(a, x, y, s):
    with a.at(x, y, 0, s): a.L('wood', 2.6, 0, 1, 0, -4, vol=0); [a.P('green', -6 + i * 1.5, -3 - i * 4.6, 6 - i * 1.5, -3 - i * 4.6, 0, -11 - i * 4.6, vol=1) for i in range(3)]
def _boulder(a, x, y, r, m='crag', q=0):
    with a.at(x, y, q, r / 10): a.P(m, -10, -2, -7.6, -8, -1, -10, 6.6, -8, 10, -1.6, 8, 6, 2, 9, -6, 8, vol=4); a.l(m, 4, 1.6, -6, -6.6, -1.6, -8.2, 4, -7); a.l(m, 0, 1.6, -1, -3, 1, 3, 2, 8)
@pic('gora', fps=1)
def gora(a, i, t):
    """гора во всю клетку: три вершины в снегу, у подножия ели и осыпь"""
    _peak(a, -16, 0, 14, 36, .36, 0, 3); _peak(a, 17, 1, 13, 31, .34, 0, 5); _peak(a, 0, 5, 26, 58, .38, 1, 1)
    for x, y, r in ((-23, 3, 5.4), (24, 4, 5), (-13, 7, 4), (11, 8, 4.6), (2, 8, 3)): _boulder(a, x, y, r, q=x * 9)
    for x, y, s in ((-20, 5, .86), (19, 6, .94), (-9, 9, .62)): _fir(a, x, y, s)
@pic('zaval', fps=1)
def zaval(a, i, t):
    """завал: куча валунов в рост человека, сквозь неё не пройти"""
    for x, y, r, q in ((-13, -9, 11, 20), (13, -9, 11, -40), (0, -25, 12, 10), (-19, 2, 7, 60), (0, -3, 12, -15), (19, 2, 7.6, 100), (-8, 6, 5, 30), (9, 7, 5.4, -70)): _boulder(a, x, y, r, 'sandrock', q)
if __name__ == '__main__': props.main('folk')
