"""Скелет: позы, удары в любую сторону, умения. Рука, оружие и тело — отдельные слои."""
import math
from types import SimpleNamespace as NS
from kit import Art, d, INK, M, N, OX, OY

SH = (41, 37)      # правое плечо
SO = (18, 37)      # левое плечо


def lerp(a, b, t):
    if isinstance(a, tuple):
        return tuple(x + (y - x) * t for x, y in zip(a, b))
    return a + (b - a) * t


def ease(t):
    return t * t * (3 - 2 * t)


def rest(u):
    return dict(hand=u.hand, wa=u.wa, off=u.off, oa=0, lean=0, dx=0, dy=0, bob=0, stride=0, lift=0, sway=0, fall=0,
                hang=None, blink=False, hurt=False, mouth=0, charge=0, t=0, pose='idle', smear=None, behind=False, headx=0, drop=0, fist=0)


def mix(a, b, t):
    o = dict(a)
    for k in ('hand', 'wa', 'off', 'oa', 'lean', 'dx', 'dy', 'bob', 'headx', 'charge'):
        o[k] = lerp(a[k], b[k], t)
    ha = a['hang'] if a['hang'] is not None else 180
    hb = b['hang'] if b['hang'] is not None else 180
    o['hang'] = lerp(ha, hb, t)
    return o


def swing_keys(u, th, sgn):
    """круговой удар; th — куда бьём, sgn — с какой стороны заходит оружие"""
    r = rest(u); k = u.reach
    def pose(a, wa, rr, **kw):
        x, y = d(a)
        o = dict(r); o.update(hand=(SH[0] - 3 + x * rr, SH[1] + 1 + y * rr), wa=wa, hang=wa, pose='attack'); o.update(kw); return o
    fx, fy = d(th); fy = fy * .2 if fy > .5 else fy
    w1 = pose(th - sgn * 125, th - sgn * 150, 9, lean=-5 * fx, dx=-2 * fx, dy=1, bob=1.5, hang=th - sgn * 200, off=(u.off[0] + 2, u.off[1] - 1))
    w2 = pose(th - sgn * 135, th - sgn * 165, 9, lean=-7 * fx, dx=-3 * fx, dy=1, bob=2, hang=th - sgn * 215, off=(u.off[0] + 3, u.off[1] - 2))
    mid = pose(th - sgn * 60, th - sgn * 70, 13, lean=4 * fx, dx=3 * fx, dy=2 * fy, hang=th - sgn * 125, smear=(th - sgn * 150, th - sgn * 65), off=(u.off[0] - 1, u.off[1]))
    hit = pose(th, th + sgn * 6, 14, lean=8 * fx, dx=5 * fx, dy=4 * fy, bob=1, hang=th + sgn * 2, smear=(th - sgn * 105, th + sgn * 4), mouth=1, off=(u.off[0] - 3, u.off[1] + 1))
    fol = pose(th + sgn * 18, th + sgn * 32, 12, lean=7 * fx, dx=5 * fx, dy=3 * fy, bob=1, hang=th + sgn * 45, smear=(th - sgn * 25, th + sgn * 28), mouth=1, off=(u.off[0] - 3, u.off[1] + 1))
    r2 = mix(fol, r, .55); r2['smear'] = None
    return [mix(r, w1, .5), w1, w2, mid, hit, fol, r2, r]


def thrust_keys(u, th, sgn):
    r = rest(u)
    fx, fy = d(th); fy = fy * .2 if fy > .5 else fy
    aim = th
    def pose(rr, **kw):
        o = dict(r); o.update(hand=(SH[0] - 3 + fx * rr, SH[1] + 3 + d(th)[1] * rr), wa=aim, hang=aim, pose='attack'); o.update(kw); return o
    w1 = pose(-7, lean=-5 * fx, dx=-2 * fx, bob=1)
    w2 = pose(-9, lean=-7 * fx, dx=-4 * fx, bob=2)
    mid = pose(6, lean=5 * fx, dx=4 * fx, dy=2 * fy, smear='line')
    hit = pose(15, lean=9 * fx, dx=7 * fx, dy=5 * fy, bob=1, smear='line', mouth=1, off=(u.off[0] - 3, u.off[1] - 2))
    fol = pose(13, lean=8 * fx, dx=6 * fx, dy=4 * fy, bob=1, mouth=1, off=(u.off[0] - 3, u.off[1] - 2))
    r2 = mix(fol, r, .6)
    return [mix(r, w1, .6), w1, w2, mid, hit, fol, r2, r]


