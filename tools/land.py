"""Картинки карты: камни, кусты, камыш и сборка атласа; деревья в woods.py, горы в mount.py. python -B land.py -> ../art/land.png, ../data/land.json. Вид взят со старой карты 6.2.0"""
import json, math
from pathlib import Path
import numpy as np
import mount, woods, camp
from PIL import Image
OUT = Path(__file__).resolve().parent.parent
def hx(s): return [tuple(int(s[i:i + 2], 16) for i in range(k, k + 6, 2)) for k in range(0, len(s), 6)]
PINE = [hx('0e2f3a10474a1b6b5e2f9474'), hx('10323a14504a237a5846a06c'), hx('0d2c4012466a1a6a7a3298a0')]
SNOW = [hx('27465a3f6a7a7fa9b4eaf7fa')]
LEAF = [hx('17452a236a2e3d983458c03e9ae05a'), hx('2c4a1c4f7a22789e2aa8c23cd8e870'), hx('134a3a1c6e4a2f9a5a54c472a4eca0')]
FALL = [hx('6a2c1a9e4a1cd07420f09a30ffcc64'), hx('6a3a14a4681ed09a2af2c044ffe88c')]
WHITE = [hx('2a5a5e3f8080 7fb8b0 bfe4dc f4ffff'.replace(' ', ''))]


def blank(w, h): return np.zeros((h, w, 4), np.uint8)
def ell(a, cx, cy, rx, ry, c, al=255):
    H, W = a.shape[:2]; y, x = np.ogrid[:H, :W]; m = ((x + .5 - cx) / rx) ** 2 + ((y + .5 - cy) / ry) ** 2 <= 1
    if al == 255: a[m] = (*c, 255)
    else: b = m & (a[..., 3] == 0); a[b] = (*c, al)


def leaf(r, C, k, snow=False):
    """лиственное (для кустов поля боя, на карте теперь woods.py): шапка из шаров, у каждого тень и блик"""
    w = int(28 * k); h = int(24 * k); a = blank(w + 14, h + 14); cx = (w + 10) // 2; by = h + 9; ell(a, cx + 3, by, w * .42, 4, (10, 34, 26), 90)
    a[by - 7:by, cx - 1:cx + 2] = (*hx('5a3426')[0], 255); a[by - 7:by, cx - 1] = (*hx('8e5a38')[0], 255); B = []
    for i in range(int(9 * k) + 4): q = r.random() * 6.28; m = r.random() ** .5; B.append((cx + math.cos(q) * m * w * .36, 4 + h * .42 + math.sin(q) * m * h * .3, (3.4 + r.random() * 2.6) * k ** .5))
    B.sort(key=lambda b: b[1] - b[0] * .1)
    for x, y, q in B: ell(a, x, y + 1.4, q + 1.2, q + 1, C[0])
    for x, y, q in B: ell(a, x, y, q, q * .92, C[1]); ell(a, x - .5, y - .6, q * .84, q * .76, C[2]); ell(a, x - q * .28, y - q * .34, q * .5, q * .42, C[3])
    for x, y, q in B:
        for _ in range(3): u, v = int(x - q * .3 + (r.random() - .5) * q), int(y - q * .4 + (r.random() - .5) * q * .7); a[max(0, v), max(0, u):u + 2] = (*C[4], 255)
        if snow: [a.__setitem__((max(0, int(y - q * .7 + r.random() * 2)), int(x + (r.random() - .5) * q * 1.6)), (*C[4], 255)) for _ in range(9)]
    return a, cx, by


