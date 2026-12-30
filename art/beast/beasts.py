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
from spirits import flake, icicle, rimeburst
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

    def strike(self, way, own=True):
        """прыжок с укусом: присел, бросился, на кадре HIT сомкнул зубы, мотнул головой и вернулся"""
        q = dict(side=(0, 0, 0), up=(-24, -20, -7), down=(15, 22, 3))[way]; T, H, Y = q; r = self.reach
        a = P0(dx=-3, lo=2.4, tilt=T * .15 - 2, ha=6 + H * .2, jaw=.1, tail=-6, st=(.3, .3, -.2, -.2)); b = P0(dx=-6, lo=4.2, tilt=T * .25 - 3, ha=2 + H * .4, hx=-2, jaw=.35, tail=-12, st=(.6, .6, -.4, -.4), charge=1)
        c = P0(dx=4 * r, dy=Y * .8 - 3 * self.hop, tilt=T - 5, ha=H * .6 - 9, hx=2, jaw=1, tail=14, st=(-.9, -.9, .9, .9), up=(.2, .2, 1.3, 1.3)); e = P0(dx=9 * r, dy=Y - 1 * self.hop, tilt=T, ha=H, hx=4, jaw=.18, tail=18, st=(-1.1, -1.1, .8, .8), up=(.1, .1, .8, .8), bite=1, mouth=1)
        f = P0(dx=8 * r, dy=Y * .8, tilt=T * .8, ha=H + 13, hx=3, jaw=.1, tail=10, st=(-.8, -.8, .7, .7), up=(0, 0, .3, .3)); ks = [mixp(P0(), a, .7), a, b, c, e, f, mixp(f, P0(), .6), P0()]
        th = dict(side=90, up=30, down=150)[way]
        for i, k in enumerate(ks): k.update(pose='attack', f=i, t=i / 7, th=th, bite=int(i == 4))
        own and self.keys(ks, way); return ks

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
        if isinstance(self, (Dragon, Gidra)):
            from myths import draw
        else:
            from fauna import draw
        with a.at(-view, 0), a.at(30+p.dx, 60+p.dy, 0, sz*p.sq, sz), a.at(-30, -60):
            draw(a, p, self)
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
        """на враге смыкаются клыки или остаются борозды от когтей"""
        if getattr(p, 'claw', 0): return Bear.spark(self, a, p)
        a.use('fx'); x, y = d(p.th); mx, my = self.tipxy
        old = a.mat; a.mat = (1, 0, 0, 1, *p.muz); s = self.size
        for k in (-1, 1): a.S('white', x * 3 * s, k * -9 * s + y * 3, 6 * s + x * 3, k * -6 * s + y * 3, 9 * s, k * -1 * s, 4 * s + x * 3, k * -3.4 * s + y * 3, vol=0, ink=False)
        for q in range(0, 360, 60): u, v = d(q + 20); a.l('glow', 4 if q % 120 else 2, 1.3, u * 6 + 4, v * 6, u * 11 + 4, v * 11)
        a.mat = old


    def foot(self, a, p, i, f, far):
        m = self.sock or self.mat
        far or a.l(m, 0, .8, f[0] + 1.8, f[1] - 1.4, f[0] + 2, f[1])
    dark = 'dwolf'


def teeth(a, xs, y, h, mat='white', w=1.1): [a.P(mat, x - w, y, x + w, y, x + (w * .2), y + h, vol=0, ink=False) for x in xs]


# ================================================================== волки
class Wolf(Beast):
    size = .95; eyes = 'amber'; mane = 1; earcut = False; snoutm = None; blood = False
    look = ''


class Volk(Wolf):
    id, name, tier = 'volk', 'Волк', 1; size = .9; mat = 'wolf'; dark = 'dwolf'; pale = 'swolf'; mane = .2
    look = 'Молодой серый волк. Лапы ещё великоваты, зато быстрый и голодный.'


class Materyy(Wolf):
    id, name, tier = 'materyy_volk', 'Матёрый волк', 2; size = 0.93; scale = 1.04; mat = 'dwolf'; dark = 'kwolf'; pale = 'wolf'; mane = 1.6; earcut = True
    look = 'Широкая грудь, тёмная спина, рваное ухо и шрам через морду. Пережил не одну облаву.'


class Staryy(Wolf):
    id, name, tier = 'staryy_volk', 'Старый волк', 3; size = 0.94; scale = 1.08; mat = 'swolf'; dark = 'wolf'; pale = 'white'; mane = 3; earcut = True; lw = (9, 6)
    look = 'Седой великан стаи. Грива до земли, один глаз побелел, в боку обломки старых стрел. Его боятся даже медведи.'


