"""Ветка Духа: 18 бойцов. Тёмное фэнтези: бесплотные мертвецы. Тело просвечивает, вместо ног рваный саван и дым, внутри тлеет душа; оружие в руке настоящее."""
import math, sys
from pathlib import Path
_A = Path(__file__).resolve().parent.parent
sys.path[:0] = [str(_A), str(_A / 'skeleton')]; sys.path.append(str(_A / 'merchant'))
import numpy as np
import engine, rig
from engine import Fighter
from kit import d, INK, M, N, OY, ramp
from units import belt, chain, feather, burst, ring
import bows, fire
from skeletons import flames, horn, runner
K = INK
# краски духов: приглушённые и тёмные, контур почти чернильный, как у людей и скелетов
M.update(g_pit=ramp('04121a', '061a24', '0a2834', '0e3644', '144a58'), g_wisp=ramp('08202c', '0e4654', '1c8a92', '62d6ca', 'dcfff4'), g_pale=ramp('141b30', '2f3f5a', '5f7994', 'a3bccd', 'eaf5fa'), g_rime=ramp('0c1a34', '1b4068', '3a7caa', '86c2de', 'e2fbff'), g_deep=ramp('0a1024', '13264a', '22487c', '3f7ab0', '86bee0'),
         g_mourn=ramp('0b0918', '18142a', '2e2748', '4e4470', '8a7cb4'), g_dead=ramp('1e1a34', '463c60', '7c7098', 'b8b0ce', 'efeaf8'), g_bale=ramp('0a1c20', '143e3a', '34705e', '7cb692', 'dcf8d6'), g_ecto=ramp('0a1f20', '164440', '367862', '7fb996', 'e0fcdc'),
         g_rot=ramp('141a18', '2c4032', '5a7450', '9cb27c', 'e4eebc'), g_dun=ramp('121826', '2a3648', '50667a', '8ca4b0', 'd8e6e6'), g_hex=ramp('180a28', '3a165c', '70329e', 'b46ad8', 'f2ccff'), g_char=ramp('140812', '34101c', '661c24', 'a23a2c', 'e87844'),
         g_gale=ramp('0c1228', '1c2a50', '36528a', '6c94c4', 'c8e6f8'), g_kin=ramp('24121a', '6e3f22', 'b98236', 'eec872', 'fffbd4'))


# ------------------------------------------------------------------ старые детали: ими пользуются и другие ветки, не менять
def robe(a, p, mat, w=12, wide=18, lo=60, trim=None, top=32, n=4, soft=False):
    s = p.sway * 1.8; e = []
    for i in range(n * 2 + 1): t = i / n / 2; e += [31 + wide - 2 * wide * t + s, lo - (9 if i % 2 else 0) * (.38 if soft else 1) - abs(t - .5) * 7 + (i * 5 % 3) * (not soft)]
    a.P(mat, 30 - w, top + 2, 26, top - 1, 36, top - 1, 31 + w, top + 2, *e, vol=4)
    if trim: a.l(trim, 3, 1.4, *e)


def icicle(a, x, y, L, q=0, mat='ice', w=2.2):
    with a.at(x, y, q): a.P(mat, -w, 0, w, 0, .4, L, vol=1); a.l(mat, 4, 1, -w * .4, 1, 0, L * .6)


def flake(a, x, y, r, q=0, mat='ice', w=1.6):
    for i in range(3):
        u, v = d(q + i * 60); a.l(mat, 4, w, x - u * r, y - v * r, x + u * r, y + v * r)
        for k in (-1, 1):
            for j in (-1, 1): m, n = d(q + i * 60 + j * 45 + (180 if k < 0 else 0)); a.l(mat, 3, 1, x + u * r * .55 * k, y + v * r * .55 * k, x + u * r * .55 * k + m * r * .3, y + v * r * .55 * k + n * r * .3)


