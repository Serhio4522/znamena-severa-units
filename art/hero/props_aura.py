"""Ауры: то, что боец даёт или отнимает всё время, видно на земле вокруг него. python -B hero/props_aura.py -> props_aura.png и props_aura.json
aura_<вид> — круг на земле радиуса 2 (рисуется с запасом, игра и страница растягивают под радиус), aup_<вид> — мелочь, которая летит над кругом.
Вид зависит от того, что аура делает: warm лечит, war — урон, guard — броня, ward — защита от магии, cold морозит, fear пугает, sight — дальность, pack — стая, clean — противоядие, bond — братство, bone — приказ мёртвым."""
import props
from props import *
from props import pic, main
from heroes import K, M
from kit import ramp
import numpy as np
props.P.clear(); props.SPEC.clear()
W, H, F_ = 150, 134, 1      # круг стоит неподвижно: он только чуть светлеет и темнеет, это делают игра и страница
Y, X = np.mgrid[0:H, 0:W]; U, V = (X - W / 2 + .5) / (W / 2 - 1), (Y - H / 2 + .5) / (H / 2 - 1); R = np.hypot(U, V); T = np.arctan2(V, U); TAU = math.tau
tri = lambda x: np.abs((x % 1) - .5) * 2                  # пила 1..0..1
rng = np.random.default_rng(7)
def ground(key, fps=5):
    def deco(fn):
        out = []
        for i in range(F_):
            c = np.zeros((H, W, 4)); fn(c, i / F_)
            im = np.zeros((N, N, 4), np.uint8); y0, x0 = (N - H) // 2, OX + 31 - W // 2
            ys, xs = max(0, y0), max(0, x0); q = c[ys - y0:ys - y0 + min(H, N - ys - 1), xs - x0:xs - x0 + min(W, N - xs - 1)]; im[ys:ys + q.shape[0], xs:xs + q.shape[1]] = q.clip(0, 255).astype(np.uint8); out.append(Image.fromarray(im))
        GROUND[key] = out; return fn
    return deco
GROUND = {}
def put(c, m, col, al): c[m] = (*col, al)
def disc_(c, col, a0, a1, e=.94, steps=4): k = np.floor((R / e).clip(0, 1) ** 2 * steps) / steps; m = R < e; c[m, :3] = col; c[m, 3] = (a0 + (a1 - a0) * k)[m]
@ground('cold')
def _(c, t):
    e = .88 + .05 * np.sin(11 * T) + .04 * np.sin(23 * T + 1); m = R < e; c[m] = (70, 140, 214, 74); c[(R < e) & (R > .55)] = (96, 170, 232, 92)
    P_ = np.random.default_rng(3).uniform(-1, 1, (30, 2)); D = np.sort(np.stack([np.hypot(U - x, (V - y)) for x, y in P_]), 0); put(c, m & (D[1] - D[0] < .03), (206, 240, 255), 150); put(c, m & (D[1] - D[0] < .012), (255, 255, 255), 190)
    s = e - .06 - .2 * (1 - tri(T * 17 / TAU)) ** 2 * (.6 + .4 * np.sin(T * 5)); put(c, m & (R > s), (170, 224, 255), 150); put(c, m & (R > e - .035), (240, 252, 255), 215)
    g = np.random.default_rng(int(t * 4)); [put(c, (np.abs(X - x) + np.abs(Y - y) < 3) & ((X == x) | (Y == y)) & m, (255, 255, 255), 235) for x, y in zip(g.integers(14, W - 14, 9), g.integers(14, H - 14, 9))]
@ground('fear', 4)
def _(c, t):
    e = .78 + .17 * np.abs(np.sin(4 * T + .6)) ** 1.5; m = R < e; n = np.sin(3 * T + 7 * R - TAU * t) + np.sin(5 * T - 9 * R + 1); c[m] = (34, 14, 58, 96); put(c, m & (n > .3), (58, 26, 96), 140); put(c, m & (n > 1.1), (106, 60, 168), 150)
    put(c, m & (R > e - .05), (150, 96, 224), 190); put(c, (R < .3), (20, 8, 38), 120)
@ground('warm', 4)
def _(c, t):
    disc_(c, (255, 208, 96), 62, 84); k = tri(T * 14 / TAU + t); put(c, (R < .9) & (k > .62) & (R > .24), (255, 232, 150), 104); put(c, (R < .9) & (k > .86) & (R > .3), (255, 250, 214), 140)
    put(c, np.abs(R - .92) < .022, (255, 244, 190), 225); put(c, (np.abs(R - .8) < .02) & (tri(T * 28 / TAU) > .5), (255, 236, 150), 190)