def punch_keys(u, th, sgn):
    """двойка: левый кулак, затем правый"""
    if getattr(u, 'heavy', 0): return heavy_keys(u, th, sgn)      # великаны и Толстосум бьют одной рукой
    r = rest(u); fx, fy = d(th)
    def pose(m, o_, **kw):
        o = dict(r); o.update(hand=(SH[0] - 3 + fx * m, SH[1] + 3 + fy * m), off=(SO[0] + 6 + fx * o_, SO[1] + 4 + fy * o_), wa=th - 90, pose='attack'); o.update(kw); return o
    a = pose(-3, -8, lean=-4 * fx, dx=-2 * fx, bob=1)
    b = pose(-7, 17, lean=6 * fx, dx=4 * fx, dy=2 * fy, smear='off')
    c = pose(-9, 3, lean=-3 * fx, dx=0, bob=2)
    e = pose(-10, -1, lean=-7 * fx, dx=-3 * fx, bob=2, charge=.6)
    f = pose(u.reach + 5, -7, lean=10 * fx, dx=7 * fx, dy=5 * fy, bob=1, smear='line', mouth=1, charge=1)
    g = pose(u.reach + 3, -6, lean=9 * fx, dx=6 * fx, dy=4 * fy, bob=1, mouth=1, charge=.5)
    return [a, b, c, e, f, g, mix(g, r, .6), r]


def heavy_keys(u, th, sgn):
    """один тяжёлый кулак: рука уходит вверх за голову и падает на врага. Вторая рука остаётся на своём месте, иначе кажется, что он перекладывает вещь из руки в руку"""
    r = rest(u); fx, fy = d(th); O = u.off
    def pose(h, **kw): o = dict(r); o.update(hand=h, off=(O[0] + kw.pop('ox', 0), O[1] + kw.pop('oy', 0)), wa=th - 90, pose='attack', fix=True); o.update(kw); return o
    z = 4 if fx > .5 else -2; X, Y = SH[0] - 3, SH[1] + 3; k = u.reach
    a = pose((X + 12 + z, Y - 7), lean=-3 * fx, dx=-1 * fx)
    b = pose((X + 14 + z, Y - 19), lean=-7 * fx, dx=-3 * fx, bob=1, oy=-2)
    c = pose((X + 13 + z, Y - 24), lean=-9 * fx, dx=-4 * fx, bob=2, oy=-3, charge=.6)
    e = pose((X + 16 + fx * 4, Y - 14 + fy * 5), lean=3 * fx, dx=3 * fx, dy=2 * fy, charge=.8)
    f = pose((X + fx * (k + 6), Y + 1 + fy * (k + 5)), lean=12 * fx, dx=8 * fx, dy=5 * fy, bob=2, smear='line', mouth=1, charge=1, ox=-2, oy=1)
    g = pose((X + fx * (k + 4), Y + 4 + fy * (k + 4)), lean=10 * fx, dx=7 * fx, dy=4 * fy, bob=2, mouth=1, charge=.5, ox=-2, oy=1)
    return [a, b, c, e, f, g, mix(g, r, .6), r]


ATK = dict(swing=swing_keys, thrust=thrust_keys, punch=punch_keys)
DIRS = dict(side=(100, 1), up=(22, -1), down=(157, 1), upl=(-24, -1), downl=(205, 1))      # upl и downl: в левые клетки, не разворачиваясь
OVER = dict(swing=((0, 0), (0, 0), (0, 0), (0, -7), (-3, -13), (-3, -12)), thrust=((0, -4), (2, -8), (2, -9), (-3, -19), (-6, -20), (-6, -18)),
            punch=((0, 0), (-2, -3), (0, 0), (0, -4), (-9, -17), (-8, -15)))      # влево вверх рука проходит над головой, а не через лицо
HIT = 4


def clear(u, k):
    """возврат после удара влево вверх: оружие опускается справа от головы, а не через лицо"""
    k.update(hand=(u.hand[0] + 1, u.hand[1] - 9), wa=u.wa * .6, headx=0, away=False)


