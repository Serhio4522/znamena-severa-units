"""Поля боя долины великанов: огромные деревья, валуны, кости, оружие и посуда великанов, стены из глыб.
Рисует теми же кистями, что и постройки долины на карте (art/vale_kit.py в соседней папке). Берёт fields.py.
Посмотреть отдельно: python -B giants.py out.png [начало имени,…]"""
import math, sys
from pathlib import Path
import numpy as np
from PIL import Image
sys.path.insert(0, str(Path(__file__).resolve().parent)); sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'znamena-severa-units' / 'art'))
import vale_kit as K
from vale_kit import B, frontskull, pal, h_, INK
import mount, relief
PINE = [pal('08110f 0e2019 17342a 274d3a 456c4c 6f925e'), pal('0a1210 14251f 20403a 34605a 568480 86aca0')]
WHITE = [pal('0e1a26 1c3242 34546a 6c8ea4 b4cad6 eef8fa')]
LEAF = [pal('0b140d 17271a 283f26 42592f 667a3e 97a258'), pal('110f0c 251f13 3f3a1e 5e5a2a 867e3c b8a85a')]
BARK = pal('120c0e 241719 3c2824 583c30 785642 9c7858 b08a66')
MOSS = pal('16241a 2a3e26 46602e 6e8a40')


def out(s, cx, by):
    """картинка с тенью и точкой опоры"""
    return np.array(s.image()).astype(float), int(cx), int(by)
def shadow(s, cx, by, rx, ry): s.flat(((s.X - cx - rx * .16) / rx) ** 2 + ((s.Y - by) / ry) ** 2 <= 1, (8, 12, 20), .5)


def trunk(s, cx, by, h, r, seed, lean=0., snow=0, moss=.4):
    """ствол в несколько обхватов: кора бороздами, корни расходятся по земле"""
    X, Y = s.X, s.Y; q = np.random.default_rng(seed); t = np.clip((by - Y) / h, 0, 1)
    for k, L in ((-1, 1.9), (1, 1.8), (-.45, 1.3), (.5, 1.35)):      # корни
        x1 = cx + k * r * L; y1 = by + 3 - abs(abs(k) - .7) * -7
        s.body(lambda b: b.rod([(cx + k * r * .5, by - r * .9), (cx + k * r * 1.05, by - r * .25), (x1, y1)], r * .34, 1.6), BARK, .4)
    c = cx + lean * t * h + 2 * np.sin(t * 5 + seed); R = r * (1 - t * .34) + np.clip(.16 - t, 0, 1) * r * 2.6; u = (X - c) / R; m = (np.abs(u) <= 1) & (Y <= by - 1 + np.sqrt(np.clip(1 - u * u, 0, 1)) * 5) & (Y >= by - h); an = np.arcsin(np.clip(u, -1, 1))
    g = np.sin(an * r * .52 + 1.6 * np.sin(Y * .07 + an * 2) + seed); v = .10 + .60 * np.clip(np.cos(an + .75), 0, 1) - (g > .62) * .20 + (g < -.7) * .07 + (h_(np.floor(an * 6), np.floor(Y / 5), seed) - .5) * .16 - (1 - t) ** 9 * .1; s.stamp(m, v, BARK)
    if moss:
        n = mount.smooth(s.h, s.w, 9, seed) * .5 + mount.smooth(s.h, s.w, 3, seed + 1) * .3; z = m & (u < .35) & (n + (1 - t) * .9 > 1.0 - moss * .4)
        s.c[z] = (pal('8ca2b8 aec2d0 cadae2 f0f8fa') if snow else MOSS)[np.clip(((n + .5) * 4 - u * .8).astype(int), 0, 3)][z]
    return lambda y: cx + lean * np.clip((by - y) / h, 0, 1) * h