@ground('war')
def _(c, t):
    disc_(c, (196, 40, 44), 44, 92); q = 1 - tri(T * 18 / TAU); d_ = (.95 - R) / .24; put(c, (d_ > 0) & (d_ < 1) & (q < .5 * d_), (0, 0, 0), 0); m = (d_ > 0) & (d_ < 1) & (tri(T * 18 / TAU) > .42 + .58 * d_); put(c, m, (232, 72, 56), 190); put(c, m & (T * 18 / TAU % 1 > .5), (255, 150, 110), 215)
    put(c, np.abs(R - .95) < .024, (255, 176, 120), 220); r = .28 + .4 * t; put(c, np.abs(R - r) < .02, (255, 120, 84), 130 * (1 - t) + 40)
@ground('guard', 4)
def _(c, t):
    disc_(c, (84, 128, 188), 40, 78); b = (R > .78) & (R < .92); s = (T * 12 / TAU + t * .5) % 1; put(c, b & (s > .08) & (s < .92), (120, 164, 214), 150); put(c, b & (s > .08) & (s < .92) & (R > .885), (232, 244, 255), 215); put(c, b & (np.abs(s - .5) < .06), (240, 206, 110), 215); put(c, np.abs(R - .95) < .016, (190, 216, 246), 200); put(c, np.abs(R - .74) < .014, (190, 216, 246), 150)
@ground('ward', 4)
def _(c, t):
    disc_(c, (92, 84, 214), 46, 84); put(c, np.abs(R - .94) < .02, (196, 190, 255), 220); put(c, np.abs(R - .74) < .014, (196, 190, 255), 180)
    for o in (0, TAU / 6): k = np.cos((T + o) % (TAU / 3) - TAU / 6) * R; put(c, (np.abs(k - .365) < .013) & (R < .74), (160, 150, 255), 160)
    n = 16; a = ((T + math.pi) * n / TAU) % n; i = a.astype(int); x, y = ((a % 1) * 7).astype(int), ((R - .77) / .14 * 5).astype(int); G = np.random.default_rng(12).integers(0, 2, (n, 5, 7)); ok = (R > .77) & (R < .91) & (x > 0) & (x < 6); put(c, ok & (G[i, y.clip(0, 4), x] > 0), (230, 226, 255), 225); hot = (i + int(t * 4)) % 4 == 0; put(c, ok & hot & (G[i, y.clip(0, 4), x] > 0), (255, 255, 255), 255)
@ground('sight', 4)
def _(c, t):
    disc_(c, (70, 150, 84), 34, 60)
    for r in (.45, .7): put(c, (np.abs(R - r) < .012) & (tri(T * 20 / TAU) > .4), (170, 236, 150), 150)
    put(c, np.abs(R - .94) < .018, (206, 250, 176), 215); put(c, np.abs(R - (.2 + .74 * t)) < .014, (220, 255, 200), 130); put(c, (R > .84) & (R < .94) & (tri(T * 24 / TAU) > .8), (206, 250, 176), 190); put(c, (np.minimum(np.abs(U), np.abs(V)) < .012) & (R > .6) & (R < .94), (230, 255, 210), 200)
@ground('pack', 4)
def _(c, t):
    disc_(c, (176, 104, 44), 36, 74); a = (T * 9 / TAU) % 1; w = (a - .5) * 1.6 + (R - .84) * 1.8
    for o in (-.22, 0, .22): put(c, (np.abs(w - o) < .05 * (1 - ((R - .84) / .13) ** 2).clip(0, 1)) & (np.abs(R - .84) < .12), (255, 206, 120), 220)
    put(c, (np.abs(R - .95) < .016) & (tri(T * 36 / TAU) > .3), (240, 170, 84), 190)
@ground('clean', 5)
def _(c, t):
    disc_(c, (60, 170, 110), 40, 76); put(c, np.abs(R - .94) < .02, (190, 255, 200), 210); g = np.random.default_rng(5)
    for j in range(16): q, r = g.uniform(0, TAU), .25 + .6 * g.uniform() ** .6; s = .05 + .07 * ((t + g.uniform()) % 1); d_ = np.hypot(U - r * math.cos(q), V - r * math.sin(q)); put(c, np.abs(d_ - s) < .013, (206, 255, 214), 190); put(c, d_ < s - .02, (120, 226, 150), 70)