class Lovchiy(Wolf):
    id, name, tier, skill = 'lovchiy_volk', 'Ловчий волк', 2, 'Хватка'; size = 0.93; scale = 1.04; mat = 'rwolf'; dark = 'boar'; pale = 'gwolf'; mane = .8; sk = 'blow'; far = (1,); land = 5; smear = 'white'
    look = 'Рыжий гончий волк в кожаном ошейнике и шлейке. Вцепился в ногу и повис: далеко с ним не уйдёшь.'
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
    look = 'Чёрный зверь в стальном ошейнике с шипами. Если сомкнул челюсти, добычу уже не отпустит.'
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 1 and g >= 0:
            jaws(a, X, 52, min(1, (g + 1) / 2), 'steel', 1.25, 'iron_')
            if g == 1: burst(a, X, 52, 27, 'glow', 10, 9, 2)
            if g >= 1: [chain(a, X, 58, X + k * 21, 65, 'silver') for k in (-1, 1)]; ring(a, X, 62, 24, 7, 'steel', 3, 2)


class Lyutyy(Wolf):
    id, name, tier, skill = 'lyutyy_volk', 'Лютый волк', 3, 'Лечится кровью'; size = 0.94; scale = 1.08; mat = 'bwolf'; dark = 'kwolf'; pale = 'kwolf'; mane = 3.4; eyes = 'ruby'; earcut = True; blood = True; sk = 'blow'; far = (1,); land = 5
    look = 'Шерсть слиплась от крови и стоит дыбом, глаза горят красным. Чем сильнее ранен враг, тем слаще укус.'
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
    def fx(self, a, p): packcall(a, p, 'ice', self, 1)


# ================================================================== кабаны
class Boar(Beast):
    size = .95; mat = 'boar'; dark = 'dboar'; pale = 'snout'; piv = (38, 38); tipxy = (22, -4); lw = (9, 5); feet = (13, 20, 33, 40); tail0 = (9, 38); eyes = 'ruby'; tusk = 6; ridge = 3; bristle = 'dboar'; bounce = .7; hop = .4
    def keys(self, ks, way):                                   # бьёт клыками снизу вверх
        h = dict(side=0, up=-18, down=20)[way]; ks[1].update(ha=16 + h * .3); ks[2].update(ha=26 + h * .3, jaw=0); ks[3].update(ha=16 + h, jaw=.1); ks[4].update(ha=h - 16, jaw=.2); ks[5].update(ha=h - 24)
    def foot(self, a, p, i, f, far):
        with a.at(*f): a.P('coal', -2.6, -4, 2.6, -4, 3.8, .4, -2.8, .4, vol=1); a.l(K, 0, 1, 1, -2, 1.4, 0)


class Kaban(Boar):
    id, name, tier = 'kaban', 'Кабан', 1; size = .88; ridge = 1.6; tusk = 4.6; look = 'Бурый лесной кабан. Упрям, вечно голоден и всё время что-то ищет носом в земле.'


class Sekach(Boar):
    id, name, tier = 'sekach', 'Секач', 2; size = 1; mat = 'dboar'; dark = 'kwolf'; bristle = 'kwolf'; ridge = 4.4; tusk = 10; lw = (10, 6)
    look = 'Старый одинец: чёрная щетина гребнем, кривые клыки длиннее кинжала, бок в давних шрамах.'


def ramdust(a, x, y, f, mat='dfur', n=6):
    for i in range(n): t = (f / 6 + i / n) % 1; r = 5 * (1 - t) + 1; a.E(mat, x - 26 * t - i % 3 * 5, y - 7 * t * (i % 2 + .5), r, r * .8, vol=1, lift=1, ink=False)


def crash(a, x, y, g, mat='glow', s=1):
    """сшибка: звезда удара и камни"""
    if g < 3: burst(a, x, y, (16, 25, 31)[g] * s, mat, 12, g * 9, (3.6, 2.6, 1.4)[g])
    if g < 2: a.E('white', x, y, (8, 4)[g] * s, (7, 4)[g] * s, vol=0, ink=False, lift=2)


class Boevoy(Boar):
    id, name, tier, skill = 'boevoy_kaban', 'Боевой кабан', 2, 'Таран'; size = .98; ridge = 2; tusk = 8; sk = 'blow'; far = (1,); land = 5; mat = 'boar'
    look = 'Кожаный наголовник с железным лбом, попона с заклёпками. Разбегается и несёт всё, что стоит на пути.'
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 2 and 2 <= p.f <= 5: ramdust(a, 12, 60, p.f); [a.l('white', 3, 1.6, 0 - i * 4, y, 14 - i * 5, y) for i, y in enumerate((34, 41, 48))] if p.f >= 4 else None
        if p.cast != 1 and g >= 0: crash(a, X, 40, g); g and ramdust(a, X + 16, 60, p.f + 3, n=5); [a.P('white', X + 14 + i * 7 + g * 2, 38, X + 20 + i * 7 + g * 2, 44, X + 14 + i * 7 + g * 2, 50, X + 17 + i * 7 + g * 2, 44, vol=0) for i in range(2)] if g < 4 else None


