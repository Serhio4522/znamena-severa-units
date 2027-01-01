"""Ветка Мамонта из Долины великанов: 10 зверей (31.12). Скелет свой: четыре ноги-столба, горб, хобот и бивни. Позы — те же поля, что у зверей (beast/beasts.py),
рисует их draw() ниже. Рисуется сразу в полный рост (size), игра ничего не растягивает."""
import math, sys
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'beast'), str(_A / 'giant')]
import bows
from types import SimpleNamespace as NS
from beasts import Beast, P0, mixp, REST
from wyrm import path, tube
from kit import Art, d, ramp, M, INK, N, OX, OY, XX, YY
from units import burst, ring, chain
from skeletons import smallskull
import giants
K = INK
M.update({k: v for k, v in giants.OWN.items() if k in ('rock', 'iron', 'moss', 'bronze')})
M.update(mane=ramp('120a10', '26151c', '3c2428', '553633', '76503f'), maneg=ramp('12121a', '22222e', '363846', '4e5262', '70768a'), maned=ramp('0a0a12', '15161f', '23252f', '343843', '4e5462'), manew=ramp('5a6078', '9298a8', 'c4c8cc', 'e6e8e4', 'fffef4'))
M.update(mam=ramp('26141c', '46281f', '74452c', '9c6a40', 'c89a62'), mamd=ramp('1a1018', '32202a', '543634', '7a5242', 'a67c5c'), mamk=ramp('0e0b14', '1f1a24', '37303a', '564c52', '84787a'), mamg=ramp('2c2a38', '4c4a58', '787480', 'a6a2a6', 'd8d4cc'),
         mamf=ramp('4a2c28', '7c5038', 'b07c4e', 'd8ac74', 'f4d8a4'), mamw=ramp('3c3e54', '6c7084', 'a2a6b0', 'd0d2d2', 'f8f6ec'), ivo=ramp('54402e', '96784e', 'd2b67e', 'f0dfae', 'fffbe2'), hideg=ramp('241a20', '40302f', '66504a', '8e7466', 'baa08a'), bludm=ramp('22101c', '4c1624', '7c2028', 'a83a34', 'd8705a'))


def rot(x, y, q): c, s = math.cos(math.radians(q)), math.sin(math.radians(q)); return x * c - y * s, x * s + y * c


def frame_(p):
    """куда уехала точка туши: наклон идёт вокруг задних ног, когда встаёт на дыбы, и вокруг середины, когда клонит голову"""
    f = p.fall; t = p.tilt * (1 - min(1, f)); px = 9 if t < 0 else 22; dy = p.bob * .7 + p.lo + 11 * min(1, f)
    def T(x, y): u, v = rot(x - px, (y - 46) * (1 - .2 * min(1, f)), t); return px + u, 46 + v + dy
    return T, t, px, dy