@ground('bond', 4)
def _(c, t):
    disc_(c, (226, 150, 70), 40, 74); n = 20; a = (T * n / TAU) % n; x, y = (a % 1 - .5) * TAU / n * .86, R - .86; e = a.astype(int) % 2 == 0; o = np.where(e, np.hypot(x / .17, y / .075), np.hypot(x / .17, y / .03)); put(c, (o < 1) & (o > .52), (255, 214, 120), 225); put(c, (o < 1) & (o > .52) & (y < -.02), (255, 250, 214), 235)
    k = np.sin(2 * T) * 0 + R; put(c, np.abs(k - (.7 - .4 * t)) < .014, (255, 220, 150), 120)
@ground('bone', 4)
def _(c, t):
    disc_(c, (60, 150, 110), 40, 84); n = 12; a = (T * n / TAU) % n; x, y = (a % 1 - .5) * TAU / n * .86, R - .86; b = (np.abs(x) < .13) & (np.abs(y) < .022); [b.__ior__(np.hypot(np.abs(x) - .14, y - z) < .034) for z in (-.026, .026)]; put(c, b, (236, 240, 214), 220); put(c, np.abs(R - .95) < .014, (150, 246, 190), 190); put(c, np.abs(R - (.2 + .6 * t)) < .016, (150, 246, 190), 120)

# ---- мелочь над кругом
def small(key):
    def deco(fn): pic('aup_' + key, 1)(lambda a, i, t: fn(a)); return fn
    return deco
@small('cold')
def _(a): [a.l('ice', 4 if j else 3, 1.4, -d(j * 60)[0] * 5, -d(j * 60)[1] * 5, d(j * 60)[0] * 5, d(j * 60)[1] * 5) for j in range(3)]; a.tone('white', 4, 0, 0)
@small('fear')
def _(a): a.E('viol', 0, -1, 4.6, 4.2, vol=1); a.R('viol', -2.4, 1, 4.8, 3.6, vol=1); [a.E(K, x, -.6, 1.3, 1.4, vol=0, ink=False) for x in (-1.9, 1.9)]
@small('warm')
def _(a): a.P('glow', -1.6, -5, 1.6, -5, 1.6, -1.6, 5, -1.6, 5, 1.6, 1.6, 1.6, 1.6, 5, -1.6, 5, -1.6, 1.6, -5, 1.6, -5, -1.6, -1.6, -1.6, vol=1)
@small('war')
def _(a): a.P('steel', 0, -9, 2, -5, 1.6, 3, -1.6, 3, -2, -5, vol=1); a.L('gold', 1.8, -3.6, 3.4, 3.6, 3.4, vol=0); a.L('red', 1.8, 0, 4, 0, 7, vol=0)
@small('guard')
def _(a): a.S('blue', -4.6, -5, 0, -6, 4.6, -5, 4.4, 1, 0, 6, -4.4, 1, vol=2); a.l('white', 4, 1.2, 0, -4, 0, 3); a.l('white', 4, 1.2, -2.6, -1.4, 2.6, -1.4)
@small('ward')
def _(a): a.P('viol', 0, -6, 4, 0, 0, 6, -4, 0, vol=1); a.l('white', 4, 1.2, 0, -3, 0, 3)
@small('sight')
def _(a): a.S('white', -6, 0, 0, -4, 6, 0, 0, 4, vol=0); a.E('emer', 0, 0, 2.4, 2.6, vol=0, ink=False); a.tone(K, 0, 0, 0)
@small('pack')
def _(a): a.E('amber' if 'amber' in M else 'gold', 0, 2, 3.4, 2.8, vol=1); [a.E('amber' if 'amber' in M else 'gold', x, y, 1.6, 1.8, vol=0) for x, y in ((-4, -1.6), (-1.5, -4), (1.5, -4), (4, -1.6))]
@small('clean')
def _(a): a.E('lime', 0, 0, 4, 4, vol=1); a.tone('white', 4, -1.4, -1.4)
@small('bond')
def _(a): a.S('ruby', 0, 5, -5, 0, -4.6, -3.6, -2.2, -4.4, 0, -2.4, 2.2, -4.4, 4.6, -3.6, 5, 0, vol=1); a.tone('white', 4, -2.4, -2.4)
@small('bone')
def _(a): a.L('bone', 2.2, -3, 3, 3, -3, vol=1); [a.E('bone', x, y, 1.9, 1.9, vol=1) for x, y in ((-4.4, 2.4), (-2.4, 4.4), (4.4, -2.4), (2.4, -4.4))]
for k_, l_ in GROUND.items(): P['aura_' + k_] = l_; SPEC['aura_' + k_] = 5
if __name__ == '__main__': main('aura')
