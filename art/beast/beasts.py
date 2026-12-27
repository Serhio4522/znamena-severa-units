"""Ветка Приручённых зверей: 27 зверей. У них четыре лапы, поэтому свой скелет: motion — позы, picture — кадр (engine.py и branch.py зовут их сами).
Влево вверх и влево вниз зверь не бьёт через спину: сначала разворачивается (noway)."""
import math, sys
from pathlib import Path
from types import SimpleNamespace as NS
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'skeleton'), str(_A / 'spirit'), str(_A / 'sorcerer')]
import engine, bows
from engine import Fighter, limb
from kit import Art, d, ramp, M, INK, N, OX, OY
from units import burst, ring, chain, feather
from spirits import flake, icicle
from sorcerers import blaze, boomfire, send, shard
K = INK
M.update(
    wolf=ramp('2a2c40', '4c5068', '7e849a', 'aeb6c8', 'e2eaf4'), dwolf=ramp('221e30', '3e3a50', '625c70', '928c9c', 'c8c4cc'), swolf=ramp('4a5068', '7e869c', 'b4bccc', 'dce2ea', 'ffffff'), rwolf=ramp('341c26', '6a3a2c', 'a4643c', 'd09458', 'f4cc90'),
    kwolf=ramp('0e0c1a', '1e1a2c', '34304a', '565070', '8c86a4'), bwolf=ramp('22101c', '44182a', '742434', 'a84848', 'dc8c78'), gwolf=ramp('46302a', '7c5838', 'b48c50', 'dcbc78', 'fbe8b4'), nwolf=ramp('4c6490', '86a2c8', 'cadcee', 'f0f8ff', 'ffffff'),
    boar=ramp('2a1822', '4c2e2c', '7a5040', 'a4785a', 'd0a884'), dboar=ramp('1c1420', '36262e', '584044', '806460', 'b0968c'), snout=ramp('5a2c34', '94544c', 'c8846c', 'e8b094', 'ffd8c0'),
    bear=ramp('2c161e', '522c26', '864e34', 'b27848', 'dca870'), dbear=ramp('1e1218', '3a2224', '603a30', '8a5c44', 'bc8c66'), kbear=ramp('0f0d18', '201c2a', '3a3440', '5c5460', '948c94'), hbear=ramp('3a2220', '6c4430', 'a4723e', 'd09c54', 'f4cc80'),
    elk=ramp('2e1a20', '583628', '8c5e3c', 'b88856', 'e2b880'), delk=ramp('261820', '483030', '745244', '9e7a60', 'ccac8c'), welk=ramp('3c2a30', '6c5250', '9e8878', 'ccbca4', 'f0e8d4'), antler=ramp('5a3c30', '946a48', 'ccA470', 'ecd09c', 'fff2cc'),
    dgreen=ramp('0e2c30', '1a5244', '34885c', '68b870', 'b4e898'), dgold2=ramp('1c2434', '2e4650', '4c7470', '7ca894', 'c0dcc0'), dred=ramp('3a0c20', '78182a', 'c4342c', 'ee6a38', 'ffb868'), dblue=ramp('142a5c', '24549a', '4a94d4', '88ccf4', 'd8f8ff'),
    belly=ramp('6c4a34', 'a47c4c', 'd8b470', 'f2dca0', 'fff8d8'), hydra=ramp('0c2c3c', '145060', '2a8484', '5cb8a4', 'a8ecc8'), ohydra=ramp('1e2420', '3a4830', '64784a', '94a868', 'ccdc9c'), vhydra=ramp('241238', '46246a', '7a42a4', 'ac74d0', 'e2b4f8'), iron_=ramp('1c2034', '363c56', '5e6884', '949eb8', 'd4dcec'))


def lerp(a, b, t): return a + (b - a) * t


# ------------------------------------------------------------------ позы зверя
REST = dict(dx=0, dy=0, bob=0, lo=0, tilt=0, ha=0, hx=0, hy=0, jaw=0, tail=0, st=(0, 0, 0, 0), up=(0, 0, 0, 0), wing=0, fall=0, sq=1, blink=False, hurt=False, mouth=0, charge=0, shot=0, smear=None, th=90, k=0, sway=0, stride=0, lift=0,
            pose='idle', t=0, f=0, cast=0, wa=90, hand=(50, 34), off=(14, 43), flash=False, bite=0, lean=0, hang=180)


def P0(**k): o = dict(REST); o.update(k); return o


def mixp(a, b, t):
    o = dict(a)
    for k in ('dx', 'dy', 'bob', 'lo', 'tilt', 'ha', 'hx', 'hy', 'jaw', 'tail', 'wing', 'charge'): o[k] = lerp(a[k], b[k], t)
    for k in ('st', 'up'): o[k] = tuple(lerp(x, y, t) for x, y in zip(a[k], b[k]))
    return o


class Beast(Fighter):
    kind = 'bite'; dies = 'fall'; beast = True; size = 1; scale = 1; noway = ('upl', 'downl'); sk = 'cast'; skill = ''; far = (); smear = 'white'; folk = False
    feet = (12, 20, 33, 41); top = ((15, 45), (19, 45), (35, 45), (39, 45)); lw = (8, 5); piv = (36, 38); tail0 = (10, 38); wide = 7      # лапы: задняя дальняя, задняя ближняя, передняя дальняя, передняя ближняя
    mat = 'wolf'; pale = 'fur'; sock = None; reach = 1; bend = 3.4; bounce = 1; legbase = 56; tipxy = (27, -5); roar = -34; hop = 1; nod = 0          # nod — насколько туша клонится вперёд, когда зверь пал

    # --- движения
    def motion(self, a, way='side'):
        if a.startswith('attack_'): return self.strike(a[7:])
        return dict(idle=self.idle, walk=self.walk, hurt=self.hurts, death=self.dead)[a]() if a != 'skill' else self.act(way)

    def idle(self):
        out = []
        for i in range(6): w = math.sin(i / 6 * math.tau); out.append(P0(bob=.5 + .5 * w, hy=.5 * math.sin(i / 6 * math.tau - .7), tail=5 * w, blink=i == 4, t=i / 6, f=i, sway=w, wing=.12 * w))
        return out

    def walk(self):
        out = []
        for i in range(8):
            a = i / 8 * math.tau; q = (0, math.pi, math.pi * .92, -.08 * math.pi); st = tuple(math.sin(a + z) for z in q); up = tuple(max(0, math.cos(a + z)) for z in q)
            out.append(P0(pose='walk', t=i / 8, f=i, st=st, up=up, bob=-1.4 * abs(math.cos(a)) * self.bounce + .6, tilt=1.4 * math.sin(2 * a), ha=2.4 * math.sin(2 * a + 1), hy=.8 * math.sin(2 * a), tail=8 * math.sin(a), sway=1.4 * math.sin(2 * a), wing=.25 * math.sin(a)))
        return out

    def strike(self, way):
        """прыжок с укусом: присел, бросился, на кадре HIT сомкнул зубы, мотнул головой и вернулся"""
        q = dict(side=(0, 0, 0), up=(-24, -20, -7), down=(15, 22, 3))[way]; T, H, Y = q; r = self.reach
        a = P0(dx=-3, lo=2.4, tilt=T * .15 - 2, ha=6 + H * .2, jaw=.1, tail=-6, st=(.3, .3, -.2, -.2)); b = P0(dx=-6, lo=4.2, tilt=T * .25 - 3, ha=2 + H * .4, hx=-2, jaw=.35, tail=-12, st=(.6, .6, -.4, -.4), charge=1)
        c = P0(dx=4 * r, dy=Y * .8 - 3 * self.hop, tilt=T - 5, ha=H * .6 - 9, hx=2, jaw=1, tail=14, st=(-.9, -.9, .9, .9), up=(.2, .2, 1.3, 1.3)); e = P0(dx=9 * r, dy=Y - 1 * self.hop, tilt=T, ha=H, hx=4, jaw=.18, tail=18, st=(-1.1, -1.1, .8, .8), up=(.1, .1, .8, .8), bite=1, mouth=1)
        f = P0(dx=8 * r, dy=Y * .8, tilt=T * .8, ha=H + 13, hx=3, jaw=.1, tail=10, st=(-.8, -.8, .7, .7), up=(0, 0, .3, .3)); ks = [mixp(P0(), a, .7), a, b, c, e, f, mixp(f, P0(), .6), P0()]
        th = dict(side=90, up=30, down=150)[way]
        for i, k in enumerate(ks): k.update(pose='attack', f=i, t=i / 7, th=th, bite=int(i == 4))
        self.keys(ks, way); return ks

    def keys(self, ks, way): pass                              # поправить удар

    def hurts(self):
        return [P0(pose='hurt', f=i, t=i / 4, dx=-5 * k, tilt=-5 * k, ha=-10 * k, lo=1.5 * k, jaw=.5 * k, tail=-14 * k, st=(.4 * k, .2 * k, .5 * k, .3 * k), hurt=i < 3, flash=i == 0) for i, k in enumerate((.6, 1, .6, .2))]


    def dead(self): return [P0(pose='death', f=i, t=i / 7, hurt=True, fall=k, jaw=.5 * min(1, k * 2), tail=-20 * k) for i, k in enumerate((0, .1, .25, .5, .8, 1.04, .98, 1))]

    def act(self, way='side'):
        if self.sk == 'blow':                                  # умение-удар
            ks = self.strike(way); out = []
            for i, j in enumerate((0, 1, 2, 2, 3, 4, 5, 5, 6, 7)): k = dict(ks[j]); k.update(pose='skill', f=i, t=i / 9, k=1 if 1 <= i <= 6 else .4, charge=min(1, i / 3) if i < 5 else 0, sway=math.sin(i * .9)); out.append(k)
            return out
        if self.sk == 'shot':                                  # дыхание: вдох, на кадре 5 пасть раскрыта и пламя уже летит
            T, H = dict(side=(0, 0), up=(-14, -34), down=(8, 30), upl=(-14, -34), downl=(8, 30))[way]; a = P0(dx=-3, lo=1, tilt=T * .3 - 4, ha=H * .3 - 22, hx=-3, hy=-1, jaw=.15, charge=1, wing=.5); e = P0(dx=4, lo=1.5, tilt=T, ha=H, hx=4, jaw=1, wing=-.4, st=(-.4, -.4, .4, .4)); r = P0()
            ks = [mixp(r, a, .5), mixp(r, a, .85), a, a, mixp(a, e, .6), e, e, e, mixp(e, r, .5), r]; out = []
            for i, k in enumerate(ks): k = dict(k); k.update(pose='skill', f=i, t=i / 9, th=dict(side=90, up=30, down=150)[way], k=1 if 2 <= i <= 7 else .4, charge=min(1, i / 3) if i < 5 else 0, shot=0, jaw=k['jaw'] + (.08 * (i % 2) if i in (5, 6, 7) else 0)); out.append(k)
            return out
        pk = P0(tilt=-9, ha=self.roar, hy=-1.5, hx=-1, jaw=1, tail=10, lo=1, st=(.3, .3, 0, 0), wing=.8); out = []           # рёв или вой
        for i, q in enumerate((.25, .6, .9, 1, 1, 1, 1, .7, .35, 0)): k = mixp(P0(), pk, q); k.update(pose='skill', f=i, t=i / 9, k=q, sway=math.sin(i * .9), jaw=(k['jaw'] if i < 7 else .3 * q) * (1 if i > 1 else .2), hx=k['hx'] + .5 * math.sin(i * 2.2) * q); out.append(k)
        return out

    # --- кадр
    def picture(self, p, arrows=True, view=0):
        p = NS(**{**REST, **p}); p.u = self; a = Art(); a.nofolk = p.cast; a.layers.clear(); a.order.clear(); F = p.fall; sz = self.size
        for n in ('fxback', 'hfire', 'wback', 'back', 'legs', 'body', 'wmid', 'head', 'off', 'smear', 'fx', 'fxfront'): a.use(n)
        drop = F * (60 - self.legbase + 7); cx, cy = 28, 46; X, Y = lambda *q: None, None
        with a.at(-view, 0), a.at(30 + p.dx, 60 + p.dy, 0, sz * p.sq, sz), a.at(-30, -60):
            bx, by = cx, cy + p.bob + p.lo + drop; tl = p.tilt * (1 - F) + self.nod * F; u, v = math.cos(math.radians(tl)), math.sin(math.radians(tl))
            def tp(x, y): x -= cx; y -= cy; return bx + x * u - y * v, by + x * v + y * u
            p.tp = tp
            def lg(i):
                hind = i < 2; s = p.st[i]; fx = self.feet[i] + s * self.wide; fy = 60 - p.up[i] * 5 - (.8 if i in (0, 2) else 0) - (0 if p.dy > -2 else 0)
                if p.pose in ('attack', 'skill') and tl < -8 and not hind: fx += -tl * .28; fy += tl * .42          # встал на дыбы
                t = tp(*self.top[i])
                if F: fx = lerp(fx, t[0] + (12 if not hind else 9) + (i % 2) * 2, F); fy = lerp(fy, 60 - (1 - i % 2) * 2.4, F)
                self.leg(a, p, i, t, (fx, fy), hind)
            a.use('back'); body = lambda: a.at(bx, by, tl)
            with body(), a.at(-cx, -cy): self.behind(a, p)
            with body(), a.at(-cx, -cy), a.at(*self.tail0, p.tail): self.tails(a, p)
            a.use('back'); lg(0); lg(2); a.use('body')
            with body(), a.at(-cx, -cy): self.trunk(a, p)
            a.use('legs' if False else 'body'); lg(1); lg(3)
            with body(), a.at(-cx, -cy): self.over(a, p)
            hx, hy = self.piv[0] + p.hx, self.piv[1] + p.hy + F * 4
            with body(), a.at(-cx, -cy), a.at(hx, hy, p.ha * (1 - F) + 14 * F):
                a.use('head'); self.head(a, p); p.muz = a.tr(*self.tipxy)
            if p.bite: self.spark(a, p)
        q = p.muz; a.hit = q
        a.use('fx')
        if p.pose == 'skill' and (p.f < 9 or self.far):
            with a.at(-view, 0):
                loc = (q[0] - OX + view, q[1] - OY); p.hand = loc; p.aim = (loc, p.th); self.fx(a, p)
        a.use('fxback')
        if F < .1 and not view: self.aura(a, p)
        return a

    def spark(self, a, p):
        """на враге смыкаются клыки"""
        a.use('fx'); x, y = d(p.th); mx, my = self.tipxy
        old = a.mat; a.mat = (1, 0, 0, 1, *p.muz); s = self.size
        for k in (-1, 1): a.S('white', x * 3 * s, k * -9 * s + y * 3, 6 * s + x * 3, k * -6 * s + y * 3, 9 * s, k * -1 * s, 4 * s + x * 3, k * -3.4 * s + y * 3, vol=0, ink=False)
        for q in range(0, 360, 60): u, v = d(q + 20); a.l('glow', 4 if q % 120 else 2, 1.3, u * 6 + 4, v * 6, u * 11 + 4, v * 11)
        a.mat = old

    def leg(self, a, p, i, t, f, hind):
        """лапа: бедро толще, у задней скакательный сустав смотрит назад. Дальняя пара темнее"""
        far = i in (0, 2); m = self.mat; w0, w1 = self.lw; w0 += 2 if hind else 0; L = -1 if far else 0; mx, my = (t[0] + f[0]) / 2, (t[1] + f[1]) / 2; e = (mx - self.bend, my + .5) if hind else (mx + self.bend * .35, my)
        z = NS(M=M[m]); limb(a, self.dark if far else m, t, e, (f[0], f[1] - 2.4), w0, w1); self.foot(a, p, i, f, far)
        if not far: a.E(m, t[0], t[1] - 1, w0 * .5, w0 * .56, vol=0, ink=False)

    def foot(self, a, p, i, f, far):
        m = self.sock or (self.dark if far else self.mat)
        with a.at(f[0], f[1]): a.S(m, -3.4, -4.4, 1, -4.8, 4.6, -2.6, 5.6, .4, -3.6, .4, vol=1); far or (a.tone(K, 0, 3, -1), a.tone(K, 0, 1, -1))
    dark = 'dwolf'
    def tails(self, a, p): pass
    def behind(self, a, p): pass
    def trunk(self, a, p): pass
    def over(self, a, p): pass
    def head(self, a, p): pass