def attack(u, way):
    th, sgn = DIRS[way]
    if u.kind == 'swing' and way == 'side':
        th = 96
    own = hasattr(u, 'keys'); ks = u.keys(way, th) if own else ATK[u.kind](u, th, sgn)      # keys: боец бьёт по-своему (големы)
    for i, k in enumerate(ks):
        k['th'] = th; k['t'] = i / 7; k['f'] = i
        if own: k['stride'] = 0; continue
        if way == 'upl' and i < 6:
            k['sh'] = s = OVER[u.kind][i]; k['hand'] = (k['hand'][0] + s[0], k['hand'][1] + s[1]); k['away'] = i >= 3; k['headx'] = 1.5 if i >= 3 else 0
        if way == 'upl' and i == 6 and u.kind != 'punch': clear(u, k)
        k['behind'] = u.kind == 'swing' and way == 'side' and i in (1, 2) or u.kind == 'thrust' and way == 'upl' and i < 3
        k['stride'] = [0, -.3, -.4, .5, .8, .8, .3, 0][i] * abs(d(th)[0])
        g = getattr(u, 'drive', 0) * (0, -.5, -.7, .6, 1, 1, .4, 0)[i]      # drive: насколько глубже обычного выпад копьём
        if g: x, y = d(th); k['dx'] += x * g; k['lean'] += x * g * 1.1; k['hand'] = (k['hand'][0] + x * g, k['hand'][1] + y * g)
    return ks


def idle(u):
    out = []
    for i in range(6):
        w = math.sin(i / 6 * math.tau); r = rest(u)
        r.update(bob=.7 + .7 * w, hand=(u.hand[0], u.hand[1] + .8 * math.sin(i / 6 * math.tau - .7)), wa=u.wa + 1.5 * w,
                 off=(u.off[0], u.off[1] + .8 * math.sin(i / 6 * math.tau - .7)), sway=w, hang=180 + 5 * w, blink=i == 4, t=i / 6)
        out.append(r)
    return out


def walk(u):
    out = []
    for i in range(8):
        a = i / 8 * math.tau; s = math.sin(a); r = rest(u)
        r.update(stride=s, lift=math.cos(a), bob=-2 * abs(math.cos(a)) + 1, hand=(u.hand[0] - 2.5 * s, u.hand[1] - .6 * abs(s)), wa=u.wa - 7 * s,
                 off=(u.off[0] + 2.5 * s, u.off[1] - .6 * abs(s)), lean=3 + 1.5 * math.sin(2 * a), sway=1.6 * math.sin(a * 2 - 1) - 1.5, hang=180 + 20 * s, pose='walk', t=i / 8)
        out.append(r)
    return out


def hurt(u):
    out = []
    for i, k in enumerate((.6, 1, .6, .2)):
        r = rest(u)
        r.update(dx=-5 * k, lean=-11 * k, bob=2 * k, hand=(u.hand[0] - 3 * k, u.hand[1] + 3 * k), wa=u.wa + 22 * k, off=(u.off[0] + 3 * k, u.off[1] - 7 * k),
                 hurt=i < 3, hang=180 + 40 * k, pose='hurt', t=i / 4, sway=2 * k, flash=i == 0)
        out.append(r)
    return out


def turn(u):
    """разворот: туловище стоит, оружие опускается к поясу, переходит в другую руку и поднимается с другой стороны.
    Вторая половина кадров при сборке отражается, поэтому голова сразу смотрит туда, куда ушло оружие"""
    out = []; y = min(47, (u.hand[1] + u.off[1]) / 2); wa = dict(bow=8, xbow=122, punch=u.wa).get(u.kind, 64)
    for i, (k, bob) in enumerate(((.5, .8), (1, 1.4), (1, 1.4), (.5, .8))):
        r = rest(u); r.update(hand=lerp(u.hand, (34, y), k), off=lerp(u.off, (28, y + 1), k), wa=lerp(u.wa, wa, k), bob=bob, pose='turn', t=i / 4, f=i)
        out.append(r)
    return out


def death(u):
    out = []
    for i, k in enumerate((0, .08, .2, .45, .8, 1.06, .97, 1)):
        r = rest(u)
        r.update(fall=k, hurt=True, bob=2 * min(1, k * 4), hand=(u.hand[0] - 2, u.hand[1] + 3), wa=u.wa + 20, off=(u.off[0] + 2, u.off[1] - 4 * (1 - k)),
                 drop=min(1, k * 1.3), pose='death', t=i / 7, hang=180 + 30 * k)
        out.append(r)
    return out


