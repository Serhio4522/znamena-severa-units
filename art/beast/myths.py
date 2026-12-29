"""Крылатые и многоголовые звери. Проекция опорных точек как у Kata.pt."""
import math
import wyrm
from engine import limb
from kit import INK


_C = math.cos(math.radians(31))
_S = math.sin(math.radians(31))


def project(x, y, z):
    return 30.5 + x * _C + z * _S, 53 - y * .93 + (z * _C - x * _S) * .37


def tail(a, p, u, hydra):
    """Наконечник остаётся виден за ближней задней лапой."""
    m = u.mat
    fin = u.fin if hydra else u.spike
    x = 1 + p.sway * 1.7 + .13 * p.tail
    y = 33 + .32 * p.tail + 9 * p.fall
    if hydra:
        if p.pose == 'idle':
            x, y = 1 + round(p.sway) / u.size, 33
        with a.at(-2, -3):
            a.S(m, 25, 45, 14, 52, 4, 50, x - 3, y + 9, x, y,
                x + 3, y + 10, 10, 43, 20, 36, vol=3)
            a.P(fin, x, y + 4, x - 5, y - 5, x, y - 2, x + 4, y - 8, x + 3, y + 2, vol=1)
        return
    a.S(m, 25, 45, 14, 52, 5, 50, x - 1, y + 9, x, y,
        x + 3, y + 10, 10, 45, 20, 36, vol=3)
    a.l(m, 3, 1.5, 18, 42, 10, 47, 5, 46, x + 1, y + 5)
    a.P(fin, x - 4, y + 4, x + 1, y - 6, x + 5, y + 3, x + 1, y + 1, vol=1)


def wing(a, p, u, far):
    """При взмахе раскрывается и локоть, и веер перепонки."""
    m = u.mat if u.mat != 'bone' else u.dark if far else u.mat
    k = u.wingsz * getattr(p, 'big', 1)
    w = p.wing
    anchor = project(7 if far else -8, 24, 0)
    with a.at(*anchor, (1 if far else -1) * (18 * p.fall - w * 32),
              k * (.97 if far else -1), k * (1 - .5 * p.fall)):
        # Серповидный край между тремя когтями крыла.
        l = 27 + w * 4
        h = -20 - w * 4
        a.P(u.mem, -1, 2, 4, -14, 15, h, l - 5, -12, l, 2, 21, -2,
            16, -1, 14, 5, 9, 2, 6, 4, 4, 9, vol=3, lift=-1 if far else 0)
        a.flat(u.mem, 2 if far else 3, 14, h + 1, 21, -12, l - 2, -2, 20, -6)
        a.l(m, 1, 2, 15, h, 17, -10, 14, 5)
        a.l(m, 1, 2, 14, h, 7, -7, 4, 9)
        a.L(m, 4, 0, 3, 3, -11, 14, h, 22, -13, vol=1)
        a.l(m, 3, 1.2, 0, -2, 2, -12, 13, h - 1)
        a.P(u.spike, 12, h + 1, 19, h - 7, 17, h + 1, vol=1)


def claws(u):
    return 'antler' if u.spike == 'coal' else u.spike      # угольные когти сливались с контуром


def neck(a, u, m, s, e, h, w0, w1, front):
    """шея с брюхом: пластины лежат по горлу у самого края, вверху уходят под челюсть, внизу сходят на нет у груди"""
    limb(a, m, s, e, h, w0, w1, vol=3)
    c = (2 * e[0] - (s[0] + h[0]) / 2, 2 * e[1] - (s[1] + h[1]) / 2); I, E = [], []
    for i in range(13):
        t = .1 + .9 * i / 12
        x = (1-t)**2 * s[0] + 2*t*(1-t) * c[0] + t*t * h[0]; y = (1-t)**2 * s[1] + 2*t*(1-t) * c[1] + t*t * h[1]
        dx = (1-t) * (c[0]-s[0]) + t * (h[0]-c[0]); dy = (1-t) * (c[1]-s[1]) + t * (h[1]-c[1]); q = math.hypot(dx, dy) or 1
        nx, ny = -dy / q, dx / q; w = (w0 + (w1-w0) * t) / 2; k = min(1, (t - .1) / .3)
        E.append((x + nx * w * .84, y + ny * w * .84)); I.append((x + nx * w * (.84 - .8 * k), y + ny * w * (.84 - .8 * k)))
    a.P(u.pale, *[v for z in E + I[::-1] for v in z], vol=2, ink=False, lift=0 if front else -1)
    for i in range(3, 13, 2):
        a.l(u.pale, 1 if front else 0, 1, *I[i], *E[i])