def eye(a, p, x, y, mat='amber', s=1, look=1):
    """глаз зверя: блестит, моргает, при ударе зажмурен"""
    if p.fall > .6: a.l(K, 0, 1.2, x - 1.6, y - 1.6, x + 1.6, y + 1.6); a.l(K, 0, 1.2, x - 1.6, y + 1.6, x + 1.6, y - 1.6); return
    if p.blink or p.hurt: a.l(K, 0, 1.3, x - 2 * s, y + .6, x + 2 * s, y); return
    a.S(K, x - 2.8 * s, y - 1.6 * s, x + .4 * s, y - 2.2 * s, x + 2.8 * s, y, x + 1.4 * s, y + 2 * s, x - 1.8 * s, y + 1.6 * s, vol=0, ink=False); a.E(mat, x + .2, y, 1.7 * s, 1.5 * s, vol=0, ink=False, lift=1); a.tone(K, 0, x + .6 * look - .3, y - .5); a.tone('white', 4, x - 1, y - 1.4)


def teeth(a, xs, y, h, mat='white', w=1.1): [a.P(mat, x - w, y, x + w, y, x + (w * .2), y + h, vol=0, ink=False) for x in xs]


def jag(a, mat, pts, h=3, n=3, **k):
    """край из клочков шерсти: ломаная pts с зубцами наружу (влево по ходу)"""
    out = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0) or 1; nx, ny = (y1 - y0) / L, -(x1 - x0) / L
        for i in range(n): t = i / n; out += [x0 + (x1 - x0) * t, y0 + (y1 - y0) * t, x0 + (x1 - x0) * (t + .75 / n) + nx * h, y0 + (y1 - y0) * (t + .75 / n) + ny * h]
    return out + list(pts[-1])


# ================================================================== волки
class Wolf(Beast):
    size = .95; eyes = 'amber'; mane = 1; earcut = False; snoutm = None
    look = ''
    def tails(self, a, p):
        s = p.sway; a.S(self.mat, 3, -3, -2, -5, -8, -3, -11.6, 4, -9 + s, 12, -6.6 + s, 14.6, -4, 9, 0, 5, 3, 3, vol=3); a.S(self.pale, -10.4, 8, -9 + s, 12, -6.6 + s, 14.6, -4.6, 10, -7, 7, vol=1, ink=False)
    def trunk(self, a, p):
        m = self.mat; h = 2.2 + self.mane
        a.P(m, *jag(a, m, [(8, 39), (14, 34), (26, 33.4), (38, 29)], h, 3), 45, 33, 47, 41, 43, 48, 34, 49.4, 24, 47, 16, 49, 9, 46, vol=4)
        a.S(self.pale, 26, 46, 34, 45, 42, 42, 45, 44, 40, 48.6, 33, 49, 25, 47.4, vol=1, ink=False); a.l(m, 1, 1.2, 17, 40, 21, 44); a.l(m, 3, 1.4, 16, 36, 27, 35)
    def ruff(self, a, p):
        m = self.mat; q = self.mane; a.P(m, *jag(a, m, [(9, 6), (1, 7), (-6, 2), (-8, -7), (-4, -15)], 2.4 + q, 2), 8, -14, 16, -4, vol=3); a.P(self.pale, 4, 7 + q, 7, 2, 12, -2, 15, 0, 13, 5, 10.6, 9 + q, 8.6, 6, 6.6, 10 + q, vol=1, ink=False)
    def head(self, a, p):
        m = self.mat; self.ruff(a, p); j = p.jaw
        a.P(m, 9, -15, 12.4, -25, 16, -14, vol=1)                                         # дальнее ухо
        with a.at(12, -3.6, 34 * j):
            a.S(self.pale, -1, -1.4, 6, -1, 13, -1.6, 13.6, 1, 7, 3, -1, 2.4, vol=1); j > .25 and (a.S('ruby', 2, -1.6, 12, -1.8, 11, .2, 3, .4, vol=0, ink=False), teeth(a, (12, 9), -1, -2.6))
        if j > .25: a.P('wine', 12, -5, 25, -4.6, 22, -2 + 5 * j, 13, -1 + 3 * j, vol=0, ink=False); a.S('ruby', 14, -3 + 4 * j, 19, -4 + 7 * j, 22, -3 + 8 * j, 18, -1 + 7 * j, vol=0, ink=False)
        a.S(m, -1, -8, 3, -16, 10, -18, 17, -14.6, 20, -10, 25, -9, 27.6, -6.6, 26, -4, 19, -3.4, 13, -2, 5, -1, vol=3)
        a.S(self.snoutm or self.pale, 14, -6, 19, -8.4, 25, -7.6, 27, -5.6, 25, -4, 18, -3.4, 13, -2, 8, -3, vol=1, ink=False); a.l(K, 0, 1, 14, -3.4, 25, -4)
        a.E(K, 26.6, -8, 2.2, 1.8, vol=0, ink=False); a.tone('white', 4, 26, -9); j > .2 and teeth(a, (24, 20.6, 17.6), -4.2, 3.2)
        if self.earcut: a.P(m, 0, -13, 1.6, -21, 3.6, -20, 3.4, -25, 9, -16, vol=2)
        else: a.P(m, 0, -13, 2.6, -26, 9.4, -16, vol=2)
        a.P('snout', 2.6, -15, 3.6, -21.6, 7, -16, vol=0, ink=False); eye(a, p, 14.4, -10.4, self.eyes, 1.05); a.l(m, 0, 1.4, 11, -13.8, 17, -11.8); self.gear(a, p)
    def gear(self, a, p): pass


class Volk(Wolf):
    id, name, tier = 'volk', 'Волк', 1; size = .9; mat = 'wolf'; dark = 'dwolf'; pale = 'swolf'; mane = .2
    look = 'Молодой серый волк. Лапы ещё великоваты, зато быстрый и голодный.'


class Materyy(Wolf):
    id, name, tier = 'materyy_volk', 'Матёрый волк', 2; size = 0.93; scale = 1.04; mat = 'dwolf'; dark = 'kwolf'; pale = 'wolf'; mane = 1.6; earcut = True
    look = 'Широкая грудь, тёмная спина, рваное ухо и шрам через морду. Пережил не одну облаву.'
    def gear(self, a, p): a.l('snout', 3, 1.3, 17, -14, 20.6, -6.4); a.l('snout', 3, 1.2, 19.4, -13, 22, -8)


class Staryy(Wolf):
    id, name, tier = 'staryy_volk', 'Старый волк', 3; size = 0.94; scale = 1.08; mat = 'swolf'; dark = 'wolf'; pale = 'white'; mane = 3; earcut = True; lw = (9, 6)
    look = 'Седой великан стаи. Грива до земли, один глаз побелел, в боку обломки старых стрел. Его боятся даже медведи.'
    def over(self, a, p):
        a.P(self.mat, *jag(a, self.mat, [(47, 40), (42, 50), (33, 50), (28, 44)], 3.4, 2), 33, 34, 44, 33, vol=2)
        for x, y, q in ((17, 33, -28), (23, 32, -8)):
            with a.at(x, y, q): a.L('wood', 1.8, 0, 2, 0, -8, vol=0); a.P('red', -2.2, -12, 0, -13.4, 2.2, -12, 1.6, -7, -1.6, -7, vol=0)
    def gear(self, a, p):
        a.P('white', 9, -2, 13, 6 + p.sway * .6, 14.4, 0, 17.4, 5 + p.sway * .6, 18, -1.6, vol=1); a.l('snout', 3, 1.4, 12.4, -16, 16.6, -5); p.blink or p.hurt or p.fall > .6 or a.E('white', 14.4, -10.4, 1.8, 1.5, vol=0, ink=False)


def collar(a, mat, trim, spikes=0, w=4.4, drop=None):
    """ошейник: идёт наискось по шее"""
    a.L(mat, w, -5.4, -4, -2, 2.6, 4, 5, 10, 3.6, vol=2)
    for i, (x, y, u, v) in enumerate(((-5, -3, -1, .1), (-2.4, 2, -.8, .7), (2.6, 5, -.1, 1), (8, 4.6, .4, 1))):
        if spikes: a.P(trim, x + v * 1.7, y - u * 1.7, x - v * 1.7, y + u * 1.7, x + u * spikes, y + v * spikes, vol=1)
        else: a.E(trim, x, y, 1, 1, vol=0, ink=False)
    drop and drop(3, 9)


class Lovchiy(Wolf):
    id, name, tier, skill = 'lovchiy_volk', 'Ловчий волк', 2, 'Хватка'; size = 0.93; scale = 1.04; mat = 'rwolf'; dark = 'boar'; pale = 'gwolf'; mane = .8; sk = 'blow'; far = (1,); land = 5; smear = 'white'
    look = 'Рыжий гончий волк в кожаном ошейнике и шлейке. Вцепился в ногу и повис: далеко с ним не уйдёшь.'
    def over(self, a, p): a.L('leath', 3.4, 30, 32, 32, 40, 38, 48, vol=1); a.L('leath', 3, 17, 34, 31, 37, vol=1); ring(a, 31, 37, 2.4, 2.4, 'steel', 3, 1.4)
    def gear(self, a, p): collar(a, 'leath', 'dgold', drop=lambda x, y: ring(a, x, y, 2, 2.4, 'dgold', 3, 1.3))
    def keys(self, ks, way): ks[5].update(lo=3, ha=ks[5]['ha'] + 6)
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 1 and g >= 0: jaws(a, X, 54, min(1, (g + 1) / 2), 'white', 1); drops(a, X, 52, g, 5)


