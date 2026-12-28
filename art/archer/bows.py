"""Скелет стрелка: лук и арбалет. Основа (позы, руки, светотень) общая с art/merchant.
Местные оси оружия: -y вперёд, на цель; плечи лука идут по x."""
import math, sys
from pathlib import Path
from types import SimpleNamespace as NS
sys.path.insert(0, str(Path(__file__).resolve().parent.parent / 'merchant'))
import rig
from rig import SH, SO, lerp, arm, idle, death, turn
from kit import Art, d, ramp, M, INK, N, OX, OY

M['olive'] = ramp('1e2426', '3a4030', '666a3c', '94965a', 'c8c88a')

HIT = 4                      # кадр выстрела: стрела уже летит
SHOT = 5                     # кадр выстрела в умении
DIRS = dict(side=90, up=30, down=150, upl=-30, downl=210, up2=60, down2=120, up3=2, down3=178)   # ровно по рядам гексов; upl и downl — в левые клетки, не разворачиваясь
SHIFT = dict(side=(0, 0), up=(3, -27), down=(2, 4), upl=(-9, -27), downl=(-9, 4), up2=(3, -13), down2=(2, 2), up3=(-1, -29), down3=(-4, 5))      # вверх лук поднят над головой, вниз опущен
rest = rig.rest
LAND = 7                     # кадр умения, на котором стрела попадает в далёкую цель


def tx(u, n=0):
    """x середины n-й цели дальнего умения: u.far — через сколько клеток стоят цели"""
    return 30 + 62 * u.far[n] / u.size / getattr(u, 'scale', 1)      # великан нарисован мельче, чем показан, поэтому клетки в его рисунке ближе


def mix(a, b, t):
    o = rig.mix(a, b, t)
    o['draw'] = lerp(a.get('draw', 0), b.get('draw', 0), t)
    return o


def walk(u):
    out = rig.walk(u)
    for k in out: k['wa'] = u.wa + (k['wa'] - u.wa) * (.5 if u.kind == 'bow' else 1)      # лук почти не качается
    return out


def hurt(u):
    out = rig.hurt(u)
    for k in out: k['wa'] = u.wa + (k['wa'] - u.wa) * (.35 if u.kind == 'bow' else 1)
    return out


def bow_arm(a, u, h, stretch=0):
    """рука с луком: локоть свисает вниз, а при стрельбе вверх и вниз отходит наружу, никогда не встаёт выше плеча"""
    dx, dy = h[0] - SH[0], h[1] - SH[1]; q = math.hypot(dx, dy) or 1
    side = 1 if (dx - .6 * dy) / q >= 0 else -1
    k = math.sqrt(max(0, 81 - q * q / 4)) * (.5 - .32 * stretch)
    e = ((SH[0] + h[0]) / 2 - dy / q * k * side, (SH[1] + h[1]) / 2 + dx / q * k * side)
    sl = getattr(u, 'sleeve_r', u.sleeve); w = u.aw
    a.L(sl, w, *SH, *e, vol=2); a.L(sl, w - 1, *e, *h, vol=2)
    if u.cuff:
        ux, uy = h[0] - e[0], h[1] - e[1]; q = math.hypot(ux, uy) or 1; ux, uy = ux / q, uy / q
        c = (h[0] - ux * 2.6, h[1] - uy * 2.6); hw = w * .5
        a.L(u.cuff, 2.6, c[0] - uy * hw, c[1] + ux * hw, c[0] + uy * hw, c[1] - ux * hw, vol=1)


# ------------------------------------------------------------------ лук
def bow_keys(u, th, sh=(0, 0)):
    r = rest(u); fx, fy = d(th); q = u.reach
    def pose(rr, draw, hold=True, **kw):
        o = dict(r); o.update(hand=(SH[0] - 3 + sh[0] + fx * rr, SH[1] + 3 + sh[1] + fy * rr), wa=th, hang=th, pose='attack', draw=draw, hold=hold, nock=hold); o.update(kw); return o
    w0 = mix(r, pose(q, 0), .45); w0.update(off=(15, 25), hold=False, nock=False, bob=1)                       # рука в колчан
    w1 = pose(q - 1, .12, lean=-1 * fx, bob=1)
    w2 = pose(q, .6, lean=-3 * fx, dx=-1 * fx, bob=1.2)
    w3 = pose(q + 1, 1, lean=-5 * fx, dx=-2 * fx, bob=1.5, charge=.6)
    a = u.hand_free(th)
    hit = pose(q + 2, 0, False, lean=2 * fx, dx=1 * fx, dy=1 * max(0, fy), off=a, vib=2, mouth=1, shot=1)
    fol = pose(q + 1, 0, False, lean=1 * fx, off=(a[0] + 1, a[1] + 2), vib=-1.4)
    r2 = mix(fol, r, .55)
    return [w0, w1, w2, w3, hit, fol, r2, r]


