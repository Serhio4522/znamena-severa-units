"""Критические удары ветки Пастуха (и ловцов): у каждого своя атака всем телом. MOVES: id -> (функция поз, кадр удара), до 10 кадров, 12 в секунду.
Кадр 2 — вершина замаха, на нём боец замирает. Эффекты у цели — LIST в scripts/crit.gd игры, замах подобран к ним.

Поза та же, что в folk.py (hand, wa, off, lean, bob, dx, dy, mouth, away, behind, orb, loose, whip, mir, rear, tilt, spin), и ещё, только для крита:
  feet    ((x, y, наклон), (x, y, наклон)) — куда стоят ступни: выпад, колено, прыжок, пинок. Без него ноги обычные
  w2      функция(a, p, u) вместо обычного оружия: праща и шест под любым углом, кнут над головой
  steed   dict(flip, legs, stand) — конь развёрнут, ноги коня вразлёт или на дыбах, всадник стоит в стременах
  petp    (x, y, взмах, крик) — питомец не на плече; nopet — его уже нет
  off2    в левой руке второй бумеранг
  arcs    [(цвет, x, y, R, от, до, толщина)] — след удара
  extra   функция(a, p, u) поверх всего
Как это рисуется, написано ниже, в «обвязке»: folk.py и trappers.py для этого не менялись. start(u) — откуда вылетает снаряд, bare(u) — те же позы без питомца."""
import math
import engine, rig, folk, trappers, bows
from kit import d, M, OX, OY
from engine import NS
from units import ring

# ================================================================ обвязка
_legs, _horse, _pet = folk.legs, folk.horse, folk.pet


def legs(a, p, mat, boot, wide=6, w=7, cuff=None, trim=None):
    """ноги с заданными ступнями: колено гнётся вперёд"""
    F = getattr(p, 'feet', None)
    if not F: return _legs(a, p, mat, boot, wide, w, cuff, trim)
    for k, (x, y, q) in zip((-1, 1), F):
        hx, hy = 30 + k * (wide - 1), 46 + p.bob; u, v = d(q); ax, ay = x + 2 * u, y - 2; L = 7.4; D = math.hypot(ax - hx, ay - hy) or 1
        z = math.sqrt(max(0, L * L - D * D / 4)); kx, ky = (hx + ax) / 2 + (ay - hy) / D * z, (hy + ay) / 2 - (ax - hx) / D * z
        a.L(mat, w, hx, hy, kx, ky, ax, ay)
        with a.at(x, y, q):
            a.S(boot, -4, -5, 3, -5, 4, -2, 8, -1, 8.5, 2, -4, 2); a.l(boot, 0, 1, -3, 1.5, 8, 1.5)
            if cuff: a.R(cuff, -4.5, -7, 8.5, 3, vol=1)


GALLOP = dict(out=(((8, 50), (-2, 54)), ((14, 51), (6, 57)), ((52, 50), (63, 51)), ((55, 47), (67, 45))),      # ноги вразлёт: колено и копыто, две задние, две передние
              tuck=(((16, 52), (22, 57)), ((22, 53), (29, 58)), ((40, 53), (34, 57)), ((47, 52), (41, 56))),
              rear=(((14, 52), (12, 58)), ((22, 53), (21, 58)), ((52, 45), (47, 53)), ((58, 41), (56, 50))),
              kick=(((14, 52), (12, 58)), ((22, 53), (21, 58)), ((55, 42), (66, 44)), ((57, 36), (69, 34))))


def horse(a, p, m, mane, cloth):
    S = getattr(p, 'steed', None)
    if not S: return _horse(a, p, m, mane, cloth)
    with a.at(60 if S.get('flip') else 0, 0, 0, -1 if S.get('flip') else 1, 1):
        pose = GALLOP.get(S.get('legs'))
        if not pose: _horse(a, NS(**{**p.__dict__, 'bob': S.get('bob', 0)}), m, mane, cloth)
        else:
            y = 40 + S.get('bob', 0) * .4
            for (kx, ky), (fx, fy) in (pose[0], pose[2], pose[1], pose[3]):
                hx = 14 if fx < 31 and kx < 31 else 46; a.L(m, 5, hx, y + 5, kx, ky, vol=1); a.L(m, 4.4, kx, ky, fx, fy, vol=1)
                q = math.degrees(math.atan2(fx - kx, fy - ky)) * -1
                with a.at(fx, fy, q): a.S(mane, -3, -1, 3, -1, 4, 3, -3, 3, vol=1)
            up = a.layers['legs'].copy(); a.img[:] = 0; _horse(a, NS(**{**p.__dict__, 'bob': S.get('bob', 0), 'pose': 'attack', 'stride': 0}), m, mane, cloth)      # тело, шея и голова как у обычного коня, прямые ноги стираем
            top = a.img.copy(); a.img[:] = 0
            cut = a._poly([(-30, y + 9.4), (100, y + 9.4), (100, 110), (-30, 110)]) & ~a._poly([(-12, y - 20), (9, y - 20), (9, y + 20), (-12, y + 20)]); top[cut] = 0
            a.img[:] = up; on = top[..., 3] > 0; a.img[on] = top[on]
    if S.get('stand'):                                           # всадник встал в стременах: видны его ноги
        n = S['stand']; mat = p.u.leg
        for x in (24, 37): a.L(mat, 5.6, x + 2, 44 - n * .8, x, 50, vol=2); a.S(p.u.boot, x - 3.4, 47, x + 3, 47, x + 7, 52, x + 6, 54, x - 3.4, 54, vol=2)


def pet(a, u, p):
    if getattr(p, 'nopet', 0): return
    Q = getattr(p, 'petp', None)
    if not Q: return _pet(a, u, p)
    x, y, w, cry = Q; mat = a.mat; a.mat = p.base; a.use('off')
    with a.at(x, y):
        if u.pet == 'hawk': folk.hawk(a, w, 1, cry=cry, m=u.bird)
        else: folk.drakelet(a, p, w, 1, roar=.8 * cry)
    if u.circle: folk.circling(a, u, p)
    a.mat = mat


folk.legs, folk.horse, folk.pet, trappers.legs = legs, horse, pet, legs


def wrap(C, name, f):
    old = C.__dict__.get(name) or getattr(C, name); setattr(C, name, lambda self, a, p, *z, **k: f(old, self, a, p, *z, **k))


def weapon(old, u, a, p):
    if getattr(p, 'w2', None): p.w2(a, p, u)
    else: old(u, a, p)
def fist(old, u, a, p):
    u.at_ = a.tr(0, 0); old(u, a, p)                             # где кисть на картинке: по ней start считает вылет снаряда
def offhand(old, u, a, p):
    if getattr(p, 'off2', 0): type(u).wp(a); u.palm(a)
    else: old(u, a, p)
def body(old, u, a, p):
    old(u, a, p)
    if getattr(p, 'rear', 0) and not u.cloak: m = u.main; a.S(m, 18.6, 34, 26, 31.6, 36, 31.6, 43, 34, 43, 41, 41, 47, 30, 48.6, 19.6, 47, vol=3); a.l(m, 1, 1.4, 31, 35, 31, 46); a.L('leath', 3.2, 19.6, 47, 41, 47, vol=1)      # спина без застёжек
def aura(old, u, a, p):
    old(u, a, p); arcs = getattr(p, 'arcs', None); ex = getattr(p, 'extra', None)
    if not arcs and not ex: return
    with a.at(30 + p.dx * .6, 60 + p.dy, 0, u.size), a.at(-30, -60):
        for m, x, y, R, q0, q1, w, *back in arcs or ():
            a.use('fxback' if back else 'smear'); o, inn = [], []
            for i in range(19): t = i / 18; c, s = d(q0 + (q1 - q0) * t); r = R - w * t ** 1.5; o += [x + c * R, y + s * R]; inn = [x + c * r, y + s * r] + inn
            a.flat(m, 3, *o, *inn); a.l(m, 4, 1.6, *o[12:])
        if ex: a.use('fx'); ex(a, p, u)
for C_ in (folk.Folk, trappers.Lovets):
    wrap(C_, 'fist', fist); wrap(C_, 'aura', aura); wrap(C_, 'weapon', weapon)
wrap(trappers.Zhelezny, 'weapon', weapon); wrap(folk.Folk, 'offhand', offhand); wrap(folk.Folk, 'body', body)


def poses(u): return [dict(k) for k in MOVES[u.id][0](u)]
def bare(u): return [dict(k, nopet=1) for k in poses(u)]
def perch(u): return [[round((q[0] - 30) * getattr(u, 'scale', 1)), round((q[1] - 60) * getattr(u, 'scale', 1))] for q in (k.get('petp') for k in (poses(u) if u.id in MOVES else engine.poses(u, 'crit'))) if q]      # где питомец на каждом кадре, от точки ног
def start(u, a='crit'):
    """откуда вылетает снаряд на кадре удара, от точки ног. Считается по нарисованной кисти, поэтому верно и в прыжке, и на вздыбленном коне"""
    p = engine.poses(u, a)[engine.crits()[u.id][1]]; engine.frame(u, p, False); x, y = u.tip_ if 'tip' in p else u.at_; x -= OX + 30; y -= OY + 60
    if p.get('mir'): x = -x
    v = d(p['th']); m = 0 if u.tether else u.muzzle + (u.alen / 2 + 3 if u.kind == 'bow' or not u.own else 0)
    if 'tip' in p: m = 0      # камень срывается с конца шеста
    z = getattr(u, 'scale', 1); return [round((x + v[0] * m) * z), round((y + v[1] * m) * z)]
trappers.Lovets.tether = None; trappers.Lovets.leg = 'leath'


# ================================================================ позы
STAND = ((24, 58, 0), (36, 58, 0)); WIDE = ((15, 58, 0), (46, 58, 0)); LUNGE = ((8, 57, 24), (50, 58, 0)); KNEEL = ((9, 58, 62), (44, 58, 0)); TIPS = ((26, 57, 22), (35, 57, 22))
TUCK = ((19, 53, 40), (40, 50, 6)); FLY = ((10, 52, 60), (44, 53, 12)); LEGUP = ((25, 58, 0), (45, 44, -8)); BACKUP = ((6, 47, 70), (38, 58, 0)); CROUCH = ((17, 58, 0), (43, 58, 0)); RUN = ((12, 53, 58), (45, 56, -18)); RUN2 = ((40, 55, -14), (17, 55, 50))