def jaws(a, x, y, k, mat='white', s=1, deep='ruby'):
    """клыки смыкаются на ноге цели: k — насколько закрыты"""
    for z in (-1, 1):
        q = (1 - k) * 12
        with a.at(x, y + z * (q + 3) * s, 0, s, s * -z):
            a.S(deep, -17, -1, -12, 5, 0, 7.4, 12, 5, 17, -1, 11, 1.4, 0, 3, -11, 1.4, vol=1)
            for u, h in ((-13, 6), (-7.6, 8), (-2.4, 5), (2.4, 5), (7.6, 8), (13, 6)): a.P(mat, u - 2.2, 3 - abs(u) * .14, u + 2.2, 3 - abs(u) * .14, u, 3 - h, vol=1)


def drops(a, x, y, g, n=6, mat='ruby'):
    for i in range(n):
        t = min(1, (g + .6) / 4); u = (i - (n - 1) / 2) / n * 2; v = y - 16 * t + 26 * t * t + (i % 2) * 2; t < 1 and a.E(mat, x + u * 26 * t, v, 1.9 - t, 2.2 - t, vol=0, ink=False, lift=1)


class Volkodav(Wolf):
    id, name, tier, skill = 'volkodav', 'Волкодав', 3, 'Мёртвая хватка'; size = 0.94; scale = 1.08; mat = 'kwolf'; dark = 'black'; pale = 'dwolf'; mane = 1.8; lw = (9.4, 6.4); sk = 'blow'; far = (1,); land = 5; eyes = 'flame'
    look = 'Чёрный зверь в стальном ошейнике с шипами. Челюсти окованы железом: что схватил, то не отпустит.'
    def over(self, a, p):
        a.S('iron_', 27, 34, 31, 30, 40, 31, 44, 37, 40, 45, 31, 44, vol=3); [a.E('steel', x, y, 1.1, 1.1, vol=0, ink=False, lift=1) for x, y in ((30, 35), (39, 34), (40, 41), (32, 42))]; a.L('leath', 3, 13, 36, 28, 38, vol=1); a.P('steel', 33, 31, 38, 31, 36, 23, vol=2); a.P('steel', 15, 35, 19, 34, 16, 27, vol=2); a.P('steel', 23, 34, 27, 33, 25, 26, vol=2)
    def gear(self, a, p):
        collar(a, 'iron_', 'steel', 6.4, 5); a.P('iron_', 17, -8.6, 24, -8, 24.6, -3.6, 17, -3, vol=2); a.P('steel', 19, -3.4, 22, -3.6, 21, 2, vol=1); a.P('steel', 23, -3.8, 25.4, -4, 25, 1, vol=1); a.l('steel', 3, 1.2, 17.6, -6, 24, -6)
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 1 and g >= 0:
            jaws(a, X, 52, min(1, (g + 1) / 2), 'steel', 1.25, 'iron_')
            if g == 1: burst(a, X, 52, 27, 'glow', 10, 9, 2)
            if g >= 1: [chain(a, X, 58, X + k * 21, 65, 'silver') for k in (-1, 1)]; ring(a, X, 62, 24, 7, 'steel', 3, 2)


class Lyutyy(Wolf):
    id, name, tier, skill = 'lyutyy_volk', 'Лютый волк', 3, 'Лечится кровью'; size = 0.94; scale = 1.08; mat = 'bwolf'; dark = 'kwolf'; pale = 'kwolf'; mane = 3.4; eyes = 'ruby'; earcut = True; snoutm = 'ruby'; sk = 'blow'; far = (1,); land = 5
    look = 'Шерсть слиплась от крови и стоит дыбом, глаза горят красным. Чем сильнее ранен враг, тем слаще укус.'
    def gear(self, a, p):
        with a.at(0, 0): a.P(self.mat, *jag(a, self.mat, [(-5, -4), (-4, -14), (3, -17)], 4.4, 2), 2, -9, vol=2)
        [a.S('ruby', x - 1.2, -3, x + 1.2, -3, x + .6, 1 + 2 * ((p.t * 2 + x * .3) % 1), x - .6, 1 + 2 * ((p.t * 2 + x * .3) % 1), vol=0, ink=False, lift=1) for x in (17, 22)]
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 1 and g >= 0: claws3(a, X, 36, g, 'ruby'); drops(a, X, 38, g, 8)
        if p.cast != 2 and g >= 0:                                # кровь возвращается к волку здоровьем
            for i in range(6): t = (g + i * .5) / 4.4; 0 < t < 1 and heartlet(a, p.hand[0] - 8 - 30 * t + 5 * math.sin(i * 2 + g), p.hand[1] + 4 - 20 * math.sin(t * 3.1) + i, .7 + .5 * (i % 2))


def heartlet(a, x, y, s=1, mat='ruby'): a.S(mat, x, y + 4 * s, x - 4 * s, y, x - 3 * s, y - 3 * s, x, y - 1.4 * s, x + 3 * s, y - 3 * s, x + 4 * s, y, vol=1); a.tone('white', 4, x - 2 * s, y - 1.6 * s)


def claws3(a, x, y, g, mat='white', s=1):
    """три рваные борозды"""
    if g > 3: return
    L = (18, 30, 28, 18)[g] * s; w = (3.4, 4.4, 3, 1.4)[g]
    for k in (-1, 0, 1): cx = x + k * 9 * s; a.P(mat, cx + L * .45, y - L * .8, cx + w * .5, y + w * .3, cx - L * .45, y + L * .8, cx - w * .5, y - w * .3, vol=0, lift=1); a.l('white', 4, 1, cx + L * .3, y - L * .55, cx - L * .2, y + L * .36)


class Vozhak(Wolf):
    id, name, tier, skill = 'vozhak', 'Вожак', 2, 'Стая'; size = .99; mat = 'gwolf'; dark = 'rwolf'; pale = 'fur'; mane = 3; roar = -38
    look = 'Золотистая грива, хвост трубой, на шее красный платок с пером. Идёт первым, остальные равняются на него.'
    def tails(self, a, p): s = p.sway; a.S(self.mat, 3, 1, -3, -1, -8, -7, -7 + s, -15, -3.4 + s, -20, 1.6 + s, -15, 1, -8, 4, -4, vol=3); a.S(self.pale, -5.6 + s, -15, -3.4 + s, -20, .6 + s, -16, -2, -13, vol=1, ink=False)
    def gear(self, a, p):
        a.S('red', -6, -3, -2, 3, 5, 6, 12, 2, 13, 6, 6, 11, -2, 8, -8, 1, vol=2); a.P('red', 2, 8, 9, 8, 6 + p.sway, 17, vol=2); a.l('gold', 3, 1.2, -5, 1, 3, 7, 11, 5)
        with a.at(1, -14, -34 + p.sway * 3): a.S('red', 0, 0, -2, -6, -.6, -13, 2, -7, vol=1); a.l('white', 4, 1, .2, -1, 0, -9)
    def fx(self, a, p): packcall(a, p, 'gold', self)


def packcall(a, p, mat, u, big=0):
    """вой: круги расходятся от морды по земле, над стаей поднимаются следы лап"""
    q = p.k; h = p.hand
    if p.cast == 2: return
    if 3 <= p.f <= 7:
        for i in range(2 + big): r = 6 + ((p.f + i * 2) % 5) * 4; ring(a, h[0] + 3, h[1] - 3, r, r, mat, 3 + (i == 0), 1.6, (0, 96))
    ring(a, 30, 60, 14 + p.f * 3.4, 4 + p.f * 1.1, mat, 3, 1.8)
    for i in range(4 + 2 * big):
        t = (p.f / 9 + i / (4 + 2 * big)) % 1; x = 30 + (i - (3 + 2 * big) / 2) * 13; pawprint(a, x, 62 - 40 * t, mat, .9 * (1 - .5 * t))


def pawprint(a, x, y, mat, s=1):
    a.E(mat, x, y, 3 * s, 2.4 * s, vol=0, ink=True, lift=1); [a.E(mat, x + u * s, y + v * s, 1.3 * s, 1.5 * s, vol=0, ink=False, lift=1) for u, v in ((-3.6, -2.6), (-1.3, -4.4), (1.3, -4.4), (3.6, -2.6))]


class Belyy(Wolf):
    id, name, tier, skill = 'belyy_vozhak', 'Белый вожак', 3, 'Вой'; size = 1; mat = 'nwolf'; dark = 'swolf'; pale = 'white'; mane = 4; eyes = 'aqua'; roar = -46; lw = (9, 6)
    look = 'Белый как снег, грива стелется по ветру, глаза светятся льдом. На груди серебряный знак стаи. Его вой слышно за перевалом.'
    tails = Vozhak.tails
    def over(self, a, p): a.P(self.mat, *jag(a, self.mat, [(46, 38), (43, 50), (33, 51), (27, 42)], 4, 2), 32, 32, 43, 31, vol=2); [a.l('ice', 2, 1.4, x, 36, x - 3, 40) for x in (13, 18, 24)]
    def gear(self, a, p):
        a.L('navy', 3.6, -6, -3, -2, 4, 5, 7, 11, 4.6, vol=1); a.S('silver', 1, 6, 9, 6, 8, 13, 5, 16, 2, 13, vol=2); a.gem('aqua', 5, 10.6, 2); a.l('ice', 3, 1.4, 7, -17, 12, -15); a.S('ice', 6, -15, 9.6, -17.6, 12, -14.4, 9, -13, vol=0, ink=False, lift=1)
    def fx(self, a, p): packcall(a, p, 'ice', self, 1)


# ================================================================== кабаны
class Boar(Beast):
    size = .95; mat = 'boar'; dark = 'dboar'; pale = 'snout'; piv = (38, 38); tipxy = (22, -4); lw = (9, 5); feet = (13, 20, 33, 40); tail0 = (9, 38); eyes = 'ruby'; tusk = 6; ridge = 3; bristle = 'dboar'; bounce = .7; hop = .4
    def keys(self, ks, way):                                   # бьёт клыками снизу вверх
        h = dict(side=0, up=-18, down=20)[way]; ks[1].update(ha=16 + h * .3); ks[2].update(ha=26 + h * .3, jaw=0); ks[3].update(ha=16 + h, jaw=.1); ks[4].update(ha=h - 16, jaw=.2); ks[5].update(ha=h - 24)
    def foot(self, a, p, i, f, far):
        with a.at(*f): a.P('coal', -2.6, -4, 2.6, -4, 3.8, .4, -2.8, .4, vol=1); a.l(K, 0, 1, 1, -2, 1.4, 0)
    def tails(self, a, p): s = p.sway * .6; a.L(self.mat, 1.8, 2, 1, -2, -2, -5, -1 + s, -5, 3 + s, -3, 2, vol=0); a.S(self.bristle, -5, 1 + s, -3, 2 + s, -4, 7 + s, -6, 6 + s, vol=0)
    def trunk(self, a, p):
        m = self.mat; a.P(self.bristle, *jag(a, m, [(8, 40), (15, 33), (25, 27), (36, 24), (43, 28)], self.ridge + 1.6, 3), 40, 36, 14, 40, vol=2)
        a.S(m, 8, 43, 11, 36, 20, 31, 32, 27.6, 42, 31, 46, 41, 41, 49, 28, 50.6, 14, 49.6, vol=4); a.S(m, 14, 47, 28, 48, 40, 46, 38, 50, 27, 51, 15, 50, vol=1, ink=False, lift=-1); a.l(m, 3, 1.4, 16, 36, 24, 33); [a.l(m, 1, 1, x, 40, x - 2, 43) for x in (17, 23, 29)]
    def head(self, a, p):
        m = self.mat; j = p.jaw; a.P(m, 5, -13, 9, -20, 12, -11, vol=1)
        with a.at(8, 0, 20 * j): a.S(self.pale, 0, -1, 12, -2, 14, 1, 10, 4, 1, 4, vol=1)
        a.S(m, -6, -6, -2, -14, 6, -15.6, 13, -11, 21, -7, 22, 0, 17, 2.6, 8, 3.6, -1, 6, -6, 2, vol=3); a.S(self.pale, 14, -8, 20, -8.4, 22, -4, 21, 1, 16, 2, vol=1); a.E(self.pale, 21.4, -3.6, 2.6, 5, vol=1); a.tone(K, 0, 21, -6, 21, -5, 22, -2, 22, -1)
        t = self.tusk                                          # бивень один: голова сбоку, второй закрыт мордой. Выходит из-под губы вперёд и загибается вверх
        if t: a.S('white', 11.6, .4, 13.4, 3.4, 17.2, 2.8, 19.4, -1 - t * .25, 18.6, -2.4 - t, 16.6, -t * .5 - .6, 14.8, -.6, vol=1); a.S(m, 8.6, -1.6, 12.4, -2, 14, .8, 13.2, 3.6, 9, 4, vol=1, ink=False); a.l(m, 0, 1.2, 12.6, -2.2, 14.2, .6)
        a.P(m, -3, -10, -4, -21, 5, -13, vol=2); a.P('snout', -2, -12, -2.4, -17, 2.4, -13, vol=0, ink=False); eye(a, p, 9, -8, self.eyes, .9); a.l(m, 0, 1.5, 6, -11.4, 12, -9.4); self.gear(a, p)
    def gear(self, a, p): pass