def leg(a, p, u, i, body, hydra):
    hind = i < 2
    far = i % 2 == 0
    side = 1 if far else -1
    z = -13 if hind else 12
    if hydra:
        t = body(*((25, 37), (15, 36), (43, 38), (31, 39))[i])
    else:
        t = body(*project(side * 9, 14, z))
    stride = p.st[i] * u.wide
    x, y = project(side * (15 if hydra else 12), 0, z + stride)
    x += .35 * stride - 1
    if hydra:
        x = (23, 8, 53, 34)[i] + .98 * stride
    # Пятно опоры уже перспективной сетки. Подошвы опираются на овал
    # у локальной отметки 60 (строка 108 листа), подъём стопы независим.
    y = 59.4 + (y - 53) * .21 - 5.58 * p.up[i]
    if not hind and p.pose in ('attack', 'skill'):
        lift = max(0, -p.tilt - 8)
        x += .22 * lift
        y -= .32 * lift
    if i == 3:
        x += 7 * max(0, p.st[i] - 1)
        p.paw = a.tr(x, y)
    x += p.fall * 8
    y += (58 - y) * p.fall
    m = u.mat; sh = -1 if far else 0      # дальняя лапа той же масти, просто в тени
    w, b = u.lw
    if hydra:
        # Плечо над запястьем, локоть развёрнут наружу. Разные шаги по глубине гекса.
        e = ((t[0] + x) / 2 + (3 if far else -4), (t[1] + y) / 2)
        limb(a, m, t, e, (x, y - 2), w * .74, b * .66, vol=3, lift=sh)
        with a.at(x, y, 0, .68, .72):
            a.S(m, -7, -1, -6, -7, 0, -9, 7, -6, 9, -1, 6, 1, -6, 1, vol=2, lift=sh)
            for k in (-3, 1, 5):
                a.P('antler', k-1.9, -3.8, k+1.2, -3.8, k+2.8, 1.4, k-.2, .8,
                    vol=0, ink=False, lift=-1 if far else 1)
        return
    e = ((t[0] + x) / 2 + side * 2 - (3 if hind else 0), (t[1] + y) / 2)
    limb(a, m, t, e, (x, y - 2), w + hind * 2, b, vol=3, lift=sh)
    with a.at(x, y, 0, 1):
        a.S(m, -5, -3, -2, -6, 3, -5, 7, -2, 6, 0, -3, 1, vol=2, lift=sh)
        for j in range(3):
            v = .8 - .55 * j
            k = j * 3.3 - 1.5
            a.P(claws(u), k - 1.3, v - 2.4, k + 1.2, v - 2.6,
                k + 2.4, v + 1.3, k, v + .7, vol=0, ink=False, lift=-1 if far else 1)


def chest(a, p, u, hydra):
    m = u.mat
    if hydra:
        # Подобранный живот оставляет просвет под туловищем даже в нижней точке шага.
        a.S(m, 6, 41, 12, 31, 23, 26, 39, 27, 47, 31, 49, 40,
            43, 45, 35, 46, 22, 46, 12, 44, vol=4)
        a.flat(u.pale, 1, 20, 42, 42, 38, 45, 40, 42, 44, 35, 45, 26, 45)
        if u.mat == 'nold':
            a.S('nmoss', 7, 38, 14, 29, 26, 27, 25, 35, 20, 33, 17, 39, 13, 35, vol=3)
        elif u.mat == 'nven':
            for x,y in ((13,35), (18,32)):
                a.E('slime', x, y, 2.2, vol=1, ink=False)
        return
    for x, y in ((18, 32), (23, 28), (28, 27)):
        a.P(u.spike, x - 3, y + 3, x + 3, y + 1, x - 4, y - u.crest, vol=1)
    a.S(m, 10, 39, 15, 29, 27, 24, 37, 26, 46, 34, 45, 44, 37, 49, 23, 48, 14, 44, vol=5)
    if m == 'dgold2':
        for x, y in ((15, 37), (19, 34), (20, 40), (24, 37)):
            a.P('dgold', x - 3, y, x + 1, y - 3, x + 4, y, x, y + 3, vol=1)
    elif m == 'dred':
        for x, y in ((16, 39), (21, 33), (25, 38)):
            a.l('flame', 3, 1.4, x - 2, y - 2, x + 2, y, x + 1, y + 4)
    elif m == 'dblue':
        for x, y in ((15, 36), (22, 32), (26, 36)):
            a.P('ice', x - 1, y + 2, x + 2, y, x - 4, y - 7, vol=2)
    else:
        for x, y in ((15, 37), (19, 34), (22, 38)):
            a.l(m, 3, 1.3, x - 2, y, x, y + 2, x + 2, y)