class Klyk(Boevoy):
    id, name, tier, skill = 'zhelezny_klyk', 'Железный клык', 3, 'Пробивной таран'; size = 1; mat = 'dboar'; dark = 'kwolf'; bristle = 'kwolf'; tusk = 0; ridge = 5; lw = (11, 7); eyes = 'flame'
    look = 'Старый матёрый вепрь в стальной попоне с шипами. Морда открыта: шрам через глаз, рваное ухо, кольцо в носу. Клыки окованы железом, и щит перед ним всё равно что лист бумаги.'
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5; Boevoy.fx(self, a, p)
        if p.cast != 1 and g >= 0:                               # щит раскалывается
            for k in (-1, 1): t = g * 3.4; a.P('blue', X + k * (1 + t), 22 + t, X + k * (13 + t), 24 + t, X + k * (12 + t), 40 + t * 1.3, X + k * (2 + t), 52 + t * 1.5, X + k * (4 + t), 42 + t, X + k * (t - 1), 35 + t, vol=2) if g < 4 else None


# ================================================================== медведи
class Bear(Beast):
    size = .98; scale = 1.04; mat = 'bear'; dark = 'dbear'; pale = 'hbear'; piv = (40, 33); tipxy = (20, -2); lw = (12, 9); feet = (11, 21, 34, 43); top = ((14, 44), (18, 44), (36, 43), (40, 43)); tail0 = (6, 38); legbase = 55; wide = 6; eyes = 'amber'; bounce = .6; ears = 1; hump = 0; hop = .6; roar = -26; nails = 'white'
    def keys(self, ks, way):                                   # удар лапой: привстал и махнул
        T = dict(side=-8, up=-20, down=4)[way]; ks[1].update(tilt=-3); ks[2].update(tilt=T - 8, ha=6, up=(0, 0, .6, 3.4), st=(.2, .2, .2, -1), jaw=.6, dx=-4, lo=1); ks[3].update(tilt=T - 4, up=(0, 0, .8, 3.8), st=(-.4, -.4, .6, 1.2), jaw=1, dy=0)
        y = dict(side=2.2, up=4.6, down=-.2)[way]; ks[4].update(tilt=T, up=(0, 0, .4, y), st=(-.6, -.6, .5, 3), jaw=.9, dx=8, dy=0, claw=1); ks[5].update(tilt=T * .6, up=(0, 0, 0, max(0, y - 2)), st=(-.5, -.5, .4, 2.2), claw=0)
    def spark(self, a, p):
        if getattr(p, 'fang', 0): return Beast.spark(self, a, p)
        x, y = d(p.th); f = p.paw; a.use('fx'); g = 10 if getattr(p, 'claw', 0) else 4; p.muz = q = (f[0] + g, f[1] - 4)      # борозды ложатся перед когтями, а не поверх них
        old = a.mat; a.mat = (1, 0, 0, 1, *q)
        for k in (-1, 0, 1): a.P('white', 5 + k * 6 + 5, -14 + k * 2, 5 + k * 6 + 2, 0, 5 + k * 6 - 6, 12 + k * 2, 5 + k * 6 - 2, 0, vol=0, ink=False)
        burst(a, 5, 0, 14, 'glow', 6, 20, 1.4); a.mat = old
    def foot(self, a, p, i, f, far):
        # Дальнюю лапу затемняет объём, оттенок шерсти не меняется.
        with a.at(*f):
            for x in (.4,3): a.l(self.mat,0,.9,x,-1.4,x+.3,.2)             # пальцы
            for x in (-1,1.8,4.6): a.l(self.nails,2 if far else 3,1.2,x,.6,x+.6,1.5)      # короткие когти у самой земли


class Medved(Bear):
    id, name, tier = 'medved', 'Медведь', 2; size = .92; look = 'Лесной хозяин. Спокоен, пока его не трогают, а лапа у него тяжелее иного молота.'


class Buryy(Bear):
    id, name, tier = 'buryy_velikan', 'Бурый великан', 3; size = 1; scale = 1.15; mat = 'dbear'; dark = 'kwolf'; pale = 'bear'; hump = 2; lw = (14, 10); eyes = 'amber'
    look = 'Старый медведь ростом с избу. На спине мох и молодая ёлка, морда в шрамах. Он даже не заметил, что его ловили.'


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
    def fx(self, a, p): bigroar(a, p, self, 'linen')