class Kaban(Boar):
    id, name, tier = 'kaban', 'Кабан', 1; size = .88; ridge = 1.6; tusk = 4.6; look = 'Бурый лесной кабан. Упрям, вечно голоден и всё время что-то ищет носом в земле.'


class Sekach(Boar):
    id, name, tier = 'sekach', 'Секач', 2; size = 1; mat = 'dboar'; dark = 'kwolf'; bristle = 'kwolf'; ridge = 4.4; tusk = 10; lw = (10, 6)
    look = 'Старый одинец: чёрная щетина гребнем, кривые клыки длиннее кинжала, бок в давних шрамах.'
    def over(self, a, p): [a.l('snout', 3, 1.2, x, 35, x + 4, 41) for x in (19, 24, 29)]
    def gear(self, a, p): a.l('snout', 3, 1.3, 12, -13, 16, -6); a.E('dgold', 20.6, 2, 2, 2, vol=0); a.E(K, 20.6, 2, .9, .9, vol=0, ink=False)


def ramdust(a, x, y, f, mat='dfur', n=6):
    for i in range(n): t = (f / 6 + i / n) % 1; r = 5 * (1 - t) + 1; a.E(mat, x - 26 * t - i % 3 * 5, y - 7 * t * (i % 2 + .5), r, r * .8, vol=1, lift=1, ink=False)


def crash(a, x, y, g, mat='glow', s=1):
    """сшибка: звезда удара и камни"""
    if g < 3: burst(a, x, y, (16, 25, 31)[g] * s, mat, 12, g * 9, (3.6, 2.6, 1.4)[g])
    if g < 2: a.E('white', x, y, (8, 4)[g] * s, (7, 4)[g] * s, vol=0, ink=False, lift=2)


class Boevoy(Boar):
    id, name, tier, skill = 'boevoy_kaban', 'Боевой кабан', 2, 'Таран'; size = .98; ridge = 2; tusk = 8; sk = 'blow'; far = (1,); land = 5; mat = 'boar'
    look = 'Кожаный наголовник с железным лбом, попона с заклёпками. Разбегается и несёт всё, что стоит на пути.'
    def over(self, a, p):
        s = p.sway; a.S('red', 13, 34, 22, 29.6, 31, 28, 32 + s, 44, 24 + s, 47, 14 + s, 45, vol=3); a.l('gold', 3, 1.8, 15 + s, 44, 24 + s, 46, 32 + s, 43); a.l('gold', 2, 1.4, 22, 31, 23 + s, 45); a.L('leath', 2.6, 34, 28, 37, 38, 38, 47, vol=1); [a.E('steel', x, y, 1.2, 1.2, vol=0, ink=False, lift=1) for x, y in ((17, 38), (28, 36), (28, 41), (18, 42))]
    def gear(self, a, p): a.S('leath', -2, -12, 5, -16, 13, -12, 18, -8, 14, -4, 11, -6, 5, -11, 0, -8, vol=2); a.S('iron_', 6, -16, 12, -13, 18, -8.6, 15, -5.6, 9, -10, vol=2); a.P('steel', 9, -14, 13, -11.6, 14, -18, vol=1); eye(a, p, 9, -7.4, self.eyes, .9)
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 2 and 2 <= p.f <= 5: ramdust(a, 12, 60, p.f); [a.l('white', 3, 1.6, 0 - i * 4, y, 14 - i * 5, y) for i, y in enumerate((34, 41, 48))] if p.f >= 4 else None
        if p.cast != 1 and g >= 0: crash(a, X, 40, g); g and ramdust(a, X + 16, 60, p.f + 3, n=5); [a.P('white', X + 14 + i * 7 + g * 2, 38, X + 20 + i * 7 + g * 2, 44, X + 14 + i * 7 + g * 2, 50, X + 17 + i * 7 + g * 2, 44, vol=0) for i in range(2)] if g < 4 else None


class Klyk(Boevoy):
    id, name, tier, skill = 'zhelezny_klyk', 'Железный клык', 3, 'Пробивной таран'; size = 1; mat = 'dboar'; dark = 'kwolf'; bristle = 'kwolf'; tusk = 0; ridge = 5; lw = (11, 7); eyes = 'flame'
    def behind(self, a, p):                                    # шипастый ошейник выглядывает из-за головы
        [a.P('steel', x - 2.4, y + 1, x + 2.4, y + 1, x + q, y - 7, vol=1) for x, y, q in ((36, 27, -1), (41, 27, 2))]
    look = 'Старый матёрый вепрь в стальной попоне с шипами. Морда открыта: шрам через глаз, рваное ухо, кольцо в носу. Клыки окованы железом, и щит перед ним всё равно что лист бумаги.'
    def over(self, a, p):
        a.S('iron_', 10, 40, 14, 33, 24, 28, 36, 26, 40, 30, 39, 44, 34, 46, 24, 47, 12, 46, vol=4)
        for x in (19, 27, 35): a.l('iron_', 0, 1.4, x, 29 - (x - 19) * .16, x - 1, 46); a.l('steel', 4, 1, x + 1.4, 31, x + .6, 44)
        [a.P('steel', x - 2.6, y, x + 2.6, y - 1, x + 1, y - 9, vol=2) for x, y in ((17, 32), (25, 28.6), (33, 26.6))]; [a.E('gold', x, y, 1.2, 1.2, vol=0, ink=False, lift=1) for x, y in ((15, 42), (23, 43), (31, 42), (39, 40))]
    def gear(self, a, p):
        # шлема нет: видна вся морда. Грива дыбом от холки до лба, шрам через глаз, рваное ухо
        a.P(self.bristle, -7, -7, -9, -15, -4.6, -13, -5, -20, -.4, -16, 1, -22, 4, -16, 7.6, -19.6, 8.6, -14.6, 3, -11.6, -2, -8, vol=2); a.P(self.mat, -4.4, -9, -6.4, -18, -3, -15.6, -1.4, -19, 3.6, -12, vol=2); a.P('snout', -3, -11, -3.8, -15, .8, -12, vol=0, ink=False)
        eye(a, p, 9, -8, self.eyes, 1.05); a.l(K, 0, 1.8, 5.6, -12, 12.4, -9.6); a.l('snout', 4, 1.4, 12, -13.4, 10.4, -10.6); a.l('snout', 4, 1.4, 8, -5, 6.6, -1.6)
        # клык один (второй закрыт мордой): кривой, белый, конец окован сталью. Пятак впереди открыт
        a.S('white', 9.4, .6, 11.4, 5.4, 16.6, 5.2, 20, .4, 19.4, -5, 17, -4.6, 16, -1, 13.4, -.4, vol=2); a.S('steel', 16.4, -3, 15.8, -7, 17.4, -13.4, 20.2, -7, 20.2, -3, vol=2); a.l('gold', 3, 1.8, 16.4, -3, 20.4, -2.8); a.S(self.mat, 6.4, -1.4, 10.4, -2, 12.6, 1, 11.4, 5, 7, 5, vol=1, ink=False)
        a.E('gold', 21.8, 2.6, 1.9, 1.9, vol=0); a.E(K, 21.8, 2.4, .8, .8, vol=0, ink=False)
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5; Boevoy.fx(self, a, p)
        if p.cast != 1 and g >= 0:                               # щит раскалывается
            for k in (-1, 1): t = g * 3.4; a.P('blue', X + k * (1 + t), 22 + t, X + k * (13 + t), 24 + t, X + k * (12 + t), 40 + t * 1.3, X + k * (2 + t), 52 + t * 1.5, X + k * (4 + t), 42 + t, X + k * (t - 1), 35 + t, vol=2) if g < 4 else None


# ================================================================== медведи
class Bear(Beast):
    size = .98; scale = 1.15; mat = 'bear'; dark = 'dbear'; pale = 'hbear'; piv = (40, 33); tipxy = (20, -2); lw = (12, 9); feet = (11, 21, 34, 43); top = ((14, 44), (18, 44), (36, 43), (40, 43)); tail0 = (6, 38); legbase = 55; wide = 6; eyes = 'amber'; bounce = .6; ears = 1; hump = 0; hop = .6; roar = -26; nails = 'white'
    def keys(self, ks, way):                                   # удар лапой: привстал и махнул
        T = dict(side=-8, up=-20, down=4)[way]; ks[1].update(tilt=-3); ks[2].update(tilt=T - 8, ha=6, up=(0, 0, .6, 3.4), st=(.2, .2, .2, -1), jaw=.6, dx=-4, lo=1); ks[3].update(tilt=T - 4, up=(0, 0, .8, 3.8), st=(-.4, -.4, .6, 1.2), jaw=1, dy=0)
        y = dict(side=2.2, up=4.6, down=-.2)[way]; ks[4].update(tilt=T, up=(0, 0, .4, y), st=(-.6, -.6, .5, 3), jaw=.9, dx=8, dy=0, claw=1); ks[5].update(tilt=T * .6, up=(0, 0, 0, max(0, y - 2)), st=(-.5, -.5, .4, 2.2), claw=0)
    def spark(self, a, p):
        x, y = d(p.th); f = p.paw; a.use('fx'); p.muz = q = (f[0] + 4, f[1] - 4); old = a.mat; a.mat = (1, 0, 0, 1, *q)
        for k in (-1, 0, 1): a.P('white', 5 + k * 6 + 5, -14 + k * 2, 5 + k * 6 + 2, 0, 5 + k * 6 - 6, 12 + k * 2, 5 + k * 6 - 2, 0, vol=0, ink=False)
        burst(a, 5, 0, 14, 'glow', 6, 20, 1.4); a.mat = old
    def leg(self, a, p, i, t, f, hind):
        if i == 3: p.paw = a.tr(*f)
        Beast.leg(self, a, p, i, t, f, hind)
    def foot(self, a, p, i, f, far):
        m = self.dark if far else self.mat
        with a.at(*f): a.S(m, -5.4, -5.6, 1, -6.4, 6, -4, 7.4, -.6, 5, .6, -5, .6, vol=2); far or [a.P(self.nails, x - 1, -2, x + 1, -2, x + 1.8, 1.4, vol=0) for x in (2, 4.6, 7)]
    def tails(self, a, p): a.E(self.mat, -1, 0, 3, 3, vol=1)
    def trunk(self, a, p):
        m = self.mat; h = self.hump; a.S(m, 5, 43, 7, 33, 16, 27.6, 27, 25 - h * .4, 36, 21 - h, 45, 26, 49, 37, 45, 49, 30, 51.6, 12, 51, vol=5); a.P(m, *jag(a, m, [(12, 29), (24, 25), (36, 21 - h * .8)], 2 + h * .3, 3), 36, 30, 14, 34, vol=1, ink=False)
        a.S(m, 16, 48, 30, 48.6, 42, 45, 43, 50, 30, 52, 16, 51, vol=1, ink=False, lift=-1); [a.l(m, 1, 1.2, x, 38, x - 2, 43) for x in (22, 28)]; a.l(m, 3, 1.6, 14, 31, 24, 28)
    def head(self, a, p):
        m = self.mat; j = p.jaw; e = self.ears
        a.P(m, *jag(a, m, [(6, 13), (-5, 9), (-9, -1), (-7, -11)], 2.4, 2), 4, -14, 12, 4, vol=3)
        a.E(m, 12.6, -15.6, 3.8 * e, 3.8 * e, vol=1)
        with a.at(8, 1, 30 * j): a.S(self.pale, 0, -1, 7, -1.6, 11, -.6, 10.6, 2.6, 4, 4, -1, 3, vol=1); j > .25 and (a.S('ruby', 2, -1.4, 9, -1.8, 8, .4, 3, .6, vol=0, ink=False), teeth(a, (9,), -.6, -3))
        if j > .25: a.P('wine', 8, -1, 19, -1, 16, 1 + 5 * j, 9, 2 + 3 * j, vol=0, ink=False)
        a.S(m, -6, -4, -4, -13, 3, -17, 11, -16, 16, -10, 16, -4, 12, 2, 4, 5, -3, 4, vol=3); a.S(self.pale, 9, -5, 13, -7.6, 18, -7, 20, -4, 19, -.6, 14, .6, 9, 0, vol=1); a.E(K, 19, -5.6, 2.4, 2, vol=0, ink=False); a.tone('white', 4, 18, -7); j > .25 and teeth(a, (17.6, 13), -.6, 3.6)
        a.E(m, -2, -14.6, 4.4 * e, 4.4 * e, vol=2); a.E(self.pale, -1.6, -14.2, 2 * e, 2 * e, vol=0, ink=False); eye(a, p, 9.4, -8.6, self.eyes, .95); a.l(m, 0, 1.6, 6.4, -12, 12, -10.6); self.gear(a, p)
    def gear(self, a, p): pass


class Medved(Bear):
    id, name, tier = 'medved', 'Медведь', 2; size = .92; look = 'Лесной хозяин. Спокоен, пока его не трогают, а лапа у него тяжелее иного молота.'