def face(a, p, u, m, jaw, index=None):
    """Два надбровья, длинная переносица, нижняя челюсть со своим ходом."""
    hydra = index is not None
    h = .95 if hydra else u.horn
    horn = 'antler' if hydra else u.spike
    frill = u.fin if hydra else horn
    j = jaw * 8
    # Дальний рог уходит за лоб.
    a.S(horn, 4, -6, 3, -10, 2, -10 - 8 * h, 7, -14, 9, -8, vol=1)
    a.P(frill, 4, -5, 12, -9, 11, -2, 13, 1, 6, 3, vol=1)
    a.P(frill, -5, 3, -15, 3, -12, -2, -16, -6, -6, -5, vol=1)
    a.S(m, -5, 2, 4, 1, 13, 4 + j, 11, 7 + j, 3, 8 + j, -3, 6 + j * .4, vol=2)
    a.l(u.pale, 3, 1.6, -2, 5 + j * .4, 4, 7 + j, 10, 6 + j)
    if j > 1:
        a.P('wine', -3, 1, 14, 3, 11, 5 + j, 4, 6 + j, -1, 4 + j * .3, vol=0)
        a.l('ruby', 3, 2.2, 2, 4 + j * .6, 6, 4 + j, 10, 3 + j)
    a.S(m, -10, 0, -8, -8, -2, -11, 6, -10, 10, -5, 11, 0, 7, 3, 0, 3, -6, 5, vol=3)
    a.S(horn, -9, -4, -4, -8, -6 - 4 * h, -8 - 7 * h, -7 - 10 * h, -8 - 9 * h,
        -9 - 3 * h, -8 - 3 * h, vol=1)
    a.l(horn, 4, 1.2, -6, -8, -6 - 4 * h, -8 - 6 * h)
    for x, y, side in ((8, -4.7, 1), (-1, -3.8, -1)):
        width = 2.4 if side == 1 else 3.3
        a.l(INK, 0, 2, x - width * .7, y, x + width * .7, y - side * 1.2)
        if not (p.blink or p.hurt or p.fall > .4):
            a.E(INK, x, y, width, 2.4, vol=0, ink=False)
            a.E(u.eyes, x + .2, y, width * .73, 1.5, vol=0, ink=False, lift=1)
            a.tone(INK, 0, x, y - 1, x, y)
            a.tone('white', 4, x - 1, y - 1)
            a.tone(u.eyes, 4, x - 2, y)
        a.l(m, 4, 1.5, x - width, y - 2.5 + side, x + width, y - 2.5 - side)
    # Морда в ракурсе 3/4, у дальней ноздри меньше света.
    a.P(m, 1, 1, 4, -3, 9, -1, 14, -2, 16, 1, 15, 4, 8, 6, 2, 5, -2, 2, vol=2)
    a.l(m, 4, 1.3, 4, -2, 7, 1, 12, 0)
    a.l(INK, 0, 1.5, 7, 1, 8, 2)
    a.tone(INK, 0, 13, 0, 13, 1)
    for x, y in ((2, 4), (6, 5.5), (12, 5)):
        a.P('white', x - 1.3, y, x + 1.2, y, x + .6, y + (4 if hydra or j > 2 else 2.6), vol=0, ink=False)
    if hydra:
        with a.at(-3, 2):
            u.deco(a, p, index)
    elif m == 'dred':
        for i, (x, y) in enumerate(((-9, -1), (-7, -8), (-3, -10), (2, -11))):
            k = math.sin(p.t * math.tau + i) * 2
            a.P('flame', x + 4, y, x - 2, y + 2, x - 7 + k, y - 7, x + 1, y - 3, vol=1, ink=False)
            a.l('glow', 2, 1.3, x - 2 + .5 * k, y - 3, x + 1, y)
    elif m == 'dblue':
        a.star(-2, -10, 'white', 3)
    elif m == 'dgold2':
        a.l('snout', 3, 1.3, -5, -8, 2, 2)
        a.gem('dgold', 2, -9, 2.8)
    if not hydra and p.charge > .2 and u.sk == 'shot':
        a.E(u.smear, 13, 5 + .5 * j, 5 * p.charge, vol=1, ink=False, lift=1)
        a.star(13, 5 + .5 * j, 'white', 2)
    return a.tr(15, 5 + .5 * j)


