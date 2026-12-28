"""Панели, ячейки вещей и рамки бойцов. Собирает ui.py. Посмотреть: python -B frames.py out.png"""
import numpy as np
from ui import box, put, rect, cut, K3, WOOD, DARK, STONE, RED, GOLD, BLUE, GREEN, IRON
BRASS = [(58, 32, 34), (104, 62, 40), (156, 104, 52), (204, 154, 74), (242, 206, 118), (255, 244, 196)]
VIOL = [(44, 20, 72), (74, 38, 116), (112, 62, 168), (146, 92, 206), (186, 138, 236), (226, 196, 255)]
OAK = [(40, 22, 32), (62, 36, 38), (88, 54, 42), (116, 74, 48), (148, 100, 60), (188, 138, 84)]
mix = lambda a, b, t: tuple(int(round(p + (q - p) * t)) for p, q in zip(a, b))


def bevel(a, x, y, w, h, C, t):
    """кант: свет сверху и слева, тень снизу и справа"""
    for i in range(t):
        k = i / max(1, t - 1); rect(a, x + i, y + i, w - 2 * i, 1, mix(C[5], C[3], k)); rect(a, x + i, y + i, 1, h - 2 * i, mix(C[4], C[2], k)); rect(a, x + i, y + h - 1 - i, w - 2 * i, 1, mix(C[1], C[2], k)); rect(a, x + w - 1 - i, y + i, 1, h - 2 * i, mix(C[1], C[2], k))
def four(a, corner):
    """один и тот же угол во все четыре: свет не переворачивается, поэтому угол рисуется по месту"""
    n = a.shape[0]
    for sx in (0, 1):
        for sy in (0, 1): corner(lambda x, y, c: put(a, n - 1 - x if sx else x, n - 1 - y if sy else y, c), sx, sy)
def bracket(M, G, arm=15, w=6):
    """кованый уголок с завитком и камнем"""
    def f(p, sx, sy):
        hi, lo = (M[5], M[1]) if not sy else (M[4], M[0])
        for i in range(arm):
            q = w if i < arm - 4 else w - 1 - (i - arm + 4)
            for j in range(q):
                for x, y in ((i, j), (j, i)):
                    e = j == 0 or i == 0; out = j == q - 1 or i == arm - 1
                    if x < w and y < w: continue
                    p(x, y, K3 if e or out else hi if j == 1 else M[3] if j < q - 2 else lo)
        for x in range(w + 2):
            for y in range(w + 2):
                if x + y < 2 or (x == w + 1 and y == w + 1): continue
                e = x == 0 or y == 0 or x == w + 1 or y == w + 1 or x + y == 2; p(x, y, K3 if e else hi if (y if not sy else w + 1 - y) == 1 else M[3] if x < w and y < w else M[2])
        for x, y, c in ((3, 2, 4), (4, 2, 3), (2, 3, 4), (3, 3, 5), (4, 3, 3), (5, 3, 2), (2, 4, 3), (3, 4, 3), (4, 4, 2), (5, 4, 1), (3, 5, 2), (4, 5, 1)): p(x, y, G[c])
        for x, y in ((arm - 4, 2), (2, arm - 4)): p(x, y, K3)
    return f