def draw(a, p, u):
    T, t, px, dy = frame_(p); f = min(1, p.fall); m, mh = u.mat, u.hair; w = u.lw

    def leg(i):
        far = i in (0, 2); rear = i < 2; x0 = (10, 3, 33, 25)[i]; sh = -1 if far else 0
        x = x0 + p.st[i] * 5.4; y = 59 - (2.4 if far else 0) - p.up[i] * 5; tx, ty = T(x0 + (1 if rear else 0), 38)
        if f: x += (-7 if rear else 9) * f * (1.2 if far else 1); y = 59 - (2 if far else 0)
        kx, ky = (tx + x) / 2 + (-1.4 if rear else 1.6) * (1 + p.up[i] * .8), (ty + y) / 2 + 1
        a.L(m, w, tx, ty, kx, ky, vol=3, lift=sh); r = w * .47                                                                  # голень и ступня — один столб: книзу чуть шире, подошва плоская
        a.S(m, kx - r, ky - 3, kx, ky - 5, kx + r, ky - 3, x + r * .94, y - 6, x + r * 1.16, y - 2.4, x + r * 1.2, y + .6, x + r * .9, y + 1.2, x - r * .9, y + 1.2, x - r * 1.14, y + .4, x - r * 1.06, y - 3, x - r * .92, y - 6, vol=4, lift=sh)
        for k, z in ((-.12, 1.7), (.42, 1.8), (.90, 1.5)): a.S('ivo', x + r * k - z, y + 1, x + r * k - z * .8, y - 1.5, x + r * k, y - 2.3, x + r * k + z * .8, y - 1.5, x + r * k + z, y + 1, vol=1, ink=False, lift=-1 if far else 0)
        for k in (-.7, -.2, .35): a.l(u.mane if not far else m, 1, 1.3, x + r * k, y - 8.6, x + r * k - .5, y - 4.4 - abs(k))      # щётка шерсти над копытцами
        if not far:
            for k in (-.3, .12): a.l(mh, 1, 1.2, kx + w * k, ky - 5, kx + w * k + .5, ky + 1)
            u.boot(a, p, i, x, y, kx, ky)
        if i == 3: p.paw = a.tr(x + 4, y)

    a.use('back'); leg(0); leg(2); a.use('body')
    q = p.tail * .4 + p.sway * 2
    with a.at(*T(-3, 29), 14 + q): a.L(m, 2.6, 0, 0, -3, 12, vol=1); a.S(u.mane, -5.4, 10, -1.4, 10, -1.6, 19, -4, 23, -5.6, 17, vol=1)
    with a.at(px, 46 + dy, t, 1, 1 - .2 * f), a.at(-px, -46):
        a.S(m, -5, 40, -5, 29, 0, 21, 8, 18, 15, 17, 22, 9, 30, 5, 37, 8, 42, 17, 44, 30, 40, 43, 30, 48, 12, 49, 0, 47, vol=7)
        for x, y in ((1, 25), (6, 22), (11, 24), (16, 20), (4, 31), (12, 31), (20, 25), (8, 37), (18, 35), (0, 36)): a.l(m, 1, 1.3, x, y, x - 1.4, y + 4.6)
        for x, y in ((3, 22), (9, 20.6)): a.l(m, 4, 1.3, x, y, x + 3.4, y - 1)
        a.S(u.mane, 8, 21, 14, 15.6, 21, 8, 29, 3, 37, 6, 42, 14, 42, 24, 39.4, 20.6, 37, 27, 34.4, 21.4, 31.4, 27.6, 28.6, 21.6, 25, 27, 22.6, 21.2, 18.4, 25.4, 16.4, 20.4, 11.4, 23.4, vol=3)      # грива на загривке: свисает прядями, темнее шкуры
        for x, y in ((17, 15), (23, 10.6), (29, 8), (35, 10), (31, 15), (25, 16)): a.l(u.mane, 1, 1.3, x, y, x - 1.6, y + 5.4)
        for x, y in ((19, 11.4), (26, 6.4)): a.l(u.mane, 4, 1.3, x, y, x + 3.4, y - 1.8)
    leg(1); leg(3)
    with a.at(px, 46 + dy, t, 1, 1 - .2 * f), a.at(-px, -46):
        s = p.sway * 1.1 - p.stride; L = u.shag; pts = []; n = 9                                                          # юбка из длинной шерсти закрывает верх ног
        for i in range(n * 2 + 1): z = i / (n * 2); x = 41 - 46 * z; pts += [x + s * (i % 2), (43 if i % 2 == 0 else 45.8 + L + (i * 5 % 4)) - (3 if z > .85 else 0)]
        im = a.img; was = im.copy(); a.P(m, -5, 34, 10, 31, 30, 31, 42, 33, *pts, vol=3); edge = [(a.tr(-60, 38)), (a.tr(90, 38))]; k = (edge[1][1] - edge[0][1]) / ((edge[1][0] - edge[0][0]) or 1); z = YY + .5 < edge[0][1] + (XX + .5 - edge[0][0]) * k; im[z] = was[z]      # верх юбки врастает в бок без черты
        for i in range(8): x = 38 - i * 5.4; a.l(m, 1, 1.4, x, 36 + i % 3, x - .6 + s * .6, 43 + L * .6); i % 2 and a.l(m, 3, 1.3, x + 2, 35, x + 1.6 + s * .5, 43 + L * .4)
        u.gear(a, p)
    # голова висит на загривке и ходит сама по себе
    hx, hy = T(40, 21); hx += p.hx + 2 * f; hy += p.hy + 7 * f; ang = p.tilt * .45 * (1 - f) + p.ha * .55 - 4 * f
    a.use('head')
    with a.at(hx, hy, ang):
        u.tusk(a, p, True); r = max(0, min(1, p.jaw)) * (1 - f); s = p.sway * .9
        a.S(m, -11, -1, -9, -11, -3, -17, 4, -17.6, 9, -12, 11.4, -4, 12, 5, 9, 12, 2, 14, -6, 11, vol=5)
        a.S(mh, -10, -6, -8, -14, -2, -20.6, 5, -20, 8.6, -14, 6, -13.6, 4.4, -9, 1.4, -13.4, -1.6, -8, -4, -12.6, -6.4, -6, vol=3); a.l(mh, 4, 1.3, -5, -15.6, 0, -18.6)
        if p.mouth or r > .4: a.S(K, 0, 11, 7, 11, 8, 15 + r * 2, 3, 17 + r * 2, -1, 14, vol=0, ink=False); a.S(m, -4, 11, 0, 13, 4, 17.4 + r * 2, 1, 20 + r * 2, -4, 16, vol=1)
        rest = ((7, 1, 11), (12, 9, 9.4), (13.4, 18, 7.6), (12 + s, 27, 6.2), (15 + s * 1.6, 33.6, 5), (19.6 + s * 1.6, 32.6, 4.2)); high = ((7, 1, 11), (15, 1, 9.4), (22, -5, 7.6), (25, -14, 6.2), (23, -22, 5), (18, -24.6, 4.2)); flat = ((7, 1, 11), (15, 7, 9.4), (23, 11, 7.6), (31, 13, 6), (37, 12, 5), (41, 9, 4.2))
        P = path([tuple(x + (y - x) * r + (z - x) * f for x, y, z in zip(i, j, k)) for i, j, k in zip(rest, high, flat)], 6); tube(a, m, P, vol=2)
        for i in range(5, len(P) - 3, 3): (x, y, g), (x1, y1, _) = P[i], P[i + 1]; l = math.hypot(x1 - x, y1 - y) or 1; v, z = -(y1 - y) / l, (x1 - x) / l; a.l(m, 1, 1, x - v * g * .34, y - z * g * .34, x + v * g * .34, y + z * g * .34)
        a.S(m, -9, 6, -3, 11, 3, 12, 1, 21, -2, 17, -4.6, 23, -7, 16, -10, 18, vol=2); a.l(m, 1, 1.2, -5, 12, -5.4, 18)      # борода
        u.face(a, p)
        if p.blink or p.hurt or f > .5: a.l(K, 0, 1.6, .6, -2.4, 5, -1.4)
        else: a.E(K, 2.8, -2.4, 2.7, 2.2, vol=0, ink=False); a.E(u.eyes, 3.2, -2.4, 1.7, 1.5, vol=0, ink=False, lift=1); a.tone('white', 4, 3.4, -3.2)
        a.l(mh, 0, 2, -1, -5.6, 6.4, -4.2); a.l(mh, 2, 1.2, -1, -6.4, 6, -5.2)
        e = 6 * math.sin(p.t * math.tau) * (p.pose in ('idle', 'walk')) - 16 * r
        with a.at(-6.6, -4, e): a.S(m, -1, -4, 3, -1, 3, 6, 0, 12, -5, 12.6, -8, 6, -6, -2, vol=2, lift=-1); a.S(m, -1, 0, 1, 2, 0, 7, -3, 9, -5, 5, vol=0, ink=False, lift=-2)
        u.tusk(a, p, False)
        v = a.tr(*u.tip); p.muz = v