class Buryy(Bear):
    id, name, tier = 'buryy_velikan', 'Бурый великан', 3; size = 1; scale = 1.28; mat = 'dbear'; dark = 'kwolf'; pale = 'bear'; hump = 5; lw = (14, 10); eyes = 'amber'
    look = 'Старый медведь ростом с избу. На горбу мох и молодая ёлка, морда в шрамах. Он даже не заметил, что его ловили.'
    def over(self, a, p):
        a.S('green', 14, 29, 20, 24, 30, 21, 37, 17, 38, 21, 31, 26, 24, 27, 17, 32, vol=2)
        with a.at(24, 24, -12 + p.sway): a.L('wood', 1.8, 0, 0, 0, -5, vol=0); [a.P('emer', -5 + i, -3 - i * 4, 5 - i, -3 - i * 4, 0, -10 - i * 4, vol=1) for i in range(3)]
        [a.E('linen', x, y, 1.7, 1.2, vol=0) for x, y in ((31, 21), (18, 28))]; [a.l('snout', 3, 1.3, x, 32, x + 3, 39) for x in (33, 37)]
    def gear(self, a, p): a.l('snout', 3, 1.4, 5, -15, 8, -3); a.l('snout', 3, 1.3, 12, -13, 15, -6)


def bigroar(a, p, u, mat, s=1):
    """рёв: ударная волна по земле и дуги звука от пасти"""
    h = p.hand
    if p.cast != 2:
        if 3 <= p.f <= 7:
            for i in range(3): r = 7 + ((p.f + i * 2) % 6) * 4.6 * s; ring(a, h[0], h[1], r, r, mat, 4 if i == 0 else 3, 2.2, (24, 132))
        ring(a, 30, 60, 16 + p.f * 5 * s, 5 + p.f * 1.6, mat, 3, 2.4)
    if p.cast != 1 and p.f >= 4:                               # у врага дрожат колени
        X = bows.tx(u); q = p.f % 2 * 2 - 1; [a.l(mat, 3 + (k > 0), 1.8, X + k * 17 + q, 20, X + k * 20 - q, 27, X + k * 17 + q, 34, X + k * 20 - q, 41) for k in (-1, 1)]; ring(a, X, 61, 14 + p.f, 4 + p.f * .3, mat, 3, 1.6)


class BoevoyM(Bear):
    id, name, tier, skill = 'boevoy_medved', 'Боевой медведь', 3, 'Рёв'; size = .97; far = (1,); land = 4; nails = 'steel'; dummy = True
    look = 'Кожаная броня с железными пластинами, стальные когти, на загривке знамя дрессировщика. Ревёт так, что у врагов дрожат руки.'
    def behind(self, a, p):
        a.L('wood', 2, 18, 30, 12, 2, vol=1); s = p.sway * 1.6; a.S('red', 12, 3, 5, 4 + s * .4, -2, 2 + s, -1, 14 + s, 6, 14 + s * .4, 14, 15, vol=2); a.l('gold', 3, 1.6, 9, 6, 3, 9 + s * .5, 9, 12)
    def over(self, a, p):
        a.S('leath', 9, 36, 14, 29, 26, 25, 39, 22, 45, 28, 44, 40, 33, 43, 20, 44, 10, 43, vol=4)
        for x, y in ((14, 33), (23, 30), (32, 28)): a.S('iron_', x - 3.6, y - 2, x + 4, y - 3.4, x + 4.4, y + 6, x, y + 8.6, x - 4, y + 6.6, vol=2); a.E('dgold', x, y + 2, 1.3, 1.3, vol=0, ink=False, lift=1)
        a.L('leath', 3, 37, 24, 42, 36, 41, 47, vol=1); [a.P('steel', x - 2, y, x + 2.4, y - 1, x + 1.4, y - 7, vol=2) for x, y in ((33, 24), (38, 23))]
    def gear(self, a, p): a.L('leath', 4, -8, -6, -6, 4, 2, 9, 9, 8, vol=1); [a.E('steel', x, y, 1.3, 1.3, vol=0, ink=False, lift=1) for x, y in ((-7, -1), (-3, 6.6), (4, 9))]; a.S('iron_', 1, -17, 8, -18, 13, -14, 10, -11, 5, -13, vol=2)
    def fx(self, a, p): bigroar(a, p, self, 'linen')


class Strazh(Bear):
    id, name, tier, skill = 'medved_strazh', 'Медведь-страж', 4, 'Защитник хозяина'; size = 1; scale = 1.25; mat = 'hbear'; dark = 'bear'; pale = 'gwolf'; nails = 'steel'; eyes = 'aqua'; lw = (13, 10)
    look = 'Полный стальной доспех с золотой каймой, синяя попона, на плече щит с медвежьей лапой. Встаёт между хозяином и мечом.'
    def over(self, a, p):
        s = p.sway; a.S('blue', 7, 36, 12, 29, 26, 25, 32, 25, 33 + s, 47, 25 + s, 51, 15 + s, 49, 7 + s, 50, vol=4); a.l('gold', 3, 2, 8 + s, 48, 16 + s, 47.6, 25 + s, 49.6, 33 + s, 45); pawprint(a, 19, 40, 'gold', 1.1)
        a.S('steel', 27, 25, 36, 19.6, 45, 24, 49, 36, 45, 45, 36, 46, 29, 40, vol=4); a.l('gold', 3, 1.8, 28, 27, 31, 39, 37, 45); a.S('gold', 34, 33, 40, 30, 45, 34, 44, 41, 39.6, 44, 35, 40, vol=2); a.gem('blue', 39.6, 37, 2.6); [a.S('steel', x - 3, y, x + 3, y - 1.6, x + 2, y - 8, vol=2) for x, y in ((31, 24), (37, 21.4))]
    def foot(self, a, p, i, f, far): Bear.foot(self, a, p, i, f, far); far or (a.S('steel', f[0] - 5.4, f[1] - 11, f[0] + 5, f[1] - 11, f[0] + 6, f[1] - 4, f[0] - 5.6, f[1] - 4, vol=2), a.l('gold', 3, 1.4, f[0] - 5, f[1] - 10.4, f[0] + 5, f[1] - 10.4))
    def gear(self, a, p):
        a.S('steel', -7, -4, -5, -13, 2, -18, 11, -16.6, 17, -10, 13, -8, 6, -11, 4, -4, 6, 4, -2, 5, vol=3); a.l('gold', 3, 1.6, 4, 3, 3, -6, 7, -12, 15, -9); a.P('gold', 1, -17, 6, -17.4, 0, -25, vol=1); a.S('blue', 0, -23, -4, -27 + p.sway, -11, -24 + p.sway, -9, -19, -3, -19, vol=1); a.E('steel', -3, -14, 3.4, 3.4, vol=1); eye(a, p, 9.4, -8.6, self.eyes, 1)
    def fx(self, a, p):
        q = min(1, p.f / 3) if p.f < 8 else .5; [ring(a, 30, 34, 38 * q - i * 2, 34 * q - i * 2, 'blue' if i else 'aqua', 3 + (i == 0), 1.8) for i in range(2)]
        with a.at(30, 28 - 4 * q, 0, .6 + .7 * q): a.P('blue', -13, -15, 0, -19, 13, -15, 12, 4, 0, 17, -12, 4, vol=4); a.l('gold', 3, 2.4, -11, -13, 0, -16.6, 11, -13, 10, 3, 0, 14, -10, 3, -11, -13); pawprint(a, 0, 1, 'gold', 2)
        if p.f in (5, 6): burst(a, 30, 24, 28, 'glow', 10, p.f * 9, 2)


class Shatun(Bear):
    id, name, tier, skill = 'medved_shatun', 'Медведь-шатун', 4, 'Бешенство'; size = 1; scale = 1.25; mat = 'kbear'; dark = 'kwolf'; pale = 'dwolf'; nails = 'ruby'; eyes = 'ruby'; hump = 3; lw = (13, 9); roar = -30
    look = 'Не лёг в спячку и обезумел. Чёрная шерсть клочьями, в спине обломки копий, на шее обрывок цепи, глаза горят. Каждая рана злит его сильнее.'
    def over(self, a, p):
        a.P(self.mat, *jag(a, self.mat, [(8, 34), (20, 26), (36, 18), (45, 24)], 4.6, 3), 40, 34, 14, 38, vol=2)
        for x, y, q in ((17, 28, -34), (27, 24, -10), (34, 21, 14)):
            with a.at(x, y, q): a.L('wood', 2, 0, 3, 0, -13, vol=1); a.P('wood', -1.6, -13, 1.6, -13, .4, -17, vol=0); a.S('ruby', -2.6, 2, 2.6, 2, 1, 7, -1, 6, vol=0, ink=False)
        [a.S('snout', x, y, x + 5, y - 2, x + 6, y + 2, x + 1, y + 4, vol=1) for x, y in ((21, 36), (30, 40))]; [a.l('ruby', 2, 1.2, x, y, x + 3, y + 1) for x, y in ((22, 37), (31, 41))]
    def gear(self, a, p): a.L('iron_', 3.6, -8, -4, -4, 6, 4, 10, 10, 7, vol=1); chain(a, 2, 10, 0 + p.sway * 2, 21, 'silver'); a.l('snout', 3, 1.4, 3, -16, 8, -4); a.E('ruby', 9.6, -8.6, 1.4, 1.2, vol=0, ink=False, lift=2); [a.S('white', x, .6, x + 1.6, .6, x + 1, 4 + p.sway, vol=0, ink=False) for x in (13, 17)]
    def aura(self, a, p):
        for i in range(4): t = (p.t + i / 4) % 1; a.E('ruby', 14 + i * 9 + 2 * math.sin(t * 6 + i), 22 - 16 * t, 2.2 * (1 - t) + .5, 2.6 * (1 - t) + .5, vol=0, ink=False, lift=0)
    def fx(self, a, p):
        q = p.k; h = p.hand; f = p.f; ring(a, 30, 60, 20 + f * 3, 6 + f, 'ruby', 3, 2.4)
        for i in range(9): x = 30 + (i - 4) * 7; t = (f / 5 + i * .37) % 1; a.P('ruby', x - 2.4, 58 - 44 * t, x + 2.4, 58 - 44 * t, x, 46 - 50 * t, vol=0, ink=False, lift=1)
        3 <= f <= 7 and [ring(a, h[0], h[1], 8 + (f + i * 2) % 5 * 5, 8 + (f + i * 2) % 5 * 5, 'ruby', 3, 2, (24, 132)) for i in range(2)]


# ================================================================== лоси
class Elk(Beast):
    size = .97; scale = 1.2; mat = 'elk'; dark = 'delk'; pale = 'welk'; piv = (42, 27); tipxy = (17, 4); lw = (8, 4.6); feet = (13, 20, 34, 41); top = ((14, 38), (18, 38), (35, 38), (39, 38)); tail0 = (8, 32); legbase = 42; sock = 'welk'; wide = 7; bounce = 1; horns = 1; tip_ = None; eyes = 'amber'; hop = 0; nod = 16; hoof = 'coal'
    def keys(self, ks, way):                                   # опускает голову и бьёт рогами
        h = dict(side=0, up=-20, down=16)[way]; ks[1].update(ha=26 + h * .3); ks[2].update(ha=42 + h * .3, jaw=0, dx=-6); ks[3].update(ha=52 + h, jaw=0, hy=6, dy=0); ks[4].update(ha=38 + h, jaw=0, hy=5, dx=11, dy=0); ks[5].update(ha=16 + h, hy=2)
        for k in ks: k['bite'] = int(k['f'] == 4)
    def spark(self, a, p): u = self.size; q = p.head; a.use('fx'); old = a.mat; x, y = q[0] + 12, q[1] + dict({90: 2, 30: -14, 150: 10}).get(p.th, 0); a.mat = (1, 0, 0, 1, x, y); burst(a, 4, 0, 16, 'glow', 8, 10, 2); burst(a, 4, 0, 9, 'white', 6, 30, 2); a.mat = old; p.muz = (x + 4, y)
    def foot(self, a, p, i, f, far):
        with a.at(*f): a.P(self.hoof, -2.4, -4.4, 2.4, -4.4, 4, .4, -2.8, .4, vol=1); a.l(K, 0, 1, 1, -2.6, 1.6, 0)
    def tails(self, a, p): a.S(self.pale, 2, -2, -3, -1, -4 + p.sway, 5, 0, 5, vol=1)
    def trunk(self, a, p):
        m = self.mat; a.S(m, 7, 35, 10, 27.6, 20, 25.6, 32, 21, 41, 20, 47, 27, 45, 37, 38, 43, 26, 42, 13, 43, vol=4); a.S(self.pale, 15, 41, 26, 40, 38, 40, 37, 43.6, 26, 43, 15, 43.6, vol=1, ink=False); a.P(m, *jag(a, m, [(24, 25), (33, 20), (41, 19)], 2.4, 3), 42, 26, 26, 28, vol=1, ink=False); a.l(m, 3, 1.4, 13, 29, 22, 27.6)
    def rack(self, a, p, k):
        """лопата рога: k — дальний (1) или ближний (-1)"""
        z = self.horns; m = 'antler'
        with a.at(5 + k * 1.6, -13, 0, k * z, z):
            a.S(m, -1, 2, 1.6, 2, 6, -1, 10, -3, 17, -3, 21, -8, 21.6, -13, 18, -9.6, 17, -16, 14, -10.6, 11.4, -17, 9.6, -10, 6, -13.6, 6, -6.4, 2, -3.6, -1.6, -1, vol=2); a.l(m, 4, 1, 6, -4, 14, -6.4)
            if self.tip_: [a.P(self.tip_, x - 1.8, y + 3.6, x + 1.8, y + 3.6, x + (x - 13) * .1, y - 2.4, vol=1) for x, y in ((21.6, -13), (17, -16), (11.4, -17), (6, -13.6))]
    def head(self, a, p):
        m = self.mat; p.head = a.tr(6, -14); self.rack(a, p, 1)
        a.S(m, -8, 3, -6, -8, 0, -13, 8, -12, 10, -5, 4, 4, -2, 10, -8, 9, vol=3)
        with a.at(9, 3, 22 * p.jaw): a.S(self.pale, -2, -1, 6, 0, 7, 3, 1, 4, vol=1)
        a.S(m, -1, -11, 5, -14, 11, -11, 15, -3, 18, 3, 17, 7, 11, 7, 6, 2, 0, -1, vol=3); a.S(self.pale, 11.6, 0, 16, -.4, 18.4, 3.6, 17, 7, 12, 7, 10, 4, vol=1); a.tone(K, 0, 16, 2, 17, 2, 16, 3); a.l(K, 0, 1, 12, 6, 16, 6)
        a.S(self.dark, 0, 6, 5, 5, 6, 9, 3, 15 + p.sway * .6, 0, 11, vol=1); a.P(m, -1, -9, -10, -12, -4, -5, vol=1); eye(a, p, 8, -6.4, self.eyes, .9); self.rack(a, p, -1); self.gear(a, p)
    def gear(self, a, p): pass