def slim(a, u, m, x, y, fall):
    """тонкая гибкая шея дракона: у груди шире, к голове сужается, спереди пластины брюха, сзади гребень"""
    s, h = (33, 40), (x - 1.4, y + 3)
    dx, dy = h[0] - s[0], h[1] - s[1]; L = math.hypot(dx, dy) or 1
    e = ((s[0] + h[0]) / 2 + dy / L * 3.4 * (1 - fall), (s[1] + h[1]) / 2 - dx / L * 3.4 * (1 - fall))
    c = (2 * e[0] - (s[0] + h[0]) / 2, 2 * e[1] - (s[1] + h[1]) / 2)
    def at(t, k, w0=17.5, w1=10.6):
        px = (1-t)**2 * s[0] + 2*t*(1-t) * c[0] + t*t * h[0]; py = (1-t)**2 * s[1] + 2*t*(1-t) * c[1] + t*t * h[1]
        ax = (1-t) * (c[0]-s[0]) + t * (h[0]-c[0]); ay = (1-t) * (c[1]-s[1]) + t * (h[1]-c[1]); q = math.hypot(ax, ay) or 1
        w = (w0 + (w1-w0) * t) / 2 * k
        return px - ay / q * w, py + ax / q * w
    for t in (.3, .55, .8):
        (bx, by), (ux, uy) = at(t, -.8), at(t, -1)
        nx, ny = (ux - bx), (uy - by); q = math.hypot(nx, ny) or 1; nx, ny = nx / q, ny / q; r = u.crest + 1.6
        a.P(u.spike, bx + ny * 3, by - nx * 3, bx - ny * 3, by + nx * 3, bx + nx * r + ny * 2, by + ny * r - nx * 2, vol=1)
    limb(a, m, s, e, h, 17.5, 10.6, vol=4)
    a.S(m, 25, 41, 27, 33, 34, 30, 41, 33, 44, 40, 40, 47, 32, 48, vol=3, ink=False)      # грудь, из которой растёт шея
    T = [i / 9 for i in range(1, 10)]
    a.P(u.pale, 30, 46, 29.6, 40, *[v for t in T for v in at(t, -.1)], *[v for t in T[::-1] for v in at(t, .8)], 42, 39, 41, 44, 36, 47.4, vol=2, ink=False)
    for t in (.28, .5, .72, .9):
        a.l(u.pale, 1, 1.2, *at(t, 0), *at(t, .7))
    a.l(u.pale, 1, 1.2, 31, 38.6, 36, 40.4, 41, 38.6); a.l(u.pale, 1, 1.2, 31.4, 43, 36, 44.8, 40, 43)