def fir(seed, C, h, w, snow=0):
    """исполинская ель: лапы тяжёлые, свисают ярусами, внизу виден голый ствол"""
    s = B(w + 40, h + 22); cx = s.w // 2; by = h + 8; q = np.random.default_rng(seed); r = max(8, w * .115); shadow(s, cx, by + 1, w * .52, 9); X = trunk(s, cx, by, h * .8, r, seed, 0., snow); n = int(h / 15); bot = by - h * .20
    J, I = np.mgrid[:s.h, :s.w].astype(float); N = mount.smooth(s.h, s.w, 3, seed + 4)
    for i in range(n, -1, -1):
        f = i / n; y0 = 8 + (bot - 26) * f; R = (4 + (w / 2 - 4) * f ** .85) * (.90 + q.random() * .16); hh = 12 + 17 * f
        dx = 2 * (q.random() - .5) * 4 * f
        for part, (a, b) in enumerate(((-1, -.38), (.42, 1), (-.66, .06), (.0, .70), (-.34, .36))):       # пять лап яруса, средние поверх
            mid = (a + b) / 2; half = (b - a) / 2 * R * 1.12; xx = cx + dx + mid * R; u = (I - xx) / max(half, 1); edge = np.abs(mid) * .5
            top = y0 + (I - cx - dx) ** 2 / max(R, 1) ** 2 * hh * .62 + (part > 1) * hh * .16; teeth = 3.4 * np.abs(((I + part * 3 + i * 5) / 5.2) % 2 - 1) * (.6 + f * .8)
            low = top + hh * (.92 - .55 * u * u) + teeth + N * 2.6; m = (np.abs(u) <= 1) & (J >= top) & (J <= low); d = (J - top) / np.maximum(low - top, 1)
            v = .60 - (I - cx) / (w * .5) * .20 - d * .46 + N * .10 + (h_(np.floor(I / 2), np.floor((J - top) / 4), seed + i) - .5) * .20 - edge * .04; s.stamp(m, v, C, .55)
            if snow: z = m & (d < .40 + N * .22 - np.clip((I - cx) / w, 0, 1) * .3); s.c[z] = C[np.clip((5.6 - (I - cx) / (w * .5) * 1.0 - d * 2.2).astype(int), 3, 5)][z]
            else: z = m & (d < .16) & (I < cx + w * .12) & (h_(np.floor(I / 2), np.floor(J / 2), seed) > .45); s.c[z] = C[5]
    return out(s, cx, by)


def oak(seed, C, h, w, snow=0):
    """дуб-великан: толстый ствол с дуплом, сучья, крона из тяжёлых куп"""
    s = B(w + 30, h + 20); cx = s.w // 2; by = h + 7; q = np.random.default_rng(seed); r = w * .15; shadow(s, cx, by + 1, w * .46, 9); trunk(s, cx, by, h * .56, r, seed, .02, snow, .7)
    for k, l in ((-1, .30), (1, .33), (-.4, .22)): s.body(lambda b: b.rod([(cx + k * r * .4, by - h * .44), (cx + k * w * .16, by - h * .56), (cx + k * w * l, by - h * .66)], r * .42, 2.4), BARK, .4)
    s.flat(((s.X - cx + r * .2) / (r * .34)) ** 2 + ((s.Y - by + h * .26) / (r * .52)) ** 2 <= 1, (14, 10, 14)); s.flat((np.abs(np.hypot((s.X - cx + r * .2) / (r * .34), (s.Y - by + h * .26) / (r * .52)) - 1.12) < .14) & (s.X < cx), BARK[4])
    L = [(math.cos(a) * w * .34 * (.72 + q.random() * .34), math.sin(a) * h * .20 * (.8 + q.random() * .3), w * (.15 + q.random() * .05)) for a in np.linspace(0, math.tau, 10)[:-1]] + [(0, 0, w * .22), (-w * .16, -h * .08, w * .17), (w * .14, -h * .1, w * .16)]
    N = mount.smooth(s.h, s.w, 5, seed) * .8 + mount.smooth(s.h, s.w, 2.4, seed + 3) * .5
    for x, y, R in sorted(L, key=lambda p: -p[1] if p[1] > 0 else p[1] * .1 - 1e3 * 0):
        x += cx; y += by - h * .70; d = np.hypot(s.X - x, (s.Y - y) * 1.22) / R; m = d + N * .30 < 1; v = .50 - (s.X - x) / R * .20 - (s.Y - y) / R * .34 + N * .20 + (h_(np.floor(s.X / 2), np.floor(s.Y / 2), seed) - .5) * .20; s.stamp(m, v, C, .5)
        if snow: z = m & ((s.Y - y) / R + N * .4 < -.24); s.c[z] = C[5]
    return out(s, cx, by)