BLOW = (0, 1, 2, 2, 3, 4, 5, 5, 6, 7)                       # кадры удара внутри умения: замах подольше, удар на кадре 5


def blow(u, way='side'):
    """умение-удар (sk = 'blow'): боец по-настоящему бьёт врага, эффект вылетает из самого удара"""
    ks = u.own(u, way) if getattr(u, 'maul', 0) and u.own else attack(u, way); out = []      # maul: огромный молот в двух руках, свой замах (giants.py)
    for i, j in enumerate(BLOW):
        k = dict(ks[j]); k.update(pose='skill', f=i, t=i / 9, k=1 if 1 <= i <= 6 else .4, charge=min(1, i / 3) if i < 5 else max(0, 1 - (i - 4) / 3), sway=math.sin(i * .9), mouth=int(4 <= i <= 6))
        if i == 3: k['bob'] += .8
        out.append(k)
    return out


def skill(u):
    """10 кадров: замах, пик на 4-6, возврат; рисунок умения делает сам боец"""
    if getattr(u, 'sk', '') == 'blow': return blow(u)
    r = rest(u); top = dict(r); top.update(u.cast)
    out = []
    for i, k in enumerate((.25, .6, .9, 1, 1, 1, 1, .7, .35, 0)):
        p = mix(r, top, k)
        p.update(pose='skill', t=i / 9, f=i, charge=min(1, i / 4) if i < 7 else 0, mouth=1 if 3 <= i <= 6 else 0, k=k, hang=180 + 25 * math.sin(i * 1.3) * k)
        p['bob'] += .7 * math.sin(i * 1.6)
        p['sway'] = math.sin(i * .9)
        out.append(p)
    return out


# ------------------------------------------------------------------ отрисовка кадра
def elbow(s, h, bend, L=9.5):
    dx, dy = h[0] - s[0], h[1] - s[1]
    q = math.hypot(dx, dy) or 1
    k = math.sqrt(max(0, L * L - q * q / 4)) * .62
    return ((s[0] + h[0]) / 2 - dy / q * k * bend, (s[1] + h[1]) / 2 + dx / q * k * bend)


def arm(a, u, s, h, bend, w):
    sl = getattr(u, 'sleeve_r', u.sleeve) if s == SH else u.sleeve
    e = elbow(s, h, bend)
    a.L(sl, w, *s, *e, vol=2)
    a.L(sl, w - 1, *e, *h, vol=2)
    if u.cuff:
        ux, uy = h[0] - e[0], h[1] - e[1]; q = math.hypot(ux, uy) or 1; ux, uy = ux / q, uy / q
        c = (h[0] - ux * 2.6, h[1] - uy * 2.6); hw = w * .5
        a.L(u.cuff, 2.6, c[0] - uy * hw, c[1] + ux * hw, c[0] + uy * hw, c[1] - ux * hw, vol=1)