def bush(r, C): a = blank(16, 13); ell(a, 9, 10, 6, 2, (10, 34, 26), 90); [(ell(a, x, y + 1, q + 1, q, C[0]), ell(a, x, y, q, q * .9, C[2]), ell(a, x - 1, y - 1, q * .5, q * .45, C[3])) for x, y, q in ((5, 7, 3), (10, 7, 3.4), (7.5, 5, 3.4))]; return a, 8, 10
def rock(r, k, C=hx('24242c42424a66666a8e8c88')):
    w = int(12 * k); a = blank(w + 6, int(w * .7) + 5); cx = (w + 4) / 2; cy = w * .36 + 2; ell(a, cx + 1.5, cy + 2, w * .52, w * .24, (14, 30, 30), 100); ell(a, cx, cy, w * .5, w * .32, C[0]); ell(a, cx - .4, cy - .8, w * .45, w * .27, C[1]); ell(a, cx - w * .08, cy - w * .1, w * .33, w * .16, C[2]); ell(a, cx - w * .14, cy - w * .15, w * .16, w * .06, C[3]); return a, int(cx), int(cy + 2)


def reed(r):
    a = blank(14, 17); C = hx('26281a 454626 68663a 8f8752'.replace(' ', ''))
    for i in range(7):
        x = 2 + r.random() * 9; s = (r.random() - .5) * .35; h = 7 + r.random() * 7; c = C[1 + int(r.random() * 3)]
        for j in range(int(h)): a[15 - j, int(max(0, min(13, x + s * j)))] = (*(C[0] if j < 2 else c), 255)
        if i % 3 == 0: X = int(max(0, min(13, x + s * h))); a[max(0, 15 - int(h) - 2):15 - int(h) + 2, X] = (*hx('6a3c24')[0], 255)
    return a, 7, 15


def shoal(n):
    """камень в воде: мокрый низ, вокруг пена и рябь"""
    r = np.random.default_rng(n + 40); w = (15, 11, 19)[n]; h = (9, 7, 11)[n]; a = blank(w + 12, h + 8); C = hx('15161c2b2d3448494e6c6b6a959089'); cx, cy = (w + 12) / 2, h * .62 + 2; ny = smooth2(h + 8, w + 12, r)
    for y in range(h + 8):
        for x in range(w + 12):
            u, v = (x + .5 - cx) / (w / 2), (y + .5 - cy) / (h * .56); d = math.hypot(u, v) + ny[y, x] * .22
            if d < 1: t = 2.5 - u * 1.3 - v * 1.7 + ny[y, x] * 1.4; a[y, x] = (*C[0 if v > .62 else int(max(0, min(4, t)))], 255)
            elif v > .1 and d < 1.5 and (d < 1.22 or d > 1.36) and r.random() < .72: a[y, x] = (142, 158, 150, 255) if d < 1.22 else (74, 98, 100, 255)
    return a, int(cx), int(cy + 2)