def tusk(a, mat, pts, w, lift=0):
    n = len(pts); tube(a, mat, path([(x, y, w * (1 - (i / (n - 1)) ** 1.6 * .8)) for i, (x, y) in enumerate(pts)], 8), vol=2, lift=lift)


BIG = ((5, 9), (9, 18), (17, 24), (26, 24), (33, 18), (35, 9))


class Mammoth(Beast):
    size = 1.2; bulk = 1.45; scale = 1; mat = 'mam'; hair = 'mamd'; mane = 'mane'; eyes = 'amber'; lw = 11; shag = 3; tk = 6; pts = BIG; tip = (33, 17); reach = 1; smear = 'white'; kind = 'bite'; jawup = 1; pace = 12; walkfps = 9

    def motion(self, a, way='side'): return self.crush() if a == 'crit' else self.rush() if a == 'rush' else Beast.motion(self, a, way)
    def boot(self, a, p, i, x, y, kx, ky): pass
    def gear(self, a, p): pass
    def face(self, a, p): pass
    def tusk(self, a, p, far):
        s = .94 if far else 1; o = (4.4, -2.6) if far else (0, 0); pts = [(o[0] + x * s, o[1] + y * s) for x, y in self.pts]; tusk(a, 'ivo', pts, self.tk * (.9 if far else 1), -1 if far else 0); self.ware(a, p, pts, far)
    def ware(self, a, p, pts, far): pass

    def picture(self, p, arrows=True, view=0):
        p = NS(**{**REST, **p}); p.u = self
        if self.tier == 4 and p.pose in ('attack', 'skill'):      # самый большой: чтобы бивни и рога не упирались в край кадра
            p.dx -= 12 * min(1, max(0, p.dx) / 8)
            if p.tilt < -7: p.tilt = -7 + (p.tilt + 7) * .5; p.ha *= .7
        a = Art(); a.nofolk = p.cast; a.layers.clear(); a.order.clear(); z = self.size
        for n in ('fxback', 'hfire', 'wback', 'back', 'legs', 'body', 'wmid', 'head', 'off', 'smear', 'fx', 'fxfront'): a.use(n)
        with a.at(-view, 0), a.at(30 + p.dx, 60 + p.dy, 0, z * p.sq, z), a.at(-27, -60):
            draw(a, p, self)
            if p.bite: self.spark(a, p)
        a.hit = p.muz; a.use('fx')
        if p.pose == 'skill' and (p.f < 9 or self.far):
            with a.at(-view, 0): p.hand = (p.muz[0] - OX + view, p.muz[1] - OY); p.aim = (p.hand, p.th); self.fx(a, p)
        return a

    def spark(self, a, p):
        """росчерк бивней снизу вверх и звезда на месте удара"""
        a.use('fx'); old = a.mat; x, y = p.paw if p.bite == 2 else p.muz; z = self.size; x = min(x, N - 15 * z); a.mat = (z, 0, 0, z, x, y); x, y = d(p.th)
        if p.bite == 1: a.S('white', -13, 13, -2, 10, 6, 1, 7, -12, 10.6, 0, 5, 12, -4, 16, vol=0, ink=False)
        for q in range(0, 360, 45): u, v = d(q + 12); a.l('glow', 4 if q % 90 else 2, 1.5, u * 5, v * 5, u * 11, v * 11)
        if p.bite == 2: [a.E('dfur', k * (6 + 5 * i), 3 - i * 1.4, 4 - i, 3 - i * .7, vol=1, ink=False, lift=1) for k in (-1, 1) for i in range(3)]
        a.mat = old

    def idle(self):
        out = []
        for i in range(6): w = math.sin(i / 6 * math.tau); out.append(P0(bob=.5 + .5 * w, hy=.5 * math.sin(i / 6 * math.tau - .7), ha=.8 * w, tail=6 * w, blink=i == 4, t=i / 6, f=i, sway=w))
        return out
    def walk(self):
        out = []
        for i in range(8):
            z = i / 8 * math.tau; q = (0, math.pi, math.pi * .85, -.15 * math.pi); st = tuple(math.sin(z + v) for v in q); up = tuple(max(0, math.cos(z + v)) * .7 for v in q)
            out.append(P0(pose='walk', t=i / 8, f=i, st=st, up=up, bob=-1 * abs(math.cos(z)) + .5, tilt=.8 * math.sin(2 * z), ha=3 * math.sin(2 * z + 1), tail=8 * math.sin(z), sway=1.3 * math.sin(z)))
        return out

    def strike(self, way, own=True):
        """пригнул голову к земле, шагнул всем весом и поддел бивнями снизу вверх"""
        T, H = dict(side=(0, 0), up=(-10, -12), down=(5, 14))[way]; r = self.reach
        a_ = P0(dx=-3, lo=1.6, tilt=2, ha=14 + H * .3, hy=2, tail=-6, st=(.3, .3, -.2, -.2)); b = P0(dx=-7, lo=2, tilt=4, ha=20 + H * .3, hy=2, hx=-1, tail=-12, st=(.6, .6, -.4, -.4), charge=1)
        c = P0(dx=4 * r, dy=-1, lo=1, tilt=2 + T * .5, ha=18 + H, hy=1, hx=2, tail=10, st=(-1, -1, 1.2, 1), up=(0, 0, .9, .5)); e = P0(dx=9 * r, tilt=-6 + T, ha=-20 + H, hy=-2, hx=3, jaw=.55, tail=16, st=(-.8, -.8, .8, .8), up=(0, 0, .3, .2), bite=1, mouth=1)
        f = P0(dx=10 * r, tilt=-8 + T, ha=-26 + H, hy=-2, hx=2, jaw=.7, tail=10, st=(-.7, -.7, .7, .7), up=(0, 0, .3, .2)); ks = [mixp(P0(), a_, .7), a_, b, c, e, f, mixp(f, P0(), .6), P0()]; th = dict(side=90, up=30, down=150)[way]
        for i, k in enumerate(ks): k.update(pose='attack', f=i, t=i / 7, th=th, bite=int(i == 4), mouth=k['mouth'] if i == 4 else 0)
        return ks
    def dead(self): return [P0(pose='death', f=i, t=i / 7, hurt=True, fall=k, tilt=(0, -4, -3, 0, 0, 0, 0, 0)[i], jaw=(.3, .7, .5, .2, 0, 0, 0, 0)[i], mouth=int(0 < i < 4), tail=-16 * k, dy=0) for i, k in enumerate((0, .08, .25, .5, .8, 1.04, .98, 1))]
    def hurts(self): return [P0(pose='hurt', f=i, t=i / 4, dx=-4 * k, tilt=-3 * k, ha=-9 * k, lo=1.2 * k, jaw=.35 * k, tail=-14 * k, st=(.4 * k, .2 * k, .4 * k, .2 * k), hurt=i < 3, flash=i == 0) for i, k in enumerate((.6, 1, .6, .2))]

    def stomp(self):
        """второй обычный удар: привстал и обрушил обе передние ноги"""
        a_ = P0(lo=2, tilt=2, ha=8, st=(.3, .3, -.2, -.2), tail=-8); b = P0(dx=-3, tilt=-13, ha=-6, jaw=.5, st=(.2, .2, .2, .3), up=(0, 0, 2.2, 2.6), tail=-14); c = P0(dx=4, tilt=-17, ha=-10, jaw=.8, st=(-.2, -.2, .8, 1), up=(0, 0, 2.6, 3.2), mouth=1)
        e = P0(dx=11, tilt=4, lo=2, ha=10, jaw=.2, st=(-.8, -.8, 1.1, 1.3), tail=16); ks = [mixp(P0(), a_, .7), a_, b, c, e, dict(e, lo=3), mixp(e, P0(), .6), P0()]
        for i, k in enumerate(ks): k.update(pose='attack', f=i, t=i / 7, th=90, bite=2 * (i == 4))
        return ks
    def crush(self):
        """крит: встал на дыбы во весь рост и вогнал бивни сверху вниз"""
        a_ = P0(dx=-3, lo=3, tilt=3, ha=14, hy=2, st=(.4, .4, -.2, -.2), tail=-8); b = P0(dx=-6, tilt=-17, ha=-16, jaw=.7, st=(.2, .2, .2, .3), up=(0, 0, 2.4, 3), mouth=1, tail=-16); c = P0(dx=-5, tilt=-23, ha=-22, jaw=.7, st=(.1, .1, .3, .6), up=(0, 0, 4, 4.8), mouth=1, tail=-20)
        g = P0(dx=6, tilt=-12, ha=16, hy=2, jaw=.2, st=(-.5, -.5, .8, 1), up=(0, 0, 1.6, 2)); e = P0(dx=11, tilt=6, lo=2, ha=22, hy=2, hx=1, st=(-.9, -.9, 1.1, 1.2), tail=18); ks = [mixp(P0(), a_, .7), a_, b, c, dict(c, dx=-4), g, e, dict(e, lo=4), mixp(e, P0(), .6), P0()]
        for i, k in enumerate(ks): k.update(pose='attack', f=i, t=i / 9, th=90, bite=int(i == 6), k=1)
        return ks
    def rush(self):
        """разбег: 0–2 роет землю и пригибает бивни, 3–6 галоп по кругу, 7–8 тормозит всеми ногами. По полю везёт игра"""
        run = lambda i: dict(tilt=(3, -2, 3, 5)[i], dy=(0, -6, -5, 0)[i], ha=15 + (0, 3, 1, -2)[i], hy=2, hx=3, tail=22, st=((-1.4, -1.7, 1.8, 1.5), (-.3, .1, .6, .1), (1.6, 1.3, -1.5, -1.8), (.6, .3, -.4, 0))[i], up=((0, 0, .6, .4), (1.3, 1.1, 1.1, 1.3), (.6, .4, 0, 0), (.3, .7, .8, .5))[i], sway=(1, -1, 1, -1)[i], mouth=1)
        ks = [P0(dx=-3, lo=2, tilt=2, ha=16, hy=2, st=(.3, .3, -.1, .6), tail=-6), P0(dx=-6, lo=2.6, tilt=4, ha=18, hy=2, st=(.5, .5, -.3, -.8), up=(0, 0, 0, .8), tail=-10), P0(dx=-8, lo=3.6, tilt=5, ha=20, hy=2, st=(.8, .8, -.4, -.4), tail=-14, mouth=1)]
        ks += [P0(**run(i)) for i in range(4)] + [P0(dx=2, lo=3, tilt=-5, ha=-8, st=(1, 1, 1.1, 1.2), tail=8, jaw=.4), P0(dx=1, lo=1, tilt=-2, ha=-3, st=(.4, .4, .4, .4))]
        for i, k in enumerate(ks): k.update(pose='rush', f=i, t=i / 8)
        return ks