def dragon(a, p, u):
    """Шея тянется от груди до подвижного затылка. При падении складывается."""
    x, y = project(0, 44, 18)
    x += p.hx + p.fall * 8
    y += p.hy + p.fall * 29
    lu = getattr(p, 'lun', 0)      # укус: голова отходит назад и вылетает на всю шею
    if lu < 0:
        x += 9 * lu; y -= 3 * lu
    elif lu:
        up = p.th < 60; x += ((50 if up else 58) - x) * lu; y += ((14 if up else 30 if p.th > 120 else 22) - y) * lu
    m = u.mat
    if not hasattr(u, 'bare'):
        slim(a, u, m, x, y, p.fall)
        a.use('head')
        with a.at(x, y, p.ha * (1 - p.fall) + 32 * p.fall):
            p.muz = face(a, p, u, m, p.jaw)
        return
    for k in (.2, .5, .8):
        bx = 23 + (x - 34) * k
        by = 37 + (y - 37) * k
        a.P(u.spike, bx, by - 4, bx + 3, by + 3, bx - u.crest - 1, by - 4, vol=1)
    a.S(m, 24, 40, 23, 31, x - 9, y - 2, x + 4, y,
        x + 7, y + 7, 45, 39, 39, 48, 29, 48, vol=4)
    a.S(u.pale, 29, 43, 33, 37, x, y + 1, x + 6, y + 4, 44, 39, 38, 48, 32, 49, vol=2, ink=False)
    if p.fall < .55:
        for k in (.22, .45, .68, .87) if y < 25 else (.22, .5):
            bx = 35 + (x - 32) * k
            by = 47 + (y - 45) * k
            a.l(u.pale, 1, 1.35, bx - 4, by - 1, bx, by + 1, bx + 5, by - 1)
    if hasattr(u, 'bare'): u.bare(a, p, x, y)                  # костяной дракон: вместо шкуры рёбра и позвонки
    a.use('head')
    with a.at(x, y, p.ha * (1 - p.fall) + 32 * p.fall):
        p.muz = face(a, p, u, m, p.jaw)


def hydra_face(a, p, u, m, jaw, index, front):
    """На дальние головы приходится всего 14–16 пикселей. Один блик на глаз, общая линия пасти."""
    h = 8 * jaw
    a.P(u.fin, -4, 4, -14, 3, -11, -2, -15, -7, -5, -5, vol=0)
    a.P('antler', 4, -6, 2, -14, 7, -10, 8, -5, vol=0)
    a.S(m, -7, -4, -3, -10, 5, -9, 9, -5, 9, 1, 4, 6, -6, 5, -10, 0, vol=3)
    a.P('antler', -7, -3, -10, -5, -14, -14, -8, -10, -4, -6, vol=0)
    a.l('antler', 4, 1.6, -12, -12, -6, -6)
    if u.mat == 'nold':
        a.flat('nmoss', 2, -8, -5, -5, -10, 1, -11, -2, -7, -5, -4)
    if u.mat == 'nven':
        a.E('slime', -4, 6, 4, 4, vol=2)
        if front:
            fall = round(p.t * 6) / u.size
            a.E('slime', 11, 6 + fall + h, 1.6, 2, vol=0, ink=False, lift=1)
    # Нижняя челюсть и непрерывная щель между челюстями читаются даже при атаке.
    a.P(m, -5, 2, 12, 3+h, 10, 8+h, 3, 8+h, -4, 6, vol=0, lift=-1)
    a.P(INK, -5, 1, 13, 2, 11, 6+h, 4, 6+h, vol=0, ink=False)
    if h > 2:
        a.flat('ruby', 2, 0, 3, 10, 4, 9, 5+h, 4, 5+h)
    a.flat(m, 3, -6, 1, -2, -3, 6, -2, 12, -1, 14, 3, 10, 4, 4, 4)
    a.l(m, 2, 2, 5, 3, 12, 2)
    a.l(INK, 0, 1.8, 8, .2, 10, .2)
    for k in (3, 10):
        a.flat('antler', 4, k-1.6, 4, k+1.6, 4, k, 8 + .2*h)
    a.flat(INK, 0, -6, -6, 2, -4, 1, 0, -5, -1)
    if not (p.hurt or p.fall > .4 or (p.blink and front)):
        a.P(u.eyes, -4.6, -4.4, .6, -3, -.4, -1.2, -3.6, -1.6, vol=0, ink=False, lift=1); a.l(INK, 0, 1.1, -1.8, -3.6, -1.6, -1.6); a.tone('white', 4, -3.4, -3.4)
        a.l(INK, 0, 2.6, 5.4, -3.6, 8.4, -4.6); a.l(u.eyes, 3, 1.3, 6, -3.6, 8, -4.3)
    a.l(m, 4, 1.7, -6, -6.5, 1, -4.8)
    return a.tr(13, 4 + .5*h)


