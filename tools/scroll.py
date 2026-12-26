"""Древний свиток для окон: полотно пергамента, валики с костяными набалдашниками, сургучная печать, черта под заголовком.
python -B tools/scroll.py [снимок.png]: кладёт art/scroll.png и data/scroll.json. После него bash tools/import.sh. Разворачивает его scripts/scroll.gd"""
import json, sys, pathlib
import numpy as np
from PIL import Image
OUT = pathlib.Path(__file__).resolve().parent.parent
K = (16, 14, 32)
# от горелого края к светлой середине
SKIN = np.array([(22, 14, 18), (44, 26, 22), (74, 44, 30), (104, 68, 42), (134, 94, 58), (160, 120, 76), (180, 142, 94), (196, 160, 110), (208, 174, 124), (218, 186, 138), (226, 197, 151)], float)
OAK = [(30, 17, 20), (56, 31, 27), (84, 49, 35), (114, 70, 46), (146, 94, 60), (178, 122, 80)]
BONE = [(62, 50, 50), (108, 92, 80), (156, 138, 114), (200, 184, 152), (232, 220, 190), (250, 243, 222)]
WAX = [(46, 8, 18), (84, 14, 26), (126, 22, 32), (164, 36, 40), (200, 62, 56), (236, 116, 96)]
IRON = [(24, 22, 34), (46, 44, 60), (76, 74, 94), (116, 114, 136)]
W, H = 284, 640
R = np.random.default_rng(12)