def dead(seed, h, w, snow=0):
    """сухой исполин: ствол расколот молнией"""
    s = B(w + 20, h + 20); cx = s.w // 2; by = h + 7; r = w * .15; shadow(s, cx, by + 1, w * .4, 8)
    for p, a in (([(0, .45), (-.22, .62), (-.44, .70), (-.46, .88)], .5), ([(0, .52), (.24, .70), (.40, .74), (.44, .95)], .5), ([(-.24, .63), (-.30, .82), (-.20, .96)], .3), ([(.22, .69), (.18, .86), (.28, .99)], .3)): s.body(lambda b: b.rod([(cx + x * w, by - y * h) for x, y in p], r * a, 1.2), BARK, .4)
    trunk(s, cx, by, h * .66, r, seed, 0., snow, .5); t = by - h * .66; m = (np.abs(s.X - cx) < r) & (s.Y < t + 8 + 7 * np.abs(((s.X + seed) / 5) % 2 - 1)) & (s.Y > t - 1); s.a[m] = 0; s.c[m] = 0
    s.flat((np.abs(s.X - cx - 2 - 2 * np.sin(s.Y * .2)) < 1.6) & (s.Y < by - h * .3) & (s.Y > t + 12), (16, 10, 14)); return out(s, cx, by)


def stump(snow=0):
    """пень, на котором уместился бы дом: годовые кольца, топор не нужен"""
    s = B(92, 66); cx, by = 45, 52; shadow(s, cx, by + 2, 42, 9); trunk(s, cx, by, 26, 24, 5, 0., snow, .8); X, Y = s.X, s.Y; d = np.hypot((X - cx) / 27, (Y - by + 27) / 10); m = d <= 1; s.stamp(m, .70 - ((d * 7) % 1 < .26) * .16 - (X - cx) / 27 * .12, 'snow' if snow else 'wood'); s.flat((np.abs(Y - by + 27 - (X - cx) * .16) < .8) & (d < .7), (40, 24, 20)); return out(s, cx, by)
def log(i, snow=0):
    """поваленный ствол: укрытие"""
    s = B(92, 46); by = 34; shadow(s, 46, by + 3, 42, 6); X, Y = s.X, s.Y; r = 12.5; v = (Y - by + r) / r; m = (np.abs(v) <= 1) & (X > 12) & (X < 82); g = np.sin(Y * 1.1 + 1.4 * np.sin(X * .09 + i)); s.stamp(m, .56 - v * .34 - (g > .6) * .16 + (h_(np.floor(X / 6), np.floor(Y / 2), i) - .5) * .14, BARK)
    n = mount.smooth(s.h, s.w, 7, i + 3); z = m & (v < -.15 + n * .5); s.c[z] = (pal('8ca2b8 aec2d0 cadae2 f0f8fa') if snow else MOSS)[np.clip((2.4 - v * 1.6 + n).astype(int), 0, 3)][z]
    x0 = 80 if i % 2 else 13; d = np.hypot((X - x0) / 7, (Y - by + r) / (r + .4)); s.stamp(d <= 1, .72 - ((d * 4) % 1 < .3) * .2, 'wood'); k = 30 if i % 2 else 60; s.body(lambda b: b.rod([(k, by - r * 1.6), (k + 5, by - r * 2.6)], 3.4, 1.6), BARK, .4); return out(s, 46, by)