def frame(u, p, mirror=False, view=0):
    p = NS(**p); p.f = getattr(p, 'f', 0); p.th = getattr(p, 'th', 90); p.k = getattr(p, 'k', 0); p.away = getattr(p, 'away', False)
    if p.hang is None:
        p.hang = 180
    a = Art()
    a.layers.clear(); a.order.clear()
    for n in ('fxback', 'wback', 'back', 'legs', 'body', 'wmid', 'head', 'off', 'smear', 'arm', 'weapon', 'hand', 'fx'):
        a.use(n)
    p.u = u
    fall = p.fall
    # падение: тело заваливается назад и ложится на землю
    with a.at(-view, 0), a.at(30 + p.dx * .6 + 9 * fall, 60 + p.dy - 13 * min(1, fall), -88 * fall):
        with a.at(-30, -60):
            sc = u.size
            with a.at(30, 60, 0, sc * getattr(p, 'sq', 1), sc):
                with a.at(-30, -60):
                    a.use('legs'); u.legs(a, p)
                    with a.at(30 + p.dx * .4, 47 + p.bob, p.lean * .8):
                        with a.at(-30, -47):
                            a.use('back'); u.back(a, p)
                            a.use('body'); u.body(a, p)
                            a.use('head')
                            with a.at(31 + p.headx, 33 + p.bob * .25, -p.lean * .35 + (6 if p.hurt else 0)):
                                with a.at(-31, -33):
                                    u.head(a, p)
                            a.use('off')
                            arm(a, u, SO, p.off, 1, u.aw)
                            with a.at(*p.off, p.oa):
                                u.offhand(a, p)
                            a.use('wmid' if p.away else 'arm')
                            arm(a, u, SH, p.hand, -1, u.aw)
                            if not p.drop:
                                a.use('wback' if p.behind else 'weapon')
                                with a.at(*p.hand, p.wa):
                                    u.weapon(a, p)
                            a.use('hand')
                            with a.at(*p.hand, p.wa):
                                u.fist(a, p)
                            a.use('fx')
                            tip = None
                            if p.smear:
                                a.use('smear'); smear(a, u, p); a.use('fx')
                            if p.pose == 'skill' and (p.f < 9 or getattr(u, 'far', ())):
                                u.fx(a, p)
                            elif p.pose == 'attack' and p.f == HIT:
                                spark(a, u, p)
    if p.drop:
        a.use('weapon')
        q = p.drop
        with a.at(44 + 6 * q, 44 + 14 * q - 14 * math.sin(math.pi * min(1, q)), u.wa + 78 * q, u.size):
            u.weapon(a, p)
        if q > .5:
            a.use('fx')
            for i in range(u.tier + 2):
                x = 8 + (i * 37 + 11) % 44; a.coin(x, 60 - max(0, (1.3 - q) * 14 * ((i % 3) + 1) / 3), 2, .8)
    a.use('fxback')
    if fall < .1:
        view or u.aura(a, p)
    return a


def smear(a, u, p):
    """след оружия — дуга со светлой кромкой"""
    m = u.smear
    if p.smear == 'line':
        x, y = d(p.th); hx, hy = p.hand
        for o, l0, t in ((-3, 12, 2), (0, 18, 3), (3, 10, 2)):
            ox, oy = -y * o, x * o
            a.l(m, t, 1.2, hx + ox - x * 5, hy + oy - y * 5, hx + ox - x * (5 + l0), hy + oy - y * (5 + l0))
        return
    if p.smear == 'off':
        x, y = d(p.th); hx, hy = p.off
        for o in (-2, 2):
            a.l(m, 3, 1.2, hx - y * o - x * 6, hy + x * o - y * 6, hx - y * o - x * 15, hy + x * o - y * 15)
        return
    a0, a1 = p.smear; o = getattr(p, 'sh', (0, 0))
    cx, cy = SH[0] - 3 + o[0], SH[1] + 1 + o[1]
    R = 13 + u.wlen
    if getattr(u, 'steel_', 0): x, y = d(p.wa); R = math.hypot(p.hand[0] + x * u.wlen - cx, p.hand[1] + y * u.wlen - cy) + 1      # след ровно по острию
    n = 14
    out, inn = [], []
    for i in range(n + 1):
        t = i / n; q = a0 + (a1 - a0) * t; x, y = d(q)
        out += [cx + x * R, cy + y * R]
        r2 = R - 1 - u.swidth * .75 * t ** 1.6
        inn += [(cx + x * r2, cy + y * r2)]
    pts = out + [v for q in reversed(inn) for v in q]
    a.flat(m, 3, *pts)
    a.l(m, 4, 1.4, *out[len(out) // 3 // 2 * 2:])


def spark(a, u, p):
    x, y = d(p.th)
    R = 12 + u.wlen if u.kind == 'swing' else (15 + u.wlen if u.kind == 'thrust' else 23)
    o = getattr(p, 'sh', (0, 0)); bx, by = (SH[0] - 3 + o[0] + x * R, SH[1] + 1 + o[1] + y * R) if u.kind == 'swing' else (p.hand[0] + x * (u.wlen + 2), p.hand[1] + y * (u.wlen + 2))
    if getattr(u, 'steel_', 0): z, v = d(p.wa); bx, by = p.hand[0] + z * (u.wlen - 5), p.hand[1] + v * (u.wlen - 5)
    a.hit = a.tr(bx, by)                                      # куда пришёлся удар: по этой точке сборка считает шаг к цели
    for q in range(0, 360, 45):
        r0, r1 = (3, 8) if q % 90 == 0 else (3, 5)
        ux, uy = d(q + 20)
        a.l('glow', 4 if q % 90 == 0 else 2, 1.3, bx + ux * r0, by + uy * r0, bx + ux * r1, by + uy * r1)