# ------------------------------------------------------------------ арбалет
def xbow_keys(u, th, sh=(0, 0)):
    r = rest(u); fx, fy = d(th)
    def pose(rr, draw, **kw):
        o = dict(r); o.update(hand=(SH[0] - 6 + sh[0] + fx * rr, SH[1] + 2 + sh[1] + fy * rr), wa=th, hang=th, pose='attack', draw=draw, hold=True, bolt=draw > .9); o.update(kw); return o
    aim = pose(8, 1, lean=1 * fx, bob=.6)
    a2 = pose(9, 1, lean=2 * fx, dx=1 * fx, bob=1)
    a3 = pose(9, 1, lean=2 * fx, dx=1 * fx, bob=1.4, charge=.7)
    hit = pose(4, 0, lean=-6 * fx, dx=-3 * fx, bob=1, mouth=1, shot=1, vib=1.5)
    fol = pose(6, 0, lean=-3 * fx, dx=-2 * fx, bob=1, vib=-1)
    k1 = dict(r); k1.update(wa=r['wa'] + 14, draw=.15, bolt=False, pull=True, lean=5, bob=2, pose='attack')          # натягивает тетиву
    k2 = dict(r); k2.update(wa=r['wa'] + 6, draw=1, bolt=True, pull=True, bob=1, pose='attack')
    return [mix(r, aim, .6) | dict(draw=1), a2, a3, a3 | dict(wa=th - 1), hit, fol, k1, k2]


def attack(u, way):
    th = DIRS[way]
    sh = SHIFT[way]
    if u.kind == 'xbow' and way == 'up2': sh = (5, -9)
    if u.kind == 'xbow' and way in ('up', 'upl'): sh = (8 if way == 'up' else -5, -20)
    ks = (xbow_keys if u.kind == 'xbow' else bow_keys)(u, th, sh)
    for i, k in enumerate(ks):
        k['th'] = th; k['t'] = i / 7; k['f'] = i
        if way == 'upl' and i == 6: rig.clear(u, k)
        k['away'] = way in ('up', 'upl', 'up3') and 1 <= i <= 5                 # руки подняты: сами руки за головой, кисти, лук и стрела перед ней
        if k['away']: k['headx'] = -2 if way == 'up' else 2; k['bob'] += 1.5
        k['stride'] = [0, .3, .5, .6, .6, .5, .2, 0][i] * abs(d(th)[0])
    return ks


def skill(u, way='side'):
    """10 кадров. sk='shot': прицел, вспышка, выстрел на кадре 5; иначе жест, как у Купца"""
    if u.sk == 'kneel':                                             # опускается на колено, вкладывает болт и замирает, глядя в прицел
        ks = attack(u, 'side'); out = []
        for i, (j, b, l) in enumerate(((7, 1, 0), (6, 5, 4), (1, 9, 3), (2, 10, 3), (2, 10.4, 3), (2, 10.2, 3), (2, 10.4, 3), (2, 10.2, 3), (1, 5, 2), (7, 0, 0))):
            k = dict(ks[j]); k.update(pose='skill', f=i, t=i / 9, k=1 if 2 <= i <= 7 else .4, shot=0, charge=0, bob=b, lean=l, stride=.95 if 1 < i < 8 else .3, sway=.4 * math.sin(i * .9)); out.append(k)
        return out
    if u.sk != 'shot':
        out = rig.skill(u)
        return out
    ks = attack(u, way); out = []
    for i, j in enumerate((0, 1, 2, 3, 3, 4, 5, 5, 6, 7) if u.kind != 'xbow' else (0, 1, 2, 3, 3, 4, 5, 5, 6, 7)):
        k = dict(ks[j]); k.update(pose='skill', f=i, t=i / 9, k=1 if 2 <= i <= 7 else .4, shot=0)
        k['charge'] = min(1, i / 4) if i < 5 else 0
        if i == 4: k['bob'] += .5
        k['sway'] = math.sin(i * .9)
        if u.far and i >= 5: k['lean'] = 0; k['aim'] = (ks[HIT]['hand'], DIRS[way])      # стрела и след летят по одной прямой, рука их не уводит
        out.append(k)
    return out


POSES = dict(idle=idle, walk=walk, skill=skill, hurt=hurt, death=death)