_r = np.random.default_rng(11); GRAIN = [[(int(_r.integers(2, 14)), int(_r.integers(3, 50)), int(_r.integers(5, 22)), 1 if _r.random() < .62 else 3) for _ in range(13)] for _ in range(4)]
def panel(kind):
    n = 96 if kind == 'wood' else 64; a = box(n, n)
    E, C, M, G = dict(dark=(OAK, [(24, 20, 38), (30, 25, 46), (37, 31, 55), (45, 38, 64)], BRASS, RED), wood=(IRON, [(62, 37, 40), (76, 47, 43), (90, 57, 47), (108, 71, 54)], BRASS, GREEN), stone=(IRON, [(46, 50, 70), (62, 68, 90), (76, 83, 106), (94, 102, 124)], BRASS, BLUE))[kind]
    rect(a, 0, 0, n, n, K3); bevel(a, 1, 1, n - 2, n - 2, E, 3); bevel(a, 4, 4, n - 8, n - 8, [M[0], M[1], M[1], M[2], M[2], M[3]], 1); rect(a, 5, 5, n - 10, n - 10, K3); rect(a, 6, 6, n - 12, n - 12, C[2])
    for x in range(6, n - 6):                                                       # узор повторяется каждые 32 точки: середина рамки тянется плиткой
        for y in range(6, n - 6):
            u, v = (x - 16) % (n - 32), (y - 16) % (n - 32)
            if kind == 'dark':                                                      # тиснёная ткань: ромбы и крестики
                q = abs(u % 16 - 8) + abs(v % 16 - 8); c = 1 if q == 8 else 3 if q in (0, 1) else 1 if q == 2 else 2
                if (u // 16 + v // 16) % 2 and q < 3: c = 2 if q else 1
            elif kind == 'wood':                                                    # доски с волокном
                k = v // 16; w = v % 16; c = 0 if w == 15 else 3 if w == 0 else 2; s = (u + (0, 37, 14, 51)[k]) % 64
                if 1 < w < 14: c = next((z for q, x0, l, z in GRAIN[k] if q == w and (s - x0) % 64 < l), c)
                if s == 0 and w < 15: c = 0
                if s in (2, 62) and w in (3, 11): c = 0
            else:                                                                   # тёсаный камень кладкой
                k = v // 16; w = v % 16; s = (u + 16 * k) % 32; c = 0 if w == 15 or s == 31 else 3 if w == 0 or s == 0 else 1 if w == 14 or s == 30 else 2
                if c == 2 and (u * 7 + v * 13) % 23 == 0: c = 1
                if c == 2 and (u * 11 + v * 5) % 29 == 0: c = 3
            a[y, x, :3] = C[c]
    for i, k in ((6, .5), (7, .28), (8, .12)):                                       # тень от канта сверху и слева
        for q in ((slice(i, i + 1), slice(i, n - i)), (slice(i + 1, n - i), slice(i, i + 1))): a[q][..., :3] = (a[q][..., :3] * (1 - k)).astype(np.uint8)
    rect(a, 6, n - 7, n - 12, 1, C[3]); four(a, bracket(M, G)); cut(a, 2); return a


def slot(C, tier):
    """рамка бойца: чем выше тир, тем богаче углы и ярче свечение внутри"""
    n = 40; a = box(n, n); F = [mix((30, 24, 42), C[1], t) for t in (.1, .3, .5)]
    rect(a, 0, 0, n, n, K3); bevel(a, 1, 1, n - 2, n - 2, C, 3 if tier else 2); t = 4 if tier else 3; rect(a, t, t, n - 2 * t, n - 2 * t, K3); rect(a, t + 1, t + 1, n - 2 * t - 2, n - 2 * t - 2, F[1]); rect(a, t + 1, t + 1, n - 2 * t - 2, 3, F[0]); rect(a, t + 1, t + 1, 2, n - 2 * t - 2, F[0]); rect(a, t + 1, n - t - 3, n - 2 * t - 2, 2, F[2])
    if tier >= 2: rect(a, t + 1, t + 1, n - 2 * t - 2, 1, mix(K3, C[3], .55)); rect(a, t + 1, n - t - 2, n - 2 * t - 2, 1, C[2]); rect(a, t + 1, t + 1, 1, n - 2 * t - 2, mix(K3, C[3], .45)); rect(a, n - t - 2, t + 1, 1, n - 2 * t - 2, mix(K3, C[3], .45))
    def corner(p, sx, sy):
        if tier < 1: [p(x, y, C[4] if x + y < 5 else C[2]) for x in (1, 2, 3) for y in (1, 2, 3)]; p(2, 2, K3); return
        L = {1: 7, 2: 9, 3: 11, 4: 12}[tier]; M = C if tier < 3 else GOLD
        for i in range(L):
            for j in range(5 if i < L - 3 else L + 1 - i):
                for x, y in ((i, j), (j, i)): e = x == 0 or y == 0 or j == (4 if i < L - 3 else L - i) or i == L - 1; p(x, y, K3 if e else M[5] if j == 1 and not sy else M[4] if j < 3 else M[2])
        if tier >= 3: [p(x, y, K3) for x in range(7) for y in range(7) if x + y < 11 and (x == 6 or y == 6)]
        g = RED if tier == 4 else C; k = 2 if tier < 3 else 3
        for x in range(1, 1 + k + 1):
            for y in range(1, 1 + k + 1): p(x, y, g[5] if x + y == 2 and not (sx or sy) else g[4] if x + y < k + 2 else g[3] if x + y < 2 * k + 1 else g[1])
        if tier == 4: p(6, 6, GOLD[4]); p(7, 7, GOLD[2]); p(8, 5, GOLD[3]); p(5, 8, GOLD[3])
        if tier == 3: p(6, 6, C[4]); p(7, 7, C[2])
    four(a, corner); cut(a, 1 if tier < 3 else 2); return a


RANKS = [OAK, GREEN, BLUE, VIOL, GOLD]
def cell(rank=0):
    """ниша для вещи; у редких кант из цветного металла, камни по углам и свет изнутри"""
    n = 36; a = box(n, n); C = RANKS[rank]; F = [mix(q, C[1] if rank else q, .0 if not rank else .34 + .08 * rank) for q in ((26, 20, 36), (44, 34, 54), (60, 48, 68))]
    rect(a, 0, 0, n, n, K3); bevel(a, 1, 1, n - 2, n - 2, C, 2); rect(a, 3, 3, n - 6, n - 6, K3); rect(a, 4, 4, n - 8, n - 8, F[1]); rect(a, 4, 4, n - 8, 3, F[0]); rect(a, 4, 4, 2, n - 8, F[0]); rect(a, 4, n - 6, n - 8, 2, F[2])
    if rank >= 2: rect(a, 4, 4, n - 8, 1, C[2]); rect(a, 4, n - 5, n - 8, 1, C[3]); rect(a, 4, 4, 1, n - 8, C[2]); rect(a, n - 5, 4, 1, n - 8, C[2])
    M = BRASS if rank < 3 else GOLD if rank == 4 else [IRON[k] for k in range(6)]
    def corner(p, sx, sy):
        L = 6 + rank
        for i in range(L):
            for j in range(4 if i < L - 2 else 3 if i < L - 1 else 2):
                for x, y in ((i, j), (j, i)): e = x == 0 or y == 0 or j == 3 or i == L - 1; p(x, y, K3 if e else M[5] if j == 1 and not sy else M[3])
        if rank: g = C if rank < 4 else RED; [p(x, y, g[c]) for x, y, c in ((1, 1, 5), (2, 1, 4), (1, 2, 4), (2, 2, 3), (3, 2, 2), (2, 3, 2), (3, 3, 1), (3, 1, 3), (1, 3, 3))]
        else: p(1, 1, M[5]); p(2, 2, M[1])
    four(a, corner); cut(a, 1); return a


def all_():
    P = {'panel_' + k: (panel(k), (16, 16, 16, 16)) for k in ('dark', 'wood', 'stone')}
    for i, C in enumerate((STONE, GREEN, BLUE, VIOL, GOLD)): P[f'slot_{i}'] = (slot(C, i), (13, 13, 13, 13))
    P['slot_red'] = (slot(RED, 2), (13, 13, 13, 13))
    for i in range(5): P['cell' + (f'_{i}' if i else '')] = (cell(i), (11, 11, 11, 11))
    return P
if __name__ == '__main__':
    import sys
    from PIL import Image
    S = Image.new('RGBA', (1500, 720), (74, 84, 62, 255)); x = 8
    def nine(a, m, w, h):
        o = np.zeros((h, w, 4), np.uint8); n = a.shape[0]; f = lambda i, L: i if i < m else n - (L - i) if i >= L - m else m + (i - m) % (n - 2 * m)
        for y in range(h):
            for z in range(w): o[y, z] = a[f(y, h), f(z, w)]
        return Image.fromarray(o)
    for i, (k, (a, m)) in enumerate(all_().items()):
        w, h = (160, 82) if k[:5] == 'panel' else (52, 52) if k[:4] == 'slot' else (35, 35); q = nine(a, m[0], w, h).resize((w * 3, h * 3), 0)
        if i in (3, 9): x = 8
        S.alpha_composite(q, (x, 8 if i < 3 else 270 if i < 9 else 450)); x += q.width + 12
    S.save(sys.argv[1])