class Strazh(Bear):
    id, name, tier, skill = 'medved_strazh', 'Медведь-страж', 4, 'Защитник хозяина'; size = 1; scale = 1.13; mat = 'hbear'; dark = 'bear'; pale = 'gwolf'; nails = 'steel'; eyes = 'amber'; lw = (13, 10)
    look = 'Полный стальной доспех с золотой каймой, синяя попона, на плече щит с медвежьей лапой. Встаёт между хозяином и мечом.'
    def foot(self, a, p, i, f, far):
        # Одинаковые узкие манжеты на передних лапах, пальцы открыты.
        if i == 3 and getattr(p, 'elbow', None):                 # на занесённой лапе манжета лежит поперёк предплечья
            x, y = p.elbow; k = .56; c = (x+(f[0]-x)*k, y+(f[1]-2.6-y)*k); l = math.hypot(f[0]-x, f[1]-2.6-y) or 1; n = (-(f[1]-2.6-y)/l*5, (f[0]-x)/l*5)
            a.L('steel', 5.6, c[0]-n[0], c[1]-n[1], c[0]+n[0], c[1]+n[1], vol=2); o = ((f[0]-x)/l*2, (f[1]-2.6-y)/l*2); a.l('gold', 3, 1.4, c[0]-n[0]-o[0], c[1]-n[1]-o[1], c[0]+n[0]-o[0], c[1]+n[1]-o[1])
        elif i >= 2:
            with a.at(*f):
                a.P('steel',-5,-12,5,-12,5,-6,0,-5,-5,-6,vol=2)
                a.l('gold',3,1.6,-5,-11,5,-11)
                a.l('iron_',2,1.4,-5,-7,0,-6,5,-7)
        super().foot(a,p,i,f,far)
    def fx(self, a, p):
        q = min(1, p.f / 3) if p.f < 8 else .5; [ring(a, 30, 34, 38 * q - i * 2, 34 * q - i * 2, 'blue' if i else 'aqua', 3 + (i == 0), 1.8) for i in range(2)]
        with a.at(30, 28 - 4 * q, 0, .6 + .7 * q): a.P('blue', -13, -15, 0, -19, 13, -15, 12, 4, 0, 17, -12, 4, vol=4); a.l('gold', 3, 2.4, -11, -13, 0, -16.6, 11, -13, 10, 3, 0, 14, -10, 3, -11, -13); pawprint(a, 0, 1, 'gold', 2)
        if p.f in (5, 6): burst(a, 30, 24, 28, 'glow', 10, p.f * 9, 2)


class Shatun(Bear):
    id, name, tier, skill = 'medved_shatun', 'Медведь-шатун', 4, 'Бешенство'; size = 1; scale = 1.09; mat = 'kbear'; dark = 'kwolf'; pale = 'dwolf'; nails = 'ruby'; eyes = 'ruby'; hump = 1; lw = (13, 9); roar = -30
    look = 'Не лёг в спячку и обезумел. Чёрная шерсть клочьями, в спине обломки копий, на шее обрывок цепи, глаза горят. Каждая рана злит его сильнее.'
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


class Los(Elk):
    id, name, tier = 'los', 'Лось', 2; size = .93; horns = .78; look = 'Длинноногий и невозмутимый. Рога пока невелики, но с дороги он не сойдёт.'


class StaryyLos(Elk):
    id, name, tier = 'staryy_los', 'Старый лось', 3; size = 0.93; scale = 1.38; mat = 'delk'; dark = 'kwolf'; pale = 'elk'; horns = 1.04; lw = (9, 5.4)
    look = 'Патриарх чащи. На рогах лишайник и птичье гнездо, грива до колен. Помнит лес ещё саженцами.'


class BoevoyLos(Elk):
    id, name, tier, skill = 'boevoy_los', 'Боевой лось', 3, 'Рога'; size = 0.91; scale = 1.38; mat = 'rwolf'; dark = 'boar'; pale = 'gwolf'; horns = 1; tip_ = 'steel'; sk = 'blow'; far = (1,); land = 5; hoof = 'iron_'
    look = 'Рога окованы сталью, на груди зелёная попона с железным нагрудником. С разбега поднимает на рога латника вместе с конём.'
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 5
        if p.cast != 2 and 2 <= p.f <= 5: ramdust(a, 12, 60, p.f)
        if p.cast != 1 and g >= 0:
            crash(a, X, 36, g, 'glow', 1.1); g < 4 and [a.P('gold', X - 4 + i * 11 + g * 3, 34 - i * 3, X + 6 + i * 11 + g * 3, 42 - i * 3, X - 4 + i * 11 + g * 3, 50 - i * 3, X + i * 11 + g * 3, 42 - i * 3, vol=1) for i in range(3)]; g and ramdust(a, X + 20, 60, p.f, n=6)