def dust(a, x, y, f, n=5):
    for i in range(n): t = (f / 6 + i / n) % 1; r = 6 * (1 - t) + 1; a.E('dfur', x - 30 * t - i % 3 * 5, y - 8 * t * (i % 2 + .5), r, r * .8, vol=1, lift=1, ink=False)


class Ram(Mammoth):
    """у кого разбег: в карточке он роет землю и срывается с места, по полю его везёт игра"""
    def act(self, way='side'):
        r = self.rush(); out = []
        for i, j in enumerate((0, 1, 2, 2, 3, 4, 5, 6, 7, 8)): k = dict(r[j]); k.update(pose='skill', f=i, t=i / 9, k=1 if 1 <= i <= 7 else .4, dx=k['dx'] + (0, 0, 0, 0, 4, 10, 14, 14, 8, 2)[i]); out.append(k)
        return out
    def fx(self, a, p):
        if 1 <= p.f <= 8: dust(a, 8, 60, p.f, 4 + self.tier)


def bands(a, pts, mat, ks, w=8, lift=0):
    """кольца на бивне"""
    P = path([(x, y, 1) for x, y in pts], 8)
    for k in ks: i = int(k * (len(P) - 2)); (x, y, _), (u, v, _) = P[i], P[i + 1]; l = math.hypot(u - x, v - y) or 1; n = (-(v - y) / l, (u - x) / l); g = w * (1 - (i / len(P)) ** 1.6 * .8) * .62 + .6; a.L(mat, 2.8, x - n[0] * g, y - n[1] * g, x + n[0] * g, y + n[1] * g, vol=1, lift=lift)