def heads(a, p, u):
    old = len(u.heads) == 5
    layout = ((1, 15), (16, -5), (42, -8), (59, 12), (31, 20)) if old else ((7, 11), (51, 6), (31, 19))
    skulls = []
    for i, (rx, ry) in enumerate(layout):
        front = i == len(layout)-1
        s = 1.1 if front else (.87 if old else 1)
        m = u.dark if i in u.far_ else u.mat
        x = rx + p.hx + max(0, p.dx) * (.7 if front else .35)
        y = ry + p.hy
        bites = i - len(layout) in getattr(p, 'who', ())      # кусает: голова отходит назад, вылетает на всю шею и смыкает зубы
        if bites:
            lu = p.lun; tx, ty = 66 if front else 63 - 5 * (i % 2), (14 if front else 25) + 13 * math.sin(math.radians(p.th - 90))
            if lu < 0: x += 9 * lu; y += 7 * lu
            else: x += (tx - x) * lu; y += (ty - y) * lu
        if p.pose == 'idle':
            # Фазы сдвинуты. Переносим всю голову ровно на пиксель без перерастеризации глаз.
            y = ry - (0 if front else int((p.f + i) % 6 in (1, 2))) / u.size
        elif p.pose == 'walk':
            y += 1.1 * math.sin(p.t * math.tau + i * 2.1)
        x += ((37 if front else 2 + 53 * i / (len(layout) - 2)) - x) * p.fall
        y += ((39 if front else 31 - i % 2 * 5) - y) * p.fall
        b = (32 + (rx - 30) * .5, 39 if front else 35)
        bend = (6 if front else (7 if rx > 30 else -7)) * (1 - p.fall)
        c = ((x + b[0]) * .5 + bend, (y + b[1]) * .5)
        neck(a, u, m, b, c, (x, y + 2), 16*s, 11*s, front)
        skulls.append((x, y, s, m))
    a.use('head')
    for i, (x, y, s, m) in enumerate(skulls):
        front = i == len(skulls)-1
        bites = i - len(skulls) in getattr(p, 'who', ())
        j = p.jaw if bites or front and p.pose not in ('attack', 'skill') else .06
        with a.at(x, y, u.look_[i] + .7*p.ha + 14*p.fall, s):
            tip = hydra_face(a, p, u, m, j, i, front)
            if bites or front and not hasattr(p, 'who'):
                p.muz = tip



def draw(a, p, u):
    hydra = hasattr(u, 'heads')
    if not hasattr(u, 'bare'): return (wyrm.hydra if hydra else wyrm.dragon)(a, p, u)
    drop = p.fall * (3 if hydra else 7)
    tilt = p.tilt * (1 - p.fall)
    rad = math.radians(tilt)
    cy = 42 + p.bob + p.lo + drop
    if hydra:
        # В покое дыхание видно по головам и хвосту. Корпус жёстко стоит на лапах.
        cy = 42 if p.pose == 'idle' else cy + p.fall * 6

    def body(x, y):
        x, y = x - 30, y - 40
        return 30 + x * math.cos(rad) - y * math.sin(rad), cy + x * math.sin(rad) + y * math.cos(rad)

    a.use('back')
    with a.at(30, cy, tilt), a.at(-30, -40):
        tail(a, p, u, hydra)
        if not hydra:
            wing(a, p, u, True)
    for i in ((0, 2) if hydra else (0, 2, 1)):
        leg(a, p, u, i, body, hydra)
    a.use('body')
    with a.at(30, cy, tilt), a.at(-30, -40):
        chest(a, p, u, hydra)
        if not hydra:
            wing(a, p, u, False)
    if hydra:
        leg(a, p, u, 1, body, hydra)
    leg(a, p, u, 3, body, hydra)
    with a.at(30, cy, tilt), a.at(-30, -40):
        if hydra:
            heads(a, p, u)
        else:
            dragon(a, p, u)