# ================================================================== драконы


BITE = ((0, 0), (-.4, .1), (-1, .5), (.5, 1), (1, .1), (.95, .06), (.4, .06), (0, 0))      # (вылет головы, пасть) по кадрам
class Dragon(Beast):
    def strike(self, way, own=True):
        """вблизи дракон только кусает: отвёл голову, бросил её вперёд с раскрытой пастью и сомкнул челюсти. Лапами не бьёт"""
        ks = Beast.strike(self, way, own)
        for k, (l, j) in zip(ks, BITE): k.update(lun=l, jaw=j, hx=0, hy=0, dx=k['dx'] * .7, tilt=k['tilt'] * .4, ha=k['ha'] * .5)
        return ks
    size = .95; scale = 1.2; mat = 'dgreen'; dark = 'hydra'; pale = 'belly'; mem = 'lime'; piv = (43, 23); tipxy = (22, -4); lw = (10, 6.4); feet = (13, 21, 33, 40); top = ((16, 45), (20, 45), (34, 44), (37, 44)); tail0 = (10, 42); eyes = 'amber'; horn = 1; wingsz = .9; crest = 3; roar = -26; nod = 34; legbase = 50; hop = 1; spike = 'antler'; hs = .84
    def foot(self, a, p, i, f, far):
        with a.at(*f): a.S(self.dark if far else self.mat, -4, -5, 1, -5.4, 5.4, -3, 6, .4, -4, .4, vol=1); far or [a.P(self.spike, x - .9, -1.6, x + .9, -1.6, x + 2, 1.2, vol=0) for x in (2, 4.6, 6.6)]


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


def flameball(a, y, r=9, mat='flame'):
    a.S(mat, -r, y + r, -r * .7, y + r * 2.2, 0, y + r * 3.4, r * .7, y + r * 2.2, r, y + r, 0, y, vol=0, ink=False); a.E(mat, 0, y + r, r * .8, r * .8, vol=0, ink=False, lift=1); a.E('white', 0, y + r, r * .4, r * .4, vol=0, ink=False, lift=2)


class Ognennyy(Dragon):
    id, name, tier, skill = 'ognennyy_drakon', 'Огненный дракон', 4, 'Огненное дыхание'; size = .88; scale = 1.48; mat = 'dred'; dark = 'dbear'; mem = 'ember'; pale = 'amber'; horn = 1.1; wingsz = 1; crest = 5; eyes = 'glow'; spike = 'coal'; sk = 'shot'; far = (2,); smear = 'flame'; alen = 15; lw = (12, 8)
    look = 'Грива из живого огня, в трещинах чешуи светится лава. Дышит так, что поле горит ещё два хода.'
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 7
        if p.cast != 2 and 5 <= p.f <= 7:                     # струя из пасти
            with a.at(*p.hand, p.th): [a.S('flame', -w, -r - w, 0, -r - w * 2.4, w, -r - w, 0, -r + w, vol=0, ink=False, lift=(i + p.f) % 3 - 1) for i, (r, w) in enumerate(((4, 3), (10, 5), (18, 7), (27, 9)))]
        send(a, p, self, lambda a, y: flameball(a, y, 11), 38)
        if p.cast != 1 and f >= 0: boomfire(a, X, 38, 1, f); [blaze(a, X + x, y, .75, p.f + i, 4) for i, (x, y) in enumerate(((-15, 58), (14, 59), (0, 63)))]


class Ledyanoy(Dragon):
    id, name, tier, skill = 'ledyanoy_drakon', 'Ледяной дракон', 4, 'Ледяное дыхание'; size = 0.875; scale = 1.5; mat = 'dblue'; dark = 'navy'; mem = 'ice'; pale = 'white'; horn = 1.1; wingsz = 1; crest = 6; eyes = 'aqua'; spike = 'ice'; sk = 'shot'; far = (2,); smear = 'ice'; alen = 24; lw = (12, 8)
    look = 'Рога, гребень и перепонки изо льда. Там, где он выдохнул, трава звенит и ломается.'
    def fx(self, a, p):
        X = bows.tx(self); f = p.f - 7
        if p.cast != 2 and 5 <= p.f <= 7:
            with a.at(*p.hand, p.th): [a.P('ice', -w, -r, 0, -r - 9, w, -r, 0, -r + 3, vol=0, ink=False, lift=(i + p.f) % 3 - 1) for i, (r, w) in enumerate(((3, 2), (9, 3.6), (16, 4.6), (24, 5.6)))]; [a.star(k * 7, -12 - i * 7, 'white', 1) for i, k in enumerate((-1, 1, -1))]
        send(a, p, self, lambda a, y: (shard(a, y, 26, 6), shard(a, y + 8, 18, 9), a.l('white', 4, 2, 0, y + 6, 0, y + 24)), 26)