def smooth2(h, w, r): g = r.random((h // 3 + 2, w // 3 + 2)); return np.kron(g, np.ones((3, 3)))[:h, :w] - .5
def lily(r): a = blank(8, 5); ell(a, 4, 2.5, 3.6, 2, hx('1f4a34')[0]); ell(a, 3.4, 2, 2.4, 1.2, hx('3c6b40')[0]); a[1, 5] = (*hx('b8a0a4')[0], 255); return a, 4, 2
def flower(r, c): a = blank(5, 4); [a.__setitem__((int(r.random() * 4), int(r.random() * 5)), (*c, 255)) for _ in range(4)]; return a, 2, 2
def tuft(r, C): a = blank(7, 5); [a.__setitem__((slice(4 - int(1 + r.random() * 3), 5), x), (*C[int(r.random() * 2)], 255)) for x in (1, 3, 5)]; return a, 3, 4


def gate(src):
    """застава: из buildings.png берутся только башни и тень, стена с аркой и решёткой между ними рисуется здесь той же кладкой"""
    a = src.copy(); T = a[55:130, 94:121].copy(); T[:, :13] = a[55:130, 40:53]; T[..., 3][T[..., 3] < 200] = 0; T[..., 3][T[..., 3] > 0] = 255
    C = hx('f1e6c6d9d0bac7bfab b0a994 989281 7d786b 625d52 4a433d'.replace(' ', '')); H = np.zeros((75, 110, 4), np.uint8)
    def put(x, y, c, al=255): H[y, x] = (*c, al)
    sh = lambda x: 1 if x < 39 else 0  # тень левой башни
    X0, X1, TOP, FOOT, MID, SPR = 33, 66, 24, 57, 50, 40
    for x in range(X0, X1 + 1):  # дальний зубчатый край и ход по стене
        if (x - 36) % 7 < 4 or x < 37: put(x, 15, C[0]); put(x, 16, C[2 + sh(x)]); put(x, 17, C[3 + sh(x)])
        put(x, 18, C[3 + sh(x)]); [put(x, y, hx('63594f')[0]) for y in (19, 20)]; put(x, 21, C[7])
    for y in range(TOP - 2, FOOT + 1):  # кладка: ряды по 4 точки, камни разной длины и света
        row = (y - TOP) // 4; x = X0 - (row % 2) * 3; q = np.random.default_rng(row * 7 + 11)
        while x <= X1:
            n = int(q.integers(5, 8)); v = int(q.integers(0, 5)); v = 1 if v == 0 else 3 if v == 4 else 2
            for i in range(n):
                if X0 <= x + i <= X1:
                    k = v + 1 + sh(x + i)
                    if (y - TOP) % 4 == 3 or i == n - 1: k += 1
                    elif (y - TOP) % 4 == 0 and i < n - 2 and v < 2: k -= 1
                    put(x + i, y, C[min(6, max(0, k + (y > 51)))])
            x += n
    for x in range(X0, X1 + 1):  # поясок под зубцами и сами зубцы
        put(x, TOP, C[1 + sh(x)]); put(x, TOP + 1, C[5]); on = (x - 33) % 7 < 4
        if on: put(x, 19, C[0]); put(x, 20, C[1 + sh(x)]); [put(x, y, C[2 + sh(x) + ((x - 33) % 7 == 3)]) for y in (21, 22, 23)]
        else: put(x, 22, C[7]); put(x, 23, C[3])
    for y in range(26, FOOT + 3):  # арка из клинчатых камней, проём, решётка
        for x in range(36, 65):
            dx = x + .5 - MID; dy = (y + .5 - SPR) * 1.02; d = math.hypot(dx, dy) if dy < 0 else abs(dx)
            if d < 9.2:
                k = hx('17131c')[0]; put(x, y, k)
                if d < 8.2 and y < FOOT:  # дубовая решётка с железом
                    gx = (x - 41) % 4; gy = (y - 33) % 6
                    if gx == 0 or gx == 1 and gy == 0: put(x, y, hx('9a6a3e')[0] if y > 36 else hx('6d482b')[0])
                    elif gx == 1: put(x, y, hx('5a3a26')[0])
                    if gy == 0: put(x, y, hx('8a8b92')[0] if gx < 2 else hx('6f4a2d')[0])
                    if gy == 1 and gx > 1: put(x, y, hx('3b2720')[0])
                if y >= FOOT: put(x, y, hx('4a3a2c')[0] if (x + y) % 3 else hx('5d4937')[0])
            elif d < 12.6 and y <= FOOT:
                u = math.atan2(-dy, dx) / math.pi * 9 if dy < 0 else (y - SPR) / 4; e = abs(u - round(u)) * (d * .35 if dy < 0 else 4) if dy < 0 else (y - SPR) % 4 == 3
                k = 0 if d > 11.6 and dx < 3 and dy < 0 else 1; k += dx > 5; k += 2 if (e < .45 if dy < 0 else e) else 0; put(x, y, C[min(6, k + sh(x) + (d < 10.1))])
            elif d < 13.7 and (dy < 0 or dx > 0) and y <= FOOT: put(x, y, C[5])
    for y in range(27, 32): [put(x, y, C[0 if x == 48 or y == 27 else 3 if x == 51 or y == 31 else 1]) for x in range(48, 52)]  # замковый камень
    a[55:130, 65:95][a[55:130, 65:95][..., 3] > 200] = 0  # прочь старая серая доска и решётка
    S = a[55:130].copy(); S[..., 3][S[..., 3] > 200] = 0; S[..., :3] = (14, 24, 20)
    S[:38, :, 3] = 0; Y, X = np.mgrid[:75, :160]; k = np.clip(1.25 - np.hypot((X - 82) / 39, (Y - 55) / 9), 0, 1) * 4; S[..., 3] = np.maximum(S[..., 3], (np.minimum(k, 1) * 150).astype(np.uint8))  # под самой постройкой тень сплошная
    out = np.zeros_like(a); out[55:130] = S; F = out[55:130]
    m = H[..., 3] > 0; F[:, 30:140][m] = H[m]
    for x0 in (40, 94): m = T[..., 3] > 0; F[:, x0:x0 + 27][m] = T[m]
    return out
def rows(t, pal):
    """картинка из букв: буква — цвет из pal, точка — пусто"""
    t = [q for q in t.split('\n') if q]; a = blank(max(map(len, t)) + 2, len(t) + 2)
    for y, q in enumerate(t):
        for x, c in enumerate(q):
            if c != '.': a[y + 1, x + 1] = (*pal[c], 255)
    return a, a.shape[1] // 2, a.shape[0] - 2
WOOD = dict(k=hx('2a1c1e')[0], d=hx('5a3426')[0], w=hx('8a5a34')[0], l=hx('c08a50')[0], e=hx('e8c488')[0], g=hx('5a8a34')[0], r=hx('c8402c')[0], o=hx('f4ece0')[0], s=hx('d8e8ec')[0])
SIGN = '''
.........kk.........
...kkkkkkllkkkkkk...
..klllllllllllllek..
.kwwkkwkkwwkwkkwwwk.
..kddddddwwddddddk..
...kkkkkkllkkkkkk...
......kkkwwkkkkkkk..
.....kllllwwllllelk.
......kwkkwwkwkkwwwk
.....kddddwwdddddk..
......kkkkwwkkkkk...
.........kwlk.......
.........kwlk.......
.........kwlk.......
.........kwlk.......
.........kwlk.......
.......g.kdwk.g.....
.......ggkkkkgg.....'''
STUMP = '''
...kkkkkk...
..kleeelek..
.kleellleek.
.kweleelewk.
.kdwwwwwwdk.
.kdwdwwdwdk.
kkdwdwwdwdkk
kdkkddddkkdk'''
LOG = '''
...kkkkkkkkkkkkkkk...
..kwlllllllllgglleek.
.kwwwwwwwwwwggwwleelk
.kdwwdwwwdwwwwwwlellk
.kddddddddddddddwleek
..kkkkkkkkkkkkkkkkkk.'''
MUSH = '''
...kkk....
..krork...
.krrrork..
.kkokkkkk.
..kokkrok.
..kekkkek.'''


def main():
    r = np.random.default_rng(12); P = {}
    P.update(woods.everything())
    for i in range(3): P[f'bush{i}'] = bush(r, woods.OAK[i]); P[f'fbush{i}'] = bush(r, woods.RUST[i % 3])
    for i in range(5): P[f'rock{i}'] = rock(r, .6 + i * .22)
    for i in range(4): P[f'reed{i}'] = reed(r)
    for i in range(3): P[f'shoal{i}'] = shoal(i)
    for i in range(2): P[f'lily{i}'] = lily(r)
    for i, c in enumerate(hx('d2c8aea86460b893488c8cb4')): P[f'flower{i}'] = flower(r, c)
    for i in range(3): P[f'tuft{i}'] = tuft(r, hx('32481f5e7034')); P[f'stuft{i}'] = tuft(r, hx('8ab0b0d8ecec'))
    P['sign'] = rows(SIGN, WOOD); OLD = dict(WOOD, k=hx('16100f')[0], d=hx('33231d')[0], w=hx('54402f')[0], l=hx('76603f')[0], e=hx('9c8658')[0], g=hx('3d5a2a')[0]); P['stump'] = rows(STUMP, OLD); P['log'] = rows(LOG, OLD); P['mush'] = rows(MUSH, WOOD)
    # постройки: старый атлас 6.2.0 и новые в том же стиле (tools/buildings.png)
    old = Image.open(OUT.parent / 'Старая игра 6.2.0' / 'atlas.webp').convert('RGBA'); new = Image.open(Path(__file__).with_name('buildings.png')).convert('RGBA')
    for n, x, y in (('keep0', 0, 0), ('keep1', 6, 0), ('keep2', 6, 1), ('keep3', 2, 2), ('keep4', 0, 3), ('mill', 1, 0), ('shrine', 2, 0), ('mine0', 4, 0), ('mine1', 5, 2), ('town0', 0, 1), ('town1', 3, 1), ('town2', 7, 1), ('town3', 1, 3), ('field0', 7, 0), ('field1', 4, 1), ('ruin', 1, 1), ('tower', 5, 0), ('bridge0', 3, 0), ('bridge1', 3, 2), ('bridge2', 4, 2)):
        P[n] = np.array(old.crop((x * 160 + 0, y * 192, x * 160 + 160, y * 192 + 192))), 74, 118
    for i, n in enumerate('church tavern camp hut graves lair dragon dungeon gate chest'.split()): P[n] = np.array(new.crop((i % 8 * 160, i // 8 * 160, i % 8 * 160 + 160, i // 8 * 160 + 160))), 80, 115
    P['camp'] = camp.camp()  # лагерь наёмников рисует camp.py
    P['gate'] = gate(P['gate'][0]), 80, 115
    P.update(mount.everything())  # драконья гора, логово и хребты рисует mount.py
    import hydra; P.update(hydra.everything())  # топь с гидрой
    # Долина великанов: постройки рисует art/vale_kit.py из znamena-severa-units. glow — огни: где, радиус, 1 тёплый или -1 голубой
    import sys; sys.path.append(str(OUT.parent / 'znamena-severa-units' / 'art')); import vale_kit, nook_kit; G = {}
    for k, f in {**vale_kit.PLACES, **nook_kit.PLACES}.items(): s, ax, ay = f(); P['v_' + k] = np.array(s.image()), int(ax), int(ay) + 18; G['v_' + k] = [[round(x - ax), round(y - ay), round(q), int(c)] for x, y, q, c in s.glow]
    (OUT / 'data' / 'vale.json').write_text(json.dumps(G), encoding='utf8')
    L = {}
    for k, (a, cx, cy) in P.items():
        ys, xs = np.nonzero(a[..., 3] > 8); y0, y1, x0, x1 = ys.min(), ys.max() + 1, xs.min(), xs.max() + 1; L[k] = (a[y0:y1, x0:x1], int(cx - x0), int(cy - y0))
    W = 1024; x = y = h = 0; J = {}
    for k in sorted(L, key=lambda k: -L[k][0].shape[0]):
        a, cx, cy = L[k]; q, w = a.shape[:2]
        if x + w + 2 > W: x = 0; y += h; h = 0
        J[k] = [x + 1, y + 1, w, q, cx, cy]; x += w + 2; h = max(h, q + 2)
    S = np.zeros((y + h, W, 4), np.uint8)
    for k, (a, _, _) in L.items(): x, y, w, q = J[k][:4]; S[y:y + q, x:x + w] = a
    # очертания гор и домов по строкам через 4 точки: под ними и на них мелочь не кладём
    hull = {}
    for k, (a, _, _) in L.items():
        if 'peak' in k or k in ('dragon', 'dragon_', 'idragon', 'idragon_', 'hydra', 'hydra_', 'lair', 'mill', 'shrine', 'tower', 'church', 'tavern', 'camp', 'hut', 'graves', 'dungeon', 'gate') or k[:4] in ('keep', 'mine', 'town') or k[:5] == 'field' or k[:2] == 'v_':
            hull[k] = [[int(q[0]), int(q[-1])] if len(q) else [0, -1] for y in range(0, a.shape[0], 4) for q in [np.nonzero((a[y:y + 4, :, 3] > 200).any(0))[0]]]
    (OUT / 'data' / 'hull.json').write_text(json.dumps(hull), encoding='utf8')
    Image.fromarray(S).save(OUT / 'art' / 'land.png'); (OUT / 'data' / 'land.json').write_text(json.dumps(J), encoding='utf8'); print('карта', len(L), S.shape)
if __name__ == '__main__': main()