def cap(a, pts, mat, k0, w, lift=0):
    """железный наконечник: конец бивня одет в металл"""
    P = path([(x, y, w * (1 - (i / (len(pts) - 1)) ** 1.6 * .8)) for i, (x, y) in enumerate(pts)], 8); n = int(k0 * len(P)); tube(a, mat, [(x, y, r + 1.6) for x, y, r in P[n:]], vol=2, lift=lift)
    (x, y, _), (u, v, _) = P[-3], P[-1]; l = math.hypot(u - x, v - y) or 1; a.P(mat, u - (v - y) / l * 2, v + (u - x) / l * 2, u + (u - x) / l * 6, v + (v - y) / l * 6, u + (v - y) / l * 2, v - (u - x) / l * 2, vol=1, lift=lift)


def girth(a, mat, x, w=4, buckle=None):
    """подпруга вокруг туши"""
    a.L(mat, w, x + 4, 13 + (18 - x) * .16 + 4, x, 30, x + 1, 47, vol=1); buckle and a.E(buckle, x + .4, 33, 2.8, 2.8, vol=2)


# ================================================================== тир 0
class Mamont(Mammoth):
    id, name, tier = 'mamont', 'Мамонт', 0; size = 1.12; tk = 5.6; pts = ((5, 9), (9, 17), (16, 22), (24, 21), (29, 14)); tip = (28, 16)
    look = 'Дикий мамонт с горных пастбищ. Идёт за великанами сам: у них соль и тёплые костры.'


# ================================================================== бивни
class Taran(Ram):
    id, name, tier, skill = 'mamont_taran', 'Мамонт-таран', 1, 'Разбег'; size = 1.17; sk = 'cast'
    look = 'Бивни стянуты бронзовыми кольцами, на лбу толстая кожаная подушка. Сначала роет землю ногой, потом его уже не остановить.'
    def ware(self, a, p, pts, far): bands(a, pts, 'bronze', (.3, .62), self.tk, -1 if far else 0)
    def gear(self, a, p): girth(a, 'leath', 14, 4, 'bronze')
    def face(self, a, p): a.S('leath', 2, -16, 7, -14, 10.4, -8, 11, -1, 7.4, 1, 5.6, -5, 2.4, -9, vol=2); [a.E('bronze', x, y, 1.3, 1.3, vol=1) for x, y in ((5, -12), (8.4, -7), (9, -2))]


class Biven(Ram):
    id, name, tier, skill = 'zhelezny_biven', 'Железный бивень', 2, 'Сквозь строй'; size = 1.23; mat = 'mamd'; hair = 'mamk'; mane = 'maned'; tk = 6.4; shag = 2
    look = 'Кузнецы долины одели его бивни в железо, каждый наконечник весит с наковальню. Проходит сквозь строй, как плуг.'
    def ware(self, a, p, pts, far): q = -1 if far else 0; cap(a, pts, 'iron', .5, self.tk, q); bands(a, pts, 'iron', (.2,), self.tk, q)
    def gear(self, a, p):
        girth(a, 'coal', 9, 4, 'iron'); girth(a, 'coal', 21, 4, 'iron'); a.S('iron', 25, 12, 33, 8, 39, 13, 41, 24, 36, 33, 28, 30, 24, 20, vol=4); a.l('iron', 4, 1.4, 28, 13, 33, 11, 37, 14); [a.E('bronze', x, y, 1.4, 1.4, vol=1) for x, y in ((28, 17), (28.6, 25), (34, 29), (38, 22))]
    def face(self, a, p): a.S('iron', 1, -17, 7, -14.4, 11, -8, 12.4, 0, 9.4, 4, 6.6, -4, 2, -8.6, vol=3); a.l('iron', 4, 1.3, 5, -14, 9, -9.4, 10.6, -4); [a.E('bronze', x, y, 1.2, 1.2, vol=1) for x, y in ((5, -11), (9, -4))]


class Sokrushitel(Ram):
    id, name, tier, skill = 'sokrushitel_sten', 'Сокрушитель стен', 3, 'Ломает всё'; size = 1.3; mat = 'mamg'; hair = 'mamk'; mane = 'maneg'; tk = 7; shag = 2; eyes = 'flame'; sk = 'blow'; far = (1,); land = 5
    look = 'Лоб закован в плиту от крепостных ворот, в ней ещё торчат чужие стрелы. Стены он не обходит.'
    def ware(self, a, p, pts, far): q = -1 if far else 0; cap(a, pts, 'iron', .42, self.tk, q); bands(a, pts, 'bronze', (.14, .3), self.tk, q)
    def gear(self, a, p):
        girth(a, 'coal', 6, 4); girth(a, 'coal', 16, 4)
        for x, y in ((3, 22), (12, 20), (21, 15)): a.S('iron', x - 5, y, x, y - 6, x + 6, y - 5, x + 8, y + 5, x + 5, y + 14, x - 4, y + 14, vol=3); a.E('bronze', x + 1, y + 6, 1.8, 1.8, vol=1)
        a.S('iron', 27, 10, 35, 6, 41, 13, 43, 26, 37, 36, 28, 33, 25, 21, vol=4); a.l('iron', 4, 1.4, 30, 11, 35, 9, 39, 14); [a.P('bronze', x - 3, y + 2, x + q, y - 9, x + 3.6, y + 1, vol=1) for x, y, q in ((30, 10, -2), (37, 9, 2))]
    def face(self, a, p):
        a.P('iron', -2, -19, 6, -19, 13, -12, 15, -2, 13, 6, 7, 5, 5.4, -4, 0, -9, vol=4); a.l('iron', 4, 1.5, 5, -17, 11, -11, 12.6, -3); [a.P('bronze', x - 2.4, y - 2, x + 8, y - 4, x + 1, y + 2.6, vol=1) for x, y in ((9, -14), (13, -6), (13, 2))]
    def act(self, way='side'):
        ks = self.crush(); out = []
        for i, k in enumerate(ks): k = dict(k); k.update(pose='skill', f=i, t=i / 9, k=1 if 1 <= i <= 6 else .4, bite=0); out.append(k)
        return [*out[:4], *out[5:7], out[6], out[7], out[8], out[9]] if 0 else [dict(k, f=i) for i, k in enumerate([out[0], out[1], out[2], out[3], out[5], out[6], out[7], out[7], out[8], out[9]])]
    def fx(self, a, p):
        g = p.f - 5; X = bows.tx(self)
        if p.cast == 1 or not 0 <= g <= 4: return
        if g < 2: burst(a, X, 40, 26 + 6 * g, 'glow', 10, 9 * g, 2)
        for i, (x, y, q) in enumerate(((-1, -1, 20), (1, -1.1, -30), (-1.2, .1, 70), (1.2, .2, 10))):                     # щит разлетелся на четверти
            with a.at(X + x * (5 + g * 6), 40 + y * (5 + g * 6) + g * g * 1.6, q * g * .6): a.S('blue', -6, -6, 5, -6, 6, 3, 0, 7, -6, 4, vol=2); a.l('steel', 4, 1.6, -5, -5, 4, -5)


