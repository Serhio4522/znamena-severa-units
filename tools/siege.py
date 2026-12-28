"""Осаждённый замок: пролом в боковой стене (вид сверху), лестница у стены и знамя осаждающих."""
import numpy as np
from land import hx, blank, ell
import relief
INK = (16, 14, 32)
def block(a, x, y, w, h, P, r):
    """битый камень: светлый верх, тёмный перед, скошенные углы, тень на земле"""
    x, y = int(x), int(y); ell(a, x + w / 2 + 2, y + h + 1, w * .62 + 1, h * .3 + 1, (8, 10, 20), 120); t = max(2, int(h * .55)); k = r.integers(0, 2)
    for j in range(h):
        for i in range(w):
            if (i in (0, w - 1)) and (j in (0, h - 1)) or (k and i == w - 1 and j == 1): continue
            c = P[5] if j == 0 else P[4 if (i + j * 3) % 7 else 3] if j < t else P[2 if i < w - 2 else 1]
            if 0 < x + i < a.shape[1] - 1 and 0 < y + j < a.shape[0] - 1: a[y + j, x + i] = (*np.clip(c, 0, 255).astype(int), 255)
    for i in range(-1, w + 1):
        for j in range(-1, h + 1):
            X, Y = x + i, y + j
            if (i in (-1, w) or j in (-1, h)) and not (i in (-1, w) and j in (-1, h)) and 0 <= X < a.shape[1] and 0 <= Y < a.shape[0]: a[Y, X] = (*INK, 255)
def breach(P, seed, cap=None):
    """три куска боковой стены, середина выбита: рваные края кладки, между ними осыпь, по которой лезут внутрь"""
    r = np.random.default_rng(seed); s = relief.side(P, seed, cap)[0]; w = np.concatenate([s, s, s])[:171]; a = blank(124, 171); X0 = 46
    up = 42 + np.cumsum(r.integers(-3, 4, 32)).clip(-9, 9); lo = 128 + np.cumsum(r.integers(-3, 4, 32)).clip(-9, 9)
    for x in range(32):
        u, l = int(up[x // 3 * 3]), int(lo[x // 3 * 3])
        a[:u, X0 + x] = w[:u, x]; a[l:, X0 + x] = w[l:, x]
        for d in range(7):                                       # излом кладки: тёмный скол
            a[u + d, X0 + x] = (*(INK if d == 6 else np.clip(P[2 if d < 2 else 1], 0, 255).astype(int)), 255)
        a[l - 1, X0 + x] = (*INK, 255); a[l, X0 + x, :3] = np.clip(P[5], 0, 255)
    Q = P if cap is None else [P[0], P[1], P[2], P[3], cap[3], cap[5]]
    for i in range(46):                                          # осыпь: у стены гуще и крупнее, к полю мельче
        z = r.normal(0, 1); x = 62 + z * 19; y = 52 + r.random() * 66; k = max(0., 1 - abs(x - 62) / 52)
        n = int(3 + k * (3 + r.random() * 8)); block(a, np.clip(x - n / 2, 2, 122 - n), y, n + int(r.integers(0, 4)), max(3, int(n * .8)), Q, r)
    return a, 62, 171
def ladder(P):
    a = blank(26, 84); W = [tuple(int(v) for v in np.clip(c, 0, 255)) for c in P]
    for y in range(3, 80):
        for q in (4, 18):
            x = q + (y - 40) // 26; a[y, x] = (*W[5], 255); a[y, x + 1] = (*W[4], 255); a[y, x + 2] = (*W[2], 255)
    for y in range(9, 78, 9):
        x = 4 + (y - 40) // 26; a[y, x + 3:x + 14] = (*W[5], 255); a[y + 1, x + 3:x + 14] = (*W[3], 255); a[y + 2, x + 3:x + 14] = (*W[1], 255)
    return relief.outline(a), 13, 80
def warflag():
    """знамя осаждающих: чёрное полотнище на древке, рваный край, багровая кайма и череп"""
    a = blank(46, 74); ell(a, 8, 70, 7, 3, (8, 10, 20), 120); W = hx('4a2e268a5c3ac89a62'); C = hx('14101e2a2036463450')
    for y in range(4, 71): a[y, 6:9] = [(*W[2], 255), (*W[1], 255), (*W[0], 255)]
    a[1:5, 6:9] = (*hx('ffd36a')[0], 255)
    for x in range(9, 42):
        z = np.sin(x * .32) * 2.4; h = 27 + int(3 * np.sin(x * 1.9)) - (x - 9) // 5
        for y in range(h):
            Y = int(7 + y + z); t = np.cos(x * .32); c = C[2 if t > .45 else 0 if t < -.55 else 1]
            if y < 2 or y >= h - 2: c = hx('9e2638' if t > -.5 else '6e1a36')[0]
            a[Y, x] = (*c, 255)
    B = hx('e8dcc4')[0]
    for y, s in enumerate(['.#####.', '#######', '#..#..#', '#..#..#', '###.###', '.#####.', '.#.#.#.']):
        for x, q in enumerate(s):
            if q == '#':
                X = 20 + x; a[int(15 + y + np.sin(X * .32) * 2.4), X] = (*B, 255)
    return relief.outline(a), 8, 70
def add(P, STONE, SNOWS, WOODS): P['breach'] = breach(STONE, 5); P['sbreach'] = breach(STONE, 6, SNOWS); P['ladder'] = ladder(WOODS); P['warflag'] = warflag()
