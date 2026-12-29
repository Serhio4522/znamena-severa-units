"""Живые драконы и гидры. Хвост, туловище и шея — одна трубка вдоль хребта: шея не может «съехать» с тела.
Костяной дракон рисуется по-старому в myths.py. Координаты: земля на 58, морда вправо, единица = size пикселей."""
import math
import numpy as np
from kit import INK, N, XX, YY


def mix(a, b, t): return a + (b - a) * t


def path(pts, k=8):
    """кривая через опорные точки (x, y, толщина)"""
    q = [pts[0]] + list(pts) + [pts[-1]]; out = []
    for i in range(1, len(q) - 2):
        a, b, c, e = q[i-1:i+3]
        for j in range(k):
            t = j / k; out.append(tuple(.5 * (2*v + (w-u)*t + (2*u-5*v+4*w-z)*t*t + (3*v-u-3*w+z)*t**3) for u, v, w, z in zip(a, b, c, e)))
    return out + [tuple(pts[-1])]


def mask(a, P, off=0, k=1):
    """трубка: круги вдоль кривой; off — сдвиг к брюху в долях радиуса, k — доля радиуса"""
    m = np.zeros((N, N), bool); A, B, C, D = a.mat[:4]; s = math.sqrt(abs(A*D - B*C)); px, py = XX + .5, YY + .5
    for i, (x, y, w) in enumerate(P):
        if off: nx, ny = normal(P, i); x += nx * w/2 * off; y += ny * w/2 * off
        u, v = a.tr(x, y); r = max(.5, w/2 * k * s); m |= (px-u)**2 + (py-v)**2 <= r*r
    return m


def normal(P, i):
    """в сторону брюха: вниз у спины, вперёд у шеи"""
    p, q = P[max(0, i-1)], P[min(len(P)-1, i+1)]; dx, dy = q[0]-p[0], q[1]-p[1]; l = math.hypot(dx, dy) or 1
    return -dy/l, dx/l


def tube(a, mat, P, **k): m = mask(a, P); a.put(mat, m, **k); return m


def belly(a, mat, P, m, i0, i1, step=3, lift=0):
    """брюшные пластины одной лентой по краю трубки"""
    Q = P[i0:i1]; w = mask(a, Q, .68, .56) & m; a.put(mat, w, ink=False, vol=2, lift=lift)
    for i in range(i0 + 1, i1, step):
        x, y, r = P[i]; nx, ny = normal(P, i); r /= 2; a.l(mat, 1 + min(0, lift), 1, x + nx*r*.3, y + ny*r*.3, x + nx*r*.86, y + ny*r*.86)


def crest(a, mat, P, idx, h, lean=.7):
    for n, i in enumerate(idx):
        x, y, w = P[i]; nx, ny = normal(P, i); tx, ty = -ny, nx; k = h * (.75 + .25 * (n % 2)); bx, by = x - nx*w*.36, y - ny*w*.36      # t — к хвосту
        a.P(mat, bx - tx*2.4, by - ty*2.4, bx + tx*2.4, by + ty*2.4, bx - nx*(k + w*.14) + tx*k*lean, by - ny*(k + w*.14) + ty*k*lean, vol=1)


def foot(a, m, claw, x, y, s=1, far=False, ang=0):
    """стопа с тремя пальцами, когти короткие и у самой земли"""
    with a.at(x, y, ang, s):
        a.S(m, -4, -2.6, -1, -5.4, 3, -4.6, 6.6, -2, 6.8, .4, 0, .8, -3.6, .4, vol=1, lift=-1 if far else 0)
        for k in (1.6, 4): a.l(m, 0, .9, k, -2, k + .5, .2)
        for k in (.4, 3.2, 6): a.P(claw, k - .9, -.7, k + .9, -.7, k + 1.6, 1.5, vol=0, ink=False, lift=-1 if far else 1)


def limb(a, m, pts, far=False):
    """нога из бедра, голени и плюсны; контур мягкий, своего тёмного тона"""
    tube(a, m, path(pts, 5), vol=3, lift=-1 if far else 0)