# ================================================================== гидры
M.update(nhyd=ramp('0a1c24', '143640', '235c5c', '449078', '9adcb0'), nhyd2=ramp('08141e', '102a36', '1a4450', '2f6a68', '5c9c8c'), nbel=ramp('4a2e24', '7e5834', 'b88c50', 'e2c27c', 'fbeebc'), nfin=ramp('2c0a18', '64142a', 'aa2c34', 'e0603c', 'ffb070'),
         nold=ramp('14160e', '2c2e1c', '56562e', '8c8848', 'ccc684'), nold2=ramp('0e120e', '20261a', '3a4026', '605f38', '8e8a5a'), nmoss=ramp('0e2016', '1c3c22', '35662c', '64984a', 'a6cc78'), nrust=ramp('220e10', '4a2018', '7e3c22', 'b86a34', 'eaa862'),
         nven=ramp('180c26', '341a48', '5e3078', '8e54a6', 'cc98d8'), nven2=ramp('100a1e', '241434', '402254', '643c78', '906aa0'), nvbel=ramp('1c2a1a', '3c5626', '6c8e34', 'a4c452', 'e4f49c'))
HYDRA = ((0, 0), (-.35, .1), (-.8, .5), (.55, 1), (1, .12), (.96, .1), (.4, .08), (0, 0))      # (вылет шеи, пасть) по кадрам
class Gidra(Beast):
    def strike(self, way, who=(-1,)):
        """бьёт одна голова, передняя: отошла назад, вылетела с раскрытой пастью и сомкнула зубы. Остальные только следят"""
        ks = Beast.strike(self, way)
        for k, (l, j) in zip(ks, HYDRA): k.update(who=who, lun=l, jaw=j, dx=k['dx'] * .5, tilt=k['tilt'] * .5, ha=k['ha'] * .3)
        return ks
    def second(self):
        """другие головы: сверху разом бьют две дальние (у трёхголовой одна), передняя прикрывает"""
        ks = self.strike('side', (-2, -3) if len(self.heads) > 3 else (-2,))
        for k in ks: k['ha'] -= 4
        return ks
    """три шеи растут из одной груди. Передняя рисуется поверх туловища, остальные раньше него, поэтому их низ спрятан за спиной"""
    id, name, tier = 'gidra', 'Гидра', 3; size = .765; scale = 1.6; mat = 'nhyd'; dark = 'nhyd2'; pale = 'nbel'; fin = 'nfin'; eyes = 'amber'; lw = (15, 10); feet = (12, 20, 32, 41); top = ((14, 46), (18, 47), (33, 45), (37, 46)); piv = (35, 37); tipxy = (30, -9); tail0 = (9, 46); hop = 0; bounce = .5; wide = 5; legbase = 57; roar = -8
    look = 'Три шеи растут из одной груди, толстые, как брёвна. По хребту алый гребень, на брюхе костяные щитки, рога загнуты назад.'
    # шеи от дальней к передней: (низ, изгиб, голова, размер); наклон голов; какие темнее; насколько приоткрыта пасть у задних
    heads = (((-11, 0), (-8, -18), (-23, -29), .86), ((-3, 0), (9, -20), (1, -42), .94), ((5, 3), (20, -6), (13, -18), 1.04)); look_ = (-8, -2, 6); far_ = (0,); gape = (.3, .16, .2, .1)
    def deco(self, a, p, i): pass
    horn = 1
    nest = ((17, 9, .8, ((25, 27), (15, 19))), (33, 0, .84, ((34, 21), (28, 9))), (54, 16, .92, ((47, 28), (47, 21)))); roots = ((29, 37), (37, 36))      # головы от дальней к передней: место, размер, изгиб шеи
    def skin(self, a, B): pass
    def trunk(self, a, p):
        m = self.mat; b = [(8, 41), (14, 34), (21, 30), (28, 28)]
        for (x, y), h in zip(b, (6, 9, 11, 10)): a.P(self.fin, x - 4, y + 4, x + 4, y + 2, x - 4.6, y - h, vol=2)
        a.S(m, 4, 52, 5, 43, 12, 35, 23, 30, 36, 28, 46, 33, 49, 42, 46, 52, 37, 57, 14, 57, vol=6)
        a.S(self.pale, 44, 32, 49, 39, 48.4, 47, 44, 54, 36, 57, 29, 56.6, 35, 51, 39, 43, 39.6, 34, vol=3, ink=False)
    def over(self, a, p):
        m = self.mat
        for x0, y0, x1, y1 in ((42, 36.6, 48.4, 37.4), (43, 40.4, 48.6, 41.2)): a.l(self.pale, 0, 1.3, x0, y0, (x0 + x1) / 2, y0 + 1.6, x1, y1)
        for x, y in ((13, 41), (18, 37), (24, 34.6), (12, 47), (22, 41), (29, 38), (28, 45)): a.l(m, 4, 1.3, x - 1.6, y + .8, x, y - .6, x + 1.8, y + .6); a.l(m, 1, 1.1, x - 1.4, y + 2.4, x + 1.8, y + 2.2)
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