def K(u, **kw): o = rig.rest(u); o.update(pose='attack', feet=STAND); o.update(kw); return o
def mix(a, b, t, **kw): o = rig.mix(a, b, t); [o.pop(k, None) for k in ('arcs', 'extra')]; o.update(kw); return o
def back(u, a, t=.6, **kw): return mix(a, K(u), t, **{**dict(feet=STAND, mouth=0, away=False, behind=False, spin=0, dy=0, rear=0, mir=0, loose=0, w2=None, whip=0, steed=None, petp=None, off2=0, orb=None, tilt=0, hold=False, nock=False, draw=0), **kw})
def done(u, ks, hit, gone=(), f0=0, th=96):
    """номера кадров: удар всегда p.f == 4 (по нему рисуются вспышка и взмах питомца), до него 0–3, после 5 и дальше. gone — на каких кадрах рука пуста"""
    out = []
    for i, k in enumerate(ks):
        k = dict(k); f = 4 if i == hit else min(3, max(f0, i)) if i < hit else i - hit + 4
        if u.own is folk.hurled: f = i
        k.update(th=k.get('th_', th), t=i / 10, f=f, smear=k.get('smear'), shot=int(i == hit and (u.kind == 'bow' or not u.own and u.kind == 'throw') or k.get('snap', 0)), stride=0, charge=0, gone=i in gone, sgn_=1, turn_=0); out.append(k)
    out[-1].pop('feet', None); return out


def dress(u): f = type(u).arms; return dict(zip(f.__code__.co_freevars, (c.cell_contents for c in f.__closure__)))['k']      # из чего праща, шест, кнут у этого бойца


# ---- праща: камень на верёвке под углом q, tr — на сколько градусов тянется след
def sling(q, tr=0, L=17, full=True):
    def w(a, p, u):
        with folk.flat(a, p):
            x, y = d(q)
            for i in range(6 if tr else 0): l = [c for j in range(5) for c in (d(q - (12 + (i + j / 4) * (tr - 12) / 6))[0] * (L + 1), d(q - (12 + (i + j / 4) * (tr - 12) / 6))[1] * (L + 1))]; a.l('white', 3 if i < 2 else 2 if i < 4 else 1, 2.8 - i * .4, *l)
            folk.ropes(a, 0, 0, x * L, y * L, q, 3); folk.pouch_(a, x * L, y * L, q, 3.4 if full else 2.6, 'grey', full)
    return w


def inside(a, p, *xy): m = 11 if getattr(p, "mir", 0) else 4; return all(m < v < engine.N - m for i in range(0, len(xy), 2) for v in a.tr(xy[i], xy[i + 1]))
# ---- шест: q — куда смотрит конец, sl — куда тянет люльку, hold — сколько шеста позади кисти, ring_ — люлька крутится вокруг конца
def pole(q, sl=None, full=True, hold=10, s=.94, tr=0, lay=None, flat_=None, whirl=None, mat='white'):
    def w(a, p, u):
        k = dress(u); L = k.get('L', 44) * s; r = k.get('r', 3.6); m = k.get('m', 'grey'); trim = k.get('trim'); fire = k.get('fire', False)
        with folk.flat(a, p):
            if lay: a.use(lay)
            if flat_ is None: x, y = d(q)
            else: c = math.radians(flat_); x, y = math.cos(c), math.sin(c) * .34; a.use('wback' if y < -.05 else 'weapon')      # крутит вокруг себя: круг лежит на земле, виден сбоку
            i, j = d(180 if sl is None else sl); g = 10 if full else 11
            while L > 16 and not inside(a, p, x * L + i * (g + 6), y * L + j * (g + 6), x * (L + 4), y * (L + 4)): L -= 1      # у края кадра шест виден чуть короче
            X, Y = x * L, y * L; u.tip_ = a.tr(X, Y)
            if tr:
                n = 7; R = L + 9
                while R > 16 and not inside(a, p, *[v for e in range(4, int(tr) + 14, 6) for v in ((d(q - e)[0] * R, d(q - e)[1] * R) if flat_ is None else (0, 0))] if tr > 0 else [v for e in range(4, int(-tr) + 14, 6) for v in (d(q + e)[0] * R, d(q + e)[1] * R)] if flat_ is None else (0, 0)): R -= 1
                for o in range(n):
                    z = [(o + c / 4) / n * tr + 8 for c in range(5)]; l = [c for e in z for c in ((d(q - e)[0] * R, d(q - e)[1] * R) if flat_ is None else (math.cos(math.radians(flat_ - e)) * R, math.sin(math.radians(flat_ - e)) * R * .34))]; a.l(mat, 3 if o < 2 else 2 if o < 5 else 1, 3.4 - o * .4, *l)
            if whirl is not None:
                c = math.radians(whirl); i, j = math.cos(c) * 1.7, math.sin(c) * .6 - .2; z = [v for e in range(20, 230, 14) for v in (X + math.cos(c - math.radians(e)) * 17, Y - 2 + math.sin(c - math.radians(e)) * 6)]; a.l('ice', 3, 2.4, *z[:16]); a.l('ice', 2, 1.6, *z[14:])
            ang = math.degrees(math.atan2(i, -j)); folk.ropes(a, X, Y, X + i * g, Y + j * g, ang, r if full else 1.6); folk.pouch_(a, X + i * (g + 1), Y + j * (g + 1), ang if whirl is not None or sl is not None else 0, r if full else 2.8, m, full, full and fire)
            a.L('wood', 3.2, -x * hold, -y * hold, X, Y, vol=1)
            if trim: [a.L(trim, 4.2, X - x * e, Y - y * e, X - x * (e + 3), Y - y * (e + 3), vol=1) for e in (1, 9)]
    return w
def grip(h, q, n=9): x, y = d(q); return h[0] - x * n, h[1] - y * n