def boulder(seed, w, h, snow=0, C=None, moss=.5):
    s = B(w + 40, h + 50); g = h + 34; shadow(s, s.w / 2, g - 2, w * .56, 8); s.rock(s.w // 2, g, w, h, seed, .30 if snow else None, 0 if snow else moss, ((-.26, .0, .72), (-.04, -.05, 1.), (.22, .0, .80)), C); return out(s, s.w // 2, g - 4)
def menhir(seed, h, snow=0, glow=None):
    """стоячий камень курганов: высечены знаки"""
    s = B(54, h + 24); cx, by = 26, h + 12; shadow(s, cx, by, 24, 6); X, Y = s.X, s.Y; t = np.clip((by - Y) / h, 0, 1); N = mount.smooth(s.h, s.w, 8, seed); e = 17 * (1 - t ** 3 * .5) + N * 2.4; c = cx + math.sin(seed) * t * 6; m = (np.abs(X - c) <= e) & (Y <= by + 2) & (Y >= by - h + (X - c) * .3)
    s.stamp(m, .54 - (X - c) / 17 * .26 + N * .10 + (h_(np.floor(X / 3), np.floor(Y / 3), seed) - .5) * .10 - (t < .1) * .14, 'stone'); z = m & ((t < .16 + N * .16) | (X < c - e + 4 + N * 3)); s.c[z] = ('snow' in '' or (K.P['snow'] if snow else MOSS))[np.clip((2.4 + N * 2).astype(int), 0, 3)][z]
    col = glow or (30, 30, 42)
    for i, y in enumerate(range(int(by - h * .78), int(by - h * .26), 13)):
        k = (i + seed) % 3; q = (np.abs(X - c) < 1) & (np.abs(Y - y) < 4.6)
        if k == 0: q |= (np.abs(np.abs(X - c) - (Y - y + 4)) < 1) & (Y > y - 4) & (Y < y + 2)
        elif k == 1: q |= np.abs(np.hypot(X - c, Y - y) - 4) < .9
        else: q |= (np.abs(X - c - (Y - y)) < 1) & (np.abs(Y - y) < 4)
        s.flat(q & m, col)
    return out(s, cx, by)


def giantskull(k=1.9, snow=0):
    """череп великана по самые глазницы в земле"""
    s = B(int(52 * k), int(44 * k)); cx, y = s.w / 2, 21 * k; by = y + 13 * k; shadow(s, cx, by, 19 * k, 4 * k); s.body(lambda b: frontskull(b, cx, y, k * 1.12, 1), soot=.22); N = mount.smooth(s.h, s.w, 6, 3); m = (s.a > 200) & (s.Y > by - 2 + N * 3); s.a[m] = 0
    z = (np.hypot((s.X - cx) / (17 * k), (s.Y - by) / 5) + N * .3 < 1) & (s.Y > by - 2); s.stamp(z, .4 + N * .3 - (s.Y - by) * .02, 'snow' if snow else 'moss', .7); return out(s, cx, by)
def tusks(i, snow=0):
    """частокол из бивней: ограда великанов"""
    s = B(78, 72); by = 60; shadow(s, 40, by, 35, 5)
    for x, h, b in ((12, 44, -6), (30, 52, 5), (49, 47, -5), (66, 41, 6)): h += (i * 7 + x) % 9 - 4; b = -b if i % 2 else b; s.body(lambda q: q.rod([(x, by), (x + b, by - h * .5), (x + b * .3, by - h * .8), (x - b * .6, by - h)], 5, .8), soot=.16)
    s.beam(4, by - 13, 74, by - 15, 5, .60); s.beam(5, by - 27, 73, by - 25, 4, .54)
    for x in (12, 30, 49, 66): s.flat((np.abs(s.X - x) < 3) & (np.abs(s.Y - by + 14) < 4), K.P['fur'][5]); s.flat((np.abs(s.X - x) < 3) & (np.abs(s.Y - by + 12) < .8), K.P['fur'][2])
    return out(s, 39, by - 3)
def ribs():
    """рёбра старого дракона торчат из земли"""
    s = B(92, 70); by = 58; shadow(s, 46, by, 40, 6)
    for i, x in enumerate((12, 28, 45, 62, 78)): h = (36, 48, 54, 47, 32)[i]; s.body(lambda b: b.rod([(x - 4, by - 1), (x - 10, by - h * .5), (x - 4, by - h * .86), (x + 8, by - h)], 4.4, 1), soot=.25)
    s.body(lambda b: b.rod([(3, by), (46, by - 3), (88, by + 1)], 4.6, 3.4), soot=.35); return out(s, 46, by - 4)
def kettle():
    """котёл с варевом прямо на углях"""
    s = B(88, 84); g = 68; cx, cy = 43, g - 24; X, Y = s.X, s.Y; shadow(s, cx, g + 3, 36, 8); [s.fire(cx + x, g + 6, 17, h) for x, h in ((-17, 22), (0, 26), (17, 21))]
    for x in (-25, 25): s.tower(cx + x, g + 6, 6, 13, 'stone', x + 40, None, brick=(7, 8))
    s.beam(cx - 18, g + 7, cx + 16, g + 3, 5, .5); s.beam(cx - 14, g + 3, cx + 19, g + 7, 5, .6); u = (X - cx) / 33; w = (Y - cy) / 23; an = np.arcsin(np.clip(u, -1, 1)); m = (u ** 2 + (w * np.where(w < 0, 1.15, 1)) ** 2 <= 1) & (Y > cy - 19); s.stamp(m, .20 + .56 * np.clip(np.cos(an + .75), 0, 1) - np.clip(w, 0, 1) * .16, 'iron')
    s.stamp((u / .92) ** 2 + ((Y - cy + 19) / 9) ** 2 <= 1, .84 - u * .26, 'iron'); s.flat((u / .82) ** 2 + ((Y - cy + 19) / 6.6) ** 2 <= 1, (30, 40, 24)); s.stamp((u / .80) ** 2 + ((Y - cy + 20) / 5.6) ** 2 <= 1, .56 + mount.smooth(*X.shape, 6, 3) * .2, pal('2c3a1c 44562a 64783a 8a9c4c b0be68'), .8)
    for x, r in ((-12, 3), (6, 3.6), (17, 2.2)): s.flat(np.hypot(X - cx - x, (Y - cy + 21) * 1.3) < r, (206, 222, 116))
    s.beam(cx + 8, cy - 21, cx + 28, cy - 48, 4, .74); return out(s, cx, g + 2)
def anvil():
    """наковальня на колоде, рядом молот"""
    s = B(92, 72); g = 58; shadow(s, 46, g + 2, 38, 8); s.tower(42, g, 19, 18, 'wood', 3, None, brick=(99, 5)); X, Y = s.X, s.Y; s.stamp(((X - 42) / 19) ** 2 + ((Y - g + 18) / 7) ** 2 <= 1, .72 - (X - 42) / 60, 'wood')
    s.stamp((np.abs(X - 42) < 12 - np.clip(6 - np.abs(Y - g + 26), 0, 6) * .7) & (np.abs(Y - g + 25) < 8), .46 - (X - 42) / 40, 'iron'); s.stamp((X > 14) & (X < 62) & (Y > g - 44 + np.clip(24 - X, 0, 20) * .5) & (Y < g - 31 - np.clip(24 - X, 0, 20) * .55), .60 - (X - 40) / 90 - (Y - g + 38) * .02, 'iron'); s.flat((X > 22) & (X < 61) & (np.abs(Y - g + 43) < 1.3), K.P['iron'][6]); s.flat((X > 30) & (X < 50) & (np.abs(Y - g + 43) < 1.6), (255, 150, 60))
    s.beam(66, g + 2, 78, g - 34, 5, .7); s.stamp((np.abs(X - 77) < 11) & (np.abs(Y - g + 38) < 8), .56 - (X - 77) / 30, 'iron'); return out(s, 44, g)
def axe(snow=0):
    """топор великана воткнут в землю и давно оброс"""
    s = B(132, 150); g = 132; X, Y = s.X, s.Y; shadow(s, 64, g, 46, 8); s.face((57, g - 4), (34, -118), (8, 2), 'wood', .60, 'plank', 3, sz=(4, 9))
    for q in range(5): x, y = 63 + q * 1.6, g - 14 - q * 5.6; s.flat((np.abs(Y - y - (X - x) * .1) < 1.6) & (np.abs(X - x) < 6), K.P['fur'][5])
    cx, cy = 75, g - 48; a = np.arctan2(Y - cy, X - cx); d = np.hypot(X - cx, (Y - cy) * 1.0); m = (X < cx + 4) & (d < 56) & (d > 0) & (np.abs(Y - cy) < 12 + np.clip(cx - X, 0, 60) * .78); e = m & (d > 46); s.stamp(m, .46 + (Y < cy) * .1 - d / 56 * .1 + (h_(np.floor(X / 4), np.floor(Y / 4), 5) - .5) * .12, 'iron'); s.stamp(e, .80 + (h_(np.floor(a * 14), 2) - .5) * .3, 'iron', .8)
    s.stamp((np.abs(X - cx - 1) < 9) & (np.abs(Y - cy) < 14), .55 - (X - cx) / 30, 'rust'); N = mount.smooth(s.h, s.w, 7, 5); z = (s.a > 200) & m & (N + (Y - cy) / 60 > .62); s.c[z] = (K.P['snow'][3:] if snow else MOSS)[np.clip((1.4 + N * 2).astype(int), 0, 3)][z]
    z = (np.hypot((X - 60) / 42, (Y - g) / 7) + N * .3 < 1) & (Y > g - 6); s.stamp(z, .42 + N * .3, 'snow' if snow else 'moss', .7); return out(s, 62, g)
def totem(snow=0):
    """столб с черепами: здесь начинается чужая земля"""
    s = B(72, 156); cx, g = 36, 140; shadow(s, cx, g, 24, 6); s.face((cx - 7, g), (14, 0), (0, -112), 'wood', .58, 'plank', 4, sz=(5, 14)); s.beam(cx - 28, g - 82, cx + 28, g - 86, 6, .66)
    for k in (-1, 1): s.banner(cx + k * 22 - 7, g - 82, 14, 40, 'red', k)
    s.body(lambda b: frontskull(b, cx, g - 116, 1.25, 1), soot=.16); s.body(lambda b: frontskull(b, cx, g - 58, .8), soot=.2)
    for y in (g - 36, g - 28): s.flat((np.abs(s.X - cx) < 8.5) & (np.abs(s.Y - y) < 1.5), K.P['fur'][5])
    return out(s, cx, g)
def tent():
    """шатёр из шкур на бивнях"""
    s = B(122, 112); g = 96; X, Y = s.X, s.Y; shadow(s, 62, g + 1, 54, 9); s.body(lambda b: [b.rod([(60 + k * 6, g - 74), (60 + k * 15, g - 90), (60 + k * 13, g - 106)], 4, .8) for k in (-1, 1)], soot=.12)
    t = np.clip((Y - g + 80) / 80, 0, 1); u = (X - 60) / (6 + 44 * t ** 1.1); m = (np.abs(u) <= 1) & (Y > g - 80) & (Y <= g - 2 + 5 * np.sqrt(np.clip(1 - u * u, 0, 1))); s.stamp(m, .58 - u * .24 - ((u * 3.2 + 40) % 1 < .08) * .2 + (h_(np.floor(X / 2), np.floor((Y + 3 * np.sin(X)) / 5), 3) - .5) * .2 - (t > .9) * .12, 'fur')
    z = (np.abs(X - 56) < 13 * t) & (t > .42); s.flat(z, (18, 12, 18)); s.flat(z & (np.abs(X - 56) < 7 * t) & (t > .7), (92, 40, 24)); s.stamp((np.abs(np.abs(X - 56) - 13 * t) < 2.4) & (t > .4) & (t < 1), np.full(X.shape, .7), 'fur'); s.body(lambda b: frontskull(b, 58, g - 58, .62), soot=.12); return out(s, 60, g)
def throne_():
    """стол и лавка великанов: обычному бойцу по грудь"""
    s = B(96, 66); g = 54; shadow(s, 48, g + 1, 40, 7)
    for x in (12, 76): s.face((x, g), (9, 0), (0, -26), 'wood', .5, 'plank', 2)
    s.face((5, g - 24), (84, 0), (0, -7), 'wood', .56, 'plank', 4, sz=(30, 7)); s.face((5, g - 31), (84, 0), (5, -13), 'wood', .74, 'plank', 6, sz=(14, 99)); s.barrel(28, g - 33, 6, 15, 'gold', (240, 226, 190)); s.body(lambda b: b.rod([(52, g - 38), (72, g - 41)], 3.4, 3.4), soot=.12); return out(s, 48, g)


# ------------------------------------------------ стены из глыб

def walls(P, F):
    BAS = K.P['basalt']; ICE = K.P['ice']; SN = F.SNOWS
    for n, C, cap in (('g', BAS, None), ('i', ICE, SN)):
        def tex(w, h, sd): return F.wall_tex(w, h, C, sd, 17, (26, 44), .30 if n == 'g' else .0)
        def teeth(w, sd, H=22, a=26, b=12):
            t = tex(w, H, sd); q = F.blank(w, H)
            for x in range(w):
                z = x % (a + b) < a; y0 = 0 if z else H - 7; q[y0:, x, :3] = t[y0:, x]; q[y0:, x, 3] = 255; q[y0:y0 + 2, x, :3] = C[-1]; e = x % (a + b)
                if z and e in (0, 1, a - 2, a - 1): q[y0 + 2:H - 7, x, :3] = C[0 if e > 2 else -2]
                if cap is not None: q[y0:y0 + 5 + (x * 7 % 5 == 0) * 2, x, :3] = cap[-1 - (x * 7 % 3 == 0)]
            return q
        for i in range(2):
            h = 84; a = F.blank(76, h + 22); F.solid(a, 0, 22, tex(76, h, 20 + i)); a[:22] = teeth(76, 30 + i); a[22:24, :, :3] = C[0]; a[24:28, :, :3] = C[-2]; a[28:30, :, :3] = C[1]; a[22:, :, :3] = np.clip(a[22:, :, :3] * np.linspace(1.08, .60, h)[:, None, None], 0, 255); a[-3:, :, :3] = C[0]; P[f'{n}wall{i}'] = a, 0, h + 22
        for name, r, h, roof in (('turret', 30, 118, 46), ('post', 17, 92, 0)):
            s = B(r * 2 + 34, h + roof + 40); cx = s.w // 2; by = s.h - 16; shadow(s, cx, by + 4, r * 1.3, 9); s.tower(cx, by, r, h, 'ice' if n == 'i' else 'basalt', 7, 'cone' if roof else 'flat', 'slate' if n == 'i' else 'red', roof + 18, win=((-.3, 34, 8, 18), (-.3, 70, 8, 18)) if roof else (), snow=1 if n == 'i' else 0, brick=(15, 24)); P[n + name] = out(s, cx, by + 4)
        s = B(176, 176); g = 158; s.face((22, g), (132, 0), (0, -112), 'ice' if n == 'i' else 'basalt', .56, 'brick', 5, sz=(34, 17)); s.door(88, g, 62, 84, bars=False, frame='stone', C='wood'); [s.tower(88 + k * 58, g + 2, 20, 122, 'ice' if n == 'i' else 'basalt', 9 + k, 'flat', snow=n == 'i', brick=(15, 22)) for k in (-1, 1)]
        s.body(lambda b: frontskull(b, 88, g - 104, 1.5, 1), soot=.14); [s.brazier(88 + k * 44, g + 4, 22, 1.2) for k in (-1, 1)]; P[n + 'gate'] = out(s, 88, g + 2)
        a, cx, by = relief.side(C, 5, cap, 40, 37, 20); P[n + 'side'] = a[:57], cx, 57


def add(P, fl=None):
    import fields as F
    for i, (h, w) in enumerate(((176, 92), (206, 104), (158, 84), (226, 112))): P[f'vfir{i}'] = fir(11 + i, PINE[i % 2], h, w); P[f'vsfir{i}'] = fir(31 + i, WHITE[0], h - 6, w, 1)
    for i, (h, w) in enumerate(((168, 132), (192, 146), (152, 122))): P[f'voak{i}'] = oak(51 + i, LEAF[i % 2], h, w)
    for i in range(2): P[f'vdeadtree{i}'] = dead(71 + i, 150 + i * 26, 100); P[f'vsdeadtree{i}'] = dead(75 + i, 150 + i * 22, 96, 1)
    P['vfirs'] = fir(91, PINE[1], 132, 66); P['vsfirs'] = fir(92, WHITE[0], 132, 66, 1)      # эти помещаются в клетку поля
    for i, (w, h) in enumerate(((58, 48), (66, 60), (120, 92), (140, 118))): P[f'vboulder{i}'] = boulder(81 + i * 3, w, h); P[f'vsboulder{i}'] = boulder(82 + i * 3, w, h, 1)
    for i in range(3): P[f'vmenhir{i}'] = menhir(3 + i, 68 + i * 9, 0, (120, 220, 190) if i == 1 else None)
    P['vstump'] = stump(); P['vsstump'] = stump(1); P['vskull'] = giantskull(1.5); P['vsskull'] = giantskull(1.5, 1); P['vhead'] = giantskull(2.7); P['vshead'] = giantskull(2.7, 1)
    for i in range(3): P[f'vlog{i}'] = log(i); P[f'vslog{i}'] = log(i + 4, 1); P[f'vtusks{i}'] = tusks(i)
    P['vsnag'] = dead(77, 108, 70); P['vssnag'] = dead(78, 108, 70, 1); q, cx, cy = K.throne(); P['vthrone'] = out(q, cx, cy); P['vribs'] = ribs(); P['vkettle'] = kettle(); P['vanvil'] = anvil(); P['vaxe'] = axe(); P['vsaxe'] = axe(1); P['vtotem'] = totem(); P['vtent'] = tent(); P['vtable'] = throne_(); walls(P, F)


def floors(F):
    """полы: тёмная пустошь с мхом и плиты в рост человека"""
    a = F.grass(pal('141c1c 1e2a26 2b3a30 3c4c36 4c5a3c 5c6a44 74794e'), 211, 4200, 60, 'c8d8e8 e8dca0'); r = np.random.default_rng(3); b = F.dirt(pal('1e1a1e 2c2528 3e3432 52453c 685847 82705a'), 213, 900, 90); g = F.noise(46, 215) + (F.noise(3, 216) - .5) * .5; a[g < .44] = b[g < .44]
    s = F.stones(K.P['basalt'] * .96, 221, (58, 78), (78, 132), pal('141f1a 22301f 384a28 5a6c36 84904a'), .34); e = F.stones(pal('16141c 26222c 38323a 4c444a 625a5c 7a7270'), 227, (50, 66), (70, 116)); return dict(vale=a, vstone=s, vash=e)


if __name__ == '__main__':
    import fields as F
    P = {}; add(P); want = sys.argv[2].split(',') if len(sys.argv) > 2 else ['']; W = 1100; S = Image.new('RGB', (W, 1700), (44, 54, 46)); x = y = h = 0
    for k, (a, cx, cy) in P.items():
        if not any(k.startswith(q) for q in want): continue
        im = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)); im = im.crop(im.getbbox())
        if x + im.width > W: x = 0; y += h + 4; h = 0
        S.paste(im, (x, y), im); x += im.width + 6; h = max(h, im.height)
    S.crop((0, 0, W, y + h)).save(sys.argv[1])
    if len(sys.argv) > 3: q = floors(F); T = Image.new('RGB', (1536, 512)); [T.paste(Image.fromarray(np.clip(a, 0, 255).astype(np.uint8)), (i * 512, 0)) for i, a in enumerate(q.values())]; T.save(sys.argv[3])