class Pogibel(Ram):
    id, name, tier, skill = 'pogibel_voysk', 'Погибель войск', 4, 'Неудержимый'; size = 1.35; mat = 'mamk'; hair = 'black'; mane = 'maned'; tk = 7.4; shag = 4; eyes = 'ruby'; pts = ((5, 9), (9, 19), (17, 25), (27, 25), (35, 18), (37, 7)); tip = (36, 16)
    look = 'Чёрный мамонт из старых песен великанов. На бивнях лезвия, на груди шлемы тех, кто встал у него на дороге. При нём сдаются крепости.'
    def ware(self, a, p, pts, far):
        q = -1 if far else 0; cap(a, pts, 'iron', .55, self.tk, q); bands(a, pts, 'gold', (.14, .34), self.tk, q)
    def gear(self, a, p):
        s = p.sway; a.P('bludm', -5, 24, 2, 18, 13, 17, 22, 10, 25, 30, 22 + s, 41, 17, 37, 13 + s, 44, 8, 38, 3 + s, 43, -3, 37, vol=4); a.l('gold', 3, 2, 25, 30, 22 + s, 40, 17, 36, 13 + s, 43, 8, 37, 3 + s, 42, -3, 36); smallskull(a, 9.6, 28, .95, 0, 'gold')
        a.S('iron', 25, 11, 34, 5, 41, 12, 43.6, 26, 38, 37, 28, 34, 24, 21, vol=4); a.l('gold', 3, 1.8, 27, 13, 34, 8, 40, 14, 41.6, 26); [a.P('iron', x - 3.4, y + 2, x + q, y - 12, x + 3.8, y + 1, vol=2) for x, y, q in ((27, 11, -4), (35, 7, 1))]
        for x, y in ((31, 24), (36, 31)): a.S('steel', x - 4.4, y + 3, x - 4, y - 3, x, y - 5.4, x + 4, y - 3, x + 4.4, y + 3, vol=2); a.l(K, 0, 1.6, x - 2.6, y + .4, x + 2.8, y + .4)
    def boot(self, a, p, i, x, y, kx, ky): a.L('iron', 4, x - 5.4, y - 7, x + 5.6, y - 7, vol=2); a.P('iron', x + 4, y - 9, x + 11, y - 9.4, x + 5, y - 5, vol=1)
    def face(self, a, p):
        a.P('iron', -3, -20, 6, -20, 13, -13, 15, -3, 13, 6, 7, 5, 5.4, -4, 0, -9, vol=4); a.l('gold', 3, 1.8, -1, -18.4, 5.6, -18.4, 11.4, -12, 13, -3); a.gem('ruby', 8.4, -9.4, 2.8); a.P('iron', 1, -19, 5, -32, 9, -16, vol=2)


# ------------------------------------------------------------------ бросок через себя
class Flip(Mammoth):
    sk = 'blow'; far = (1,); land = 5
    def act(self, way='side'):
        """поддел врага, вскинул бивни и перекинул через спину. Кадр 5 — враг оторвался от земли"""
        a_ = P0(dx=-3, lo=2, tilt=3, ha=20, hy=3, st=(.3, .3, -.2, -.2)); b = P0(dx=-5, lo=2, tilt=5, ha=22, hy=2, st=(.6, .6, -.4, -.4), charge=1); c = P0(dx=6, lo=2, tilt=5, ha=22, hy=2, hx=3, st=(-.6, -.6, .8, .8))
        e = P0(dx=5, tilt=-9, ha=-22, hy=-2, hx=1, jaw=.6, st=(-.7, -.7, .8, .8), up=(0, 0, .5, .8), mouth=1, bite=1); f = P0(dx=0, tilt=-19, ha=-46, hy=-2, hx=-4, jaw=.6, st=(-.4, -.4, .5, .7), up=(0, 0, 3, 3.8), mouth=1); g = P0(dx=-2, tilt=-16, ha=-52, hy=-1, hx=-5, jaw=.6, st=(-.2, -.2, .4, .6), up=(0, 0, 2.4, 3), mouth=1)
        ks = [mixp(P0(), a_, .7), a_, b, dict(b, lo=2.6), c, e, f, g, mixp(g, P0(), .65), P0()]
        for i, k in enumerate(ks): k.update(pose='skill', f=i, t=i / 9, th=90, k=1 if 1 <= i <= 7 else .4, mouth=k['mouth'] if 5 <= i <= 7 else 0)
        return ks
    def fx(self, a, p): pass