class Los(Elk):
    id, name, tier = 'los', 'Лось', 2; size = .93; horns = .78; look = 'Длинноногий и невозмутимый. Рога пока невелики, но с дороги он не сойдёт.'


class StaryyLos(Elk):
    id, name, tier = 'staryy_los', 'Старый лось', 3; size = 0.93; scale = 1.38; mat = 'delk'; dark = 'kwolf'; pale = 'elk'; horns = 1.04; lw = (9, 5.4)
    look = 'Патриарх чащи. На рогах лишайник и птичье гнездо, грива до колен. Помнит лес ещё саженцами.'
    def over(self, a, p): a.P('welk', *jag(a, 'welk', [(47, 26), (45, 40), (38, 43), (33, 34)], 3.4, 2), 34, 24, 43, 21, vol=3); a.S('green', 12, 28, 20, 24.6, 29, 22, 28, 26, 20, 29, 14, 32, vol=1)
    def rack(self, a, p, k):
        Elk.rack(self, a, p, k)
        for x, y in ((9, -20), (16, -17), (21, -18)): a.S('green', 5 + k * x - 1.6, y, 5 + k * x + 1.6, y, 5 + k * x + p.sway * .5, y + 7, vol=0)
        if k < 0: a.S('wood', -13, -20, -3, -20, -5, -15.6, -11, -15.6, vol=1); a.E('red', -8, -22, 3, 2.6, vol=1); a.tone(K, 0, -7, -23); a.P('gold', -5.4, -22.6, -3, -21.6, -5.4, -21, vol=0)


class BoevoyLos(Elk):
    id, name, tier, skill = 'boevoy_los', 'Боевой лось', 3, 'Рога'; size = 0.91; scale = 1.38; mat = 'rwolf'; dark = 'boar'; pale = 'gwolf'; horns = 1; tip_ = 'steel'; sk = 'blow'; far = (1,); land = 5; hoof = 'iron_'
    look = 'Рога окованы сталью, на груди зелёная попона с железным нагрудником. С разбега поднимает на рога латника вместе с конём.'
    def over(self, a, p):
        s = p.sway; a.S('emer', 9, 29, 20, 25, 31, 21.6, 33 + s, 42, 22 + s, 45, 10 + s, 43, vol=3); a.l('gold', 3, 1.8, 11 + s, 41.6, 22 + s, 43, 33 + s, 40); a.star(20, 34, 'gold', 3); a.S('iron_', 33, 23, 42, 20, 48, 28, 45, 39, 37, 42, 33, 34, vol=3); a.l('gold', 3, 1.4, 34, 25, 36, 39); a.P('steel', 41, 29, 45, 32, 51, 27, vol=1)
    def gear(self, a, p): a.S('iron_', 2, -13, 8, -13.6, 13, -7, 15, -2, 11, -2, 7, -9, vol=2); a.gem('ruby', 6, -11, 1.8); eye(a, p, 8, -5.4, self.eyes, .9)
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 2 and 2 <= p.f <= 5: ramdust(a, 12, 60, p.f)
        if p.cast != 1 and g >= 0:
            crash(a, X, 36, g, 'glow', 1.1); g < 4 and [a.P('gold', X - 4 + i * 11 + g * 3, 34 - i * 3, X + 6 + i * 11 + g * 3, 42 - i * 3, X - 4 + i * 11 + g * 3, 50 - i * 3, X + i * 11 + g * 3, 42 - i * 3, vol=1) for i in range(3)]; g and ramdust(a, X + 20, 60, p.f, n=6)


# ================================================================== драконы
def wing(a, x, y, ang, s, mat, mem, flap=0):
    """крыло: три пальца и перепонка"""
    with a.at(x, y, ang, s, s * (1 - .3 * abs(flap))):
        a.P(mem, 0, 0, -3, -15, -20, -25, -18, -15, -27, -13, -20, -5, -24, 3, -13, 2, -10, 8, vol=3)
        for u, v in ((-20, -25), (-27, -13), (-24, 3)): a.L(mat, 1.8, -3, -15, u, v, vol=0)
        a.L(mat, 3.6, 0, 0, -3, -15, vol=1); a.P('antler', -4.6, -15, -1.4, -15, -2, -21, vol=1)


class Dragon(Beast):
    size = .95; scale = 1.2; mat = 'dgreen'; dark = 'hydra'; pale = 'belly'; mem = 'lime'; piv = (43, 23); tipxy = (22, -4); lw = (10, 6.4); feet = (13, 21, 33, 40); top = ((16, 45), (20, 45), (34, 44), (37, 44)); tail0 = (10, 42); eyes = 'amber'; horn = 1; wingsz = .9; crest = 3; roar = -26; nod = 34; legbase = 50; hop = 1; spike = 'antler'
    def foot(self, a, p, i, f, far):
        with a.at(*f): a.S(self.dark if far else self.mat, -4, -5, 1, -5.4, 5.4, -3, 6, .4, -4, .4, vol=1); far or [a.P(self.spike, x - .9, -1.6, x + .9, -1.6, x + 2, 1.2, vol=0) for x in (2, 4.6, 6.6)]
    def tails(self, a, p):
        s = p.sway; pts = [(3, 4), (-3, 8), (-8, 9), (-10.6 + s * .3, 3), (-9 + s, -5), (-7 + s * 1.6, -9)]
        for i, w in enumerate((9, 7.4, 5.6, 4.2, 2.8)): a.L(self.mat, w, *pts[i], *pts[i + 1], vol=2)
        x, y = pts[-1]; a.P(self.spike, x - 4, y, x + 4, y, x + 1, y - 7, vol=1)
    def behind(self, a, p): wing(a, 30, 31, 16 - 46 * p.wing, self.wingsz * .84 * getattr(p, 'big', 1), self.dark, self.dark, p.wing * .5)
    def trunk(self, a, p):
        m = self.mat; c = self.crest; [a.P(self.spike, x - 2.4, y + 3, x + 2.4, y + 2, x - 2.6, y - c, vol=1) for x, y in ((13, 36), (19, 32.6), (26, 31))]
        a.S(m, 8, 46, 11, 37, 20, 33, 30, 32, 35, 24, 38, 17, 47, 18, 49, 26, 47, 36, 44, 46, 32, 51, 16, 51, vol=4); a.S(self.pale, 47, 22, 49, 27, 47, 37, 44, 46, 34, 50.4, 27, 49, 36, 44, 41, 35, 43, 26, vol=2, ink=False)
        for x, y, u, v in ((43, 27, 49, 28), (41.4, 33, 48, 34), (38.6, 39, 46, 40), (34, 44.6, 42, 46)): a.l(self.pale, 0, 1, x, y, u, v)
        [a.P(self.spike, x, y + 2, x + 1, y - 3, x - c * 1.3 - 1, y - 2.6, vol=1) for x, y in ((37, 20), (34.6, 26))]; [a.l(m, 3, 1.2, x, y, x + 2, y + 1.4) for x, y in ((16, 40), (22, 38), (19, 44), (27, 41), (32, 37))]
    def over(self, a, p): wing(a, 27, 35, 6 - 58 * p.wing, self.wingsz * getattr(p, 'big', 1), self.mat, self.mem, p.wing)
    def head(self, a, p):
        m = self.mat; j = p.jaw; h = self.horn; a.S(self.spike, 2, -10, 6, -11, 2, -17 * h, -4 * h, -21 * h, -1, -15, vol=1)
        with a.at(7, 0, 32 * j):
            a.S(m, 0, -1.4, 13, -2.4, 14.6, .4, 9, 3.4, 0, 3.6, vol=1); j > .2 and (a.S('ruby', 2, -1.6, 12, -2.4, 10, .4, 3, .8, vol=0, ink=False), teeth(a, (12, 9, 6), -1.4, -2.8))
        if j > .25: a.P('wine', 8, -2, 21, -3, 18, 1 + 6 * j, 9, 2 + 3 * j, vol=0, ink=False)
        a.S(m, -6, 1, -5, -8, 1, -13, 8, -12.6, 13, -9.6, 20, -9, 23, -6, 22, -2.6, 15, -1.6, 8, 0, 1, 5, vol=3); a.S(m, 18, -9, 20, -12, 22.6, -9, vol=0); a.tone(K, 0, 20, -7, 21, -7); j > .2 and teeth(a, (20.6, 17.4, 14), -2.6, 3); j <= .2 and teeth(a, (19, 14), -2.4, 2)
        a.S(self.pale, -4, 1, 3, 0, 2, 5, -3, 7, vol=0, ink=False); a.S(self.spike, -3, -9, 1.6, -11.6, -4 * h, -16 * h, -12 * h, -17 * h, -8, -11, vol=2); a.P(self.spike, -5, -2, -2, -5, -10, -7, vol=1); eye(a, p, 8.6, -7.6, self.eyes, 1); a.l(m, 0, 1.7, 5, -11, 12, -9); self.gear(a, p)
    def gear(self, a, p): pass


class Molodoy(Dragon):
    id, name, tier, skill = 'molodoy_drakon', 'Молодой дракон', 3, 'Полёт'; size = 0.89; scale = 1.25; horn = .7; wingsz = .8; crest = 2
    look = 'Ещё подросток: крылья великоваты, рога только режутся, зато уже летает и страшно этим гордится.'
    def act(self, way='side'):
        out = []
        for i, q in enumerate((0, .25, .7, 1, 1, 1, .9, .55, .15, 0)): fl = math.sin(i * 1.9) * q; out.append(P0(pose='skill', f=i, t=i / 9, k=q, dy=-20 * q, lo=2 * (1 - q) * (i in (1, 8)), wing=.5 * q + .55 * fl, tilt=-5 * q, tail=-14 * q, st=tuple(-.5 * q * z for z in (1, 1, -.6, -.6)), jaw=.3 * q, sway=math.sin(i), big=1 + .55 * q))
        return out
    def fx(self, a, p):
        q = p.k; a.E('dusk', 30, 60, 20 - 6 * q, 4 - q, vol=0, ink=False, lift=-1) if q > .2 else None
        for i in range(3): k = (p.f + i) % 3; [a.l('white', 4 - k, 1.6, 30 + z * (16 + k * 7), 58 + i, 30 + z * (24 + k * 8), 56 + i) for z in (-1, 1)] if q > .5 else None


class Vzroslyy(Dragon):
    id, name, tier = 'vzroslyy_drakon', 'Взрослый дракон', 4; size = .88; scale = 1.48; mat = 'dgold2'; dark = 'kwolf'; mem = 'teal'; pale = 'dgold'; horn = 1.08; wingsz = 1; crest = 5; eyes = 'flame'; spike = 'dgold'; lw = (12, 8)
    look = 'Чешуя цвета старой бронзы, каждая пластина с щит. Рога и гребень позолочены временем. Стрелы от него просто отскакивают.'
    def over(self, a, p): [a.S('dgold', x - 2.6, y - 2, x + 2.6, y - 2, x + 2, y + 2, x, y + 3.4, x - 2, y + 2, vol=1) for x, y in ((15, 43), (21, 41), (18, 47), (33, 38), (31, 44))]; Dragon.over(self, a, p)
    def gear(self, a, p): a.l('snout', 3, 1.4, 12, -11, 14, -3); a.S('dgold', 4, 4, 8, 3, 6, 9, vol=1); a.S('dgold', 0, 5, 4, 4.4, 2, 11, vol=1)