# ---- кнут: плавная линия через точки, от кисти
def lash(*pts):
    def w(a, p, u):
        m = dress(u).get('m', 'leath'); a.L('wood', 3.2, 0, 4, 0, -7, vol=1); a.L('dgold', 3.4, 0, -5.6, 0, -6.6, vol=0); x, y = d(p.wa)
        with folk.flat(a, p):
            c = folk.curve([(x * 7, y * 7), *zip(pts[::2], pts[1::2])], 7); n = len(c); a.l(m, 0, 4, *[v for q in c for v in q]); a.l(m, 3, 2.2, *[v for q in c[:n * 2 // 3] for v in q]); a.l(m, 4, 1.4, *[v for q in c[n * 2 // 3:] for v in q])
    return w


def sound(x, y, q, m='glow', n=3, w=30, k=0):
    """свист, крик или вой: дуги от рта"""
    return lambda a, p, u: folk.waves(a, x, y, q, k, m, n, w)
def gust(x, y, *R, m='aqua', q=0):
    """кольца ветра вокруг бойца: дальняя половина за ним"""
    def f(a, p, u):
        for i, (dy, r) in enumerate(R):
            for half, lay in ((1, 'fxback'), (0, 'fx')):
                a.use(lay); s = q + i * 70
                for part in range(3):
                    z = [s + part * 120 + e for e in range(0, 84, 7)]; z = [e for e in z if (math.sin(math.radians(e)) < 0) == bool(half)]
                    l = [v for e in z for v in (x + math.cos(math.radians(e)) * r, y + dy + math.sin(math.radians(e)) * r * .3)]
                    if len(l) > 3: a.l(m, 0, 3.6, *l); a.l(m, 3, 2, *l)
    return f
def both(*fs): return lambda a, p, u: [f(a, p, u) for f in fs]


# ================================================================ кнуты
def pastukh(u):
    """прыгает, щёлкает кнутом сверху и тут же бьёт посохом с другой стороны: крест"""
    w = K(u, hand=(24, 9), wa=-64, away=True, off=(6, 40), oa=-14, lean=-12, dx=-4, bob=3, feet=((16, 58, 0), (41, 53, -16)), w2=lash(-14, -8, -30, 0, -38, 18, -26, 30, -12, 24), behind=True)
    ks = [mix(K(u), w, .5, whip=1, w2=None), dict(w, lean=-7, bob=1, hand=(30, 10)), w,
          K(u, hand=(28, 3), wa=-30, away=True, off=(4, 30), oa=-24, lean=-6, dy=-13, dx=0, feet=TUCK, mouth=1, w2=lash(-14, -4, -30, 6, -42, 0, -46, -16)),
          K(u, hand=(42, 2), wa=20, away=True, off=(3, 24), oa=-34, lean=4, dy=-15, dx=5, feet=FLY, mouth=1, w2=lash(-10, -14, -30, -16, -40, -2)),
          K(u, hand=(57, 38), wa=98, off=(4, 20), oa=-46, lean=14, dx=9, bob=4, feet=LUNGE, mouth=1, whip=4, arcs=[('linen', 38, 34, 40, -40, 88, 9)]),
          K(u, hand=(50, 48), wa=130, off=(38, 34), oa=84, lean=17, dx=11, bob=4, feet=LUNGE, mouth=1, whip=4, arcs=[('linen', 26, 38, 40, -60, 84, 10)]),
          K(u, hand=(48, 46), wa=120, off=(34, 42), oa=112, lean=12, dx=8, bob=3, feet=LUNGE, whip=5)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5)


def ukrotitel(u):
    """припал к земле, свистнул в два пальца и выбросил руку с кнутом вперёд: фас!"""
    w = K(u, hand=(50, 50), wa=150, off=(29, 32), lean=9, bob=5, dx=-3, feet=((13, 58, 0), (43, 58, 0)), w2=lash(8, 4, 20, 8, 30, 4), extra=sound(37, 30, 80))
    ks = [mix(K(u), w, .5, w2=None), dict(w, extra=None, bob=3, lean=5), w,
          K(u, hand=(26, 10), wa=-60, away=True, off=(27, 30), lean=-10, bob=1, feet=WIDE, w2=lash(-14, -4, -30, 6, -40, -4), extra=sound(34, 28, 80)),
          K(u, hand=(44, 10), wa=30, away=True, off=(25, 29), lean=3, dx=5, dy=-6, feet=RUN, w2=lash(-10, -10, -28, -10, -38, 2)),
          K(u, hand=(60, 33), wa=88, off=(27, 29), lean=11, dx=10, bob=3, feet=LUNGE, whip=4, arcs=[('linen', 40, 34, 36, -20, 84, 8)]),
          K(u, hand=(61, 31), wa=84, off=(27, 29), lean=9, dx=10, bob=3, feet=LUNGE, whip=4, extra=sound(37, 26, 72, k=.5)),
          K(u, hand=(60, 30), wa=80, off=(27, 29), lean=8, dx=9, bob=2, feet=LUNGE, whip=5, extra=sound(37, 26, 72, k=1.4))]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5)


def psar(u):
    """еле держит свору на поводках, откинувшись назад, и отпускает: руки взлетают вверх, поводки летят"""
    def reins(k):
        def f(a, p, u):
            for (x, y), (X, Y) in zip(((41, 47), (33, 50)), ((78, 48), (76, 57))): c = folk.curve([(x, y), ((x + X) / 2, (y + Y) / 2 + k), (X, Y)], 6); l = [v for q in c for v in q]; a.l('red', 0, 3.6, *l); a.l('red', 3, 1.8, *l); ring(a, X + 3, Y, 3.6, 3, 'dgold', 3, 1.8)
        return f
    w = K(u, hand=(43, 46), wa=66, off=(33, 49), lean=-17, bob=4, dx=-6, feet=((26, 58, 0), (50, 57, -26)), w2=lambda a, p, u: None, extra=reins(0), mouth=1)
    ks = [mix(K(u), w, .5, feet=WIDE), dict(w, lean=-9, bob=3, dx=-2, extra=reins(4)), w,
          dict(w, lean=-21, bob=5, dx=-8, extra=reins(-1)),
          K(u, hand=(38, 4), wa=-10, away=True, off=(8, 10), lean=4, dy=-12, dx=2, feet=TUCK, mouth=1, w2=lash(-10, -14, -26, -10, -36, 4)),
          K(u, hand=(58, 28), wa=80, off=(2, 26), lean=12, dx=9, bob=3, feet=LUNGE, mouth=1, whip=4, arcs=[('red', 40, 34, 37, -30, 80, 9)]),
          K(u, hand=(60, 26), wa=74, off=(0, 22), lean=10, dx=9, bob=3, feet=LUNGE, mouth=1, whip=4),
          K(u, hand=(59, 26), wa=70, off=(2, 24), lean=9, dx=8, bob=2, feet=LUNGE, whip=5)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5)


def povelitel(u):
    """запрокинул голову и завыл, раскинув руки, потом бьёт посохом в землю: стая, ко мне"""
    w = K(u, hand=(57, 20), wa=40, off=(4, 20), oa=-20, lean=-15, bob=-1, dx=-2, headx=-1, mouth=1, feet=WIDE, w2=lash(8, 2, 14, 14, 8, 28, 16, 38), extra=sound(37, 14, 38, 'ice', 3, 34))
    s = K(u, hand=(58, 32), wa=84, off=(24, 36), oa=4, lean=12, bob=4, dx=7, mouth=1, feet=LUNGE, whip=4, extra=lambda a, p, u: [a.l('linen', 4, 2, 24 + v[0] * 6, 59 + v[1] * 3, 24 + v[0] * 15, 59 + v[1] * 7) for v in (d(q) for q in range(-80, 81, 32))])
    ks = [mix(K(u), w, .5), dict(w, lean=-8, extra=None, hand=(54, 28), off=(8, 28)), w, dict(w, lean=-18, extra=sound(36, 13, 32, 'ice', 3, 34, 1)),
          K(u, hand=(44, 4), wa=10, away=True, off=(16, 12), oa=-6, lean=0, dy=-14, dx=3, feet=TUCK, mouth=1, w2=lash(-10, -12, -26, -8, -34, 6)), s, dict(s, hand=(60, 29), wa=78, extra=None), dict(s, hand=(59, 30), whip=5, bob=3, mouth=0, extra=None)]
    ks += [back(u, ks[7], .5), K(u)]; return done(u, ks, 5)


def dressirovshchik(u):
    """подхватил ястреба на перчатку, присел и подбросил его в небо, кнут щёлкает следом"""
    w = K(u, hand=(52, 46), wa=140, off=(7, 48), lean=-12, bob=5, dx=-3, feet=((14, 58, 0), (42, 58, 0)), petp=(5, 43, .5, 0), w2=lash(8, 4, 20, 10, 32, 8))
    ks = [mix(K(u), w, .5, w2=None, petp=(5, 40, .9, 0)), dict(w, bob=3, lean=-7, petp=(5, 42, None, 0)), w,
          K(u, hand=(44, 30), wa=60, off=(4, 30), lean=-4, bob=1, dx=0, feet=WIDE, petp=(3, 24, 1, 1), w2=lash(-6, 14, -20, 20, -34, 14)),
          K(u, hand=(34, 7), wa=-30, away=True, off=(9, 10), lean=-2, dy=-10, dx=2, feet=TIPS, mouth=1, petp=(9, 3, -.8, 1), w2=lash(-12, -10, -28, -6, -40, 8)),
          K(u, hand=(58, 34), wa=92, off=(8, 8), lean=8, dx=7, bob=2, feet=LUNGE, mouth=1, whip=4, petp=(12, -6, .9, 1), arcs=[('linen', 40, 34, 37, -30, 86, 9)]),
          K(u, hand=(59, 31), wa=84, off=(8, 9), lean=7, dx=7, bob=2, feet=LUNGE, mouth=1, whip=4, petp=(16, -12, -.6, 1)),
          K(u, hand=(58, 31), wa=80, off=(9, 14), lean=6, dx=6, bob=1.5, feet=LUNGE, whip=5, nopet=1)]
    ks += [back(u, ks[7], .5, nopet=1), K(u, nopet=1)]; return done(u, ks, 5)


def khozyain(u):
    """дракончик встаёт на дыбы на плече, хозяин заносит ногу, топает и бросает обе руки вперёд: жги!"""
    w = K(u, hand=(55, 14), wa=30, off=(9, 16), lean=-15, bob=0, dx=-4, mouth=1, feet=((24, 58, 0), (44, 41, -14)), petp=(6, 29, 1, 1), w2=lash(10, 4, 14, 18, 24, 26))
    ks = [mix(K(u), w, .5, w2=None, petp=(6, 32, .2, 0)), dict(w, lean=-8, petp=(6, 31, .7, 0), feet=((24, 58, 0), (42, 50, -8)), hand=(52, 24), off=(10, 26)), w,
          dict(w, lean=-19, petp=(5, 27, .4, 1), feet=((22, 58, 0), (42, 38, -20))),
          K(u, hand=(46, 6), wa=30, away=True, off=(20, 8), lean=2, dx=4, dy=-5, feet=((18, 57, 20), (48, 50, 0)), mouth=1, petp=(8, 22, -.7, 1), w2=lash(-8, -14, -24, -14, -36, 0)),
          K(u, hand=(60, 34), wa=90, off=(38, 30), lean=17, dx=10, bob=4, feet=LUNGE, mouth=1, whip=4, petp=(14, 16, 1, 1), extra=lambda a, p, u: [a.l('linen', 4, 2.2, 50 + v[0] * 7, 59 + v[1] * 3, 50 + v[0] * 17, 59 + v[1] * 8) for v in (d(q) for q in range(-90, 91, 30))]),
          K(u, hand=(61, 32), wa=86, off=(40, 28), lean=15, dx=10, bob=4, feet=LUNGE, mouth=1, whip=4, nopet=1),
          K(u, hand=(60, 32), wa=84, off=(36, 30), lean=13, dx=9, bob=3, feet=LUNGE, whip=5, nopet=1)]
    ks += [back(u, ks[7], .5, nopet=1), K(u, nopet=1)]; return done(u, ks, 5)


# ================================================================ пращи
def prashchnik(u):
    """как питчер: колено к груди, праща мельницей сбоку два круга, и бросок с прыжка"""
    w = K(u, hand=(37, 12), wa=0, away=True, off=(26, 22), lean=-16, bob=-1, dx=-4, feet=LEGUP, w2=sling(262, 60))
    ks = [mix(K(u), w, .5, w2=sling(150)), dict(w, lean=-9, feet=((25, 58, 0), (40, 52, -6)), hand=(40, 20), w2=sling(200, 50)), w,
          dict(w, lean=-18, w2=sling(355, 110)), dict(w, lean=-12, dx=-1, w2=sling(118, 140), feet=((23, 58, 0), (50, 49, -10))),
          K(u, hand=(36, 5), wa=0, away=True, off=(20, 26), lean=0, dx=5, dy=-10, feet=FLY, mouth=1, w2=sling(310, 170)),
          K(u, hand=(57, 30), wa=94, off=(4, 40), lean=16, dx=10, bob=3, feet=LUNGE, mouth=1, w2=sling(84, 0, 18, False), arcs=[('white', 38, 34, 38, -50, 74, 8)]),
          K(u, hand=(50, 50), wa=140, off=(2, 32), lean=24, dx=12, bob=4, feet=((4, 47, 74), (46, 58, 0)), w2=sling(150, 0, 18, False))]
    ks += [back(u, ks[7], .55, w2=sling(170)), K(u)]; return done(u, ks, 6)


def shestovik(u):
    """кладёт шест на землю позади себя и с прыжка проносит через весь круг, конец бьёт в землю"""
    def P(h, q, **kw): return K(u, hand=h, wa=q, off=grip(h, q), **kw)
    w = P((14, 38), 248, lean=-17, bob=5, dx=-6, feet=((8, 58, 0), (46, 57, -22)), w2=pole(248, 200, s=.8), behind=True)
    ks = [mix(K(u), w, .5, wa=-90, off=(20, 46), w2=pole(280, s=.9)), dict(w, lean=-9, dx=-3, w2=pole(262, s=.86)), w,
          P((14, 20), 292, lean=-10, bob=0, dx=-1, dy=-4, feet=RUN2, away=True, mouth=1, w2=pole(292, 232, tr=60)),
          P((33, 3), 352, lean=0, dy=-17, dx=4, feet=TUCK, away=True, mouth=1, w2=pole(352, 270, tr=90)),
          P((52, 18), 56, lean=13, dy=-11, dx=9, feet=FLY, away=True, mouth=1, w2=pole(56, 60, False, tr=100)),
          P((52, 44), 104, lean=20, dx=12, bob=5, feet=LUNGE, mouth=1, w2=pole(104, 60, False, tr=70, s=.86), extra=lambda a, p, u: [a.l("linen", 4, 2.2, 84 + v[0] * 5, 58 + v[1] * 3, 84 + v[0] * 14, 58 + v[1] * 9) for v in (d(q) for q in range(-80, 81, 32))]),
          P((51, 45), 101, lean=18, dx=11, bob=5, feet=LUNGE, w2=pole(101, 130, False, s=.86))]
    ks += [back(u, ks[7], .5, wa=40, w2=pole(40, s=.9)), K(u)]; ks[5]['tip'] = (56, 46); return done(u, ks, 5)


def around(u, i, c, **kw):
    """раскрутка вокруг себя, c — где конец шеста: 0 справа, 90 перед бойцом, 180 слева, 270 за спиной. Влево смотрит отражённый кадр"""
    left = 90 < c < 230; v = 180 - c if left else c; x, y = math.cos(math.radians(v)), math.sin(math.radians(v)); rear = 225 < c < 320
    h = (31 + 17 * x, 38 + 7 * y); return K(u, hand=h, wa=0, off=(h[0] - x * 10, h[1] - y * 5), lean=-8 * x, dx=-5 * x, bob=3, rear=int(rear), away=rear, behind=y < 0, mir=int(left), sway=-4 * x, feet=((18, 58, 0), (44, 58, 0)) if i % 2 else ((14, 58, 0), (40, 55, -10)), mouth=1, **kw)


def kamnemyot(u):
    """метатель молота: два полных оборота с шестом на вытянутых руках"""
    A = lambda i, c, tr: around(u, i, c, w2=pole(0, 90, flat_=180 - c if 90 < c < 230 else c, tr=tr * (-1 if 90 < c < 230 else 1), s=.9))
    w = K(u, hand=(9, 40), wa=0, off=(4, 44), lean=-14, bob=5, dx=-5, feet=WIDE, w2=pole(262, 220, s=.8), behind=True)
    ks = [mix(K(u), w, .5, w2=pole(290, s=.9)), dict(w, lean=-7, w2=pole(270, s=.86)), w, A(0, 285, 90), A(1, 40, 120), A(0, 165, 130), A(1, 285, 130),
          K(u, hand=(56, 26), wa=70, off=(48, 32), lean=-12, dx=7, bob=2, feet=((20, 58, 0), (47, 57, -20)), mouth=1, w2=pole(74, 78, False, tr=50)),
          K(u, hand=(50, 22), wa=70, off=(42, 28), lean=-16, dx=5, bob=3, feet=((22, 58, 0), (50, 56, -26)), w2=pole(52, 130, False)), K(u)]
    ks[9] = back(u, ks[8], .6, wa=-10, w2=pole(-10)); ks[7]['tip'] = (74, 48); return done(u, ks, 7)


def kamneboy(u):
    """присел под глыбой и выпрыгнул вместе с ней: шест вверх, скала уходит в небо"""
    def P(h, q, **kw): return K(u, hand=h, wa=q, off=(h[0] - 14, h[1] + 7), **kw)
    w = P((45, 45), 4, lean=5, bob=5, dx=0, feet=WIDE, w2=pole(8, 140, s=.8, lay='weapon'))
    ks = [mix(K(u), w, .5, wa=-20, w2=pole(-20, s=.9)), dict(w, bob=3, lean=2, w2=pole(2, 160, s=.86)), w, dict(w, bob=5, lean=-4, dy=1, w2=pole(-4, 200, s=.8)),
          P((44, 7), 10, lean=-6, dy=-14, dx=3, feet=((21, 57, 60), (37, 58, 64)), away=True, mouth=1, w2=pole(14, 10, False, hold=22, s=.62)),
          P((45, 6), 10, lean=-8, dy=-16, dx=4, feet=((21, 57, 60), (37, 57, 64)), away=True, mouth=1, w2=pole(16, 60, False, hold=22, s=.62)),
          P((46, 12), 16, lean=-4, dy=-12, dx=4, feet=TUCK, away=True, mouth=1, w2=pole(24, 120, False, hold=20, s=.68)),
          P((49, 44), 60, lean=9, bob=5, dx=4, feet=WIDE, w2=pole(52, 170, False, s=.8), extra=lambda a, p, u: [a.E('fur', 31 + k * x, 59, r, r * .7, vol=1) for k in (-1, 1) for x, r in ((22, 3.4), (29, 2.4))])]
    ks += [back(u, ks[7], .5, wa=20, w2=pole(10, s=.9)), K(u)]; ks[4]['tip'] = (14, 34); return done(u, ks, 4)


def podzhigatel(u):
    """крутит горящий шест перед собой огненным колесом и швыряет горшок"""
    def P(i, q, **kw): h = (37, 27); return K(u, **{**dict(hand=h, wa=q, off=grip(h, q, 11), lean=(-7, 3, -3, 5)[i % 4], bob=2 + i % 2, feet=WIDE, mouth=1, w2=pole(q, q - 40, hold=26, s=.62, tr=120, mat='flame')), **kw})
    w = P(0, 268, hand=(28, 16), off=(38, 17), lean=-15, dx=-4, bob=3, away=True, w2=pole(262, 215, hold=22, s=.72), feet=((15, 58, 0), (45, 56, -18)))
    ks = [mix(K(u), w, .5, wa=-80, w2=pole(285, s=.8)), dict(w, lean=-8), w, P(1, 30), P(2, 150), P(3, 270), P(1, 20, dy=-7, feet=TUCK),
          K(u, hand=(55, 28), wa=72, off=grip((55, 28), 72), lean=17, dx=10, bob=3, feet=LUNGE, mouth=1, w2=pole(72, 80, False, s=.86, tr=80, mat='flame')),
          K(u, hand=(53, 42), wa=100, off=grip((53, 42), 100), lean=19, dx=10, bob=4, feet=LUNGE, w2=pole(100, 150, False, s=.8))]
    ks += [back(u, ks[8], .6, wa=10, w2=pole(0, s=.9))]; ks[7]['tip'] = (72, 44); return done(u, ks, 7)


def gradoboy(u):
    """три броска подряд с подскоком: на кадрах 4, 6 и 8, камни игра пускает в те же мгновения"""
    def up(full=True, **kw): return K(u, **{**dict(hand=(30, 9), wa=-34, off=grip((30, 9), -34, 11), lean=-9, dx=1, dy=-8, feet=TUCK, away=True, mouth=1, w2=pole(-34, 250, s=.8, tr=50)), **kw})
    def hit(n): h = (52, 26 + 4 * n); return K(u, hand=h, wa=76, off=grip(h, 76), lean=11 + 4 * n, dx=5 + 3 * n, bob=2 + n, feet=(WIDE, LUNGE, LUNGE)[n], mouth=1, w2=pole(76 + 5 * n, 84, False, s=.84, tr=95))
    w = up(hand=(20, 14), wa=-62, off=grip((20, 14), -62, 11), lean=-14, dx=-4, dy=0, bob=4, feet=((14, 58, 0), (44, 57, -18)), w2=pole(-62, 200, s=.84))
    ks = [mix(K(u), w, .5, wa=-60, w2=pole(-60)), dict(w, lean=-7, bob=2), w, up(dy=-3, feet=WIDE), hit(0), up(), hit(1), up(dx=5), hit(2)]; ks += [back(u, ks[8], .6, wa=0, w2=pole(0, s=.9))]
    ks[4]['tip'] = (76, 44); return done(u, ks, 4)


def master_grada(u):
    """раскрутил пращу над головой, всё быстрее, и запустил один камень прямо в небо; смотрит, как оттуда сыплется град"""
    W = lambda q, bob, **k: K(u, **{**dict(hand=(39, 6), wa=8, off=(26, 14), away=True, lean=-4, bob=bob, feet=WIDE, w2=pole(8, None, hold=16, s=.66, whirl=q)), **k})
    up = dict(hand=(37, 2), wa=2, off=(25, 9), away=True, lean=-9, dy=-7, feet=TIPS, mouth=1, w2=pole(2, 2, False, hold=16, s=.8, tr=-150, mat='ice'))
    ks = [mix(K(u), W(0, 2), .5, wa=-30, w2=pole(-30, s=.9)), W(100, 2), W(250, 4, lean=-7, mouth=1), W(60, 3, extra=gust(31, 50, (0, 26), m='ice', q=40)), W(240, 5, lean=-9, extra=gust(31, 50, (0, 28), (-9, 21), m='ice', q=160)),
          K(u, **up), K(u, **{**up, 'dy': -3, 'w2': pole(4, 60, False, hold=16, s=.8)}), K(u, hand=(48, 34), wa=8, off=(48, 12), lean=-5, bob=1, feet=WIDE, mouth=1, away=True, w2=pole(8, 176, False, s=.86)), K(u, hand=(49, 36), wa=0, off=(30, 40), lean=0, bob=1, feet=WIDE, w2=pole(0, 180, False, s=.9)), K(u)]
    ks[5]['tip'] = (38, -34); return done(u, ks, 5)


def metkiy(u):
    """встал на колено, вытянул руку на цель, долго метит и бьёт одним коротким взмахом"""
    w = K(u, hand=(27, 20), wa=-86, off=(44, 30), lean=-6, bob=5, dx=-1, feet=KNEEL, w2=pole(-86, 190, s=.86), behind=True, away=False)
    ks = [mix(K(u), w, .5, feet=WIDE, w2=pole(-74)), dict(w, bob=3, lean=-2, w2=pole(-80, s=.9)), w, dict(w, lean=-10, w2=pole(-92, 196, s=.86)),
          K(u, hand=(34, 7), wa=-10, off=(36, 32), lean=0, bob=5, dx=3, feet=KNEEL, away=True, w2=pole(-6, 260, tr=80)),
          K(u, hand=(57, 27), wa=84, off=(14, 40), lean=12, bob=5, dx=8, feet=((5, 58, 66), (48, 58, 0)), mouth=1, w2=pole(84, 88, False, tr=100, s=.9)),
          K(u, hand=(57, 29), wa=88, off=(12, 40), lean=11, bob=5, dx=8, feet=((5, 58, 66), (48, 58, 0)), w2=pole(88, 130, False, s=.9)),
          K(u, hand=(56, 30), wa=86, off=(12, 40), lean=9, bob=5, dx=7, feet=((6, 58, 64), (47, 58, 0)), w2=pole(86, 170, False, s=.88))]
    ks += [back(u, ks[7], .5, wa=20, feet=WIDE, w2=pole(20)), K(u)]; ks[5]['tip'] = (84, 48); return done(u, ks, 5)


def master_prashchi(u):
    """закрутил пращу золотым кругом перед собой, шагнул и метнул камень всем телом: тот бьёт в лоб, взлетает и падает врагу на голову"""
    w = K(u, hand=(26, 13), wa=-72, off=grip((26, 13), -72), away=True, behind=True, lean=-15, dx=-5, bob=4, feet=((13, 58, 0), (46, 54, -22)), w2=pole(-72, 214, s=.86))
    S = lambda q, tr, **k: K(u, **{**dict(hand=(45, 25), wa=q, off=(30, 32), away=True, lean=-4, bob=2, feet=WIDE, w2=pole(q, q - 20, hold=8, s=.74, tr=tr, mat='gold')), **k})
    ks = [S(40, 0), S(170, 130), w, dict(w, lean=-11, dx=-2, bob=3), K(u, hand=(40, 4), wa=0, off=grip((40, 4), 0), away=True, lean=2, dy=-5, dx=4, feet=RUN, mouth=1, w2=pole(0, 268, tr=70, s=.86, mat='gold')),
          K(u, hand=(57, 30), wa=66, off=grip((57, 30), 66), away=True, lean=17, dx=9, bob=3, feet=LUNGE, mouth=1, w2=pole(66, 80, False, s=.8, tr=110, mat='gold')), K(u, hand=(54, 42), wa=96, off=grip((54, 42), 96), lean=19, dx=9, bob=4, feet=LUNGE, mouth=1, w2=pole(96, 130, False, s=.78)),
          K(u, hand=(50, 38), wa=30, off=(13, 42), lean=5, dx=4, bob=2, feet=WIDE, w2=pole(30, 178, False, s=.9))]
    ks += [back(u, ks[7], .55, wa=6, w2=pole(6, s=.92)), K(u)]; ks[5]['tip'] = (72, 34); return done(u, ks, 5)


# ================================================================ бумеранги: бросок на кадре 4, кадр 6 держится, пока оружие летит, на 7 ловит
def rang(u, ks): return done(u, ks, 4, (4, 5, 6))


def metatel(u):
    """бросок наотмашь с разворотом: сперва скрутился влево, потом раскрутился на одной ноге"""
    w = K(u, hand=(13, 33), wa=-74, off=(6, 44), lean=-13, bob=4, dx=-4, feet=((14, 58, 0), (40, 52, 20)))
    return rang(u, [mix(K(u), w, .55, wa=-20), dict(w, bob=2, lean=-7), w, K(u, hand=(34, 28), wa=20, off=(8, 40), lean=3, dx=4, bob=2, feet=WIDE, mouth=1, arcs=[('linen', 31, 36, 34, -90, 20, 8)]),
          K(u, hand=(60, 30), wa=90, off=(2, 28), lean=12, dx=11, bob=1, feet=BACKUP, mouth=1, arcs=[('linen', 34, 36, 39, -40, 86, 10)]),
          K(u, hand=(46, 28), off=(16, 28), rear=1, away=True, dx=7, dy=-6, feet=((22, 56, 30), (37, 57, 30)), sway=4),
          K(u, hand=(53, 18), wa=20, off=(9, 38), lean=-4, dx=2, bob=1, feet=WIDE),
          K(u, hand=(48, 8), wa=-10, off=(8, 34), lean=-6, dy=-9, dx=1, feet=TUCK, away=True, mouth=1), K(u, hand=(48, 28), wa=0, bob=3, feet=WIDE), K(u)])


def kryuchnik(u):
    """стелется к самой земле и пускает крюк понизу, под ноги"""
    w = K(u, hand=(8, 47), wa=-100, off=(26, 44), lean=2, bob=5, dx=-5, feet=((10, 58, 0), (50, 58, -8)), behind=True)
    return rang(u, [mix(K(u), w, .55, wa=-40), dict(w, bob=4, lean=0, hand=(14, 44)), w, K(u, hand=(34, 53), wa=120, off=(10, 38), lean=16, dx=3, bob=5, feet=WIDE, mouth=1, arcs=[('steel', 30, 46, 36, -110, -30, 7)]),
          K(u, hand=(62, 41), wa=100, off=(0, 28), lean=25, dx=11, bob=5, feet=((-2, 57, 40), (48, 58, 0)), mouth=1, arcs=[('steel', 36, 48, 40, 190, 96, 9)]),
          K(u, hand=(61, 46), off=(-1, 28), lean=26, dx=12, bob=5, feet=((-3, 57, 40), (48, 58, 0))),
          K(u, hand=(55, 45), wa=60, off=(20, 53), lean=13, dx=4, bob=5, feet=KNEEL),
          K(u, hand=(52, 47), wa=70, off=(18, 50), lean=3, dx=-1, bob=5, feet=KNEEL, mouth=1), K(u, hand=(48, 43), wa=30, bob=3, feet=WIDE), K(u)])


def master_kryuka(u):
    """по крюку в каждой руке: развёл широко и сводит крест-накрест, как ножницы"""
    w = K(u, hand=(62, 22), wa=52, off=(-1, 22), oa=-66, off2=1, lean=-8, bob=2, dx=-2, feet=WIDE)
    return rang(u, [mix(K(u), w, .55, off2=1), dict(w, hand=(58, 32), off=(3, 32), lean=-3, bob=1), w, K(u, hand=(58, 12), wa=20, off=(4, 10), oa=-20, off2=1, away=True, lean=-4, dy=-8, feet=TUCK, mouth=1),
          K(u, hand=(50, 47), wa=100, off=(47, 30), oa=80, lean=16, dx=11, bob=4, feet=LUNGE, mouth=1, arcs=[('gold', 32, 36, 40, 0, 104, 10), ('steel', 32, 40, 40, 200, 92, 9)]),
          K(u, hand=(38, 48), off=(49, 26), lean=18, dx=12, bob=4, feet=LUNGE),
          K(u, hand=(55, 24), wa=20, off=(5, 26), lean=-2, dx=2, bob=2, feet=WIDE),
          K(u, hand=(57, 15), wa=30, off=(2, 16), oa=-30, off2=1, lean=-7, bob=1, feet=WIDE, mouth=1), K(u, hand=(49, 33), wa=10, off=(9, 40), oa=-60, bob=1.5, feet=WIDE), K(u)])


def sryvatel(u):
    """закрылся щитом, прыгнул из-за него и метнул поверх кромки"""
    w = K(u, hand=(16, 22), wa=-60, away=True, off=(44, 42), lean=6, bob=5, dx=-2, feet=((12, 58, 0), (44, 58, 0)), behind=True)
    return rang(u, [mix(K(u), w, .55), dict(w, bob=3, hand=(24, 22), off=(40, 42)), w, K(u, hand=(24, 3), wa=-44, away=True, off=(46, 44), lean=-7, dy=-14, dx=3, feet=TUCK, behind=True, mouth=1),
          K(u, hand=(60, 20), wa=86, away=True, off=(7, 44), lean=15, dy=-12, dx=9, feet=FLY, mouth=1, arcs=[('gold', 38, 34, 40, -50, 76, 10)]),
          K(u, hand=(56, 42), off=(4, 42), lean=19, dx=11, bob=4, feet=LUNGE),
          K(u, hand=(48, 14), wa=0, away=True, off=(42, 44), lean=2, dx=3, bob=4, feet=WIDE),
          K(u, hand=(50, 12), wa=-20, away=True, off=(24, 46), lean=-7, bob=2, feet=WIDE, mouth=1), K(u, hand=(48, 32), wa=0, off=(17, 44), bob=1.5, feet=WIDE), K(u)])


def vikhrevik(u):
    """волчок: крутится на одной ноге, руки в стороны, и отпускает на полном ходу"""
    T = ((29, 57, 24), (43, 48, 30))
    def tw(i, **kw): return K(u, **{**dict(hand=(60, 32), wa=80, off=(1, 33), lean=3, bob=-1, dy=-2, feet=T, sway=(-5, 5)[i % 2], extra=gust(31, 50, (0, 26), (-16, 31), q=i * 75)), **kw})
    return rang(u, [K(u, hand=(36, 44), wa=60, off=(16, 46), lean=6, bob=4, feet=CROUCH), tw(1, rear=1, away=False), tw(2, mir=1), tw(3, rear=1),
          tw(4, hand=(60, 28), lean=9, dx=8, mouth=1, arcs=[('aqua', 34, 38, 41, -30, 82, 10)]), tw(5, mir=1), tw(6, hand=(56, 22), off=(2, 24), dy=0),
          K(u, hand=(48, 12), wa=-16, off=(4, 30), away=True, lean=-6, dy=-7, feet=TUCK, mouth=1), K(u, hand=(48, 30), wa=0, bob=3, feet=WIDE), K(u)])


def master_vikhrya(u):
    """ветер поднимает его над землёй: бросает сверху и висит, пока пила не вернётся"""
    H = ((22, 58, 44), (37, 56, 48)); g = lambda dy, q: gust(31, 57 - dy * .55, (0, 25), (-9, 19), (9, 17), q=q)
    w = K(u, hand=(47, 49), wa=110, off=(13, 50), lean=2, bob=5, feet=WIDE, extra=gust(31, 57, (0, 29), (-12, 22), q=10))
    return rang(u, [mix(K(u), w, .55), dict(w, bob=3, extra=None), w, K(u, hand=(30, 3), wa=-30, away=True, off=(6, 24), lean=-9, dy=-19, feet=H, mouth=1, extra=g(-19, 60)),
          K(u, hand=(60, 32), wa=112, off=(2, 22), lean=17, dx=8, dy=-24, feet=H, mouth=1, extra=g(-24, 110), arcs=[('aqua', 38, 36, 38, -40, 106, 9)]),
          K(u, hand=(54, 46), wa=130, off=(1, 24), lean=17, dx=7, dy=-23, feet=H, extra=g(-23, 160)),
          K(u, hand=(55, 26), off=(6, 28), lean=0, dx=3, dy=-20, feet=H, extra=g(-20, 200)),
          K(u, hand=(48, 14), wa=-14, away=True, off=(7, 30), lean=-6, dy=-15, feet=H, mouth=1, extra=g(-15, 250)), K(u, hand=(49, 38), wa=10, bob=4, feet=WIDE), K(u)])


def ognekrut(u):
    """сальто вперёд, приземлился на корточки, и бросок снизу вверх в прыжке"""
    B = dict(hand=(44, 50), wa=100, off=(20, 50), lean=16, feet=((24, 51, 20), (40, 50, 0)))
    w = K(u, hand=(9, 46), wa=-110, off=(30, 48), lean=8, bob=5, dx=2, feet=((14, 58, 0), (46, 58, 0)), behind=True, extra=lambda a, p, u: [a.E('fur', 31 + k * x, 59, r, r * .7, vol=1) for k in (-1, 1) for x, r in ((23, 3), (30, 2))])
    return rang(u, [K(u, **B, spin=95, dy=-14, dx=-4), K(u, **B, spin=235, dy=-15, dx=0), w, K(u, hand=(30, 52), wa=150, off=(12, 38), lean=12, bob=4, dx=5, feet=WIDE, mouth=1, arcs=[('flame', 30, 42, 36, 260, 190, 8)]),
          K(u, hand=(58, 16), wa=60, off=(2, 44), lean=-4, dx=9, dy=-13, feet=FLY, mouth=1, away=True, arcs=[('flame', 34, 36, 41, 180, 62, 11)]),
          K(u, hand=(50, 4), wa=20, off=(3, 40), lean=-9, dx=8, dy=-15, feet=TUCK, away=True), K(u, hand=(54, 20), wa=20, off=(8, 40), lean=2, dx=3, bob=4, feet=WIDE),
          K(u, hand=(47, 26), wa=-24, off=(10, 38), rear=1, away=True, dy=-5, feet=TIPS), K(u, hand=(49, 32), wa=0, bob=3, feet=WIDE), K(u)])


def pugach(u):
    """растопырил руки, как птица крылья, подпрыгнул, ухнул и метнул, ястреб сорвался с плеча"""
    w = K(u, hand=(61, 12), wa=54, off=(-1, 12), away=True, lean=-5, bob=-2, mouth=1, feet=TIPS, petp=(5, 30, 1, 1), extra=sound(37, 24, 78, 'linen'))
    return rang(u, [K(u, hand=(54, 48), wa=120, off=(7, 49), lean=8, bob=4, feet=CROUCH, petp=(6, 35, -.4, 0)), dict(w, hand=(62, 30), off=(-2, 30), wa=80, bob=1, extra=None, mouth=0, petp=(6, 32, .3, 0)), w,
          K(u, hand=(62, 40), wa=110, off=(-2, 40), lean=0, dy=-13, feet=TUCK, mouth=1, petp=(5, 28, -.8, 1)),
          K(u, hand=(60, 28), wa=88, off=(-2, 20), lean=14, dx=9, dy=-5, feet=FLY, mouth=1, petp=(8, 21, 1, 1), arcs=[('linen', 36, 36, 40, 170, 84, 9)]),
          K(u, hand=(57, 38), off=(-1, 14), lean=16, dx=10, bob=4, feet=LUNGE, petp=(11, 14, -.7, 1)), K(u, hand=(56, 16), wa=20, off=(4, 16), away=True, lean=-3, dx=2, bob=0, feet=WIDE, petp=(14, 9, .8, 1)),
          K(u, hand=(47, 22), wa=-24, off=(8, 34), lean=-7, bob=2, feet=WIDE, nopet=1), K(u, hand=(47, 32), wa=-6, bob=1.5, feet=WIDE, nopet=1), K(u, nopet=1)])


def yastrebnik(u):
    """скрестил руки на груди, склонил голову, и разом: на колено, бросок, левая рука вверх, оба ястреба летят"""
    w = K(u, hand=(21, 38), wa=-52, off=(41, 40), lean=7, bob=4, dx=-1, feet=((23, 58, 0), (38, 58, 0)), petp=(5, 33, .2, 0))
    return rang(u, [mix(K(u), w, .6), dict(w, bob=2, lean=3), w, K(u, hand=(26, 6), wa=-40, away=True, off=(12, 18), lean=-9, dy=-5, feet=TIPS, mouth=1, petp=(5, 29, .9, 1), behind=True),
          K(u, hand=(61, 40), wa=96, off=(9, 6), lean=13, dx=10, bob=5, feet=((3, 58, 66), (50, 58, 0)), mouth=1, petp=(7, 21, -.6, 1), arcs=[('gold', 38, 38, 40, -40, 94, 10)]),
          K(u, hand=(58, 45), off=(9, 5), lean=12, dx=10, bob=5, feet=((3, 58, 66), (50, 58, 0)), mouth=1, petp=(11, 13, 1, 1)),
          K(u, hand=(54, 26), wa=20, off=(9, 8), lean=2, dx=5, bob=5, feet=((6, 58, 64), (47, 58, 0)), petp=(14, 6, -.6, 1)),
          K(u, hand=(48, 20), wa=-20, off=(9, 24), lean=-6, dx=1, bob=1, feet=WIDE, mouth=1, nopet=1), K(u, hand=(47, 32), wa=0, bob=1.5, feet=WIDE, nopet=1), K(u, nopet=1)])


def boevoy(u):
    """заносит тяжёлый бумеранг двумя руками из-за спины и бросает так, что падает следом"""
    w = K(u, hand=(21, 6), wa=-104, off=(12, 10), away=True, lean=-19, bob=4, dx=-6, feet=((20, 58, 0), (50, 56, -26)), behind=True, mouth=1)
    return rang(u, [mix(K(u), w, .55, wa=-30), dict(w, lean=-10, hand=(28, 5), off=(18, 9), wa=-60, bob=1), w, K(u, hand=(36, 5), wa=-28, off=(26, 7), away=True, lean=-4, dy=-5, dx=4, feet=RUN, mouth=1),
          K(u, hand=(60, 34), wa=96, off=(50, 40), lean=23, dx=13, bob=4, feet=LUNGE, mouth=1, arcs=[('ruby', 36, 32, 43, -60, 92, 13)]),
          K(u, hand=(58, 52), off=(46, 54), lean=31, dx=14, bob=5, feet=((-2, 52, 62), (46, 58, 0))),
          K(u, hand=(54, 40), wa=30, off=(38, 55), lean=20, dx=8, bob=5, feet=KNEEL),
          K(u, hand=(50, 18), wa=-20, off=(9, 40), lean=-11, dx=0, bob=3, feet=WIDE, mouth=1), K(u, hand=(48, 34), wa=0, bob=3, feet=WIDE), K(u)])


# ================================================================ всадники
def ride(u, T=0, **kw):
    """T — на сколько градусов конь встал на дыбы: опора на задние ноги, всадник держится прямо"""
    s = math.sin(math.radians(T)); o = rig.rest(u); o.update(pose='attack', steed={}); o.update(kw); o['tilt'] = -T; o['dy'] = o.get('dy', 0) - 12 * s; o['dx'] = o.get('dx', 0) + 26 * s; o['lean'] = o.get('lean', 0) + .85 * T
    if T: o['steed'] = dict(dict(legs='rear'), **o['steed'])
    return o
def calm(u, a, t=.6, **kw): o = mix(a, ride(u), t); o.update({**dict(steed={}, tilt=0, away=False, behind=False, mouth=0, mir=0, rear=0, orb=None, whip=0, w2=None, hold=False, nock=False, draw=0), **kw}); return o


def kochevnik(u):
    """встал в стременах во весь рост и рубит крест-накрест: сверху и сразу снизу"""
    S = dict(steed=dict(stand=10))
    w = ride(u, bob=-11, hand=(22, 0), wa=-70, off=(30, 4), away=True, behind=True, lean=-10, mouth=1, **S)
    ks = [mix(ride(u), w, .5, steed=dict(stand=6)), dict(w, lean=-5, hand=(30, 2), wa=-40), w, dict(w, lean=-13), ride(u, bob=-11, hand=(42, 1), wa=16, off=(36, 8), away=True, lean=0, dx=4, mouth=1, **S),
          ride(u, bob=-1, hand=(57, 47), wa=124, off=(46, 48), lean=21, dx=8, mouth=1, arcs=[('steel', 40, 18, 46, -40, 118, 12)]),
          ride(u, bob=-6, hand=(58, 20), wa=44, off=(8, 34), lean=6, dx=8, mouth=1, away=True, steed=dict(stand=6), arcs=[('white', 38, 22, 46, 206, 46, 12)]),
          ride(u, bob=-5, hand=(52, 10), wa=6, off=(8, 34), lean=0, dx=6, away=True, steed=dict(stand=5))]
    ks += [calm(u, ks[7], .5), ride(u)]; return done(u, ks, 5)


def likhach(u):
    """прижался к гриве, конь стелется в галопе, сабля летит у самой земли"""
    w = ride(u, 9, lean=8, hand=(13, 42), wa=-112, off=(42, 40), bob=3, dx=-9, behind=True, steed=dict(legs='tuck'))
    G = lambda g, dy, dx, h, q, **kw: ride(u, lean=27, bob=3, hand=h, wa=q, off=(46, 38), dy=dy, dx=dx, steed=dict(legs=g), mouth=1, **kw)
    ks = [mix(ride(u), w, .5, steed=dict(legs='tuck')), dict(w, dx=-5), w, G('out', -7, 0, (14, 44), -116, behind=True), G('tuck', -2, 3, (24, 54), 190),
          G('out', -9, 9, (60, 46), 104, arcs=[('red', 40, 38, 46, 226, 98, 11)]), G('tuck', -3, 8, (54, 24), 40), G('out', -5, 5, (44, 12), -8, away=True)]
    ks += [calm(u, ks[7], .5, steed=dict(legs='tuck'), lean=8), ride(u)]; return done(u, ks, 5)


def sabelnik(u):
    """конь на дыбах, сабля описывает полный круг, как луна, и падает вместе с копытами"""
    w = ride(u, 24, hand=(52, 46), wa=150, off=(12, 40), lean=-6, mouth=1)
    ks = [mix(ride(u), w, .5, steed=dict(legs='rear')), ride(u, 14, hand=(56, 36), wa=110, off=(12, 40), lean=-3), w,
          ride(u, 28, hand=(18, 40), wa=236, off=(10, 36), lean=-8, behind=True, mouth=1, arcs=[('gold', 26, 18, 45, 120, 238, 9, 1)]),
          ride(u, 28, hand=(30, 2), wa=-22, off=(9, 34), away=True, lean=-6, mouth=1, arcs=[('gold', 26, 12, 45, 200, 340, 11, 1)]),
          ride(u, 0, hand=(58, 40), wa=108, off=(8, 40), lean=18, dx=9, bob=2, mouth=1, steed=dict(legs='kick'), arcs=[('gold', 38, 26, 49, -70, 104, 15)]),
          ride(u, 0, hand=(44, 52), wa=168, off=(8, 38), lean=19, dx=9, bob=3, mouth=1, arcs=[('steel', 38, 28, 47, 40, 166, 10)]),
          ride(u, 0, hand=(44, 50), wa=160, off=(9, 38), lean=12, dx=7, bob=2)]
    ks += [calm(u, ks[7], .5), ride(u)]; return done(u, ks, 5)


def burya(u):
    """конь взвился свечой, крутанулся на задних ногах и рухнул на врага копытами и саблей"""
    w = ride(u, 32, hand=(36, -1), wa=-24, off=(12, 12), away=True, lean=-8, mouth=1, steed=dict(legs='kick'))
    ks = [ride(u, 10, hand=(50, 28), wa=20), ride(u, 22, hand=(46, 14), wa=0, away=True, lean=-4), w, ride(u, 27, hand=(52, 14), wa=40, off=(9, 24), away=True, mir=1, sway=4, extra=gust(31, 55, (0, 34), (-12, 27), m='gold', q=20)),
          ride(u, 27, hand=(28, 1), wa=-50, off=(20, 5), away=True, behind=True, dy=-8, lean=-9, mouth=1, steed=dict(legs='kick'), extra=gust(31, 55, (0, 34), (-12, 27), m='gold', q=110)),
          ride(u, 0, hand=(58, 44), wa=116, off=(48, 44), lean=24, dx=12, bob=3, mouth=1, steed=dict(legs='out'), arcs=[('gold', 40, 24, 51, -80, 112, 17)]),
          ride(u, 0, hand=(58, 24), wa=50, off=(8, 32), lean=9, dx=12, bob=0, mouth=1, away=True, arcs=[('red', 40, 28, 48, 200, 52, 13)]),
          ride(u, 8, hand=(48, 10), wa=0, off=(9, 34), lean=0, dx=6, away=True)]
    ks += [calm(u, ks[7], .5), ride(u)]; return done(u, ks, 5)


def shoot(u, T, th, dr, lean=0, R=14, **kw):
    """лук смотрит ровно туда, куда надо, как бы ни стоял конь"""
    o = ride(u, T, lean=lean, **kw); q = th - o['tilt'] - o['lean'] * .8; x, y = d(q); o.update(hand=(39 + x * R, 34 + y * R), wa=q, draw=dr, th_=q)
    if dr is not None and dr > 0: o.update(hold=True, nock=True)
    else: o.update(draw=0, off=(12, 24), vib=2)
    return o


def konnyy_luchnik(u):
    """поднял коня на дыбы и с высоты пускает две стрелы одну за другой"""
    w = shoot(u, 28, 92, 1, bob=-2, mouth=1)
    ks = [mix(ride(u), ride(u, 14, hand=(52, 20), wa=70), .8, steed=dict(legs='rear')), shoot(u, 20, 88, .4), w, shoot(u, 29, 92, 1, bob=-2), shoot(u, 27, 94, 0, bob=-2, mouth=1), shoot(u, 25, 94, .9, mouth=1), dict(shoot(u, 23, 95, 0, mouth=1), snap=1),
          ride(u, 8, hand=(54, 28), wa=60, off=(14, 38)), calm(u, ride(u, 0, hand=(54, 36), wa=66, bob=2), .4), ride(u)]
    return done(u, ks, 4)


def nalyotchik(u):
    """парфянский выстрел: конь уже скачет прочь, а он обернулся в седле и бьёт назад"""
    F = lambda g, **k: dict(steed=dict(flip=1, legs=g), **k)
    ks = [ride(u, 16, hand=(50, 22), wa=30), ride(u, 10, hand=(50, 26), wa=40, steed=dict(flip=1, legs='tuck')), shoot(u, 0, 84, 1, lean=-13, dx=2, **F('out', dy=-6)), shoot(u, 0, 84, 1, lean=-15, dx=0, **F('tuck')), shoot(u, 0, 86, 0, lean=-10, dx=-2, mouth=1, **F('out', dy=-6)),
          shoot(u, 0, 80, 0, lean=-8, dx=-5, **F('tuck')), ride(u, 0, hand=(53, 24), wa=40, off=(13, 36), lean=-4, dx=-5, dy=-5, steed=dict(flip=1, legs='out')), ride(u, 14, hand=(52, 28), wa=50, off=(14, 40), dx=-3), calm(u, ride(u, 0, hand=(54, 36), wa=66, bob=2), .4), ride(u)]
    return done(u, ks, 4)


# ---- аркан: петля падает на кадре 5, кадр 6 держится, пока она летит и затягивается, рывок на 7–8
def coil(n=3):
    """верёвка намотана на кулак, конец тянет к врагу"""
    def w(a, p, u):
        m = dress(u).get('m', 'rope')
        for i in range(n): a.l(m, 0, 3.4, -5, -3 + i * 3, 5, -4 + i * 3); a.l(m, 3, 1.8, -5, -3 + i * 3, 5, -4 + i * 3)
    return w


def arkanshchik(u):
    """стоит в стременах, петля свистит высоко над головой, потом наматывает верёвку на руку и дёргает всем телом"""
    S = lambda q, **kw: ride(u, **{**dict(bob=-10, hand=(43 + 2 * d(q)[0], -1), wa=0, away=True, orb=q, off=(8, 28), lean=5 * d(q)[0], mouth=1, steed=dict(stand=9)), **kw})
    w = S(262, lean=-10)
    ks = [mix(ride(u), w, .5, orb=120, steed=dict(stand=5)), S(10), w, S(40), S(180), ride(u, bob=-8, hand=(57, 22), wa=80, off=(6, 34), lean=14, dx=8, mouth=1, whip=4, steed=dict(stand=7)),
          ride(u, bob=-3, hand=(57, 27), wa=80, off=(43, 32), lean=3, dx=5, whip=4, w2=coil(), steed=dict(stand=3)),
          ride(u, 15, hand=(33, 38), wa=60, off=(20, 42), lean=-24, dx=-12, bob=2, mouth=1, w2=coil()), ride(u, 10, hand=(26, 40), wa=40, off=(14, 44), lean=-24, dx=-14, bob=2, mouth=1, w2=coil())]
    ks += [calm(u, ks[8], .6, whip=0)]; return done(u, ks, 5)


def zagonshchik(u):
    """крутит петлю сбоку, накидывает, разворачивает коня и уносится прочь, верёвка через плечо"""
    def loop(q):
        def w(a, p, u):
            m = dress(u).get('m', 'rope')
            with folk.flat(a, p):
                x, y = d(q); L = 15; a.l('white', 3, 2, *[c for e in range(20, 130, 12) for c in (d(q - e)[0] * 26, d(q - e)[1] * 26)]); folk.line(a, m, 1.4, 0, 0, x * L, y * L)
                with a.at(x * 24, y * 24, q): [ring(a, 0, 0, 6.4, 11, m, t, z) for t, z in ((0, 3.4), (3, 1.8))]
        return w
    S = lambda q, **kw: ride(u, **{**dict(hand=(56, 26), wa=0, off=(10, 38), lean=6, w2=loop(q)), **kw})
    w = S(250, hand=(50, 14), lean=-13, away=True, dx=-4)
    B = lambda g, dy, dx: ride(u, 0, hand=(50, 27), wa=-50, off=(42, 22), lean=20, bob=2, dx=dx, dy=dy, mir=1, mouth=1, w2=coil(2), steed=dict(legs=g))
    ks = [mix(ride(u), w, .5, w2=loop(160)), S(30), w, S(20), S(150), ride(u, hand=(60, 26), wa=84, off=(6, 34), lean=17, dx=8, bob=0, mouth=1, whip=4), ride(u, hand=(57, 29), wa=84, off=(44, 34), lean=-6, dx=3, whip=4, w2=coil(2)), B('out', -6, 4), B('tuck', -2, 12), ride(u, 8)]
    return done(u, ks, 5)


def master_arkana(u):
    """конь на дыбах, золотая петля вдвое шире, рывок обеими руками вверх через голову и об землю"""
    def loop(q):
        def w(a, p, u):
            with folk.flat(a, p):
                folk.side_(a, q); x, y = d(q); x, y = x * 13, y * 6; folk.line(a, 'gold', 1.6, 0, 0, x, y - 5); folk.trail(a, 38, 13, q, 150, 'gold'); [ring(a, x, y - 7, 25, 9, 'gold', t, z) for t, z in ((0, 4), (3, 2.2))]
        return w
    S = lambda T, q, **kw: ride(u, T, **{**dict(hand=(43, 1), wa=0, away=True, off=(9, 24), mouth=1, w2=loop(q)), **kw})
    w = S(26, 260)
    ks = [S(8, 80, hand=(46, 16)), S(18, 170), w, S(28, 20), S(20, 140), ride(u, 0, hand=(59, 24), wa=80, off=(7, 32), lean=18, dx=9, bob=1, mouth=1, whip=4, steed=dict(legs='kick')), ride(u, 0, hand=(57, 30), wa=84, off=(46, 38), lean=12, dx=5, bob=3, whip=4, w2=coil(2)),
          ride(u, 26, hand=(36, -2), wa=0, off=(26, 1), away=True, lean=-16, mouth=1, w2=coil(2), steed=dict(legs='kick')), ride(u, 0, hand=(22, 50), wa=200, off=(12, 50), lean=13, bob=3, dx=-2, mouth=1, w2=coil(2))]
    ks += [calm(u, ks[8], .6)]; return done(u, ks, 5)


# ================================================================ ловцы
def zverolov(u):
    """разбежался, прыгнул и метнул дротик сверху, как копьё"""
    w = K(u, hand=(20, 24), wa=74, off=(45, 28), lean=-15, bob=3, dx=-6, feet=((18, 58, 0), (48, 56, -24)), away=True, behind=True)
    ks = [mix(K(u), w, .5), dict(w, lean=-7, bob=1), w, dict(w, lean=-4, bob=0, dx=-1, dy=-3, feet=RUN, mouth=1), dict(w, hand=(22, 8), wa=86, lean=-12, bob=0, dx=5, dy=-17, feet=TUCK, mouth=1, behind=False),
          K(u, hand=(58, 24), wa=100, off=(5, 42), lean=17, dx=10, dy=-14, feet=FLY, away=True, mouth=1, arcs=[('linen', 38, 32, 36, -40, 90, 8)]),
          K(u, hand=(54, 46), wa=130, off=(4, 38), lean=22, dx=12, bob=4, feet=LUNGE), K(u, hand=(52, 46), wa=100, off=(6, 40), lean=15, dx=9, bob=4, feet=LUNGE)]
    ks += [back(u, ks[7], .55), K(u)]; return done(u, ks, 5, (5, 6, 7))


def kapkanshchik(u):
    """с размаху ставит капкан на землю, припав на колено, и с колена кидает топорик снизу"""
    def trap(k, y=0):
        def f(a, p, u):
            a.use('fxfront')
            with a.at(16, 54 + y, 0, 1, k): trappers.openjaw(a, 11)
        return f
    w = K(u, hand=(51, 52), wa=140, off=(16, 49), lean=9, bob=5, dx=0, feet=((6, 58, 62), (45, 58, 0)), extra=both(trap(.8), lambda a, p, u: [a.E('fur', 16 + k * x, 59, r, r * .7, vol=1) for k in (-1, 1) for x, r in ((15, 3), (21, 2))]))
    ks = [K(u, hand=(47, 26), wa=10, off=(12, 26), lean=-5, bob=0, feet=WIDE, extra=trap(1, -30)), K(u, hand=(44, 13), wa=-10, off=(16, 8), away=True, lean=-9, dy=-12, feet=TUCK, mouth=1, extra=trap(1, -48)), w,
          dict(w, hand=(22, 53), wa=230, lean=2, extra=trap(.8)), dict(w, hand=(40, 55), wa=170, lean=9, mouth=1, extra=trap(.8)),
          K(u, hand=(59, 30), wa=70, off=(10, 46), lean=6, dx=7, bob=4, feet=((6, 58, 62), (47, 58, 0)), mouth=1, arcs=[('linen', 36, 40, 37, 210, 72, 9)], extra=trap(.8)),
          K(u, hand=(54, 14), wa=20, off=(9, 42), lean=-4, dx=6, bob=3, feet=((8, 58, 50), (46, 58, 0)), away=True, extra=trap(.8)), K(u, hand=(52, 24), wa=20, off=(9, 44), lean=-2, dx=4, bob=3, feet=WIDE, extra=trap(.8))]
    ks += [back(u, ks[7], .55), K(u)]; return done(u, ks, 5, (5, 6, 7))


def zhelezny(u):
    """раскручивает капкан на цепи мельницей, два круга, и с топотом посылает вперёд"""
    def chain(q, tr=0, L=22):
        def w(a, p, u):
            with a.at(0, 0, -p.wa):
                x, y = d(q)
                for i in range(6 if tr else 0): l = [c for j in range(5) for c in (d(q - (16 + (i + j / 4) * (tr - 16) / 6))[0] * (L + 4), d(q - (16 + (i + j / 4) * (tr - 16) / 6))[1] * (L + 4))]; a.l('steel', 4 if i < 2 else 3 if i < 4 else 2, 3.4 - i * .4, *l)
                with a.at(0, 0, q): [a.E('iron', (i % 2) * .8 - .4, -3 - i * 3, 1.9 if i % 2 else 1.4, 1.4 if i % 2 else 1.9, vol=0, lift=1 + i % 2) for i in range(5)]; u.tool(a, -L - 9)
        return w
    P = lambda h, q, tr, **kw: K(u, hand=h, wa=0, off=(14, 41), mouth=1, **{**dict(feet=WIDE, w2=chain(q, tr)), **kw})
    w = P((52, 20), 236, 40, lean=-13, bob=3, dx=-4, feet=((18, 58, 0), (47, 56, -22)), away=True)
    ks = [mix(K(u), w, .5, w2=chain(170)), P((53, 36), 200, 0, lean=-5, bob=1), w, P((53, 17), 350, 120, lean=-7, bob=1, away=True), P((56, 25), 112, 140, lean=2, dx=2, bob=2), P((52, 20), 236, 140, lean=-8, bob=2, dx=0, feet=((20, 58, 0), (44, 46, -10)), away=True),
          P((51, 12), 352, 130, lean=-6, dy=-7, dx=5, feet=((18, 57, 20), (48, 46, -6)), away=True), K(u, hand=(60, 36), wa=92, off=(9, 41), lean=17, dx=11, bob=4, feet=LUNGE, mouth=1, arcs=[('steel', 40, 34, 40, -40, 86, 10)]),
          K(u, hand=(58, 42), wa=92, off=(8, 41), lean=19, dx=11, bob=4, feet=LUNGE)]
    ks += [back(u, ks[8], .6)]; return done(u, ks, 7, (7, 8), f0=3)


def titanov(u):
    """поднял гарпун над рогами двумя руками, взлетел и вонзает сверху вниз"""
    w = K(u, hand=(26, 1), wa=70, off=(10, 6), away=True, lean=-16, bob=3, dx=-6, feet=((16, 58, 0), (46, 56, -22)), mouth=1)
    ks = [mix(K(u), w, .5), dict(w, lean=-8, bob=1, hand=(30, 5), off=(13, 10)), w, dict(w, lean=-4, dx=0, dy=-4, feet=RUN), dict(w, hand=(32, 0), off=(18, 0), wa=84, lean=-10, dy=-20, dx=5, feet=TUCK), dict(w, hand=(34, -1), off=(20, -2), wa=104, lean=-2, dy=-24, dx=8, feet=FLY),
          K(u, hand=(50, 34), wa=140, off=(38, 26), away=True, lean=15, dy=-16, dx=3, feet=FLY, mouth=1, arcs=[('gold', 36, 30, 44, -30, 112, 11)]),
          K(u, hand=(54, 50), wa=130, off=(44, 50), lean=22, dx=12, bob=5, feet=((6, 58, 60), (50, 58, 0)), extra=lambda a, p, u: [a.E('fur', 34 + k * x, 59, r, r * .7, vol=1) for k in (-1, 1) for x, r in ((26, 3.6), (33, 2.4))]),
          K(u, hand=(52, 47), wa=80, off=(30, 48), lean=14, dx=8, bob=4, feet=((8, 58, 50), (48, 58, 0)))]
    ks += [back(u, ks[8], .6)]; return done(u, ks, 6, (6, 7, 8))


def brakoner(u):
    """кувырок из засады, замер в траве под плащом и выбросил нож из низкого выпада"""
    B = dict(hand=(40, 46), wa=120, off=(22, 48), lean=18, feet=((24, 50, 20), (40, 50, 0)), bob=2)
    w = K(u, hand=(10, 40), wa=-96, off=(41, 29), lean=14, bob=5, dx=-2, feet=((6, 58, 58), (46, 58, 0)), behind=True, sway=3)
    ks = [K(u, **B, spin=80, dy=-2, dx=-8), K(u, **B, spin=215, dy=-3, dx=-5), w, dict(w, hand=(16, 34), lean=8, dx=2),
          K(u, hand=(62, 34), wa=94, off=(2, 40), lean=23, dx=13, bob=5, feet=((-3, 57, 44), (50, 58, 0)), mouth=1, arcs=[('lime', 36, 40, 42, 200, 92, 9)]),
          K(u, hand=(46, 20), wa=20, off=(54, 40), lean=19, dx=14, bob=5, feet=((-3, 57, 44), (50, 58, 0)), mouth=1, arcs=[('steel', 32, 40, 42, -60, 86, 8)]),
          K(u, hand=(44, 26), wa=20, off=(50, 40), lean=15, dx=11, bob=5, feet=((2, 57, 40), (48, 58, 0))), K(u, hand=(46, 34), wa=20, off=(30, 42), lean=9, dx=6, bob=4, feet=WIDE)]
    ks += [back(u, ks[7], .55), K(u)]; return done(u, ks, 4, (4, 5, 6))


def setochnik(u):
    """взмахнул сетью над головой, закрыл ею обзор и из-под неё бросил трезубец в глубоком выпаде"""
    def net(x, y, q, s=1.):
        def f(a, p, u):
            a.use('fxfront')
            with a.at(x, y, q, s): [a.l('rope', 0, 3, 0, 0, *z) or a.l('rope', 3, 1.4, 0, 0, *z) for z in ((-16, 22), (-8, 27), (0, 29), (8, 27), (16, 22))]; [a.l('rope', 3, 1.4, *[c for i in range(-4, 5) for c in (i / 4 * w, h - abs(i) ** 1.6 * .5)]) for w, h in ((6, 10), (10, 17), (14, 24))]; [a.E('iron', X, Y, 2.4, 2.4, vol=1) for X, Y in ((-16, 23), (-8, 28), (0, 30), (8, 28), (16, 23))]
        return f
    w = K(u, hand=(26, 46), wa=82, off=(9, 5), away=True, lean=-13, bob=3, dx=-5, feet=((16, 58, 0), (46, 56, -20)), behind=True, extra=net(6, 2, -78))
    ks = [mix(K(u), w, .5), dict(w, lean=-7, off=(6, 18), extra=net(3, 16, -40)), w, dict(w, lean=-7, off=(17, 0), dx=-2, dy=-5, feet=RUN, mouth=1, extra=net(17, -3, -150)), dict(w, lean=2, off=(38, 14), dx=3, dy=-4, feet=RUN2, mouth=1, extra=net(43, 9, -84, 1.1)),
          K(u, hand=(60, 35), wa=92, off=(1, 34), lean=21, dx=14, bob=5, feet=((-3, 57, 44), (52, 58, 0)), mouth=1, extra=lambda a, p, u: [a.l('aqua', 4 - i % 2, 2, 20 - i * 2, 30 + i * 6, 54, 34 + i * 4) for i in range(4)]),
          K(u, hand=(60, 40), off=(0, 34), lean=22, dx=14, bob=5, feet=((-3, 57, 44), (52, 58, 0))), K(u, hand=(56, 42), off=(5, 38), lean=14, dx=9, bob=4, feet=LUNGE)]
    ks += [back(u, ks[7], .55), K(u)]; return done(u, ks, 5, (5, 6, 7))


def jab(u):
    """враг вплотную: копьё не бросает, а колет им с шагом вперёд и тянет обратно"""
    w = K(u, hand=(25, 38), wa=92, off=(42, 40), behind=True, lean=-9, dx=-5, bob=3, feet=((11, 58, 0), (43, 58, 0)))
    h = K(u, hand=(53, 37), wa=82, off=(31, 41), lean=17, dx=9, bob=4, feet=((4, 58, 50), (50, 58, 0)), mouth=1)
    ks = [mix(K(u), w, .55), w, dict(w, hand=(22, 38), lean=-12, dx=-7), dict(h, hand=(42, 38), lean=6, dx=2), h, dict(h, hand=(53, 37), dx=8), mix(h, K(u), .5)]
    ks = done(u, ks + [back(u, ks[-1], .6)], 4); ks[4].update(f=5, shot=0); return ks      # f 5: копьё осталось в руке, вылетающего снаряда нет


KICKS = {i + '=': (jab, engine.HIT) for i in ('lov_zverolov', 'lov_setochnik', 'lov_titanov')}
MOVES = dict(
    pa_pastukh=(pastukh, 5), pa_ukrotitel=(ukrotitel, 5), pa_psar=(psar, 5), pa_povelitel_stai=(povelitel, 5), pa_dressirovshchik=(dressirovshchik, 5), pa_khozyain_chudovishch=(khozyain, 5),
    pa_prashchnik=(prashchnik, 6), pa_shestovik=(shestovik, 5), pa_kamnemyot=(kamnemyot, 7), pa_kamneboy=(kamneboy, 4), pa_podzhigatel=(podzhigatel, 7), pa_gradoboy=(gradoboy, 4), pa_master_grada=(master_grada, 6), pa_metkiy_prashchnik=(metkiy, 5), pa_master_prashchi=(master_prashchi, 5),
    pa_metatel_bumeranga=(metatel, 4), pa_kryuchnik=(kryuchnik, 4), pa_master_kryuka=(master_kryuka, 4), pa_sryvatel=(sryvatel, 4), pa_vikhrevik=(vikhrevik, 4), pa_master_vikhrya=(master_vikhrya, 4), pa_ognekrut=(ognekrut, 4), pa_pugach=(pugach, 4), pa_yastrebnik=(yastrebnik, 4), pa_boevoy_metatel=(boevoy, 4),
    pa_kochevnik=(kochevnik, 5), pa_likhach=(likhach, 5), pa_sabelnik=(sabelnik, 5), pa_burya_stepi=(burya, 5), pa_konnyy_luchnik=(konnyy_luchnik, 4), pa_nalyotchik=(nalyotchik, 4), pa_arkanshchik=(arkanshchik, 5), pa_konnyy_zagonshchik=(zagonshchik, 5), pa_master_arkana=(master_arkana, 5),
    lov_zverolov=(zverolov, 5), lov_kapkanshchik=(kapkanshchik, 5), lov_zhelezny=(zhelezny, 7), lov_titanov=(titanov, 6), lov_brakoner=(brakoner, 4), lov_setochnik=(setochnik, 5))
# что у цели, когда игра (scripts/crit.gd) ещё показывает старое. act — рисунок в hero/critacts_folk.js
FX = dict(
    pa_master_grada=dict(w=320, late=430, shot=dict(hide=1), k=[['act', 0], ['fx', 0, 'shards_stone'], ['wave', 60, 'wave_dust'], ['fx', 300, 'shards_stone', -1], ['quake', 0, 8], ['quake', 260, 14], ['snd', -900, 'whirlwind*.7@1.2'], ['snd', 0, 'stone_hit@.8'], ['snd', 130, 'stone_hit@1.1'], ['snd', 260, 'stone_hit@.7+ice_hit'], ['snd', 400, 'stone_hit*.8@1.2']]),
    pa_master_prashchi=dict(w=340, shot=dict(pic='goldstone', trail='ffd45a', fast=1.5, flat=1), k=[['fx', 0, 'star_gold'], ['act', 0], ['fling', 0, 'nudge', 300], ['fx', 620, 'star_gold'], ['fx', 630, 'shards_gold'], ['wave', 640, 'wave_gold'], ['quake', 620, 14], ['snd', 0, 'gold_hit*.8@1.3'], ['snd', 620, 'gold_heavy@.8+stone_hit@.7']]))