class Krivoy(Flip):
    id, name, tier, skill = 'krivoy_biven', 'Кривой бивень', 2, 'Поддеть бивнями'; size = 1.24; mat = 'mamf'; hair = 'mam'; tk = 7; pts = ((5, 9), (10, 18), (19, 22), (29, 18), (34, 7), (32, -5)); tip = (32, 14)
    look = 'Один бивень обломан в драке, второй загнулся крюком. Этим крюком и бросает врагов себе за спину.'
    def tusk(self, a, p, far):
        if far: tusk(a, 'ivo', [(9, 6), (13, 13), (19, 16)], 8.4, -1); a.P('ivo', 16, 13, 24, 11, 21, 16, 24, 19, 17, 20, vol=1, lift=-1)      # обломок
        else: tusk(a, 'ivo', self.pts, self.tk); bands(a, self.pts, 'leath', (.2, .26), self.tk)
    def gear(self, a, p):
        girth(a, 'leath', 17, 4, 'ivo'); [a.l('snout', 3, 1.8, x, 24, x + 4, 33) for x in (2, 6, 10)]; a.S('bludm', 24, 14, 33, 7, 40, 13, 41, 20, 34, 24, 26, 22, vol=3)
    def face(self, a, p): a.l('snout', 3, 1.8, 6, -13, 2, 3); a.l('snout', 3, 1.6, 9, -9, 7, -3)


class Groza(Flip):
    id, name, tier, skill = 'groza_ushchelya', 'Гроза ущелья', 3, 'Бросить в толпу'; size = 1.34; mat = 'mamg'; hair = 'mamw'; mane = 'manew'; tk = 8; shag = 5; eyes = 'aqua'; pts = ((5, 9), (10, 19), (20, 24), (31, 20), (37, 8), (34, -7)); tip = (35, 14)
    look = 'Седой одиночка держит целое ущелье. В шерсти застряли обломки копий, бивни расписаны знаками великанов. Чужие здесь летают.'
    def ware(self, a, p, pts, far):
        bands(a, pts, 'iron', (.12, .24), self.tk, -1 if far else 0)
        if not far: [a.l('cyan' if 'cyan' in M else 'aqua', 2, 1.8, x, y, x + 3, y + 4) for x, y in ((15, 21), (20, 22.6), (25, 21.4))]
    def gear(self, a, p):
        for x, y, q in ((8, 19, -34), (18, 14, -14), (3, 25, -52)):                     # застрявшие копья
            with a.at(x, y, q): a.L('wood', 2, 0, 4, 0, -13, vol=1); a.P('linen', -1, -11, 5, -13, 4, -8, vol=0)
        a.S('mamw', 21, 15, 30, 4, 39, 9, 43, 20, 44, 34, 39, 30, 36, 38, 32, 31, 28, 37, 25, 28, 21, 31, vol=4); [a.l('mamw', 1, 1.4, x, 16, x - 1, 26) for x in (26, 31, 36)]; a.L('leath', 3.4, 24, 26, 33, 31, 42, 29, vol=1); [a.P('ivo', x - 1.6, y, x + 1.6, y, x, y + 7, vol=1) for x, y in ((28, 29), (33, 31.4), (38, 30.6))]
    def face(self, a, p): a.l('aqua', 2, 2, 8.6, -12, 6, -6, 9, -1); a.l('aqua', 2, 1.8, 4, 3, 7.6, 5.6)


# ------------------------------------------------------------------ шкура: прикрывает собой
class Wall(Mammoth):
    sk = 'cast'; hits = 2
    def act(self, way='side'):
        """упёрся всеми ногами и подставил лоб: стрелы вязнут в шерсти"""
        e = P0(lo=2.4, tilt=2, ha=9, hy=2, st=(-.6, -.6, .7, .7), tail=6); out = []
        for i, q in enumerate((.3, .7, 1, 1, 1, 1, 1, .8, .4, 0)): k = mixp(P0(), e, q); k.update(pose='skill', f=i, t=i / 9, k=q, sway=math.sin(i * 1.4) * q, dx=-1.4 * (i in (4, 6)), blink=i in (4, 6)); out.append(k)
        return out
    def fx(self, a, p):
        for i in range(self.hits):
            t = p.f - 2 - i * 1.4; x0, y = 66 - i * 3, 14 + i * 13
            if t < 0: continue
            if t < 2: x = x0 + 30 * (1 - t / 2); q = 0
            else: x = x0 + (t - 2) * 5; y += (t - 2) ** 2 * 2.4; q = (t - 2) * 46      # стрела отскочила и падает
            if y > 60: continue
            with a.at(x, y, -90 + q): a.L('wood', 1.8, 0, 14, 0, 0, vol=0); a.P('steel', -2.6, 1, 0, -5, 2.6, 1, vol=0); a.L('linen', 3, 0, 12, 0, 15, vol=0)
            if 1.6 < t < 3: burst(a, x0, 14 + i * 13, 9, 'glow', 7, 12, 1.6)


class Kosmatyy(Wall):
    id, name, tier, skill = 'kosmaty_mamont', 'Косматый мамонт', 1, 'Живая стена'; size = 1.18; mat = 'mamf'; hair = 'mam'; shag = 8; pts = ((5, 9), (9, 17), (16, 22), (24, 21), (29, 14)); tip = (28, 16)
    look = 'Шерсть до самой земли, такая густая, что стрелы в ней теряются. За ним греются и люди, и великаны.'
    def gear(self, a, p):
        s = p.sway; a.S('mam', 18, 18, 28, 4.6, 37, 9, 42, 20, 43, 34, 39, 45 + s, 36, 36, 32, 47 + s, 28, 36, 24, 45 + s, 22, 34, vol=4); [a.l('mam', 1, 1.5, x, 18, x - 1 + s * .5, 33) for x in (26, 31, 36, 40)]; a.l('mam', 4, 1.4, 26, 10, 31, 7.6)
    def face(self, a, p): a.S('mam', 0, -18, 6, -17, 10, -10, 10.6, -4, 7.4, -7, 6, -1, 4, -8, 1, -4, vol=2)