def noise(h, w, sy, sx, seed):
    r = np.random.default_rng(seed); a = r.random((h // sy + 3, w // sx + 3)); y = np.arange(h) / sy; x = np.arange(w) / sx
    i, j = y.astype(int), x.astype(int); u = y - i; v = x - j; u = (u * u * (3 - 2 * u))[:, None]; v = (v * v * (3 - 2 * v))[None]
    return (a[i][:, j] * (1 - u) + a[i + 1][:, j] * u) * (1 - v) + (a[i][:, j + 1] * (1 - u) + a[i + 1][:, j + 1] * u) * v


def sheet(W=W, H=H, card=False):
    """полотно; card — отдельный кусок, рваный и сверху и снизу"""
    y, x = np.mgrid[0:H, 0:W].astype(float)
    # рваный край: крупная волна, мелкие зубчики и надрывы
    edge = []
    for s in (0, 1):
        e = 3 + 4.5 * noise(H, 1, 46, 1, 20 + s)[:, 0] + 3 * noise(H, 1, 9, 1, 30 + s)[:, 0] + 1.6 * noise(H, 1, 2, 1, 40 + s)[:, 0]
        for yy, d, wide in ((96, 13, 5), (243, 10, 4), (371, 15, 6), (520, 11, 4)) if s else ((52, 11, 4), (186, 15, 5), (330, 10, 4), (446, 13, 5), (590, 12, 5)):
            q = np.abs(np.arange(H) - yy - np.where(np.arange(H) > yy, 0, 1)); e = np.maximum(e, np.where(q < wide, d * (1 - q / wide) + 3, 0))
        edge.append(e)
    far = np.minimum(x - edge[0][:, None], W - 1 - x - edge[1][:, None])
    if card:
        e = [2 + 3 * noise(1, W, 1, 31, 60 + s)[0] + 2.4 * noise(1, W, 1, 6, 64 + s)[0] + 1.2 * noise(1, W, 1, 2, 66 + s)[0] for s in (0, 1)]
        far = np.minimum(far, np.minimum(y - e[0], H - 1 - y - e[1]))
    # прожжённые места: откушенный огнём край
    burn = np.full((H, W), 99.0); jag = 3.4 * noise(H, W, 5, 5, 51) + 1.5 * noise(H, W, 2, 2, 52)
    for cx, cy, rad in ((-3, 128, 17), (W + 2, 176, 15), (W + 4, 292, 22), (-5, 268, 15), (-4, 398, 21), (W + 3, 452, 17), (-2, 548, 16), (W + 2, 600, 20), (W + 1, 30, 12)) + (((40, -7, 13), (250, H + 5, 13)) if card else ()):
        burn = np.minimum(burn, np.hypot(x - cx, (y - cy) * .82) - rad + jag - 2)
    body = (far >= 0) & (burn >= 0)
    # тон: облака, волокна, грязь к краям
    v = 8.3 + 1.7 * (noise(H, W, 70, 90, 1) - .5) + 1.5 * (noise(H, W, 26, 34, 2) - .5) + .8 * (noise(H, W, 3, 11, 3) - .5) + .5 * (noise(H, W, 1, 5, 4) - .5)
    v -= 5.2 * np.exp(-np.maximum(far, 0) / 5.5) + 1.7 * np.exp(-np.maximum(far, 0) / 24)
    v -= 9.5 * np.exp(-np.maximum(burn, 0) / 3.4) + 3.0 * np.exp(-np.maximum(burn, 0) / 12)
    # пятна: разводы и капли
    for cx, cy, rad, k in ((214, 96, 25, .8), (70, 214, 32, .75), (236, 356, 28, .8), (54, 470, 24, .8), (190, 566, 34, .75), (120, 330, 20, .6)):
        d = np.hypot(x - cx, (y - cy) * 1.1) + 5 * noise(H, W, 12, 12, int(cx)) - rad
        v -= k * np.exp(-(d / 1.7) ** 2) * (noise(H, W, 14, 14, int(cy)) > .32) + .35 * (d < 0)
    for _ in range(20 if card else 90):
        cx, cy, rad = R.integers(12, W - 12), R.integers(4, H - 4), R.choice([.6, .6, 1.1, 1.6]); v -= 1.5 * (np.hypot(x - cx, y - cy) <= rad)
    # сгибы поперёк листа: тёмная и светлая нитка, кое-где стёрты
    for cy in range(52, H, 88):
        w = noise(1, W, 1, 17, cy)[0]; g = (cy + (noise(1, W, 1, 40, cy + 1)[0] * 3).round()).astype(int)
        for i in range(W):
            if w[i] > .3 and g[i] + 2 < H: v[g[i], i] -= 1.3; v[g[i] + 1, i] += .8
    # трещинки от краёв
    for _ in range(46):
        s = R.integers(0, 2); yy = float(R.integers(6, H - 6)); xx = float(edge[s][int(yy)] + 1); n = R.integers(6, 18)
        for _ in range(n):
            i = int(xx) if s == 0 else W - 1 - int(xx); j = int(np.clip(yy, 0, H - 1)); v[j, i] -= 1.7; xx += 1; yy += R.choice([-.8, -.3, 0, .3, .8])
    # потёртые чернильные линейки по бокам
    for s in (0, 1):
        for off, dark in ((19, 2.0), (22, 1.1)):
            i = off if s == 0 else W - 1 - off; w = noise(H, 1, 9, 1, off + s)[:, 0] * .6 + noise(H, 1, 2, 1, off + s + 9)[:, 0] * .4
            v[:, i] -= np.where(w > .42, dark, 0)
    bayer = np.array([[0, 2], [3, 1]])[(y.astype(int) % 2), (x.astype(int) % 2)] / 4 - .375
    q = np.clip(np.floor(v + bayer * .55 + .5), 0, len(SKIN) - 1).astype(int)
    a = np.zeros((H, W, 4), np.uint8); a[..., :3] = SKIN[q]; a[..., 3] = body * 255
    m = np.pad(body, 1); rim = body & ~(m[1:-1, :-2] & m[1:-1, 2:] & m[:-2, 1:-1] & m[2:, 1:-1]); a[rim, :3] = K
    # уголёк по прожжённому краю
    hot = body & ~rim & (burn < 2.4) & (noise(H, W, 3, 3, 77) > .56); a[hot, :3] = (112, 48, 26)
    return a


def rod(h, f, w=W + 36):
    """валик: h — толщина намотки, f — поворот 0..3"""
    a = np.zeros((26, w, 4), np.uint8); mid = 13; y0 = mid - h // 2; x0, x1 = 19, w - 19
    def px(x, y, c):
        if 0 <= y < 26 and 0 <= x < w: a[y, x] = (*c, 255)
    # палка по сторонам
    for x in list(range(11, 21)) + list(range(w - 21, w - 11)):
        for y in range(mid - 5, mid + 5): k = y - mid + 5; px(x, y, K if k in (0, 9) else OAK[[0, 3, 5, 5, 4, 3, 2, 2, 1, 0][k]])
        if x in (13, 14, w - 15, w - 14):
            for y in range(mid - 6, mid + 6): k = y - mid + 6; px(x, y, K if k in (0, 11) else IRON[[0, 2, 3, 3, 3, 2, 2, 1, 1, 1, 0, 0][k]])
    # костяные набалдашники
    B = ['...kkkkk...', '..k54443k..', '.k5554433k.', 'k555443322k', 'k554433222k', 'k544333221k', 'k443332211k', 'k433322111k', 'k332221111k', '.k3221110k.', '..k22110kk.', '...kkkkk...']
    for s in (0, 1):
        for j, r in enumerate(B):
            for i, c in enumerate(r):
                if c == '.': continue
                x = 1 + i if s == 0 else w - 2 - i; px(x, mid - 6 + j, K if c == 'k' else BONE[int(c)])
        for (i, j) in (((3, 3), (6, 7)), ((5, 2), (4, 8)), ((7, 3), (3, 7)), ((8, 5), (2, 5)))[f]: px(1 + i if s == 0 else w - 2 - i, mid - 6 + j, BONE[0])
    # намотанный пергамент
    grain = noise(64, w, 2, 9, 5); top = [int(2 * v) for v in noise(1, w, 1, 6, 8)[0]]
    for x in range(x0, x1):
        cut = 0 if x0 + 3 < x < x1 - 4 else 1
        for y in range(y0 + cut, y0 + h - cut):
            t = (y - y0 + .5) / h; sh = 1 - ((t - .34) / .66) ** 2 if t > .34 else 1 - ((.34 - t) / .42) ** 2
            v = 2.6 + 6.0 * sh + 2.0 * (grain[(y - y0 + f * 3) % 60, x] - .5)
            if min(x - x0, x1 - 1 - x) < 5: v -= 1.6
            px(x, y, K if y in (y0 + cut, y0 + h - 1 - cut) else tuple(int(z) for z in SKIN[int(np.clip(v, 1, 9))]))
        y = y0 + 3 + (f * h // 5 + top[x]) % max(1, h - 6)  # край листа и пятна ползут по кругу
        if (x // 5 + f) % 4: px(x, y, tuple(int(z) for z in SKIN[4]))
    for s in (0, 1):  # торец намотки: витки
        for i in range(3):
            x = x0 + i if s == 0 else x1 - 1 - i
            for y in range(y0 + 2, y0 + h - 2): px(x, y, tuple(int(z) for z in SKIN[2 if (y + i + f) % 3 else 5]) if i else K)
    return a


def seal():
    n = 30; a = np.zeros((n + 12, n, 4), np.uint8)
    for s in (-1, 1):  # концы ленты
        for j in range(17):
            c = 15 + s * (3 + j * .34)
            for i in range(-3, 4):
                if j > 13 and abs(i) < (j - 13): continue
                x = int(round(c + i)); a[n - 6 + j, x] = (*(K if abs(i) == 3 or j == 16 else WAX[2] if i * s < 1 else WAX[1]), 255)
    y, x = np.mgrid[0:n, 0:n] - 14.5; t = np.arctan2(y, x); d = np.hypot(x, y); rim = 12.6 + 1.3 * np.sin(t * 5 + .7) + .8 * np.sin(t * 3 + 2)
    for j in range(n):
        for i in range(n):
            e = rim[j, i] - d[j, i]
            if e < 0: continue
            l = (-x[j, i] - y[j, i]) / max(1, d[j, i]) / 1.42
            c = K if e < 1 else WAX[int(np.clip(3 + 1.9 * l, 1, 5))] if e < 4 else WAX[int(np.clip(2.4 - 1.6 * l, 1, 4))] if e < 5 else WAX[2]
            a[j, i] = (*c, 255)
    S = ['..33333..', '.3333333.', '333333333', '311333113', '311333113', '333313333', '.3331333.', '..33333..', '..31313..', '..31313..']  # череп оттиснут в воске
    for j, r in enumerate(S):
        for i, c in enumerate(r):
            if c != '.': a[9 + j, 10 + i, :3] = WAX[4 if c == '3' and (i < 4 and j < 5) else 3] if c == '3' else WAX[0]
    a[7, 8:11, :3] = WAX[5]; a[8, 7, :3] = WAX[5]
    return a


def line():
    """потёртая черта с черепом посередине"""
    w = 216; a = np.zeros((11, w, 4), np.uint8); D = (92, 54, 38); r = np.random.default_rng(3)
    for x in range(w):
        e = min(x, w - 1 - x)
        if abs(x - w // 2) < 12: continue
        if r.random() > .10 + (.5 if e < 14 else 0): a[5, x] = (*D, 255)
        if e > 22 and r.random() > .42: a[7, x] = (*D, 170)
    for s in (-1, 1):
        for i, j in ((0, 0), (1, -1), (1, 1), (2, -2), (2, 2), (3, -1), (3, 1), (4, 0)): a[5 + j, w // 2 + s * (12 + i)] = (*D, 255)
    S = ['.#####.', '#######', '#..#..#', '#..#..#', '###.###', '.#####.', '.#.#.#.']
    for j, t in enumerate(S):
        for i, c in enumerate(t):
            if c == '#': a[2 + j, w // 2 - 3 + i] = (*D, 255)
    return a


def lens(plus):
    """лупа с плюсом или минусом: приблизить бой или показать всё поле"""
    n = 20; a = np.zeros((n, n, 4), np.uint8); y, x = np.mgrid[0:n, 0:n]; d = np.hypot(x - 8, y - 8)
    for i in range(7):
        for u, v in ((0, 0), (1, 0), (0, 1), (-1, 1), (1, -1)):
            X, Y = 12 + i + u, 12 + i + v
            if X < n and Y < n: a[Y, X] = (*(OAK[5] if (u, v) == (1, -1) else OAK[4] if u + v == 0 else OAK[2]), 255)
    a[d < 7.6] = (*(214, 160, 70), 255); a[(d < 7.6) & (x + y > 17)] = (*(150, 96, 44), 255); a[d < 5.7] = (*(58, 92, 142), 255); a[(d < 5.7) & (x + y < 13)] = (*(96, 146, 196), 255)
    a[7:9, 5:12] = (255, 246, 216, 255)
    if plus: a[5:11, 7:10, :] = np.where(np.ones((6, 3, 1), bool), np.array([255, 246, 216, 255], np.uint8), 0); a[4, 7:10] = a[11, 7:10] = (255, 246, 216, 255)
    m = a[..., 3] > 0; b = np.zeros((n + 2, n + 2, 4), np.uint8); b[1:-1, 1:-1] = a; M = np.pad(m, 1); q = np.zeros_like(M); q[1:] |= M[:-1]; q[:-1] |= M[1:]; q[:, 1:] |= M[:, :-1]; q[:, :-1] |= M[:, 1:]; b[q & ~M] = (*K, 255)
    return b


def main():
    P = {'sheet': sheet()}
    for i, h in enumerate((14, 17, 20, 24)):
        for f in range(4): P[f'rod{i}{f}'] = rod(h, f)
    P['card'] = sheet(312, 98, True); P['seal'] = seal(); P['line'] = line(); P['near'] = lens(True); P['far'] = lens(False)
    S = np.zeros((H + 24, W + 340, 4), np.uint8); J = {}; x = y = 1; S[1:1 + H, 1:1 + W] = P['sheet']; J['sheet'] = [1, 1, W, H]; x = W + 4
    for k, a in P.items():
        if k == 'sheet': continue
        h, w = a.shape[:2]; S[y:y + h, x:x + w] = a; J[k] = [x, y, w, h]; y += h + 2
    Image.fromarray(S).save(OUT / 'art' / 'scroll.png'); (OUT / 'data' / 'scroll.json').write_text(json.dumps(J), encoding='utf8'); print(S.shape, y)
    if len(sys.argv) > 1:
        T = Image.new('RGBA', (S.shape[1] + 330, H + 24), (40, 60, 44, 255)); im = Image.fromarray(S); T.alpha_composite(im)
        X = S.shape[1] + 5; T.alpha_composite(Image.fromarray(P['sheet'][100:300]), (X + 10, 60)); T.alpha_composite(Image.fromarray(P['rod00']), (X, 47)); T.alpha_composite(Image.fromarray(P['rod01']), (X, 247)); T.alpha_composite(Image.fromarray(P['seal']), (X + 230, 246)); T.alpha_composite(Image.fromarray(P['line']), (X + 48, 90))
        T.alpha_composite(Image.fromarray(P['rod30']), (X, 330)); T.alpha_composite(Image.fromarray(P['rod31']), (X, 340)); T.resize((T.width * 2, T.height * 2), 0).save(sys.argv[1])
if __name__ == '__main__': main()