class StarayaGidra(Gidra):
    id, name, tier = 'staraya_gidra', 'Старая гидра', 4; tall = True; size = .745; scale = 1.82; mat = 'nold'; dark = 'nold2'; pale = 'dgold'; fin = 'nrust'; eyes = 'flame'; lw = (16, 11)
    look = 'Пять голов, спина поросла мхом и ракушками, морды в шрамах. На месте одной срубленной головы когда-то выросли две.'
    heads = (((-14, 1), (-13, -16), (-30, -24), .7), ((-9, 0), (-4, -22), (-20, -41), .76), ((-3, -1), (13, -26), (1, -54), .8), ((1, 0), (17, -20), (14, -36), .82), ((5, 3), (20, -4), (14, -14), 1)); look_ = (-10, -8, -2, 2, 8); far_ = (0, 2)
    def over(self, a, p):
        Gidra.over(self, a, p); a.S('nmoss', 7, 42, 13, 35, 23, 30, 33, 28.6, 29, 33, 31, 37, 25, 35, 22, 41, 18, 38, 14, 45, 11, 41, vol=2)
        [(a.E('linen', x, y, 2.2, 1.9, vol=1), a.l('snout', 1, 1, x - 1, y - 1, x, y + 1.4)) for x, y in ((12, 50), (18, 52), (15, 46.6))]
    nest = ((7, 18, .7, ((21, 31), (8, 27))), (17, 3, .74, ((25, 24), (14, 13))), (33, -8, .76, ((32, 18), (27, 4))), (51, -5, .76, ((40, 21), (44, 5))), (57, 18, .88, ((48, 29), (49, 23)))); roots = ((24, 38), (29, 36), (35, 35), (39, 36))
    def skin(self, a, B):
        for x, y, r in ((16, 41, 3), (25, 37, 4), (33, 37, 2.6)): a.S('nmoss', *[v for i in range(8) for v in B(x + (r + i % 2) * math.cos(i * .785), y + (r * .8 + i % 2 * 1.2) * math.sin(i * .785))[:2]], vol=2, ink=False)
    def deco(self, a, p, i): return i in (0, 2) and a.S('nmoss', -5, -4, -3, -8, 2, -8.4, 0, -6, -3, -3, vol=1, ink=False) or i == 4 and a.l('nbel', 4, 1.3, 1, -7.6, 3, .6)
    def deco_(self, a, p, i): i in (1, 4) and a.l('nbel', 4, 1.4, 9, -7.6, 12.4, -1.6); i in (0, 2, 3) and a.S('nmoss', -6, -4, -3, -9, 3, -9.4, 0, -6, -3, -3, vol=1); i == 4 and [a.P('antler', x - 1.2, 4.4, x + 1.4, 4, x - 1, 9, vol=1) for x in (2, 5.4)]