# ------------------------------------------------------------------ кадр
def frame(u, p, arrows=True, view=0):
    """view сдвигает окно кадра вправо: view=N даёт вторую половину широкого кадра с далёкой целью"""
    p = NS(**p)
    for k, v in dict(f=0, th=90, k=0, draw=u.rest_draw, hold=False, nock=False, bolt=u.rest_draw > .9, vib=0, shot=0, pull=False, away=False).items():
        if not hasattr(p, k): setattr(p, k, v)
    if p.hang is None: p.hang = 180
    if u.kind == 'xbow':
        x, y = d(p.wa); g = u.fore
        if p.pull: p.off = (p.hand[0] + x * (g - 6 - 5 * p.draw), p.hand[1] + y * (g - 6 - 5 * p.draw))
        elif p.pose != 'hurt' and not p.fall and not (p.pose == 'skill' and u.sk != 'shot'): p.off = (p.hand[0] + x * g, p.hand[1] + y * g)
    elif p.hold:
        x, y = d(p.wa); g = u.bd + u.pull * p.draw; p.off = (p.hand[0] - x * g, p.hand[1] - y * g)
    a = Art(); a.layers.clear(); a.order.clear()
    for n in ('fxback', 'wback', 'back', 'legs', 'body', 'wmid', 'head', 'off', 'arm', 'weapon', 'hand', 'fx'):
        a.use(n)
    p.u = u; fall = p.fall; sc = u.size
    with a.at(-view, 0), a.at(30 + p.dx * .6 + 9 * fall, 60 + p.dy - 13 * min(1, fall), -88 * fall):
        with a.at(-30, -60), a.at(30, 60, 0, sc * getattr(p, 'sq', 1), sc), a.at(-30, -60):
            a.use('legs'); u.legs(a, p)
            with a.at(30 + p.dx * .4, 47 + p.bob, p.lean * .8), a.at(-30, -47):
                a.use('back'); u.back(a, p)
                a.use('body'); u.body(a, p)
                a.use('head')
                with a.at(31 + p.headx, 33 + p.bob * .25, -p.lean * .35 + (6 if p.hurt else 0)), a.at(-31, -33):
                    u.head(a, p)
                a.use('wmid' if p.away else 'off'); arm(a, u, SO, p.off, 1, u.aw); a.use('off')
                with a.at(*p.off, p.oa): u.offhand(a, p)
                a.use('wmid' if p.away else 'arm'); bow_arm(a, u, p.hand, 1 if p.hold or p.shot else 0) if u.kind == 'bow' else arm(a, u, SH, p.hand, -1, u.aw)
                if not p.drop:
                    a.use('weapon')
                    with a.at(*p.hand, p.wa): u.weapon(a, p)
                a.use('hand')
                with a.at(*p.hand, p.wa): u.hand_ = a.tr(0, 0); u.fist(a, p)
                a.use('fx')
                if p.pose == 'skill' and (p.f < 9 or u.far) or getattr(p, 'snake_', 0): u.fx(a, p)
                elif p.shot:
                    flash(a, u, p)
                    if arrows:
                        with a.at(*p.hand, p.wa): u.arrow(a, -u.muzzle - u.alen - 3)
    if p.drop:
        a.use('weapon'); q = p.drop
        with a.at(46 + 4 * q, 42 + 15 * q - 14 * math.sin(math.pi * min(1, q)), u.wa + (90 - u.wa % 180) * q * (1 if u.kind == 'xbow' else 0) + (178 - u.wa) * q * (u.kind != 'xbow'), sc):
            u.weapon(a, NS(**{**p.__dict__, 'draw': 0, 'nock': False, 'bolt': False}))
        if q > .5:                                             # рассыпались стрелы
            a.use('fx')
            for i in range(2 + u.tier // 2):
                with a.at(12 + i * 13, 62 - i % 2 * 3, 80 + i * 13 - 30 * (i % 2)): u.arrow(a, 5)
    a.use('fxback')
    if fall < .1 and not view:
        u.aura(a, p)
    return a


def flash(a, u, p):
    """хлопок тетивы у оружия"""
    x, y = d(p.th); m = u.muzzle
    bx, by = p.hand[0] + x * m, p.hand[1] + y * m
    for o in (-5, 0, 5):
        ox, oy = -y * o, x * o; l0 = 7 if o else 3
        a.l(u.smear, 3 if o else 4, 1.2, bx + ox, by + oy, bx + ox + x * l0, by + oy + y * l0)


def muzzle(u, way):
    """откуда летит стрела в кадре после выстрела, в пикселях от точки ног"""
    p = attack(u, way)[HIT]; x, y = d(p['th']); m = u.muzzle + u.alen + 3
    return [round((p['hand'][0] + x * m - 30) * u.size + p['dx']), round((p['hand'][1] + y * m - 60) * u.size + p['dy'])]