def snow(a, p, r=25, lanes=6, m=3):
    """снег медленно кружит и падает вокруг самого бойца, не выходя за его клетку; ближние снежинки проходят перед ним.
    На каждой дорожке m одинаковых снежинок: за цикл каждая доходит до места следующей, поэтому повтор не виден"""
    for i in range(lanes * m):
        k = i % lanes; t = ((p.t + i // lanes) / m + k * .39) % 1; q = k * 6.28 / lanes + t * 2.6
        x = 31 + r * (.6 + .4 * min(1, t * 2.5)) * math.cos(q); y = -12 + 71 * t + 3 * math.sin(q); a.use('fxfront' if math.sin(q) > 0 else 'fxback')
        if t > .94: a.tone('white', 3, x - 1, y, x + 1, y)              # легла на землю и тает
        elif k % 3 == 0: flake(a, x, y, 2.6, q * 40, w=1)
        elif k % 3 == 1: a.star(x, y, 'white', 1)
        else: a.tone('white', 4, x, y, x + 1, y)
    a.use('fxback')


def zigzag(a, x, y, x2, y2, mat='glow', n=4, w=2.4, seed=0):
    pts = []
    for i in range(n + 1): t = i / n; k = 0 if i in (0, n) else (4 if (i + seed) % 2 else -4); q = math.hypot(x2 - x, y2 - y) or 1; pts += [x + (x2 - x) * t - (y2 - y) / q * k, y + (y2 - y) * t + (x2 - x) / q * k]
    a.l(mat, 2, w + 1.4, *pts); a.l(mat, 4, w * .6, *pts)


def next_x(u):
    """середина соседней клетки"""
    return 30 + 62 / u.size


def buddy(a, x, y, mat='blue', ghost=False):
    if a.nofolk: return
    a.L('brown', 2.8, x - 3, y - 8, x - 3, y, vol=1); a.L('brown', 2.8, x + 3, y - 8, x + 3, y, vol=1); a.R(mat, x - 5, y - 20, 11, 13, vol=2); a.E('skin', x, y - 26, 6, 6, vol=2); a.S('steel', x - 7, y - 27, x - 5, y - 33, x, y - 35, x + 5, y - 33, x + 7, y - 27, vol=2); a.tone(K, 0, x - 2, y - 25, x + 2, y - 25)


def thing(a, i, x, y, q=0, s=1):
    """домашняя утварь, которой швыряются духи"""
    with a.at(x, y, q, s):
        i %= 8
        if i == 0: a.S('rust', -4, -3, 4, -3, 5.4, 2, 3, 6, -3, 6, -5.4, 2, vol=2); a.L('rust', 2, -4, -4, 4, -4, vol=1)            # горшок
        elif i == 1: a.L('wood', 1.8, -3, -6, -3, 6, vol=1); a.L('wood', 1.8, 3, 0, 3, 6, vol=1); a.L('wood', 2.4, -3, 0, 4, 0, vol=1); a.L('wood', 1.8, -3, -5, -3, -1, vol=0)   # стул
        elif i == 2: a.P('red', -5, -4, 4, -4, 5, 4, -4, 4, vol=1); a.l('paper', 3, 1.4, -4, 3, 4, 3); a.tone('gold', 3, -1, -1, 1, -1)                       # книга
        elif i == 3: a.E('silver', 0, 0, 5, 5, vol=1); a.E('silver', 0, 0, 2.6, 2.6, vol=1)                                                              # тарелка
        elif i == 4: a.L('steel', 1.8, 0, 6, 0, -3, vol=0); a.E('steel', 0, -5, 2.4, 3, vol=1)                                                           # ложка
        elif i == 5: a.S('green', -2.4, -1, -1.4, -3, -1.4, -7, 1.4, -7, 1.4, -3, 2.4, -1, 2.6, 6, -2.6, 6, vol=1)                                       # бутыль
        elif i == 6: a.P('dfur', -6, -3, 5, -5, 6, 3, -4, 5, vol=2); a.l('dfur', 1, 1.2, -3, 0, 3, -1)                                                   # обломок
        else: a.L('wood', 3.4, -8, 2, 8, -2, vol=1); a.P('wood', 8, -4, 11, -3, 8, 0, vol=0)                                                             # доска


def orbit(a, p, ids, r=30, ry=9, y=34, s=1, sp=1, front=True, back=True):
    for i, k in enumerate(ids):
        q = 6.28 * (p.t * sp + i / len(ids)); z = math.sin(q)
        if (z >= 0 and front) or (z < 0 and back): thing(a, k, 31 + r * math.cos(q), y + ry * z + 3 * math.sin(q * 2 + i), q * 57 + i * 40, s * (1 + .16 * z))


def circle(a, p, k, r=26, ry=10, y=44, s=.85, n=3):
    """n одинаковых вещей спокойно ходят полным кругом: спереди видны, сзади прячутся за бойца. За цикл каждая доходит
    до места следующей, поэтому круг не прерывается"""
    if p.pose == 'skill': return                              # в умении кружит уже всё подряд
    for i in range(n):
        q = 6.283 * (p.t + i) / n; z = math.sin(q); a.use('fxfront' if z > 0 else 'fxback'); thing(a, k, 31 + r * math.cos(q), y + ry * z, q * 57.3, s * (1 + .15 * z))
    a.use('fxback')


# ------------------------------------------------------------------ бесплотное тело
def glass(a, u, p):
    """тело просвечивает: плечи плотнее, к подолу всё редеет и тает; лицо и кисти почти плотные, оружие целое"""
    y = np.mgrid[0:N, 0:N][0] - OY - (p.dy + p.bob) * .5; t = np.floor(np.clip((y - u.thin) / (66 - u.thin), 0, .999) * 6) / 5
    for n, hi, lo in (('back', 205, 60), ('legs', 215, 50), ('body', 232, 120), ('armL', 226, 160), ('armR', 226, 160), ('off', 240, 200), ('arm', 240, 200), ('head', 246, 110)):
        L = a.layers[n]; L[..., 3] = (L[..., 3] * ((hi + (lo - hi) * t) / 255)).astype(np.uint8)


def veil(a, u, p):
    plain = a.compose; done = []
    if p.away and p.pose in ('attack', 'skill'): a.order.remove('arm'); a.order.insert(a.order.index('head'), 'arm'); u.kind == 'swing' and (a.order.remove('weapon'), a.order.insert(a.order.index('head'), 'weapon'))      # рука влево вверх идёт за головой, лицо видно
    def compose(*z):
        if not done: done.append(1); glass(a, u, p)
        return plain(*z)
    a.compose = compose


def rags(a, p, mat, w=12, wide=16, top=33, lo=60, n=6, seed=1, trim=None, fold=True, dx=0):
    """рваный саван: полосы разной длины, между ними пустота"""
    s = p.sway * 1.5 - p.stride * 2.4; e = []; f = []
    for i in range(n * 2 + 1):
        t = i / n / 2; r = (i * 37 + seed * 53) % 11 / 11; k = 1 - 2 * t; x = 31 + dx + wide * k + s * (.7 + .5 * r) - 1.5; y = lo - abs(k) * 4 - r * 5 if i % 2 == 0 else lo - 9 - r * 5 - abs(k) * 2
        e += [x, y]; i % 2 and f.append((x, y))
    a.P(mat, 31 + w, top + 3, 31 + w * .5, top - 1, 30 - w * .5, top - 1, 30 - w, top + 3, *[v for i in range(len(e) // 2 - 1, -1, -1) for v in e[2 * i:2 * i + 2]], vol=4)
    if fold: [a.l(mat, 1, 1.3, x, y - 1, x + (31 - x) * .22 - .6, y - 9 - i % 2 * 4) for i, (x, y) in enumerate(f)]
    if trim: a.l(trim, 3, 1.4, *e)


def fume(a, p, mat, w=11, top=45, L=64, n=4, seed=0, lift=0):
    """дым вместо ног: языки сносит назад, к концу они сходят на нет"""
    s = p.sway * 1.8 - p.stride * 4
    for i in sorted(range(n), key=lambda i: -abs(i - (n - 1) / 2)):
        k = (i / (n - 1) * 2 - 1) if n > 1 else 0; h = L - abs(k) * 5 - (i * 5 + seed) % 4 * 1.4; q = math.sin(p.t * 6.283 + i * 1.9 + seed) * 1.1; x = 30.6 + k * w * .68; b = w * 1.25 / n + 1.4; m = (top + h) / 2
        a.S(mat, x - b, top, x + b, top, x + b * .9 + s * .3 + 1, m, x - 1 + s + q, h - 3, x - 5 + s + q, h, x - 3 + s + q, h - 4, x - b * .8 + s * .3, m + 1, vol=2, lift=lift)


def soulcage(a, p, mat, core, y=40, s=1):
    """сквозь тело видны рёбра и тлеющая душа"""
    with a.at(31, y, 0, s), a.at(-31, -40):
        a.S(M[mat][0], 22.6, 34, 31, 32.4, 39.4, 34, 39, 42, 35, 48, 27, 48, 23, 42, vol=0, ink=False)
        r = 1 + .12 * math.sin(p.t * 6.283); a.E(core, 31, 40, 3.4 * r, 4.6 * r, vol=0, ink=False, lift=0); a.E(core, 31, 40, 1.8, 2.8, vol=0, ink=False, lift=2)
        for i, (v, q) in enumerate(((35, 7), (38.4, 6.6), (41.8, 5.4))):
            for k in (-1, 1): a.l(mat, 3 if k < 0 else 2, 1.4, 31 + k * 1.6, v, 31 + k * q, v + .6, 31 + k * (q - .6), v + 2)
        a.l(mat, 3, 1.4, 31, 33, 31, 36.4); a.l(mat, 2, 1.4, 31, 44, 31, 47)


def visage(a, p, mat, eye, look='sad', mouth='line', hollow=True, old=False, lady=False):
    """мёртвое лицо в три четверти: впалые щёки, тёмные глазницы, огоньки вместо глаз"""
    m = 3 if p.mouth else 1.2 if p.hurt else 0
    a.S(mat, 20.6, 22, 23, 15, 31, 12, 39.6, 14, 43.4, 21, 42.4, 27, 39.4, 32.4, 36, 36.6 + m, 30, 36.6 + m, 25, 32.4, 21.4, 27, vol=3)
    if hollow: a.flat(mat, 1, 22.6, 27, 26.6, 29, 28, 33.6, 25.4, 32); a.flat(mat, 1, 42, 26.4, 38.4, 29, 37.4, 33.4, 39.8, 31.4)
    o = dict(sad=(1.6, -1.2), mad=(-1.6, 1.6), wide=(0, 0))[look]
    a.S(K, 22.8, 21 + o[0], 25.4, 18.4, 29, 18.6 + o[1], 30.8, 22, 28.8, 25.6, 24.8, 25.4, vol=0, ink=False); a.S(K, 34.4, 22, 35.6, 18.6 + o[1], 39.4, 18.2, 42.2, 21 + o[0], 41, 25, 36.8, 25.6, vol=0, ink=False)
    if not (p.blink or p.hurt):
        for x in (27, 38): a.flat(eye, 2, x - 1, 21, x + 2, 21, x + 2, 24, x - 1, 24); a.tone(eye, 4, x, 21, x, 22)
    a.l(mat, 3, 1.2, 32.6, 20, 32.8, 25.4); a.tone(K, 0, 31, 27, 34, 27)
    if lady: a.l('g_dun', 1, 1.4, 23.6, 18.6, 27, 16.8, 30, 17.4); a.l('g_dun', 1, 1.4, 35.6, 17.4, 39, 16.6, 42, 18.4); a.S('wine', 29.6, 31.4, 31.6, 30.4, 33, 31, 34.6, 30.2, 36.6, 31.2, 33.4, 33 + m, vol=0, ink=False); a.l(K, 0, 1, 30.6, 31.6, 35.6, 31.4)
    elif mouth == 'line': a.S(K, 29, 31, 33, 30.4, 37, 31, 36, 32.4 + m, 30, 32.4 + m, vol=0, ink=False)
    elif mouth == 'moan': a.S(K, 30, 30.4, 33, 29.4, 36, 30.4, 36, 33.6 + m, 33, 35 + m, 30.4, 33.6 + m, vol=0, ink=False)
    elif mouth == 'scream': a.S(K, 28.6, 29, 33, 28, 37.6, 29, 37.4, 35 + m, 33, 38 + m, 29, 35 + m, vol=0, ink=False); [a.tone('white', 3, x, 29) for x in (31, 33, 35)]
    elif mouth == 'teeth':
        a.S(K, 26, 28.6, 33, 30, 40, 28, 39, 32 + m, 33, 34 + m, 27.4, 32.6 + m, vol=0, ink=False)
        for x in (28, 30.6, 33.2, 35.8, 38): a.P('white', x - 1, 29.4, x + 1.4, 29.4, x + .2, 32, vol=0, ink=False)
    if old: a.l(mat, 1, 1, 22.4, 26.6, 25, 27.6); a.l(mat, 1, 1, 41.6, 26.4, 39.4, 27.4); a.l(mat, 1, 1, 27, 15.6, 37, 15.4)


def cowl(a, p, mat, peak=0, deep=None, trim=None, rag=True):
    """глубокий рваный капюшон"""
    s = p.sway * .8
    a.S(mat, 13.4, 34, 13, 21, 18, 10, 26, 4 - peak * .4, 31, 2.6 - peak, 39, 5, 45.6, 12, 48, 23, 46.6, 34, 41, 39, 21, 39, vol=4)
    if rag: a.P(mat, 13.6, 30, 10.6 + s, 36, 13 + s, 38, 12.4 + s, 43, 17, 40, 18, 44 + s * .5, 22, 39, 20, 32, vol=2); a.P(mat, 47.4, 29, 49.6 + s, 35, 47.4 + s, 40, 44, 38.6, 41.6, 42, 40.6, 36, vol=2)
    a.S(deep or M[mat][0], 18.6, 33, 18.6, 21, 23.6, 13.4, 32.4, 10.6, 41, 13.6, 45, 23, 44, 33, 38.6, 38, 24, 38, vol=0, ink=False)
    a.l(mat, 1, 1.4, 15.6, 31, 15.8, 21, 20, 12.4); a.l(mat, 1, 1.4, 30, 4.4 - peak, 29, 9.4)
    if trim: a.l(trim, 3, 1.4, 18.4, 32, 18.4, 21, 23.6, 13, 32.4, 10.2, 41, 13, 45, 22.6, 44.4, 32)


def blazing(a, p, mat, l, hot=0, ink=True):
    """живое пламя одним целым: языки разной высоты растут вверх и чуть назад, гнутся волной снизу вверх, сужаются и срываются искрами; внутри друг друга не обводятся.
    l — (x, y, высота, ширина, назад, доля петли); hot — насколько светлее"""
    A, B, C, H, e, f = a.mat; D = A * H - B * C or 1; yy, xx = np.mgrid[0:N, 0:N]; u, v = xx + .5 - e, yy + .5 - f; X = (H * u - C * v) / D; Y = (A * v - B * u) / D; F = np.full((N, N), -1.); t = p.t * math.tau
    for x, y, h, w, b, z in l:
        q = t + z * math.tau; h = h * (1 + .1 * math.sin(q)); c = (y - Y) / h; k = np.clip(c, 0, 1); bend = -b * k ** 1.6 + w * k * (.95 * np.sin(q - 3.8 * k) + .25 * math.sin(q))
        r = w * np.maximum(1e-3, (1 - k) ** .85 * (1 + .45 * np.sin(3.14 * k))); g = np.where((c > -.3) & (c < 1), 1 - np.hypot((X - x - bend) / r, np.minimum(c, 0) * 3), -1); F = np.maximum(F, np.where(g > 0, .78 * g + .34 * (1 - k) ** 1.4, -1))
        s = (p.t + z) % 1
        top = a.img; a.use('fxback')
        if s < .8: a.tone(mat, 3 if s < .4 else 2, *[n for o in ((0, 0), (0, -1), (1, 0))[:3 if s < .3 else 2 if s < .55 else 1] for n in (x - b * (1 + .3 * s) + 1.5 * math.sin(q) + o[0], y - h - 3 - 8 * s + o[1])])      # искра
        a.img = top
    on = F > 0; g = on.copy(); g[1:] |= on[:-1]; g[:-1] |= on[1:]; g[:, 1:] |= on[:, :-1]; g[:, :-1] |= on[:, 1:]
    if ink: a.img[g & ~on] = tuple(int(n * .62 + m * .38) for n, m in zip(M[mat][0], INK)) + (255,)
    col = np.array(M[mat], np.uint8)[np.clip(sum((F > n).astype(int) for n in (.2 - hot, .46 - hot, .74 - hot, .95 - hot)), 0, 4)]; a.img[on, :3] = col[on]; a.img[on, 3] = 255


def frostbreath(a, p, x, y, n=2):
    """морозный пар изо рта: клуб выходит, растёт и рассыпается точками. Рисуется вместе с головой"""
    if p.pose in ('death', 'turn') or p.away: return
    top = a.img; a.use('fxfront')
    for i in range(n):
        t = (p.t + i / n) % 1; X = x + 12 * t; Y = y - 4 * t * t + math.sin(6 * t)
        if t < .6: r = .8 + 2.6 * t; a.E('mist', X, Y, r * 1.5, r * .7, vol=0, ink=False, lift=1); a.E('mist', X + r * .8, Y - r * .6, r * .8, r * .6, vol=0, ink=False, lift=2)
        else: [a.tone('mist', 3, X + u * (1 + t), Y + v) for u, v in ((-2, 0), (0, -2), (2, 0), (3, -2))]
    a.img = top


class Ghost(Fighter):
    hover = 3; dies = 'dissolve'; arm = 'sleeve'; aw = 7.6; mat = 'g_pale'; sleeve = 'g_pale'; glove = 'g_pale'; smear = 'ice'; fade = 99; thin = 51; offfree = True; kind = 'punch'
    hand = (47, 47); off = (15, 48); wa = 0; wlen = 8; reach = 13; blend = True
    def fist(self, a, p):
        self.openhand(a, p.fh - p.wa) if self.kind == 'punch' and p.pose in ('idle', 'walk', 'hurt', 'death', 'turn') else self.palm(a)
        if getattr(p, 'j', None) is not None and a.nofolk != 2:                                     # след удара рисует сам боец: у каждого свой
            top = a.img
            with a.at(0, 0, -p.wa), a.at(-p.hand[0], -p.hand[1]): a.use('smear'); self.strike(a, p, p.j)
            a.img = top
    def wind(self, k):
        if 'th' not in k: return
        k['j'] = rig.BLOW[k['f']] if k['pose'] == 'skill' else k['f']; k['sw'] = k['smear'] if isinstance(k['smear'], tuple) else None; k['smear'] = None; j = k['j']; x, y = d(k['th'])
        if self.kind in ('swing', 'throw') and j in (1, 2) and x > 0 and y > -.5: k['hand'] = (k['hand'][0] + (20 if y < .5 else 11), k['hand'][1] - (6 if y < .5 else 4))      # на замахе кисть над плечом, лицо открыто
        if self.kind == 'beat' and j in (3, 6): k['wa'] = -12; k['hand'] = (k['hand'][0] + 3, k['hand'][1] - 2)
        self.stance(k, j)
    def stance(self, k, j): pass                                # поправить позу удара; j — кадр удара 0–7, попадание на 4
    def strike(self, a, p, j): pass
    def legs(self, a, p): veil(a, self, p); self.smoke(a, p)
    def smoke(self, a, p): fume(a, p, self.mat)


def arcpts(p, r0, r1, n=14, a0=None, a1=None):
    """дуга клинка: внешняя и внутренняя кромка"""
    q0, q1 = p.sw if a0 is None else (a0, a1); o = getattr(p, 'sh', (0, 0)); cx, cy = rig.SH[0] - 3 + o[0], rig.SH[1] + 1 + o[1]; out, inn = [], []
    for i in range(n + 1): t = i / n; x, y = d(q0 + (q1 - q0) * t); out.append((cx + x * r1, cy + y * r1)); R = r1 - (r1 - r0) * math.sin(math.pi * min(1, t * .62)) ** 1.2; inn.append((cx + x * R, cy + y * R))
    return out, inn


def sweep(a, u, p, mat, w=11, extra=0, hot=None):
    """след оружия серпом: тёмная кромка, свет, белая грань"""
    R = 13 + u.wlen + extra; out, inn = arcpts(p, R - w, R); f = lambda l: [v for q in l for v in q]
    a.flat(mat, 2, *f(out), *f(inn[::-1])); mid = [(x + (X - x) * .5, y + (Y - y) * .5) for (x, y), (X, Y) in zip(out, inn)]; a.flat(mat, 3, *f(out[3:]), *f(mid[3:][::-1])); a.l(hot or mat, 4, 1.4, *f(out[5:])); return out, inn


# ================================================================== тир 0
class Ogonyok(Ghost):
    id, name, tier, skill = 'ogonyok', 'Огонёк', 0, 'Бесплотный'
    size = .86; mat = 'g_wisp'; sleeve = 'g_wisp'; glove = 'g_wisp'; smear = 'aqua'; halo = 'g_wisp'; arm = 'none'; offfree = False; hand = (44, 45); off = (17, 45); hover = 6; tall = True; thin = 64
    look = 'Блуждающий болотный огонёк: живое холодное пламя с голодными глазами. Лица у него нет, только провалы, сквозь которые видно тьму. Снизу тянется хвост, как у сорванной с фитиля искры.'

    def palm(self, a): pass
    def openhand(self, a, ang): pass
    def offhand(self, a, p): pass
    def smoke(self, a, p): pass
    def back(self, a, p):                                       # хвост вниз, поверх него одно живое пламя с тремя языками
        k = .8 if p.pose == 'death' else 1; t = p.t * 6.283; w = math.sin(t); v = math.sin(t - 1.2); u = math.sin(t - 2.4)
        blazing(a, p, 'g_wisp', [(31, 40, 47 * k, 15.4, 5, 0), (20.4, 38, 27 * k, 7, 6, .4), (41.6, 38, 24 * k, 6.6, 1, .72)] + [(31 + z * 20.6, 45 + 2 * math.sin(t + z), 15 * k, 4.4, 2, .5 + z * .2) for z in (-1, 1)], .06)      # по бокам два огонька вместо рук
        a.S('g_wisp', 19.6, 47, 31, 49, 42.4, 47, 39 + w, 54, 35 + 2 * v, 59, 33.4 + 4 * u, 65, 28.6 + 5 * u, 71, 28.6 + 3 * u, 64, 25 + 2 * v, 59, 22 + w, 54, vol=2)
        a.S('g_wisp', 20.6, 43, 41.4, 43, 39.6, 49, 34, 52.4, 28, 52.4, 22.4, 49, vol=0, ink=False)
    def body(self, a, p): pass
    def head(self, a, p):
        m = 5 if p.mouth or getattr(p, 'j', None) in (3, 4, 5) else 0; w = math.sin(p.t * 6.283); D = 'g_pit'
        a.S('g_wisp', 19.4, 36, 20.6, 27, 25, 21, 31.4, 15 + w, 37, 20.4, 42.4, 26, 43.6, 35, 42, 43 + m * .5, 35.6, 49.6 + m * .7, 28, 49.6 + m * .7, 21.6, 44 + m * .5, vol=0, lift=1, ink=False); a.S('g_wisp', 22, 36, 23, 29, 27.4, 26.4, 31.6, 29, 36.4, 26.6, 40.6, 29.6, 41.4, 35, 38.6, 41, 36, 46 + m, 28, 46 + m, 25, 41, vol=0, lift=2, ink=False)      # светлое нутро пламени
        if p.blink or p.hurt: [a.l(D, 0, 2.2, x - 3.6, 33.6 + k * 1.4, x + 3.6, 33.6 - k * 1.4) for x, k in ((26, -1), (37.4, 1))]
        else:
            for x, k in ((26, 1), (37.4, -1)):                    # раскосые провалы глаз, внутри уголёк
                a.S(D, x - k * 4.8, 28.4, x + k * 1.4, 31, x + k * 4.4, 35, x + k * 2, 38.4, x - k * 2.8, 38, x - k * 5, 33.6, vol=0, ink=False); a.R('white', x - 1, 34 + w * .3, 2.2, 2.2, vol=0, ink=False)
        a.S(D, 24, 41, 27, 42.6, 29, 41.4, 31.6, 43, 34.4, 41.4, 36.6, 42.6, 39.6, 41, 37.4, 45 + m, 32, 46.4 + m * 1.4, 26.6, 45 + m, vol=0, ink=False)      # рваный рот
        if m: [a.P('g_wisp', x - 1.6, 47.4 + m * .8, x, 43.6 + m * .6, x + 1.6, 47.4 + m * .8, vol=0, ink=False, lift=2) for x in (29, 34)]
    def aura(self, a, p):
        for i in range(4): t = (p.t + i / 4) % 1; x = (6, 55, 14, 49)[i]; a.R('aqua', x, 36 - 30 * t, 2, 2, vol=0, ink=False, lift=1) if t < .85 else None
    def tweak(self, k): f = k['f']; k['dx'] = (0, -2, 8, 24, 40, 54, 40, 20, 4, 0)[f]; k['diss'] = (0, .1, .25, .3, .3, .1, .25, .2, .06, 0)[f]
    def strike(self, a, p, j):                                  # язык холодного огня хлещет сквозь врага
        x, y = d(p.th); hx, hy = p.hand; L = {3: 12, 4: 30, 5: 24, 6: 9}.get(j)
        if not L: return
        with a.at(hx, hy, p.th - 90):
            q = (j % 2) * 2 - 1
            a.S('aqua', -4, 0, 2, -7, L * .4, -5.6 - q, L * .7, -3 + 2 * q, L + 4, q * 2, L * .7, 3 + 2 * q, L * .4, 6 - q, 2, 7, vol=3, lift=-1); a.S('aqua', 0, 0, L * .3, -3, L * .8, q, L * .3, 3.4, vol=0, ink=False, lift=1); a.S('white', 0, -1, L * .5, -.6, L * .5, 1, 0, 1.4, vol=0, ink=False)
            if j in (4, 5): [a.E('aqua', L * (.5 + .16 * i), (-9, 9, -7)[i] * (1 + (j - 4) * .3), 1.8, 1.8, vol=0, ink=False, lift=1) for i in range(3)]
    def fx(self, a, p):                                         # проходит сквозь чужого бойца
        with a.at(-p.dx * .6, 0):
            x = 60; a.L('brown', 2.6, x - 2, 52, x - 3, 60, vol=1); a.L('brown', 2.6, x + 3, 52, x + 4, 60, vol=1); a.R('wine', x - 5, 40, 11, 13, vol=2); a.E('skin', x, 34, 6, 6, vol=2); a.S('steel', x - 7, 33, x - 5, 27, x, 25, x + 5, 27, x + 7, 33, vol=2)
            a.tone(K, 0, x - 3, 35, x + 1, 35) if p.f in (3, 4, 5, 6) else a.l(K, 0, 1, x - 4, 35, x - 2, 35); a.star(x + 8, 24, 'aqua', 2) if 3 <= p.f <= 6 else None


# ================================================================== мороз
class Prizrak(Ghost):
    id, name, tier, skill = 'prizrak', 'Призрак', 1, 'Ледяное касание'; sk = 'blow'; far = (1,); land = 5
    size = .92; mat = 'g_pale'; halo = 'g_pale'; aw = 7.6
    look = 'Мертвец в истлевшем саване. Сквозь тело видны рёбра и холодный свет на месте сердца. От его руки стынет кровь.'

    def smoke(self, a, p): fume(a, p, 'g_pale', 13, 46, 68, 4)
    def back(self, a, p): rags(a, p, 'g_dun', 12, 17, 33, 64, 6, 3)
    def body(self, a, p):
        rags(a, p, 'g_pale', 12, 14, 33, 63, 4, 1); soulcage(a, p, 'g_pale', 'ice', 45)
        a.S('g_pale', 17.6, 38, 19, 32, 25, 31, 23, 38, 24, 47, 21, 51, 18, 45, vol=2); a.S('g_pale', 44, 38, 42.4, 32, 37, 31, 39.4, 38, 38.4, 47, 41, 51, 44, 45, vol=2); a.L('linen', 1.8, 20, 52, 31, 54, 42, 52, vol=0); a.L('linen', 1.6, 34, 53.6, 35 + p.sway, 60, vol=0)
    def head(self, a, p): cowl(a, p, 'g_pale'); visage(a, p, 'g_pale', 'ice', 'sad', 'moan')
    def stance(self, k, j):                                     # рука вытягивается и проходит врага насквозь
        if j in (4, 5): x, y = d(k['th']); L = 7 if j == 4 else 5; k['hand'] = (k['hand'][0] + x * L, k['hand'][1] + y * L)
    def strike(self, a, p, j):
        if j < 4 or j > 6: return
        x, y = d(p.th); hx, hy = p.hand
        with a.at(hx, hy, p.th - 90):
            L = (22, 18, 8)[j - 4]
            for o, l, t in ((-5, .8, 2), (-1.6, 1, 3), (2, 1.05, 4), (5.4, .75, 2)): a.l('ice', t, 1.6, -4, o * .7, -4 - L * l, o * (1 if j < 6 else 1.6))
            if j in (4, 5): [a.P('ice', 1, -1.6 + v, 8 + u, v * 2.2, 1, 1.6 + v, vol=1) for u, v in ((4, -3), (8, 0), (4, 3))]
    def fx(self, a, p):
        if p.f < 5 and a.nofolk != 2: x, y = p.hand; flake(a, x + 2, y - 1, 3 + p.f * 1.6, p.f * 14)
        chill(a, p, self, 5, .9)


def rimeburst(a, X, Y, f, n=5, s=1):
    """мороз ударил: по земле расходится плоский узор инея, а от врага веером летят осколки льда и гаснут. Ничего не растёт снизу"""
    g = min(1, (f + 1) / 3); a.use('fxback')
    for i in range(6):
        u, v = d(i * 60 + 30); r = 25 * g * s; x, y = X + u * r, 61 + v * r * .34; a.l('ice', 3, 2, X, 61, x, y)
        for k in (.5, .78): m, o = d(i * 60 + 30 + 52); e, z = d(i * 60 + 30 - 52); [a.l('white', 4, 1, X + u * r * k, 61 + v * r * .34 * k, X + u * r * k + q * 6 * g, 61 + v * r * .34 * k + w * 2.4 * g) for q, w in ((m, o), (e, z))]
    a.use('fx')
    if f < 4:
        for i in range(n + 2):
            q = -110 + 220 * i / (n + 1); u, v = d(q); r = (12, 21, 27, 31)[f] * s; L = (7, 6, 4.4, 2.6)[f] * (1 + .3 * (i % 2)) * s
            with a.at(X + u * r, Y + v * r + f * f * .8, q): a.P('ice', 0, -L, 2.4 * s, 1, 0, L * .7, -2.4 * s, 1, vol=1)


def chill(a, p, u, n, s=1):
    """ледяной удар: враг покрывается инеем и примерзает ногами к земле. n — сколько сосулек"""
    f = p.f - 5; X = next_x(u)
    if f < 0 or a.nofolk == 1: return
    if f < 3: flake(a, X - 5, 33, (15, 19, 22)[f] * s, f * 16, w=(3, 2.2, 1.4)[f]); burst(a, X - 5, 33, (13, 20, 26)[f] * s, 'ice', 10, f * 12, (2.4, 1.8, 1)[f])
    rimeburst(a, X, 33, f, n, s)
    for i in range(6): q = f * 5; a.star(X - 20 + i * 8, 14 + (i * 11 + q) % 40, 'white', 1)


def along(out, *ts): return [out[min(len(out) - 1, round(t * (len(out) - 1)))] for t in ts]


class MorozPrizrak(Ghost):
    id, name, tier, skill = 'moroznyy_prizrak', 'Морозный призрак', 2, 'Стужа'; sk = 'blow'; far = (1,); land = 5
    size = .94; mat = 'g_rime'; sleeve = 'g_rime'; glove = 'g_pale'; smear = 'ice'; halo = 'g_rime'; aw = 8; kind = 'thrust'; hand = (48, 43); wa = 14; wlen = 18; off = (14, 49)
    look = 'Саван промёрз насквозь: капюшон оброс инеем и ледяными кристаллами, из плеча растёт лёд. В руке ледяная пика, дыхание стынет в воздухе.'

    def smoke(self, a, p): fume(a, p, 'g_rime', 13, 46, 68, 4)
    def back(self, a, p):
        rags(a, p, 'g_deep', 13, 18, 33, 65, 6, 4, 'ice')
        for q, L in ((-34, 17), (-12, 13), (-54, 11)):
            with a.at(17, 34, q): a.P('ice', -3, 2, 3, 2, 1, -L, vol=2, lift=-1)
    def body(self, a, p):
        rags(a, p, 'g_rime', 12, 14, 33, 63, 4, 2); soulcage(a, p, 'g_rime', 'white', 45)
        a.S('g_deep', 17.6, 38, 19, 32, 25, 31, 23, 38, 24, 47, 20, 52, 17, 45, vol=2); a.S('g_deep', 44, 38, 42.4, 32, 37, 31, 39.4, 38, 38.4, 47, 42, 52, 45, 45, vol=2)
        a.L('g_pale', 2, 20, 52, 31, 54, 42, 52, vol=0)
    def head(self, a, p):
        for x, y, q, L in ((18, 11, -40, 9), (23, 7.4, -26, 10.6), (29.6, 4.6, -10, 7.4), (38.6, 6, 16, 6)):                                      # кристаллы растут из капюшона вверх
            with a.at(x, y, q): a.P('ice', -2.6, 3, 2.6, 3, 2, -L * .5, 0, -L, -2.2, -L * .4, vol=2); a.l('white', 4, 1, -.8, 1, -.4, -L * .55)
        cowl(a, p, 'g_rime', 1); visage(a, p, 'g_rime', 'white', 'mad', 'moan')
        a.S('g_pale', 14, 21, 18, 9, 26, 3, 32, 1.6, 40, 5, 46, 12, 47.6, 20, 43, 13.6, 33, 9.6, 23, 13, 18, 20, vol=2)
        a.l('ice', 4, 1.2, 17.4, 23, 19, 17.6, 24, 13, 32.6, 10.4, 41, 13.4, 45.2, 19.6); [a.tone('white', 4, x, y) for x, y in ((18, 26), (21, 17), (27, 13), (36, 12), (43, 18), (45, 23), (16, 30), (46, 29))]      # иней по кромке
        frostbreath(a, p, 37, 34)
    def weapon(self, a, p): a.P('ice', -2.4, 8, 2.4, 8, 3.4, -5, 0, -21, -3.4, -5, vol=2); a.l('white', 4, 1, -1, 4, -1, -13); a.P('ice', 2, -3, 7.4, -9, 3, -9, vol=1); a.P('ice', -2, 1, -6.6, -4, -3, -5, vol=1)
    def strike(self, a, p, j):                                  # лёд нарастает на пике и пробивает врага копьём
        if j not in (4, 5): return
        x, y = d(p.th); L = 36 if j == 4 else 33
        with a.at(p.hand[0], p.hand[1], p.th):
            a.P('ice', -5, -6, 5, -6, 3.4, -18, 0, -L, -3.4, -18, vol=2); a.l('white', 4, 1.4, -1.4, -8, -.4, -L + 6)
            for k, v in ((-1, -12), (1, -17), (-1, -22)): a.P('ice', k * 2, v + 3, k * (9 + j - 4), v - 3, k * 2, v - 2, vol=1)
            if j == 5: [a.P('ice', u - 1.4, v + 2, u + 1.4, v + 1, u * 1.2, v - 3, vol=0) for u, v in ((-9, -30), (8, -33), (-4, -40), (11, -22))]
    def fx(self, a, p):
        if p.f < 5 and a.nofolk != 2:
            for i in range(6): u, v = d(i * 60 + p.f * 20); k = 22 - p.f * 4; flake(a, p.hand[0] + u * k, p.hand[1] + v * k, 2.4 + i % 2, i * 20 + p.f * 12, w=1.2)
        chill(a, p, self, 8, 1.1)


def iceblade(a, L=26, w=3.4):
    a.L('g_deep', 3.2, 0, 7, 0, -3, vol=1); a.P('ice', -w, -4, w, -4, w + 1.4, -L * .6, 1, -L - 1, -w + .4, -L * .72, vol=2); a.l('white', 4, 1.2, -1.4, -6, -1, -L * .75); a.l('ice', 0, 1, 1.4, -8, 2, -L * .6); a.P('ice', w, -10, w + 5, -16, w, -16, vol=1); a.P('ice', -w, -13, -w - 4.4, -19, -w, -19, vol=1)
    a.P('g_pale', -8, -7, -4, -4.6, 0, -5, 4, -4.6, 8, -7, 5, -2, -5, -2, vol=1); a.gem('ice', 0, 8.6, 2)


class LedPrizrak(Ghost):
    id, name, tier, skill = 'ledyanoy_prizrak', 'Ледяной призрак', 3, 'Холодный след'
    size = .96; mat = 'g_rime'; sleeve = 'g_deep'; cuff = 'ice'; glove = 'g_rime'; smear = 'ice'; halo = 'g_rime'; aw = 8.4; kind = 'swing'; hand = (50, 43); wa = 12; wlen = 26; swidth = 11; off = (12.5, 50.5); sh = (44.5, 38); so = (16.5, 38)
    cast = dict(hand=(50, 34), wa=30, off=(9, 38), lean=5, bob=0)
    look = 'Рыцарь, замёрзший в осаде вместе с замком: латы изо льда, глухой шлем с ледяными рогами, из прорези идёт морозный пар, в руке ледяной клинок. За ним стелется скользкая корка.'

    def smoke(self, a, p): fume(a, p, 'g_rime', 13, 48, 67, 4)
    def back(self, a, p): rags(a, p, 'g_deep', 13, 20, 33, 65, 7, 5, 'ice')
    def body(self, a, p):
        rags(a, p, 'g_deep', 11, 14, 44, 62, 4, 3)
        a.S('g_rime', 17.6, 35, 26, 31.4, 36, 31.4, 44, 35, 42.6, 43, 38, 49, 31, 51, 24, 49, 19.4, 43, vol=3); a.l('g_rime', 4, 1.2, 31, 33, 31, 49); a.l('g_rime', 0, 1.2, 20.6, 41, 31, 45.6, 42, 41); a.l('g_rime', 0, 1.2, 23.6, 46.4, 31, 49.6, 38.6, 46.4)
        a.L('g_deep', 3.2, 21, 51.4, 41, 51.4, vol=1); a.gem('ice', 31, 51.4, 2.4)
        for k in (-1, 1):
            with a.at(30.6 + k * 12.4, 35, 0, k, 1): a.P('ice', -1, -3, 3.6, -3, 3, -10, 1, -16, -.6, -9, vol=2); a.P('ice', 4, -2, 8.6, -1, 9.6, -8, 9.6, -15, 5.6, -8, vol=2); a.l('white', 4, 1, 1, -5, 1, -11); a.S('g_rime', -4, -2, 1, -5, 7, -2.4, 9, 3, 4.4, 5.4, -4, 3, vol=2); a.l('ice', 3, 1.4, -3, 3, 4, 4.4, 8, 2.2)
    def head(self, a, p):
        for k, x in ((-1, 20), (1, 43)): horn(a, k, x, 13, .98, 'ice')
        a.S('g_deep', 17, 33, 16.6, 18, 21, 8, 31, 4, 41, 7.4, 45.6, 18, 44.6, 31, 38, 37, 25, 37, vol=2)
        a.P(K, 21, 20, 32, 23, 44, 19, 43.4, 24, 34.6, 27, 34, 35, 31, 35, 30.6, 27, 22, 25, vol=0, ink=False)
        if not (p.blink or p.hurt):
            for x, k in ((25, 1), (37, -1)): a.flat('ice', 3, x, 22 + (k < 0), x + 4.4, 22.4 + (k > 0) * .8, x + 4, 24.8, x + .6, 24.6); a.tone('white', 4, x + 2, 23)
        a.S('g_rime', 16.4, 20, 17.6, 11, 23, 4.8, 31, 2.6, 40, 5, 45.4, 13, 46, 20, 39, 17.4, 32, 20, 24, 17.8, vol=3); a.P('g_rime', 29.8, 17, 33.6, 17, 33, 29, 31.6, 30.6, 30.6, 29, vol=1); a.l('ice', 4, 1.3, 31, 4, 31.6, 18)
        a.S('g_rime', 16.8, 24, 21, 26, 26, 26.6, 30, 28.4, 30.4, 38.6, 25.6, 38, 19.6, 35, 17, 30, vol=3); a.S('g_rime', 45.4, 23, 43, 25.6, 38.6, 26.6, 34.8, 28.4, 34.2, 38.4, 38.6, 37.6, 43.4, 34, 45.4, 29, vol=3)      # нащёчники, между ними узкая щель
        a.l('ice', 4, 1.2, 18.4, 32.6, 21, 35.4, 25.8, 37.4, 29.6, 38); a.l('ice', 4, 1.2, 44.4, 31.6, 42, 34.6, 38.4, 37, 35, 37.8); [a.tone('g_rime', 0, x, y) for x, y in ((23, 31), (26, 32), (23, 34), (26, 35), (38, 32), (41, 31), (38, 35), (41, 34))]
        frostbreath(a, p, 45, 34)
    def weapon(self, a, p): iceblade(a, 28, 3.6)
    def aura(self, a, p): snow(a, p, 27, 3, 2)
    def strike(self, a, p, j):                                  # за клинком остаётся ледяная дуга, она лопается осколками
        if not p.sw: return
        out, inn = sweep(a, self, p, 'ice', 12)
        for i, (x, y) in enumerate(along(out, .35, .55, .75, .92)):
            q = math.degrees(math.atan2(x - 38, -(y - 38)));
            with a.at(x, y, q + (i - 2) * 9): a.P('ice', -2.2, 2, 2.2, 2, .6, -6 - i % 2 * 4 - (j == 5) * 3, vol=1)
    def tweak(self, k): k['dx'] = (0, -3, 6, 16, 26, 32, 28, 16, 4, 0)[k['f']]
    def fx(self, a, p):
        with a.at(-p.dx * .6, 0):
            n = min(6, p.f + 1)
            for i in range(n):
                x = 8 + i * 13; a.S('ice', x - 8, 61, x - 3, 58.6, x + 5, 59, x + 9, 61.4, x + 3, 63.6, x - 5, 63.4, vol=1, lift=1)
                if i % 2: a.star(x, 58, 'white', 1)
            for i in range(5): a.star(10 + i * 15, 48 - (p.f * 3 + i * 7) % 16, 'ice', 1)


class DukhZimy(Ghost):
    id, name, tier, skill = 'dukh_zimy', 'Дух зимы', 4, 'Вьюга'
    size = .95; mat = 'g_rime'; sleeve = 'g_deep'; cuff = 'g_pale'; glove = 'g_rime'; smear = 'ice'; halo = 'ice'; aw = 9.2; kind = 'swing'; hand = (51, 42); wa = 6; wlen = 28; swidth = 14; off = (12, 50.5); sh = (46, 39); so = (15.5, 38)
    cast = dict(hand=(50, 24), wa=-4, off=(6, 24), lean=-1, bob=-2)
    look = 'Мёртвый король зимы: корона из ледяных клинков, борода смёрзлась до пояса, посох со звездой мороза. Куда он приходит, туда приходит вьюга.'

    def smoke(self, a, p): fume(a, p, 'g_rime', 15, 48, 65, 5)
    def back(self, a, p):
        rags(a, p, 'g_deep', 15, 23, 32, 62.4, 8, 2, 'ice')
        for k in (-1, 1):
            for i in range(3):
                with a.at(30 + k * (12 + i * 3), 36 + i * 2, k * (12 + i * 20)): a.P('ice', -3, 0, 3, 0, .6, -25 + i * 5, vol=2, lift=-1); a.l('white', 4, 1, -.8, -2, -.2, -15 + i * 4)
    def body(self, a, p):
        rags(a, p, 'g_deep', 14, 16, 33, 63, 5, 6); a.L('silver', 2.8, 19, 51, 43, 51, vol=1)
        for x, y in ((21, 44), (41.6, 44), (20, 56), (42, 57)): a.star(x, y, 'ice', 1)
        for k in (-1, 1): a.S('g_pale', 31 + k * 3, 36, 31 + k * 8, 30, 31 + k * 16, 30, 31 + k * 20.4, 35, 31 + k * 19, 40, 31 + k * 14, 41, 31 + k * 8, 40, vol=3); [a.l('g_pale', 1, 1.2, 31 + k * x, 36, 31 + k * (x + 1.4), 39.4) for x in (10, 14)]
    def head(self, a, p):
        s = p.sway; a.S('g_pale', 14.6, 36, 14.6, 18, 21, 9, 42, 9, 47.6, 18, 47.6, 36, 41, 40, 21, 40, vol=3); visage(a, p, 'g_rime', 'white', 'mad', 'line')
        a.S('g_pale', 18.4, 25, 22.6, 29, 28, 29.6, 33, 29, 38, 29.6, 43, 28, 46, 24.6, 45.6, 35, 41.4, 43, 37.6 + s, 51, 34 + s, 57, 31.4 + s, 52, 28 + s, 56, 25 + s * .6, 48, 20.4, 41, 17.4, 33, vol=4)
        for pts in ((24, 33, 26, 40, 27.4 + s, 49), (32.6, 34, 32, 42, 32.6 + s, 51), (40, 33, 38, 40, 36.4 + s, 48)): a.l('g_pale', 1, 1.4, *pts)
        a.S('g_pale', 23.4, 29.6, 28, 27.2, 33, 28.6, 38, 27, 42.6, 29.4, 38, 31, 33, 30.4, 28, 31.2, vol=1); [a.tone('white', 4, x + s * k, y) for x, y, k in ((21, 38, 0), (24, 44, .5), (27, 47, .6), (30, 51, 1), (34, 53, 1), (37, 46, .8), (41, 40, .3), (29, 38, 0), (36, 37, 0))]      # иней на бороде
        frostbreath(a, p, 42, 32)
        if p.mouth: a.S(K, 30, 31, 36, 31, 35, 35.4, 31, 35.4, vol=0, ink=False)
        a.P('ice', 16.4, 17.6, 11.4, 5, 18.6, 9, 20, -1, 26, 6.6, 31.6, -3.6, 37, 6.6, 43, -1, 44.6, 9, 51.4, 4, 46.6, 17.6, 39, 14, 31.6, 13.2, 24, 14.4, vol=3, lift=-1)
        for q in ((19.8, 2, 21, 9), (31.2, 0, 30.6, 6), (43, 2, 42, 9)): a.l('white', 4, 1.2, *q)
        a.l('ice', 4, 1.4, 17.4, 16, 24, 13, 31.6, 11.8, 39, 12.6, 45.6, 16); a.gem('g_deep', 32, 8.8, 2.8)
    def weapon(self, a, p):
        a.L('g_dun', 3.2, 0, 18, 0, -20, vol=1); a.l('ice', 3, 1.2, -1.4, 12, 1.4, 8, -1.4, 4, 1.4, 0, -1.4, -4, 1.4, -8, -1.4, -12)
        for i in range(6): u, v = d(i * 60); a.L('ice', 2.4, 0, -24, u * 9, -24 + v * 9, vol=1)
        flake(a, 0, -24, 8.4, 0, 'white', 1.2); a.gem('g_deep', 0, -24, 3)
    def aura(self, a, p): snow(a, p)
    def strike(self, a, p, j):                                  # посох ведёт за собой метель
        if not p.sw: return
        out, inn = sweep(a, self, p, 'ice', 13, 2); out2, _ = arcpts(p, 24, 33); f = lambda l: [v for q in l for v in q]; a.l('white', 4, 1.4, *f(out2[4:])); out3, _ = arcpts(p, 17, 25); a.l('ice', 3, 1.4, *f(out3[7:]))
        for i, (x, y) in enumerate(along(out, .3, .5, .7, .88, 1)): u, v = x - 38, y - 38; k = .86 + .2 * (i % 2) + .08 * (j == 5); flake(a, 38 + u * k, 38 + v * k, (3.4, 2.4, 4.4, 3, 5)[i], i * 25 + j * 20, 'white', 1.2)
    def fx(self, a, p):
        h = min(1, p.f / 3) if p.f < 7 else 1 - (p.f - 6) * .3
        for i in range(3): r = 18 + i * 10; ring(a, 31, 58 - i * 13, r * h + 6, (4 + i) * h + 2, 'ice', 4 - i, 1.8, (p.f * 50 + i * 90, p.f * 50 + i * 90 + 230))
        for i in range(12):
            q = i * .9 + p.f * .55; r = 24 + (i * 11) % 22; x, y = 31 + r * math.cos(q) * h, 32 + (i * 13) % 34 - 12 + 4 * math.sin(q); flake(a, x, y, 2.4 + i % 3, q * 40, w=1.2)


# ================================================================== плач
class Plakalshchitsa(Ghost):
    id, name, tier, skill = 'plakalshchitsa', 'Плакальщица', 2, 'Плач'
    size = .93; mat = 'g_mourn'; sleeve = 'g_mourn'; glove = 'g_dead'; smear = 'lilac'; halo = 'g_mourn'; aw = 7.6; hand = (38, 46); off = (24, 46)
    cast = dict(hand=(42, 34), wa=0, off=(22, 34), lean=2, bob=2)
    look = 'Вдова в чёрной вуали до земли. Чёрные слёзы не высыхают, платок в руках давно истлел. От её плача опускаются руки.'

    def smoke(self, a, p): fume(a, p, 'g_mourn', 14, 47, 68, 5, 0, 1)
    def back(self, a, p): rags(a, p, 'g_mourn', 14, 19, 26, 65, 6, 2)
    def body(self, a, p):
        rags(a, p, 'g_mourn', 11, 14, 33, 64, 4, 5); a.P('g_dead', 27, 33, 35.4, 33, 31.4, 39, vol=1); a.gem('silver', 31.4, 40, 1.8); a.L('g_dead', 1.6, 21, 49, 31, 51, 41, 49, vol=0)
    def head(self, a, p):
        a.S('g_mourn', 12.6, 40, 12, 24, 17, 10, 25, 3.6, 34, 2, 43, 7, 48.6, 19, 49.6, 33, 48, 42, 42, 38, 21, 39, vol=4); a.S(M['g_mourn'][0], 18.6, 34, 19, 20, 24, 12.6, 33, 10, 41.4, 13, 45, 23, 44, 34, 38, 38.6, 24, 38.6, vol=0, ink=False)
        visage(a, p, 'g_dead', 'lilac', 'sad', 'moan')
        for x, L in ((26, 8), (39, 7)): a.l(K, 0, 1.5, x, 25, x - .4, 25 + L)
        a.S('g_mourn', 17.6, 26, 19, 16, 25, 10.6, 33, 9, 41, 11.6, 45.4, 20, 45.4, 25, 41, 17.6, 33, 14.4, 25, 16, 21, 20.6, vol=2)
        a.S('silver', 22, 13, 27, 8.6, 33, 7, 39.6, 8.6, 43, 12, 38, 11.6, 33, 10.4, 27, 11.6, vol=1); a.gem('g_mourn', 33, 7.6, 2)
        a.l('g_mourn', 3, 1.2, 15.6, 35, 15.6, 22, 20, 12); a.l('g_mourn', 1, 1.2, 46.6, 36, 46.4, 24, 43, 15)
    def fist(self, a, p): self.palm(a) if p.pose not in ('attack', 'skill') else None; Ghost.fist(self, a, p)
    def offhand(self, a, p): s = p.sway * 1.4; a.P('linen', -3, 0, 4, 0, 5.4 + s, 6, 3.6 + s, 13, 1.6 + s, 9, -1 + s, 14, -2.6 + s, 8, -5 + s, 10, -5, 4, vol=1); self.palm(a)
    def stance(self, k, j):
        if j in (3, 4, 5): x, y = d(k['th']); k['mouth'] = 1; k['off'] = (self.off[0] + 4 * x, self.off[1] - 4)
        if j == 3: k['hand'] = (k['hand'][0] + 13 * x, k['hand'][1] + 9 * y - 3)
    def strike(self, a, p, j):                                  # конец вуали хлещет врага, с него срываются слёзы
        if j < 3 or j > 6 or j in (3, 6) and d(p.th)[1] < -.5: return
        hx, hy = p.hand; L = {3: 17, 4: 34, 5: 28, 6: 13}[j]; b = {3: 8, 4: -4, 5: -9, 6: -8}[j] * (1 if d(p.th)[0] > 0 else -1)
        with a.at(hx, hy, p.th - 90):
            a.S('g_mourn', -3, -3, L * .35, -5 - b, L * .75, -4 - b * .3, L, 0, L + 3, 3, L * .9, 4, L * .7, 3.4 - b * .4, L * .35, 4 - b, -2, 3, vol=2); a.l('lilac', 3, 1.4, 0, -2, L * .35, -4 - b, L * .75, -3 - b * .3, L, 1)
            if j in (4, 5): [a.S('ice', L * u + (j - 4) * 5, v, L * u + 3 + (j - 4) * 5, v + 1.6, L * u + (j - 4) * 5, v + 3.4, L * u - 3 + (j - 4) * 5, v + 1.6, vol=1) for u, v in ((.8, -9), (1.02, -5), (.98, 7), (.7, 9))]
    def fx(self, a, p):
        for r in (0, 1, 2):
            q = p.f * 6 - r * 8
            if q > 4: ring(a, 31, 59, q, q * .24, 'mist', 3, 1.8)
        for i in range(8): t = (p.f / 8 + i * .37) % 1; x = 4 + (i * 19) % 58 + (30 if i % 3 == 0 else 0); a.S('mist', x, 18 + 40 * t, x + 1.8, 23 + 40 * t, x, 25 + 40 * t, x - 1.8, 23 + 40 * t, vol=1)


def talons(a, mat, n=3, L=6):
    for i in range(n): k = i - (n - 1) / 2; a.P(mat, k * 2.7 - 1.3, -2, k * 2.7 + 1.3, -2, k * 4 + 1, -3 - L, vol=0)


class Banshi(Ghost):
    id, name, tier, skill = 'banshi', 'Банши', 3, 'Вопль'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .94; mat = 'g_bale'; sleeve = 'g_bale'; glove = 'g_bale'; smear = 'ecto'; halo = 'g_bale'; aw = 6.8; hand = (48, 48); off = (13, 48)
    cast = dict(hand=(53, 26), wa=0, off=(7, 26), lean=3, bob=-2)
    look = 'Утопленница в истлевшем платье: седые волосы летят, будто под водой, рот разорван криком, вместо пальцев когти. Кричит так, что бойцы забывают, чей сейчас ход.'

    def smoke(self, a, p): fume(a, p, 'g_bale', 13, 47, 66, 4)
    def back(self, a, p):
        w = lambda i: math.sin(p.t * 6.283 + i * 1.3) * 1.6 + p.sway * .6; c = -5 * p.charge
        for m, l in (('g_dun', ((-14, 30, -23, 15, 7), (15, 26, 22, 12, 7), (-14, 42, -22, 55, 7), (15, 42, 21, 55, 7))), ('g_pale', ((-12, 20, -21, 6 + c, 7), (-15, 36, -24, 38, 6), (14, 18, 20, 5 + c, 7), (16, 34, 24, 33, 6)))):
            for i, (x, y, X, Y, b) in enumerate(l): a.S(m, 31 + x * .5, 12, 31 + x, y - b, 31 + X + w(i), Y + w(i + 2), 31 + x * .9, y + b, 31 + x * .4, 30, vol=2)
        rags(a, p, 'g_dun', 11, 15, 34, 62, 5, 7)
    def body(self, a, p):
        rags(a, p, 'g_pale', 11, 13.6, 33, 63, 5, 3); soulcage(a, p, 'g_bale', 'ruby', 45); a.S('g_pale', 18.6, 38, 20, 32, 26, 31, 23.6, 38, 24.4, 48, 20, 52, 18, 45, vol=2); a.S('g_pale', 43.4, 38, 42, 32, 36.6, 31, 39, 38, 38, 48, 42.4, 52, 44, 45, vol=2)
    def head(self, a, p):
        q = math.sin(p.t * 6.283) * 1.1; c = -3 * p.charge
        a.S('g_pale', 14, 38, 13.6, 20, 19, 9, 27, 4, 36, 3.6, 44, 9, 48, 20, 47.6, 37, 44, 43, 41, 36, 23, 36, 18, 44, vol=4)
        visage(a, p, 'g_bale', 'ruby', 'mad', 'scream')
        a.P('g_pale', 17.6, 31, 15.6, 20, 18, 11, 13 - q, 1 + c, 22.6, 6, 24 - q, -4 + c, 30, 4, 37 + q, -4 + c, 38, 5, 48 + q, 1 + c, 44.6, 11, 47, 21, 45, 30, 43, 19, 38.6, 13.6, 34, 18.6, 31.6, 12, 27.6, 18.4, 24.6, 13.6, 20.6, 20, vol=3)
        for z in ((18, 24, 18, 14), (27, 12, 26, 5), (36, 12, 37, 5), (45, 22, 43, 13)): a.l('g_pale', 1, 1.2, *z)
    def openhand(self, a, ang):
        with a.at(0, 0, ang), a.at(0, -2): talons(a, 'g_pale', 3, 5)
        Ghost.openhand(self, a, ang)
    def palm(self, a): talons(a, 'g_pale', 3, 6); Ghost.palm(self, a)
    def strike(self, a, p, j):                                  # две тройки когтей крест-накрест
        if j not in (1, 2, 4, 5): return
        x, y = d(p.th); h = p.off if j < 3 else p.hand; k = -1 if j < 3 else 1; R = 15 if j in (1, 4) else 12
        with a.at(h[0] + x * (11 if j > 2 else 14), h[1] + y * (11 if j > 2 else 14), p.th - 90):
            for i in range(3):
                u = (i - 1) * 6; w = 2.6 - abs(i - 1) * .5 - (j in (2, 5)) * .9; pts = [v for t in range(7) for v in (u + 5 * math.sin(t / 6 * 3.14) - 2, k * (-R + 2 * R * t / 6) * (1 - .12 * abs(i - 1)))]
                a.l('g_bale', 1, w + 1.6, *pts); a.l('ecto', 3, w, *pts); j in (1, 4) and a.l('white', 4, 1, *pts[2:-2])
    def fx(self, a, p):
        for r in range(4):
            q = p.f * 8 - r * 9
            if 10 < q < 62: ring(a, 36, 30, q, q * .8, 'ecto', 4 if r % 2 else 3, 2.2, (52, 128))
        if p.f >= 4: runner(a, 84 + (p.f - 4) * 3, 60, p.f)


def scythe(a, mat, glow, L=26):
    a.L('black', 3.6, 0, 18, 0, -L, vol=1); [a.L('bone', 2, -2, y, 2, y, vol=0) for y in (-L + 6, -8, 8, 14)]
    a.P(mat, -2, -L - 3, 6, -L - 5, 13, -L - 1, 17, -L + 7, 18, -L + 15, 14, -L + 8, 9, -L + 4, 1, -L + 2, vol=2); a.l(glow, 3, 1.4, 3, -L + 1, 9, -L + 3, 14, -L + 7, 17, -L + 14); a.S('bone', -4, -L, 0, -L - 4.6, 4, -L - 1, 3, -L + 3.4, -3, -L + 3.4, vol=1)


def plume(a, x, y, q, s=1, mat='black'):
    with a.at(x, y, q, s): a.S(mat, 0, 4, -2.4, 0, -1.6, -6, 1, -9, 2.4, -4, 2, 1, vol=1); a.l(mat, 3, 1, 0, 3, .4, -6)


class VestnitsaSmerti(Ghost):
    id, name, tier, skill = 'vestnitsa_smerti', 'Вестница смерти', 4, 'Предвестие'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .92; mat = 'g_mourn'; sleeve = 'black'; cuff = 'ruby'; glove = 'bone'; smear = 'ruby'; halo = 'wine'; aw = 8; kind = 'swing'; hand = (48, 40); wa = 4; wlen = 30; swidth = 14; off = (14, 50.5)
    cast = dict(hand=(50, 26), wa=-6, off=(10, 26), lean=-1, bob=-2)
    look = 'Вороньи крылья, костяная маска с кровавыми слезами, серп луны над чёрной вуалью и коса. На кого укажет, тому недолго осталось.'

    def smoke(self, a, p): fume(a, p, 'g_mourn', 14, 48, 65, 5)
    def back(self, a, p):
        q = 1.6 * math.sin(p.t * 6.283) if p.pose in ('idle', 'walk') else -8 * p.charge
        for k in (-1, 1):
            with a.at(30 + k * 6, 36, k * q, k, 1):
                for i in range(6): a.S('black' if i % 2 else 'g_mourn', 0, 0, 8 + i, -13 + i * 5, 21 - i * 1.4, -21 + i * 8, 22 - i * 1.6, -14 + i * 8.6, 9, 2 + i * 2, vol=2); a.l('black', 3, 1, 9, -8 + i * 5, 19 - i * 1.4, -15 + i * 8)
                a.L('black', 4, 0, 0, 9, -14, 19, -23, vol=2); a.P('bone', 17, -24, 22, -28, 21, -21, vol=1)
        rags(a, p, 'black', 12, 17, 33, 63, 6, 4, 'wine')
    def body(self, a, p):
        rags(a, p, 'black', 12, 14, 33, 64, 4, 8); a.P('wine', 28, 34, 34.6, 34, 34, 54, 31.4, 60, 28.6, 54, vol=1); a.L('silver', 2.6, 21, 50, 42, 50, vol=1); a.gem('ruby', 31.4, 50, 2.4); chain(a, 22, 43, 40, 43, 'silver'); a.S('bone', 28.6, 42, 31.4, 40.6, 34.4, 42, 33.6, 45, 31.4, 46.4, 29.4, 45, vol=1); a.tone(K, 0, 30, 43, 33, 43)
        for k in (-1, 1): a.S('black', 31 + k * 5, 35, 31 + k * 9, 31, 31 + k * 16, 31.6, 31 + k * 18.4, 36, 31 + k * 13, 39, vol=2); a.P('bone', 31 + k * 12, 32, 31 + k * 16.4, 32, 31 + k * 18.6, 24, vol=1)
    def head(self, a, p):
        cowl(a, p, 'black', 0, None, 'wine'); visage(a, p, 'bone', 'ruby', 'sad', 'line', False)
        for x, L in ((26.4, 8), (39, 6)): a.l('ruby', 1, 1.8, x, 25, x - .3, 25 + L); a.tone('ruby', 2, x - 1, 26 + L)
        a.l('bone', 1, 1, 34, 13, 35.6, 16, 34.4, 18); a.S('silver', 20, 5, 23.6, -3, 24.8, 1.6, 31.6, 5.6, 39, 1.6, 40.2, -3, 44, 5, 40, 11, 32, 13, 24, 11, vol=2); a.gem('ruby', 32, 8.8, 2.6)
    def weapon(self, a, p): scythe(a, 'steel', 'ruby')
    def aura(self, a, p):
        for i in range(3): t = (p.t + i / 3) % 1; plume(a, (i * 27) % 60 + 3 + 3 * math.sin(t * 6), 10 + 46 * t, 120 + 60 * math.sin(t * 6.28), .7, 'g_mourn')
    def strike(self, a, p, j):                                  # багровый серп, из него сыплются вороньи перья
        if not p.sw: return
        out, inn = sweep(a, self, p, 'ruby', 17, 3); f = lambda l: [v for q in l for v in q]; a.l('g_mourn', 0, 2.4, *f(inn[4:]))
        for i, (x, y) in enumerate(along(inn, .3, .5, .7, .9)): plume(a, x + (i * 5) % 7 - 3, y + (j - 3) * 4 + i % 2 * 4, i * 70 + j * 40, .9)
    def fx(self, a, p):
        for r in range(3):
            q = p.f * 8 - r * 10
            if 10 < q < 60: ring(a, 36, 28, q, q * .8, 'ruby', 3, 2, (54, 126))
        h = min(1, p.f / 3) * (1 if p.f < 7 else 1.2 - (p.f - 6) * .3); x, y = 88, 22                       # метка смерти над врагом
        if h > .1:
            with a.at(x, y, 0, h): a.S('ruby', -8, -1, -6, -8, 0, -10, 6, -8, 8, -1, 5, 3, 4, 7, -4, 7, -5, 3, vol=2); [a.E(K, k * 3.4, -1.6, 2.2, 2.4, vol=0, ink=False) for k in (-1, 1)]; ring(a, 0, -1, 13, 13, 'ruby', 3, 1.4)
            a.l('ruby', 3, 1.4, x, y + 15 * h, x, y + 28 * h); a.P('ruby', x - 3, y + 26 * h, x + 3, y + 26 * h, x, y + 31 * h, vol=0)


# ================================================================== полтергейст
class Thrower(Ghost):
    kind = 'throw'; reach = 12; wlen = 12; muzzle = 0; alen = 12; item = 0
    def weapon(self, a, p):                                     # вещь не лежит в руке, а висит над ладонью
        thing(a, self.item, 0, -7, 0, 1.15); [a.l('g_ecto', 3, 1.2, *z) for z in ((-6, 0, -3, 2), (6, 0, 3, 2))]
    def arrow(self, a, y0, y1=None): thing(a, self.item, 0, y0 + 6, 0, 1.15)


class Poltergeyst(Thrower):
    id, name, tier, skill = 'poltergeyst', 'Полтергейст', 1, 'Швыряние'
    size = .91; mat = 'g_ecto'; sleeve = 'g_ecto'; glove = 'g_ecto'; smear = 'ecto'; halo = 'g_ecto'; hand = (47, 38); off = (14, 41); wa = 10; aw = 6.6; so = (19, 38); sh = (42, 38)
    cast = dict(hand=(50, 24), wa=0, off=(9, 26), lean=-2, bob=-1)
    offfree = False; far = (2,); land = 8                             # на каком кадре умения вещь долетает
    look = 'Злой дух старого дома в истлевшем ночном колпаке. Оскал до ушей, ножи и горшки сами поднимаются в воздух, стоит ему протянуть руку.'

    def smoke(self, a, p): fume(a, p, 'g_ecto', 12, 45, 68, 4)
    def back(self, a, p): rags(a, p, 'g_ecto', 11, 14, 34, 62, 5, 9)
    def body(self, a, p):
        rags(a, p, 'g_dun', 12, 13, 33, 60, 4, 4); soulcage(a, p, 'g_ecto', 'lime', 45); a.S('g_dun', 18.6, 38, 20, 32, 26, 31, 23.6, 38, 24.4, 47, 20, 51, 18, 45, vol=2); a.S('g_dun', 43.4, 38, 42, 32, 36.6, 31, 39, 38, 38, 47, 42.4, 51, 44, 45, vol=2)
    def head(self, a, p):
        w = p.sway * 1.2; [a.P('g_ecto', x, 13, x + k * 4, 15, x + k * 5 + w, 27, x + k * 8 + w, 38 - i * 5, x + k * 2 + w, 33, x - k * 2, 28, vol=2, lift=-1) for i, (k, x) in enumerate(((-1, 21), (1, 43)))]      # редкие космы
        with a.at(32, 24, 0, 1.12), a.at(-32, -24): visage(a, p, 'g_ecto', 'gold', 'mad', 'teeth')
        s = p.sway * 1.2; a.S('navy', 17, 17, 20, 9, 27, 3, 35, 2, 42, 6, 46, 14, 39, 13, 31, 12.6, 24, 14.6, vol=3); [a.l('g_dun', 3, 2, *z) for z in ((25, 5, 24, 13), (32, 3, 32.6, 12), (39, 5, 40.4, 12))]; a.S('navy', 26, 4, 18, 1, 10 + s, 5, 5 + s, 13, 4 + s, 20, 9 + s, 15, 14, 12, 20, 11, vol=2); a.l('g_dun', 3, 2, 18, 2, 19, 10); a.l('g_dun', 3, 2, 10 + s, 6, 13 + s, 13); a.P('navy', 3.6 + s, 17, 9 + s, 16, 8 + s, 25, 6 + s, 21, 4 + s, 27, 2.4 + s, 22, vol=1)
        a.L('rag', 3.6, 17, 16.6, 24, 13.6, 32, 12.2, 40, 13, 46, 15.4, vol=1); a.flat(K, 0, 33, 5, 37, 6, 34, 9); a.L('linen', 1.2, 33, 9.4, 38, 5.6, vol=0)
    def offhand(self, a, p):                                                # нож про запас
        with a.at(0, 0, -16): a.L('leath', 2.6, 0, -2, 0, -6, vol=0); a.P('steel', -1.6, -6, 2.4, -6, 2.4, -14, -1, -18, vol=1); a.flat('rust', 2, 1, -9, 2, -9, 2, -12)
        self.palm(a)
    def tweak(self, k): k['gone'] = k['f'] >= 4 and k['f'] < 9
    def fx(self, a, p):
        q = p.f - 4
        if q < 0: ring(a, *p.hand, 9, 9, 'ecto', 3, 1.4)
        elif q < 5:
            x = 58 + (bows.tx(self) - 64) * q / 4; y = 26 + q * 3 - 5 * q * (4 - q) / 2; thing(a, 0, x, y, q * 70, 1.4)
            for i in range(3): a.l('ecto', 3, 1.4, x - 9 - i * 3, y - 4 + i * 4, x - 19 - i * 3, y - 5.4 + i * 4)
        if q == 4: burst(a, bows.tx(self) - 4, 36, 11, 'glow', 8, 0)


class BuynyyDukh(Thrower):
    id, name, tier, skill = 'buynyy_dukh', 'Буйный дух', 2, 'Вихрь вещей'
    size = .95; mat = 'g_rot'; sleeve = 'g_rot'; glove = 'g_rot'; smear = 'lime'; halo = 'g_rot'; hand = (47, 40); off = (12, 41); wa = 10; aw = 9; item = 0; kind = 'swing'; wlen = 19; swidth = 12
    cast = dict(hand=(50, 22), wa=0, off=(8, 22), lean=0, bob=-2)
    offfree = False
    look = 'Кухарь сгоревшего трактира. Раздулся от злобы, на голове помятый котёл вместо шлема, в руке чугунная сковорода, фартук в старой крови. Вокруг летает всё, что осталось от трактира.'

    def smoke(self, a, p): fume(a, p, 'g_rot', 15, 47, 67, 4)
    def aura(self, a, p): circle(a, p, 0, n=2)
    def back(self, a, p): rags(a, p, 'g_rot', 14, 18, 34, 63, 6, 5)
    def body(self, a, p):
        a.S('g_rot', 15.6, 37, 21, 31, 41, 31, 46.4, 37, 47, 47, 41, 54, 21, 54, 15, 47, vol=4); s = p.sway
        a.P('rag', 23, 37, 39, 37, 41, 50, 41 + s, 60, 37 + s, 56, 34 + s, 62, 30 + s, 57, 26 + s, 61, 22 + s, 56, 21, 50, vol=3); a.l('rag', 1, 1.4, 20, 33, 24, 38); a.l('rag', 1, 1.4, 42, 33, 38, 38); a.L('leath', 2, 16.6, 48, 31, 50.6, 46, 48, vol=0)
        [a.E('wine', x, y, r, r * .8, vol=0, ink=False) for x, y, r in ((28, 44, 2.6), (34, 46, 1.6), (30, 54, 2))]; a.l('wine', 1, 1.4, 28, 45, 28, 48.6)
    def head(self, a, p):
        with a.at(32, 27, 0, 1.16, 1.04), a.at(-32, -26): visage(a, p, 'g_rot', 'ruby', 'mad', 'teeth')
        a.S('coal', 17, 17.6, 15.6, 9, 17.4, 0, 31, -2.6, 45, 0, 46.6, 9, 45, 17.6, 38, 16, 31, 15.6, 24, 16.4, vol=4, lift=1); a.L('steel', 3.2, 16, 17.4, 24, 15.6, 32, 14.8, 40, 15.4, 46.4, 17, vol=1); a.l('coal', 4, 1.4, 20, 1.6, 31, -.4, 40, 1)
        for k, x in ((-1, 16), (1, 46.4)): ring(a, x + k * 1.6, 8.6, 2.6, 3.4, 'steel', 2, 1.8)
        a.S(K, 34, 5, 38, 4, 39, 8, 36, 10.6, 35, 8, vol=0, ink=False); a.l('steel', 3, 1.2, 38.6, 4, 40, 8); [a.E('steel', x, 16, 1, 1, vol=0, ink=False, lift=1) for x in (22, 30, 41)]
    def offhand(self, a, p):                                                # крышка от котла вместо щита
        a.E('coal', 0, 0, 10, 10, vol=3, lift=1); ring(a, 0, 0, 7.4, 7.4, 'coal', 0, 1.2); a.L('wood', 3, -2.8, 0, 2.8, 0, vol=1); a.flat(K, 0, 6, -8, 9, -4, 6, -3); a.l('steel', 3, 1.2, -7, -5, -3, -8)
    def weapon(self, a, p): a.L('wood', 3.2, 0, 7, 0, -6, vol=1); a.L('steel', 2.6, 0, -6, 0, -9, vol=1); a.E('coal', 0, -17, 8.2, 8.2, vol=2, lift=1); a.E('coal', 0, -17, 5.6, 5.6, vol=1); a.l('wine', 2, 1.8, 2, -21, 4, -18, 3, -15)
    def strike(self, a, p, j):                                  # сковорода с размаху, следом срываются черепки
        if not p.sw: return
        out, inn = sweep(a, self, p, 'g_rot', 14, 1, 'lime'); f = lambda l: [v for q in l for v in q]; o2, _ = arcpts(p, 10, 20); a.l('g_rot', 3, 1.4, *f(o2[5:]))
        if j > 3:
            x, y = d(p.th); X, Y = p.hand[0] + x * 20, p.hand[1] + y * 20; r = 9 + (j - 4) * 7
            for i in range(5): u, v = d(p.th - 80 + i * 40); (a.P('rust', X + u * r - 2, Y + v * r + 1, X + u * r + 2, Y + v * r + 1.4, X + u * r + .6, Y + v * r - 2.6, vol=0) if i % 2 else thing(a, 4 if i else 6, X + u * r, Y + v * r, i * 50 + j * 40, .6))
    def fx(self, a, p):
        h = min(1, (p.f + 1) / 3) if p.f < 7 else 1 - (p.f - 6) * .22; p2 = type(p)(**{**p.__dict__, 't': p.f / 9})
        for i in range(3): ring(a, 31, 24 + i * 16, 34 * h, 9 * h, 'lime', 3, 1.4, (p.f * 60 + i * 120, p.f * 60 + i * 120 + 160))
        orbit(a, p2, (0, 1, 2, 3, 4, 5, 6), 38 * h, 13, 38, 1.15, 2)


def spikeball(a, x, y, r=6.4, m='black', q=0):
    for i in range(6): u, v = d(q + i * 60); a.P('steel', x + u * (r - 1) - v * 1.7, y + v * (r - 1) + u * 1.7, x + u * (r - 1) + v * 1.7, y + v * (r - 1) - u * 1.7, x + u * (r + 4), y + v * (r + 4), vol=0)
    a.E(m, x, y, r, r, vol=3); a.tone('steel', 3, x - 3, y - 3, x - 2, y - 4)


class Neupokoennyy(Ghost):
    id, name, tier, skill = 'neupokoennyy', 'Неупокоенный', 3, 'Вселение'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .97; mat = 'g_dun'; sleeve = 'g_dun'; cuff = 'rust'; glove = 'g_pale'; smear = 'mist'; halo = 'g_dun'; aw = 8; kind = 'swing'; hand = (48, 41); wa = 10; wlen = 24; swidth = 12; off = (14, 48)
    cast = dict(hand=(53, 32), wa=60, off=(44, 30), lean=5, bob=0)
    look = 'Каторжник, повешенный в кандалах и не отпетый. Петля на шее, цепи вокруг груди, собственное надгробие за спиной. Ядро с цепи стало его кистенём.'

    def smoke(self, a, p): fume(a, p, 'g_dun', 13, 47, 67, 4, 0, 1)
    def back(self, a, p):
        with a.at(23, 34, -13):
            a.S('grey', -13, 18, -13.4, -12, -8, -20, 0, -23, 8, -20, 13.4, -12, 13, 18, vol=3, lift=-1); a.l('grey', 0, 2, 0, -18, 0, -5); a.l('grey', 0, 2, -5, -13, 5, -13); a.l('grey', 0, 1.2, -13, 2, -8, 0, -9, -5, -5, -8); a.S('green', -14, 12, -13, 3, -10, 5, -9, 12, vol=1)
        rags(a, p, 'g_dun', 12, 17, 34, 64, 5, 6)
    def body(self, a, p):
        rags(a, p, 'g_dun', 12, 14, 33, 63, 4, 3); soulcage(a, p, 'g_pale', 'gold', 45)
        for z in ((19, 38, 43, 50), (43, 38, 19, 50)): a.l(K, 0, 4.4, *z); a.L('rust', 2.6, *z, vol=1); [a.tone('rust', 0, z[0] + (z[2] - z[0]) * t, z[1] + (z[3] - z[1]) * t) for t in (.1, .3, .5, .7, .9)]
        a.R('rust', 27.6, 41, 7.4, 7.4, vol=2); ring(a, 31.2, 40.6, 2.4, 2.8, 'steel', 2, 1.6, (-90, 90)); a.flat(K, 0, 30.4, 43.6, 32.4, 43.6, 32, 46.6, 30.8, 46.6)
        s = p.sway * 1.6; chain(a, 22, 52, 21 + s, 62, 'silver'); chain(a, 40, 52, 41 + s, 60, 'silver'); a.L('rust', 2.8, 18.6, 51.4, 31, 53, 43.4, 51.4, vol=1)
    def head(self, a, p):
        a.S('black', 16, 36, 15.6, 18, 21, 8, 31, 5, 41, 8, 46, 18, 46, 37, 42, 33, 40, 24, 24, 24, 21, 33, vol=2); visage(a, p, 'g_pale', 'gold', 'sad', 'scream')
        a.S('black', 17, 26, 17, 13, 23, 5.6, 32, 3.4, 41, 6.4, 45.6, 14, 45.6, 25, 43, 17, 40, 20, 38, 13.6, 34, 17.6, 31, 12.4, 27, 19, 25, 14.6, 21, 23, vol=3); a.l('black', 3, 1.2, 21, 11, 26, 7); a.l('black', 3, 1.2, 38, 7.4, 42, 11)
        a.L('wood', 3, 23, 36.4, 28, 39, 36, 39.4, 41.4, 36.6, vol=1); [a.l('wood', 0, 1, x, 37, x + 1.4, 40) for x in (26, 30, 34, 38)]; a.L('wood', 2.2, 39, 38.6, 41 + p.sway, 48, vol=0)
    def offhand(self, a, p): a.L('rust', 3.6, -4, 2.4, 4, 2.4, vol=1); chain(a, 0, 4, p.sway * 1.6, 12, 'silver'); self.openhand(a, p.fo - p.oa)
    def weapon(self, a, p):
        a.L('rust', 3.2, 0, 6, 0, -5, vol=1); a.L('steel', 3.6, -.1, -5, .1, -5, vol=0); chain(a, 0, -6, 0, -14, 'silver'); spikeball(a, 0, -20)
    def strike(self, a, p, j):                                  # ядро летит по дуге, за ним гремит призрачная цепь
        if not p.sw: return
        out, inn = arcpts(p, 28, 34); f = lambda l: [v for q in l for v in q]; a.l('g_dun', 1, 5.4, *f(out)); a.l('g_pale', 2, 3, *f(out[3:])); a.l('g_pale', 4, 1.3, *f(out[6:]))
        for i in range(2, len(out), 2): a.E('g_dun', *inn[i], 1.9, 1.9, vol=0, lift=i // 5)
        for t, r in ((.45, 3), (.72, 4.6)): x, y = along(out, t)[0]; a.E('g_pale', x, y, r, r, vol=1, lift=-1)
        if j == 4: x, y = d(p.th); burst(a, p.hand[0] + x * 20, p.hand[1] + y * 20, 17, 'g_pale', 8, 20, 2, 4, .7)
    def act(self, u):
        """вселение: собирается в комок, вытягивается к врагу, уходит в него струёй дыма, на месте остаётся пустой саван. С кадра 5 духа здесь уже нет, кадры 7–9 — один дымок, их можно крутить по кругу.
        Полёт струи до цели и свечение цели рисует игра"""
        o = rig.rest(u); ks = []
        for i, (lean, dx, tilt, sq, sv, hand, off, dust) in enumerate(((-4, 0, -3, 1.04, .95, (46, 42), (17, 45), 0), (-9, -2, -8, 1.1, .88, (43, 45), (20, 45), 0), (6, 3, 14, .9, 1.14, (55, 34), (40, 34), .06), (10, 9, 36, .72, 1.34, (56, 26), (46, 24), .3)) + ((0, 0, 0, 1, 1, u.hand, u.off, 0),) * 6):
            k = dict(o); k.update(pose='skill', f=i, t=i / 9 if i < 7 else (i - 7) / 3, k=1, lean=lean, dx=dx, tilt=tilt, sq=sq, sv=sv, hand=hand, off=off, mouth=1, sway=(0, .6, -1, -1.6)[i] if i < 4 else 0, pour=i, dust=dust, gone=i > 1, wa=u.wa); ks.append(k)
        return ks
    def fx(self, a, p): pass
    def aura(self, a, p):
        f = getattr(p, 'pour', None)
        if f is None: return
        p.t = (f - 7) / 3
        Z = ('wback', 'back', 'legs', 'body', 'head', 'armL', 'armR', 'off', 'arm', 'weapon', 'hand')
        if p.dust:                                              # край тела уже дымится
            yy = np.mgrid[0:N, 0:N][0]; q = np.clip(engine.noise() * .6 + .5 * (1 - (yy - OY) / 60), 0, 1)
            for n in Z: L = a.layers[n]; al = L[..., 3] > 0; e = al & (q < p.dust + .08); L[e, :3] = M['mist'][2 + p.f % 2]; L[..., 3][q < p.dust] = 0
        if f in (2, 3): a.use('weapon'); self.fallen(a, 60 - (16, 4)[f - 2], (40, 78)[f - 2])
        if f < 4: return
        for n in Z: a.layers[n][:] = 0
        a.use('weapon'); self.husk(a, p, f); a.use('fxfront'); self.jet(a, f)
        if f > 5:                                               # дымок над пустым саваном
            a.use('fxback')
            for i in range(6):
                t = (p.t + i / 3) % 1; b = i // 3; t = (t + b) / 2; X = 29 + 3.4 * math.sin(t * 7 + i) + (b - .5) * 2; Y = 49 - 27 * t; R = 1.6 + 3.6 * math.sin(3.14 * min(1, t * 1.15 + .1)); a.E('g_dun', X, Y, R * 1.2, R, vol=1, ink=False, lift=1); a.E('mist', X - R * .3, Y - R * .3, R * .6, R * .45, vol=0, ink=False, lift=0)
            L = a.layers['fxback']; L[..., 3] = (L[..., 3] * .72).astype(np.uint8)
    def fallen(self, a, y, q):
        """кистень выпал из руки и лежит на земле"""
        with a.at(50, y - 3, q): a.L('rust', 3.2, 0, 6, 0, -4, vol=1); chain(a, 0, -5, 0, -10, 'silver'); spikeball(a, 0, -14, 5)
    def husk(self, a, p, f):
        """пустой саван: ещё стоит, оседает, лежит на земле с петлёй и кандалами"""
        self.fallen(a, 60, 88) if f < 6 else self.fallen(a, 61, 90)
        if f == 4:
            a.S('g_dun', 19, 32, 24, 24, 32, 20.6, 40, 23, 44, 31, 44, 40, 47, 51, 49, 61, 42, 57, 37, 63, 31, 58, 25, 63, 20, 57, 13, 61, 16, 48, 18, 40, vol=4, lift=-1); a.S(K, 25, 32, 29, 26, 36, 25.6, 40.6, 31, 39, 38, 33, 40, 27, 38, vol=0, ink=False); a.L('wood', 2.6, 22, 42, 31, 45, 42, 41.6, vol=1); a.L('wood', 2, 38, 43, 40, 50, vol=0)
            [a.l('g_dun', 1, 1.4, *z) for z in ((24, 46, 21, 56), (31, 48, 31, 57), (38, 47, 42, 56))]; a.L('rust', 2.6, 18, 51, 31, 53, 45, 51, vol=1)
        elif f == 5:
            a.S('g_dun', 15, 47, 20, 38, 28, 34, 36, 37, 42, 41, 46, 50, 51, 61, 41, 59, 35, 63, 28, 59, 21, 63, 10, 61, vol=4, lift=-1); a.S(K, 24, 43, 29, 38, 35, 40, 36, 45, 30, 48, 25, 46, vol=0, ink=False); a.L('wood', 2.6, 20, 49, 29, 52, 40, 48, vol=1); [a.l('g_dun', 1, 1.4, *z) for z in ((22, 53, 18, 60), (31, 54, 31, 60), (39, 52, 43, 58))]; a.L('rust', 2.6, 17, 57, 30, 58.6, 44, 56, vol=1)
        else:
            a.S('g_dun', 7, 61, 12, 55, 18, 54, 23, 50.4, 31, 49.4, 38, 52, 43, 55, 49, 57, 53, 61, 45, 63, 37, 61.6, 29, 63.6, 20, 61.6, 13, 63.4, vol=3, lift=-1); a.S(K, 24, 54, 29, 51.6, 35, 53, 34, 56, 28, 57, vol=0, ink=False); a.l('g_dun', 2, 1.2, 23.6, 53, 29, 50.6, 35.6, 52); [a.l('g_dun', 1, 1.4, *z) for z in ((18, 56, 13, 60), (22, 58, 25, 61.6), (38, 55, 42, 60), (33, 58, 35, 61))]
            a.L('wood', 2.4, 13, 58.4, 17, 60.6, 23, 59.6, vol=1); ring(a, 12, 60, 3.6, 2, 'wood', 2, 1.8); a.L('rust', 2.4, 37, 60, 44, 58.6, vol=1); chain(a, 38, 61, 30, 62.6, 'silver')
    def jet(self, a, f):
        """струя дыма с его лицом впереди: выходит из ворота савана и уносится к цели"""
        if f == 4: T, X, Y, R = (32, 38), 59, 20, 9
        elif f == 5: T, X, Y, R = (42, 38), 75, 22, 7.6
        else:
            if f == 6: [a.E('mist', x, y, r, r * .6, vol=0, ink=False, lift=v) for x, y, r, v in ((58, 30, 2.6, 0), (66, 27, 3, 0), (74, 25, 2.4, 1), (80, 25, 1.4, 1))]
            return
        L1, L2 = [], []; n = 12; bx, by = (T[0] + X) / 2 - 2, min(T[1], Y) - 5
        for i in range(n + 1):
            t = i / n; x = (1 - t) ** 2 * T[0] + 2 * t * (1 - t) * bx + t * t * X; y = (1 - t) ** 2 * T[1] + 2 * t * (1 - t) * by + t * t * Y; dx = 2 * (1 - t) * (bx - T[0]) + 2 * t * (X - bx); dy = 2 * (1 - t) * (by - T[1]) + 2 * t * (Y - by); q = math.hypot(dx, dy) or 1; w = (.8 if f == 5 else 2.4) + (R - 2) * t ** 1.3 + .9 * math.sin(i * 1.7 + f)
            L1.append((x - dy / q * w, y + dx / q * w)); L2.append((x + dy / q * w, y - dx / q * w))
        a.P('g_pale', *[v for q in L1 + L2[::-1] for v in q], vol=3, ink='edge'); a.l('mist', 3, 1.4, *[v for u, z in list(zip(L1, L2))[2:-1] for v in ((u[0] + z[0]) / 2, (u[1] + z[1]) / 2 - 1)])
        for i, (u, v) in enumerate(((-.5, -7), (-.68, 6), (-.86, -5))): x = X + (X - T[0]) * u; a.l('mist', 2, 1.4, x - 7, Y + v + 9 * -u, x, Y + v + 5 * -u)
        a.S('g_pale', X - R, Y - 1, X - R * .5, Y - R, X + R * .5, Y - R * .9, X + R, Y - R * .1, X + R * .9, Y + R * .6, X + R * .2, Y + R * 1.05, X - R * .6, Y + R * .7, vol=2, lift=0)
        for x, y, w in ((-2.7, -.9, .2), (-2.2, -1.35, .5), (-2.9, -.3, .8)): q = .16 * math.sin(f * 2 + w * 9); a.P('black', X + R * .5, Y - R * .98, X - R * .4, Y - R * 1.18, X + R * (x * .6), Y + R * (y - .1 + q), X + R * x, Y + R * (y + .35 - q), X + R * (x * .5), Y + R * (y * .5 + q), X - R * .7, Y - R * .1, X - R * .3, Y - R * .55, vol=1)      # волосы летят следом
        for k in (-.12, .56): a.E(K, X + k * R, Y - R * .24, R * .27, R * .3, vol=0, ink=False); a.tone('gold', 3, X + k * R - .5, Y - R * .24, X + k * R + .5, Y - R * .24)
        a.S(K, X - R * .15, Y + R * .3, X + R * .3, Y + R * .1, X + R * .78, Y + R * .28, X + R * .74, Y + R * .95, X + R * .34, Y + R * 1.2, X + R * .02, Y + R * .95, vol=0, ink=False); [a.tone('white', 3, X + R * k, Y + R * .3) for k in (.12, .4, .66)]


def specter(a, s, bite, m='viol'):
    """рогатая душа с раскрытой пастью летит вправо; bite — пасть сомкнулась"""
    with a.at(0, 0, 0, s):
        a.S(m, -34, 2, -22, -4, -12, -9, -2, -12, 8, -9, 13, -3, 12, 0, 4, 1 if bite else -1, -2, 2, 4, 4 if bite else 8, 12, 4 if bite else 12, 9, 9 if bite else 17, -2, 12 if bite else 15, -12, 9, -22, 6, vol=3, lift=-1)
        for u in (-9, 1): a.P('black', u, -9, u - 5, -13, u - 12, -14, u - 18, -20, u - 14, -12.4, u - 7, -7, vol=1)
        a.S(K, 0, -4, 3, -8, 9, -6, 6, -3, vol=0, ink=False); a.l('ruby', 3, 1.8, 4, -5.6, 7, -5)
        for i in range(3): x = 3 + i * 3.6; a.P('white', x - 1.6, -.6, x + 1.8, -.6, x + .4, 3.4, vol=0, ink=False); y = 4.6 if bite else 11 - (2 - i) * 1.4; a.P('white', x - 1.4, y, x + 1.6, y, x, y - 3.4, vol=0, ink=False)
        a.l(m, 4, 1.2, -20, -2, -8, -7)


class OderzhimyyDukh(Ghost):
    id, name, tier, skill = 'oderzhimyy_dukh', 'Одержимый дух', 4, 'Одержимость'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .96; mat = 'g_hex'; sleeve = 'g_hex'; cuff = 'rust'; glove = 'g_hex'; smear = 'viol'; halo = 'g_hex'; aw = 8.6; hand = (49, 48); off = (10, 38); kind = 'punch'; reach = 14; wlen = 11
    cast = dict(hand=(53, 24), wa=0, off=(6, 24), lean=0, bob=-2)
    offfree = False
    look = 'Рогатый кукловод: половину лица закрывает чужой череп, на плечах маски тех, в кого вселялся, порванные цепи летают сами. Его душа вырывается из тела и рвёт врага зубами.'

    def smoke(self, a, p): fume(a, p, 'g_hex', 15, 48, 66, 5)
    def back(self, a, p):
        rags(a, p, 'g_hex', 14, 20, 33, 63, 7, 3, 'viol')
        for k in (-1, 1):
            q = math.sin(p.t * 6.28 + k) * 1.6; pts = [(30 + k * 10, 40), (30 + k * 22, 42 + q), (30 + k * 27, 28 - q), (30 + k * 21, 16 + q)]
            for (x, y), (X, Y) in zip(pts, pts[1:]): chain(a, x, y, X, Y, 'steel')
            a.P('steel', 30 + k * 18, 17 + q, 30 + k * 24, 17 + q, 30 + k * 21, 8 + q, vol=1)
    def body(self, a, p):
        rags(a, p, 'dusk', 13, 15, 33, 63, 4, 7); a.S(K, 23.6, 41, 31, 38, 38.6, 41, 37, 48, 31, 51, 25, 48, vol=0, ink=False); a.E('viol', 31, 44.6, 4.2, 4.8, vol=1, ink=False); a.l(K, 0, 1.8, 31, 42, 31, 47); a.tone('white', 4, 29, 42)
        for x in (26, 29, 33, 36): a.P('bone', x - 1.2, 39.6 + abs(x - 31) * .2, x + 1.2, 39.6 + abs(x - 31) * .2, x, 42.4, vol=0); a.P('bone', x - 1.2, 50 - abs(x - 31) * .3, x + 1.2, 50 - abs(x - 31) * .3, x, 47.4, vol=0)
        for k, m in ((-1, 'bone'), (1, 'dgold')):
            with a.at(31 + k * 14, 35, k * 10): a.S(m, -6, -5, 0, -7, 6, -5, 5, 3, 0, 7, -5, 3, vol=2); [a.S(K, j * 2.6 - 1.6, -1, j * 2.6, -2.6, j * 2.6 + 1.6, -1, j * 2.6, .6, vol=0, ink=False) for j in (-1, 1)]; a.l(K, 0, 1.4, -2, 3 if k > 0 else 2.4, 0, 2 if k > 0 else 4, 2, 3 if k > 0 else 2.4)
    def head(self, a, p):
        for k, x in ((-1, 20), (1, 43)): horn(a, k, x, 13, 1.02, 'black')
        a.S('g_hex', 16.6, 24, 18, 12, 25, 5.6, 36, 5.6, 43.6, 11, 46, 23, 43, 33, 38, 38, 26, 38, 19, 33, vol=3); visage(a, p, 'g_hex', 'ruby', 'mad', 'teeth')
        a.S('bone', 33, 7, 40, 8.4, 45, 15, 45.4, 24, 42, 29.6, 40, 35, 35, 36.4, 34, 30, 32.4, 23, 34.6, 15, vol=2); a.S(K, 35.6, 21.6, 38, 18, 42.6, 19, 43, 23.6, 38, 25.6, vol=0, ink=False)
        if not (p.blink or p.hurt): a.flat('ruby', 2, 38, 21, 41, 21, 41, 24, 38, 24); a.tone('white', 4, 39, 21)
        a.P(K, 34.6, 26, 36, 26, 35, 28.6, vol=0, ink=False); [a.l('bone', 0, 1, x, 30.6, x, 34) for x in (36, 38.4, 40.4)]; a.l('bone', 0, 1.2, 35, 32.2, 41.4, 31); a.l('bone', 0, 1, 38, 8.6, 37, 12, 39, 15); a.gem('viol', 27, 11, 2)
    def act(self, u):
        """одержимость: пока враг послушен, играет со своими куклами. Правой подбрасывает и ловит солдатика, на левой пляшет кукла на нитях, у ног катается лошадка.
        Десять кадров замыкаются в круг: за последним идёт первый, поэтому умение можно крутить сколько угодно"""
        o = rig.rest(u); ks = []
        for i in range(10):
            t = i / 10; q = t * math.tau; k = dict(o)
            k.update(pose='skill', f=i, t=t, play=1, k=1, hand=(52 + .8 * math.sin(q), (46, 42, 37, 38, 40, 42, 43, 43, 45, 48)[i]), wa=0, off=(9 + 1.6 * math.cos(q), 33 + 3.4 * math.sin(q * 2)), oa=15 * math.sin(q), lean=3 * math.sin(q - .6), headx=1.6 * math.sin(q - .6), bob=1.1 * math.sin(q * 2 + 1), sway=math.sin(q), mouth=int(i in (3, 4, 5, 6))); ks.append(k)
        return ks
    def offhand(self, a, p):                                                # вага с куклой на нитях
        q = p.sway * 1.2
        if getattr(p, 'play', 0): self.dancer(a, p); return
        if p.pose in ('idle', 'walk', 'hurt'):
            for x in (-5, 0, 5): a.l('silver', 3, 1, x, -4, x * .5 + q, 9)
            a.L('wood', 1.8, -1.6 + q, 17, -2.4 + q, 21, vol=0); a.L('wood', 1.8, 1.6 + q, 17, 2.4 + q, 21, vol=0); a.R('wine', -3 + q, 12, 6, 6, vol=1); a.L('wood', 1.6, -3 + q, 13, -5 + q, 10, vol=0); a.L('wood', 1.6, 3 + q, 13, 5 + q, 10, vol=0); a.E('linen', q, 9.4, 2.8, 2.8, vol=1); a.tone(K, 0, q - 2, 9, q + 1, 9)
        a.L('wood', 2.2, -7, -3, 7, -5, vol=1); a.L('wood', 2.2, -1, -8, 1, 0, vol=1); self.palm(a)
    def openhand(self, a, ang):
        with a.at(0, 0, ang), a.at(0, -2): talons(a, 'bone', 3, 6)
        Ghost.openhand(self, a, ang)
    def dancer(self, a, p):
        """кукла пляшет: раскачивается под вагой, болтает руками и ногами"""
        t = p.t * math.tau; q = 5.4 * math.sin(t - .9); y = 1.6 * math.sin(2 * t - .7); u = math.sin(2 * t); bar = [d(p.oa + 90 + o) for o in (0, 180)]
        with a.at(0, 0, -p.oa):
            for k, (x, z) in zip((5, -5), bar): a.l('silver', 3, 1, x * 7, z * 7 - 4, k * .9 + q, 10 + y - 3 * u * (1 if k > 0 else -1))
            a.l('silver', 3, 1, 0, -4, q * .8, 8 + y)
            a.L('wood', 1.8, q - 1.6, 17 + y, q - 2.8 - 2.4 * u, 21.6 + y - max(0, u) * 2, vol=0); a.L('wood', 1.8, q + 1.6, 17 + y, q + 2.8 - 2.4 * u, 21.6 + y + min(0, u) * 2, vol=0); a.R('wine', -3 + q, 12 + y, 6, 6, vol=1)
            a.L('wood', 1.6, q - 3, 13 + y, q - 5.4, 11.4 + y + 3 * u, vol=0); a.L('wood', 1.6, q + 3, 13 + y, q + 5.4, 11.4 + y - 3 * u, vol=0); a.E('linen', q * .96, 9.4 + y, 2.9, 2.9, vol=1); a.tone('viol', 1, q - 2, 9 + y, q + 1, 9 + y)
        a.L('wood', 2.2, -7, -3, 7, -5, vol=1); a.L('wood', 2.2, -1, -8, 1, 0, vol=1); self.palm(a)
    def fist(self, a, p):                                       # солдатик взлетает на нити, кувыркается и падает обратно в когти
        Ghost.fist(self, a, p)
        if not getattr(p, 'play', 0): return
        i = p.f; s = max(0, min(1, (i - 1) / 8)); h = 33 * 4 * s * (1 - s); y = -8 - h; q = 360 * s if 0 < s < 1 else 0; top = a.img; a.use('fxfront')
        if h > 6: a.l('viol', 3, 1, 0, -4, 1.4 * math.sin(i * 2), (y - 4) / 2, 4 * math.sin(math.pi * s), y + 6)
        with a.at(4 * math.sin(math.pi * s), y, q, 1.06):
            u = 1.4 if i % 2 and h > 4 else 0
            a.L('brown', 2, -1.8, 4, -2.4 - u, 8, vol=0); a.L('brown', 2, 1.8, 4, 2.4 + u, 8, vol=0); a.L('skin', 1.8, -3, 0, -5.6, -2 - u, vol=0); a.L('skin', 1.8, 3, 0, 5.6, -2 - u, vol=0); a.R('green', -3.4, -2, 6.8, 6.6, vol=1); a.E('skin', 0, -5, 3.6, 3.4, vol=1); a.S('steel', -4.2, -5.4, -3.4, -8.6, 0, -9.8, 3.4, -8.6, 4.2, -5.4, vol=1); a.tone('viol', 3, -2, -5, 1, -5)
        a.img = top
    def horse(self, a, p):
        """деревянная лошадка на колёсиках ездит взад-вперёд у подола"""
        x = 34 + 13 * math.sin(p.t * math.tau); y = 60; r = (x - 34) / 2.4
        a.R('red', x - 7, y - 4, 14, 2.4, vol=1); a.L('wood', 2, x - 4, y - 8, x - 4, y - 4, vol=0); a.L('wood', 2, x + 3, y - 8, x + 3, y - 4, vol=0); a.S('wood', x - 6.4, y - 11, x - 1, y - 12, x + 3, y - 13, x + 5, y - 18, x + 10, y - 15.6, x + 9.4, y - 13.4, x + 6.4, y - 13, x + 5, y - 7.6, x - 5.4, y - 7.6, vol=2)
        a.L('dfur', 1.8, x + 3.6, y - 17, x + 1.6, y - 12.6, vol=0); a.L('dfur', 1.8, x - 6.6, y - 11, x - 9, y - 7, vol=0); a.tone(K, 0, x + 6, y - 16); a.l('red', 3, 1, x - 2, y - 12, x - 2, y - 8)
        for w in (-4.6, 4.6): a.E('dgold', x + w, y - .4, 2.6, 2.6, vol=1); u, v = math.sin(r) * 1.6, math.cos(r) * 1.6; a.l('dgold', 0, 1, x + w - u, y - .4 - v, x + w + u, y - .4 + v)
    def palm(self, a): talons(a, 'bone', 3, 7); Ghost.palm(self, a)
    def strike(self, a, p, j):                                  # душа вырывается из груди и кусает врага
        if j not in (3, 4, 5, 6): return
        x, y = d(p.th); L = {3: -4, 4: 13, 5: 11, 6: -2}[j]; s = {3: .6, 4: 1, 5: .95, 6: .5}[j]
        with a.at(p.hand[0] + x * L, p.hand[1] + y * L, p.th - 90, 1, 1 if x > 0 else -1): specter(a, s, j > 4)
    def aura(self, a, p):
        play = getattr(p, 'play', 0); T = p.f / 10 if play else p.t; p.t = T
        for i in range(4): t = (T + i / 4) % 1; r = 2.6 * (1 - t) + .5; a.E('g_hex' if i % 2 else 'viol', (i * 27) % 62, 60 - 30 * t, r, r, ink=False, vol=1)
        if play: [ring(a, 31, 60, 27, 5.6, 'viol', 2, 1.6, (round(T * 180) + i * 180, round(T * 180) + i * 180 + 110)) for i in (0, 1)]; a.use('fxfront'); self.horse(a, p)
    def fx(self, a, p): pass


class GnevnyyDukh(Ghost):
    id, name, tier, skill = 'gnevnyy_dukh', 'Гневный дух', 3, 'Буря обломков'
    size = .95; mat = 'g_char'; sleeve = 'g_char'; glove = 'g_char'; smear = 'flame'; halo = 'flame'; hand = (49, 42); off = (12, 43); wa = 8; aw = 9; kind = 'swing'; wlen = 27; swidth = 14; so = (17, 36); sh = (44, 36)
    cast = dict(hand=(50, 24), wa=-8, off=(8, 24), lean=0, bob=-2)
    offfree = False
    look = 'Мертвец, сгоревший вместе с домом: обугленное тело в раскалённых трещинах, вместо волос пламя, в пасти жар. Дерётся вырванной балкой, она ещё тлеет.'

    def smoke(self, a, p): fume(a, p, 'g_char', 15, 47, 66, 4)
    def back(self, a, p): rags(a, p, 'coal', 14, 19, 33, 63, 6, 8, 'flame')
    def body(self, a, p):
        s = p.sway; rags(a, p, 'g_char', 14, 16, 32, 63, 5, 2)
        for z in ((31, 37, 28.6, 42, 33, 46, 30 + s * .5, 52, 32 + s, 57), (21, 38, 23.6, 43, 20.6 + s * .5, 49), (41.6, 38, 39, 43, 42 + s * .5, 49), (28.6, 42, 24.6, 45), (33, 46, 37, 47.6)): a.l('flame', 0, 3.4, *z); a.l('flame', 2, 1.8, *z)
        a.l('flame', 3, 1.2, 31, 38, 28.6, 42, 33, 46, 30 + s * .5, 51); a.L('leath', 2.4, 17, 50, 24, 52, vol=0)
    def head(self, a, p):
        blazing(a, p, 'flame', [(19, 28, 21, 5.4, 7, .15), (43, 27, 17, 5, 3, .6), (24.6, 20, 20, 5.6, 7, .75), (38.4, 19, 17, 5.6, 4, .35), (31.4, 18, 21, 6.6, 6, 0)], .06)
        a.S('g_char', 16.6, 27, 18, 16, 24, 10.6, 31, 12.6, 38.6, 10.4, 44.6, 16, 46.4, 27, 42.6, 35, 36, 39, 27, 39, 20, 35, vol=4)
        blazing(a, p, 'flame', [(20.6, 19, 10, 3, 3, .2), (25.8, 17, 14, 3.4, 3.4, .6), (31.4, 18, 11, 3.6, 3, 0), (37, 17, 14, 3.4, 3, .4), (42.2, 19, 9, 3, 2, .8)], .12, False)      # пряди надо лбом
        if p.blink or p.hurt: a.l(K, 0, 2, 22, 22, 29.6, 25); a.l(K, 0, 2, 44, 21, 36, 25)
        else:
            for z in ((20.6, 18.6, 30.6, 23, 29, 27.6, 22.4, 26.4), (45, 17.6, 34.6, 23, 36.4, 27.6, 43, 26)): a.P(K, *z, vol=0, ink=False)
            a.P('flame', 22.6, 21.6, 28.6, 24, 27, 26, 23.6, 25, vol=0, ink=False, lift=1); a.P('flame', 43, 21, 36.4, 24, 38, 26, 41.8, 24.8, vol=0, ink=False, lift=1); a.tone('white', 4, 25, 23, 40, 23)
        m = 3.4 if p.mouth else 0                                                  # раскалённая пасть
        a.P(K, 23.4, 29.6, 28, 31.2, 33, 30, 38, 31.2, 42.4, 29, 40.6, 35 + m, 33, 37.4 + m, 26, 35.4 + m, vol=0, ink=False); a.P('flame', 26, 32.6, 33, 33.6, 40, 32.2, 38.6, 34.4 + m, 33, 36 + m, 27.6, 34.6 + m, vol=0, ink=False, lift=0)
        for x in (26.4, 30.4, 35, 39): a.P('bone', x - 1.5, 30.2, x + 1.5, 30.2, x, 33.4, vol=0, ink=False)
        for z in ((19.4, 28, 22, 30, 21, 33), (44, 28, 42.6, 32)): a.l('flame', 1, 1.6, *z)
    def offhand(self, a, p):
        if p.pose == 'skill' and 2 <= p.f <= 7: self.openhand(a, p.fo - p.oa); return
        a.P('grey', -6, -8, 1, -10.4, 6.4, -7, 6, -1, 1, 2, -5, 0, vol=2, lift=-1); a.l('flame', 2, 1.4, -1, -9, 1, -5, -1, -2, 1, 0); self.palm(a)
    def weapon(self, a, p):
        a.P('wood', -3, 10, 3, 9, 4.4, -14, -4.4, -14, vol=2, lift=-1); a.P('coal', -4.4, -12, 4.4, -12, 4.6, -24, 1.4, -29, .4, -24, -2.6, -30, -4.6, -22, vol=2); a.l('flame', 2, 1.6, -2, -13, 1, -17, -1, -21, 2, -25); a.l('flame', 3, 1.2, 1, -28, 0, -25); a.L('rust', 2.6, -4, -7, 4, -8, vol=1)
        for x, y in ((4, -14), (4.4, -20), (-4, -17)): a.L('steel', 1.4, x * .6, y, x * 2, y - 1, vol=0)
    def aura(self, a, p):
        circle(a, p, 6, n=2)
        for i in range(4): t = (p.t + i / 4) % 1; a.tone('flame', 3 - int(t * 3), 4 + (i * 23) % 56, 54 - 48 * t, 5 + (i * 23) % 56, 54 - 48 * t)
    def strike(self, a, p, j):                                  # балка оставляет полосу огня, из неё вылетают горящие щепки
        if not p.sw: return
        out, inn = sweep(a, self, p, 'flame', 16, 2)
        for i, (x, y) in enumerate(along(out, .25, .42, .58, .74, .9)):
            q = math.degrees(math.atan2(x - 38, -(y - 38)))
            with a.at(x, y, q - 40): L = (6, 9, 7, 11, 8)[i] + 2 * (j == 4); a.S('flame', -3, 3, -2, -2, 0, -L, 2.4, -2, 3, 3, vol=1, lift=-1); a.S('flame', -1.4, 3, 0, -L * .5, 1.4, 3, vol=0, ink=False, lift=1)
        if j > 3:
            x, y = d(p.th); X, Y = p.hand[0] + x * 26, p.hand[1] + y * 26; [thing(a, 6, X + d(p.th - 70 + i * 46)[0] * (10 + 6 * (j - 4)), Y + d(p.th - 70 + i * 46)[1] * (10 + 6 * (j - 4)), i * 50, .55) for i in range(4)]
    def fx(self, a, p):
        h = min(1, (p.f + 1) / 3) if p.f < 7 else 1 - (p.f - 6) * .22; p2 = type(p)(**{**p.__dict__, 't': p.f / 9})
        for i in range(2): ring(a, 31, 34 + i * 18, 40 * h, 12 * h, 'flame', 2 + i, 2, (p.f * 70 + i * 180, p.f * 70 + i * 180 + 170))
        orbit(a, p2, (6, 7, 6, 6, 7, 6, 7, 6), 42 * h, 17, 40, 1.45, 2)


class DukhBuri(Ghost):
    id, name, tier, skill = 'dukh_buri', 'Дух бури', 4, 'Смерч'
    size = .93; mat = 'g_gale'; sleeve = 'g_gale'; cuff = 'dgold'; glove = 'g_gale'; smear = 'glow'; halo = 'g_gale'; aw = 9; kind = 'thrust'; hand = (50, 39); wa = 6; wlen = 24; off = (10, 40); reach = 12; thin = 56
    cast = dict(hand=(53, 24), wa=-4, off=(7, 24), lean=0, bob=-1)
    offfree = False
    look = 'Мёртвый владыка грозы: плащ из туч, борода из дождевых облаков, ржавая золотая корона. Ниже пояса живой смерч, в руке молния, в воронке кружат обломки.'

    def funnel(self, a, p, s=1, sp=1, top=45):
        for i in range(6):
            y = 63 - i * (63 - top) / 5; w = (2 + i * 3.1) * s; q = p.t * 6.283 * sp; x = 30 + 2.2 * math.sin(q + i * 1.1) * (1 - i / 6)
            a.E('g_gale', x, y, w, 2.9 * s, vol=2, lift=i % 2 - 1); a.l('g_gale', 4 if i % 2 else 3, 1.2, *sum(([x + w * .8 * math.cos(z / 5 + q + i), y + 1.4 * math.sin(z / 5 + q + i)] for z in range(0, 9, 2)), []))
    def smoke(self, a, p):
        self.funnel(a, p, 1.05); q = p.t * 6.283; thing(a, 6, 30 + 15 * math.cos(q), 54 + 3 * math.sin(q), q * 57, .7); thing(a, 7, 30 - 13 * math.cos(q), 58 - 3 * math.sin(q), -q * 57, .5)
    def back(self, a, p):
        for x, y, r in ((10, 40, 7), (52, 39, 7), (12, 31, 8.4), (50, 30, 8.4), (18, 24, 8), (45, 23, 8)): a.E('g_gale', x, y + math.sin(p.t * 6.283 + x) * .6, r, r * .86, vol=3, lift=-1)
    def body(self, a, p):
        a.S('g_gale', 14, 37, 20, 31, 42, 31, 48, 37, 45, 47, 31, 51, 17, 47, vol=4); a.l('glow', 1, 1.4, 24, 38, 22, 42, 25, 43, 22, 48); a.l('glow', 1, 1.4, 40, 38, 42, 42, 39, 43, 41, 47)
        for x, y, r in ((13, 36, 7), (49, 35, 7), (20.6, 33, 5.6), (42, 33, 5.6)): a.E('g_gale', x, y, r, r * .8, vol=2, lift=0)
        a.L('dgold', 2.8, 18, 48.6, 31, 51.6, 44, 48.6, vol=1); a.gem('glow', 31, 51, 2.6)
    def head(self, a, p):
        a.S('g_gale', 14.6, 33, 14.6, 18, 21, 8.6, 42, 8.6, 47.6, 18, 47.6, 33, 41, 39, 21, 39, vol=3, lift=-1); visage(a, p, 'g_gale', 'glow', 'mad', 'line', True, True); q = math.sin(p.t * 6.283) * .5
        for x, y, r in ((17, 29, 4.4), (45.6, 28, 4.4), (19.6, 35, 5), (43.4, 34, 5), (25, 40, 5.4), (39, 39.6, 5.4), (32, 44 + q, 5.8), (31, 50 + q, 3.8)): a.E('g_pale', x, y, r, r * .88, vol=2)      # борода из облаков
        a.S('g_pale', 22, 32, 28, 30.6, 33, 32, 38, 30.4, 43, 31, 41, 38, 32, 43, 24, 39, vol=3, ink=False)
        for k in (-1, 1): a.S('g_pale', 33, 29.6, 33 + k * 5, 27.8, 33 + k * 11, 30, 33 + k * 14, 27.6, 33 + k * 12, 32.4, 33 + k * 6, 32.6, vol=1)
        a.S(K, 30, 32.6, 33, 32, 36, 32.6, 35, 34 + (3 if p.mouth else 0), 31, 34 + (3 if p.mouth else 0), vol=0, ink=False)
        for x, y, r in ((16, 15, 5), (20, 9.6, 5.4), (44, 9, 5.4), (47, 15, 4.6)): a.E('g_pale', x, y, r, r * .8, vol=2, lift=-1)
        a.P('dgold', 19, 13.6, 16.6, 1, 23.6, 6, 26.6, -3, 31.6, 4.6, 36.6, -3, 40, 6, 47, 1, 45, 13.6, 38, 11.4, 32, 10.8, 25.6, 11.6, vol=2); a.gem('glow', 32, 7.2, 2.2); a.l('g_gale', 3, 1.2, 24, 11, 25, 8)
    def offhand(self, a, p):                                                # шаровая молния в ладони
        self.palm(a); r = 4.6 + .4 * math.sin(p.t * 6.283); a.E('glow', 0, -7, r, r, vol=1); a.E('white', 0, -7, 2, 2, vol=0, ink=False)
        for i in range(4): u, v = d(p.t * 90 + i * 90); a.l('glow', 1, 1.2, u * (r + 1), -7 + v * (r + 1), u * (r + 3), -7 + v * (r + 3))
    def weapon(self, a, p): a.P('glow', 1, 12, 5, -2, 1, -2, 6, -13, 1.4, -13, 3, -25, -5, -10, -1, -10, -5, 1, -1, 1, vol=1); a.l('white', 4, 1.2, 0, -8, 1, -18)
    def tweak(self, k): f = k['f']; k['dx'] = (0, -4, 4, 18, 34, 44, 34, 16, 0, 0)[f]
    def aura(self, a, p):
        if p.pose in ('attack', 'skill') and p.f in (2, 3, 4, 5): [zigzag(a, 4 + i * 27, 20, 2 + i * 29, 42, 'glow', 3, 1.2, i + p.f) for i in (p.f % 2, 2)]
    def strike(self, a, p, j):                                  # молния бьёт с острия и ветвится по врагу
        if j not in (3, 4, 5): return
        x, y = d(p.th); px, py = p.hand[0] + x * 22, p.hand[1] + y * 22; L = {3: 10, 4: 30, 5: 24}[j] * (.72 if y < -.5 and x < 0 else 1); q = lambda k, r: (px + d(p.th + k)[0] * r, py + d(p.th + k)[1] * r)
        zigzag(a, px, py, *q(0, L), 'glow', 3, 3.4 if j == 4 else 2, j)
        if j > 3: [zigzag(a, *q(0, L * t), *(v + w * L * r for v, w in zip(q(0, L * t), d(p.th + k))), 'glow', 2, 1.4 if j == 4 else .8, j + i) for i, (t, k, r) in enumerate(((.25, -62, .6), (.45, 58, .55), (.7, -48, .4)))]; burst(a, *q(0, L), 9 if j == 4 else 14, 'g_gale', 7, j * 23, 1.6, 4, .55)
    def fx(self, a, p):
        self.funnel(a, type(p)(**{**p.__dict__, 't': p.f / 5}), 2 * min(1, (p.f + 1) / 3) if p.f < 7 else 1.3, 2, 14); p2 = type(p)(**{**p.__dict__, 't': p.f / 9})
        orbit(a, p2, (6, 7, 1, 6, 0), 27, 9, 34, 1.1, 3)
        if p.f in (3, 4, 5, 6): zigzag(a, 44, -8, 52 + p.f, 60, 'glow', 6, 3, p.f)


def possess(a, p, x, mat, y=60):
    """дух влетает во врага, тот светится чужими глазами"""
    t = min(1, p.f / 4)
    if t < 1: X = 50 + (x - 50) * t; a.S(mat, X + 7, 34, X + 2, 28, X - 5, 30, X - 20, 38, X - 6, 41, X + 3, 40, vol=2); a.tone(K, 0, X + 1, 33, X + 5, 33)
    if a.nofolk:                                                           # настоящий враг стоит на своей клетке: над ним чужие глаза и дымка
        if p.f >= 4: [a.S(mat, x + k * 13, y - 34, x + k * 17, y - 42 - p.f % 2 * 3, x + k * 9, y - 39, vol=1) for k in (-1, 1)]; a.S(mat, x - 5, y - 40, x, y - 52 + p.f % 2 * 3, x + 5, y - 40, vol=1); ring(a, x, y - 1, 21, 5, mat, 4, 2)
        return
    s = 1 if p.f < 4 or p.f % 2 else -1; m = 'brown' if p.f < 4 else mat
    a.L('brown', 2.8, x - 2, y - 8, x - 3 - s, y, vol=1); a.L('brown', 2.8, x + 3, y - 8, x + 4 + s, y, vol=1); a.R('green', x - 5, y - 20, 11, 13, vol=2); a.E('skin' if p.f < 4 else mat, x, y - 26, 6, 6, vol=2); a.S('steel', x - 7, y - 27, x - 5, y - 33, x, y - 35, x + 5, y - 33, x + 7, y - 27, vol=2)
    if p.f < 4: a.tone(K, 0, x - 3, y - 25, x + 1, y - 25)
    else:
        for k in (-3, 1): a.R('red', x + k, y - 26, 2, 2, ink=False, vol=0)
        for k in (-1, 1): a.L('skin', 2.4, x + k * 5, y - 17, x + k * 10, y - 22 + k * s * 2, vol=0)
        flames(a, x, y - 34, .9, mat, p.t, 5)


# ================================================================== предки
def waves(a, p, m1, m2, s=1):
    """звук бубна: кольца летят от бубна к врагу"""
    if not 4 <= p.f <= 6: return
    x, y = p.off; f = p.f - 4; u, v = d(p.th); a0 = p.th - 90
    if f == 0: burst(a, x, y, 17 * s, m1, 10, 8, 1.5)
    for i in range(3):
        R = (12 + f * 13 - i * 7) * s
        if R > 6:
            with a.at(x, y, p.th): a.l(m1 if i % 2 else m2, 3 if i % 2 else 4, 2.4 - i * .4, *[c for q in range(-40, 41, 8) for c in (R * math.sin(math.radians(q)) * 1.05, -R * math.cos(math.radians(q)))])
    for i in range(3): R = (16 + f * 13) * s; q = d(p.th - 26 + i * 26); a.star(x + q[0] * R, y + q[1] * R, m1, 1 + (i == 1))


def amulet(a, x, y, s=1, mat='wood'):
    with a.at(x, y, 0, s):
        a.E(mat, 0, 0, 9.4, 9.4, vol=2); a.E('paper', 0, 0, 6.8, 6.8, vol=1)
        for i in range(4): u, v = d(i * 90 + 45); a.l('red', 2, 1.6, 0, 0, u * 6, v * 6)
        a.gem('amber', 0, 0, 2.4)
        for k in (-1, 0, 1): a.S('white', k * 5 - 1.4, 9, k * 5 + 1.4, 9, k * 6 + .6, 15, k * 6 - 1, 15, vol=0)


def rise(a, p, x, y, mat):
    """павший поднимается в столбе света"""
    h = min(1, max(0, (p.f - 1) / 4)); w = 11 * min(1, (p.f + 1) / 3) * (1 if p.f < 7 else .6)
    for k in (-1, 1): a.l(mat, 3, 2, x + k * w, y + 1, x + k * w * .8, y - 56)
    for i in range(6): t = (p.f / 6 + i / 6) % 1; a.star(x - 8 + (i * 7) % 17, y - 52 * t, mat, 1 + i % 2)
    with a.at(x + 14 * (1 - h), y - 4 * (1 - h), -82 * (1 - h)): buddy(a, 0, 0, 'red')
    ring(a, x, y + 1, w + 4, 4, mat, 4, 1.8)


class DukhKhranitel(Ghost):
    id, name, tier, skill = 'dukh_khranitel', 'Дух-хранитель', 1, 'Оберег'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .91; mat = 'g_kin'; sleeve = 'g_kin'; glove = 'g_kin'; smear = 'amber'; halo = 'g_kin'; aw = 7.2; hand = (48, 43); off = (14, 43); wa = 12; kind = 'beat'; wlen = 13
    cast = dict(hand=(53, 34), wa=0, off=(12, 40), lean=2, bob=0)
    offfree = False
    look = 'Дух очага под треснувшей деревянной личиной, из-под неё торчат седые космы. Стучит колотушкой в оберег-бубен, и звуковые кольца разлетаются во врага. Этим же бубном прикрывает соседа.'

    def smoke(self, a, p): fume(a, p, 'g_kin', 12, 46, 68, 4)
    def back(self, a, p): rags(a, p, 'dfur', 13, 17, 34, 63, 6, 4)
    def body(self, a, p):
        rags(a, p, 'g_kin', 12, 14, 33, 63, 4, 5); soulcage(a, p, 'g_kin', 'flame', 45.6); a.S('dfur', 16.6, 40, 18, 32.6, 25, 31, 37, 31, 44, 32.6, 45.4, 40, 40, 42, 36, 38.6, 31, 41, 26, 38.6, 22, 42, vol=3); a.L('red', 2.2, 19.6, 52.4, 31, 54, 42.6, 52.4, vol=0); a.L('red', 1.6, 35, 53.6, 36 + p.sway, 60, vol=0)
    def head(self, a, p):
        s = p.sway * .8; a.S('grey', 15.6, 36, 15, 20, 20, 9, 31, 5, 42, 9, 47.4, 20, 47, 35, 44 + s, 42, 41, 36, 23, 37, 18 + s, 43, vol=4, lift=0); [a.l('grey', 1, 1.2, *z) for z in ((18, 34, 18, 20, 22, 12), (45, 33, 45, 22), (30, 7, 29, 12))]
        for k in (-1, 1): a.L('wood', 2.4, 32 + k * 8, 11, 32 + k * 12, 3, 32 + k * 11, -3, vol=1); a.L('wood', 1.8, 32 + k * 12, 4, 32 + k * 17, 0, vol=0)
        a.S('wood', 20.6, 14, 32, 9.6, 43.8, 14, 44.4, 24, 40, 33, 33, 38.4, 26, 33, 20.4, 24, vol=3, lift=-1)
        for x, k in ((27, 1), (38.6, -1)):
            a.S(K, x - 3.6, 21.6 - k * .6, x, 18.6, x + 3.6, 21.6 + k * .6, x, 25.4, vol=0, ink=False)
            if not (p.blink or p.hurt): a.flat('amber', 3, x - 1, 21, x + 1, 21, x + 1, 24, x - 1, 24); a.tone('white', 4, x - 1, 21)
        a.P('wood', 31.4, 17, 34.6, 17, 35.4, 27, 33, 28.4, 30.6, 27, vol=1); a.l('red', 2, 1.8, 23.4, 16.4, 32.6, 13.6, 42, 16.4); a.l('linen', 2, 1.4, 23, 27, 26.6, 30); a.l('linen', 2, 1.4, 42, 27, 39, 30); a.S(K, 28.6, 31, 33, 30.4, 37.6, 31, 36, 33 + (2 if p.mouth else 0), 30, 33 + (2 if p.mouth else 0), vol=0, ink=False); [a.tone('bone', 3, x, 31) for x in (30, 33, 36)]
        a.l(K, 0, 1, 40, 11.6, 38.4, 15, 40, 17)
    def offhand(self, a, p): amulet(a, 0, 0, 1 + (.12 if p.pose == 'attack' and p.f == 4 else 0))
    def weapon(self, a, p): a.L('wood', 2.6, 0, 6, 0, -10, vol=1); a.E('wine', 0, -12.4, 3.8, 3.6, vol=2, lift=1); a.L('bone', 1.8, -2, -9, 2, -9, vol=0)
    def beatfx(self, a, p): waves(a, p, 'amber', 'white')
    def fx(self, a, p):
        h = min(1, p.f / 3) if p.f < 7 else 1 - (p.f - 6) * .3; x = next_x(self) if a.nofolk else 80
        buddy(a, x, 60); ring(a, x, 46, 17 * h, 20 * h, 'amber', 3, 2.2); ring(a, x, 46, 14 * h, 17 * h, 'amber', 4, 1); amulet(a, x, 20, .8 * h) if h > .2 else None


class Predok(Ghost):
    id, name, tier, skill = 'predok', 'Предок', 2, 'Защита предков'
    size = .95; mat = 'g_kin'; sleeve = 'brown'; cuff = 'fur'; glove = 'g_kin'; smear = 'amber'; halo = 'g_kin'; aw = 8; kind = 'swing'; hand = (49, 41); wa = 4; wlen = 24; swidth = 9; off = (14, 50.5)
    cast = dict(hand=(51, 28), wa=-4, off=(9, 30), lean=-1, bob=-1)
    look = 'Дед рода, умерший три века назад: седая борода до пояса, волчья шкура, посох с рысьим черепом. За его ударом бьёт когтистая лапа рыси. Рядом с ним никто не трусит.'

    def smoke(self, a, p): fume(a, p, 'g_kin', 13, 47, 67, 4)
    def back(self, a, p): rags(a, p, 'fur', 13, 18, 33, 64, 6, 2)
    def body(self, a, p):
        rags(a, p, 'brown', 12, 14, 33, 63, 5, 7); a.L('red', 2.8, 19, 51, 31, 52.6, 43, 51, vol=1); a.L('red', 1.8, 38, 52, 39 + p.sway, 60, vol=0); [a.star(x, 57, 'g_kin', 1) for x in (24, 32)]
        a.S('fur', 15.6, 40, 17.6, 32, 25, 30, 37, 30, 44.6, 32, 46.6, 40, 41, 43, 37, 40, 31, 44, 25, 40, 21, 43, vol=3, lift=-1)
    def head(self, a, p):
        s = p.sway; a.S('grey', 14.6, 37, 14.6, 18, 21, 8, 31, 5, 42, 8, 47.6, 18, 47.6, 37, 41, 40, 21, 40, vol=3); visage(a, p, 'g_kin', 'white', 'sad', 'line', True, True)
        a.S('silver', 18.6, 26, 22.6, 30, 28, 30, 33, 29.6, 38, 30, 43, 28.6, 45.6, 25.6, 45, 35, 41, 43, 37.6 + s, 51, 33 + s, 58, 29 + s, 52, 24 + s * .6, 47, 20.4, 40, 17.6, 33, vol=4, lift=-1)
        for z in ((24, 33, 26.4, 40, 28 + s, 49), (32.6, 34, 32, 42, 32.4 + s, 53), (40, 33, 38, 40, 36 + s, 48)): a.l('grey', 1, 1.4, *z)
        a.S('silver', 23.4, 30, 28, 27.6, 33, 29, 38, 27.4, 42.6, 29.8, 38, 31.6, 33, 31, 28, 31.8, vol=1, lift=-1); a.S(K, 30.6, 32.4, 33, 31.8, 35.6, 32.4, 34.6, 33.6 + (2.4 if p.mouth else 0), 31.4, 33.6 + (2.4 if p.mouth else 0), vol=0, ink=False)
        for z in ((22.6, 17.4, 29, 17.8), (35, 17.8, 42, 17)): a.L('silver', 2.2, *z, vol=0, lift=0)
        feather(a, 22, 11, -30, 'black', .74, s * .5); feather(a, 27, 8.6, -12, 'red', .74, s * .5); a.L('leath', 3.4, 16.4, 14.6, 24, 11.6, 32, 10.6, 40, 11.4, 46.4, 14, vol=1); [a.E('bone', x, y, 1.3, 1.3, vol=0) for x, y in ((21, 12.8), (27, 11), (38, 11), (43, 12.6))]; a.gem('amber', 32.6, 10.6, 2)
    def weapon(self, a, p):
        a.L('wood', 3.2, 0, 17, 0, -18, vol=1); a.S('bone', -5.4, -20, -5.4, -25, 0, -27.4, 5.4, -25, 5.4, -20, 2.4, -15.6, -2.4, -15.6, vol=2); [a.S(K, k * 1, -21, k * 2.4, -23, k * 4.2, -21, k * 2.6, -19.6, vol=0, ink=False) for k in (-1, 1)]; a.tone('amber', 4, -3, -22, 2, -22); [a.P('bone', k * 5.4, -23, k * 2.8, -25.6, k * 6.4, -31, vol=1) for k in (-1, 1)]; [a.P('bone', x - 1, -16, x + 1, -16, x, -13, vol=0) for x in (-1.6, 1.6)]
        a.L('red', 2.4, -2, -11, 2, -11, vol=0); feather(a, 1, -10, 165, 'silver', .66, p.sway * .6); feather(a, -2, -10, 205, 'red', .66, p.sway * .6)
    def strike(self, a, p, j):                                  # за посохом проступает лапа рыси и полосует врага
        if not p.sw: return
        out, inn = sweep(a, self, p, 'g_kin', 8, 0, 'amber')
        if j < 4: return
        x, y = d(p.th); X, Y = p.hand[0] + x * 18, p.hand[1] + y * 18; g = 1 if j == 4 else .8
        with a.at(X, Y, p.th - 90, 1, 1 if x > 0 else -1):
            for i in range(4): u = (i - 1.5) * 6.4; h = 18 - abs(i - 1.5) * 3; b = 2.6 * g; a.P('amber', u + 7, -h, u + 4 + b, -h * .3, u + b, h * .4, u - 7, h, u - b, h * .3, u + 3 - b, -h * .3, vol=1, lift=0); a.l('white', 4, 1, u + 5, -h * .5, u + 1, h * .3)
    def fx(self, a, p):
        h = min(1, p.f / 4) if p.f < 7 else 1 - (p.f - 6) * .3
        ring(a, 31, 60, 46 * h, 9 * h, 'amber', 3, 2); ring(a, 31, 60, 46 * h, 60 * h, 'amber', 4, 1.6, (270, 450)); ring(a, 31, 60, 42 * h, 55 * h, 'amber', 2, 1, (270, 450))
        for i in range(5): u, v = d(-70 + i * 35); a.star(31 + u * 46 * h, 60 + v * 60 * h, 'amber', 2)


def bird(a, x, y, q, s=1, f=0):
    """птица-душа летит в сторону q, крылья машут"""
    with a.at(x, y, q - 90, s, s if d(q)[0] > 0 else -s):
        w = -1 if f % 2 else .8
        a.P('g_kin', -2, -1, -9, -8 * w - 1, -7, -15 * w - 1, 0, -9 * w, 3, -1, vol=1, lift=1); a.S('amber', 9, 0, 6, -3, 1, -2.4, -6, -1, -13, -4, -11, 0, -13, 3, -5, 3, 3, 3.4, 7, 2.4, vol=1); a.P('g_kin', 1, 0, -5, -10 * w, -1, -16 * w, 5, -8 * w, 6, 0, vol=1, lift=1); a.tone(K, 0, 5, -1); a.P('bone', 8.4, -1, 12, .6, 8.4, 1.4, vol=0, ink=False)


class DukhRoda(Ghost):
    id, name, tier, skill = 'dukh_roda', 'Дух рода', 3, 'Возвращение'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .94; mat = 'g_kin'; sleeve = 'emer'; cuff = 'dgold'; glove = 'g_kin'; smear = 'amber'; halo = 'g_kin'; aw = 8.4; kind = 'beat'; hand = (49, 40); wa = 8; wlen = 18; swidth = 9; off = (13, 42)
    cast = dict(hand=(30, 34), wa=-62, off=(18, 40), lean=0, bob=0)
    offfree = False
    look = 'Хранительница рода, седая старуха в рысьей шкуре: косы с бусинами, ритуальные шрамы на щеках, шаманский бубен. На его стук слетаются птицы-души и поднимаются павшие.'

    def smoke(self, a, p): fume(a, p, 'g_kin', 13, 47, 65, 4)
    def back(self, a, p): rags(a, p, 'emer', 14, 19, 33, 62, 6, 5, 'dgold')
    def body(self, a, p):
        rags(a, p, 'emer', 12, 14, 33, 63, 5, 2); a.P('leath', 27, 40, 36, 40, 35, 56, 31.6, 61, 28, 56, vol=2); [a.l('red', 2, 1.4, 28.6, y, 31.4, y - 2.4, 34.4, y) for y in (47, 57)]; a.L('dgold', 2.6, 19.6, 51, 43, 51, vol=1); a.gem('emer', 31.4, 51, 2.4)
        a.S('fur', 16, 39, 18, 32, 25, 30.6, 37, 30.6, 44.4, 32, 46.4, 39, 40, 41, 31, 44, 22, 41, vol=3, lift=-1); [a.P('bone', x - 1.2, 41 - abs(x - 31) * .2, x + 1.2, 41 - abs(x - 31) * .2, x, 46 - abs(x - 31) * .2, vol=0) for x in (23.6, 27.4, 35.4, 39)]; a.gem('amber', 31.4, 42, 2.6)
    def head(self, a, p):
        s = p.sway
        for k, x in ((-1, 20.6), (1, 43)): a.P('fur', x - 5, 13, x + 5, 11, x + k * 4, -2, vol=2, lift=-1); a.P('dfur', x - 2, 10, x + 2, 9.6, x + k * 3, 2, vol=0, ink=False); a.l(K, 0, 1.6, x + k * 4, -1, x + k * 4.6, -4)
        a.S('fur', 13.6, 34, 14, 17, 21, 6.6, 31, 3.6, 42, 6.6, 48, 17, 48, 33, 43, 39, 20, 39, vol=4, lift=-1); [a.l('dfur', 2, 1.8, *z) for z in ((16.6, 24, 19, 22), (16.4, 29, 19, 28), (46, 23, 44, 21), (46.4, 28, 44, 27), (27, 5.6, 28, 9), (37, 5.6, 36, 9))]
        a.S(M['dfur'][0], 19, 33, 19, 21, 24, 14, 33, 12, 41.4, 14, 45, 23, 44, 34, 38, 38.4, 24, 38.4, vol=0, ink=False)
        with a.at(0, 1): visage(a, p, 'g_kin', 'emer', 'sad', 'line', False, True, True); a.l('g_kin', 1, 1.2, 24.6, 28.4, 27, 32); a.l('g_kin', 1, 1.2, 41, 28, 39, 32); a.l('g_kin', 1, 1, 29.6, 34.6, 31, 35.6); a.l('g_kin', 1, 1, 36.4, 34.4, 35, 35.6)
        a.S('silver', 19.6, 27, 20.6, 18, 26, 13, 33, 11.6, 40.4, 13, 44.6, 19, 45, 27, 41, 19.6, 35, 15.6, 31.6, 18.6, 27.6, 16, 22.4, 20.4, vol=2, lift=-1)
        a.l('red', 1, 1.6, 23, 29, 26.4, 30.4); a.l('red', 1, 1.6, 42.6, 28.6, 39.4, 30.4); a.gem('emer', 32.6, 10.6, 2.2); [a.P('bone', x - 1.2, 8, x + 1.2, 8, x, 12, vol=0) for x in (24.6, 28.4, 37, 40.6)]
        for k, x in ((-1, 19.6), (1, 44.6)): a.L('silver', 4, x, 31, x + k * 1.6, 40, x + k * 1 + s, 50, vol=2, lift=-1); [a.L('red' if y == 47 else 'dgold', 2, x + k * 1.4 - 2.4 + s * (y - 38) / 12, y, x + k * 1.4 + 2.4 + s * (y - 38) / 12, y, vol=0) for y in (37, 47)]
    def offhand(self, a, p):
        a.E('wood', 0, 0, 12, 12, vol=2, lift=-1); a.E('paper', 0, 0, 9.8, 9.8, vol=2, lift=-1); ring(a, 0, 0, 7.4, 7.4, 'red', 1, 1.4); a.l('red', 1, 1.6, 0, -5, 0, 5); a.l('red', 1, 1.6, -3.6, -3, 0, 0, 3.6, -3); a.l('red', 1, 1.6, -3, 4, 0, 1, 3, 4)
        for k in (-1, 0, 1): feather(a, k * 6, 11, 180 + k * 14, 'silver' if k else 'red', .56, p.sway * .6)
    def weapon(self, a, p): a.L('bone', 2.8, 0, 8, 0, -11, vol=1); a.S('wine', -4.4, -12, 0, -10, 4.4, -12, 5, -17, 0, -20, -5, -17, vol=2, lift=1); a.L('dgold', 2, -3.4, -11.4, 3.4, -11.4, vol=0); feather(a, 1, 7, 165, 'silver', .56, p.sway * .6)
    def beatfx(self, a, p):
        waves(a, p, 'amber', 'white', 1.25)
        if 5 <= p.f <= 6: [bird(a, p.off[0] + d(p.th + k)[0] * (18 + (p.f - 4) * 17 + r), p.off[1] + d(p.th + k)[1] * (18 + (p.f - 4) * 17 + r), p.th + k * .5, z, p.f + i) for i, (k, r, z) in enumerate(((-44, 0, .8), (40, 2, .8), (0, 8, 1)))]
    def fx(self, a, p):
        for r in (0, 1): q = (p.f * 6 + r * 14) % 30; ring(a, p.off[0], p.off[1], 12 + q, 12 + q, 'amber', 3, 1.3)
        rise(a, p, next_x(self) if a.nofolk else 82, 60, 'amber')


def wolf(a, m='amber', bite=False):
    """голова волка-предка смотрит вправо"""
    a.S(m, -20, 10, -12, -2, -5, -8, 4, -7, 9, -3, 18, 0, 18, 3.4, 9, 4 if bite else 2, 8, 6 if bite else 8, 15, 7 if bite else 12, 12, 11 if bite else 16, 2, 14 if bite else 17, -6, 17, -13, 16, vol=3, lift=-1); a.P(m, -8, -5, -9, -17, -1, -8, vol=1); a.P(m, -1, -7, 2, -17, 6, -6, vol=1)
    a.P('teal', 1, -2, 6, -1, 5, 1, 2, 1, vol=0, ink=False, lift=1); a.tone(K, 0, 16, 0, 17, 0); [a.P('white', x - 1.2, 2.4, x + 1.2, 2.4, x, 6.4, vol=0, ink=False) for x in (11, 15)]; a.P('white', 10, 7 if bite else 11, 12.6, 7 if bite else 11.6, 11.4, 4 if bite else 7.6, vol=0, ink=False); a.l(m, 4, 1.2, -11, 4, -6, -3)


class VelikiyPredok(Ghost):
    id, name, tier, skill = 'velikiy_predok', 'Великий предок', 4, 'Зов рода'; folk = True      # в умении нарисованы чужие бойцы, для игры есть кадры без них
    size = .9; mat = 'g_kin'; sleeve = 'wine'; cuff = 'dgold'; glove = 'g_kin'; smear = 'amber'; halo = 'amber'; aw = 9.2; kind = 'swing'; hand = (49, 41); wa = 4; wlen = 28; swidth = 13; off = (12.5, 51)
    cast = dict(hand=(51, 25), wa=-4, off=(6, 25), lean=-1, bob=-2)
    look = 'Прародитель: погребальная золотая маска, из-под неё белая борода до пояса, оленьи рога, венец из вороньих и орлиных перьев. Его тотем помнит всех, кто умер. С ударом из него вырывается волк-предок.'

    def smoke(self, a, p): fume(a, p, 'g_kin', 15, 48, 66, 5)
    def back(self, a, p):
        for i in range(11):                                              # венец из перьев
            with a.at(31, 23, -80 + i * 16 + p.sway): a.S(('black', 'silver', 'wine')[i % 3], -3, -12, -3.6, -22, 0, -29 + abs(i - 5) * .5, 3.6, -22, 3, -12, vol=2); a.l('dgold', 2, 1, 0, -13, 0, -24)
        rags(a, p, 'wine', 15, 22, 33, 63.6, 7, 4, 'dgold')
    def body(self, a, p):
        rags(a, p, 'wine', 14, 16, 33, 63, 5, 6); a.L('fur', 3.2, 18, 51.4, 44, 51.4, vol=1, lift=-1)
        for k in (-1, 1): a.S('fur', 31 + k * 3, 36, 31 + k * 9, 30.6, 31 + k * 17, 30.6, 31 + k * 21, 36, 31 + k * 19, 41, 31 + k * 13, 42, 31 + k * 8, 40, vol=3, lift=-1); a.gem('teal', 31 + k * 13, 37, 2)
    def head(self, a, p):
        s = p.sway
        for k in (-1, 1):                                                # рога
            with a.at(31.4 + k * 11, 11, 0, k, 1): a.L('bone', 3, 0, 0, 7, -5, 11, -14, vol=1); a.L('bone', 2.4, 7, -5, 14, -5, 17, -10, vol=1); a.L('bone', 2, 10, -10, 6, -15, vol=1)
        a.S('silver', 15, 36, 15, 19, 21, 9, 42, 9, 47.6, 19, 47.6, 36, 41, 40, 21, 40, vol=3, lift=-1)
        a.S('dgold', 19.4, 14, 32, 9, 44.4, 14, 45, 24, 41.6, 31, 37, 35, 28, 35, 22.4, 31, 19, 24, vol=4, lift=0)
        for k, x in ((-1, 27), (1, 38.6)):
            a.P(K, x - 3.8, 19.6 + k, x + 3.8, 19.6 - k, x + 2.8, 25, x - 2.8, 25, vol=0, ink=False)
            if not (p.blink or p.hurt): a.flat('teal', 3, x - 1, 21, x + 2, 21, x + 2, 24, x - 1, 24); a.tone('white', 4, x, 21)
        a.P('dgold', 31, 16, 34.6, 16, 35.8, 27, 33.4, 28.6, 30.4, 27, vol=1, lift=1); a.l('wine', 2, 1.6, 21, 26, 25.6, 30); a.l('wine', 2, 1.6, 43.6, 26, 40.6, 30); a.l('dgold', 1, 1.2, 22.6, 17.6, 30, 18.6); a.l('dgold', 1, 1.2, 35.6, 18.6, 43.4, 17.4)
        a.S('silver', 19.6, 29, 24, 31.6, 29, 31, 33, 31.6, 37.4, 31, 42.6, 31, 45.6, 28, 45, 37, 41, 45, 37.6 + s, 53, 33 + s, 60, 29 + s, 54, 24 + s * .6, 49, 20.4, 42, 18, 35, vol=4, lift=0); a.S(K, 30, 31.4, 33, 30.6, 36.4, 31.4, 35.4, 33.4 + (2.6 if p.mouth else 0), 31, 33.4 + (2.6 if p.mouth else 0), vol=0, ink=False)
        for z in ((25, 35, 27, 42, 28.4 + s, 51), (32.8, 37, 32.4, 45, 32.8 + s, 55), (40, 35, 38.4, 42, 36.6 + s, 50)): a.l('silver', 1, 1.4, *z)
        a.L('dgold', 2.4, 29.4 + s * .6, 50, 36.4 + s * .6, 50, vol=1)
        a.P('dgold', 17, 15, 32, 7.6, 46.6, 14, 45.6, 18, 32, 12.6, 18, 19, vol=2, lift=1); a.gem('ruby', 32.4, 10.4, 2.4)
    def weapon(self, a, p):
        a.L('wood', 3.6, 0, 18, 0, -8, vol=1); a.R('wine', -5, -14, 10, 8, vol=2, lift=1); a.R('dgold', -5.4, -22, 10.8, 8, vol=2); a.R('teal', -5, -29, 10, 7, vol=2, lift=-1)
        for y in (-11, -19, -26): a.flat(K, 0, -4, y - 1, -1, y - 1, -1, y + 1, -4, y + 1); a.flat(K, 0, 1, y - 1, 4, y - 1, 4, y + 1, 1, y + 1); a.l('bone', 3, 1, -2, y + 2.4, 2, y + 2.4)
        for k in (-1, 1): a.S('bone', k * 5, -26, k * 10, -31, k * 11, -25, k * 5, -22, vol=1)
        a.P('dgold', -2, -28.6, 2, -28.6, 0, -34, vol=1)
    def aura(self, a, p):
        for i in range(4): t = (p.t + i / 4) % 1; a.star((i * 27) % 64, 56 - 46 * t, 'g_kin', 1)
    def strike(self, a, p, j):                                  # из тотема вырывается голова волка и смыкает пасть
        if not p.sw: return
        out, inn = sweep(a, self, p, 'g_kin', 15, 2, 'amber')
        if j == 3: return
        x, y = d(p.th); L = 24 if j == 4 else 27; p.pose == 'attack' and a.use('fx')
        with a.at(p.hand[0] + x * L, p.hand[1] + y * L, p.th - 90, .98, .98 if x > 0 else -.98): wolf(a, 'amber', j == 5)
    def fx(self, a, p):
        for x, y in ((next_x(self), 60),) if a.nofolk else ((76, 62), (98, 54)): rise(a, p, x, y, 'amber')
        ring(a, 31, 60, 10 + p.f * 4, 3 + p.f * .6, 'amber', 3, 2)
        q = min(1, (p.f + 1) / 3) if p.f < 7 else .6                               # духи-звери
        with a.at(-10, 28, 0, q): wolf(a, 'amber', p.f % 4 > 1)
        w = -7 if p.f % 2 else 6                                          # ворон
        with a.at(31 + 12 * math.cos(p.f), -20, 0, q):
            a.S('amber', 11, 0, 7, -3, 0, -2, -9, 2, -13, 6, -4, 5, 5, 4, vol=2); a.S('amber', 3, -1, -1, w, -10, w * 1.6, -5, w * .3, -4, 1, vol=1); a.P('red', 10, -1, 14, 1, 10, 2, vol=0); a.tone(K, 0, 7, -1)


ALL = [Ogonyok, Prizrak, MorozPrizrak, LedPrizrak, DukhZimy, Plakalshchitsa, Banshi, VestnitsaSmerti, Poltergeyst, BuynyyDukh, Neupokoennyy, OderzhimyyDukh, GnevnyyDukh, DukhBuri, DukhKhranitel, Predok, DukhRoda, VelikiyPredok]
PARENT = dict(prizrak='ogonyok', moroznyy_prizrak='prizrak', ledyanoy_prizrak='moroznyy_prizrak', dukh_zimy='ledyanoy_prizrak', plakalshchitsa='prizrak', banshi='plakalshchitsa', vestnitsa_smerti='banshi',
              poltergeyst='ogonyok', buynyy_dukh='poltergeyst', neupokoennyy='buynyy_dukh', oderzhimyy_dukh='neupokoennyy', gnevnyy_dukh='buynyy_dukh', dukh_buri='gnevnyy_dukh', dukh_khranitel='ogonyok', predok='dukh_khranitel', dukh_roda='predok', velikiy_predok='dukh_roda')
TITLE = 'Ветка Духа'
LINES = [('Мороз', 'ogonyok prizrak moroznyy_prizrak ledyanoy_prizrak dukh_zimy'), ('Плач', 'ogonyok prizrak plakalshchitsa banshi vestnitsa_smerti'), ('Вселение', 'ogonyok poltergeyst buynyy_dukh neupokoennyy oderzhimyy_dukh'),
         ('Буря', 'ogonyok poltergeyst buynyy_dukh gnevnyy_dukh dukh_buri'), ('Предки', 'ogonyok dukh_khranitel predok dukh_roda velikiy_predok')]
START = 'dukh_zimy'