class Bronya(Wall):
    id, name, tier, skill = 'bronenosny_mamont', 'Броненосный мамонт', 2, 'Толстая шкура'; size = 1.26; mat = 'mam'; hair = 'mamd'; shag = 4; tk = 6.4
    look = 'Поверх шерсти уложены железные пластины, каждая с хороший щит. Мечи о него тупятся.'
    def plates(self, a, mat='iron', trim='bronze'):
        for j, (y0, n) in enumerate(((21, 5), (29, 5), (37, 5))):
            for i in range(n):
                x = -2 + i * 6.4 + (j % 2) * 2; y = y0 - max(0, i - 1) * (1.6 if j < 2 else .6); a.P(mat, x - 3.4, y - 4, x + 3.6, y - 4.6, x + 3.8, y + 4, x, y + 6.6, x - 3.4, y + 4.4, vol=2); a.tone(trim, 3, x, y - 2)
    def gear(self, a, p):
        self.plates(a); a.S('iron', 25, 12, 34, 7, 40.6, 13, 42.6, 26, 37, 37, 29, 34, 25, 22, vol=4); a.l('bronze', 3, 1.8, 28, 14, 34, 10, 39, 15, 40.6, 26, 36, 34); a.E('bronze', 33.4, 22, 4.4, 4.6, vol=3)
    def face(self, a, p): a.S('iron', 0, -18, 7, -15, 11, -8, 12.4, 0, 9.4, 3, 6.6, -4, 1.6, -8.6, vol=3); a.l('bronze', 3, 1.6, 3, -16, 8.4, -11.6, 10.8, -4)
    def ware(self, a, p, pts, far): bands(a, pts, 'iron', (.2, .4), self.tk, -1 if far else 0)
    def fx(self, a, p):
        if p.f in (3, 4, 6, 7): x, y = ((62, 24), (62, 24), (56, 40), (56, 40))[(3, 4, 6, 7).index(p.f)]; g = p.f in (4, 7); burst(a, x, y, 10 + 4 * g, 'glow', 8, 10 + 20 * g, 1.8); [a.l('white', 4, 1.6, x + 4, y - 4, x + 15 + 4 * g, y - 13 - 4 * g)]


class Krepost(Bronya):
    id, name, tier, skill = 'khodyachaya_krepost', 'Ходячая крепость', 3, 'Широкая спина'; size = 1.36; mat = 'mamg'; hair = 'mamk'; mane = 'maneg'; shag = 5; tk = 7.4; hits = 3; eyes = 'ice'
    look = 'Вдоль хребта каменные зубцы, по бокам щиты всего племени. За такой спиной помещается целый отряд.'
    def gear(self, a, p):
        for x, y in ((0, 19), (8, 16.4), (16, 13), (24, 6)): a.P('rock', x - 3.6, y + 6, x - 3.4, y - 6, x + 3.6, y - 7, x + 4, y + 4, vol=3); a.l('rock', 4, 1.2, x - 2, y - 4.4, x + 2.6, y - 5)      # зубцы стены на хребте
        a.L('iron', 5, -4, 26, 6, 22.6, 18, 19, 27, 13, vol=2)
        for i, (x, y, m) in enumerate(((2, 33, 'bludm'), (12.4, 32, 'blue'), (22.6, 30, 'bludm'))): a.E(m, x, y, 6.6, 7.6, vol=3); ring(a, x, y, 6.2, 7.2, 'iron', 3, 1.8); a.E('bronze', x, y, 2.4, 2.6, vol=2)
        a.S('iron', 27, 10, 36, 6, 42, 13, 44, 27, 38, 39, 30, 36, 26, 22, vol=4); a.l('silver', 3, 1.8, 30, 12, 36, 9, 40.6, 15, 42, 27, 37, 36); a.P('rock', 31, 18, 38, 17, 39, 27, 35, 31, 31, 27, vol=3)
    def face(self, a, p):
        a.P('iron', -4, -20, 7, -20, 13, -13, 14.6, -2, 12, 5, 6.8, 4, 5.4, -4, 0, -9, vol=4); [a.P('rock', x - 2.4, y + 2, x - 2.4, y - 5, x + 2.4, y - 5, x + 2.4, y + 2, vol=2) for x, y in ((-3, -20), (3, -21), (9, -18))]; a.l('silver', 3, 1.5, 2, -13, 8, -11, 11.6, -4)
    def boot(self, a, p, i, x, y, kx, ky): a.L('iron', 4, x - 5.4, y - 7, x + 5.6, y - 7, vol=2)
    fx = Wall.fx


EVERY = [Mamont, Taran, Biven, Sokrushitel, Pogibel, Krivoy, Groza, Kosmatyy, Bronya, Krepost]
KEEP = 'mamont sokrushitel_sten pogibel_voysk krivoy_biven groza_ushchelya bronenosny_mamont khodyachaya_krepost'.split()      # 01.01.2027: ветка начинается с тира 2, остальные облики только чтобы занять у них позы
ALL = [U for U in EVERY if U.id in KEEP]
for _u in ALL: _u.tier = dict(mamont=2, krivoy_biven=3, groza_ushchelya=4, bronenosny_mamont=3, khodyachaya_krepost=4).get(_u.id, _u.tier)
PARENT = dict(sokrushitel_sten='mamont', pogibel_voysk='sokrushitel_sten', krivoy_biven='mamont', groza_ushchelya='krivoy_biven', bronenosny_mamont='mamont', khodyachaya_krepost='bronenosny_mamont')
TITLE, START = 'Ветка Мамонта', 'pogibel_voysk'
LINES = [('Таран', 'mamont sokrushitel_sten pogibel_voysk'), ('Бросок', 'mamont krivoy_biven groza_ushchelya'), ('Стена', 'mamont bronenosny_mamont khodyachaya_krepost')]