class YadGidra(Gidra):
    id, name, tier, skill = 'yadovitaya_gidra', 'Ядовитая гидра', 4, 'Три головы'; size = .765; scale = 1.72; mat = 'nven'; dark = 'nven2'; pale = 'nvbel'; fin = 'slime'; eyes = 'lime'; lw = (16, 11); far = (1,); land = 4; smear = 'slime'
    look = 'Лиловая чешуя, под челюстями раздутые ядовитые мешки, с клыков капает зелёный яд. Кусает сразу троих, и каждому хватает.'
    def over(self, a, p): Gidra.over(self, a, p); [a.E('slime', x, y, r, r, vol=1, lift=0) for x, y, r in ((14, 43, 2.8), (21, 39, 3.4), (17, 50, 2.4), (28, 44, 2.6), (25, 50, 2))]
    def skin(self, a, B): [a.E('slime', *B(x, y)[:2], r, r, vol=1) for x, y, r in ((19, 40, 2.4), (25, 37, 3), (30, 41, 2))]
    def deco(self, a, p, i): a.E('slime', -1, 7.4, 3.6, 3.2, vol=1); t = (p.t + i / 3) % 1; a.E('slime', 14, 6 + 9 * t, 1.3 * (1 - t) + .6, 1.9 * (1 - t) + .6, vol=0, ink=False, lift=1)
    def deco_(self, a, p, i): a.E('slime', 2.6, 7, 4.6, 4, vol=2); a.E('white', 1.4, 5.6, 1, .8, vol=0, ink=False); t = (p.t + i / 3) % 1; a.E('slime', 16.4, 3.4 + 8 * t, 1.7 * (1 - t) + .5, 2.2 * (1 - t) + .5, vol=0, ink=False, lift=1)
    def act(self, way='side'):
        ks = self.strike('side', (-1, -2, -3)); out = []      # «Три головы»: кусают все три
        for i, j in enumerate((0, 1, 2, 3, 4, 4, 5, 5, 6, 7)): k = dict(ks[j]); k.update(pose='skill', f=i, t=i / 9, dy=0, bite=0, k=1 if i < 8 else .4); out.append(k)
        return out
    def fx(self, a, p):
        X = bows.tx(self); g = p.f - 4
        if p.cast != 1 and g >= 0:
            jaws(a, X, 38, min(1, (g + 1) / 2), 'slime', 1.1, 'vhydra')
            for i in range(9): t = (g + i % 3 * .6) / 5; 0 < t < 1 and a.E('slime', X + (i - 4) * 6 * (1 + t * .5), 40 + 22 * t * t - 9 * t + i % 2 * 3, 3 * (1 - t) + 1, 3 * (1 - t) + 1, vol=1, ink=False, lift=1)
            g >= 1 and a.S('slime', X - 5 * min(5, g + 1), 62, X, 57, X + 5 * min(5, g + 1), 62, X, 67, vol=1, ink=False)


# ================================================================== сборка
ALL = [Volk, Materyy, Staryy, Lovchiy, Volkodav, Lyutyy, Vozhak, Belyy, Kaban, Sekach, Boevoy, Klyk, Medved, Buryy, BoevoyM, Strazh, Shatun, Los, StaryyLos, BoevoyLos, Molodoy, Vzroslyy, Ognennyy, Ledyanoy, Gidra, StarayaGidra, YadGidra]
# Рисуем сразу в полный рост: раньше маленький рисунок растягивали в 1,1–1,8 раза, и пиксели выходили рваными. bulk — прежний рост, по нему игра решает, кто крупный
BOOST = dict(staryy_los=.93, boevoy_los=.97, gidra=.97, staraya_gidra=.885, yadovitaya_gidra=.9, molodoy_drakon=1.06, vzroslyy_drakon=1.06, ognennyy_drakon=1.06, ledyanoy_drakon=1.05)
for _U in ALL: _U.bulk = _U.scale; _U.size = round(_U.size * _U.scale * BOOST.get(_U.id, .95 if issubclass(_U, Wolf) else .97 if issubclass(_U, Boar) else .99), 3); _U.scale = 1
LINES = [['Волки', 'volk materyy_volk staryy_volk lovchiy_volk volkodav lyutyy_volk vozhak belyy_vozhak'], ['Кабаны', 'kaban sekach boevoy_kaban zhelezny_klyk'], ['Медведи', 'medved buryy_velikan boevoy_medved medved_strazh medved_shatun'],
         ['Лоси', 'los staryy_los boevoy_los'], ['Драконы', 'molodoy_drakon vzroslyy_drakon ognennyy_drakon ledyanoy_drakon'], ['Гидры', 'gidra staraya_gidra yadovitaya_gidra']]
PARENT = dict(materyy_volk='volk', staryy_volk='materyy_volk', lovchiy_volk='volk', volkodav='lovchiy_volk', lyutyy_volk='lovchiy_volk', vozhak='volk', belyy_vozhak='vozhak', sekach='kaban', boevoy_kaban='kaban', zhelezny_klyk='boevoy_kaban', buryy_velikan='medved', boevoy_medved='medved',
              medved_strazh='boevoy_medved', medved_shatun='boevoy_medved', staryy_los='los', boevoy_los='los', vzroslyy_drakon='molodoy_drakon', ognennyy_drakon='molodoy_drakon', ledyanoy_drakon='molodoy_drakon', staraya_gidra='gidra', yadovitaya_gidra='gidra')
TITLE, START = 'Приручённые звери', 'volk'