def head(a, p, u, m, jaw, s=1, horn=None, H=1, i=0, dim=0, mouth=True):
    """голова почти в профиль: клин морды, тяжёлое надбровье, рога назад, дальний глаз выглядывает из-за переносицы"""
    horn = horn or u.spike; g = jaw * 30; hyd = hasattr(u, 'heads')
    horn_(a, horn, 3.4, -5.6, 9.4*H, 20, -1, 3.6)                      # дальний рог
    a.P(horn, -3, 2.4, -10 - H, 1.4, -5, 5.4, vol=1, lift=dim); a.P(horn, -2, 5, -8 - H, 7.6, 0, 8, vol=1, lift=dim)      # шипы на скуле
    with a.at(-1, 3, g):                                                         # нижняя челюсть
        a.S(m, -2.6, -1, 5, .4, 13.4, -.4, 16, 1, 14, 3.2, 6, 4.6, -1.4, 4, vol=1, lift=min(0, dim))
        a.l(u.pale, 3 + dim, 1.3, 1, 3.4, 7, 3.6, 13, 2.2)
        if jaw > .2:
            a.flat('wine', 1, 1, -1.6, 14, -.6, 14, 1, 4, 1.6); a.l('ruby', 3, 1.8, 4, .4, 9, .2, 12, -.6)
            for x in (8, 12.4): a.P('white', x - 1, .4, x + 1, .4, x + .2, -2.6, vol=0, ink=False)
    a.S(m, -6, 1, -5, -5, 0, -8, 5, -7.4, 9, -4.4, 14, -3.8, 18, -1.6, 18, 1.6, 15, 3, 8, 3.2, 3, 4.4, -3, 5, vol=2, lift=dim)
    for x, h in ((15.4, 2.6), (11.6, 1.8), (8, 2.2)): a.P('white', x - 1, 2.2, x + 1, 2.2, x + .1, 3 + h, vol=0, ink=False)
    a.l(INK, 0, 1, 16.4, 2.8, 8, 3, 3, 4)                                        # щель рта
    a.l(m, 4 + min(0, dim), 1.2, 7.6, -3.6, 13, -2.8, 16, -1.6); a.l(INK, 0, 1.2, 15.2, -.9, 16.2, -.5)
    a.P(m, 5, -6, 9.6, -9, 10.6, -4.6, vol=1, lift=-1)                           # дальнее надбровье
    a.P(INK, .2, -5, 7.8, -2.8, 6.8, -.1, 2, -.3, vol=0, ink=False)
    if p.hurt or p.fall > .5 or p.blink and not hyd: a.l(m, 1, 1.2, 1.6, -2.4, 6, -1.6)
    else:
        a.P(u.eyes, 1.6, -3.4, 6.8, -2.3, 6, -.7, 2.6, -.8, vol=0, ink=False, lift=1); a.l(INK, 0, .9, 4.6, -2.8, 4.4, -1); a.l(u.eyes, 3, 1.2, 9.4, -4.6, 10.6, -4.4)
    a.P(m, -1.6, -6, 2.4, -7, 8, -3.4, 7, -2.4, 0, -4.4, vol=1, ink=False, lift=1 + dim); a.l(INK, 0, .9, 0, -4, 7.4, -2.4)      # надбровье нависает над глазом
    horn_(a, horn, -1.6, -4.6, 12*H, 0, dim)
    if mouth: p.muz = a.tr(16, 3 + 5 * jaw)
    return a.tr(15, 3 + 5 * jaw)


def horn_(a, mat, x, y, l, turn, lift=0, w=4.4):
    """рог: у лба толстый, дугой назад и вверх сходит в остриё, с кольцами у основания"""
    q = math.radians(turn); at = lambda u, v, r: (x + u*math.cos(q) - v*math.sin(q), y + u*math.sin(q) + v*math.cos(q), r)
    P = path([at(1, .6, w), at(-.42*l, -.26*l, w*.78), at(-.86*l, -.44*l, w*.5), at(-1.14*l, -.86*l, .5)], 6); tube(a, mat, P, vol=1, lift=lift)


def wing(a, p, u, x, y, ang, k, far):
    """кожистое крыло: плечо, локоть, кисть и три пальца, край перепонки вырезан дугами"""
    lo = -1 if far else 0; w = p.wing; f = p.fall
    with a.at(x, y, ang + w * 26 - 34 * f, k, k * (1 - .45 * f)):
        W, T = (-12, -24), ((-31, -15), (-29, -1), (-18, 7))
        a.P(u.mem, 1, 2, -5, -13, *W, *T[0], -25, -10, *T[1], -20, -3, *T[2], -9, 3, vol=3, lift=lo)
        a.flat(u.mem, 1 + lo, -13, -20, -27, -4, -23, -5, -20, -4); a.flat(u.mem, 1 + lo, -11, -19, -18, 3, -13, 3.4, -10, 1)
        for t in T: a.l(u.mat, 1 if far else 2, 1.7, *W, *t)
        a.L(u.mat, 3.6, 0, 1, -4, -13, *W, vol=1, lift=lo); a.l(u.mat, 4 + 2*lo, 1.1, -1, -3, -4.6, -13, -11, -22)
        a.P(u.spike, W[0] - 1.6, W[1] + 1, W[0] + 2, W[1], W[0] + 2.6, W[1] - 7, vol=1, lift=lo)