def flameball(a, y, r=9, mat='flame'):
    a.S(mat, -r, y + r, -r * .7, y + r * 2.2, 0, y + r * 3.4, r * .7, y + r * 2.2, r, y + r, 0, y, vol=0, ink=False); a.E(mat, 0, y + r, r * .8, r * .8, vol=0, ink=False, lift=1); a.E('white', 0, y + r, r * .4, r * .4, vol=0, ink=False, lift=2)


class Ognennyy(Dragon):
    id, name, tier, skill = 'ognennyy_drakon', 'Огненный дракон', 4, 'Огненное дыхание'; size = .88; scale = 1.48; mat = 'dred'; dark = 'dbear'; mem = 'ember'; pale = 'amber'; horn = 1.1; wingsz = 1; crest = 5; eyes = 'glow'; spike = 'coal'; sk = 'shot'; far = (2,); smear = 'flame'; alen = 15; lw = (12, 8)
    look = 'Грива из живого огня, в трещинах чешуи светится лава, из ноздрей идёт дым. Дышит так, что поле горит ещё два хода.'
    def behind(self, a, p):
        Dragon.behind(self, a, p); z = p.t * 6.28
        for i, (x, y) in enumerate(((36, 22), (33, 28), (28, 31), (20, 33), (13, 38))): a.S('flame', x + 4, y + 3, x - 1, y + 3, x - 9 + math.sin(z + i), y - 5 - (i % 2) * 2, x + 1, y - 2, vol=1, ink=False)
    def over(self, a, p): [a.l('flame', 3, 1.3, x, y, x + 3, y + 2, x + 2, y + 5) for x, y in ((14, 42), (20, 38), (30, 40), (35, 35))]; Dragon.over(self, a, p)
    def gear(self, a, p):
        z = p.t * 6.28; [a.S('flame', x + 2, y + 2, x - 2, y + 1, x - 6 + math.sin(z + i) * 1.4, y - 5, x + 1, y - 3, vol=1, ink=False) for i, (x, y) in enumerate(((-3, -4), (-1, -10), (4, -13)))]
        t = p.t; a.E('dwolf', 22 + 3 * t, -11 - 6 * t, 1.8 * (1 - t) + .4, 1.8 * (1 - t) + .4, vol=0, ink=False, lift=1); p.charge > .2 and [a.E('flame', 21, -1, 4 * p.charge, 3.4 * p.charge, vol=0, ink=False, lift=1), a.E('white', 21, -1, 2 * p.charge, 1.6 * p.charge, vol=0, ink=False, lift=2)]
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 7
        if p.cast != 2 and 5 <= p.f <= 7:                     # струя из пасти
            with a.at(*p.hand, p.th): [a.S('flame', -w, -r - w, 0, -r - w * 2.4, w, -r - w, 0, -r + w, vol=0, ink=False, lift=(i + p.f) % 3 - 1) for i, (r, w) in enumerate(((4, 3), (10, 5), (18, 7), (27, 9)))]
        send(a, p, self, lambda a, y: flameball(a, y, 11), 38)
        if p.cast != 1 and f >= 0: boomfire(a, X, 38, 1, f); [blaze(a, X + x, y, .75, p.f + i, 4) for i, (x, y) in enumerate(((-15, 58), (14, 59), (0, 63)))]


class Ledyanoy(Dragon):
    id, name, tier, skill = 'ledyanoy_drakon', 'Ледяной дракон', 4, 'Ледяное дыхание'; size = 0.875; scale = 1.5; mat = 'dblue'; dark = 'navy'; mem = 'ice'; pale = 'white'; horn = 1.1; wingsz = 1; crest = 6; eyes = 'aqua'; spike = 'ice'; sk = 'shot'; far = (2,); smear = 'ice'; alen = 24; lw = (12, 8)
    look = 'Рога, гребень и перепонки изо льда, борода из сосулек. Там, где он выдохнул, трава звенит и ломается.'
    def over(self, a, p): [a.P('ice', x - 2, y, x + 2, y, x - 1, y - 6, vol=1) for x, y in ((16, 41), (31, 40), (36, 33))]; Dragon.over(self, a, p); [icicle(a, x, y, 5, 0, 'ice', 1.6) for x, y in ((18, 48), (26, 50), (33, 49))]
    def gear(self, a, p):
        [a.P('ice', x - 1.8, 2, x + 1.8, 2, x - .6, 9 - abs(x - 5) * .4, vol=1) for x in (2, 6, 10)]; flake(a, 2.4, -16, 3.4, 10, 'white', 1.1); t = p.t; a.E('white', 24 + 3 * t, -4 - 3 * t, 1.6 * (1 - t) + .4, 1.4 * (1 - t) + .4, vol=0, ink=False); p.charge > .2 and flake(a, 22, -1, 6 * p.charge, p.f * 25, 'ice', 1.8)
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 7
        if p.cast != 2 and 5 <= p.f <= 7:
            with a.at(*p.hand, p.th): [a.P('ice', -w, -r, 0, -r - 9, w, -r, 0, -r + 3, vol=0, ink=False, lift=(i + p.f) % 3 - 1) for i, (r, w) in enumerate(((3, 2), (9, 3.6), (16, 4.6), (24, 5.6)))]; [a.star(k * 7, -12 - i * 7, 'white', 1) for i, k in enumerate((-1, 1, -1))]
        send(a, p, self, lambda a, y: (shard(a, y, 26, 6), shard(a, y + 8, 18, 9), a.l('white', 4, 2, 0, y + 6, 0, y + 24)), 26)
        if p.cast != 1 and f >= 0:
            burst(a, X, 38, (17, 26, 31)[f], 'ice', 12, f * 11, (3.4, 2.4, 1.2)[f]); g = (f + 1) / 3; a.S('white', X - 26, 61, X, 54, X + 26, 61, X, 68, vol=1, ink=False)
            for i in range(7): icicle(a, X + (i - 3) * 7, 63, -(12 + i * 5 % 13) * g, (i - 3) * 6, 'ice', 3.6)


# ================================================================== гидры
class Hydra(Beast):
    size = .96; scale = 1.25; mat = 'hydra'; dark = 'dgreen'; pale = 'belly'; piv = (34, 38); tipxy = (27, -14); lw = (11, 8); feet = (10, 19, 31, 39); top = ((14, 46), (18, 46), (32, 46), (36, 46)); tail0 = (8, 46); eyes = 'amber'; hop = 0; bounce = .5; wide = 5; fin = 'emer'; legbase = 57; roar = -8
    # куда тянутся шеи: (низ шеи, изгиб, голова, размер), дальняя первой
    heads = (((-8, -2), (-18, -14), (-12, -29), .82), ((-1, -4), (-6, -20), (5, -31), .92), ((5, -2), (8, -14), (15, -16), 1))
    def foot(self, a, p, i, f, far):
        with a.at(*f): a.S(self.dark if far else self.mat, -5, -5, 1, -5.6, 6, -3, 6.6, .4, -5, .4, vol=1); far or [a.P('antler', x - .9, -1.6, x + .9, -1.6, x + 1.8, 1.2, vol=0) for x in (2, 4.8, 7)]
    def tails(self, a, p):
        s = p.sway; pts = [(4, 2), (-2, 7), (-6, 4), (-6 + s, -4), (-3 + s * 1.5, -9)]; [a.L(self.mat, w, *pts[i], *pts[i + 1], vol=2) for i, w in enumerate((10, 7.6, 5.4, 3.4))]; a.S(self.fin, pts[4][0] - 4, pts[4][1] + 2, pts[4][0] + 4, pts[4][1] + 2, pts[4][0] + 1, pts[4][1] - 6, vol=1)
    def trunk(self, a, p):
        m = self.mat; a.S(m, 5, 50, 7, 41, 15, 35, 26, 32, 38, 33, 44, 41, 43, 51, 33, 55, 14, 55, vol=5); a.S(self.pale, 41, 38, 45, 44, 42, 51, 33, 54.6, 24, 54, 33, 49, 38, 43, vol=2, ink=False); [a.l(self.pale, 0, 1, x, y, x + 6, y + 1) for x, y in ((38, 43), (36, 47), (32, 51))]
        [a.P(self.fin, x - 3, y + 2, x + 3, y + 1, x - 2, y - 6, vol=1) for x, y in ((11, 38), (17, 34.6), (23, 33))]; [a.l(m, 3, 1.3, x, y, x + 2.4, y + 1.4) for x, y in ((13, 42), (19, 40), (16, 47), (24, 44), (29, 39))]
    def one(self, a, p, i, h, n):
        b, c, t, s = h; w = math.sin(p.t * 6.28 + i * 2.1) if p.pose in ('idle', 'walk') else 0; L = i == n - 1; x, y = t[0] + w * 1.1, t[1] + .7 * w; j = p.jaw * (1 if L or p.pose == 'skill' else .45); q = 0
        if p.pose in ('attack', 'skill') and self.sk != 'x': r = max(0, p.dx) * (.4 if not L else 0); x += r; y += r * .5; q = r * 2
        if p.fall: y = lerp(y, 8 - i * 3, p.fall); x = lerp(x, 6 + i * 6, p.fall); c = (lerp(c[0], x * .4 - 6, p.fall), lerp(c[1], 0, p.fall))
        limb(a, self.mat if L or i % 2 else self.dark, b, (c[0] + w * .6, c[1]), (x, y + 2), 10 * s, 7 * s); limb(a, self.pale, (b[0] + 2.6, b[1]), (c[0] + 3 + w * .6, c[1] + 1), (x + 1.6, y + 3), 3 * s, 2 * s) if L else None
        with a.at(x, y, q + (0 if L else -3 * p.ha * .1), s):
            a.S(self.fin, -4, 2, -10, 0, -9, -7, -3, -8, 2, -6, vol=1); m = self.mat if L or i % 2 else self.dark
            with a.at(1, 1.4, 34 * j): a.S(m, 0, -1.4, 10, -1.8, 12, .4, 7, 3, 0, 3, vol=1); j > .2 and teeth(a, (10, 7), -1, -2.6)
            if j > .2: a.P('wine', 2, 0, 14, -1, 11, 1 + 6 * j, 3, 2 + 3 * j, vol=0, ink=False)
            a.S(m, -5, 2, -5, -5, 0, -8.6, 6, -7.6, 14, -5.6, 15.6, -2.6, 13, -.4, 6, 1, 0, 4, vol=3); a.tone(K, 0, 13, -4); teeth(a, (12.6, 9), -.4, 3.4 if j > .2 else 1.8); a.S(self.fin, -2, -7, 3, -8.6, -3, -14, vol=1); eye(a, p, 4.4, -3.6, self.eyes, .86); self.deco(a, p, i)
    def deco(self, a, p, i): pass
    def head(self, a, p): n = len(self.heads); [self.one(a, p, i, h, n) for i, h in enumerate(self.heads)]


class Gidra(Hydra):
    id, name, tier = 'gidra', 'Гидра', 3; size = .93; look = 'Болотная тварь о трёх головах. Пока одна кусает, вторая шипит, а третья выбирает, кого съесть следующим.'


class StarayaGidra(Hydra):
    id, name, tier = 'staraya_gidra', 'Старая гидра', 4; size = 0.88; scale = 1.52; mat = 'ohydra'; dark = 'dwolf'; pale = 'dgold'; fin = 'rust'; eyes = 'flame'; lw = (13, 9)
    look = 'Пять голов, костяные рога, спина поросла мхом и ракушками. На месте одной срубленной головы когда-то выросли две.'
    heads = (((-10, 0), (-20, -8), (-17, -20), .66), ((-7, -3), (-14, -20), (-8, -33), .74), ((-2, -5), (-4, -22), (5, -34), .82), ((3, -3), (4, -16), (15, -22), .88), ((6, 1), (10, -4), (14, -7), .96))
    def over(self, a, p): a.S('green', 9, 41, 15, 35, 24, 32, 30, 33, 24, 37, 16, 42, vol=2); [a.E('linen', x, y, 2, 1.7, vol=1) for x, y in ((20, 48), (26, 50), (15, 50))]
    def deco(self, a, p, i): a.S('antler', -2, -6, 1.6, -8, -2, -14, -8, -15, -5, -10, vol=1); i == 2 and a.l('snout', 3, 1.4, 6, -7, 9, -1)