def dragon(a, p, u):
    f = p.fall; q = math.radians(p.tilt * (1 - f)); sway = p.sway
    def B(x, y, w=0):
        """точка тела: наклон вокруг таза, дыхание, оседание"""
        X, Y = x - 20, y - 46; return 20 + X*math.cos(q) - Y*math.sin(q), 46 + X*math.sin(q) + Y*math.cos(q) + (p.bob + p.lo) * .8 + 7.4 * f, w
    # голова: в укусе отходит назад и вылетает вперёд на всю шею
    lu = getattr(p, 'lun', 0); hx, hy = 47 + p.hx, 12 + p.hy + p.bob * .5
    if lu < 0: hx += 8*lu; hy -= 2*lu
    elif lu: up = p.th < 60; tx, ty = (54, 6) if up else (57, 36) if p.th > 120 else (60, 22); hx, hy = mix(hx, tx, lu), mix(hy, ty, lu)
    hx, hy = mix(hx, 57, f), mix(hy, 53, f); L = max(0, lu) * (1 - f)
    n0 = B(39.4, 32, 13.4); n1 = (mix(mix(45.6, mix(n0[0], hx, .42), L), 48, f) + p.hx*.4, mix(mix(24.4, mix(n0[1], hy, .42) - 1, L), 50, f) + p.hy*.3 + p.bob*.6, 9.6)
    n2 = (mix(mix(42.4, mix(n0[0], hx, .76), L), 53, f) + p.hx*.8 + min(0, lu)*6, mix(mix(15.6, mix(n0[1], hy, .84), L), 52, f) + p.hy*.8, 8)
    t = p.tail * .1; tip = (-1 + sway*1.2, 33 + t + 20*f)
    P = path([(*tip, 1.4), (-2.4 + sway*.7, 41 + 13*f, 3.4), (2, 50 + 4*f, 5.4), (9.6, 51.6 + 2*f, 8.4), B(17, 44.6, 16.6), B(26, 41, 17), B(34, 38.6, 17.4), n0, n1, n2, (hx - 1, hy + 1.4, 8)])
    m = u.mat; sp = u.spike; cl = 'antler' if sp == 'coal' else sp; k = u.wingsz * getattr(p, 'big', 1)
    st, up_ = p.st, p.up; F = []
    for i, x in enumerate((25.6, 14.4, 45, 35.4)):
        far = i % 2 == 0; F.append((x + st[i]*6 + (4 if far else -1 if i == 1 else 3)*f, (56.4 if far else 58.4) - 5*up_[i]*(1-f) + f*(1 if far else 0)))
    def leg(i):
        x, y = F[i]; far = i % 2 == 0; sx = 7.4 if far else 0
        if i < 2: h = B(17.6 + sx, 44, 12.4 if not far else 11); kn = (mix(h[0], x, .3) + 4.4, mix(h[1], y, .48), 8.4 if not far else 7.6); ho = (x - 3.4, y - 6.4, 5.2)
        else: h = B(35.6 + sx, 42, 10.6 if not far else 9); kn = (mix(h[0], x, .5) - 2.4, mix(h[1], y, .46), 7); ho = (x - .8, y - 5.6, 5)
        limb(a, m, [h, kn, ho, (x - .4, y - 2.4, 4.8)], far); foot(a, m, cl, x, y, .98 if not far else .88, far)
    a.use('back')
    s = B(37, 32); wing(a, p, u, s[0], s[1], 30, k * .9, True)
    leg(0); leg(2)
    a.use('body')
    ice, fire = m == 'dblue', m == 'dred'
    if fire:                                                     # грива из живого огня от затылка до лопаток
        for n, i in enumerate(range(51, 76, 6)):
            x, y, w = P[i]; nx, ny = normal(P, i); fl = math.sin((p.t + n*.37) * math.tau); h = 9 + 2.6*fl
            for mat, z, r in (('flame', 1, 4.2), ('glow', .55, 2.2)): a.P(mat, x - nx*w*.3 + ny*r, y - ny*w*.3 - nx*r, x - nx*w*.3 - ny*r, y - ny*w*.3 + nx*r, x - nx*(w*.4 + h*z*.7) - 2.4*z + fl, y - ny*(w*.4 + h*z*.5) - 6.4*z, vol=1 if mat == 'flame' else 0, ink='s' if mat == 'flame' else False, lift=0 if mat == 'flame' else 1)
        crest(a, sp, P, (20, 26, 32, 38, 44), u.crest)
    else: crest(a, sp, P, (18, 24, 30, 36, 42, 48, 54, 60, 66, 71), u.crest * (1.35 if ice else 1), .3 if ice else .8)
    a.P(sp, tip[0] - 3.4, tip[1] + 3, tip[0] + .6 + sway*.3, tip[1] - 7, tip[0] + 3.6, tip[1] + 2, tip[0], tip[1] + 4, vol=1)      # наконечник хвоста
    b = tube(a, m, P, vol=4); belly(a, u.pale, P, b, 51, 78)
    for i, o in ((37, -.5), (41, -.1), (45, -.5), (52, -.35), (59, -.3), (66, -.3)):                 # редкие чешуйки, а не рябь
        x, y, w = P[i]; nx, ny = normal(P, i); x += nx*w/2*o; y += ny*w/2*o
        if fire: a.l('flame', 3, 1.2, x - 2, y - 1, x, y + .6, x + 1.6, y - .6)
        else: a.l(m, 1, 1.1, x - 1.8, y - .6, x, y + 1, x + 1.8, y - .6)
    leg(1); leg(3)
    s = B(30, 33); wing(a, p, u, s[0], s[1], -4, k, False)
    a.use('head')
    ang = (6 + p.ha * .8 - 8 * max(0, lu) * (p.th < 60)) * (1 - f) + 14 * f
    with a.at(hx, hy, ang, u.hs):
        head(a, p, u, m, p.jaw, H=u.horn)
        if m == 'dgold2': a.gem('ruby', 1.4, -7, 1.8); a.l('snout', 3, 1.2, 8, -4.4, 11, 1.6)
        if ice: [a.P('ice', x, y + 1.4, x + 2.6, y + 1, x - 1.6, y - 5, vol=1) for x, y in ((-3.4, -7), (.6, -8))]
        if p.charge > .2 and u.sk == 'shot': a.E(u.smear, 16, 4 + 4*p.jaw, 4.4*p.charge, vol=1, ink=False, lift=1); a.star(16, 4 + 4*p.jaw, 'white', 2)
    p.paw = a.tr(*F[3])