class YadGidra(Hydra):
    id, name, tier, skill = 'yadovitaya_gidra', 'Ядовитая гидра', 4, 'Три головы'; size = 0.93; scale = 1.45; mat = 'vhydra'; dark = 'dusk'; pale = 'slime'; fin = 'slime'; eyes = 'lime'; lw = (13, 9); far = (1,); land = 4; smear = 'slime'
    look = 'Лиловая чешуя, раздутые ядовитые мешки на шеях, с клыков капает зелёный яд. Кусает сразу троих, и каждому хватает.'
    def over(self, a, p): [a.E('slime', x, y, r, r, vol=1, lift=1) for x, y, r in ((13, 43, 2.6), (20, 40, 3.2), (17, 49, 2.2), (27, 45, 2.6), (24, 51, 1.8))]
    def deco(self, a, p, i): a.E('slime', -3, 5, 3.6, 3.2, vol=1, lift=1); t = (p.t * 1 + i / 3) % 1; a.E('slime', 12.6, 3 + 8 * t, 1.6 * (1 - t) + .5, 2 * (1 - t) + .5, vol=0, ink=False, lift=1); a.P(self.fin, -4, -6, 1, -8, -8, -13, vol=1)
    def act(self, way='side'):
        ks = self.strike('side'); out = []
        for i, j in enumerate((0, 1, 2, 3, 4, 4, 5, 5, 6, 7)): k = dict(ks[j]); k.update(pose='skill', f=i, t=i / 9, dy=0, bite=0, k=1 if i < 8 else .4, jaw=max(k['jaw'], .7) if 2 <= i <= 6 else k['jaw']); out.append(k)
        return out
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 4
        if p.cast != 1 and g >= 0:
            jaws(a, X, 38, min(1, (g + 1) / 2), 'slime', 1.1, 'vhydra')
            for i in range(9): t = (g + i % 3 * .6) / 5; 0 < t < 1 and a.E('slime', X + (i - 4) * 6 * (1 + t * .5), 40 + 22 * t * t - 9 * t + i % 2 * 3, 3 * (1 - t) + 1, 3 * (1 - t) + 1, vol=1, ink=False, lift=1)
            g >= 1 and a.S('slime', X - 5 * min(5, g + 1), 62, X, 57, X + 5 * min(5, g + 1), 62, X, 67, vol=1, ink=False)


# ---- новая гидра на оценку. Старая остаётся: автор выберет
M.update(nhyd=ramp('0a1c24', '143640', '235c5c', '449078', '9adcb0'), nhyd2=ramp('08141e', '102a36', '1a4450', '2f6a68', '5c9c8c'), nbel=ramp('4a2e24', '7e5834', 'b88c50', 'e2c27c', 'fbeebc'), nfin=ramp('2c0a18', '64142a', 'aa2c34', 'e0603c', 'ffb070'))
class NovGidra(Hydra):
    id, name, tier = 'gidra_novaya', 'Гидра (новая)', 3; size = .785; scale = 1.6; mat = 'nhyd'; dark = 'nhyd2'; pale = 'nbel'; fin = 'nfin'; eyes = 'amber'; lw = (15, 10); feet = (12, 20, 32, 41); top = ((14, 46), (18, 47), (33, 45), (37, 46)); piv = (35, 37); tipxy = (30, -9); tail0 = (9, 46)
    look = 'Три шеи растут из одной груди, толстые, как брёвна. По хребту алый гребень, на брюхе костяные щитки, рога загнуты назад.'
    heads = (((-9, 3), (-18, -12), (-25, -21), .84), ((-1, 0), (-3, -22), (3, -40), .9), ((5, 3), (20, -6), (13, -18), 1.04))
    def tails(self, a, p):
        s = p.sway; pts = [(6, 1), (-3, 7), (-11, 5), (-14 + s, -4), (-9 + s * 1.6, -11), (-12 + s * 2, -16)]
        for i, w in enumerate((13, 10.6, 8, 5.6, 3.4)): a.L(self.mat, w, *pts[i], *pts[i + 1], vol=2)
        for i in (1, 2, 3): x, y = pts[i]; a.P(self.fin, x - 2, y - 3, x + 2.6, y - 3, x - 3.4, y - 9 + i, vol=1)
        x, y = pts[5]; a.S(self.fin, x + 2, y + 5, x - 5, y + 1, x - 3, y - 8, x + 2, y - 4, x + 6, y - 9, x + 6, y + 1, vol=2)
    def trunk(self, a, p):
        m = self.mat; b = [(8, 41), (14, 34), (21, 30), (28, 28)]
        for (x, y), h in zip(b, (6, 9, 11, 10)): a.P(self.fin, x - 4, y + 4, x + 4, y + 2, x - 4.6, y - h, vol=2)
        a.S(m, 4, 52, 5, 43, 12, 35, 23, 30, 36, 28, 46, 33, 49, 42, 46, 52, 37, 57, 14, 57, vol=6)
        a.S(self.pale, 44, 32, 49, 39, 48.4, 47, 44, 54, 36, 57, 29, 56.6, 35, 51, 39, 43, 39.6, 34, vol=3, ink=False)
    def over(self, a, p):
        m = self.mat
        for x0, y0, x1, y1 in ((42, 36.6, 48.4, 37.4), (43, 40.4, 48.6, 41.2)): a.l(self.pale, 0, 1.3, x0, y0, (x0 + x1) / 2, y0 + 1.6, x1, y1)
        for x, y in ((13, 41), (18, 37), (24, 34.6), (12, 47), (22, 41), (29, 38), (28, 45)): a.l(m, 4, 1.3, x - 1.6, y + .8, x, y - .6, x + 1.8, y + .6); a.l(m, 1, 1.1, x - 1.4, y + 2.4, x + 1.8, y + 2.2)
    def leg(self, a, p, i, t, f, hind):                        # лапа со своим объёмом: без плоского круга на плече
        far = i in (0, 2); m = self.dark if far else self.mat; w0, w1 = self.lw; e = ((t[0] + f[0]) / 2 + (-4 if hind else 2.4), (t[1] + f[1]) / 2)
        limb(a, m, (t[0], t[1] + 1), e, (f[0], f[1] - 3), w0 + 2 * hind, w1, vol=4); self.foot(a, p, i, f, far)
    def foot(self, a, p, i, f, far):
        with a.at(*f):
            a.S(self.dark if far else self.mat, -6, -6, 1, -7, 7, -4, 8, .4, -6, .4, vol=2)
            far or [a.P('antler', x - 1.4, -2.4, x + 1.4, -2.4, x + 2.4, 1.4, vol=1) for x in (1, 4.4, 7.6)]
    def neck_(self, a, m, b, c, e, w0, w1, front):
        """шея одной дугой: гребень сзади, брюшные щитки спереди"""
        at = lambda t: tuple((1 - t) ** 2 * b[k] + 2 * t * (1 - t) * c[k] + t * t * e[k] for k in (0, 1)); P_ = [at(i / 10) for i in range(11)]; L, R = [], []
        for i, (x, y) in enumerate(P_):
            x0, y0 = P_[max(0, i - 1)]; x1, y1 = P_[min(10, i + 1)]; q = math.hypot(x1 - x0, y1 - y0) or 1; w = (w0 + (w1 - w0) * i / 10) / 2; nx, ny = -(y1 - y0) / q, (x1 - x0) / q; L.append((x + nx * w, y + ny * w)); R.append((x - nx * w, y - ny * w))
        for i in (2, 4, 6, 8): (x, y), (u, v) = R[i], P_[i]; k = 6.4 - i * .3; dx, dy = x - u, y - v; q = math.hypot(dx, dy) or 1; dx /= q; dy /= q; a.P(self.fin, x - dx - dy * 2.6, y - dy + dx * 2.6, x - dx + dy * 2.6, y - dy - dx * 2.6, x + dx * k + dy * 1.6, y + dy * k - dx * 1.6 + 1.4, vol=1)
        a.P(m, *[z for q in L + R[::-1] for z in q], vol=4)
        I = [(l[0] * .97 + r[0] * .03, l[1] * .97 + r[1] * .03) for l, r in zip(L, R)]; J = [(l[0] * .62 + r[0] * .38, l[1] * .62 + r[1] * .38) for l, r in zip(L, R)]
        a.P(self.pale, *[z for q in I[1:] + J[:0:-1] for z in q], vol=1, ink=False, lift=0 if front else -1); [a.l(self.pale, 0, 1.1, *I[i], *J[i]) for i in range(2, 10)]
    def one(self, a, p, i, h, n):
        b, c, t, s = h; w = math.sin(p.t * 6.28 + i * 2.1) if p.pose in ('idle', 'walk') else 0; F = i == n - 1; x, y = t[0] + w * 1.3, t[1] + .8 * w; j = max(p.jaw * (1 if F or p.pose == 'skill' else .6), .3 if i == 0 else .16 if i == 1 else 0); q = (-12, -4, 6)[i]
        if p.pose in ('attack', 'skill'): r = max(0, p.dx) * (.7, .6, .35)[i]; x += r; y += r * (.9, .8, .2)[i]; q += r * (1.4, 1.2, .3)[i]
        if p.fall: y = lerp(y, (3, -3, 4)[i], p.fall); x = lerp(x, (-20, 2, 15)[i], p.fall); c = (lerp(c[0], (b[0] + x) / 2, p.fall), lerp(c[1], (-9, -13, -5)[i], p.fall)); q *= 1 - p.fall
        m = self.dark if i == 0 else self.mat; self.neck_(a, m, b, (c[0] + w * .7, c[1]), (x - 1, y + 3), 14.4 * s, 9.4 * s, F)
        with a.at(x, y, q, s):
            for k in (0, 1): a.S('antler', -2 - k * 3, -6 + k * 3, 1.6 - k * 3, -8.4 + k * 3, -6 - k * 2, -15 + k * 5, -14 - k, -16 + k * 7, -9 - k, -10 + k * 5, vol=2)       # рога назад
            with a.at(0, 2, 36 * j): a.S(m, -3, -1.6, 9, -2, 15, -2.6, 16, .6, 9, 4, -1, 4.6, vol=2); a.l(self.pale, 2, 1.6, 0, 3.6, 8, 3.2, 14, .6); [a.P('white', X - 1.2, -1.4, X + 1.2, -1.4, X + .3, -5, vol=0) for X in (13, 9, 5)] if j > .12 else None
            if j > .12: a.P('wine', 0, 0, 16, -1.4, 13.4, 1.6 + 7.6 * j, 2, 3 + 3 * j, vol=0, ink=False); a.L('red', 1.8, 3, 2.4 + 2 * j, 9, 2 + 4.4 * j, 13.6, .6 + 5 * j, vol=0, ink=False)
            a.S(m, -7, 3.4, -8, -4, -3, -9.6, 4, -9.4, 9, -7, 16, -7.4, 19.6, -4.4, 18.6, -.6, 9, .8, 1, 4.6, vol=4)
            a.S(m, 2, -9.6, 8, -10.4, 11.4, -7, 6, -6.4, vol=1, lift=1); a.tone(K, 0, 17, -5, 17.8, -5); [a.P('white', X - 1.3, -.8, X + 1.3, -.8, X + .2, 3.4 + (X > 14), vol=0) for X in (16, 12, 8)]
            a.S(self.fin, -4, 1, -11, 4, -10, -2, -14, -4, -6, -6, -2, -3, vol=2); eye(a, p, 6.6, -5, self.eyes, 1.05); a.l(K, 0, 1.6, 3.4, -8, 9.6, -6.4); a.l(m, 4, 1.3, -3, -7.6, 2, -8.2)


# ================================================================== сборка
ALL = [Volk, Materyy, Staryy, Lovchiy, Volkodav, Lyutyy, Vozhak, Belyy, Kaban, Sekach, Boevoy, Klyk, Medved, Buryy, BoevoyM, Strazh, Shatun, Los, StaryyLos, BoevoyLos, Molodoy, Vzroslyy, Ognennyy, Ledyanoy, Gidra, StarayaGidra, YadGidra, NovGidra]
LINES = [['Волки', 'volk materyy_volk staryy_volk lovchiy_volk volkodav lyutyy_volk vozhak belyy_vozhak'], ['Кабаны', 'kaban sekach boevoy_kaban zhelezny_klyk'], ['Медведи', 'medved buryy_velikan boevoy_medved medved_strazh medved_shatun'],
         ['Лоси', 'los staryy_los boevoy_los'], ['Драконы', 'molodoy_drakon vzroslyy_drakon ognennyy_drakon ledyanoy_drakon'], ['Гидры', 'gidra staraya_gidra yadovitaya_gidra'], ['Новая гидра, на оценку', 'gidra_novaya']]
PARENT = dict(materyy_volk='volk', staryy_volk='materyy_volk', lovchiy_volk='volk', volkodav='lovchiy_volk', lyutyy_volk='lovchiy_volk', vozhak='volk', belyy_vozhak='vozhak', sekach='kaban', boevoy_kaban='kaban', zhelezny_klyk='boevoy_kaban', buryy_velikan='medved', boevoy_medved='medved',
              medved_strazh='boevoy_medved', medved_shatun='boevoy_medved', staryy_los='los', boevoy_los='los', vzroslyy_drakon='molodoy_drakon', ognennyy_drakon='molodoy_drakon', ledyanoy_drakon='molodoy_drakon', staraya_gidra='gidra', yadovitaya_gidra='gidra')
TITLE, START = 'Приручённые звери', 'volk'