def hydra(a, p, u):
    f = p.fall; q = math.radians(p.tilt * (1 - f)); sway = p.sway; m = u.mat; n = len(u.nest); idle = p.pose == 'idle'; who = getattr(p, 'who', ())
    def B(x, y, w=0):
        X, Y = x - 22, y - 46; return 22 + X*math.cos(q) - Y*math.sin(q), 46 + X*math.sin(q) + Y*math.cos(q) + (p.bob + p.lo) * .6 + 6.4 * f, w
    H = []
    for i, (x, y, s, mid) in enumerate(u.nest):
        g = i - n; ph = p.t * math.tau + i * 2.4; bit = g in who; lu = p.lun if bit else 0; jaw = .05; ang = u.look_[i]
        wx = (2.2 if idle else 1.4) * math.sin(ph); wy = (1.5 if idle else 1.2) * math.sin(ph + 1.1)               # каждая голова покачивается сама по себе
        if idle and (p.f + 2*i) % 6 == 0 and i % 2 == 0 or idle and i == 1 and p.f == 3: jaw = .35                  # то одна, то другая шипит
        if bit: jaw = p.jaw
        elif g == -1 and p.pose not in ('attack', 'skill', 'idle'): jaw = p.jaw
        x += wx + p.hx * .6 + max(0, p.dx) * .2; y += wy + p.hy * .6 + p.bob * .5
        if lu < 0: x += 8*lu; y += 3*lu
        elif lu:
            tx, ty = (63, 20) if g == -1 else (60, 10) if g == -2 else (57, 1); ty += 13 * math.sin(math.radians(p.th - 90)); x, y = mix(x, tx, lu), mix(y, ty, lu); ang = mix(ang, 6, lu)
        fx, fy = (55, 53) if g == -1 else (30, 55.6) if g == -2 else (6, 55) if g == -3 else (12 + 14*i, 45 - 3*i)      # павшие шеи свешиваются через спину
        H.append(dict(x=mix(x, fx, f), y=mix(y, fy, f), s=s, ang=(ang + p.ha * .5) * (1 - f) + 12 * f, jaw=jaw, mid=mid, lu=max(0, lu), w=(wx, wy)))
    def neck(h, base):
        (ax, ay), (bx, by) = h['mid']; L = h['lu']; x, y = h['x'], h['y']; wx, wy = h['w']
        ax, ay = mix(mix(ax, mix(base[0], x, .4), L), mix(base[0], x, .4), f), mix(mix(ay, mix(base[1], y, .5), L), mix(base[1], y, .6), f)
        bx, by = mix(mix(bx + wx*.7, mix(base[0], x, .75), L), mix(base[0], x, .75), f), mix(mix(by + wy*.6, mix(base[1], y, .86), L), mix(base[1], y, .9), f); s = h['s']
        return [(ax, ay, 9.6*s + 1), (bx, by, 8.4*s), (x - .6, y + 1.6, 7.8*s)]
    t = p.tail * .08; tip = (0 + sway, 32 + t + 20*f)
    core = [(*tip, 1.4), (-2 + sway*.6, 41 + 12*f, 3.6), (3, 50.6 + 3*f, 6), (10.6, 51 + 2*f, 9.4), B(18, 44.4, 17.6), B(27, 41.6, 18.4), B(35, 39.4, 18.4)]
    F = [(x + p.st[i]*5.6 + (3 if i > 1 else -2)*f, (56.6 if i % 2 == 0 else 58.6) - 4.4*p.up[i]*(1-f)) for i, x in enumerate((26.6, 14.6, 46, 36))]
    def leg(i):
        x, y = F[i]; far = i % 2 == 0; sx = 8 if far else 0
        if i < 2: h = B(18 + sx, 46, 13 if not far else 11); kn = (mix(h[0], x, .3) + 4.4, mix(h[1], y, .5), 9.4 if not far else 8); ho = (x - 2.8, y - 6, 6)
        else: h = B(36 + sx, 43, 11.4 if not far else 9.6); kn = (mix(h[0], x, .5) - 2, mix(h[1], y, .46), 8); ho = (x - .8, y - 5.4, 6)
        limb(a, m, [h, kn, ho, (x - .4, y - 2.6, 5.6)], far); foot(a, m, 'antler', x, y, 1 if not far else .9, far)
    def draw_head(i):
        h = H[i]; dim = -1 if i in u.far_ else 0
        r = u.size if idle else 0; x, y = (round(h['x']*r)/r, round(h['y']*r)/r) if r else (h['x'], h['y'])
        with a.at(x, y, h['ang'], h['s']):
            head(a, p, u, m, h['jaw'], horn='antler', H=u.horn, dim=dim, mouth=False); tip_ = a.tr(16, 3 + 5*h['jaw'])
            u.deco(a, p, i)
        if i - n in who and (i == n - 1 or n - 1 - n not in who) or not who and i == n - 1: p.muz = tip_
    a.use('back'); leg(0); leg(2)
    bases = [B(*b) for b in u.roots]
    def far_neck(i):                                             # дальние шеи растут из-за лопаток, туловище закрывает их низ
        b = bases[i]; P = path([(b[0], b[1], 13*H[i]['s'] + 1)] + neck(H[i], b)); lo = -1 if i in u.far_ else 0
        crest(a, u.fin, P, (6, 10, 14, 18, 22), 4.4*H[i]['s'], .8); w = tube(a, m, P, vol=3, lift=lo); belly(a, u.pale, P, w, 5, 24, 3, lo)
        draw_head(i)
    [far_neck(i) for i in range(n - 1) if f < .4 or i < n - 3]
    a.use('body'); b = B(41, 33, 13.6); P = path(core + [b] + neck(H[-1], b))
    crest(a, u.fin, P, (18, 24, 30, 36, 42, 48, 54, 60, 66, 71), 5.4, .8)
    a.P(u.fin, tip[0] - 4, tip[1] + 3, tip[0] - 4.6, tip[1] - 5, tip[0], tip[1] - 2, tip[0] + 3.4, tip[1] - 6, tip[0] + 3, tip[1] + 2, vol=1)
    w = tube(a, m, P, vol=4); belly(a, u.pale, P, w, 51, 78); u.skin(a, B)
    leg(1); leg(3); a.use('head')
    if f >= .4: [far_neck(i) for i in range(max(0, n - 3), n - 1)]
    draw_head(n - 1); p.paw = a.tr(*F[3])
